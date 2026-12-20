import re
SITE='https://klotstravel.com/iceland4daniel/'
s=open('/home/claude/site/index.html').read()
card=('<div class="pl"><p><b>Интерактивная карта</b> со всеми точками и маршрутом по дням открывается на сайте '
      '(внутри Claude карты не загружаются).</p>'
      f'<p><a class="dlb" href="{SITE}#general-maps" target="_blank" rel="noopener"><b>Открыть карту</b><span>klotstravel.com/iceland4daniel</span></a></p></div>')
s=re.sub(r'<!--MAP-->.*?<!--/MAP-->',card,s,flags=re.S)
s=re.sub(r'<a class="onmap" href="#map-(d\d+)" data-map="\d+">',lambda m:f'<a class="onmap" href="{SITE}#map-{m.group(1)}" target="_blank" rel="noopener">',s)
s=s.replace('href="files/',f'href="{SITE}files/').replace(' download','')
s=re.sub(r'<link rel="icon"[^>]*>','',s)
s=s.replace('</title>','</title>\n<meta name="claude:search" content="Программа самостоятельной поездки по Исландии на 15 дней: описание каждого дня, жильё, магазины, заметки, фотоколлажи и файлы точек для навигаторов. Похоже на путеводитель-маршрут по дням.">',1)
s=s.replace('Всего на карте:','Файлы скачиваются с сайта klotstravel.com. Всего на карте:',1)
open('/home/claude/artifact/index.html','w').write(s)
print(s.count('onmap" href="https'), '<!--MAP' in s)
