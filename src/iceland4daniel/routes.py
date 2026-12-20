"""Road route per day for the interactive map.
python3 routes.py urls   -> prints OSRM URLs that are not cached yet (fetch them, e.g. via Firecrawl)
python3 routes.py add F  -> F = json file(s) with fetched results ({url: rawjson}) or Firecrawl job export
Cache: route_cache.json {url: [[lat,lng],...]} (already simplified)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'route_cache.json')
CITY = (64.08, 64.17, -22.00, -21.70)   # Reykjavik: city walks are not routed

def in_city(p):
    return CITY[0] < p['lat'] < CITY[1] and CITY[2] < p['lng'] < CITY[3]

AIRPORT = ('Аэропорт Кефлавик', 63.9850, -22.6056)
# '=' means the same place as the night before.
# Where the night is spent, used until a real booking point (house) appears in that day of the doc.
FALLBACK = {1: 'Рейкьявик', 2: 'Флудир', 3: '=', 4: '=', 5: 'Вик', 6: '=', 7: 'Хёпн', 8: 'Эгильсстадир',
            9: 'Хусавик', 10: 'Миватн', 11: 'Хунафлоуи', 12: 'Западные фьорды', 13: 'Снайфедльснес', 14: 'Рейкьявик'}
TOWNS = {'Рейкьявик': (64.1466, -21.9426), 'Флудир': (64.1340, -20.3110), 'Вик': (63.4186, -19.0060),
         'Хёпн': (64.2539, -15.2082), 'Эгильсстадир': (65.2653, -14.3948), 'Хусавик': (66.0449, -17.3389),
         'Миватн': (65.6440, -16.9100)}
HOUSE_NAMES = ('Stóra-Ásgeirsá',)

def is_house(p):
    return p.get('k') == 'h' or any(h in p['name'] for h in HOUSE_NAMES)

def overnights(pts, days):
    """day -> dict(name, lat, lng, real). real=True when taken from a housing point of the doc."""
    out = {}
    for d in days:
        hs = [p for p in pts if p['day'] == d and is_house(p)]
        if hs:
            h = hs[-1]; out[d] = {'name': h['name'], 'lat': h['lat'], 'lng': h['lng'], 'real': True}
        elif FALLBACK.get(d) == '=' and (d - 1) in out:
            out[d] = dict(out[d - 1], copy=True)
        elif d in FALLBACK and FALLBACK[d] in TOWNS:
            t = FALLBACK[d]; out[d] = {'name': t, 'lat': TOWNS[t][0], 'lng': TOWNS[t][1], 'real': False}
    return out

def day_waypoints(pts):
    days = sorted({p['day'] for p in pts}); last = days[-1]
    on = overnights(pts, days); out = {}
    for d in days:
        prev = on.get(d - 1)
        s = (AIRPORT[1], AIRPORT[2]) if d == 1 else ((prev['lat'], prev['lng']) if prev else None)
        e = (AIRPORT[1], AIRPORT[2]) if d == last else ((on[d]['lat'], on[d]['lng']) if d in on else None)
        wp = [s] if s else []
        for p in pts:
            if p['day'] != d or in_city(p) or is_house(p):
                continue
            q = (p['lat'], p['lng'])
            if wp and abs(wp[-1][0]-q[0]) < 0.01 and abs(wp[-1][1]-q[1]) < 0.02:
                continue
            wp.append(q)
        if e:
            if wp and abs(wp[-1][0]-e[0]) < 0.003 and abs(wp[-1][1]-e[1]) < 0.006:
                wp.pop()
            wp.append(e)
        wp = [(round(a, 5), round(b, 5)) for a, b in wp]
        if len(wp) >= 2:
            out[d] = wp
    return out

def url_for(wp):
    c = ';'.join(f'{lng},{lat}' for lat, lng in wp)
    if len(wp) == 2:
        return f'https://router.project-osrm.org/route/v1/driving/{c}?overview=full&geometries=geojson'
    return (f'https://router.project-osrm.org/trip/v1/driving/{c}?source=first&destination=last'
            f'&roundtrip=false&overview=full&geometries=geojson')

def simplify(pts, tol=0.0008):
    if len(pts) < 3:
        return pts
    keep = [0, len(pts)-1]; stack = [(0, len(pts)-1)]
    while stack:
        a, b = stack.pop(); (y1, x1), (y2, x2) = pts[a], pts[b]; best, bi = 0, None
        for i in range(a+1, b):
            y, x = pts[i]; dx, dy = x2-x1, y2-y1
            t = ((x-x1)*dx + (y-y1)*dy) / (dx*dx+dy*dy or 1); t = max(0, min(1, t))
            d = ((x1+t*dx-x)**2 + (y1+t*dy-y)**2) ** .5
            if d > best: best, bi = d, i
        if bi is not None and best > tol:
            keep.append(bi); stack += [(a, bi), (bi, b)]
    return [pts[i] for i in sorted(keep)]

def load():
    try: return json.load(open(CACHE))
    except Exception: return {}

def routes_for(pts):
    cache = load(); res = {}
    for d, wp in day_waypoints(pts).items():
        u = url_for(wp)
        res[d] = cache.get(u) or [list(x) for x in wp]   # fallback: straight lines
    return res

if __name__ == '__main__':
    pts = json.load(open(os.path.join(HERE, '..', 'points_debug.json')))
    if sys.argv[1] == 'urls':
        c = load()
        print(json.dumps([url_for(w) for w in day_waypoints(pts).values() if url_for(w) not in c]))
    else:
        c = load()
        for f in sys.argv[2:]:
            data = json.load(open(f))
            items = data.items() if isinstance(data, dict) and 'data' not in data else \
                [((it.get('result') or it).get('metadata', {}).get('sourceURL'),
                  (it.get('result') or it).get('rawHtml')) for it in data['data']]
            for u, raw in items:
                j = json.loads(raw) if isinstance(raw, str) else raw
                r = (j.get('routes') or j.get('trips') or [None])[0]
                if not r: print('NO ROUTE', u, j.get('code')); continue
                c[u] = simplify([[round(y, 5), round(x, 5)] for x, y in r['geometry']['coordinates']])
                print('ok', u[:90], len(r['geometry']['coordinates']), '->', len(c[u]))
        json.dump(c, open(CACHE, 'w'))
