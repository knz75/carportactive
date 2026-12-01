#!/usr/bin/env python3
# Использование: python3 studio/prompt.py <slug>
# slug - адрес страницы: город из /okolice/ (pruszkow) или статья из /poradnik/ (blaszak-czy-zamknieta-wiata)
# Печатает промт для Flow и текст для наложения на ролик, сохраняет в studio/prompty/<slug>.txt
import json, re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DOMAIN = "carportactive.pl"


def miasto(slug):
    f = BASE / "static" / "okolice" / slug / "index.html"
    if not f.exists():
        return None
    m = re.search(r"<h1>Wiaty garażowe - (.+?) i okolice</h1>", f.read_text(encoding="utf-8"))
    return m.group(1) if m else None


def artykul(slug):
    for d in ("wydane", "kolejka"):
        f = BASE / "pseo" / d / (slug + ".json")
        if f.exists():
            return json.loads(f.read_text(encoding="utf-8"))
    return None


def main():
    if len(sys.argv) != 2:
        sys.exit("Użycie: python3 studio/prompt.py <slug>")
    slug = sys.argv[1].strip("/").split("/")[-1]
    m = miasto(slug)
    a = None if m else artykul(slug)
    if m:
        video = (f"carportactive.pl реклама вят. Камера летит с космоса, пролетает над Польшей, потом знак {m}. "
                 f"Пролетает к частному дому, где перед гаражом стоит машина под вятой. "
                 f"В конце слоган: montaż wiaty samochodowej {m}")
        teksty = [DOMAIN]
    elif a:
        video = (f"carportactive.pl реклама вят. Тема ролика: {a['tytul']}. "
                 f"Показать это во дворе частного дома, рядом вята.")
        teksty = [DOMAIN, a["tytul"]]
    else:
        sys.exit(f"Не нашёл страницу '{slug}' ни в okolice, ни в poradnik/kolejka")

    wynik = ("ПРОМТ ДЛЯ FLOW (картинку-логотип прикрепи сам, формат 9:16 выбери сам):\n" + video +
             "\n\nТЕКСТ ДЛЯ НАЛОЖЕНИЯ НА РОЛИК:\n" + "\n".join("- " + t for t in teksty) + "\n")
    out = BASE / "studio" / "prompty"
    out.mkdir(parents=True, exist_ok=True)
    (out / (slug + ".txt")).write_text(wynik, encoding="utf-8")
    print(wynik)


if __name__ == "__main__":
    main()
