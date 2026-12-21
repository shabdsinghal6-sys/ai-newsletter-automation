"""Read-only environment inventory. Run with python3 -I -B -S doctor.py."""
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def mac_info(key):
    """Run only fixed Apple system queries. No shell, environment dump or paths."""
    if key not in ('machdep.cpu.brand_string', 'hw.memsize'):
        raise ValueError('unsupported key')
    try:
        result = subprocess.run(['/usr/sbin/sysctl', '-n', key], env={'LC_ALL': 'C'},
                                timeout=3, capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return 'unknown'


def sqlite_check():
    try:
        import sqlite3
    except (ImportError, OSError):
        return {'sqlite_ok': False}
    try:
        db = sqlite3.connect(':memory:')
        try:
            db.execute('CREATE TABLE probe (n INTEGER PRIMARY KEY)')
            db.execute('INSERT INTO probe VALUES (?)', (1,))
            ok = db.execute('PRAGMA quick_check').fetchall() == [('ok',)]
            return {'sqlite': sqlite3.sqlite_version, 'sqlite_ok': ok}
        finally:
            db.close()
    except (sqlite3.Error, OSError, RuntimeError):
        return {'sqlite_ok': False}


def inspect():
    try:
        from zoneinfo import ZoneInfo
        ZoneInfo('Asia/Kolkata')
        timezone_ok = True
    except (ImportError, KeyError, OSError, ValueError):
        timezone_ok = False
    try:
        free = shutil.disk_usage(Path(__file__).parent).free // (1 << 30)
    except OSError:
        free = None
    info = dict(system=platform.system(), arch=platform.machine(),
                python=platform.python_version(), python_312_plus=sys.version_info >= (3, 12),
                free_GiB=free, kolkata_timezone=timezone_ok,
                tools_on_path={t: bool(shutil.which(t)) for t in
                               ('git', 'brew', 'ollama', 'launchctl')},
                model_inventory='not queried', deployment='unverified')
    info.update(sqlite_check())
    if sys.platform == 'darwin':
        info.update(macos=platform.mac_ver()[0], cpu=mac_info('machdep.cpu.brand_string'),
                    memory_bytes=mac_info('hw.memsize'))
    info['offline_prerequisites'] = bool(
        info['sqlite_ok'] and timezone_ok and info['python_312_plus']
        and sys.platform in ('linux', 'darwin'))
    return info


if __name__ == '__main__':
    print(json.dumps(inspect(), indent=2))
