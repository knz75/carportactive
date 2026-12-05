import os
import sys
from layout import *

# Rozdział "Zadaszenia aluminiowe": systemy Deponti, które montujemy.
# Bez cen - tylko oferta i zapytanie. Żeby dodać nowy typ: wrzuć zdjęcia do static/img/zadaszenia/ i dopisz słownik do TYPES.
# Podgląd (noindex): python3 src/make_zadaszenia.py --preview  ->  static/podglad/zadaszenia/...
# Wersja na sieć:    python3 src/make_zadaszenia.py
PREVIEW = "--preview" in sys.argv
OUT = "static/podglad/zadaszenia" if PREVIEW else "static/zadaszenia"
IMG_DIR = "/img/zadaszenia/"
NOTE_PRICE = "Wycena indywidualna."

DEPENDS_COMMON = [
    "Wymiary: szerokość i wysięg zadaszenia.",
    "Wersja wolnostojąca albo przy ścianie budynku.",
    "Kolor konstrukcji.",
    "Fundamenty i rodzaj podłoża.",
    "Dodatki: sterowanie oświetleniem, odprowadzenie wody, elementy boczne.",
    "Dostawa i termin realizacji, które potwierdzamy przy wycenie.",
]

TYPES = [
    dict(
        slug="pinela-carport",
        short="Pinela Carport",
        h1="Aluminiowy carport Pinela - nowoczesna wiata z oświetleniem LED",
        title="Aluminiowy carport Pinela - nowoczesna wiata na samochód | CarportActive",
        desc="Aluminiowy carport Pinela: płaski dach z blachy trapezowej, oświetlenie LED w rynnie, wersja wolnostojąca lub przy ścianie. Montaż CarportActive, wycena indywidualna.",
        lead="Aluminiowa wiata o prostej, kubistycznej bryle, z oświetleniem LED w rynnie. Dla osób, które chcą lekkiej konstrukcji, która nie rdzewieje, i nowoczesnego wyglądu przy domu.",
        # (plik, alt, podpis)
        imgs=[
            ("pinela-carport-1.jpg", "Aluminiowy carport Pinela w kolorze antracyt przy nowoczesnym domu", "Carport Pinela w kolorze antracyt"),
            ("pinela-carport-2.jpg", "Aluminiowa wiata Pinela Carport z oświetleniem LED pod dachem", "Oświetlenie LED w rynnie carportu"),
        ],
        what=[
            "Konstrukcja z aluminium: lekka i odporna na korozję.",
            "Dach z blachy trapezowej z włókniną antykondensacyjną, która chroni przed skroplinami wody.",
            "Oświetlenie LED w rynnie dostarczane w standardzie.",
            "Wersja wolnostojąca albo przy ścianie budynku.",
            "Bryła przygotowana tak, że można dołożyć panele fotowoltaiczne albo zielony dach.",
            "Zadaszenia można łączyć w większe układy: 2 albo 4 systemy obok siebie.",
        ],
        specs=[
            "Szerokość: 3000 / 3124 / 3500 / 4000 / 4088 / 4500 / 5052 / 6016 / 6980 mm.",
            "Wysięg: 3000 / 3500 / 4000 / 4500 / 5052 mm.",
            "Maksymalna wysokość: 2800 mm.",
            "Kolory: biel drogowa (RAL 9016), antracyt (RAL 7024), czarny (RAL 9005).",
            "Słupy 150x150 mm, rynna 145x300 mm.",
            "Opcjonalne sterowanie Somfy (IO).",
        ],
        depends=DEPENDS_COMMON,
        note="Rozwiązanie dobieramy do Twojej lokalizacji i potwierdzamy przy wycenie.",
    ),
]

TYPE_OPTIONS = [t["short"] + " (aluminium)" for t in TYPES] + ["Inne zadaszenie aluminiowe - omówię szczegóły"]


def img_size(f):
    path = "static" + IMG_DIR + f
    try:
        from PIL import Image
        with Image.open(path) as im:
            return im.size
    except Exception:
        return (1600, 1000)


def check_imgs():
    for t in TYPES:
        for f, *_ in t["imgs"]:
            if not os.path.exists("static" + IMG_DIR + f):
                print("UWAGA: brak zdjęcia static" + IMG_DIR + f)


def contact(sel=""):
    return f'''<section class="sec sec-dark" id="kontakt">
  <div class="wrap contact-grid">
    <div>
      <h2 class="sec-title">Zainteresował Cię ten carport?</h2>
      <p class="sec-intro">Napisz, jakiej wiaty szukasz, jakie mniej więcej wymiary i gdzie ma stanąć. Odezwiemy się w ciągu 24 godzin. {e(NOTE_PRICE)}</p>
    </div>
    <div>
    {form(TYPE_OPTIONS, selected=sel, placeholder="Wymiary (np. 3x6 m), wersja wolnostojąca czy przy ścianie, miejscowość", button="Wyślij zapytanie")}
    </div>
  </div>
</section>'''


def type_page(t):
    url = f"{SITE}/zadaszenia/{t['slug']}/"
    figs = []
    for f, alt, cap in t["imgs"]:
        w, h = img_size(f)
        figs.append(f'      <figure><a href="{IMG_DIR}{f}"><img src="{IMG_DIR}{f}" alt="{e(alt)}" width="{w}" height="{h}" decoding="async"></a><figcaption>{e(cap)}</figcaption></figure>')
    figs = "\n".join(figs)
    what = "\n".join(f"      <li>{e(x)}</li>" for x in t["what"])
    specs = "\n".join(f"      <li>{e(x)}</li>" for x in t["specs"])
    dep = "\n".join(f"      <li>{e(x)}</li>" for x in t["depends"])
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "CarportActive", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Zadaszenia aluminiowe", "item": SITE + "/zadaszenia/"},
        {"@type": "ListItem", "position": 3, "name": t["h1"], "item": url}]}
    body = f'''{header("zadaszenia")}
<main>
<section class="art-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Ścieżka"><a href="/">CarportActive</a> / Zadaszenia aluminiowe / {e(t["short"])}</nav>
    <h1>{e(t["h1"])}</h1>
    <p class="art-lead" style="max-width:720px">{e(t["lead"])}</p>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="works case-photos">
{figs}
    </div>
    <p class="note">Montaż wykonujemy my. {e(NOTE_PRICE)} Stalowe wiaty naszej produkcji znajdziesz w zakładce <a href="/realizacje/">Realizacje</a>.</p>
  </div>
</section>
<section class="sec sec-zinc">
  <div class="wrap"><div class="narrow">
    <h2 class="sec-title">Na czym polega ten carport</h2>
    <ul class="problems">
{what}
    </ul>
  </div></div>
</section>
<section class="sec">
  <div class="wrap"><div class="narrow">
    <h2 class="sec-title">Dostępne wymiary i kolory</h2>
    <ul class="problems">
{specs}
    </ul>
  </div></div>
</section>
<section class="sec sec-zinc">
  <div class="wrap"><div class="narrow">
    <h2 class="sec-title">Od czego zależy cena</h2>
    <ul class="problems">
{dep}
    </ul>
    <p class="answer">{e(t["note"])} {e(NOTE_PRICE)}</p>
  </div></div>
</section>

<!--PORADNIKI:START-->
<!--PORADNIKI:END-->

<section class="sec">
  <div class="wrap"><div class="narrow">
    <h2 class="sec-title">Zobacz także</h2>
    <ul class="link-list"><li><a href="/#wymiary">Stalowe wiaty z naszej oferty: wymiary i ceny</a></li><li><a href="/inspiracje/">Inspiracje: pomysły na nowoczesną wiatę</a></li></ul>
  </div></div>
</section>
{contact(t["short"] + " (aluminium)")}
</main>
{FOOTER}
{FORM_JS}'''
    kw = dict(og_image=IMG_DIR + t["imgs"][0][0], ld=ld)
    if PREVIEW:
        kw["robots"] = "noindex, nofollow"
    return page(t["title"], t["desc"], url, body, **kw)


def index_page():
    """Spis zadaszeń: /zadaszenia/ - lista typów (miejsce na kolejne produkty), zdjęcia prowadzą do stron typów."""
    url = f"{SITE}/zadaszenia/"
    base = "/podglad/zadaszenia/" if PREVIEW else "/zadaszenia/"
    figs = []
    for t in TYPES:
        f, alt, cap = t["imgs"][0]
        w, h = img_size(f)
        figs.append(f'      <figure><a href="{base}{t["slug"]}/"><img src="{IMG_DIR}{f}" alt="{e(alt)}" width="{w}" height="{h}" decoding="async"></a><figcaption>{e(t["short"])}</figcaption></figure>')
    items = "\n".join(f'      <li><a href="{base}{t["slug"]}/"><b>{e(t["short"])}</b> - {e(t["lead"])}</a></li>' for t in TYPES)
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "CarportActive", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Zadaszenia aluminiowe", "item": url}]}
    body = f'''{header("zadaszenia")}
<main>
<section class="art-head">
  <div class="wrap">
    <h1>Zadaszenia aluminiowe</h1>
    <p class="art-lead" style="max-width:720px">Aluminiowe carporty i zadaszenia, które dostarczamy i montujemy. Lekka konstrukcja, która nie rdzewieje, i nowoczesny wygląd przy domu. {e(NOTE_PRICE)}</p>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="works case-photos">
{chr(10).join(figs)}
    </div>
  </div>
</section>
<section class="sec sec-zinc">
  <div class="wrap"><div class="narrow">
    <h2 class="sec-title">Rodzaje zadaszeń</h2>
    <ul class="link-list">
{items}
    </ul>
    <p class="note">Montaż wykonujemy my. Stalowe wiaty naszej produkcji znajdziesz na <a href="/">stronie głównej</a> i w zakładce <a href="/realizacje/">Realizacje</a>.</p>
  </div></div>
</section>
{contact()}
</main>
{FOOTER}
{FORM_JS}'''
    kw = dict(og_image=IMG_DIR + TYPES[0]["imgs"][0][0], ld=ld)
    if PREVIEW:
        kw["robots"] = "noindex, nofollow"
    return page("Zadaszenia aluminiowe i carporty z montażem | CarportActive",
                "Aluminiowe carporty i zadaszenia z montażem CarportActive: lekka konstrukcja odporna na korozję, nowoczesny wygląd. Wycena indywidualna.",
                url, body, **kw)


if __name__ == "__main__":
    check_imgs()
    for t in TYPES:
        d = f"{OUT}/{t['slug']}"
        os.makedirs(d, exist_ok=True)
        open(f"{d}/index.html", "w", encoding="utf-8").write(type_page(t))
    open(f"{OUT}/index.html", "w", encoding="utf-8").write(index_page())
    print("ok", len(TYPES), "->", OUT)
