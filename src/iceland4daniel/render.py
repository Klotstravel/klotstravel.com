"""Render the Iceland plan page + map files from plan.json and coords.json.
Usage: python3 render.py plan.json coords.json outdir
"""
import json, sys, os, re, html, zipfile, datetime
from points import collect, extra_for
from routes import routes_for, overnights, AIRPORT, is_house

plan = json.load(open(sys.argv[1]))
coords = json.load(open(sys.argv[2]))
OUT = sys.argv[3]
os.makedirs(os.path.join(OUT, 'files'), exist_ok=True)

E = lambda s: html.escape(s, quote=True)
WD = ['пн', 'вт', 'ср', 'чт', 'пт', 'сб', 'вс']
YEAR = 2027

# 15 colours, one per day (Organic Maps palette names + matching hex)
PALETTE = [('red', 'e53935'), ('pink', 'd81b60'), ('purple', '8e24aa'), ('deeppurple', '5e35b1'),
           ('blue', '1e88e5'), ('lightblue', '039be5'), ('cyan', '00acc1'), ('teal', '00897b'),
           ('green', '43a047'), ('lime', '7cb342'), ('yellow', 'fdd835'), ('orange', 'fb8c00'),
           ('deeporange', 'f4511e'), ('brown', '6d4c41'), ('bluegray', '546e7a')]

def label_for(url, text):
    if text.strip() != url.strip() and not text.strip().startswith('http'):
        return None  # keep the author's own link text
    if 'maps.app.goo.gl' in url or 'google.com/maps' in url:
        return 'Google Maps'
    if 'omaps.app' in url:
        return 'Organic Maps'
    host = re.sub(r'^https?://(www\.)?', '', url).split('/')[0]
    return host

def runs_html(runs):
    out = []
    for r in runs:
        t = r['t']
        if r['u']:
            lab = label_for(r['u'], t)
            if lab is None:
                out.append(f'<a href="{E(r["u"])}" target="_blank" rel="noopener">{E(t)}</a>')
            else:
                cls = 'mapbtn' if lab in ('Google Maps', 'Organic Maps') else 'lnk'
                out.append(f'<a class="{cls}" href="{E(r["u"])}" target="_blank" rel="noopener">{E(lab)}</a>')
            continue
        s = E(t).replace('\n', '<br>')
        out.append(f'<strong>{s}</strong>' if r['b'] and t.strip() else s)
    return ''.join(out)

def is_linkline(p):
    return all(r['u'] or not r['t'].strip() for r in p['runs']) and any(r['u'] for r in p['runs'])

def all_bold(p):
    txt = [r for r in p['runs'] if r['t'].strip() and not r['u']]
    return bool(txt) and all(r['b'] for r in txt)

def block_html(b):
    has_map = any(r['u'] and ('goo.gl' in r['u'] or 'omaps' in r['u'] or 'google.com/maps' in r['u'])
                  for p in b for r in p['runs'])
    parts = []
    lis = []
    nonlocal_has = [False]
    def flush():
        if lis:
            parts.append('<ul class="bl">' + ''.join(lis) + '</ul>'); lis.clear()
    for p in b:
        if p['bullet']:
            lis.append('<li>' + runs_html(p['runs']) + '</li>'); continue
        flush()
        if is_linkline(p):
            parts.append('<p class="links">' + runs_html(p['runs']) + '</p>')
        else:
            extra = ''
            ex = extra_for(p['text'])
            if ex and not any(r['u'] for r in p['runs']):
                q = f"https://www.google.com/maps/search/?api=1&query={ex['lat']},{ex['lng']}"
                extra = f' <a class="mapbtn" href="{E(q)}" target="_blank" rel="noopener">Google Maps</a>'
                nonlocal_has[0] = True
            parts.append('<p>' + runs_html(p['runs']) + extra + '</p>')
    flush()
    inner = ''.join(parts)
    if has_map or nonlocal_has[0]:
        return f'<div class="pl">{inner}</div>'
    if len(b) == 1 and all_bold(b[0]) and not b[0]['bullet']:
        return f'<div class="flag">{inner}</div>'
    return f'<div class="tx">{inner}</div>'

pts = collect(plan, coords)

# ---------- KML ----------
def kml(points, for_google):
    st = []
    for i, (nm, hx) in enumerate(PALETTE):
        bgr = hx[4:6] + hx[2:4] + hx[0:2]
        sid = f'placemark-{nm}'
        st.append(f'<Style id="{sid}"><IconStyle><color>ff{bgr}</color><scale>1.1</scale>'
                  f'<Icon><href>https://maps.google.com/mapfiles/kml/paddle/wht-blank.png</href></Icon>'
                  f'</IconStyle></Style>')
    folders = []
    for day in plan['days']:
        dp = [p for p in points if p['day'] == day['n']]
        if not dp: continue
        nm = PALETTE[(day['n'] - 1) % len(PALETTE)][0]
        pms = []
        for p in dp:
            title = f"Д{day['n']} · {p['name']}"
            desc = p['desc']
            if p['gtitle'] and p['gtitle'] not in p['name']:
                desc = (p['gtitle'] + '\n' + desc).strip()
            desc = desc + f"\n\nДень {day['n']}, {day['dd']}.{day['mm']}: {day['title']}"
            pms.append(f'<Placemark><name>{E(title)}</name><description>{E(desc)}</description>'
                       f'<styleUrl>#placemark-{nm}</styleUrl>'
                       f'<Point><coordinates>{p["lng"]:.6f},{p["lat"]:.6f},0</coordinates></Point></Placemark>')
        if for_google:
            folders.append(''.join(pms))  # one flat layer; day is in the name
        else:
            folders.append(f'<Folder><name>{E(day["heading"])}</name>{"".join(pms)}</Folder>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2"><Document>'
            '<name>Исландия 6-20 июля 2027 - Klots Travel</name>'
            '<description>Точки маршрута по дням. klotstravel.com/iceland4daniel</description>'
            + ''.join(st) + ''.join(folders) + '</Document></kml>')

open(os.path.join(OUT, 'files', 'Iceland_July_2027.kml'), 'w').write(kml(pts, True))
with zipfile.ZipFile(os.path.join(OUT, 'files', 'Iceland_July_2027.kmz'), 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('doc.kml', kml(pts, False))
# GPX as a universal fallback
gpx = ['<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="Klots Travel" xmlns="http://www.topografix.com/GPX/1/1">']
for p in pts:
    gpx.append(f'<wpt lat="{p["lat"]:.6f}" lon="{p["lng"]:.6f}"><name>{E("Д%d · %s" % (p["day"], p["name"]))}</name><desc>{E(p["desc"])}</desc></wpt>')
gpx.append('</gpx>')
open(os.path.join(OUT, 'files', 'Iceland_July_2027.gpx'), 'w').write('\n'.join(gpx))

# ---------- page ----------
HOUSE = re.compile(r'жиль|ночев|ночлег|отель|хостел|гостиниц|заселит|приезд в дом|booking|airbnb|bungalows|guesthouse', re.I)
SHOP = re.compile(r'продукт|супермаркет|kronan|bonus|netto|закуп|магазин', re.I)

def pick(blocks, rx):
    """Matching paragraphs plus the lines with links right after them."""
    out = []
    for b in blocks:
        sel = []; take = False
        for p in b:
            plain = ''.join(r['t'] for r in p['runs'] if not r['u'])
            haslink = any(r['u'] for r in p['runs'])
            if rx.search(plain) and not (rx is HOUSE and SHOP.search(plain)):
                sel.append(p); take = True
            elif take and (haslink or (rx is HOUSE and plain.strip().startswith('Или'))):
                sel.append(p)
            else:
                take = False
        if sel: out.append(sel)
    return out

def tabs_html(pid, tabs):
    """tabs: list of (key, label, html, count or None)"""
    btn = ''.join(
        f'<button class="tb" data-tab="{k}" aria-selected="{"true" if i == 0 else "false"}">{E(l)}'
        + (f'<span class="cnt">{c}</span>' if c else '') + '</button>'
        for i, (k, l, h, c) in enumerate(tabs))
    body = ''.join(f'<div class="tp" data-tab="{k}"{"" if i == 0 else " hidden"}>{h}</div>'
                   for i, (k, l, h, c) in enumerate(tabs))
    return f'<div class="tabs" role="tablist">{btn}</div>{body}'

def notes_html(pid):
    return (f'<div class="notes" data-key="{pid}"><label class="vh" for="n-{pid}">Заметки</label>'
            f'<textarea id="n-{pid}" rows="6" placeholder="Пишите здесь: что забронировали, номера броней, идеи, что понравилось…"></textarea>'
            f'<p class="hint nst"></p></div>')

EMPTY_HOUSE = '<p class="empty">Пока ничего нет. Когда жилье будет забронировано, здесь появится ссылка на Booking или Airbnb.</p>'
EMPTY_SHOP = '<p class="empty">В этот день отдельно про магазины ничего нет. Общие советы про супермаркеты - в разделе «Общее».</p>'

def npl(n):
    w = 'точка' if n % 10 == 1 and n % 100 != 11 else ('точки' if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else 'точек')
    return f'{n} {w}'

days_html = []
chips = ['<button class="chip gen" data-t="general" aria-pressed="false"><b>Общее</b><span>советы</span></button>']
rail = ['<a href="#general" data-t="general"><i style="background:var(--ink)"></i><b></b>Общее: советы, карты, коллажи</a><hr>']
for day in plan['days']:
    dt = datetime.date(YEAR, int(day['mm']), int(day['dd']))
    wd = WD[dt.weekday()]
    did = f'd{day["n"]}'
    npts = len([p for p in pts if p['day'] == day['n']])
    col = PALETTE[(day['n'] - 1) % len(PALETTE)][1]
    chips.append(f'<button class="chip" data-t="{did}" aria-pressed="false"><b>{int(day["dd"])}.{day["mm"]}</b><span>{wd}</span></button>')
    rail.append(f'<a href="#{did}" data-t="{did}"><i style="background:#{col}"></i><b>{int(day["dd"])}.{day["mm"]}</b> {E(day["title"])}</a>')
    desc = (f'<a class="onmap" href="#map-{did}" data-map="{day["n"]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>Показать на карте<span> · {npl(npts)}</span></a>'
            + ''.join(block_html(b) for b in day['blocks']))
    hb = pick(day['blocks'], HOUSE); sb = pick(day['blocks'], SHOP)
    house = ''.join(block_html(b) for b in hb) or EMPTY_HOUSE
    if hb: house += '<p class="empty">Когда жилье будет забронировано, здесь появится ссылка на бронь.</p>' if not any('booking' in (r['u'] or '') or 'airbnb' in (r['u'] or '') for b in hb for p in b for r in p['runs']) else ''
    shops = ''.join(block_html(b) for b in sb) or EMPTY_SHOP
    days_html.append(
        f'<section class="panel" id="p-{did}" data-id="{did}" data-short="{int(day["dd"])}.{day["mm"]}" data-title="{E(day["title"])}">'
        f'<div class="dayhead"><div class="num" style="background:#{col}">{day["n"]}</div>'
        f'<p class="kick">День {day["n"]} · {int(day["dd"])} июля, {wd}<span class="kp"> · {npl(npts)} на карте</span></p>'
        f'<h2 class="where">{E(day["title"])}</h2></div>'
        + tabs_html(did, [('desc', 'Описание', desc, None), ('house', 'Жилье', house, None),
                          ('shops', 'Магазины', shops, None), ('notes', 'Заметки', notes_html(did), None)])
        + '<nav class="pn"></nav></section>')

tips_html = ''.join(block_html(b) for b in plan['tips'])
sites_html = ''.join(block_html(b) for b in plan['sites'])

CAPS = ['', '', '', '', '', '', '', '', '']
coll = ''.join(
    f'<a class="ph" href="img/collage{i}.jpg" target="_blank" rel="noopener"><img src="img/collage{i}.jpg" loading="lazy" alt="Фотоколлаж {i}"></a>'
    for i in range(1, plan['images'] + 1))

maps_html = f'''
<!--MAP-->
<div class="mapbox">
  <div class="mf" role="toolbar" aria-label="Фильтр по дням"><button data-f="0" aria-pressed="true">Все</button>{''.join(f'<button data-f="{d["n"]}" aria-pressed="false" style="--c:#{PALETTE[(d["n"]-1)%len(PALETTE)][1]}"><i></i>{d["n"]}</button>' for d in plan['days'])}</div>
  <div id="map" class="map" aria-label="Карта точек поездки"><p class="mload">Загружаю карту…</p></div>
  <p class="hint mh">Цветной кружок - точка, цифра в нём - номер дня, домик - ночевка, самолетик - аэропорт. Белый кружок - несколько точек рядом, нажмите на него, чтобы приблизить. Нажмите на точку, чтобы увидеть описание.</p>
</div>
<!--/MAP-->
<h3 class="sh">Файлы для навигаторов</h3>
<p>Все точки из программы собраны в файлы, по дням. У точки в названии стоит номер дня, например «Д5 · Skógafoss», а цвет метки свой у каждого дня. В описании точки - текст из программы.</p>
<div class="dl">
  <a class="dlb" href="files/Iceland_July_2027.kml" download><b>Для Google Карт</b><span>Iceland_July_2027.kml</span></a>
  <a class="dlb" href="files/Iceland_July_2027.kmz" download><b>Для Maps.me и Organic Maps</b><span>Iceland_July_2027.kmz</span></a>
</div>
<p class="hint">Всего на карте: {npl(len(pts))}. Запасной формат для любых других навигаторов: <a href="files/Iceland_July_2027.gpx" download>Iceland_July_2027.gpx</a>.</p>

<h3 class="sh">Google Карты</h3>
<p>В приложение Google Карт файл напрямую не загрузить, это делается один раз через сайт Google My Maps на компьютере. После этого карта сама появится в телефоне.</p>
<ol class="steps">
  <li>На компьютере скачайте файл <b>Iceland_July_2027.kml</b> (кнопка выше).</li>
  <li>Откройте <a href="https://www.google.com/maps/d/" target="_blank" rel="noopener">mymaps.google.com</a> и войдите в тот же Google-аккаунт, что на телефоне.</li>
  <li>Нажмите <b>«Создать карту»</b> (Create a new map).</li>
  <li>Слева, под «Слой без названия», нажмите <b>«Импорт»</b> и перетащите туда скачанный файл.</li>
  <li>Вверху слева нажмите «Карта без названия» и назовите её, например, «Исландия».</li>
  <li>На телефоне: приложение Google Карты → <b>«Сохранённое»</b> (или «Вы») → <b>«Карты»</b>. Там будет «Исландия» со всеми точками.</li>
</ol>

<h3 class="sh">Maps.me</h3>
<ol class="steps">
  <li>На телефоне скачайте файл <b>Iceland_July_2027.kmz</b> (кнопка выше).</li>
  <li>Android: откройте его из уведомления о загрузке или из папки «Загрузки» и выберите Maps.me. iPhone: в приложении «Файлы» нажмите на файл → «Поделиться» → Maps.me.</li>
  <li>Точки появятся в разделе <b>«Метки»</b> (Bookmarks).</li>
  <li>Заранее скачайте в приложении офлайн-карту Исландии.</li>
</ol>

<h3 class="sh">Organic Maps</h3>
<ol class="steps">
  <li>Так же скачайте <b>Iceland_July_2027.kmz</b> и откройте его в Organic Maps.</li>
  <li>Точки появятся в разделе <b>«Метки и треки»</b>, по дням.</li>
  <li>Скачайте офлайн-карту Исландии. В настройках навигации отключите «Избегать грунтовых дорог».</li>
</ol>
'''

TITLE = plan['title'] or 'Исландия'
SUB = f'Klots Travel · {len(plan["days"])} дней · {npl(len(pts))} на карте'

tips_all = tips_html + f'<h3 class="sh">{E(plan.get("sites_title", "Полезные сайты"))}</h3>' + sites_html
coll_all = f'<p class="hint">{E(plan.get("collages_title", "Фотоколлажи"))}</p><div class="grid">{coll}</div>'
general = ('<section class="panel" id="p-general" data-id="general" data-short="Общее" data-title="Общее">'
           '<div class="dayhead"><div class="num gen">i</div><p class="kick">Советы, карты, фотоколлажи, заметки</p><h2 class="where">Общее</h2></div>'
           + tabs_html('general', [('tips', 'Советы', tips_all, None), ('maps', 'Карты', maps_html, None),
                                   ('photos', 'Фото', coll_all, None), ('notes', 'Заметки', notes_html('general'), None)])
           + '<nav class="pn"></nav></section>')
page = open(os.path.join(os.path.dirname(__file__), 'template.html')).read()
page = (page.replace('%%TITLE%%', E(TITLE)).replace('%%SUB%%', E(SUB))
        .replace('%%CHIPS%%', ''.join(chips)).replace('%%RAIL%%', ''.join(rail))
        .replace('%%DAYS%%', general + ''.join(days_html))
        .replace('%%TIPS%%', tips_html).replace('%%SITES%%', sites_html)
        .replace('%%SITES_TITLE%%', E(plan.get('sites_title', 'Полезные сайты')))
        .replace('%%COLL_TITLE%%', E(plan.get('collages_title', 'Фотоколлажи')))
        .replace('%%COLL%%', coll).replace('%%MAPS%%', maps_html)
        .replace('%%NPTS%%', str(len(pts))))
open(os.path.join(OUT, 'index.html'), 'w').write(page)
def kind(p):
    t = p['name'] + ' ' + p['desc']
    return 'h' if HOUSE.search(t) and not SHOP.search(t) else ''
for p in pts:
    p['k'] = kind(p)
for p in pts:
    if is_house(p): p['k'] = 'h'
_days = [d['n'] for d in plan['days']]
_on = overnights(pts, _days)
def gq(a, o): return f'https://www.google.com/maps/search/?api=1&query={a},{o}'
mpts = []
_ap = {'d': 1, 'n': AIRPORT[0] + ' - прилет', 't': 'Начало поездки: прилет, получение машины.', 'u': gq(AIRPORT[1], AIRPORT[2]), 'a': AIRPORT[1], 'o': AIRPORT[2], 'k': 'a'}
mpts.append(_ap)
for d in _days:
    for p in pts:
        if p['day'] == d:
            mpts.append({'d': d, 'n': p['name'], 't': p['desc'][:220], 'u': p['url'], 'a': round(p['lat'], 5), 'o': round(p['lng'], 5), 'k': p['k']})
    o = _on.get(d)
    if o and not o['real'] and not o.get('copy'):
        mpts.append({'d': d, 'n': o['name'] if o['real'] else 'Ночевка - ' + o['name'], 't': ('Та же ночевка, что накануне.' if o.get('copy') else 'Жилье пока не выбрано, точка - центр городка. После брони здесь будет точный адрес.'),
                     'u': gq(o['lat'], o['lng']), 'a': o['lat'], 'o': o['lng'], 'k': 'h'})
mpts.append(dict(_ap, d=_days[-1], n=AIRPORT[0] + ' - вылет', t='Сдать машину и улететь.'))
mapdata = {
    'days': [{'n': d['n'], 't': d['title'], 'd': f'{int(d["dd"])} июля, ' + WD[datetime.date(YEAR, int(d['mm']), int(d['dd'])).weekday()],
              'c': '#' + PALETTE[(d['n'] - 1) % len(PALETTE)][1]} for d in plan['days']],
    'pts': mpts,
    'r': {str(k): v for k, v in routes_for(pts).items()},
}
os.makedirs(os.path.join(OUT, 'files'), exist_ok=True)
json.dump(mapdata, open(os.path.join(OUT, 'files', 'map.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
import hashlib
_mv = hashlib.md5(open(os.path.join(OUT, 'files', 'map.json'), 'rb').read()).hexdigest()[:10]
_ix = os.path.join(OUT, 'index.html'); _t = open(_ix).read().replace('%%MAPV%%', _mv); open(_ix, 'w').write(_t)
json.dump(pts, open(os.path.join(OUT, '..', 'points_debug.json'), 'w'), ensure_ascii=False, indent=1)
print('points', len(pts))
