"""Offline contract tests for routing, evidence linkage and safe rendering."""
import json
import re
from html import escape
from .research import plain, unique, URL

BANNER = 'FICTIONAL DEMO · PRIVATE · DO NOT SEND'
STUDENT_STYLE = ('Write for curious students who may be new to AI. Use short sentences and familiar '
                 'words. Explain essential technical terms in everyday language. Give a concrete example '
                 'only if it follows from the facts or is clearly framed as an exercise.')


def scripted(tier, event):
    """Deterministic model double. One invalid small response exercises escalation."""
    if tier == 'small' and event == 'speech':
        return '{}'
    return json.dumps({'event':event, 'choice':'reviewed'})


def choose(event, respond, complex_task=False):
    for tier in (['strong'] if complex_task else ['small','strong']):
        try:
            raw = respond(tier, event)
            if type(raw) is not str or len(raw) > 512:
                continue
            if json.loads(raw, object_pairs_hook=unique) == {'event':event,'choice':'reviewed'}:
                return tier
        except (ValueError, TimeoutError, ConnectionError, RecursionError):
            continue
    raise ValueError('no acceptable model response')


def numbers(text):
    return sorted(re.findall(r'[-+]?\d+(?:[.,]\d+)*%?', text))


def check(story, card, match):
    evidence = match['evidence']
    if not evidence or any(r['event'] != match['event'] or r['evidence'] != card['evidence']
                            or r['url'] not in card['links'] or not URL.fullmatch(r['url'])
                            for r in evidence):
        raise ValueError('evidence mismatch')
    if (story != dict(title=card['title'], fact=card['fact'], why=card['why'],
                      label=match['label'], links=[r['url'] for r in evidence])
            or not all(plain(story[k]) for k in ('title','fact','why','label'))
            or numbers(' '.join(story[k] for k in ('title','fact','why'))) != numbers(card['evidence'])):
        raise ValueError('claim mismatch')


def draft(selected, ledger, respond=scripted):
    if not 1 <= len(selected) <= 8 or len({s['event'] for s in selected}) != len(selected):
        raise ValueError('edition size or duplicate')
    stories, routes = [], {}
    for match in selected:
        key = match['event']
        card = ledger[key]
        tier = choose(key, respond, card['category']=='research')
        story = dict(title=card['title'],fact=card['fact'],why=card['why'],
                     label=match['label'],links=[r['url'] for r in match['evidence']])
        check(story, card, match)
        routes[key] = [tier, choose(key, respond, True)]
        stories.append(story)
    # No free-text generation. Validate again at the final presentation boundary.
    for story, match in zip(stories, selected, strict=True):
        check(story, ledger[match['event']], match)
    return dict(banner=BANNER, title='AI field notes', subject='[Demo] '+stories[0]['title'],
                preview=stories[0]['fact'], intro='What changed, and what would you test first?',
                stories=stories), routes


def render(issue, *, allowed_link=URL.fullmatch):
    heading = [issue[k] for k in ('banner','title','intro')]
    lines = list(heading)
    html = ['<!doctype html><html lang="en"><meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            '<title>'+escape(issue['subject'])+'</title>',
            '<body style="margin:24px auto;padding:0 18px;max-width:620px;color:#142f32;'
            'font:17px/1.55 system-ui"><strong style="color:#943500">'+escape(heading[0])+
            '</strong><h1>'+escape(heading[1])+'</h1>']
    if 'coverage' in issue:
        dates = issue['coverage']['first']+' to '+issue['coverage']['last']
        lines.insert(2,dates)
        html[-1] += '<p><small>'+escape(dates)+'</small></p>'
    html[-1] += '<p>'+escape(heading[2])+'</p>'
    for s in issue['stories']:
        lines.extend(['',s['title'],s['label']+' — '+s['fact']])
        html.append('<hr><h2>'+escape(s['title'])+'</h2><p><b>'+escape(s['label'])+
                    '</b> — '+escape(s['fact'])+'</p>')
        if 'steps' in s:
            lines.extend(['Try this', *('- '+step for step in s['steps'])])
            html.append('<p><b>Try this</b></p><ul>' +
                        ''.join('<li>'+escape(step)+'</li>' for step in s['steps']) + '</ul>')
        else:
            lines.append('Our take — '+s['why'])
            html[-1] += '<p><i>Our take</i> — '+escape(s['why'])+'</p>'
        lines.extend(s['links'])
        for url in s['links']:
            if not allowed_link(url):
                raise ValueError('link rejected')
            if 'steps' in s:
                html.append('<p><a href="'+escape(url,quote=True)+'">Official release notes</a></p>')
            else:
                html.append('<p>Source · '+escape(url)+'</p>')
    return {'edition.html':'\n'.join(html+['</body></html>']),
            'edition.txt':'\n'.join(lines)+'\n',
            'edition.json':json.dumps(issue, ensure_ascii=False, indent=2)}
