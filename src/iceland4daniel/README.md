# /iceland4daniel - программа поездки для Даниэля (Исландия, 6-20 июля 2027)

Источник истины - Google-документ «Iceland July 2027 Daniel»
(https://docs.google.com/document/d/1cXsHQ-AxRLO4HgNfkLvjoeA8NHQMjuCb48Qj57tHVJM).
Весь текст на странице - дословно из документа. Страница закрыта от поисковиков (meta noindex), в sitemap не входит.

Обновление после правок Петра в документе:
1. Прочитать документ (Google Docs read_doc) в doc.json.
2. `python3 parse_doc.py doc.json plan.json`
3. Новые ссылки maps.app.goo.gl раскрыть (Firecrawl scrape, из итогового адреса взять !3d/!4d) и дописать в coords.json.
   Места без ссылки - словарь EXTRA в points.py; свои названия точек - NAMES в points.py.
4. `python3 render.py plan.json coords.json ../../iceland4daniel` - пересобирает index.html и файлы карт
   (files/*.kml для Google My Maps, *.kmz для Maps.me / Organic Maps, *.gpx). Картинки коллажей лежат в iceland4daniel/img.
5. Проверить в браузере (телефон и компьютер), commit, push.
