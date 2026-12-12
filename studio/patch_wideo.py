#!/usr/bin/env python3
# Одноразовая правка генератора страниц городов: показывает ролик YouTube, если он указан в studio/filmy.json.
# Запускать из папки сайта: python3 studio/patch_wideo.py
import sys
from pathlib import Path

F = Path("src/make_okolice.py")
if not F.exists():
    sys.exit("Не нахожу src/make_okolice.py - запусти из ~/sites/carportactive")
s = F.read_text(encoding="utf-8")
if "FILMY" in s:
    sys.exit("Уже применено, ничего не меняю")

A1 = "from make_moduly import M\n"
N1 = A1 + '''import json
try:
    FILMY = json.load(open("studio/filmy.json", encoding="utf-8"))
except FileNotFoundError:
    FILMY = {}
'''

A2 = '''    ld = {"@context": "https://schema.org", "@graph": ['''
N2 = '''    film = FILMY.get(s)
    film_html = ""
    if film:
        vid = film["id"]
        box = "max-width:360px;aspect-ratio:9/16" if film.get("pion") else "max-width:800px;aspect-ratio:16/9"
        ttl = f"Montaż wiaty samochodowej {name} - CarportActive"
        film_html = (f'<section class="sec sec-zinc"><div class="wrap"><div class="narrow">'
                     f'<h2 class="sec-title">Film: wiaty garażowe - {e(name)}</h2>'
                     f'<div style="{box};margin:16px auto 0"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" '
                     f'title="{e(ttl)}" loading="lazy" allow="encrypted-media; picture-in-picture" allowfullscreen '
                     f'style="width:100%;height:100%;border:0"></iframe></div></div></div></section>\\n\\n')
''' + A2

A3 = '''    body = f\'\'\'{header()}
<main>
<section class="art-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Ścieżka"><a href="/">CarportActive</a> / <a href="/okolice/">Obszar działania</a> / {e(name)}</nav>'''
N3 = '''    if film:
        ld["@graph"].append({"@type": "VideoObject", "name": f"Montaż wiaty samochodowej {name} - CarportActive",
                             "description": f"Wiaty garażowe i montaż - {name} i okolice. CarportActive, Pruszków.",
                             "thumbnailUrl": [f"https://i.ytimg.com/vi/{film['id']}/hqdefault.jpg"],
                             "uploadDate": film["date"] + ("" if "T" in film["date"] else "T12:00:00+01:00"), "embedUrl": f"https://www.youtube.com/embed/{film['id']}"})
''' + A3

A4 = '''<section class="sec">
  <div class="wrap">
    <h2 class="sec-title">Najbliższe realizacje</h2>'''
N4 = "{film_html}" + A4

for a in (A1, A2, A3, A4):
    if s.count(a) != 1:
        sys.exit("Файл отличается от ожидаемого (место для вставки найдено %d раз). Ничего не изменено. Пришли make_okolice.py." % s.count(a))
for a, n in ((A1, N1), (A2, N2), (A3, N3), (A4, N4)):
    s = s.replace(a, n)
F.write_text(s, encoding="utf-8")
print("Готово: src/make_okolice.py обновлён")
