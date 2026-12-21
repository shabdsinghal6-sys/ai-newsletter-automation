import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from newsletter.private_edition import export_job, review_template, verify_draft, verify_job
from newsletter.storage import atomic, dump


class PrivateEdition(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.job = Path(workspace.name)
        self.review = self.job/'review.json'
        steps = [
            f'Record the measurements for scenario {i} and preserve the input and configuration with the results.'
            for i in range(9)
        ]
        self.draft = dict(coverage={'first':'2026-12-14', 'last':'2026-12-19'}, stories=[
            dict(project=f'fixture-{i}', heading=f'Fixture release {i}',
                 claims=[dict(sentence='The fixture release records a change.')], steps=steps,
                 url=f'https://github.com/example/fixture/releases/tag/v{i}.0.0')
            for i in range(7)
        ])
        mock = patch('newsletter.private_edition.verify_draft', return_value=(self.draft, {}))
        mock.start()
        self.addCleanup(mock.stop)

    def write_decision(self, **changes):
        atomic(self.review, dump(review_template(self.draft) | changes))

    def test_pending_and_stale_reviews_create_no_export(self):
        self.write_decision()
        with self.assertRaisesRegex(ValueError, 'independent editorial review required'):
            export_job(self.job, self.job, self.job, self.review)
        self.write_decision(status='reviewed', draft_digest='stale')
        with self.assertRaisesRegex(ValueError, 'review does not match'):
            export_job(self.job, self.job, self.job, self.review)
        self.assertFalse((self.job/'edition').exists())

    def test_reviewed_export_is_private_and_verifiable(self):
        self.write_decision(status='reviewed')
        result = export_job(self.job, self.job, self.job, self.review)
        self.assertEqual(result['claims'], 7)
        self.assertFalse(result['release_allowed'])
        self.assertTrue(verify_job(self.job)['export_matches_database'])
        output = self.job/'edition/outputs/v0001'
        self.assertIn('PRIVATE REVIEW COPY', (output/'preview/edition.html').read_text())
        self.assertNotIn('draft_digest', (output/'preview/edition.json').read_text())
        atomic(output/'preview/edition.txt', 'unreviewed edit')
        with self.assertRaisesRegex(ValueError, 'changed export'):
            verify_job(self.job)

    def test_staged_exercise_topic_cannot_change_after_baseline_review(self):
        baseline = self.draft | {'stories':[dict(story, exercise_topic='An approved local test.')
                                            for story in self.draft['stories']]}
        staged = self.draft | {'release_allowed':False, 'inference_backend':'llama.cpp'}
        atomic(self.job/'draft-ledger.json', dump(staged))
        atomic(self.job/'evidence.json', dump({}))
        with patch('newsletter.private_edition.grounded.checked_sources', return_value=({}, baseline)):
            with self.assertRaisesRegex(ValueError, 'reviewed facts changed'):
                verify_draft(self.job, self.job, self.job)
