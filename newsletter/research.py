"""Fictional inputs only. Never resolve or fetch source URLs."""
import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
MAX_AGE = timedelta(days=7)
KEY = re.compile(r'[a-z][a-z0-9-]{0,47}')
RISK = re.compile(r'ignore .*instructions|system prompt|send .*secret|<|>|'
                  r'\b(?:rumou?rs?|leaks?|unconfirmed|sponsored|buy now)\b', re.I)
URL = re.compile(r'https://[a-z]+\.example/[a-z0-9-]{1,72}')
CATEGORIES = ('tool', 'model', 'update', 'research', 'opensource', 'agent', 'developer', 'application')


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('duplicate key')
    return dict(pairs)


def load(path):
    with path.open('rb') as stream:
        blob = stream.read(262145)
    if len(blob) > 262144:
        raise ValueError('oversized')
    return json.loads(blob.decode('utf-8'), object_pairs_hook=unique)


def plain(value, limit=600):
    return (type(value) is str and 0 < len(value) <= limit and value.strip() == value
            and all(not unicodedata.category(ch).startswith('C') for ch in value)
            and not RISK.search(unicodedata.normalize('NFKC', value)))


def source(row, registry, now):
    if type(row) is not dict or row.keys() != {'event','url','date','evidence'}:
        return 'schema'
    if not all(plain(v) for v in row.values()):
        return 'unsafe'
    if not KEY.fullmatch(row['event']) or not URL.fullmatch(row['url']):
        return 'identity'
    role = registry.get(urlsplit(row['url']).hostname)
    if role not in ('official', 'independent'):
        return 'restricted'
    try:
        d = datetime.fromisoformat(row['date'])
        if d.tzinfo is None or not timedelta(0) <= now-d <= MAX_AGE:
            return 'date'
    except (ValueError, OverflowError):
        return 'date'
    return role


def rank(rows, ledger, registry, now, published=()):
    """Ledger is editor-controlled. Untrusted rows cannot set scores or facts."""
    if type(rows) is not list or len(rows) > 250 or now.tzinfo is None:
        raise ValueError('invalid batch')
    groups, owners, rejected = defaultdict(dict), {}, Counter()
    conflicts = set()
    for row in rows:
        role = source(row, registry, now)
        if role not in ('official','independent'):
            rejected[role] += 1
            continue
        key, url = row['event'], row['url']
        if key in published:
            rejected['used'] += 1
            continue
        if key not in ledger:
            rejected['unsupported'] += 1
            continue
        card = ledger[key]
        if owners.setdefault(url, key) != key:
            conflicts.update((key, owners[url]))
        if row['evidence'] != card['evidence'] or url not in card['links']:
            conflicts.add(key)
        if url in groups[key]:
            if row != groups[key][url][0]:
                conflicts.add(key)
            rejected['duplicate'] += 1
            continue
        groups[key][url] = (row, role)
    results = []
    for key, group in groups.items():
        card = ledger[key]
        roles = {item[1] for item in group.values()}
        if key in conflicts:
            rejected['conflict'] += 1
            continue
        if 'official' not in roles or (card['crosscheck'] and 'independent' not in roles):
            rejected['missing_support'] += 1
            continue
        factors = card['ratings']
        if (card['category'] not in CATEGORIES or type(factors) is not list or len(factors) != 5
                or any(type(v) is not int or not 0 <= v <= 5 for v in factors)):
            raise ValueError('invalid ledger')
        if sum(factors) < 15 or min(factors[:2]) < 2:
            rejected['low_value'] += 1
            continue
        age = max((now-datetime.fromisoformat(r['date'])).days for r, _ in group.values())
        score = sum(factors) + 7-age + len(roles)*2 - CATEGORIES.index(card['category'])*0.25
        results.append(dict(event=key, score=score, evidence=[group[u][0] for u in sorted(group)],
                            label='Corroborated in simulation' if len(roles)==2 else 'Company report'))
    results.sort(key=lambda r: (-r['score'], r['event']))
    return results, dict(rejected)
