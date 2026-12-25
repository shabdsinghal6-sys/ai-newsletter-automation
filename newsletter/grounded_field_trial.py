"""Rerun the cached seven-source trial with fixed facts and local GGUF models."""
import argparse
import json
from pathlib import Path
import re

from .local_llama import CompletionError, model_server
from .editorial import STUDENT_STYLE
from .release_sources import REPOSITORIES, valid_release_tag
from .release_trial import INTEGER, INTERNAL, STRING, array, obj
from .research import load, plain

MIN_EDITION_WORDS = 1000
MAX_EDITION_WORDS = 1400
ACTION_WORDS = ('Choose', 'Pick', 'Create', 'Prepare', 'Record', 'Save', 'Write', 'Run',
                'Compare', 'Check', 'Inspect', 'Review', 'Repeat', 'Keep', 'Set', 'Use',
                'Start', 'Build', 'Test', 'Measure', 'Document', 'List', 'Capture',
                'Identify', 'Define', 'Try', 'Collect', 'Note', 'Time', 'Interrupt')
ACTION = re.compile(r'^(?:' + '|'.join(ACTION_WORDS) + r')\b', re.I)
EXPERIMENTS = {
    'pytorch': 'Plan a regression test for migrating an existing serialized model. Compare a known-good baseline and a documented replacement, without naming APIs.',
    'vllm': 'Compare a known-good serving container with an upgrade image and inspect the actual runtime dependencies. Avoid assuming any supported configuration.',
    'diffusers': 'Compare versions of one creative input with and without a reference image. Describe observations and familiar reproducibility checks.',
    'onnxruntime': 'Measure host memory, device memory and startup time on an already confirmed supported setup. Do not assume any baseline mode is available.',
    'anthropic-sdk-python': 'Use local test fixtures to check how a client renders text-only and mixed-media tool results. Do not request image generation.',
    'openai-python': 'Replay the same recorded text events through two local stream consumers. Compare output, interruption handling and memory as observations.',
    'transformers': 'Plan a small before-and-after regression check for a local quantized model. Avoid speculating on why the quantization behavior changed.',
}



def words(text):
    return len(re.findall(r"\b\w+(?:[.'’-]\w+)*\b", text))


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def checked_sources(cache, baseline):
    evidence = load(baseline / 'evidence.json')
    ledger = load(baseline / 'claim-review.json')
    projects = [story['project'] for story in ledger['stories']]
    if not 5 <= len(projects) <= 7 or len(set(projects)) != len(projects) or not set(projects) <= REPOSITORIES.keys():
        raise ValueError('expected five to seven distinct approved projects')
    for story in ledger['stories']:
        key = story['project']
        details = evidence[key]
        release = load(cache / (key + '.json'))
        tag = details['tag']
        expected_url = 'https://github.com/' + REPOSITORIES[key] + '/releases/tag/' + tag
        if (not valid_release_tag(key, tag)
                or details['url'] != expected_url
                or release['draft'] or release['prerelease'] or story['url'] != details['url']
                or release['html_url'] != details['url'] or release['tag_name'] != details['tag']
                or release['published_at'][:10] != details['day']):
            raise ValueError(f'release identity changed: {key}')
        if not plain(story.get('exercise_topic', EXPERIMENTS.get(key)), limit=320):
            raise ValueError(f'invalid reviewed exercise topic: {key}')
        passages = details['passages']
        source_lines = {line.strip() for line in release['body'].splitlines()}
        if not passages or not all(passage in source_lines for passage in passages):
            raise ValueError(f'evidence changed: {key}')
        for claim in story['claims']:
            if claim['verdict'] != 'supported on source review' or not valid_indices(claim['passage_indices'], passages):
                raise ValueError(f'missing review or evidence: {key}')
    days = sorted(evidence[story['project']]['day'] for story in ledger['stories'])
    ledger['coverage'] = dict(first=days[0], last=days[-1], basis='UTC release publication dates')
    return evidence, ledger


def valid_indices(indices, passages):
    return (isinstance(indices, list) and 1 <= len(indices) <= 4
            and all(type(index) is int and 0 <= index < len(passages) for index in indices)
            and len(indices) == len(set(indices)))


def extract(generate, story, passages):
    checks = [claim['passage_indices'] for claim in story['claims']]
    payload = dict(claims=[claim['sentence'] for claim in story['claims']], passages=dict(enumerate(passages)))
    schema = obj(references=array(array(INTEGER)))
    feedback = ''
    for i in range(3):
        try:
            reply = generate('For every claim in order, return an array of zero-based passage indices. '
                             'Include all supporting passages. Return one index array per claim. '
                             + json.dumps(payload) + feedback, schema, max_tokens=180, seed=19+i)
        except CompletionError:
            feedback = ' Return only the complete JSON object.'
            continue
        refs = reply['references']
        if len(refs) == len(checks) and all(valid_indices(actual, passages) and set(want) <= set(actual)
                                             for actual, want in zip(refs, checks)):
            return refs
        feedback = ' Recheck each claim for all its components, including dates and platform qualifiers.'
    raise ValueError(f'extraction did not reproduce known evidence: {story["project"]}')


def safe_step(step):
    return (isinstance(step, str) and 7 <= words(step) <= 45 and ACTION.match(step)
            and step.endswith('.') and not INTERNAL.search(step)
            and not re.search(r'[\r\n`\[\]<>]|https?://|\b(?:v)?\d+\.\d+\b', step))


def acceptable_steps(steps):
    return (isinstance(steps, list) and 6 <= len(steps) <= 16
            and all(safe_step(step) for step in steps)
            and len({step.lower() for step in steps}) == len(steps))


def draft_exercise(generate, story, output, story_count=7, minimum=None):
    key = story['project']
    topic = story.get('exercise_topic', EXPERIMENTS.get(key))
    lead = story_words(story)
    rules = ('Start each sentence with exactly one of these allowed words: '
             + ', '.join(ACTION_WORDS) + '. End each sentence with a period. '
             'Use no versions, product claims, predicted results, links, commands or Markdown. '
             'Use only documented configurations. Stay on the exercise topic. ')
    steps = []
    seen = set()
    minimum = (987 + story_count-1)//story_count if minimum is None else minimum
    maximum = 1337//story_count
    for attempt in range(5):
        if len(steps) == 16:
            shortest = set(sorted(range(len(steps)), key=lambda i: words(steps[i]))[:4])
            steps = [step for i, step in enumerate(steps) if i not in shortest]
        size = (11 if story_count == 7 else 14) if not steps else min(5, 16-len(steps))
        schema = obj(steps={**array(STRING), 'minItems':size, 'maxItems':size})
        prompt = (f'Write exactly {size} practical actions for a newsletter reader. '
                  'Each array item is a detailed, standalone sentence describing what to do, '
                  'what to hold fixed, or what to observe. Aim for 16 to 22 words per action. '
                  + rules + STUDENT_STYLE + ' Exercise topic: ' + topic)
        if steps:
            prompt += (' Add new concrete follow-up measurements or reproducibility checks, '
                       'without repeating these actions: ' + json.dumps(steps))
        try:
            model = generate(prompt, schema, max_tokens=750, seed=43+attempt)
        except CompletionError as exc:
            save(output / f'{key}-attempt-{attempt+1}.json', {'rejected':str(exc)})
            continue
        save(output / f'{key}-attempt-{attempt+1}.json', model)
        for value in model['steps']:
            if len(steps) == 16:
                break
            if not isinstance(value, str):
                continue
            step = value.strip()
            if safe_step(step) and step.lower() not in seen:
                steps.append(step)
                seen.add(step.lower())
        count = lead + sum(words(step) for step in steps)
        while count > maximum and len(steps) > 6 and count - words(steps[-1]) >= minimum:
            count -= words(steps.pop())
        if acceptable_steps(steps) and minimum <= count <= maximum:
            return steps
    raise ValueError(f'draft did not meet the structure and length gate: {key}')


def story_words(story):
    return words(' '.join([story['heading'], *(claim['sentence'] for claim in story['claims']),
                           *story.get('steps',[])]))


def edition_metadata(story_count=7):
    if story_count != 7:
        return dict(title='What changed in the AI developer stack',
                    intro='These official releases offer practical checks for your next upgrade. '
                          'The exercises suggest comparisons you can run on your own setup.')
    return dict(
        title='Seven changes worth testing in your AI developer stack',
        intro=('A model upgrade can change what your application loads, what its container expects, '
               'or what a tool result contains. These seven official releases give you concrete checks '
               'to run before you upgrade. The exercises are proposed tests, with outcomes for you to measure.'),
    )


def render(stories, coverage):
    edition = edition_metadata(len(stories))
    title, intro = edition['title'], edition['intro']
    blocks = [f'# {title}', f'*Private retrospective · {coverage["first"]} to {coverage["last"]}*', intro]
    count = words(title + ' ' + intro)
    for story in stories:
        facts = ' '.join(claim['sentence'] for claim in story['claims'])
        steps = '\n'.join('- '+step for step in story['steps'])
        body = dict(heading=story['heading'], facts=facts, steps=steps)
        count += sum(words(text) for text in body.values())
        blocks.extend(['## '+story['heading'], facts, '**Try this**\n\n'+steps,
                       f'[Official release notes]({story["url"]})'])
    if not MIN_EDITION_WORDS <= count <= MAX_EDITION_WORDS:
        raise ValueError(f'edition length gate failed: {count} words')
    return '\n\n'.join(blocks)+'\n', count


def run(cache, baseline, output, binary, small, large):
    evidence, ledger = checked_sources(cache, baseline)
    output.mkdir(mode=0o700)
    stories = ledger['stories']
    with model_server(binary, small, output/'4b.log') as generate:
        for story in stories:
            key = story['project']
            story['extraction'] = extract(generate, story, evidence[key]['passages'])
            print('4B extracted', key, story['extraction'], flush=True)
    save(output/'evidence.json', evidence)
    count = words(' '.join(edition_metadata(len(stories)).values()))
    with model_server(binary, large, output/'8b.log') as generate:
        for index, story in enumerate(stories):
            remaining = len(stories)-index
            minimum = None
            if len(stories) < 7:
                needed = MIN_EDITION_WORDS-count
                minimum = max(141, (needed+remaining-1)//remaining)
            story['steps'] = draft_exercise(generate, story, output, len(stories), minimum)
            count += story_words(story)
            print('8B drafted', story['project'], flush=True)
    markdown, count = render(stories, ledger['coverage'])
    ledger.update(raw_words=count, release_allowed=False, inference_backend='llama.cpp')
    save(output/'draft-ledger.json', ledger)
    (output/'raw-draft.md').write_text(markdown)
    print(f'Completed {len(stories)} stories, {count} words, both model processes stopped', flush=True)
    return ledger


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('cache','baseline','output','server','small','large'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    run(args.cache, args.baseline, args.output, args.server, args.small, args.large)
