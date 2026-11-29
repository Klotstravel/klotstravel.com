#!/usr/bin/env python3
"""Сборка сайта klotstravel.com (GitHub Pages).

Страницы:
  /                      главная (копия главной Тильды, только Исландия) — src/main_page.py поверх src/template.html
  /iceland/              выбор поездки в Исландию — src/home.html
  /iceland/2027summer/   «Исландия лето 2027» — src/template.html + src/program.json
  /iceland/2027sep/      «Исландия сентябрь 2027» — то же + src/sep.json + фото img/sep/
  /iceland/gear/, /iceland/faq/ — отдельные файлы, сборка их не трогает
  /iceland2027summer/, /iceland2027sep/ — переходы со старых адресов Тильды
Запуск: python3 src/build.py [--pilot]
По умолчанию — открыто для поисковиков; --pilot закрывает (noindex + robots.txt)."""
import json, sys, pathlib, html

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'
BASE = 'https://klotstravel.com/'

# адрес страницы → (папка, своя папка фото)
PAGES = {
    'summer': ('iceland/2027summer', None),
    'sep': ('iceland/2027sep', 'sep'),
    'main': ('', 'main'),
}
# старые адреса → новые (страницы-переходы)
REDIRECTS = {
    'iceland2027summer': 'iceland/2027summer/',
    'iceland2027sep': 'iceland/2027sep/',
    'iceland_old': 'iceland/',
    'iceland_apr': 'iceland/',
}


def figs(prefix, n, alt):
    return ''.join(f'<figure><img src="img/{prefix}{i:02d}.jpg" alt="{alt}" loading="lazy"></figure>' for i in range(1, n + 1))


def reviews():
    out = []
    for i, r in enumerate(json.loads((SRC / 'reviews.json').read_text(encoding='utf-8')), 1):
        out.append(
            f'<article class="rev"><div class="who"><img src="img/avatars{i:02d}.jpg" alt="" loading="lazy">'
            f'<div><b>{html.escape(r["name"])}</b><span>{html.escape(r["year"])}</span></div></div>'
            f'<div class="body">{r["text"]}</div><button class="more" type="button">Читать полностью</button></article>')
    return ''.join(out)


def program(days=None):
    if days is None:
        days = json.loads((SRC / 'program.json').read_text(encoding='utf-8'))
    return ''.join(f'<div class="day"><b>День {i}:</b>{t}</div>' for i, t in enumerate(days, 1))


def up(path):
    """Префикс до корня сайта для страницы в папке path ('' → '', 'a/b' → '../../')."""
    return '../' * (len(path.split('/')) if path else 0)


def fix_paths(t, path):
    """Пути к общим файлам из шаблона (img/, fonts/, gear/, faq/) — относительно папки страницы."""
    p = up(path)
    for a, b in [('src="img/', 'src="' + p + 'img/'), ('href="img/', 'href="' + p + 'img/'),
                 ('url(img/', 'url(' + p + 'img/'), ('url(fonts/', 'url(' + p + 'fonts/'),
                 ('href="fonts/', 'href="' + p + 'fonts/'),
                 ('href="gear/"', 'href="' + p + 'iceland/gear/"'), ('href="faq/"', 'href="' + p + 'iceland/faq/"'),
                 ('href="trip:summer"', 'href="' + p + 'iceland/2027summer/"'),
                 ('href="trip:sep"', 'href="' + p + 'iceland/2027sep/"')]:
        t = t.replace(a, b)
    return t


def build_page(name, rep, cfg):
    path, imgdir = PAGES[name]
    t = (SRC / 'template.html').read_text(encoding='utf-8')
    for old, new in cfg.get('replace', []):
        assert t.count(old) == 1, name + ': не найден текст: ' + old[:60]
        t = t.replace(old, new)
    rep = dict(rep)
    rep['{{PROGRAM}}'] = program(cfg.get('program'))
    rep['{{BASE}}'] = BASE + (path + '/' if path else '')
    for k, v in rep.items():
        t = t.replace(k, v)
    og = BASE + 'img/og.jpg'
    if name == 'main':
        import main_page
        t = main_page.make(t)
        og = BASE + 'img/main/cover.jpg'
    t = t.replace('content="' + rep['{{BASE}}'] + 'img/og.jpg"', 'content="' + og + '"')
    assert '{{' not in t
    if imgdir:
        for f in sorted((ROOT / 'img' / imgdir).glob('*.jpg')):
            t = t.replace('img/' + f.name, 'img/' + imgdir + '/' + f.name)
    t = fix_paths(t, path)
    out = ROOT / path if path else ROOT
    out.mkdir(parents=True, exist_ok=True)
    (out / 'index.html').write_text(t, encoding='utf-8')
    print('ok', '/' + path, round(len(t.encode()) / 1024), 'KB')


def redirect_page(target):
    url = BASE + target
    return ('<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Страница переехала</title>'
            f'<link rel="canonical" href="{url}"><meta name="robots" content="noindex">'
            f'<meta http-equiv="refresh" content="0; url={url}"><script>location.replace("{url}"+location.hash)</script>'
            f'</head><body><p>Страница переехала: <a href="{url}">{url}</a></p></body></html>\n')


def main():
    public = '--pilot' not in sys.argv
    robots = 'index, follow' if public else 'noindex, nofollow'
    rep = {
        '{{ROBOTS}}': robots,
        '{{BASE}}': BASE,
        '{{STRIP1}}': figs('strip1', 4, 'Исландия'),
        '{{STRIP2}}': figs('strip2', 4, 'Исландия'),
        '{{FUN}}': figs('fun', 8, 'Наши поездки в Исландию'),
        '{{HOUSE}}': figs('house', 8, 'Дом, где мы живем'),
        '{{FINAL}}': figs('final', 4, 'Исландия'),
        '{{REVIEWS}}': reviews(),
        '{{PROGRAM}}': program(),
    }
    build_page('summer', rep, {})
    build_page('sep', rep, json.loads((SRC / 'sep.json').read_text(encoding='utf-8')))
    build_page('main', rep, {})
    # /iceland/ — выбор поездки
    home = (SRC / 'home.html').read_text(encoding='utf-8').replace('{{ROBOTS}}', robots).replace('{{BASE}}', BASE + 'iceland/')
    home = home.replace('content="' + BASE + 'iceland/img/og.jpg"', 'content="' + BASE + 'img/og.jpg"')
    (ROOT / 'iceland').mkdir(exist_ok=True)
    (ROOT / 'iceland' / 'index.html').write_text(fix_paths(home, 'iceland'), encoding='utf-8')
    print('ok /iceland')
    for old, new in REDIRECTS.items():
        (ROOT / old).mkdir(exist_ok=True)
        (ROOT / old / 'index.html').write_text(redirect_page(new), encoding='utf-8')
    (ROOT / '404.html').write_text(redirect_page(''), encoding='utf-8')
    (ROOT / 'CNAME').write_text('klotstravel.com', encoding='utf-8')
    (ROOT / '.nojekyll').write_text('', encoding='utf-8')
    urls = ['', 'iceland/', 'iceland/2027summer/', 'iceland/2027sep/', 'iceland/gear/', 'iceland/faq/']
    if public:
        (ROOT / 'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: ' + BASE + 'sitemap.xml\n', encoding='utf-8')
        (ROOT / 'sitemap.xml').write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + ''.join(f'  <url><loc>{BASE}{u}</loc></url>\n' for u in urls) + '</urlset>\n', encoding='utf-8')
    else:
        (ROOT / 'robots.txt').write_text('User-agent: *\nDisallow: /\n', encoding='utf-8')
        if (ROOT / 'sitemap.xml').exists():
            (ROOT / 'sitemap.xml').unlink()
    print('done', 'public' if public else 'pilot (noindex)')


if __name__ == '__main__':
    main()
