from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from newsletter.grounded_field_trial import REPOSITORIES
from newsletter.release_intake import review_sources
from newsletter.research import load
from newsletter.storage import atomic, digest, dump


class ReleaseIntake(unittest.TestCase):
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
