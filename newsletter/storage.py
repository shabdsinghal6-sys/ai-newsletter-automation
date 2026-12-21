"""Private fixture state. An existing damaged store is never silently replaced."""
import hashlib
import json
import os
import sqlite3
import stat
import tempfile
from contextlib import contextmanager, closing
from pathlib import Path


def dump(obj):
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def private(path, directory=False):
    st = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    if (not kind(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o077
            or (not directory and st.st_nlink != 1)):
        raise PermissionError('unsafe path')


def folder(path):
    path.mkdir(mode=0o700,exist_ok=True)
    private(path,True)
    return path


def atomic(path, text):
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)


def verify(db):
    if db.execute('PRAGMA integrity_check').fetchall()!=[('ok',)]:
        raise ValueError('corrupt store')
    for fingerprint, payload in db.execute('SELECT fingerprint, payload FROM snapshots'):
        if digest(payload)!=fingerprint:
            raise ValueError('changed snapshot')


@contextmanager
def store(root=None):
    path = ':memory:'
    new = True
    if root is not None:
        path = folder(root)/'demo.sqlite3'
        try:
            os.close(os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600))
        except FileExistsError:
            new = False
        private(path)
        if not new and path.stat().st_size == 0:
            raise ValueError('empty store')
    with closing(sqlite3.connect(path,timeout=2)) as db:
        db.execute('PRAGMA trusted_schema=OFF')
        db.execute('PRAGMA foreign_keys=ON')
        if new:
            db.executescript('''BEGIN IMMEDIATE;
            CREATE TABLE snapshots(version INTEGER PRIMARY KEY, fingerprint TEXT UNIQUE NOT NULL,
              payload TEXT NOT NULL);
            CREATE TABLE jobs(id INTEGER PRIMARY KEY, version INTEGER REFERENCES snapshots(version),
              result TEXT NOT NULL);
            CREATE TABLE history(event TEXT PRIMARY KEY, issue TEXT NOT NULL);
            PRAGMA user_version=1;
            COMMIT;''')
        if db.execute('PRAGMA user_version').fetchone()!=(1,):
            raise ValueError('store version')
        verify(db)
        yield db


def save(db, payload):
    body = dump(payload)
    fingerprint = digest(body)
    with db:
        db.execute('BEGIN IMMEDIATE')
        found = db.execute('SELECT version FROM snapshots WHERE fingerprint=?',(fingerprint,)).fetchone()
        if found:
            version, status = found[0], 'reused'
        else:
            version = db.execute('INSERT INTO snapshots(fingerprint,payload) VALUES (?,?)',
                                 (fingerprint,body)).lastrowid
            status = 'created'
        db.execute('INSERT INTO jobs(version,result) VALUES (?,?)',(version,status))
    return version,status


def export(root,version,payload):
    target = folder(folder(root/'outputs')/f'v{version:04d}')
    marker = target/'COMPLETE'
    marker.unlink(missing_ok=True)
    for area in ('preview','internal'):
        out = folder(target/area)
        for name, content in payload[area].items():
            if name not in {'edition.html','edition.txt','edition.json','evidence.json','qa.json','buffer.json'}:
                raise ValueError('unexpected output')
            atomic(out/name,content)
    atomic(marker,digest(dump(payload))+'\n')
    return target


def backup(db, dest):
    """Fictional data only. Never overwrite a backup or a live database."""
    verify(db)
    os.close(os.open(dest,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600))
    try:
        with closing(sqlite3.connect(dest)) as target:
            db.backup(target)
            verify(target)
    except BaseException:
        dest.unlink(missing_ok=True)
        raise
