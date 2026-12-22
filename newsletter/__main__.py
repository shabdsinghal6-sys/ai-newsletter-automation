"""Run the newsletter pipeline with python3 -B -m newsletter --help."""
import argparse
import fcntl
import os
import sqlite3
import sys
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from .editorial import draft, render
from .mac_schedule import plist as schedule_plist, read_state, tick as schedule_tick
from .research import ROOT, KEY, MAX_AGE, load, rank
from .private_edition import draft_job, export_job, verify_job
from .publication_history import check_baseline_history, read_history, record_publication
from .release_collection import DEFAULT_AGE, collect, ranked_snapshot, utc_timestamp
from .release_intake import review_sources, stage_intake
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
    parser = argparse.ArgumentParser(description='Generate or verify local newsletter previews.')
    commands = parser.add_subparsers(dest='command', required=True)
    demo = commands.add_parser('demo', help='Run the fictional fixture pipeline')
    demo.add_argument('--dry-run', action='store_true')
    commands.add_parser('verify', help='Verify the most recent fictional demo export')

    runtime = ROOT/'runtime'
    draft_parser = commands.add_parser('private-draft', help='Draft from the cached releases using local Qwen3')
    export_parser = commands.add_parser('private-export', help='Export a reviewed private draft')
    verify_parser = commands.add_parser('private-verify', help='Verify a private export against its database')
    for command in (draft_parser, export_parser, verify_parser):
        command.add_argument('job', help='A short job name, such as mac-private-test')
    for command in (draft_parser, export_parser):
        command.add_argument('--cache', type=Path, default=runtime/'field-edition')
        command.add_argument('--baseline', type=Path, default=runtime/'field-edition-rerun')
    draft_parser.add_argument('--server', type=Path, default=runtime/'llama-b13368/llama-b13368/llama-server')
    draft_parser.add_argument('--small', type=Path, default=runtime/'local-weights/qwen3-4b.gguf')
    draft_parser.add_argument('--large', type=Path, default=runtime/'local-weights/qwen3-8b.gguf')
    export_parser.add_argument('--review', type=Path, required=True)

    collector = commands.add_parser('collect-releases', help='Refresh the seven approved public release feeds')
    collector.add_argument('job', metavar='batch')
    ranker = commands.add_parser('rank-releases', help='Rank a saved release batch locally')
    ranker.add_argument('job', metavar='batch')
    ranker.add_argument('--max-age-days', type=int, default=DEFAULT_AGE)
    ranker.add_argument('--since-batch')
    extractor = commands.add_parser('extract-releases', help='Propose source passages with Qwen3 4B')
    extractor.add_argument('job', metavar='intake')
    extractor.add_argument('--batch', required=True)
    extractor.add_argument('--max-age-days', type=int, default=DEFAULT_AGE)
    extractor.add_argument('--since-batch')
    extractor.add_argument('--server', type=Path, default=runtime/'llama-b13368/llama-b13368/llama-server')
    extractor.add_argument('--small', type=Path, default=runtime/'local-weights/qwen3-4b.gguf')
    sources = commands.add_parser('review-sources', help='Save an independently reviewed claim baseline')
    sources.add_argument('job', metavar='intake')
    sources.add_argument('--review', type=Path, required=True)

    publication = commands.add_parser('record-publication', help='Record an externally published, verified edition')
    publication.add_argument('job')
    publication.add_argument('--version', required=True, type=int)
    publication.add_argument('--published-at', required=True, help='ISO timestamp with timezone')
    for command in (ranker, extractor, sources, draft_parser, export_parser, publication):
        command.add_argument('--publication-history', type=Path, default=runtime/'publication-history.sqlite3')

    scheduled = commands.add_parser('schedule-tick', help='Prepare the upcoming private edition and reserve')
    setup = commands.add_parser('schedule-config', help='Generate the macOS LaunchAgent configuration')
    status = commands.add_parser('schedule-status', help='Read private scheduler state')
    for command in (scheduled, setup, status):
        command.add_argument('--rehearsal', help='An isolated private rehearsal name')
    for command in (scheduled, setup):
        command.add_argument('--at', help='A timezone-qualified rehearsal time')
        command.add_argument('--batch', help='An existing private release batch for rehearsal')
        command.add_argument('--max-age-days', type=int, default=DEFAULT_AGE)

    args = parser.parse_args()
    os.umask(0o077)
    try:
        if args.command == 'verify':
            result = verify_latest(runtime)
        elif args.command == 'demo':
            result = run(None if args.dry_run else runtime)
        elif args.command in ('schedule-tick', 'schedule-config', 'schedule-status'):
            if args.rehearsal and (len(args.rehearsal)>20 or not KEY.fullmatch(args.rehearsal)):
                parser.error('use a short rehearsal name with lowercase letters, digits or hyphens')
            folder(runtime)
            scheduler = folder(runtime/'schedule')
            state = scheduler/(f'test-{args.rehearsal}' if args.rehearsal else 'live')
            if args.command == 'schedule-status':
                result = read_state(state)
            else:
                if args.rehearsal and (not args.at or not args.batch or not KEY.fullmatch(args.batch)):
                    parser.error('rehearsals need --at and an existing --batch name')
                if not args.rehearsal and (args.at or args.batch or args.max_age_days != DEFAULT_AGE):
                    parser.error('time, batch, and age overrides are rehearsal-only')
                if not 1 <= args.max_age_days <= 60:
                    parser.error('choose a window of one to sixty days')
                if args.rehearsal:
                    now = utc_timestamp(args.at)
                    cached = runtime/'release-batches'/args.batch
                    extra = ['--rehearsal',args.rehearsal,'--at',args.at,'--batch',args.batch,
                             '--max-age-days',str(args.max_age_days)]
                else:
                    now, cached, extra = datetime.now(timezone.utc), None, ()
                if args.command == 'schedule-config':
                    result = schedule_plist(scheduler,extra)
                else:
                    def do_collect(batch, clock):
                        with lock(batch.parent):
                            return collect(batch.parent,batch.name,clock)
                    with lock(runtime/'private-editions'), lock(state):
                        override = {'resources':lambda: {'cached_rehearsal':True}} if args.rehearsal else {}
                        result = schedule_tick(state,runtime,now,do_collect,cached_batch=cached,
                                               days=args.max_age_days,**override)
        else:
            if not KEY.fullmatch(args.job):
                parser.error('use lowercase letters, digits and hyphens for the job name')
            batches = runtime/'release-batches'
            since = getattr(args, 'since_batch', None)
            if since is not None and not KEY.fullmatch(since):
                parser.error('invalid comparison batch name')
            previous = batches/since if since else None
            parent = runtime/'private-editions'
            job = parent/args.job
            history_path = getattr(args, 'publication_history', None)
            now = datetime.now(timezone.utc)
            if args.command == 'collect-releases':
                folder(runtime)
                with lock(batches):
                    result = collect(batches, args.job, datetime.now(timezone.utc))
            elif args.command == 'rank-releases':
                published, _ = read_history(history_path, now)
                _, result = ranked_snapshot(batches/args.job, args.max_age_days, previous, published)
            elif args.command == 'record-publication':
                with lock(parent):
                    result = record_publication(history_path, job, args.version, args.published_at, now)
            elif args.command in ('extract-releases', 'review-sources'):
                intake = folder(runtime/'release-intakes')/args.job
                with lock(parent):
                    published, recent = read_history(history_path, now)
                    if args.command == 'extract-releases':
                        if not KEY.fullmatch(args.batch):
                            parser.error('invalid collection batch name')
                        result = stage_intake(batches/args.batch, intake, args.max_age_days,
                                              args.server, args.small, previous, published, recent)
                    else:
                        result = review_sources(intake, args.review, published)
            elif args.command == 'private-verify':
                private(parent, True)
                result = verify_job(job)
            else:
                folder(runtime)
                with lock(parent):
                    published, _ = read_history(history_path, now)
                    check_baseline_history(args.baseline, published)
                    if args.command == 'private-draft':
                        result = draft_job(job, args.cache, args.baseline, args.server, args.small, args.large)
                    else:
                        result = export_job(job, args.cache, args.baseline, args.review)
        print(dump(result))
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, sqlite3.Error,
            RecursionError, OverflowError) as exc:
        print('BLOCKED / '+type(exc).__name__+' / check inputs, review status and private storage', file=sys.stderr)
        return 1
    return 0


if __name__=='__main__':
    sys.exit(main())
