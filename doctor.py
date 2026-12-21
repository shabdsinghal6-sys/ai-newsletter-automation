"""Offline environment inventory. No shell or network access. Run with -I -B -S."""
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def mac_info(key):
    # Fixed Apple executable and fixed sysctl keys. No paths or stderr in report.
    if key not in ('machdep.cpu.brand_string', 'hw.memsize'):
        raise ValueError('unsupported key')
    try:
        return subprocess.run(['/usr/sbin/sysctl', '-n', key], env={'LC_ALL': 'C'},
                              timeout=3, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return 'unknown'


def inspect():
    mac = sys.platform == 'darwin'
    info = dict(system=platform.system(), arch=platform.machine(),
                python=platform.python_version(), python_312_plus=sys.version_info >= (3, 12),
                free_GiB=shutil.disk_usage(Path(__file__).parent).free // (1 << 30),
                tools_on_path={t: bool(shutil.which(t)) for t in
                               ('git', 'brew', 'ollama', 'launchctl')},
                model_inventory='not queried', deployment='unverified')
    try:
        import sqlite3
        db = sqlite3.connect(':memory:')
        try:
            db.execute('CREATE TABLE probe (n INTEGER PRIMARY KEY)')
            db.execute('INSERT INTO probe VALUES (?)', (1,))
            info['sqlite'] = sqlite3.sqlite_version
            info['sqlite_ok'] = db.execute('PRAGMA quick_check').fetchall() == [('ok',)]
        finally:
            db.close()
    except (ImportError, OSError, RuntimeError):
        info['sqlite_ok'] = False
    if mac:
        info.update(macos=platform.mac_ver()[0], cpu=mac_info('machdep.cpu.brand_string'),
                    memory_bytes=mac_info('hw.memsize'))
    return info


if __name__ == '__main__':
    print(json.dumps(inspect(), indent=2))
