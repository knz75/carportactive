#!/usr/bin/env python3
# Добавляет ролик к странице города.
# Использование (из ~/sites/carportactive): python3 studio/dodaj_film.py <город> <ссылка или ID YouTube> [pion]
#   pion - для вертикального ролика 9:16 (Shorts)
# Пример: python3 studio/dodaj_film.py pruszkow https://youtu.be/XXXXXXXXXXX
import json, re, sys
from datetime import date
from pathlib import Path

args = [a for a in sys.argv[1:] if a != "pion"]
pion = "pion" in sys.argv[1:]
if len(args) != 2:
    sys.exit("Użycie: python3 studio/dodaj_film.py <город> <ссылка или ID> [pion]")
slug, src = args
if not Path("static/okolice", slug).is_dir():
    sys.exit(f"Нет страницы города '{slug}' в static/okolice")
m = re.search(r"(?:youtu\.be/|v=|shorts/|embed/)([A-Za-z0-9_-]{11})", src) or re.fullmatch(r"([A-Za-z0-9_-]{11})", src)
if not m:
    sys.exit("Не вижу ID видео (11 символов) в: " + src)
f = Path("studio/filmy.json")
d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
d[slug] = {"id": m.group(1), "date": date.today().isoformat()}
if pion:
    d[slug]["pion"] = True
f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print("Записано:", slug, d[slug])
