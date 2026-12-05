"""Jednorazowa poprawka artykułów Poradnika (06.12.2026), uruchamiana na serwerze z katalogu pseo/.
1. Słupy 100 x 100 x 2 mm we wszystkich artykułach (wydane + kolejka) i w facts.json.
2. Porównanie z marketowym profilem 40 x 40 mm bez "ścianki 2 mm" (nasz profil też ma 2 mm).
3. Artykuł o betonie: konkretna liczba (0,2 m³ na słup) w pierwszym akapicie.
4. Duplikaty: artykuł, który jest już w wydane/, a trafił z powrotem do kolejka/ - usuwamy z kolejki
   (opublikowana wersja zostaje, z poprawkami z pkt 1-3).
"""
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
KOLEJKA, WYDANE = os.path.join(HERE, "kolejka"), os.path.join(HERE, "wydane")

SUBS = [
    (r"100 ?x ?100 ?x ?3 ?mm", "100 x 100 x 2 mm"),
    (r"100x100x3", "100x100x2"),
    (r"100 ?× ?100 ?× ?3", "100×100×2"),
    (r"40 x 40 mm o ściance (zaledwie )?2 mm", "40 x 40 mm"),
    (r"40 x 40 mm ze ścianką 2 mm", "40 x 40 mm"),
    (r"40 na 40 mm o ściance 2 mm", "40 na 40 mm"),
    (r"40 x 40 mm o sciance (zaledwie )?2 mm", "40 x 40 mm"),   # stare teksty bez polskich znaków
]
BETON_OLD_WSTEP = "Odpowiedź zależy od wielkości wykopu, ale sprawdzonym standardem jest dół o wymiarach 50 x 50 x 80 cm."
BETON_NEW_WSTEP = ("Przy dole 50 x 50 x 80 cm na jeden słup wychodzi około 0,2 m³ betonu. Przy wiacie 6 x 6 m na 9 słupach "
                   "to ok. 1,8 m³ - zamów trochę więcej, bo część betonu idzie w grunt i na straty.")
BETON_OLD_AKAPIT = "mnożysz objętość takiego dołu przez liczbę wszystkich słupów w projekcie."
BETON_NEW_AKAPIT = "mnożysz objętość takiego dołu (0,5 x 0,5 x 0,8 m = 0,2 m³) przez liczbę wszystkich słupów w projekcie."


def fix_text(s):
    for a, b in SUBS:
        s = re.sub(a, b, s)
    s = s.replace(BETON_OLD_WSTEP, BETON_NEW_WSTEP).replace(BETON_OLD_AKAPIT, BETON_NEW_AKAPIT)
    return s


def fix_file(p):
    raw = open(p, encoding="utf-8").read()
    new = fix_text(raw)
    if new != raw:
        json.loads(new)  # musi zostać poprawnym JSON-em
        open(p, "w", encoding="utf-8").write(new)
        return True
    return False


wydane = {os.path.basename(p) for p in glob.glob(os.path.join(WYDANE, "*.json"))}
dups = [p for p in glob.glob(os.path.join(KOLEJKA, "*.json")) if os.path.basename(p) in wydane]
for p in dups:
    os.remove(p)
changed = [p for p in glob.glob(os.path.join(WYDANE, "*.json")) + glob.glob(os.path.join(KOLEJKA, "*.json"))
           + [os.path.join(HERE, "facts.json")] if fix_file(p)]
left = [p for p in glob.glob(os.path.join(HERE, "*", "*.json")) + [os.path.join(HERE, "facts.json")]
        if re.search(r"100 ?[x×] ?100 ?[x×] ?3", open(p, encoding="utf-8").read())]
print(f"duplikaty usunięte z kolejki: {len(dups)} | poprawione pliki: {len(changed)} | zostało 3 mm: {len(left)}")
beton = [p for p in glob.glob(os.path.join(HERE, "*", "fundamenty-pod-wiate-ile-betonu-na-slup.json")) if "0,2 m³" in open(p, encoding="utf-8").read()]
print("artykuł o betonie z liczbą 0,2 m³:", "TAK" if beton else "NIE - tekst na serwerze jest inny, daj znać")
