"""Owner-confirmed publication history, separate from drafts and preview exports."""
from contextlib import closing, contextmanager
from datetime import datetime, timedelta, timezone
import os
import sqlite3

from .release_sources import PROJECTS_BY_REPOSITORY, valid_release_tag
from .release_collection import utc_timestamp
from .research import load
from .storage import digest, dump, folder, private, verify_latest

RECENT_DAYS = 60
MAX_RECENT = 96


@contextmanager
def connect(path, write=False):
    if write:
        folder(path.parent)
        try:
            os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
        except FileExistsError:
            pass
    private(path)
    location = path.resolve().as_uri() + ('?mode=rw' if write else '?mode=ro')
    with closing(sqlite3.connect(location, uri=True, timeout=2)) as db:
        db.execute('PRAGMA trusted_schema=OFF')
        if write:
            db.execute('''CREATE TABLE IF NOT EXISTS published_releases (
                url TEXT PRIMARY KEY, fact TEXT NOT NULL, published_at TEXT NOT NULL,
                job TEXT NOT NULL, version INTEGER NOT NULL)''')
        yield db


def read_history(path, now):
    try:
        private(path)
    except FileNotFoundError:
        return set(), []
    with connect(path) as db:
        urls = {url for (url,) in db.execute('SELECT url FROM published_releases WHERE published_at <= ?',
                                          (now.isoformat(),))}
        since = now-timedelta(days=RECENT_DAYS)
        recent = db.execute(
            'SELECT url,fact FROM published_releases WHERE published_at BETWEEN ? AND ? '
            'ORDER BY published_at DESC,url LIMIT ?', (since.isoformat(), now.isoformat(), MAX_RECENT)
        ).fetchall()
    return urls, recent


def history_key(urls):
    return digest(dump(sorted(urls)))


def check_baseline_history(baseline, urls):
    ledger = load(baseline/'claim-review.json')
    if ledger.get('history_key', history_key(urls)) != history_key(urls):
        raise ValueError('publication history changed; refresh the ranked intake')
    if any(story['url'] in urls for story in ledger['stories']):
        raise ValueError('source release is already in publication history')


def approved_url(url):
    base, separator, tag = url.rpartition('/releases/tag/')
    project = PROJECTS_BY_REPOSITORY.get(base.removeprefix('https://github.com/'))
    return bool(separator and base.startswith('https://github.com/') and project
                and valid_release_tag(project, tag))


def record_publication(path, job, version, confirmation, now=None):
    now = datetime.now(timezone.utc) if now is None else now
    when = utc_timestamp(confirmation)
    if when > now:
        raise ValueError('publication time is in the future')
    private(job, True)
    output = job/'edition'
    if verify_latest(output)['version'] != version:
        raise ValueError('publication version does not match the verified export')
    issue = load(output/'outputs'/f'v{version:04d}'/'preview'/'edition.json')
    entries = []
    for story in issue['stories']:
        fact = story['fact']
        if len(story['links']) != 1 or not approved_url(story['links'][0]) or not 1 <= len(fact) <= 2000:
            raise ValueError('publication record must match the approved source layout')
        entries.append((story['links'][0], fact, when.isoformat(), job.name, version))
    if not entries:
        raise ValueError('no verified stories to record')
    with connect(path, write=True) as db, db:
        db.execute('BEGIN IMMEDIATE')
        added = 0
        for url, fact, published_at, job_name, recorded_version in entries:
            row = db.execute('SELECT fact,published_at,job,version FROM published_releases WHERE url=?',
                             (url,)).fetchone()
            expected = (fact, published_at, job_name, recorded_version)
            if row is not None:
                if row != expected:
                    raise ValueError('release already belongs to a different publication record')
                continue
            db.execute('INSERT INTO published_releases VALUES (?,?,?,?,?)', (url,*expected))
            added += 1
    return dict(status='publication_history_recorded', version=version, added=added)
