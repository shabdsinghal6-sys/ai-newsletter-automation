from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from newsletter.grounded_field_trial import REPOSITORIES
from newsletter.publication_history import approved_url
from newsletter.release_collection import collect, ranked_pages, ranked_snapshot, saved_batch
from newsletter.release_sources import LEGACY_REPOSITORIES
from newsletter.storage import atomic, dump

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
    def test_company_priority_keeps_freshness_and_supporting_sources(self):
        general = release('vllm','v2.0')
        preferred = release('claude-code','v2.1.358',body=OTHER)
        stale = release('deepgemm','v2.1.1.post3',age=9)
        source = pages(vllm=[general], **{'claude-code':[preferred], 'deepgemm':[stale]})
        selected, rejected = ranked_pages(source,NOW,priority_companies=True)
        self.assertEqual([row['project'] for row in selected], ['claude-code','vllm'])
        self.assertGreater(selected[0]['company_priority'],0)
        self.assertEqual(selected[1]['company_priority'],0)
        self.assertEqual(rejected,{'stale':1})
        self.assertTrue(approved_url(stale['html_url']))
        self.assertFalse(approved_url(release('deepgemm','nv_dev_1234567')['html_url']))

    def test_llama_build_tags_are_allowed_only_for_the_official_feed(self):
        llama = release('llama-cpp','b13678')
        other = release('pytorch','b13678')
        selected, rejected = ranked_pages(pages(**{'llama-cpp':[llama], 'pytorch':[other]}), NOW)
        self.assertEqual([row['release'] for row in selected], [llama])
        self.assertEqual(rejected, {'invalid':1})
        self.assertTrue(approved_url(llama['html_url']))
        self.assertFalse(approved_url(other['html_url']))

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
            rows={repo:release(project,'b13678' if project == 'llama-cpp' else 'v2.0')
                  for project,repo in REPOSITORIES.items()}
            collect(root,'first',NOW,fetch=lambda repo,prior:(
                {'etag':'"fixture"', 'releases':[rows[repo]]},'fetched'))
            def unchanged(repo, prior):
                self.assertEqual(prior['etag'],'"fixture"')
                self.assertEqual(prior['releases'],[rows[repo]])
                return prior,'not_modified'
            collect(root,'second',NOW+timedelta(minutes=1),fetch=unchanged)
            selected, report=ranked_snapshot(root/'second',7,root/'first')
            self.assertFalse(selected)
            self.assertEqual(report['rejected'],{'unchanged_since_batch':len(REPOSITORIES)})
            def interrupted(repo, prior):
                if repo==REPOSITORIES['vllm']:
                    raise TimeoutError('fixture')
                return unchanged(repo,prior)
            with self.assertRaises(TimeoutError):
                collect(root,'failed',NOW+timedelta(minutes=2),fetch=interrupted)
            self.assertFalse((root/'failed').exists())
            self.assertEqual((root/'CURRENT').read_text(),'second\n')

    def test_expand_legacy_batch_without_losing_conditional_validators(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy = root/'legacy'
            legacy.mkdir(mode=0o700)
            for project in LEGACY_REPOSITORIES:
                atomic(legacy/(project+'.json'), dump({'etag':'"legacy"', 'releases':[]}))
            atomic(legacy/'collection.json', dump(dict(batch='legacy', collected_at=NOW.isoformat(),
                   sources=dict.fromkeys(LEGACY_REPOSITORIES,'fetched'))))
            atomic(root/'CURRENT','legacy\n')
            self.assertEqual(set(saved_batch(legacy)[1]), set(LEGACY_REPOSITORIES))

            def fetch(repo, prior):
                if repo in LEGACY_REPOSITORIES.values():
                    self.assertEqual(prior['etag'], '"legacy"')
                    return prior,'not_modified'
                self.assertIsNone(prior)
                return {'etag':'"new"', 'releases':[]},'fetched'
            upgraded = collect(root,'expanded',NOW+timedelta(minutes=1),fetch=fetch)
            self.assertEqual(upgraded['repositories'], REPOSITORIES)
            self.assertEqual(set(saved_batch(root/'expanded')[1]), set(REPOSITORIES))

    def test_reserve_skips_primary_releases_and_checks_age_at_deadline(self):
        primary=release('pytorch','v2.0')
        aging=release('vllm','v2.0',age=5,body=OTHER)
        selected,rejected=ranked_pages(pages(pytorch=[primary],vllm=[aging]),NOW,
                                       exclude={primary['html_url']},
                                       needed_at=NOW+timedelta(days=3))
        self.assertFalse(selected)
        self.assertEqual(rejected,{'reserved_for_primary':1,'stale_by_deadline':1})
