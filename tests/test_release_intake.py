from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from newsletter.release_sources import LEGACY_REPOSITORIES as REPOSITORIES
from newsletter.release_intake import refill_candidates, review_sources, stage_intake
from newsletter.research import load
from newsletter.storage import atomic, digest, dump


class ReleaseIntake(unittest.TestCase):
    def test_unusable_model_responses_try_the_remaining_candidates(self):
        projects = list(REPOSITORIES)
        rows = [dict(project=project, release=dict(html_url=f'url/{index}'),
                     passages=[f'Runtime behavior for case {index} is documented.'])
                for index, project in enumerate(projects)]

        @contextmanager
        def server(binary, weights, log):
            def generate(prompt, schema, **kwargs):
                if 'same_change' in schema['properties']:
                    return {'same_change':False}
                if 'indices' in schema['properties']:
                    return {'indices':[99 if 'case 0 ' in prompt else 0]}
                return {} if 'case 1 ' in prompt else {'eligible':True}
            yield generate

        with TemporaryDirectory() as directory, patch('newsletter.release_intake.model_server', server):
            root = Path(directory)
            retained, _, screen = refill_candidates(rows, 5, root, None, None, None, (), ())
            self.assertEqual([row['project'] for row in retained], projects[2:])
            self.assertEqual(screen['status'], 'candidate_target_met')
            self.assertEqual(screen['unavailable'], [
                {'url':'url/0','stage':'evidence'}, {'url':'url/1','stage':'editorial'}])
            _, _, incomplete = refill_candidates(rows[:-1], 5, root, None, None, None, (), ())
            self.assertEqual(incomplete['status'], 'model_review_incomplete')

    def test_editorial_rejections_refill_without_duplicate_or_approval(self):
        projects = list(REPOSITORIES)
        attempted = []
        selected = []
        for index, project in enumerate(projects + projects[1:2]):
            number = 0 if index == 5 else index
            passage = f'Runtime behavior for case {number} is documented.'
            url = f'https://github.com/{REPOSITORIES[project]}/releases/tag/v{index}'
            selected.append(dict(project=project, release=dict(html_url=url), passages=[passage],
                                 published_at='2026-12-20T00:00:00+00:00'))
        ranking = dict(eligible=len(selected), ranking=[
            dict(project=row['project'], url=row['release']['html_url']) for row in selected])

        @contextmanager
        def server(binary, weights, log):
            def generate(prompt, schema, **kwargs):
                if 'indices' in schema['properties']:
                    return {'indices':[0]}
                if 'same_change' in schema['properties']:
                    return {'same_change':False}
                case = next(index for index in range(8) if f'case {index} ' in prompt)
                attempted.append(case)
                return {'eligible':case not in (1, 2)}
            yield generate

        with TemporaryDirectory() as directory, patch('newsletter.release_intake.model_server', server):
            root = Path(directory)/'intake'
            deadline = datetime(2026,12,28,tzinfo=timezone.utc)
            stage_intake(None, root, 7, None, None, large=Path('8b'), selection=(selected,ranking),
                         preliminary_deadline=deadline)
            result = load(root/'intake.json')
            self.assertEqual(attempted, [0, 1, 2, 3, 4, 6, 7])
            self.assertEqual(len(result['entries']), 5)
            self.assertEqual(result['entries'][projects[1]]['url'], selected[-1]['release']['html_url'])
            self.assertEqual(len(result['semantic']['suppressed']), 1)
            self.assertEqual(result['editorial_screen']['waves'], 3)
            review = root/'source-review-template.json'
            self.assertEqual(load(review)['status'], 'pending')
            self.assertTrue(load(review)['deadline_recheck_required'])
            atomic(review,dump(load(review)|{'status':'reviewed'}))
            with self.assertRaisesRegex(ValueError,'fresh intake before source approval'):
                review_sources(root,review)
            self.assertFalse((root/'baseline').exists())

    def test_review_gates_baseline_and_remaps_only_cited_passages(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            cache=root/'cache'
            cache.mkdir(mode=0o700)
            keep='The release adds a documented runtime feature for local inference.'
            skip='The release fixes a separate tooling issue reported by contributors.'
            entries, stories, ranks = {}, [], []
            for i,(project, repo) in enumerate(list(REPOSITORIES.items())[:5],1):
                url=f'https://github.com/{repo}/releases/tag/v1.0.0'
                release=dict(id=i, html_url=url, tag_name='v1.0.0', body=skip+'\n'+keep,
                             published_at='2026-12-20T09:00:00Z', draft=False, prerelease=False)
                atomic(cache/(project+'.json'), dump(release))
                entries[project]=dict(url=url,release_digest=digest(dump(release)),passages=[skip,keep])
                ranks.append(dict(project=project))
                stories.append(dict(project=project,heading='A runtime feature',exercise_topic='Compare local inference.',
                                    claims=[dict(sentence=keep,passage_indices=[1])]))
            proposal=dict(entries=entries, ranking={'ranking':ranks})
            atomic(root/'intake.json',dump(proposal))
            decision=root/'review.json'
            form=dict(status='pending',intake_digest=digest(dump(proposal)),stories=stories[::-1])
            atomic(decision,dump(form))
            with self.assertRaisesRegex(ValueError, 'editor must review'):
                review_sources(root,decision)
            self.assertFalse((root/'baseline').exists())
            atomic(decision,dump(form|{'status':'reviewed','intake_digest':'stale'}))
            with self.assertRaisesRegex(ValueError, 'editor must review'):
                review_sources(root,decision)
            first=next(iter(entries))
            entries[first]['blocked_indices']=[1]
            atomic(root/'intake.json',dump(proposal))
            atomic(decision,dump(form|{'status':'reviewed','intake_digest':digest(dump(proposal))}))
            with self.assertRaisesRegex(ValueError, 'suppressed duplicate'):
                review_sources(root,decision)
            self.assertFalse((root/'baseline').exists())
            entries[first].pop('blocked_indices')
            atomic(root/'intake.json',dump(proposal))
            atomic(decision,dump(form|{'status':'reviewed'}))
            self.assertEqual(review_sources(root,decision)['claims'],5)
            baseline=load(root/'baseline/claim-review.json')
            evidence=load(root/'baseline/evidence.json')
            self.assertEqual([s['project'] for s in baseline['stories']], list(entries))
            self.assertTrue(all(s['claims'][0]['passage_indices']==[0] for s in baseline['stories']))
            self.assertTrue(all(e['passages']==[keep] for e in evidence.values()))
