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

    def test_database_error_is_redacted(self):
        import sqlite3
        from unittest.mock import patch
        with patch('sqlite3.connect', side_effect=sqlite3.DatabaseError('sensitive local path')):
            result = diagnostic()
        self.assertFalse(result['sqlite_ok'])
        self.assertNotIn('sensitive local path', str(result))
        self.assertFalse(result['offline_prerequisites'])

    def test_timezone_unavailable(self):
        from unittest.mock import patch
        with patch('zoneinfo.ZoneInfo', side_effect=KeyError):
            result = diagnostic()
        self.assertFalse(result['kolkata_timezone'])
        self.assertFalse(result['offline_prerequisites'])

    def test_mac_commands_are_fixed(self):
        from doctor import mac_info
        from unittest.mock import patch
        with patch('subprocess.run', side_effect=OSError) as command:
            self.assertEqual(mac_info('hw.memsize'), 'unknown')
            with self.assertRaises(ValueError):
                mac_info('other')
            self.assertEqual(command.call_count, 1)
            self.assertEqual(command.call_args.args[0], ['/usr/sbin/sysctl', '-n', 'hw.memsize'])
