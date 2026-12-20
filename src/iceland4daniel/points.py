"""Build the list of map points from plan.json + coords.json.
Each map link in the plan becomes one point, in order, attached to its day.
"""
import re

# Places the text names without a link of their own: paragraph prefix -> point
EXTRA = {
    'Водопад Хенгифосс': {'lat': 65.0956, 'lng': -14.8790, 'title': 'Hengifoss'},
    'Проезжаете через город Акюрейри': {'lat': 65.6835, 'lng': -18.0878, 'title': 'Akureyri'},
    'Geirabakarí Kaffihús': {'lat': 64.5396, 'lng': -21.9203, 'title': 'Geirabakarí Kaffihús, Borgarnes'},
    'Здесь есть самая крутая купальня': {'lat': 64.1163, 'lng': -21.9486, 'title': 'Sky Lagoon'},
}

NAMES = {
    'https://omaps.app/ot5s4vegc9/Луг': 'Точка из «Уолтера Митти»',
    'https://maps.app.goo.gl/UU3MRQ9CN55Jpxzr5': 'Точка из «Уолтера Митти»',
    'https://maps.app.goo.gl/Wj83Gzwcrp9wrw3F9': 'Съезд на дорогу Берсерков',
    'https://maps.app.goo.gl/3NeTtxCxMW7FVDhN6': 'Кратер с классным видом',
    'https://maps.app.goo.gl/K22dsRtdQTD4nvz38': 'Ночевка (Airbnb)',
    'https://maps.app.goo.gl/fkEXQS6XTpNyxfqi7': 'Ресторан на ужин - Three Coats',
    'https://maps.app.goo.gl/jTicVy4mbwGGLBdf8': 'Folaldafoss (ориентир, где свернуть)',
}

def extra_for(text):
    for k, v in EXTRA.items():
        if text.startswith(k):
            return v
    return None

def has_latin(s):
    return bool(re.search(r'[A-Za-zÀ-ÿÁÉÍÓÚÝÞÆÖðþæö]', s))

def clean(s):
    s = re.sub(r'\s+', ' ', s).strip().rstrip('.:').strip()
    return s

def point_name(src, gtitle):
    bold = ''.join(r['t'] for r in src['runs'] if r['b'] and not r['u']).strip() if src else ''
    name = clean(bold) if bold and len(clean(bold)) <= 60 else ''
    if not name:
        return gtitle or 'Точка'
    if gtitle and not has_latin(name) and has_latin(gtitle):
        return f'{name} - {gtitle}'
    return name

def collect(plan, coords):
    pts = []
    for day in plan['days']:
        seen = set()
        for b in day['blocks']:
            ctx = None
            for p in b:
                txt = ''.join(r['t'] for r in p['runs'] if not r['u']).strip()
                if txt:
                    ctx = p
                cands = [r['u'] for r in p['runs'] if r['u'] and r['u'] in coords]
                ex = extra_for(p['text'])
                if ex and not cands:
                    cands = [('extra', ex)]
                for u in cands:
                    c = u[1] if isinstance(u, tuple) else coords[u]
                    url = (f"https://www.google.com/maps/search/?api=1&query={c['lat']},{c['lng']}"
                           if isinstance(u, tuple) else u)
                    if 'maps/search/?api=1&query=' in str(u) and 'Reykjavik' in str(u) or 'Sundholl' in str(u) or 'Saegreifinn' in str(u):
                        pass
                    elif any(abs(c['lat']-a) < 0.0015 and abs(c['lng']-b) < 0.003 for a, b in seen):
                        continue
                    seen.add((c['lat'], c['lng']))
                    src = p if txt else ctx
                    name = NAMES.get(url) or point_name(src, c['title'])
                    desc = re.sub(r'https?://\S+', '', src['text'] if src else '').strip(' -\n')
                    pts.append({'day': day['n'], 'name': name, 'gtitle': c['title'],
                                'lat': c['lat'], 'lng': c['lng'], 'url': url, 'desc': desc})
    return pts
