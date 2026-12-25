"""Private macOS trigger, durable refresh checkpoints and a two-slot edition buffer."""
from datetime import datetime, timedelta, timezone
import plistlib
import re
import subprocess
import sys

from .private_edition import draft_job, verify_job
from .publication_history import check_baseline_history, history_key, read_history
from .release_collection import PAGE_SIZE, collect, ranked_snapshot, saved_batch, utc_timestamp
from .release_intake import checked_json, stage_intake
from .research import ROOT
from .schedule import slots
from .storage import atomic, digest, dump, folder, private

REFRESH = timedelta(hours=12)
RETRY = timedelta(hours=1)
FRESH_REVIEW = timedelta(hours=2)
MIN_FREE_PERCENT = 30
MIN_STORIES = 5
LABEL = 'com.shabdsinghal.ai-newsletter-private'
SERVER = 'llama-b13368/llama-b13368/llama-server'
SMALL = 'local-weights/qwen3-4b.gguf'
LARGE = 'local-weights/qwen3-8b.gguf'


def mac_resources():
    """Keep the existing memory floor for work on an awake Mac."""
    try:
        memory_data = subprocess.run(['/usr/bin/memory_pressure','-Q'],
                                     check=True,timeout=5,capture_output=True,text=True).stdout
        memory = re.search(r'System-wide memory free percentage: (\d+)%', memory_data)
        return dict(memory_ok=bool(memory and int(memory[1]) >= MIN_FREE_PERCENT))
    except (OSError, subprocess.SubprocessError):
        return dict(memory_ok=False)


def initial():
    return dict(version=1, sequence=0, slots=[], journal=[], pending=None,
                outcome='new', release_allowed=False)


def read_state(root):
    state = root/'state.json'
    if state.exists() or state.is_symlink():
        result = checked_json(state)
        if result['version'] != 1:
            raise ValueError('schedule state version')
        return result
    return initial()


def save_state(root, state):
    atomic(root/'state.json', dump(state)+'\n')


def event(state, now, action, **fields):
    state['journal'] = [*state['journal'][-79:], dict(at=now.isoformat(), action=action, **fields)]


def plist(root, rehearsal_args=()):
    flag = 'rehearsal' if rehearsal_args else 'live'
    label = LABEL+'.rehearsal' if rehearsal_args else LABEL
    out = folder(root/flag)
    for name in ('stdout.log','stderr.log'):
        path = out/name
        if not (path.exists() or path.is_symlink()):
            path.touch(mode=0o600,exist_ok=False)
        private(path)
    data = dict(Label=label, WorkingDirectory=str(ROOT),
                ProgramArguments=[sys.executable,'-B','-m','newsletter','schedule-tick',*rehearsal_args],
                RunAtLoad=True, Nice=10, Umask=0o077,
                StandardOutPath=str(out/'stdout.log'), StandardErrorPath=str(out/'stderr.log'))
    if not rehearsal_args:
        # launchd wakes the worker on the local clock. Python owns the Kolkata deadline calendar.
        data['StartCalendarInterval'] = {'Minute':5}
    path = out/(label+'.plist')
    atomic(path,plistlib.dumps(data).decode())
    return dict(label=label, path=str(path))


def active_slots(state, now):
    due_dates = [due.isoformat() for due in slots(now)]
    before = {slot['due']:slot for slot in state['slots']}
    for due, slot in before.items():
        if utc_timestamp(due) < now and slot.get('status') != 'reviewed_private':
            event(state, now, 'deadline_missed', due=due, previous_status=slot['status'])
    if before:
        last_due = max(utc_timestamp(due) for due in before)
        if slots(last_due+timedelta(seconds=1))[0] < now:
            event(state,now,'multiple_deadlines_elapsed',last_buffered=last_due.isoformat())
    result = []
    for position,due in enumerate(due_dates):
        slot = before.get(due,dict(due=due,status='needs_refresh'))
        if position==0 and slot.get('role')=='reserve':
            event(state,now,'reserve_rolled_forward',due=due)
            slot['refresh_required'] = True
        slot['role'] = ('primary','reserve')[position]
        result.append(slot)
    return result


def pending_refresh(state, now):
    old = state['pending']
    due = [slot['due'] for slot in state['slots']]
    if old and old['due']==due:
        event(state,now,'resume_refresh',refresh=old['id'])
        return old
    if old:
        event(state,now,'superseded_refresh',refresh=old['id'])
    next_at = state.get('next_refresh')
    if next_at and now > utc_timestamp(next_at)+timedelta(hours=1):
        event(state,now,'missed_refresh_recovery',scheduled_for=next_at)
    state['sequence'] += 1
    state['pending'] = dict(id=state['sequence'],due=due,work={})
    return state['pending']


def complete_intake(path):
    return (path/'intake.json').is_file() and (path/'source-review-template.json').is_file()


def refresh(state_root, workspace, state, now, days, cached_batch, published, recent, guarded_collect):
    pending = pending_refresh(state, now)
    if cached_batch is not None:
        batch = cached_batch
    else:
        batches = workspace/'release-batches'
        batch = batches/f'scheduled-{pending["id"]:06d}'
    save_state(state_root,state)
    if batch.exists():
        collected_at,_ = saved_batch(batch)
        if collected_at > now:
            raise ValueError('release batch is later than the scheduler clock')
    elif cached_batch is None:
        guarded_collect(batch, now)
    else:
        raise FileNotFoundError('rehearsal batch not found')

    intakes = folder(workspace/'release-intakes')
    excluded, reserved, primary_projects = set(), [], set()
    for slot in state['slots']:
        role = slot['role']
        deadline = utc_timestamp(slot['due'])
        preliminary = role == 'reserve' and deadline - now > FRESH_REVIEW
        chosen, ranking = ranked_snapshot(batch,days,published=published,exclude=excluded,
                                           per_project=PAGE_SIZE,needed_at=None if preliminary else deadline,
                                           priority_companies=True)
        if role == 'reserve':
            chosen.sort(key=lambda row: (
                preliminary and utc_timestamp(row['published_at'])+timedelta(days=days) < deadline,
                row['project'] in primary_projects))
        signature = digest(dump(dict(releases=[item['release'] for item in chosen],
                                     primary=reserved, history=history_key(published),
                                     editorial_target=MIN_STORIES, preliminary=preliminary)))
        retry_screen = slot.get('status') == 'screening_incomplete' and slot.get('batch') != batch.name
        if slot.get('fingerprint') != signature or retry_screen:
            if slot.get('intake'):
                event(state,now,'slot_intake_replaced',due=slot['due'],intake=slot['intake'],draft=slot.get('draft'))
            slot.update(fingerprint=signature, intake=None, draft=None, status='thin', candidate_count=0)
            slot.pop('draft_retry_after',None)
        if chosen and not slot.get('intake'):
            work = pending['work'].get(role)
            name = (work or {}).get('name')
            if not (name and complete_intake(intakes/name) and work['fingerprint']==signature):
                serial = (work or {}).get('attempt',0)+1
                name = f'{state_root.name}-{pending["id"]:06d}-{role}-{serial}'
                pending['work'][role] = dict(name=name,attempt=serial,fingerprint=signature)
                save_state(state_root,state)
                stage_intake(batch,intakes/name,days,workspace/SERVER,workspace/SMALL,
                             published=published,history=recent,selection=(chosen,ranking),reserved=reserved,
                             large=workspace/LARGE,target=MIN_STORIES,
                             preliminary_deadline=deadline if preliminary else None)
            slot['intake'] = name
            info = checked_json(intakes/name/'intake.json')
            slot['candidate_count'] = len(info['entries'])
            slot['status'] = 'awaiting_source_review' if slot['candidate_count']>=MIN_STORIES else 'thin'
            if info.get('editorial_screen',{}).get('status') == 'model_review_incomplete':
                slot['status'] = 'screening_incomplete'
            if info.get('deadline_recheck_required') and slot['candidate_count'] >= MIN_STORIES:
                slot['status'] = 'preliminary_needs_refresh'
        slot.update(refreshed_at=now.isoformat(), batch=batch.name, refresh_required=False)
        if role=='primary' and slot.get('intake'):
            entries = checked_json(intakes/slot['intake']/'intake.json')['entries']
            primary_projects.update(entries)
            excluded.update(row['url'] for row in entries.values())
            reserved.extend((row['url'],row['passages'][i])
                            for row in entries.values() for i in row['suggested_indices'])
        save_state(state_root,state)
    state.update(pending=None,next_refresh=(now+REFRESH).isoformat(),history_key=history_key(published))
    event(state,now,'buffer_refreshed',batch=batch.name,
          primary=state['slots'][0]['candidate_count'],reserve=state['slots'][1]['candidate_count'])
    save_state(state_root,state)


def advance_reviewed(state_root, workspace, state, now, published, resources):
    for slot in state['slots']:
        intake_name = slot.get('intake')
        if (not intake_name or slot.get('refresh_required') or slot.get('status') == 'preliminary_needs_refresh'
                or slot.get('candidate_count',0)<MIN_STORIES):
            continue
        intake = workspace/'release-intakes'/intake_name
        baseline = intake/'baseline'
        if not baseline.is_dir():
            continue
        check_baseline_history(baseline,published)
        name = slot.get('draft')
        drafts = folder(workspace/'private-editions')
        if not (name and (drafts/name/'review-template.json').is_file()):
            after = slot.get('draft_retry_after')
            if after and now < utc_timestamp(after):
                continue
            checks = resources()
            if not checks or not all(checks.values()):
                slot['status'] = 'claims_reviewed'
                event(state,now,'draft_deferred_resources',due=slot['due'])
                save_state(state_root,state)
                continue
            state['sequence'] += 1
            name = f'{state_root.name}-{state["sequence"]:06d}-draft'
            slot.update(draft=name,status='claims_reviewed')
            event(state,now,'draft_started',due=slot['due'],job=name)
            save_state(state_root,state)
            try:
                draft_job(drafts/name,intake/'cache',baseline,workspace/SERVER,workspace/SMALL,workspace/LARGE)
            except (OSError, ValueError, RuntimeError) as exc:
                slot.update(status='draft_retry_pending',draft_retry_after=(now+RETRY).isoformat())
                event(state,now,'draft_retry_pending',due=slot['due'],error=type(exc).__name__)
                save_state(state_root,state)
                continue
            slot.pop('draft_retry_after',None)
        if (drafts/name/'edition').is_dir():
            verify_job(drafts/name)
            slot['status'] = 'reviewed_private'
        else:
            slot['status'] = 'awaiting_editorial_review'
        save_state(state_root,state)


def tick(state_root, workspace, now, guarded_collect, *, cached_batch=None, days=7, resources=mac_resources):
    folder(state_root)
    state = read_state(state_root)
    pre = [slot['due'] for slot in state['slots']]
    if 'last_tick' in state and now < utc_timestamp(state['last_tick']):
        raise ValueError('schedule clock moved backwards')
    state['slots'] = active_slots(state,now)
    state['last_tick'] = now.isoformat()
    for slot in state['slots']:
        if slot.get('refreshed_at'):
            remaining = utc_timestamp(slot['due'])-now
            limit = FRESH_REVIEW if remaining <= FRESH_REVIEW else REFRESH
            if now-utc_timestamp(slot['refreshed_at'])>limit:
                slot['refresh_required'] = True
    save_state(state_root,state)
    checks = resources()
    state['resources'] = checks
    if not checks or not all(checks.values()):
        state.update(outcome='deferred_resources', resources=checks)
        save_state(state_root,state)
        return state
    if state.get('retry_after') and now < utc_timestamp(state['retry_after']):
        return state
    history_path = workspace/'publication-history.sqlite3'
    published,recent = read_history(history_path, datetime.now(timezone.utc))
    same_slots = pre == [s['due'] for s in state['slots']]
    next_at = utc_timestamp(state['next_refresh']) if 'next_refresh' in state else now
    imminent = any(slot.get('refreshed_at') and utc_timestamp(slot['due'])-now <= FRESH_REVIEW
                   and now-utc_timestamp(slot['refreshed_at']) >= RETRY for slot in state['slots'])
    try:
        changed_history = state.get('history_key') != history_key(published)
        needs_refresh = any(slot.get('refresh_required',not slot.get('refreshed_at')) for slot in state['slots'])
        if state['pending'] or not same_slots or now >= next_at or imminent or changed_history or needs_refresh:
            refresh(state_root,workspace,state,now,days,cached_batch,published,recent,guarded_collect)
        advance_reviewed(state_root,workspace,state,now,published,resources)
    except (OSError, ValueError, RuntimeError) as exc:
        state.update(outcome='retry_pending',retry_after=(now+RETRY).isoformat())
        event(state,now,'retry_pending',error=type(exc).__name__)
        save_state(state_root,state)
        return state
    state.pop('retry_after',None)
    state.update(outcome='private_preparation',release_allowed=False,
                 mode='cached_rehearsal' if cached_batch is not None else 'scheduled')
    save_state(state_root,state)
    return state
