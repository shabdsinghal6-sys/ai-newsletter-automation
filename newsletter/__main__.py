"""Run with python3 -B -m newsletter demo [--dry-run]."""
import argparse
import fcntl
import os
import sqlite3
import sys
from contextlib import contextmanager
from datetime import datetime
from .editorial import draft, render
from .research import ROOT, MAX_AGE, load, rank
from .schedule import slots
from .storage import store, save, export, dump, folder, private, verify_latest

CLOCK = datetime.fromisoformat('2026-12-21T07:30:00+05:30')


def prepare(db):
    ledger = load(ROOT/'config/ledger.json')
    used = {r[0] for r in db.execute('SELECT event FROM history')}
    candidates, reasons = rank(load(ROOT/'fixtures/articles.json'), ledger,
                               load(ROOT/'config/sources.json'), CLOCK, used)
    due, following = slots(CLOCK)
    selected = candidates[:6]
    issue, routes = draft(selected,ledger)
    preview = render(issue)
    buffer = [r for r in candidates[6:12] if all(
        following-datetime.fromisoformat(e['date']) <= MAX_AGE for e in r['evidence'])]
    queue = dict(status='preliminary',due=following.isoformat(),refresh_required=True,
                 evidence=buffer,issue=draft(buffer,ledger)[0] if buffer else None)
    words = len(preview['edition.txt'].split())
    qa = dict(mode='fictional',as_of=CLOCK.isoformat(),due=due.isoformat(),
              stories=len(selected),rejections=reasons,routes=routes,
              buffer_stories=len(buffer),word_count=words,status='preliminary',
              release_allowed=False,model='scripted',links='syntax only',
              holds=['fictional sources','model benchmark pending','manual review pending',
                     'real source refresh pending'])
    if not 1000 <= words <= 1400:
        qa['holds'].append('outside estimated 5–7 minute reading range')
    if len(buffer)<5:
        qa['holds'].append('thin buffer')
    return dict(preview=preview,internal={'evidence.json':dump(selected),
                'qa.json':dump(qa),'buffer.json':dump(queue)}),qa


@contextmanager
def lock(root):
    if root is None:
        yield
        return
    path = folder(root)/'job.lock'
    fd = os.open(path,os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'r+') as handle:
        private(path)
        fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield


def run(root):
    with lock(root),store(root) as db:
        payload,qa = prepare(db)
        version,status = save(db,payload)
        if root is not None:
            export(root,version,payload)
        return dict(stories=qa['stories'],buffer=qa['buffer_stories'],
                    release_allowed=False,mode='dry-run' if root is None else status,
                    version=version,holds=qa['holds'])


def main():
    parser=argparse.ArgumentParser(description='Fictional data only. No delivery.')
    parser.add_argument('command',choices=['demo', 'verify'])
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    os.umask(0o077)
    try:
        if args.command == 'verify':
            if args.dry_run:
                parser.error('use --dry-run with demo only')
            print(dump(verify_latest(ROOT / 'runtime')))
        else:
            print(dump(run(None if args.dry_run else ROOT/'runtime')))
    except (OSError,ValueError,TypeError,KeyError,sqlite3.Error,RecursionError,OverflowError) as exc:
        print('BLOCKED / '+type(exc).__name__+' / check fixtures and private storage',file=sys.stderr)
        return 1
    return 0


if __name__=='__main__':
    sys.exit(main())
