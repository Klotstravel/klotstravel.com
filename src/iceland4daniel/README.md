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
5. Проверка перед публикацией (обязательно, требование Петра):
   - `python3 layout_check.py http://localhost:8765/` (страница запущена через `python3 -m http.server 8765` в папке iceland4daniel) - кликает каждый день, вкладку и пункт меню на 8 ширинах экрана; должно быть «OK: nothing moves». Ничего не должно сдвигаться при переходах.
   - Если менялись вёрстка или дизайн: отдельный агент - специалист по UX и дизайну сайтов - проходит весь сайт, нажимает каждый элемент и даёт отчёт; исправить найденное до публикации. При обновлении только текста из документа UX-агента не звать (решение Петра 19.12.2026), layout_check.py - достаточно.
6. commit, push.

## Интерактивная карта (с 20.12.2026)
- Вкладка «Общее → Карты»: Leaflet (файлы в iceland4daniel/lib/), подложка OpenStreetMap (CARTO требует ключ) и спутник Esri, данные в files/map.json (собирает render.py).
- Линия маршрута по дорогам: `python3 routes.py urls` выдаёт адреса OSRM для дней, которых нет в route_cache.json; их надо скачать (например, через Firecrawl, формат rawHtml) и сохранить командой `python3 routes.py add <файл>`. Без кэша день рисуется прямыми отрезками.
- Ссылки «Показать на карте» в каждом дне ведут на #map-dN.
- Артефакт Claude: `python3 make_artifact.py` (в артефакте карта не грузится из-за ограничений, там кнопка «Открыть карту» на сайт).
