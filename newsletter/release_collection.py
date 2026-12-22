"""Collect and rank bounded public GitHub release pages for editorial review."""
from collections import Counter
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import urllib.error
import urllib.request

from .grounded_field_trial import REPOSITORIES
from .release_trial import CREDIT
from .research import KEY, unique
from .storage import atomic, digest, dump, folder, private

PAGE_SIZE = 8
MAX_RESPONSE = 4_500_000
MAX_BODY = 200_000
DEFAULT_AGE = 7
TAG = re.compile(r'v?[0-9]+(?:\.[0-9]+){1,3}')
LINK = re.compile(r'\[([^\]]+)\]\(https?://[^\s)]+\)')
URL = re.compile(r'https?://\S+')
LOW = re.compile(r'^(?:ci|docs?|chore|deps|test|build)(?:\b|\*)|'
                 r'^(?:full changelog|thanks to|new contributors|update dependencies)\b', re.I)
TECHNICAL = re.compile(r'\b(?:support(?:s|ed)?|introduc\w+|add(?:s|ed)?|new|deprecat\w+|'
                       r'remov\w+|chang\w+|compatib\w+|default|performance|fix(?:es|ed)?)\b', re.I)
FOCUS = re.compile(r'\b(?:inference|model|api|runtime|memory|quant\w*|'
                   r'tensor|cache|gpu|stream\w*|token\w*|train\w*|operator|device|platform)\b', re.I)
UNVERIFIED = re.compile(r'\b(?:rumou?r\w*|leak\w*|unconfirmed|sponsored)\b', re.I)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def load_page(path):
    private(path)
    with path.open('rb') as stream:
        data = stream.read(MAX_RESPONSE + 1)
    if len(data) > MAX_RESPONSE:
        raise ValueError('release page exceeds storage limit')
    return json.loads(data, object_pairs_hook=unique)


def fetch_page(repo, previous):
    endpoint = f'https://api.github.com/repos/{repo}/releases?per_page={PAGE_SIZE}'
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'PrivateNewsletterReleaseReader/1'}
    if previous and previous['etag']:
        headers['If-None-Match'] = previous['etag']
    client = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    try:
        with client.open(urllib.request.Request(endpoint, headers=headers), timeout=15) as response:
            if response.status != 200 or response.headers.get_content_type() != 'application/json':
                raise ValueError('unexpected release API response')
            content = response.read(MAX_RESPONSE + 1)
            etag = response.headers.get('ETag', '')
    except urllib.error.HTTPError as exc:
        with exc:
            if exc.code == 304 and previous and previous['etag']:
                return previous, 'not_modified'
            raise
    if len(content) > MAX_RESPONSE:
        raise ValueError('release API response too large')
    rows = json.loads(content, object_pairs_hook=unique)
    if not isinstance(rows, list) or len(rows) > PAGE_SIZE:
        raise ValueError('invalid release page shape')
    # Preserve only the fields required for identity, freshness and source verification.
    fields = ('id', 'draft', 'prerelease', 'published_at', 'tag_name', 'html_url', 'body')
    items = [{key: row.get(key) for key in fields} if isinstance(row, dict) else None for row in rows]
    etag = etag if len(etag) <= 256 and etag.isascii() and etag.isprintable() else ''
    return dict(etag=etag, releases=items), 'fetched'


def collect(root, name, now, fetch=fetch_page):
    if not KEY.fullmatch(name):
        raise ValueError('invalid batch name')
    root = folder(root)
    target = root/name
    if target.exists() or target.is_symlink():
        raise FileExistsError('release batch already exists')
    pointer = root/'CURRENT'
    previous = None
    if pointer.exists() or pointer.is_symlink():
        private(pointer)
        with pointer.open() as stream:
            prior = stream.read(51).strip()
        if not KEY.fullmatch(prior):
            raise ValueError('invalid collection pointer')
        previous = root/prior
        private(previous, True)
    status = {}
    # Keep the previous complete batch available when a request fails.
    with TemporaryDirectory(prefix='.collect-', dir=root) as temporary:
        stage = Path(temporary)/'batch'
        stage.mkdir(mode=0o700)
        for project, repo in REPOSITORIES.items():
            prior_page = load_page(previous/(project+'.json')) if previous else None
            page, status[project] = fetch(repo, prior_page)
            atomic(stage/(project+'.json'), dump(page)+'\n')
        manifest = dict(batch=name, collected_at=now.astimezone(timezone.utc).isoformat(), sources=status)
        atomic(stage/'collection.json', dump(manifest)+'\n')
        os.rename(stage, target)
    atomic(pointer, name+'\n')
    return manifest


def utc_timestamp(value):
    when = datetime.fromisoformat(value)
    if when.tzinfo is None:
        raise ValueError('timezone required')
    return when.astimezone(timezone.utc)


def release_record(project, row):
    if not isinstance(row, dict) or type(row.get('id')) is not int or row['id'] <= 0:
        return 'invalid', None
    if type(row.get('draft')) is not bool or type(row.get('prerelease')) is not bool:
        return 'invalid', None
    if row['draft'] or row['prerelease']:
        return 'unstable', None
    tag, body = row.get('tag_name'), row.get('body')
    if (not isinstance(tag, str) or not TAG.fullmatch(tag)
            or row.get('html_url') != f'https://github.com/{REPOSITORIES[project]}/releases/tag/{tag}'
            or not isinstance(body, str) or len(body.encode()) > MAX_BODY):
        return 'invalid', None
    try:
        when = utc_timestamp(row.get('published_at'))
    except (TypeError, ValueError, OverflowError):
        return 'invalid', None
    return None, when


def normalized(text):
    text = LINK.sub(r'\1', text).casefold()
    text = URL.sub('', text)
    text = re.sub(r'\(#\d+\)|\s+by\s+@\S+.*', '', text)
    return ' '.join(re.findall(r'[a-z0-9]+', text))


def candidate_passages(body):
    eligible = {}
    fenced = credits = False
    for raw in body.splitlines():
        line = raw.strip()
        if line.startswith(('```','~~~')):
            fenced = not fenced
            continue
        if fenced:
            continue
        if line.startswith('#'):
            credits = 'contributor' in line.lower()
            continue
        text = LINK.sub(r'\1', line.lstrip('*-| '))
        if (credits or not 45 <= len(line) <= 1450 or line.startswith(('<', '>'))
                or LOW.search(text) or CREDIT.search(text) or UNVERIFIED.search(text)):
            continue
        score = 3 * bool(TECHNICAL.search(text)) + 2 * bool(FOCUS.search(text))
        if score < 3:
            continue
        key = normalized(text)
        if key and key not in eligible:
            eligible[key] = (score, line)
    return sorted(eligible.values(), key=lambda item: -item[0])[:8]


def ranked_pages(pages, as_of, days=DEFAULT_AGE, previous=None, published=(),
                 *, exclude=(), needed_at=None):
    if as_of.tzinfo is None or not 1 <= days <= 60:
        raise ValueError('invalid freshness window')
    counters = Counter()
    previous_records = {
        (key, row['tag_name'], digest(normalized(row['body'])))
        for key, rows in (previous or {}).items() for row in rows
        if release_record(key, row)[0] is None
    }
    grouped = {}
    for project in REPOSITORIES:
        for row in pages[project]:
            reason, when = release_record(project, row)
            if reason:
                counters[reason] += 1
                continue
            if when > as_of or as_of - when > timedelta(days=days):
                counters['future' if when > as_of else 'stale'] += 1
                continue
            if needed_at is not None and needed_at-when > timedelta(days=days):
                counters['stale_by_deadline'] += 1
                continue
            if row['html_url'] in exclude:
                counters['reserved_for_primary'] += 1
                continue
            # Multiple rows for a tag are acceptable only when their release records agree.
            grouped.setdefault((project, row['tag_name']), []).append((when, row))
    ranked = []
    for (project, _), rows in grouped.items():
        when, row = rows[0]
        if any(other != row for _, other in rows[1:]):
            counters['conflicting_identity'] += len(rows)
            continue
        counters['duplicate_identity'] += len(rows)-1
        if row['html_url'] in published:
            counters['already_published'] += 1
            continue
        if (project, row['tag_name'], digest(normalized(row['body']))) in previous_records:
            counters['unchanged_since_batch'] += 1
            continue
        passages = candidate_passages(row['body'])
        if not passages:
            counters['low_signal'] += 1
            continue
        age_hours = int((as_of-when).total_seconds() // 3600)
        recency = max(0, 14 - age_hours//12)
        substance = passages[0][0]*3 + min(4, len(passages))
        fingerprint = digest(normalized('\n'.join(sorted(line for _, line in passages))))
        ranked.append(dict(project=project, release=row, published_at=when.isoformat(),
                           score=recency+substance, recency=recency, substance=substance,
                           fingerprint=fingerprint, passages=[line for _,line in passages]))
    # Highest score wins across duplicates; stable input permutations yield the same order.
    ranked.sort(key=lambda row: row['release']['html_url'])
    ranked.sort(key=lambda row: (row['score'], row['published_at']), reverse=True)
    chosen, seen_content, seen_projects = [], set(), set()
    for item in ranked:
        if item['fingerprint'] in seen_content:
            counters['duplicate_content'] += 1
        elif item['project'] in seen_projects:
            counters['additional_release'] += 1
        else:
            chosen.append(item)
            seen_content.add(item['fingerprint'])
            seen_projects.add(item['project'])
    return chosen, dict(sorted((key,value) for key,value in counters.items() if value))


def saved_batch(batch):
    private(batch, True)
    manifest = load_page(batch/'collection.json')
    if manifest['batch'] != batch.name or set(manifest['sources']) != set(REPOSITORIES):
        raise ValueError('collection incomplete')
    return utc_timestamp(manifest['collected_at']), {
        project: load_page(batch/(project+'.json'))['releases'] for project in REPOSITORIES
    }


def ranked_snapshot(batch, days, previous=None, published=(), **filters):
    as_of, pages = saved_batch(batch)
    old_pages = None
    if previous is not None:
        old_as_of, old_pages = saved_batch(previous)
        if old_as_of >= as_of:
            raise ValueError('comparison batch must be earlier')
    selected, rejected = ranked_pages(pages, as_of, days, old_pages, published, **filters)
    return selected, dict(batch=batch.name, as_of=as_of.isoformat(), max_age_days=days,
                          since_batch=previous.name if previous else None,
                          eligible=len(selected), rejected=rejected,
                          ranking=[dict(project=row['project'], tag=row['release']['tag_name'],
                                        url=row['release']['html_url'], published_at=row['published_at'],
                                        score=row['score'], recency=row['recency'], substance=row['substance'])
                                   for row in selected])
