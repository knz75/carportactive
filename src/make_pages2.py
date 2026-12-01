import os
from layout import *
from make_moduly import M

def module_page(m):
    url = f"{SITE}/moduly/{m['slug']}/"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "CarportActive", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Moduły", "item": SITE + "/moduly/"},
            {"@type": "ListItem", "position": 3, "name": m["name"], "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in m["faq"]]}]}
    problems = "\n".join(f"      <li>{e(p)}</li>" for p in m["problems"])
    parts = "\n".join(f'      <div class="part"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for t, d in m["parts"])
    faq = "\n".join(f'    <details class="faq-item"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in m["faq"])
    others = "\n".join(f'      <a class="tile" href="/moduly/{o["slug"]}/"><img src="/img/{o["img"]}" alt="{e(o["alt"])}" width="400" height="300" loading="lazy" decoding="async"><h3>{e(o["name"])}</h3></a>' for o in M if o is not m)
    gal = ""
    if m.get("gallery"):
        gal = '\n<section class="sec sec-zinc">\n  <div class="wrap">\n    <h2 class="sec-title">Nasze realizacje</h2>\n    <div class="works">\n' + "\n".join(
            f'      <figure><img src="/img/{g}" alt="{e(c)}" width="800" height="600" loading="lazy" decoding="async"><figcaption>{e(c)}</figcaption></figure>' for g, c in m["gallery"]) + \
            '\n    </div>\n    <p style="margin-top:20px"><a href="/realizacje/" style="font-weight:600">Wszystkie realizacje</a></p>\n  </div>\n</section>\n'
    extra = ""
    if m["slug"] == "panel-narzedziowy":
        extra = '\n    <p class="note">Nie masz wiaty albo potrzebujesz miejsca na narzędzia przy drzwiach lub na tarasie? Zobacz wolnostojące <a href="/dodatki/ca-stand/">stojaki na narzędzia CA-Stand</a> w tym samym stylu.</p>'
    body = f'''{header("moduly")}
<main>
<section class="page-hero">
  <div class="wrap">
    <nav class="crumbs" aria-label="Ścieżka"><a href="/">CarportActive</a> / <a href="/moduly/">Moduły</a> / {e(m["name"])}</nav>
    <div>
      <p class="kicker">{e(m["cat"])}</p>
      <h1>{e(m["h1"])}</h1>
      <p class="lead">{e(m["lead"])}</p>
      <div class="actions">
        <a class="btn btn-green" href="#kontakt">Zapytaj o wycenę</a>
        <a class="btn btn-ghost" href="/ai/">Zobacz wiatę na swoim podwórku (AI)</a>
      </div>
    </div>
    <img src="/img/{m["img"]}" alt="{e(m["alt"])}" width="800" height="600" decoding="async" fetchpriority="high">
  </div>
</section>

<section class="sec">
  <div class="wrap"><div class="narrow">
    <h2 class="sec-title">Kiedy to się przydaje</h2>
    <ul class="problems">
{problems}
    </ul>
    <p class="answer">{e(m["answer"])}</p>
  </div></div>
</section>

<section class="sec sec-zinc">
  <div class="wrap">
    <h2 class="sec-title">Co wchodzi w skład</h2>
    <div class="parts">
{parts}
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap"><div class="narrow text-block">
    <h2 class="sec-title">Jak to działa z wiatą</h2>
    <p>Moduł mocujemy do słupów wiaty ze stali konstrukcyjnej S235. Słupy i fundament mają zapas nośności i przygotowane punkty montażowe, więc moduł możesz zamówić razem z wiatą albo dołożyć za rok, bez przeróbek i cięcia stali.</p>
    <p>Całość jest ocynkowana ogniowo i malowana proszkowo. Wiatę montujemy na stopach fundamentowych albo na istniejącej płycie lub kostce. Czas montażu wiaty zależy od jej wielkości i złożoności, ustalamy go indywidualnie.</p>
    <p class="note">{e(m["size"])} <a href="/#wymiary">Zobacz wymiary wiat</a></p>{extra}
  </div></div>
</section>

{gal}
<!--PORADNIKI:START-->
<!--PORADNIKI:END-->

<section class="sec">
  <div class="wrap"><div class="narrow">
    <h2 class="sec-title">Pytania</h2>
{faq}
  </div></div>
</section>

<section class="sec sec-zinc">
  <div class="wrap">
    <h2 class="sec-title">Inne moduły</h2>
    <div class="tiles-small">
{others}
    </div>
  </div>
</section>

<section class="sec sec-dark" id="kontakt">
  <div class="wrap contact-grid">
    <div>
      <h2 class="sec-title">Zapytaj o wiatę z tym modułem</h2>
      <p class="sec-intro">Napisz, jaki rozmiar Cię interesuje i gdzie ma stanąć wiata. Odezwiemy się w ciągu 24 godzin z propozycją techniczną i wyceną.</p>
      <p style="color:#aab1b8">Masz zdjęcie podjazdu? <a href="/ai/" style="color:var(--green-hi)">Wizualizator AI pokaże wiatę na Twoim podwórku w 3 wariantach.</a></p>
    </div>
    <div>
    {form(MODULE_OPTIONS, selected=m["opt"], button="Wyślij zapytanie o wycenę")}
    </div>
  </div>
</section>
</main>
{FOOTER}
{FORM_JS}'''
    return page(m["title"], m["desc"], url, body, og_image="/img/" + m["img"], ld=ld)

STAND_MODELS = [
 ("CA-Lite", "Panel ścienny", "ca-lite", None, "100-150 × 50 cm", "Przykręcany wkrętami lub kotwami do ściany albo ogrodzenia", "Garaż, komórka, ogrodzenie - wszędzie tam, gdzie można wiercić"),
 ("CA-Entry", "Niski stojak", "ca-entry", "ca-entry.jpg", "Wysokość 60-80 cm", "Wolnostojący, na stopach z płaskownika 100 × 4 mm", "Przy drzwiach wejściowych i schodach - łopata do śniegu, miotła, rękawice"),
 ("CA-Yard", "Szeroki stojak", "ca-yard", "ca-yard.jpg", "Szerokość 80-100 cm", "Wolnostojący, na stopach z płaskownika 100 × 4 mm", "Podwórko, patio, taras - komplet narzędzi ogrodowych"),
 ("CA-Hard", "Wzmocniony stojak", "ca-hard", "ca-hard.jpg", "Grubszy profil", "Wolnostojący, na stopach z płaskownika 100 × 4 mm", "Ciężkie narzędzia: młoty, kilofy, mokre węże, sprzęt budowlany"),
]
STAND_FAQ = [
 ("Czy trzeba wiercić w ścianie?", "Modele CA-Entry, CA-Yard i CA-Hard stoją same na szerokich stopach, więc nie wiercisz w elewacji ani w ociepleniu. Tylko panel CA-Lite przykręca się do ściany lub ogrodzenia."),
 ("Ile kosztuje stojak i kiedy mogę go dostać?", "Ceny wynoszą od 300 do 999 zł, zależnie od modelu i wyposażenia. Stojaki są w fazie prototypu i robimy je na zamówienie, więc dokładną cenę i termin ustalamy przy zamówieniu, zależnie od modelu i wyposażenia."),
 ("Jak wygląda dostawa?", "Dostawę ustalamy indywidualnie przy zamówieniu."),
 ("Czy stojak pasuje do wiaty?", "Tak. Stojaki CA-Stand robimy w tym samym stylu i kolorze co wiaty CarportActive. Stojak może stać obok wiaty, a jeśli wolisz, narzędzia mogą wisieć na samej wiacie, na panelu narzędziowym."),
 ("Czy mogę zamówić inny rozmiar albo inny układ uchwytów?", "Tak, stojaki robimy na zamówienie. Napisz, jakie narzędzia chcesz na nim trzymać, a dobierzemy rozmiar i uchwyty."),
]

def stand_page():
    url = f"{SITE}/dodatki/ca-stand/"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "CarportActive", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Stojaki CA-Stand", "item": url}]},
        {"@type": "Product", "name": "Stojak na narzędzia ogrodowe CA-Stand", "brand": {"@type": "Brand", "name": "CarportActive"},
         "description": "Metalowy stojak i panel na narzędzia ogrodowe: łopaty, grabie, miotły, rękawice. Modele wolnostojące i ścienne, na zamówienie.",
         "image": [SITE + "/img/ca-stand/ca-stand-linia.jpg"],
         "offers": {"@type": "AggregateOffer", "priceCurrency": "PLN", "lowPrice": "300", "highPrice": "999", "offerCount": "4", "availability": "https://schema.org/PreOrder", "url": SITE + "/dodatki/ca-stand/"}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in STAND_FAQ]}]}
    cards = []
    for n, t, slug, img, dim, mnt, use in STAND_MODELS:
        pic = f'<img src="/img/ca-stand/{img}" alt="Stojak na narzędzia {n} - {e(t.lower())}" width="400" height="300" loading="lazy" decoding="async">' if img else '<div class="model-noimg">Panel ścienny - zdjęcie wkrótce</div>'
        cards.append(f'      <div class="model" id="{slug}">{pic}<div class="model-body"><h3>{n}</h3><div class="model-type">{e(t)}</div><dl><dt>Wymiar</dt><dd>{e(dim)}</dd><dt>Montaż</dt><dd>{e(mnt)}</dd><dt>Gdzie</dt><dd>{e(use)}</dd></dl></div></div>')
    opts = [f"{n} - {t.lower()}" for n, t, *_ in STAND_MODELS] + ["Nie wiem - pomóżcie dobrać"]
    faq = "\n".join(f'    <details class="faq-item"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in STAND_FAQ)
    body = f'''{header("stojaki")}
<main>
<section class="page-hero">
  <div class="wrap">
    <nav class="crumbs" aria-label="Ścieżka"><a href="/">CarportActive</a> / Stojaki CA-Stand</nav>
    <div>
      <p class="kicker">Dodatki w stylu wiaty</p>
      <h1>Stojak na narzędzia ogrodowe CA-Stand</h1>
      <p class="lead">Łopata do śniegu, miotła, grabie i rękawice w jednym miejscu przy drzwiach albo na podwórku. Stojak stoi sam i nie trzeba wiercić w elewacji.</p>
      <div class="price-line"><p class="price"><small>od</small>300 zł</p><span class="price-note">do 999 zł zależnie od modelu, na zamówienie, dostawa do uzgodnienia</span></div>
      <div class="actions">
        <a class="btn btn-green" href="#kontakt">Zamów stojak</a>
        <a class="btn btn-ghost" href="#modele">Zobacz modele</a>
      </div>
    </div>
    <img src="/img/ca-stand/ca-stand-linia.jpg" alt="Trzy metalowe stojaki na narzędzia ogrodowe CA-Stand przy ścianie domu" width="1600" height="873" decoding="async" fetchpriority="high">
  </div>
</section>

<section class="sec">
  <div class="wrap"><div class="narrow">
    <h2 class="sec-title">Kiedy to się przydaje</h2>
    <ul class="problems">
      <li>Łopata do śniegu i miotła stoją oparte o ścianę przy drzwiach i co chwilę się przewracają.</li>
      <li>Narzędzia ogrodowe leżą w garażu na kupie i trzeba ich szukać.</li>
      <li>Elewacja jest ocieplona i nie chcesz w niej wiercić, żeby powiesić wieszak.</li>
    </ul>
    <p class="answer">Stojak CA-Stand daje każdemu narzędziu swoje miejsce. Stoi na szerokich stopach, więc nie przykręcasz go do domu, a w razie potrzeby przestawiasz w inne miejsce.</p>
  </div></div>
</section>

<section class="sec sec-zinc" id="modele">
  <div class="wrap">
    <h2 class="sec-title">Modele</h2>
    <div class="models">
{chr(10).join(cards)}
    </div>
    <p class="small-note">Stojaki są w fazie prototypu - zdjęcia pokazują projekt. Wykonanie i wyposażenie ustalamy przy zamówieniu.</p>
  </div>
</section>

<section class="sec">
  <div class="wrap"><div class="narrow text-block">
    <h2 class="sec-title">W tym samym stylu co wiata</h2>
    <p>Stojaki robimy z tej samej stali i w tym samym kolorze co wiaty CarportActive. Stojak przy drzwiach, wiata przy wjeździe i panel narzędziowy na jej ścianie wyglądają jak jeden komplet, a nie jak rzeczy z różnych sklepów.</p>
    <p class="note">Masz albo planujesz wiatę? Narzędzia mogą wisieć na niej samej - zobacz <a href="/moduly/panel-narzedziowy/">panel narzędziowy do wiaty</a>.</p>
  </div></div>
</section>

<section class="sec sec-zinc">
  <div class="wrap">
    <h2 class="sec-title">Jak to wygląda</h2>
    <div class="gallery">
      <img src="/img/ca-stand/ca-stand-lopata.jpg" alt="Stojak na łopatę do śniegu, miotłę i rękawice przy ścianie domu" width="1200" height="670" loading="lazy" decoding="async">
      <img src="/img/ca-stand/ca-stand-rekawice.jpg" alt="Szeroki metalowy stojak na narzędzia z panelem perforowanym" width="1200" height="670" loading="lazy" decoding="async">
    </div>
  </div>
</section>

<!--PORADNIKI:START-->
<!--PORADNIKI:END-->

<section class="sec">
  <div class="wrap"><div class="narrow">
    <h2 class="sec-title">Pytania o stojaki</h2>
{faq}
  </div></div>
</section>

<section class="sec sec-dark" id="kontakt">
  <div class="wrap contact-grid">
    <div>
      <h2 class="sec-title">Zamów stojak CA-Stand</h2>
      <p class="sec-intro">Napisz, który model Cię interesuje i jakie narzędzia chcesz na nim trzymać. Odezwiemy się w ciągu 24 godzin z ceną, terminem i propozycją dostawy.</p>
    </div>
    <div>
    {form(opts, placeholder="Jakie narzędzia, gdzie ma stać, miejscowość dostawy", button="Wyślij zamówienie")}
    </div>
  </div>
</section>
</main>
{FOOTER}
{FORM_JS}'''
    return page("Stojak na narzędzia ogrodowe i łopaty CA-Stand - od 300 zł | CarportActive",
                "Metalowy stojak na narzędzia ogrodowe: łopaty, grabie, miotły i rękawice w jednym miejscu. Wolnostojący bez wiercenia albo panel na ścianę. Od 300 zł, na zamówienie.",
                url, body, og_image="/img/ca-stand/ca-stand-linia.jpg", ld=ld)

def module_details():
    """Trzy małe detale w stylu rysunku: przekrój słupa 100x100x2, obejma na słupie z góry i z boku."""
    def dh(x1, x2, y, ey, txt):  # wymiar poziomy: linie pomocnicze od ey do y
        d = 1 if y > ey else -1
        return (f'<path class="t" d="M{x1} {ey}V{y + 3 * d}M{x2} {ey}V{y + 3 * d}M{x1} {y}H{x2}"/>'
                f'<path class="f" d="M{x1} {y}l6 -2v4zM{x2} {y}l-6 -2v4z"/>'
                f'<text class="dt" x="{(x1 + x2) / 2}" y="{y - 3}" text-anchor="middle">{txt}</text>')
    def dv(y1, y2, x, ex, txt):
        d = 1 if x > ex else -1
        return (f'<path class="t" d="M{ex} {y1}H{x + 3 * d}M{ex} {y2}H{x + 3 * d}M{x} {y1}V{y2}"/>'
                f'<path class="f" d="M{x} {y1}l-2 6h4zM{x} {y2}l-2 -6h4z"/>'
                f'<text class="dt" x="{x - 3}" y="{(y1 + y2) / 2}" text-anchor="middle" transform="rotate(-90 {x - 3} {(y1 + y2) / 2})">{txt}</text>')
    def tube(x, y, a=100, s=2):  # przekrój rury: cienka ścianka zaczerniona
        return (f'<path class="f" fill-rule="evenodd" d="M{x + 5} {y}H{x + a - 5}Q{x + a} {y} {x + a} {y + 5}V{y + a - 5}Q{x + a} {y + a} {x + a - 5} {y + a}H{x + 5}Q{x} {y + a} {x} {y + a - 5}V{y + 5}Q{x} {y} {x + 5} {y}Z'
                f'M{x + s + 3} {y + s}H{x + a - s - 3}Q{x + a - s} {y + s} {x + a - s} {y + s + 3}V{y + a - s - 3}Q{x + a - s} {y + a - s} {x + a - s - 3} {y + a - s}H{x + s + 3}Q{x + s} {y + a - s} {x + s} {y + a - s - 3}V{y + s + 3}Q{x + s} {y + s} {x + s + 3} {y + s}Z"/>')
    def lead(x1, y1, x2, y2, txt, right=True):  # odnośnik z półką
        w = len(txt) * 5.4
        x3 = x2 + w if right else x2 - w
        tx = x2 if right else x3
        return (f'<path class="t" d="M{x1} {y1}L{x2} {y2}H{x3}"/><circle class="f" cx="{x1}" cy="{y1}" r="1.4"/>'
                f'<text class="dt" x="{tx}" y="{y2 - 2.5}">{txt}</text>')
    zig = lambda x, y, w: f'<path class="t" d="M{x - 4} {y}H{x + w * .4}l3 -5l4 10l3 -5H{x + w + 4}"/>'
    zigv = lambda x, y, h: f'<path class="t" d="M{x} {y - 4}V{y + h * .4}l5 3l-10 4l5 3V{y + h + 4}"/>'
    a1 = (f'<svg class="det" viewBox="0 0 180 186" style="aspect-ratio:180/186" role="img" aria-label="Przekrój A-A słupa z profilu 100 x 100 x 2 mm">'
          f'<text class="ttl" x="80" y="13" text-anchor="middle">A–A</text>'
          f'{tube(30, 30)}<path class="ax" d="M18 80H142M80 18V142"/>'
          f'{dh(30, 130, 156, 133, "100")}{dv(30, 130, 156, 133, "100")}'
          f'{lead(31, 60, 12, 40, "2", right=False)}'
          f'<text class="dc" x="80" y="180" text-anchor="middle">Profil 100×100×2, stal S235</text></svg>')
    a2 = (f'<svg class="det" viewBox="0 0 236 196" style="aspect-ratio:236/196" role="img" aria-label="Obejma na słupie - widok z góry: dwa płaskowniki skręcone śrubami wokół słupa, do obejmy mocowany moduł">'
          f'<text class="ttl" x="118" y="13" text-anchor="middle">Obejma - widok z góry</text>'
          f'{tube(68, 46)}<path class="ax" d="M56 96H180M118 34V158"/>'
          f'<rect class="k" x="46" y="37" width="144" height="8"/><rect class="k" x="46" y="147" width="144" height="8"/>'
          f'<path class="k" d="M53 29V163M183 29V163"/><rect class="k" x="47" y="23" width="12" height="6"/><rect class="k" x="47" y="163" width="12" height="6"/>'
          f'<rect class="k" x="177" y="23" width="12" height="6"/><rect class="k" x="177" y="163" width="12" height="6"/>'
          f'<path class="k" d="M110 155V178M126 155V178"/>{zig(110, 180, 16)}'
          f'{lead(150, 151, 196, 128, "obejma")}{lead(183, 70, 196, 58, "śruba")}{lead(126, 170, 150, 186, "moduł")}</svg>')
    a3 = (f'<svg class="det" viewBox="0 0 186 196" style="aspect-ratio:186/196" role="img" aria-label="Słup z obejmą i modułem - widok z boku">'
          f'<text class="ttl" x="88" y="13" text-anchor="middle">Widok z boku</text>'
          f'<path class="k" d="M52 30V182M104 30V182"/>{zig(52, 28, 52)}{zig(52, 184, 52)}<path class="ax" d="M78 22V190"/>'
          f'<rect class="k" x="44" y="88" width="8" height="40"/><rect class="k" x="104" y="88" width="8" height="40"/>'
          f'<path class="k" d="M38 108H118"/><rect class="k" x="34" y="102" width="4" height="12"/><rect class="k" x="118" y="102" width="4" height="12"/>'
          f'<path class="k" d="M112 98H160M112 118H160"/>{zigv(162, 98, 20)}'
          f'{lead(140, 98, 150, 74, "moduł")}{lead(48, 92, 14, 66, "obejma", right=False)}</svg>')
    return f'<div class="hub-cuts" aria-label="Szczegóły: słup 100 x 100 x 2 mm i obejma do mocowania modułów">{a1}{a2}{a3}</div>'

def modules_hub():
    url = SITE + "/moduly/"
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "CarportActive", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Moduły", "item": url}]}
    HUB = [("sportowy", "Moduł sportowy"), ("panel-narzedziowy", "Panel narzędziowy"), ("ogrod-wertykalny", "Ogród wertykalny"),
           ("plac-zabaw", "Plac zabaw"), ("przechowalnia-rowerow", "Moduł rowerowy")]
    HUB_IMG = {"sportowy": "sport.jpg", "panel-narzedziowy": "diy.jpg", "ogrod-wertykalny": "garden.jpg", "plac-zabaw": "kids.jpg", "przechowalnia-rowerow": "rower.jpg"}
    spis = spis_list("Spis modułów", [(f"/moduly/{sl}/", nm, f"M{n}", n - 1) for n, (sl, nm) in enumerate(HUB, 1)])
    photos = photo_stack([(f"/img/{HUB_IMG[sl]}", f"{nm} - moduł do wiaty CarportActive", f"M{n} {nm}", f"/moduly/{sl}/")
                          for n, (sl, nm) in enumerate(HUB, 1)], "Zdjęcia modułów")
    st = stamp(page_code("/moduly/"), "Moduły do wiaty", kicker="Idea modułów", material="Moduły mocowane do słupów wiaty, stal S235")
    text = '''<p class="page-title" aria-hidden="true">Moduły do wiaty</p>
          <p class="page-lead">Wiata to coś więcej niż dach nad autem.</p>
          <p>Dzięki modułom wykorzystasz każdy metr konstrukcji. Gdy auto jest w trasie, pod dachem zrobisz trening, a ścianę boczną zamienisz w zieloną ścianę, strefę dla dzieci albo praktyczny organizer na rowery, grabie i wąż ogrodowy.</p>
          <p>Większość dodatków dołożysz w dowolnej chwili – nawet po postawieniu wiaty, bez cięcia i spawania na miejscu. Wyjątkiem są rozwiązania, które wymagają mocniejszej bazy: pod panele fotowoltaiczne zagęszczamy poprzeczki i wzmacniamy dach, a pod rozbudowany moduł sportowy – dajemy grubsze słupy i większe fundamenty.</p>
          <p>Planujesz fotowoltaikę lub konkretny układ modułów? Daj znać przed startem prac, a przygotujemy konstrukcję od razu pod Twoje plany.</p>'''
    body = sheet_layout("moduly", page_code("/moduly/"), st, contact_doc(), "/moduly/", text=text, spis=spis, photos=photos,
                        drawing=module_details(), draw_w="56%", draw_ar=3.0, draw_max=1.0)
    return page("Moduły do wiaty garażowej - sport, narzędzia, ogród, rowery, PV | CarportActive",
                "Moduły do stalowej wiaty CarportActive: moduł sportowy, panel narzędziowy, ogród wertykalny, plac zabaw, przechowalnia rowerów, Solar Box, przęsła i zamknięta wiata.",
                url, body, og_image="/img/sport.jpg", ld=ld)

if __name__ == "__main__":
    for m in M:
        d = f"static/moduly/{m['slug']}"; os.makedirs(d, exist_ok=True)
        open(f"{d}/index.html", "w", encoding="utf-8").write(module_page(m))
    os.makedirs("static/moduly", exist_ok=True)
    open("static/moduly/index.html", "w", encoding="utf-8").write(modules_hub())
    os.makedirs("static/dodatki/ca-stand", exist_ok=True)
    open("static/dodatki/ca-stand/index.html", "w", encoding="utf-8").write(stand_page())
    print("ok")
