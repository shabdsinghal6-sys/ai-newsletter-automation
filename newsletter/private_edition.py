"""Stage and export a cached private edition with a separate editorial decision."""
from . import grounded_field_trial as grounded
from .editorial import render
from .storage import atomic, digest, dump, export, folder, private, save, store, verify_latest

PENDING = 'pending'
REVIEWED = 'reviewed'


def local_json(path):
    private(path)
    return grounded.load(path)


def review_template(draft):
    return dict(status=PENDING, draft_digest=digest(dump(draft)),
                exercises={story['project']: story['steps'] for story in draft['stories']})


def draft_job(job, cache, baseline, server, small, large):
    ledger = grounded.run(cache, baseline, job, server, small, large)
    atomic(job/'review-template.json', dump(review_template(ledger))+'\n')
    return dict(status='awaiting_review', stories=len(ledger['stories']), word_count=ledger['raw_words'],
                backend='llama.cpp', release_allowed=False)


def verify_draft(job, cache, baseline):
    private(job, True)
    draft = local_json(job/'draft-ledger.json')
    evidence, reference = grounded.checked_sources(cache, baseline)
    if (local_json(job/'evidence.json') != evidence or draft['coverage'] != reference['coverage']
            or draft.get('history_key') != reference.get('history_key')):
        raise ValueError('staged evidence, coverage or history changed')
    if (draft.get('release_allowed') is not False or draft.get('inference_backend') != 'llama.cpp'
            or len(draft['stories']) != len(reference['stories'])):
        raise ValueError('invalid staged edition')
    for story, expected in zip(draft['stories'], reference['stories'], strict=True):
        if any(story.get(field) != expected.get(field)
               for field in ('project', 'heading', 'claims', 'url', 'exercise_topic')):
            raise ValueError('reviewed facts changed')
        passages = evidence[story['project']]['passages']
        refs = story['extraction']
        claims = story['claims']
        if len(refs) != len(claims) or any(
                not grounded.valid_indices(indices, passages) or not set(claim['passage_indices']) <= set(indices)
                for indices, claim in zip(refs, claims)):
            raise ValueError('extraction missed required evidence')
        if not grounded.acceptable_steps(story['steps']):
            raise ValueError('staged exercise failed validation')
    text, word_count = grounded.render(draft['stories'], draft['coverage'])
    raw = job/'raw-draft.md'
    private(raw)
    if word_count != draft['raw_words'] or raw.read_text() != text:
        raise ValueError('staged draft changed')
    return draft, evidence


def reviewed_stories(draft, decision):
    keys = [story['project'] for story in draft['stories']]
    if decision.keys() != {'status', 'draft_digest', 'exercises'} or decision['status'] != REVIEWED:
        raise ValueError('independent editorial review required')
    if decision['draft_digest'] != digest(dump(draft)):
        raise ValueError('review does not match staged draft')
    exercises = decision['exercises']
    if set(exercises) != set(keys) or not all(grounded.acceptable_steps(steps) for steps in exercises.values()):
        raise ValueError('reviewed exercises failed validation')
    return [dict(story, steps=exercises[story['project']]) for story in draft['stories']]


def export_job(job, cache, baseline, review_path):
    draft, evidence = verify_draft(job, cache, baseline)
    decision = local_json(review_path)
    stories = reviewed_stories(draft, decision)
    _, count = grounded.render(stories, draft['coverage'])
    issue = dict(grounded.edition_metadata(len(stories)),
                 banner='PRIVATE REVIEW COPY · DO NOT SEND',
                 subject=('[Private review] Seven changes worth testing' if len(stories)==7
                          else '[Private review] AI developer release notes'),
                 preview=('Seven source-checked releases and practical exercises.' if len(stories)==7
                          else 'Source-checked releases and practical exercises.'),
                 coverage=draft['coverage'], stories=[
                     dict(title=story['heading'], label='Release notes',
                          fact=' '.join(claim['sentence'] for claim in story['claims']),
                          steps=story['steps'], links=[story['url']])
                     for story in stories
                 ])
    source_urls = {story['url'] for story in stories}
    qa = dict(status='reviewed_private', release_allowed=False, backend='llama.cpp',
              extraction_model='Qwen3 4B', drafting_model='Qwen3 8B',
              word_count=count, stories=len(stories), claims=sum(len(s['claims']) for s in stories),
              draft_digest=decision['draft_digest'],
              holds=['private retrospective', 'owner publication approval pending'])
    payload = dict(preview=render(issue, allowed_link=source_urls.__contains__),
                   internal={'evidence.json':dump(dict(sources=evidence, stories=stories)),
                             'qa.json':dump(qa), 'buffer.json':dump({'status':'not_prepared'})})
    root = folder(job/'edition')
    with store(root) as database:
        version, _ = save(database, payload)
        export(root, version, payload)
    return dict(qa, **verify_latest(root))


def verify_job(job):
    private(job, True)
    return verify_latest(job/'edition')
