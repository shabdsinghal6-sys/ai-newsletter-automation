import unittest

from newsletter.grounded_field_trial import acceptable_steps, extract, render


class GroundedFieldTrial(unittest.TestCase):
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
