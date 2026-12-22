from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from newsletter.grounded_field_trial import REPOSITORIES
from newsletter.release_collection import collect, ranked_pages, ranked_snapshot

NOW = datetime(2026,12,21,12,tzinfo=timezone.utc)
FEATURE = '- Added support for model adapters in the local inference runtime.'
OTHER = '- Fixed memory accounting for streamed tensors in the model runtime.'


def release(project, tag, *, age=1, body=FEATURE, **changes):
    return dict(id=1, tag_name=tag, html_url=f'https://github.com/{REPOSITORIES[project]}/releases/tag/{tag}',
                body=body, published_at=(NOW-timedelta(days=age)).isoformat(),
                draft=False, prerelease=False) | changes


def pages(**releases):
    return {project:releases.get(project, []) for project in REPOSITORIES}


class ReleaseCollection(unittest.TestCase):
    def test_freshness_and_identity(self):
        repo='pytorch'
        rows=[release(repo,'v2.0',age=7), release(repo,'v2.1',age=7.1),
              release(repo,'v2.2',age=-1), release(repo,'v2.3',draft=True),
              release(repo,'v2.4',prerelease=True), release(repo,'v2.5',html_url='https://example.com')]
        selected, rejected = ranked_pages(pages(pytorch=rows), NOW)
        self.assertEqual([row['release']['tag_name'] for row in selected], ['v2.0'])
        self.assertEqual(rejected, {'future':1,'invalid':1,'stale':1,'unstable':2})

    def test_deduplication_ranking_and_input_order(self):
        torch=release('pytorch','v2.0',age=4)
        vllm=release('vllm','v2.0',age=1)
        conflict=release('pytorch','v2.1')
        alternate=release('pytorch','v1.0',age=5,body=OTHER)
        candidates=[torch,torch,conflict,conflict|{'body':OTHER},alternate]
        selected, rejected = ranked_pages(pages(pytorch=candidates,vllm=[vllm]),NOW)
        self.assertEqual([r['project'] for r in selected],['vllm','pytorch'])
        self.assertEqual(rejected,{'conflicting_identity':2,'duplicate_content':1,'duplicate_identity':1})
        self.assertEqual((selected,rejected),ranked_pages(pages(pytorch=candidates[::-1],vllm=[vllm]),NOW))

    def test_previous_batch_skips_unchanged_but_keeps_revised_notes(self):
        old=release('pytorch','v2.0')
        selected,rejected=ranked_pages(pages(pytorch=[old]),NOW,previous=pages(pytorch=[old]))
        self.assertEqual(selected,[])
        self.assertEqual(rejected,{'unchanged_since_batch':1})
        changed=old|{'body':OTHER}
        selected,_=ranked_pages(pages(pytorch=[changed]),NOW,previous=pages(pytorch=[old]))
        self.assertEqual(selected[0]['release'],changed)

    def test_published_release_is_filtered_before_project_limit(self):
        published=release('pytorch','v2.0')
        alternative=release('pytorch','v1.0',age=2,body=OTHER)
        selected,rejected=ranked_pages(pages(pytorch=[published,alternative]),NOW,
                                       published={published['html_url']})
        self.assertEqual(selected[0]['release'],alternative)
        self.assertEqual(rejected,{'already_published':1})

    def test_repeat_passes_cached_validators_and_failed_batch_is_not_committed(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            rows={repo:release(project,'v2.0') for project,repo in REPOSITORIES.items()}
            collect(root,'first',NOW,fetch=lambda repo,prior:(
                {'etag':'"fixture"', 'releases':[rows[repo]]},'fetched'))
            def unchanged(repo, prior):
                self.assertEqual(prior['etag'],'"fixture"')
                self.assertEqual(prior['releases'],[rows[repo]])
                return prior,'not_modified'
            collect(root,'second',NOW+timedelta(minutes=1),fetch=unchanged)
            selected, report=ranked_snapshot(root/'second',7,root/'first')
            self.assertFalse(selected)
            self.assertEqual(report['rejected'],{'unchanged_since_batch':7})
            def interrupted(repo, prior):
                if repo==REPOSITORIES['vllm']:
                    raise TimeoutError('fixture')
                return unchanged(repo,prior)
            with self.assertRaises(TimeoutError):
                collect(root,'failed',NOW+timedelta(minutes=2),fetch=interrupted)
            self.assertFalse((root/'failed').exists())
            self.assertEqual((root/'CURRENT').read_text(),'second\n')

    def test_reserve_skips_primary_releases_and_checks_age_at_deadline(self):
        primary=release('pytorch','v2.0')
        aging=release('vllm','v2.0',age=5,body=OTHER)
        selected,rejected=ranked_pages(pages(pytorch=[primary],vllm=[aging]),NOW,
                                       exclude={primary['html_url']},
                                       needed_at=NOW+timedelta(days=3))
        self.assertFalse(selected)
        self.assertEqual(rejected,{'reserved_for_primary':1,'stale_by_deadline':1})
