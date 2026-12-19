"""Google Doc JSON -> structured plan (days, blocks, paragraphs of runs).
Usage: python3 parse_doc.py doc.json out.json
"""
import json, sys, re

d = json.load(open(sys.argv[1]))['content']
tab = d['tabs'][0]['documentTab']
content = tab['body']['content']

paras = []
for el in content:
    p = el.get('paragraph')
    if not p:
        continue
    style = p['paragraphStyle'].get('namedStyleType', 'NORMAL_TEXT')
    runs = []
    imgs = []
    for r in p['elements']:
        if 'textRun' in r:
            t = r['textRun']['content'].replace('\x0b', '\n')
            ts = r['textRun'].get('textStyle', {})
            runs.append({'t': t, 'b': bool(ts.get('bold')),
                         'u': ts.get('link', {}).get('url')})
        elif 'inlineObjectElement' in r:
            imgs.append(r['inlineObjectElement']['inlineObjectId'])
    # strip trailing newline
    if runs and runs[-1]['t'].endswith('\n'):
        runs[-1]['t'] = runs[-1]['t'][:-1]
    runs = [r for r in runs if r['t']]
    text = ''.join(r['t'] for r in runs)
    paras.append({'style': style, 'runs': runs, 'text': text,
                  'bullet': 'bullet' in p, 'imgs': imgs})

plan = {'title': '', 'days': [], 'tips': [], 'sites': [], 'collages_title': '', 'images': 0}
cur = None
section = None
for p in paras:
    if p['style'] == 'TITLE':
        plan['title'] = p['text']; continue
    if p['style'] == 'HEADING_1':
        m = re.match(r'День\s+(\d+)\.\s*(\d\d)\.(\d\d)\.\s*(.*)', p['text'])
        if m:
            cur = {'n': int(m.group(1)), 'dd': m.group(2), 'mm': m.group(3),
                   'title': m.group(4).strip(), 'heading': p['text'], 'paras': []}
            plan['days'].append(cur); section = 'day'; continue
        if p['text'].startswith('Общие советы'):
            section = 'tips'; plan['tips_title'] = p['text']; continue
        if p['text'].startswith('Фото'):
            section = 'collages'; plan['collages_title'] = p['text']; continue
    if p['style'] == 'HEADING_2' and p['text'].startswith('Полезные'):
        section = 'sites'; plan['sites_title'] = p['text']; continue
    if section == 'day':
        cur['paras'].append(p)
    elif section == 'tips':
        plan['tips'].append(p)
    elif section == 'sites':
        plan['sites'].append(p)
    elif section == 'collages':
        plan['images'] += len(p['imgs'])
        if p['text'].strip():
            plan.setdefault('collages_text', []).append(p)

# group into blocks separated by blank paragraphs
def blocks(ps):
    out, curb = [], []
    for p in ps:
        if not p['text'].strip() and not p['imgs']:
            if curb: out.append(curb); curb = []
        else:
            curb.append(p)
    if curb: out.append(curb)
    return out

for day in plan['days']:
    day['blocks'] = blocks(day.pop('paras'))
plan['tips'] = blocks(plan['tips'])
plan['sites'] = blocks(plan['sites'])
json.dump(plan, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
print(len(plan['days']), 'days;', sum(len(x['blocks']) for x in plan['days']), 'blocks;', plan['images'], 'images')
