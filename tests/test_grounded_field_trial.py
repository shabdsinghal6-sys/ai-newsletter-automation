import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from newsletter.grounded_field_trial import acceptable_steps, draft_exercise, extract, render


class GroundedFieldTrial(unittest.TestCase):
    def test_draft_uses_reviewed_topic_for_new_source(self):
        story = dict(project='pydantic-ai', heading='Tool choice support',
                     claims=[dict(sentence='The SDK falls back after a rejected forced tool choice.')],
                     exercise_topic='Compare tool choice with a local test double.')
        steps = [f'Record observation {i} while keeping the input and settings fixed in the same fixture.'
                 for i in range(11)]

        def generate(prompt, *args, **kwargs):
            self.assertIn(story['exercise_topic'], prompt)
            return {'steps':steps}

        with TemporaryDirectory() as directory:
            self.assertEqual(draft_exercise(generate, story, Path(directory)), steps)

    def test_extraction_requires_every_verified_reference(self):
        replies = iter([{'references': [[0]]}, {'references': [[0, 1]]}])
        story = dict(project='fixture', claims=[dict(sentence='Both platforms are supported.', passage_indices=[0, 1])])
        self.assertEqual(extract(lambda *a, **k: next(replies), story, ['first', 'second']), [[0, 1]])

    def test_exercises_reject_citations_and_non_imperative_openings(self):
        steps = [
            f'Record a distinct observation for scenario {i} by keeping the inputs and settings fixed during a short repeatable trial.'
            for i in range(8)
        ]
        self.assertTrue(acceptable_steps(steps))
        self.assertFalse(acceptable_steps([*steps[:-1], steps[-1] + ' [1]']))
        self.assertFalse(acceptable_steps([*steps[:-1], 'The project always improves on the baseline.']))

    def test_underlength_edition_stays_blocked(self):
        with self.assertRaisesRegex(ValueError, 'length gate failed'):
            render([], {'first': '2026-12-01', 'last': '2026-12-02'})
