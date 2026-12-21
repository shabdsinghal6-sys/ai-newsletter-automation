from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from audit import inspect
from doctor import inspect as diagnostic


class Release(TestCase):
    def test_credential(self):
        with TemporaryDirectory() as root:
            path=Path(root)/'file.txt'
            path.write_text('gh'+'p_'+'x'*30)
            with self.assertRaisesRegex(ValueError,'possible credential'):
                inspect(path)

    def test_import(self):
        with TemporaryDirectory() as root:
            path=Path(root)/'file.py'
            path.write_text('import unreviewed_dependency')
            with self.assertRaisesRegex(ValueError,'unreviewed import'):
                inspect(path)

    def test_diagnostic(self):
        report=diagnostic()
        self.assertTrue(report['sqlite_ok'])
        self.assertNotIn('username',report)
        self.assertEqual(report['deployment'],'unverified')
