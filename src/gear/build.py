#!/usr/bin/env python3
"""Страница /iceland/gear «Что взять в Исландию». Запуск: python3 src/gear/build.py
Собирает iceland/gear/index.html. Картинки вещей: img/gear/.
Тексты и ссылки: список G. Раскладка телефона: ROWS (стенд 390 x MH), компьютера: DR (1200 x DH).
Ряд = (низ картинок, [(центр x, [(картинка, высота)], зазор, табличка, макс. ширина)])."""
import re,json,html,pathlib
from PIL import Image
ROOT=pathlib.Path(__file__).resolve().parents[2]
U=[
 "https://www.decathlon.co.il/p/339021-103393-%D7%A4%D7%95%D7%A0%D7%A6-%D7%95-%D7%9C%D7%94%D7%92%D7%A0%D7%94-%D7%9E%D7%A4%D7%A0%D7%99-%D7%92%D7%A9%D7%9D-%D7%93%D7%92%D7%9D-forclaz-mt-50-%D7%9B%D7%97%D7%95%D7%9C.html",
 "https://www.decathlon.co.il/p/350837-131784-מעיל-גשם-לגברים-דגם-fullzip-שחור.html",
 "https://www.decathlon.co.il/p/352054-129527-%D7%9E%D7%A2%D7%99%D7%9C-%D7%92%D7%A9%D7%9D-%D7%97%D7%A6%D7%99-%D7%A8%D7%95%D7%9B%D7%A1%D7%9F-%D7%9C%D7%92%D7%91%D7%A8%D7%99%D7%9D.html",
 "https://www.decathlon.co.il/p/134585-84818-%D7%9E%D7%A2%D7%99%D7%9C-%D7%92%D7%A9%D7%9D-%D7%A2%D7%9E%D7%99%D7%93-%D7%91%D7%A8%D7%95%D7%97-%D7%95%D7%91%D7%9E%D7%99%D7%9D-%D7%9C%D7%A0%D7%A9%D7%99%D7%9D-%D7%A8%D7%95%D7%9B%D7%A1%D7%9F-%D7%9E%D7%9C%D7%90-%D7%93%D7%92%D7%9D-raincut-%D7%9C%D7%91%D7%9F.html",
 "https://www.decathlon.co.il/p/345947-100724-מכנסי-טיולים-עמידים-במים-לגברים-דגם-nh500-imper-שחור.html",
 "https://www.decathlon.co.il/iw/%D7%9E%D7%9B%D7%A0%D7%A1%D7%99-%D7%98%D7%99%D7%95%D7%9C%D7%99%D7%9D-%D7%A0%D7%A9%D7%99%D7%9D/193191-40959-women-s-country-walking-waterproof-over-trousers-raincut.html",
 "https://shoesonline.co.il/shop/men/merrell/",
 "https://shop.lametayel.co.il/389_merrell",
 "https://shop.lametayel.co.il/%D7%93%D7%A3-%D7%94%D7%91%D7%99%D7%AA/14118/%D7%A0%D7%A2%D7%9C%D7%99-%D7%98%D7%99%D7%95%D7%9C%D7%99%D7%9D-%D7%9C%D7%92%D7%91%D7%A8%D7%99%D7%9D-salomon-x-ultra-360-mid-gtx",
 "https://shoesonline.co.il/shop/hiking-shoes/salomon"
]
poncho,r1,r2,r3,p1,p2,m1,m2,s1,s2=U
svgs=[('https://t.me/peterklots', '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M9.8 15.3l-.4 5.3c.6 0 .8-.3 1.1-.6l2.6-2.5 5.4 4c1 .5 1.7.3 2-.9l3.6-17c.3-1.5-.6-2.1-1.6-1.7L1.3 9.8c-1.4.6-1.4 1.4-.3 1.8l5.4 1.7L19 5.4c.6-.4 1.1-.2.7.2z"/></svg>', 'Telegram'), ('https://wa.me/972534380344', '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.8-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.7a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.2-.2-.5-.3z"/></svg>', 'WhatsApp')]
D='decathlon.co.il'; SO='shoesonline.co.il'; LA='lametayel.co.il'
# ключ, название, обязательно, коротко, подробно, ссылки(имя, для кого, адрес, магазин), картинки{имя:(моб x,y,w),(комп x,y,w)}, подпись моб(x,y,w), комп(x,y,w), точка(картинка, доли x,y) моб, комп
M='муж.';W='жен.'
# ключ, название, обязательно, коротко, подробно, ссылки для окна, ссылки в подписи, картинки{имя:(моб x,y,w),(комп x,y,w)}, подпись: центр x, y, макс. ширина
G=[
('rain','Дождевик',1,'Quechua, Декатлон',f'Это может быть плащ или очень простой и дешёвый, но непромокаемый дождевик, например из Декатлона. Одноразовый дождевик из плёнки не подойдёт. <a href="{poncho}" target="_blank" rel="noopener">Дождевик-пончо</a> тоже не рекомендую: сильным ветром его разметает.',
 [('Quechua Fullzip','мужской',r1,D),('Quechua с короткой молнией','мужской',r2,D),('Quechua Raincut','женский',r3,D)],
 [('Fullzip',[(M,r1)]),('С короткой молнией',[(M,r2)]),('Raincut',[(W,r3)])],{'rain':((4,0,138),(48,0,300))},(73,142,130),(198,334,260)),
('hat','Шапка',1,'','',[],[],{'hat':((160,0,60),(380,0,100))},(190,63,100),(430,112,140)),
('thermo','Термобельё',0,'','',[],[],{'thermotop':((238,0,84),(785,0,200)),'thermobot':((330,2,46),(1000,4,146))},(280,79,120),(885,186,160)),
('gloves','Лёгкие перчатки',0,'По желанию','',[],[],{'gloves':((160,106,60),(630,8,116))},(191,155,130),(688,114,170)),
('jacket','Куртка',0,'Лёгкий пуховик','Лёгкий пуховик, парка или демисезонная куртка. По опыту лёгкий пуховик типа Uniqlo - на грани. Можно лёгкую куртку типа горнолыжной, особенно если она водозащитная: тогда защитит от слабого дождя и без дождевика (но дождевик всё равно нужен на случай сильного).',[],[],{'jacket':((264,113,110),(672,226,240))},(319,195,130),(792,420,190)),
('sweater','Тёплый свитер или толстовка',0,'','',[],[],{'hoodie':((2,186,112),(438,172,222))},(58,303,112),(549,418,190)),
('pants','Штаны - две пары',0,'','Не обязательно трекинговые, можно любые, но трекинговые обычно быстро сохнут. Вторая пара нужна как минимум на случай, если первые промокнут.',[],[],{'pants1':((120,202,57),(62,492,146)),'pants2':((179,202,57),(222,492,146))},(178,305,130),(215,766,200)),
('rainpants','Непромокаемые штаны',0,'Поверх обычных','Надеваются поверх обычных штанов. Есть в Декатлоне, там же, где и дождевики.',
 [('Quechua NH500 Imper','мужские',p1,D),('Quechua Raincut','женские',p2,D)],[('NH500 Imper',[(M,p1)]),('Raincut',[(W,p2)])],{'rainpants':((288,236,62),(446,492,152))},(319,345,130),(522,770,220)),
('shoes','Обувь - две пары',0,'Хотя бы одна непромокаемая','Желательно, чтобы ни одна из них не была кроссовками в сетку, и хотя бы одна должна быть относительно непромокаемой: трекинговые ботинки или кроссовки с мембраной Gore-Tex (GTX) или аналогичной waterproof, ботинки типа Timberland или Blundstone - главное, не то, что промокнет буквально от нескольких капель. Мы будем ходить по земле, по берегам, иногда по грязи, поэтому нужно что-то более-менее стойкое. Вторая пара обязательна на случай, если первая промокнет.',
 [('Merrell Moab 3 Mid GTX','мужские',m1,SO),('Merrell Moab 3 Mid GTX','женские',m2,LA),('Salomon X Ultra 360 Mid GTX','мужские',s1,LA),('Salomon X Ultra 360 Mid GTX','женские',s2,SO)],
 [('Merrell Moab 3 GTX',[(M,m1),(W,m2)]),('Salomon X Ultra GTX',[(M,s1),(W,s2)])],{'boots':((4,345,150),(650,694,264)),'sneakers':((164,339,48),(938,688,88))},(106,396,190),(838,794,330)),
('swim','Купальник или плавки',0,'Для лагун и купален','Для лагун и горячих купален.',[],[],{'swimsuit':(0,0),'swim':(0,0)},(312,460,160),(732,588,206)),
('slippers','Тапочки-шлёпки и полотенце',0,'Туда же','Для того же самого - лагуны и купальни.',[],[],{'towel':((10,452,74),(858,484,122)),'slides':((92,460,50),(1000,484,92))},(208,486,130),(985,602,280)),
]
MH,DH=541,800
G+=[
('glasses','Солнечные очки',0,'Бывает и солнце','Да, в Исландии бывает и солнце.',[],[],{'glasses':((0,0,1),(562,990,116))},(0,0,130),(620,1036,230)),
('spf','Крем SPF',0,'Солнце активное, даже когда облачно','В Исландии очень активное солнце, даже когда облачно.',[],[],{'spf':((0,0,1),(355,922,38))},(0,0,130),(374,1036,230)),
('mask','Маска для\u00a0сна',0,'Летом белые ночи','В Исландии летом белые ночи. Рекомендую эту маску, сам пользуюсь ей много лет.',[('Моя маска для сна','','https://aliexpress.com/item/4001230119480.html','aliexpress.com')],[('Моя маска',[('на AliExpress','https://aliexpress.com/item/4001230119480.html')])],{'mask':((0,0,1),(823,976,124))},(0,0,130),(885,1036,230)),
('backpack','Рюкзак',0,'Для личных вещей и прогулок','Небольшой рюкзак для личных вещей и прогулок.',[],[],{'backpack':((0,0,1),(88,846,110))},(0,0,130),(143,1036,230)),
]
# Раскладка телефона: сетка. Ряд = (низ картинок y, [(центр x, [(картинка, высота)], зазор, ключ таблички, макс. ширина)])
SZ0={p.stem:Image.open(p).size for p in (ROOT/'img/gear').glob('*.webp')}
ROWS=[
 (102,[(68,[('hoodie',100)],0,'sweater',106),(195,[('rain',100)],0,'rain',124),(322,[('jacket',88)],0,'jacket',124)]),
 (243,[(69,[('thermotop',68),('thermobot',96)],2,'thermo',124),(195,[('rainpants',96)],0,'rainpants',114),(321,[('pants1',96),('pants2',96)],3,'pants',126)]),
 (343,[(62,[('swimsuit',62),('swim',40)],4,'swim',92),(195,[('boots',38),('sneakers',44)],3,'shoes',150),(328,[('towel',49),('slides',45)],4,'slippers',116)]),
 (447,[(68,[('hat',47)],0,'hat',124),(195,[('backpack',60)],0,'backpack',100),(322,[('gloves',46)],0,'gloves',124)]),
 (517,[(68,[('glasses',21)],0,'glasses',124),(195,[('spf',32)],0,'spf',100),(322,[('mask',27)],0,'mask',124)]),
]
MOB={}
for bot,cells in ROWS:
    for cx,ims,gap,key,mw in cells:
        ws=[h*SZ0[f][0]/SZ0[f][1] for f,h in ims];x=cx-(sum(ws)+gap*(len(ws)-1))/2
        for (f,h),w in zip(ims,ws): MOB[f]=((round(x,1),round(bot-h,1),round(w,1)),);x+=w+gap
        MOB['l-'+key]=(cx,bot+2,mw)
# Раскладка компьютера: 5 колонок, 3 ряда, та же запись
DR=[
 (206,[(125,[('thermotop',138),('thermobot',188)],4,'thermo',220),(363,[('hoodie',200)],0,'sweater',170),(600,[('rain',206)],0,'rain',230),(837,[('jacket',176)],0,'jacket',215),(1075,[('pants1',188),('pants2',188)],8,'pants',220)]),
 (508,[(125,[('rainpants',160)],0,'rainpants',220),(363,[('towel',96),('slides',82)],8,'slippers',180),(600,[('boots',62),('sneakers',74)],5,'shoes',240),(837,[('swimsuit',134),('swim',84)],10,'swim',215),(1075,[('backpack',136)],0,'backpack',220)]),
 (722,[(125,[('hat',84)],0,'hat',200),(363,[('glasses',36)],0,'glasses',215),(600,[('spf',74)],0,'spf',190),(837,[('mask',48)],0,'mask',215),(1075,[('gloves',84)],0,'gloves',200)]),
]
DM={}
for bot,cells in DR:
    for cx,ims,gap,key,mw in cells:
        ws=[h*SZ0[f][0]/SZ0[f][1] for f,h in ims];x=cx-(sum(ws)+gap*(len(ws)-1))/2
        for (f,h),w in zip(ims,ws): DM[f]=(round(x,1),round(bot-h,1),round(w,1));x+=w+gap
        DM['l-'+key]=(cx,bot+8,mw)
for g in G:
    for f in g[7]: g[7][f]=(MOB[f][0],DM[f])
G=[(*g[:8],MOB['l-'+g[0]],DM['l-'+g[0]]) for g in G]
CK='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l5 5 9-11"/></svg>'
SZ=SZ0
stage=''
for k,name,must,short,full,links,gl,imgs,lm,ld in G:
    for f,(m,d) in imgs.items():
        v=';'.join(f'--{a}:{b}' for a,b in zip(('mx','my','mw','dx','dy','dw'),(*m,*d)))
        stage+=f'<button class="pic" data-k="{k}" data-f="{f}" style="{v}" aria-label="{name}: подробнее"><img src="../../img/gear/{f}.webp" width="{SZ[f][0]}" height="{SZ[f][1]}" alt=""></button>\n'
    v=';'.join(f'--{a}:{b}' for a,b in zip(('mx','my','mw','dx','dy','dw'),(*lm,*ld)))
    li=''.join('<li>'+(f'<a href="{html.escape(q[0][1])}" target="_blank" rel="noopener">{n} {q[0][0]}</a>' if len(q)==1 else n+' '+' '.join(f'<a href="{html.escape(u)}" target="_blank" rel="noopener" aria-label="{n} {w}">{w}</a>' for w,u in q))+'</li>' for n,q in gl)
    stage+=f'<div class="lab" id="l-{k}" data-k="{k}" style="{v}"><button class="nm" data-k="{k}"><b>{name}</b>'+('<i>Обязательно</i>' if must else '')+(f'<span class=wide>{short}</span>' if short else '')+'</button>'+(f'<ul>{li}</ul>' if li else '')+'</div>\n'
ORD=['rain','rainpants','jacket','hat','sweater','thermo','pants','gloves','shoes','swim','slippers','mask','glasses','spf','backpack']
by={g[0]:g for g in G};lst=''
for k in ORD:
    _,name,must,short,full,links,*_=by[k]
    if k=='mask': lst+='</ul><h2>Что ещё пригодится</h2><ul>'
    li=''.join(f'<li><a href="{html.escape(u)}" target="_blank" rel="noopener">{n}{', '+w if w else ''}</a> <small>{s}</small></li>' for n,w,u,s in links)
    lst+=f'<li class="it" data-k="{k}"><button class="chk" aria-pressed="false" aria-label="Собрано: {name}">{CK}</button><div><h3>{name}'+(' <i>обязательно</i>' if must else '')+'</h3>'+(f'<p>{full or short}</p>' if full or short else '')+(f'<ul>{li}</ul>' if li else '')+'</div></li>\n'
data={k:dict(n=name,m=must,t=full or short,p=[[f,DM[f][2],round(DM[f][2]*SZ0[f][1]/SZ0[f][0],1)] for f in imgs],l=[list(x) for x in links]) for k,name,must,short,full,links,gl,imgs,*_ in G}
page=f'''<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Что взять в Исландию - Klots Travel</title>
<meta name="description" content="Что взять с собой в Исландию: одежда и обувь, деньги, багаж. Памятка для участников поездки Klots Travel.">
<meta name="robots" content="index, follow">
<link rel="icon" href="../../img/favicon.png" type="image/png">
<link rel="canonical" href="https://klotstravel.com/iceland/gear/">
<meta property="og:title" content="Что взять в Исландию">
<meta property="og:description" content="Одежда, обувь и полезные вещи для поездки: раскладка и список со ссылками.">
<meta property="og:image" content="https://klotstravel.com/img/og.jpg">
<style>
@font-face{{font-family:Jost;font-weight:400;font-display:swap;src:url(../../fonts/jost-cyrillic-400-normal.woff2) format("woff2");unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}}
@font-face{{font-family:Jost;font-weight:400;font-display:swap;src:url(../../fonts/jost-latin-400-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215}}
@font-face{{font-family:Jost;font-weight:500;font-display:swap;src:url(../../fonts/jost-cyrillic-500-normal.woff2) format("woff2");unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}}
@font-face{{font-family:Jost;font-weight:500;font-display:swap;src:url(../../fonts/jost-latin-500-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215}}
@font-face{{font-family:Jost;font-weight:700;font-display:swap;src:url(../../fonts/jost-cyrillic-700-normal.woff2) format("woff2");unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}}
@font-face{{font-family:Jost;font-weight:700;font-display:swap;src:url(../../fonts/jost-latin-700-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215}}
:root{{color-scheme:light;--red:#b81a1a;--ink:#141414;--mut:#5d5a54;--bg:#e6e3dd}}
*{{box-sizing:border-box;min-width:0}}
html{{-webkit-text-size-adjust:100%;scrollbar-gutter:stable}}html:has(dialog[open]){{overflow:hidden}}
body{{margin:0;background:#fff;color:var(--ink);font:16px/1.5 Jost,Arial,sans-serif;overflow-x:clip;-webkit-font-smoothing:antialiased}}
button{{font:inherit;color:inherit;background:none;border:0;padding:0;cursor:pointer;-webkit-tap-highlight-color:transparent}}
a{{color:inherit}}h1,h2,h3,p{{margin:0}}
:focus-visible{{outline:3px solid var(--red);outline-offset:3px;border-radius:6px}}
.top{{position:sticky;top:0;z-index:20;background:#fff;border-bottom:1px solid #e4e1da}}
.top div{{max-width:1240px;margin:auto;padding:12px 16px;display:flex;justify-content:space-between;align-items:center;gap:12px}}
.logo{{font-weight:700;font-size:19px;text-decoration:none}}.back{{white-space:nowrap;font-size:15px;color:var(--mut);text-decoration:none;padding:6px 0}}
.floor{{background:#d3cec6 url(../../img/gear/wood.jpg) 50% 0/520px auto;padding:8px 0 6px}}
.plate,.lab{{background:#f6ecdb;box-shadow:0 1px 2px rgba(40,30,15,.35),0 3px 8px rgba(40,30,15,.18)}}
.plate{{width:max-content;max-width:calc(100% - 32px);margin:0 auto 8px;padding:4px 14px 5px;text-align:center}}
h1{{font-size:20px;line-height:1.1;font-weight:700}}
.plate p{{font-size:12.5px;line-height:1.25;margin-top:1px}}
.box{{container-type:inline-size;max-width:480px;margin:auto}}
.stage{{--u:min(calc(100cqw/390),max(.81px,calc((100svh - 114px)/{MH})));position:relative;width:calc(390*var(--u));margin:auto;height:calc({MH}*var(--u))}}
.pic,.lab{{position:absolute;left:calc(var(--mx)*var(--u));top:calc(var(--my)*var(--u))}}
.pic{{width:calc(var(--mw)*var(--u))}}
.pic img{{display:block;width:100%;height:auto;filter:drop-shadow(1px 2px 1.5px rgba(30,24,15,.45)) drop-shadow(3px 6px 6px rgba(30,24,15,.28));transition:opacity .2s;pointer-events:none}}
.pic.on img{{opacity:.42}}
.lab{{z-index:3;width:max-content;max-width:calc(var(--mw)*var(--u));transform:translateX(-50%);text-align:center;font-size:calc(11.5*var(--u));line-height:1.22;padding:calc(2*var(--u)) calc(6*var(--u)) calc(3*var(--u))}}
.nm{{display:block;width:100%;position:relative}}.nm::after{{content:"";position:absolute;inset:calc(-6*var(--u)) calc(-7*var(--u))}}
.lab:has(ul) .nm::after{{bottom:0}}
.nm b{{font-size:calc(12.5*var(--u));font-weight:700;line-height:1.15;display:block}}.nm i{{font-style:normal;font-weight:500;color:var(--red);display:block}}.nm span{{display:block;color:#4d473e}}
/* галочка висит на углу таблички и не занимает места в тексте: табличка не меняет размер */
.on .nm::before{{content:"✓";content:"✓" / "Собрано:";position:absolute;z-index:1;left:calc(-16*var(--u));top:calc(-8*var(--u));width:calc(15*var(--u));height:calc(15*var(--u));border-radius:50%;background:var(--red);color:#fff;font-size:calc(10*var(--u));font-weight:700;line-height:calc(15*var(--u));text-align:center;pointer-events:none}}
.lab ul{{list-style:none;margin:2px 0 0;padding:0}}.lab li{{white-space:nowrap}}
.lab a{{display:inline-block;padding:4px 0;color:var(--red);font-weight:500;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:2px}}
.lab a+a{{margin-left:9px}}
@media(max-width:999px){{.lab ul,.nm .wide{{display:none}}.top div{{padding:8px 16px}}.logo{{font-size:17px}}.back{{font-size:14px;padding:3px 0}}}}
/* телефон лёжа: всё равно прокручивается, поэтому крупнее, чтобы подписи читались */
@media(max-width:999px) and (max-height:500px) and (orientation:landscape){{.stage{{--u:calc(100cqw/390)}}}}
@media(hover:hover){{.pic:hover img{{opacity:.85}}.lab a:hover,.nm:hover b{{text-decoration:underline;text-decoration-thickness:2px}}}}
@media(min-width:1000px){{
 .floor{{background-size:1396px auto;padding:22px 0 30px}}.plate{{padding:12px 34px 14px;margin-bottom:22px}}h1{{font-size:38px}}.plate p{{font-size:17px}}
 .box{{max-width:1200px}}.stage{{--u:calc(100cqw/1200);width:auto;height:calc({DH}*var(--u))}}
 .pic,.lab{{left:calc(var(--dx)*var(--u));top:calc(var(--dy)*var(--u))}}.pic{{width:calc(var(--dw)*var(--u))}}
 .on .nm::before{{left:calc(-23*var(--u));top:calc(-13*var(--u));width:calc(22*var(--u));height:calc(22*var(--u));line-height:calc(22*var(--u));font-size:calc(14*var(--u))}}
 .lab{{max-width:calc(var(--dw)*var(--u));font-size:calc(14.5*var(--u));padding:calc(4*var(--u)) calc(11*var(--u)) calc(5*var(--u))}}.nm b{{font-size:calc(16*var(--u))}}.lab a{{padding:2px 0}}
}}

.list{{max-width:820px;margin:auto;padding:30px 16px 10px}}.list h2{{font-size:26px;line-height:1.15}}.list>p{{margin-top:8px}}.list ul+h2{{margin-top:26px}}.cnt{{font-weight:500}}
.list>ul{{list-style:none;margin:16px 0 0;padding:0}}
.it{{display:grid;grid-template-columns:26px minmax(0,1fr);gap:14px;padding:16px 0;border-top:1px solid #e4e1da}}
.it h3{{font-size:19px;line-height:1.3}}.it h3 i{{font-style:normal;font-weight:500;font-size:15px;color:var(--red);margin-left:4px}}.it p{{margin-top:3px}}
.it p a,.it li a{{color:var(--red);text-underline-offset:3px;text-decoration-thickness:1px}}
.it ul{{list-style:none;margin:6px 0 0;padding:0}}.it li{{padding:5px 0;line-height:1.3}}.it small{{font-size:14px;color:var(--mut)}}
.chk{{position:relative;width:26px;height:26px;border:2px solid #a9a49b;border-radius:7px;background:#fff}}.chk::after{{content:"";position:absolute;inset:-10px}}
.chk svg{{display:block;width:100%;height:100%;fill:none;stroke:#fff;stroke-width:3.4;stroke-linecap:round;stroke-linejoin:round;opacity:0}}
.it.on .chk{{background:var(--red);border-color:var(--red)}}.it.on svg{{opacity:1}}.it.on h3{{color:var(--mut);text-decoration:line-through;text-decoration-thickness:1px}}
.info{{background:#fff;}}.info>div{{max-width:820px;margin:auto;padding:26px 16px;display:grid;gap:18px}}
.info h3{{font-size:20px;line-height:1.2;margin-bottom:6px}}.info p{{max-width:60ch}}
@media(min-width:760px){{.info>div{{grid-template-columns:1fr 1fr;gap:40px}}}}
footer{{background:#fff;border-top:1px solid #e4e1da;text-align:center;padding:30px 16px 40px}}
.msg{{display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:14px}}
.msg a{{display:inline-flex;align-items:center;gap:8px;background:#111;color:#fff;text-decoration:none;font-weight:500;padding:11px 22px 11px 14px;border-radius:40px}}.msg svg{{width:22px;height:22px}}
dialog{{border:0;padding:0;background:#fff;color:var(--ink);width:min(560px,100%);max-width:100%;max-height:88dvh;border-radius:18px;overflow:auto;overscroll-behavior:contain}}
dialog::backdrop{{background:rgba(20,18,14,.5)}}
@media(max-width:640px){{dialog{{margin:auto 0 0;border-radius:18px 18px 0 0}}}}
.sh{{padding:20px 20px 24px}}.sh header{{display:flex;justify-content:space-between;gap:12px;align-items:start}}
.sh h2{{font-size:26px;line-height:1.15}}.sh .must{{color:var(--red);font-weight:500}}
.x{{flex:none;width:44px;height:44px;margin:-8px -10px 0 0;font-size:30px;line-height:1}}
.im{{display:flex;justify-content:center;align-items:flex-end;gap:8px;background:#d3cec6 url(../../img/gear/wood.jpg) 0 0/620px;border-radius:12px;margin:12px 0 14px;padding:8px}}.im img{{height:auto;flex:none;align-self:center}}.im img+img,.im img:has(+img){{align-self:flex-end}}
.sh .t a{{color:var(--red)}}
.big{{margin-top:12px}}.big a{{display:flex;justify-content:space-between;gap:12px;align-items:center;min-height:52px;padding:8px 0;border-top:1px solid #e4e1da;text-decoration:none;line-height:1.25}}
.big b{{font-weight:500;color:var(--red)}}.big i{{font-style:normal;color:var(--mut);display:block;font-size:15px}}.big em{{font-style:normal;color:var(--mut);font-size:14px;flex:none}}
.pack{{margin-top:16px;width:100%;min-height:50px;border-radius:40px;background:#111;color:#fff;font-weight:500}}.pack.on{{background:#fff;color:var(--ink);box-shadow:inset 0 0 0 2px #111}}
@media(prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
</style></head><body>
<header class="top"><div><a class="logo" href="../../">KLOTSTRAVEL.COM</a><a class="back" href="../">← Все поездки</a></div></header>
<script src="../back.js?2"></script>
<main>
<div class="floor"><div class="plate"><h1>Что взять в Исландию</h1><p>Нажмите на вещь, чтобы узнать подробнее</p></div>
<div class="box"><div class="stage" id="stage">
{stage}</div></div></div>
<section class="list"><h2>Одежда и обувь</h2>
<p>Погода в Исландии непредсказуемая: примерно от +5 до +15, и в любой момент может быть солнце, дождь или ветер. Поэтому важно подготовиться к любым поворотам погоды, чтобы было комфортно.</p>
<p class="cnt">Отмечайте, что уже собрали: <span id="cnt">0</span> из {len(G)}</p>
<ul>
{lst}</ul></section>
<div class="info"><div>
<section><h3>Деньги</h3><p>Валюта - исландская крона. Менять деньги не надо: в Исландии оплату картой принимают в 100% мест, а кое-где даже не принимают наличные.</p></section>
<section><h3>Багаж</h3><p>Рекомендую не брать большие чемоданы: маленький чемодан под ручную кладь и рюкзак. По опыту этого всегда всем хватает. А если все возьмут большие чемоданы, мы можем не влезть в машины :)</p></section>
</div></div></main>
<footer>Остались вопросы? Напишите мне:<div class="msg">{''.join(f'<a href="{u}" target="_blank" rel="noopener">{s}{n}</a>' for u,s,n in svgs)}</div></footer>
<dialog id="dlg" aria-labelledby="dt"><div class="sh" id="sh"></div></dialog>
<script>{{
const G={json.dumps(data,ensure_ascii=False)};
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],stage=$('#stage'),dlg=$('#dlg'),sh=$('#sh'),KEY='kt-gear-iceland';
let S={{}};try{{S=JSON.parse(localStorage.getItem(KEY)||'{{}}')||{{}}}}catch(e){{}}
function paint(){{
 for(const e of $$('.pic,.lab,.it'))e.classList.toggle('on',!!S[e.dataset.k]);
 for(const e of $$('.it .chk'))e.setAttribute('aria-pressed',!!S[e.closest('.it').dataset.k]);
 $('#cnt').textContent=Object.keys(G).filter(k=>S[k]).length;
}}
for(const e of $$('.it .chk'))e.onclick=()=>tog(e.closest('.it').dataset.k);
function tog(k){{S[k]=!S[k];try{{localStorage.setItem(KEY,JSON.stringify(S))}}catch(e){{}}paint()}}
function pics(p){{ // одинаковый масштаб для всех картинок вещи, как на раскладке
 const w=Math.min(520,innerWidth-40)-16-8*(p.length-1),s=Math.min(170/Math.max(...p.map(a=>a[2])),w/p.reduce((n,a)=>n+a[1],0));
 return p.map(a=>`<img src="../../img/gear/${{a[0]}}.webp" width="${{Math.floor(a[1]*s)}}" height="${{Math.floor(a[2]*s)}}" style="width:${{Math.floor(a[1]*s)}}px" alt="">`).join('');
}}
function show(k){{const g=G[k];
 sh.innerHTML=`<header><div><h2 id="dt">${{g.n}}</h2>${{g.m?'<p class="must">Обязательно</p>':''}}</div><button class="x" aria-label="Закрыть">×</button></header><div class="im">${{pics(g.p)}}</div><p class="t">${{g.t}}</p>${{g.l.length?'<div class="big">'+g.l.map(a=>`<a href="${{a[2]}}" target="_blank" rel="noopener"><span><b>${{a[0]}}</b><i>${{a[1]}}</i></span><em>${{a[3]}}</em></a>`).join('')+'</div>':''}}<button class="pack"></button>`;
 const p=sh.querySelector('.pack'),f=()=>{{p.textContent=S[k]?'Собрано. Убрать отметку':'Отметить, что собрано';p.classList.toggle('on',!!S[k])}};f();p.onclick=()=>{{tog(k);f()}};sh.querySelector('.x').onclick=()=>dlg.close();dlg.showModal();dlg.scrollTop=0;
}}
stage.addEventListener('click',e=>{{const m=e.target.closest('.pic,.nm');if(m)show(m.dataset.k)}});
dlg.addEventListener('click',e=>{{if(e.target===dlg)dlg.close()}});
paint();
}}</script></body></html>'''
(ROOT/'iceland/gear/index.html').write_text(page,encoding='utf-8')
print('ok /iceland/gear')
