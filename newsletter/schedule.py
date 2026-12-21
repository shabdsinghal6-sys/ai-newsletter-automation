"""Pure simulation. No background process, external service or power changes."""
from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo

IST = ZoneInfo('Asia/Kolkata')


def slots(clock):
    if clock.tzinfo is None:
        raise ValueError('need timezone')
    local = clock.astimezone(IST)
    days = (local.date()+timedelta(days=n) for n in range(9))
    dates = [datetime.combine(day,time(8),IST) for day in days if day.weekday() in (0,3)]
    return [d for d in dates if d >= local][:2]


def availability(clock, due, *, awake, online, idle, charging, free_mib, minimum=4096):
    if clock.tzinfo is None or due.tzinfo is None:
        raise ValueError('need timezone')
    if clock > due:
        return 'missed'
    if not awake or not online or not idle or not charging:
        return 'deferred'
    if type(free_mib) is not int or free_mib < minimum or minimum <= 0:
        return 'deferred'
    return 'eligible'


def transition(state, action, *, reviewed, current, refreshed, now, due, quality):
    """Model the gate only. No outside publication operation exists."""
    if state not in ('preliminary','validated','approved','publication-ready'):
        raise ValueError('unknown status')
    if not quality or now > due or not timedelta(0) <= now-refreshed <= timedelta(hours=2):
        return 'preliminary'
    if action=='validate' and state=='preliminary':
        return 'validated'
    if action=='approve' and state=='validated' and reviewed and reviewed==current:
        return 'approved'
    if action=='recheck' and state in ('approved','publication-ready') and reviewed and reviewed==current:
        return 'publication-ready'
    raise ValueError('approval denied')
