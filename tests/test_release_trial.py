import unittest
from newsletter.release_trial import candidates, selected, INTERNAL


class ReleaseTrial(unittest.TestCase):
    def test_cap_and_order(self):
        self.assertEqual(selected([2,2,3,1,0,4],5),[2,3,1,0])
        for value in (-1,5,False):
            with self.assertRaises(ValueError):
                selected([value],5)

    def test_credit_section(self):
        text = ('## New Contributors\n* Someone made a useful contribution\n'
                '## Changes\n* Added browser support for Linux by @developer\n'
                '* @someone made their first contribution in #123')
        self.assertEqual(candidates(text),['Added browser support for Linux'])

    def test_internal_references(self):
        for value in ('[Evidence ID: 12]', '[2, 3]', 'source #2'):
            self.assertRegex(value, INTERNAL)
        self.assertNotRegex('The release supports a 4B model.', INTERNAL)

    def test_export_rejects_changed_evidence(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from newsletter.release_trial import reviewed_export

        with TemporaryDirectory() as folder:
            root = Path(folder)
            def save(name, value):
                path = root / name
                path.write_text(json.dumps(value))
                return path
            card = dict(tag='v1.0.0', date='2026-12-19', url='fixture',
                        fact='Headless sign-in skips the browser.')
            save('evidence.json', [card])
            save('coverage.json', 'Fixture')
            cache = save('cache.json', [dict(draft=False, prerelease=False, html_url='fixture',
                         tag_name=card['tag'], published_at=card['date'], body=card['fact'])])
            claim = dict(text='Headless sign-in skips the browser.', verdict='supported',
                         sources=[dict(index=0, passage='different passage')])
            review = save('review.json', dict(subject=claim))
            with self.assertRaisesRegex(ValueError, 'evidence changed'):
                reviewed_export(root, cache, review)
            self.assertFalse((root / 'edition.json').exists())
