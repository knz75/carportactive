import html, json, os

SITE = "https://carportactive.pl"
def e(s): return html.escape(s, quote=True)

def ver(rel):
    """Krótki skrót zawartości pliku z static/ - dopisywany do adresu CSS/JS (?v=...), żeby przeglądarka nie brała starej wersji z pamięci."""
    import hashlib
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "static", rel.lstrip("/"))
    try:
        return rel + "?v=" + hashlib.md5(open(p, "rb").read()).hexdigest()[:8]
    except OSError:
        return rel

HEAD = '''<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@700&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="alternate icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="''' + ver("/css/site.css") + '''">
<link rel="stylesheet" href="''' + ver("/css/kulman.css") + '''">'''

def header(active=""):
    items = [("/moduly/", "Moduły", "moduly"), ("/realizacje/", "Realizacje", "realizacje"), ("/inspiracje/", "Inspiracje", "inspiracje"), ("/montaz/", "Montaż", "montaz"), ("/dodatki/ca-stand/", "Stojaki", "stojaki"),
             ("/poradnik/", "Poradnik", "poradnik"), ("/ai/", "Wizualizacja AI", "ai")]
    links = "\n      ".join(f'<a href="{u}"{" aria-current=\"page\"" if k == active else ""}>{t}</a>' for u, t, k in items)
    return f'''<header class="site-head">
  <div class="head-in">
    <a class="logo" href="/">Carport<span>Active</span></a>
    <nav class="menu" id="menu" aria-label="Główna nawigacja">
      {links}
      <a class="btn btn-green btn-small" href="/#kontakt">Wycena</a>
    </nav>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="menu" onclick="var m=document.getElementById('menu');var o=m.classList.toggle('open');this.setAttribute('aria-expanded',o);this.textContent=o?'Zamknij':'Menu'">Menu</button>
  </div>
</header>'''

FOOTER = '''<footer class="site-foot">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="logo" href="/">Carport<span>Active</span></a>
        <p style="margin-top:12px;max-width:360px">Stalowe wiaty modułowe ze stali S235. Jesteśmy z Pruszkowa, montujemy w Warszawie i na Mazowszu.</p>
      </div>
      <div>
        <h3>Moduły</h3>
        <ul>
          <li><a href="/moduly/sportowy/">Moduł sportowy</a></li>
          <li><a href="/moduly/panel-narzedziowy/">Panel narzędziowy</a></li>
          <li><a href="/moduly/ogrod-wertykalny/">Ogród wertykalny</a></li>
          <li><a href="/moduly/plac-zabaw/">Plac zabaw</a></li>
          <li><a href="/moduly/przechowalnia-rowerow/">Przechowalnia rowerów</a></li>
          <li><a href="/moduly/solar-box/">Solar Box (PV)</a></li>
          <li><a href="/moduly/przeslo-zaluzjowe/">Przęsło żaluzjowe</a></li>
          <li><a href="/moduly/zamknieta-wiata/">Zamknięta wiata</a></li>
        </ul>
      </div>
      <div>
        <h3>Strona</h3>
        <ul>
          <li><a href="/realizacje/">Realizacje</a></li>
          <li><a href="/inspiracje/">Inspiracje</a></li>
          <li><a href="/montaz/">Montaż wiat</a></li>
          <li><a href="/okolice/">Obszar działania</a></li>
          <li><a href="/dodatki/ca-stand/">Stojaki CA-Stand</a></li>
          <li><a href="/poradnik/">Poradnik</a></li>
          <li><a href="/ai/">Wizualizacja AI</a></li>
          <li><a href="/#wymiary">Wymiary</a></li>
          <li><a href="/#kontakt">Kontakt i wycena</a></li>
        </ul>
      </div>
    </div>
    <div class="copy">© 2026 CarportActive - stalowe wiaty modułowe S235 - Polska</div>
  </div>
</footer>'''

FORM_JS = '''<script>
async function submitForm(e) {
  e.preventDefault();
  // kilka formularzy na stronie: pola bierzemy z wysłanego formularza; data-spec = dołącz konfigurację wiaty z rysunku
  const f = e.target, v = n => ((f.querySelector('[name=' + n + ']') || {}).value || '').trim();
  const name = v('name'), contact = v('contact'), rodo = f.querySelector('.rodo input').checked;
  if (!name || !contact || !rodo) return;
  let msg = v('msg'), module = v('module');
  if (f.hasAttribute('data-spec') && window.CarportSpec) {
    msg = (msg ? msg + String.fromCharCode(10, 10) : '') + window.CarportSpec();
    module = module || 'Wycena z konfiguratora';
  }
  const btn = f.querySelector('button[type=submit]');
  const fd = new FormData();
  fd.append('name', name);
  fd.append('contact', contact);
  fd.append('module', module);
  fd.append('msg', msg);
  btn.disabled = true;
  try {
    const r = await fetch('/wizualizacja/api/contact', { method: 'POST', body: fd });
    if (!r.ok) throw new Error();
    f.style.display = 'none';
    f.nextElementSibling.style.display = 'block';
  } catch {
    btn.disabled = false;
    alert('Nie udało się wysłać zapytania. Sprawdź połączenie i spróbuj ponownie.');
  }
}
</script>'''

def form(options, selected="", placeholder="Wymiary (np. 4x6 m), miejscowość, pytania", button="Wyślij zapytanie", fid="f", spec=False):
    """fid - przedrostek id pól (kilka formularzy na stronie); spec - dołącz do wiadomości konfigurację wiaty z rysunku."""
    opts = "\n".join(f'        <option{" selected" if o == selected else ""}>{e(o)}</option>' for o in options)
    sel = f'''<select id="{fid}-module" name="module" aria-label="Co Cię interesuje">
        <option value="">Co Cię interesuje?</option>
{opts}
      </select>''' if options else ""
    return f'''<form class="form" onsubmit="submitForm(event)"{" data-spec" if spec else ""}>
      <input type="text" id="{fid}-name" name="name" placeholder="Imię i nazwisko" aria-label="Imię i nazwisko" required>
      <input type="text" id="{fid}-contact" name="contact" placeholder="Telefon lub e-mail" aria-label="Telefon lub e-mail" required>
      {sel}
      <textarea id="{fid}-msg" name="msg" placeholder="{e(placeholder)}" aria-label="Wiadomość"></textarea>
      <label class="rodo"><input type="checkbox" id="{fid}-rodo" required><span>Zgadzam się na przetwarzanie moich danych osobowych w celu przygotowania wyceny i kontaktu w sprawie oferty.</span></label>
      <button type="submit" class="btn btn-green">{e(button)}</button>
    </form>
    <div class="form-ok" id="{fid}-ok">Dziękujemy! Odezwiemy się w ciągu 24 godzin.</div>'''

MODULE_OPTIONS = ["Moduł sportowy (drabinka, drążek)", "Solar Box (konstrukcja pod fotowoltaikę PV)",
                  "Panel narzędziowy / warsztat", "Ogród wertykalny", "Plac zabaw dla dzieci",
                  "Przechowalnia rowerów", "Przęsło żaluzjowe (osłona boczna)", "Zamknięta wiata (ściany i brama)", "Stojak na narzędzia CA-Stand", "Montaż wiaty z zestawu", "Kilka modułów - omówię szczegóły"]

def page(title, desc, canonical, body, robots="index, follow", og_image="/img/solar.jpg", og_type="website", ld=None, extra_head=""):
    body = legacy_to_sheet(body, canonical)
    ldj = f'<script type="application/ld+json">\n{json.dumps(ld, ensure_ascii=False)}\n</script>' if ld else ""
    return f'''<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}{og_image}">
<meta property="og:locale" content="pl_PL">
{HEAD}
{ldj}{extra_head}
</head>
<body>
{body}
</body>
</html>
'''


# ===================== KULMAN: każda strona to arkusz rysunku =====================
# Pokój (ciemne tło) -> arkusz (statyczny) -> na nim naklejki ze zdjęciami i dokumenty (z cieniem).

# Zakładki (działy) i ich podrozdziały (drugi rząd - rubryki na górnej krawędzi ramki).
# Klucz strony (active) to klucz podrozdziału; dział i numer arkusza wynikają z grupy.
TABS = [("/", "Główna", "konfigurator"), ("/moduly/", "Oferta", "oferta"), ("/realizacje/", "Realizacje", "realizacje-g"),
        ("/poradnik/", "Porady", "porady"), ("#kontakt", "Kontakt", "wycena")]
SUBTABS = {"oferta": [("/wiaty/", "Wiaty", "wiaty"), ("/moduly/", "Moduły", "moduly"), ("/zadaszenia/", "Zadaszenia", "zadaszenia")],
           "realizacje-g": [("/realizacje/", "Realizacje", "realizacje"), ("/inspiracje/", "Inspiracje", "inspiracje")],
           "porady": [("/poradnik/", "Poradnik", "poradnik"), ("/montaz/", "Montaż", "montaz")]}
# litera podrozdziału w numerze arkusza (CA-02-M1, CA-02-Z1, CA-03-R1, CA-03-I1, CA-04-P1, CA-04-MT)
SUB_LETTER = {"wiaty": "W", "moduly": "M", "zadaszenia": "Z", "realizacje": "R", "inspiracje": "I", "poradnik": "P", "montaz": "MT"}

def tab_of(active):
    """Klucz zakładki (działu), do której należy strona."""
    if active in [k for _, _, k in TABS]:
        return active
    for g, subs in SUBTABS.items():
        if active in [k for _, _, k in subs]:
            return g
    return ""

CLIP = '<svg class="clip" viewBox="0 0 22 56" aria-hidden="true"><path d="M7 44V10a4 4 0 0 1 8 0v36a7 7 0 0 1-14 0V14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>'

def _href(u, home):
    return u[1:] if home and u.startswith("/#") else u

def _seal_svg():
    """Pieczęć lakowa (zielony lak w kolorze logo): nierówny brzeg, napis po okręgu, w środku AI."""
    import math
    pts = []
    for i in range(72):
        t = 2 * math.pi * i / 72
        r = 46 + 2.2 * math.sin(7 * t) + 1.3 * math.sin(17 * t + 1) + 0.8 * math.sin(29 * t)
        pts.append(f"{50 + r * math.cos(t):.1f} {50 + r * math.sin(t):.1f}")
    edge = "M" + "L".join(pts) + "Z"
    return (f'<svg viewBox="0 0 100 100" aria-hidden="true" focusable="false"><defs><radialGradient id="seal-g" cx="38%" cy="32%" r="75%">'
            f'<stop offset="0" stop-color="#5a9c4c"/><stop offset=".6" stop-color="#3f7f33"/><stop offset="1" stop-color="#2a5a22"/></radialGradient>'
            f'<path id="seal-arc" d="M50 50m-31 0a31 31 0 1 1 62 0a31 31 0 1 1 -62 0"/></defs>'
            f'<path d="{edge}" fill="url(#seal-g)"/>'
            f'<circle cx="50" cy="50" r="40" fill="none" stroke="#2a5a22" stroke-width="2" opacity=".7"/>'
            f'<circle cx="50" cy="50" r="21" fill="none" stroke="#a9d39c" stroke-width="1" opacity=".55"/>'
            f'<text style="font-family:var(--mono),monospace" font-size="10" font-weight="700" fill="#f1f8ee">'
            f'<textPath href="#seal-arc" textLength="192" lengthAdjust="spacing">WIZUALIZACJA · ZOBACZ · </textPath></text>'
            f'<text x="50" y="58" text-anchor="middle" style="font-family:var(--head),sans-serif" font-size="22" font-weight="700" fill="#f1f8ee">AI</text></svg>')

SEAL = _seal_svg()

# Po kliknięciu pieczęci: dwie karteczki na spinaczu - Wizualizacja AI i Wiata na działce (mapa), każda z rysuneczkiem
_AI_MINI = ('<svg class="sc-draw" viewBox="0 0 160 90" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.2">'
            '<rect x="4" y="4" width="152" height="82"/>'
            '<path d="M4 31H156M4 58H156M42 4V86M80 4V86M118 4V86" stroke-width=".5" opacity=".45"/>'
            '<path d="M28 74H132M44 74V38M47 74V38M113 74V41M116 74V41M36 34L124 38L124 42L36 38Z"/></g>'
            '<rect x="42" y="58" width="38" height="28" fill="rgba(200,36,36,.35)"/><rect x="80" y="58" width="38" height="28" fill="rgba(200,36,36,.35)"/>'
            '<text x="150" y="16" text-anchor="end" font-size="9" font-style="italic" fill="currentColor">AI × 3</text></svg>')
_MAP_MINI = ('<svg class="sc-draw" viewBox="0 0 160 90" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.2">'
             '<path d="M8 10L150 6L154 84L12 86Z" stroke-dasharray="6 3"/>'
             '<rect x="22" y="40" width="46" height="34"/><path d="M22 40L68 74M68 40L22 74" stroke-width=".5"/>'
             '<path d="M84 86V20M104 86V20" stroke-width=".6" stroke-dasharray="3 2"/>'
             '<path d="M140 30L146 14L152 30L146 26Z" fill="currentColor"/></g>'
             '<rect x="86" y="30" width="16" height="22" fill="#3f7f33" fill-opacity=".75" stroke="#2a5a22"/>'
             '<text x="146" y="40" text-anchor="middle" font-size="8" fill="currentColor">N</text>'
             '<path d="M116 78H144" stroke="currentColor" stroke-width="2"/><text x="130" y="74" text-anchor="middle" font-size="7" fill="currentColor">10 m</text></svg>')

def seal_cards():
    return ('<div class="seal-pop" id="seal-pop" hidden>'
            f'<a class="seal-card sc-ai" href="/ai/" target="_blank" rel="noopener">{CLIP}<b>Wizualizacja AI</b>{_AI_MINI}'
            '<span>Wgraj zdjęcie podjazdu, zaznacz miejsce - AI pokaże wiatę na Twoim podwórku w 3 wariantach.</span><i>Otwórz &#8599;</i></a>'
            f'<a class="seal-card sc-map" href="/wiata-na-dzialce/" target="_blank" rel="noopener">{CLIP}<b>Wiata na działce</b>{_MAP_MINI}'
            '<span>Postaw wiatę w prawdziwej skali na zdjęciu lotniczym swojej działki. Bez podawania adresu.</span><i>Otwórz &#8599;</i></a>'
            '</div>')

def tabs(active="", home=False):
    """Zakładki nad górną krawędzią arkusza."""
    out = []
    grp = tab_of(active)
    for i, (u, t, k) in enumerate(TABS, 1):
        cur = ' aria-current="page"' if k == grp else ""
        subs = SUBTABS.get(k)
        if not subs:
            out.append(f'<a class="tab{" tab-cta" if k == "wycena" else ""}" href="{_href(u, home)}"{cur}><small>{i:02d}</small>{t}</a>')
            continue
        # dział z podrozdziałami: klik otwiera listę (bez skryptu link prowadzi do pierwszej strony działu);
        # na zakładce aktywnego działu widać też bieżący podrozdział
        now = next((st for _, st, sk in subs if sk == active), "")
        now = "" if now == t else now   # "Realizacje / Realizacje" - nie powtarzamy
        lab = f'{t}<span class="tab-now">{" / " + e(now) if now else ""}</span><b class="tab-arr" aria-hidden="true">&#9662;</b>'
        items = "".join(f'<a href="{_href(su, home)}"{" aria-current=" + chr(34) + "page" + chr(34) if sk == active else ""}><small>{i:02d}.{n}</small>{e(st)}</a>'
                        for n, (su, st, sk) in enumerate(subs, 1))
        out.append(f'<div class="tab-grp"><a class="tab" href="{_href(u, home)}"{cur} data-drop aria-haspopup="true" aria-expanded="false">'
                   f'<small>{i:02d}</small>{lab}</a><div class="tab-drop" hidden>{items}</div></div>')
    # pieczęć: po kliknięciu wysuwają się dwie karteczki na spinaczu - Wizualizacja AI i Wiata na działce
    out.append('<div class="seal-wrap"><button type="button" class="seal" data-seal aria-expanded="false" aria-controls="seal-pop" '
               'aria-label="Wizualizacja AI i wiata na działce" title="Wizualizacja AI i wiata na działce">'
               f'{SEAL}</button>{seal_cards()}</div>')
    return '<nav class="tabs" aria-label="Główne działy">' + "".join(out) + '</nav>'

def sticker(img, alt, caption="", href=None, r=-3, w=800, h=600, lazy=True):
    im = f'<img src="{img}" alt="{e(alt)}" width="{w}" height="{h}"{" loading=\"lazy\"" if lazy else ""} decoding="async" draggable="false">'
    if href:
        im = f'<a href="{href}" draggable="false">{im}</a>'
    cap = f'<figcaption>{e(caption)}</figcaption>' if caption else ""
    return f'<figure class="sticker" style="--r:{r}deg">{CLIP}{im}{cap}</figure>'

def stack(stickers, label="Zdjęcia", cls=""):
    """Plik zdjęć: naklejki jedna na drugiej, strzałki zmieniają wierzchnie zdjęcie, każdą można przesunąć."""
    n = len(stickers)
    nav = (f'<div class="stack-nav"><button type="button" class="stack-prev" aria-label="Poprzednie zdjęcie">&#8592;</button>'
           f'<span class="stack-count">1 / {n}</span><button type="button" class="stack-next" aria-label="Następne zdjęcie">&#8594;</button></div>') if n > 1 else ""
    return f'<div class="stack {cls}" aria-label="{e(label)}">{"".join(stickers)}{nav}</div>'

def photos(stickers, label="Zdjęcia"):
    """Zdjęcia schowane na start: na arkuszu tylko karteczka na spinaczu; po kliknięciu plik zdjęć z krzyżykiem."""
    return f'''<div class="photos">
        <button type="button" class="photos-tag" aria-expanded="false">{CLIP}<span>{e(label)}</span><b>{len(stickers)}</b></button>
        <div class="photos-pile" hidden>
          <button type="button" class="photos-close" aria-label="Schowaj zdjęcia">&#10005;</button>
          {stack(stickers, label)}
        </div>
      </div>'''

def doc(id, title, inner, kicker="Dokument", code="CarportActive"):
    """Dokument kładziony na arkusz: pionowy arkusz A4 z ramką i małą tabliczką (jak arkusz tekstowy / specyfikacja)."""
    return f'''<section class="doc" id="{id}" aria-labelledby="{id}-t">
  <div class="doc-paper">
    {CLIP}
    <div class="doc-frame">
      <div class="doc-bar"><span>{e(kicker)}</span><a class="doc-close" href="#" aria-label="Zamknij dokument">Zamknij &#10005;</a></div>
      <h2 class="doc-title" id="{id}-t">{e(title)}</h2>
      {inner}
      <div class="doc-stamp" aria-hidden="true"><i>Zm.</i><i>Ark.</i><i>Nr dokum.</i><i>Podpis</i><i>Data</i><b>{e(code)}</b><i>Ark.</i></div>
    </div>
  </div>
</section>'''

def stamp(code, title, kicker="", material="", big_label="", big_value="", sheet="1", sheets="1", extra=None, made=""):
    """Tabliczka rysunkowa 185 x 55 mm wg normy w prawym dolnym rogu ramki. title = h1 strony (nazwa rysunku).
       extra: do 4 krótkich pozycji (etykieta, wartość, klucz dla skryptu) wpisanych drobno w puste rubryki na górze lewej części."""
    extra = list(extra or [])[:4]
    left = ""
    for i in range(4):
        if i < len(extra):
            a, v, k = extra[i]
            dk = f' data-k="{k}"' if k else ""
            left += f'<i class="x-l h">{e(a)}</i><i class="x-v"{dk}>{v}</i>'
        else:
            left += '<i class="c1"></i><i class="c2"></i><i class="c3"></i><i class="c4"></i><i class="c5"></i>'
    left += '<i class="c1 h">Zm.</i><i class="c2 h">Ark.</i><i class="c3 h">Nr dokum.</i><i class="c4 h">Podpis</i><i class="c5 h">Data</i>'
    roles = [("Opracował", made, True), ("Sprawdził", "", False), ("T. kontr.", "", False), ("", "", False), ("N. kontr.", "", False), ("Zatwierdził", "", False)]
    left += "".join(f'<i class="c12 h">{e(a)}</i><i class="c3">{e(b)}</i><i class="c4"></i><i class="c5"{" data-k=" + chr(34) + "date" + chr(34) if d else ""}></i>' for a, b, d in roles)
    k = f'<span class="st-kicker">{e(kicker)}</span>' if kicker else ""
    return f'''<div class="stamp">
            {left}
            <div class="st-code">{e(code)}</div>
            <div class="st-name">{k}<h1>{e(title)}</h1></div>
            <div class="st-mat">{material}</div>
            <i class="st-bl h">{e(big_label)}</i>
            <div class="st-bv">{big_value}</div>
            <i class="st-sh">Arkusz {e(sheet)}</i><i class="st-shs">Arkuszy {e(sheets)}</i>
            <div class="st-org"><a href="/">Carport<span>Active</span></a></div>
          </div>'''

def gost_margin(home=False):
    """Pole do wpięcia (lewy margines): wycena aktualnej wiaty z rysunku (na innych stronach prowadzi do głównej) i drukowanie.
       Data jest w tabliczce, więc tu jej nie powtarzamy."""
    quote = "#wycena" if home else "/#wycena"
    return f'''<div class="g-side">
        <button type="button" class="g-print" style="--h:60" onclick="window.print()"><b>Drukuj / PDF</b><i aria-hidden="true">&#9113;</i></button>
        <a class="g-print g-quote" style="--h:45" href="{quote}"><b>Wycena</b><i aria-hidden="true">&#9993;</i></a>
      </div>'''

def extra_box(code):
    return f'<div class="g-extra" aria-hidden="true"><span>{e(code)}</span></div>'

def sub_tabs(active, home=False):
    """Drugi rząd zakładek: podrozdziały aktywnego działu jako rubryki obok rubryki z numerem (górna krawędź ramki)."""
    subs = SUBTABS.get(tab_of(active), [])
    if not subs:
        return ""
    links = "".join(f'<a href="{_href(u, home)}"{" aria-current=" + chr(34) + "page" + chr(34) if k == active else ""}>{e(t)}</a>' for u, t, k in subs)
    return f'<nav class="g-sub" aria-label="Podrozdziały">{links}</nav>'

EMAIL = "kontakt@carportactive.pl"
MAIL_LINE = f'<p class="doc-mail">Wolisz e-mail? Napisz: <a href="mailto:{EMAIL}">{EMAIL}</a></p>'

def contact_doc(text="Napisz, jaki rozmiar i moduł Cię interesują. Odezwiemy się w ciągu 24 godzin z propozycją techniczną i wyceną.", placeholder="Wymiary (np. 4x6 m), miejscowość, pytania"):
    inner = f'''<p class="doc-lead">{e(text)}</p>
    <p class="doc-small">Masz zdjęcie podjazdu? <a href="/ai/">Wizualizator AI pokaże wiatę na Twoim podwórku w 3 wariantach.</a></p>
    {MAIL_LINE}
    {form(MODULE_OPTIONS, placeholder=placeholder, button="Wyślij")}'''
    return doc("kontakt", "Kontakt", inner, "Kontakt")

MODULE_LINKS = [("/moduly/sportowy/", "Moduł sportowy"), ("/moduly/panel-narzedziowy/", "Panel narzędziowy"), ("/moduly/ogrod-wertykalny/", "Ogród wertykalny"),
                ("/moduly/plac-zabaw/", "Plac zabaw"), ("/moduly/przechowalnia-rowerow/", "Przechowalnia rowerów"), ("/moduly/solar-box/", "Solar Box (PV)"),
                ("/moduly/przeslo-zaluzjowe/", "Przęsło żaluzjowe"), ("/moduly/zamknieta-wiata/", "Zamknięta wiata"), ("/dodatki/ca-stand/", "Stojaki CA-Stand")]
MORE_LINKS = [("/inspiracje/", "Inspiracje", "inspiracje")]  # "Obszar działania" połączony z Realizacjami (mapa na /realizacje/)

def island(active="", home=False, doc_items=None):
    """Wyspa w prawym górnym rogu (jak wyspa aparatu w telefonie): logo i menu pod trzema kreskami.
       Po przewinięciu strony zwija się do kółka."""
    def link(u, t, k="", no=""):
        cur = ' aria-current="page"' if k and k == active else ""
        return f'<a href="{_href(u, home)}"{cur}>{"<small>" + no + "</small>" if no else ""}{e(t)}</a>'
    main = ""
    for i, (u, t, k) in enumerate(TABS, 1):
        # dział z podrozdziałami: sama nazwa (bez linku), żeby ten sam adres nie stał w menu dwa razy
        main += link(u, t, k, f"{i:02d}") if k not in SUBTABS else f'<span class="im-grp"><small>{i:02d}</small>{e(t)}</span>'
        main += "".join(f'<a class="im-sub" href="{_href(su, home)}"{" aria-current=" + chr(34) + "page" + chr(34) if sk == active else ""}>{e(st)}</a>'
                        for su, st, sk in SUBTABS.get(k, []))
    docs = "".join(link(u, t) for u, t in (doc_items or []))
    mods = "".join(link(u, t, no=f"M{i}") for i, (u, t) in enumerate(MODULE_LINKS, 1))
    return f'''<header class="island" id="island">
  <div class="island-bar">
    <a class="island-logo" href="/"><img class="island-icon" src="/favicon.svg" alt="" width="26" height="26">Carport<span>Active</span></a>
    <button class="island-burger" type="button" aria-expanded="false" aria-controls="island-menu" aria-label="Menu"><span></span><span></span><span></span></button>
  </div>
  <nav class="island-menu" id="island-menu" aria-label="Menu strony">
    <div><h3>Arkusze</h3>{main}</div>
    <div><h3>Dokumenty</h3>{docs}</div>
    <div><h3>Moduły i dodatki</h3>{mods}</div>
    <p class="island-copy">© 2026 CarportActive - stalowe wiaty modułowe S235 - Pruszków, Warszawa i Mazowsze - <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  </nav>
</header>'''

def desk(field, active="", strip_items=None, docs="", home=False, code="CarportActive", sheet_cls=""):
    """Cały widok: pokój, wyspa (prawy górny róg), zakładki od lewego rogu arkusza, arkusz A3 z ramką wg normy,
       dokumenty nad arkuszem. Ramka jest taka sama na każdej stronie - to stały punkt odniesienia.
       field = zawartość ramki (siatka .fg z widokami, uwagami i tabliczką)."""
    if strip_items is None:
        strip_items = [("/#wycena", "Wycena wiaty"), ("/wiata-na-dzialce/", "Wiata na działce"), ("/#wymiary", "Specyfikacja i ceny"), ("#kontakt", "Kontakt"), ("/ai/", "Wizualizacja AI")]
    return f'''{island(active, home, strip_items)}
<div class="desk">
  <div class="board">
    {tabs(active, home)}
    <main class="sheet{(" " + sheet_cls) if sheet_cls else ""}" id="arkusz-main">
      {gost_margin(home)}
      <div class="frame">
        {extra_box(code)}
{field}
      </div>
    </main>
  </div>
</div>
<div class="doc-shade" hidden></div>
{docs}
{FORM_JS}
<script src="{ver("/js/kulman.js")}" defer></script>'''


# ===================== Stare strony -> arkusz (jedna rama, zmienia się tylko zawartość) =====================
import re as _re

SECTION_INFO = {
    "moduly": ("CA-MODUŁ", "Moduł do wiaty stalowej S235", "Moduły"),
    "dodatki": ("CA-STAND", "Dodatek w stylu wiaty, stal i proszek RAL 7016", "Dodatki"),
    "montaz": ("CA-MONTAŻ", "Montaż wiat na Mazowszu, fundamenty poniżej strefy przemarzania", "Montaż"),
    "okolice": ("CA-OBSZAR", "Pruszków, Warszawa i Mazowsze", "Obszar działania"),
    "inspiracje": ("CA-INSPIRACJA", "Wizualizacja koncepcyjna, wycena indywidualna", "Inspiracje"),
    "poradnik": ("CA-PORADNIK", "Praktyczne porady CarportActive", "Poradnik"),
    "realizacje": ("CA-R", "Realizacje CarportActive", "Realizacje"),
    "zadaszenia": ("CA-Z", "Zadaszenie aluminiowe, montaż CarportActive", "Zadaszenia"),
}
def sheet_no(active):
    """Numer działu = numer zakładki (01-05), tak samo na zakładkach, w menu i w tabliczce."""
    keys = [k for _, _, k in TABS]
    g = tab_of(active)
    return keys.index(g) + 1 if g in keys else 0

def sheet_code(active, item=""):
    """Oznaczenie rysunku jak numer dokumentu: CA-<numer działu>-<podrozdział+numer>, np. CA-02-M1.
       Litery: M moduły i dodatki, Z zadaszenia, R realizacje, O miejscowości, I inspiracje, P porady, MT montaż.
       Strona spisu podrozdziału ma samą literę (CA-02-M). Nazwa działu jest na zakładce, w tabliczce jej nie powtarzamy."""
    n = sheet_no(active)
    item = item or SUB_LETTER.get(active, "")
    return f"CA-{n:02d}" + (f"-{item}" if item else "") if n else ""

_PORADY = None
def _porady_order():
    """Kolejność wydania porad (najstarsza = P1), z pseo/wydane - numer porady się nie zmienia, nowe dochodzą na koniec."""
    global _PORADY
    if _PORADY is None:
        import glob, json
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pseo", "wydane")
        arts = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(d, "*.json"))]
        _PORADY = [a["adres"] for a in sorted(arts, key=lambda a: (a.get("wydano", ""), a["nr"]))]
    return _PORADY

def page_code(path):
    """Numer arkusza dla adresu strony (jeden wzór dla całej witryny)."""
    parts = path.strip("/").split("/")
    sec, sub = parts[0], (parts[1] if len(parts) > 1 else "")
    url = "/" + "/".join(parts) + "/"
    if sec in ("moduly", "dodatki"):
        urls = [u for u, _ in MODULE_LINKS]
        return sheet_code("moduly", f"M{urls.index(url) + 1}" if url in urls else "")
    if sec == "okolice":
        if not sub:
            return sheet_code("realizacje", "O")
        try:
            from make_okolice import TOWNS, slug as town_slug
            slugs = [town_slug(n) for n, _, _ in TOWNS]
            return sheet_code("realizacje", f"O{slugs.index(sub) + 1}" if sub in slugs else "O")
        except Exception:
            return sheet_code("realizacje", "O")
    if sec == "poradnik":
        order = _porady_order()
        return sheet_code("poradnik", f"P{order.index(sub) + 1}" if sub in order else "")
    if sec == "inspiracje":
        urls = [u for u, _ in INSPIRACJE_MENU[1:]]
        return sheet_code("inspiracje", f"I{urls.index(url) + 1}" if url in urls else "")
    if sec == "montaz":
        return sheet_code("montaz")
    if sec == "wiaty":
        return sheet_code("wiaty")
    if sec == "zadaszenia":
        try:
            from make_zadaszenia import TYPES
            slugs = [t["slug"] for t in TYPES]
            return sheet_code("zadaszenia", f"Z{slugs.index(sub) + 1}" if sub in slugs else "")
        except Exception:
            return sheet_code("zadaszenia")
    if sec == "realizacje":
        return sheet_code("realizacje")
    return ""

ACTIVE_BY_HREF = {"/inspiracje/": "inspiracje", "/realizacje/": "realizacje", "/montaz/": "montaz", "/poradnik/": "poradnik", "/moduly/": "moduly", "/dodatki/ca-stand/": "moduly"}

def _text(s):
    return _re.sub(r"\s+", " ", html.unescape(_re.sub(r"<[^>]+>", " ", s))).strip()

def _deco_svg():
    """Przybory kreślarskie w tle (linijka, kątomierz, cyrkiel) - cienka linia, tylko ozdoba."""
    import math
    s = ['<svg class="deco" viewBox="0 0 440 150" preserveAspectRatio="xMinYMax meet" aria-hidden="true" focusable="false"><g fill="none" stroke="currentColor" stroke-width="1">']
    # linijka 0-25 cm
    s.append('<rect x="6" y="104" width="250" height="26" rx="1"/>')
    for i in range(0, 51):
        x = 6 + i * 5
        h = 12 if i % 10 == 0 else (8 if i % 5 == 0 else 4)
        s.append(f'<line x1="{x}" y1="104" x2="{x}" y2="{104 + h}"/>')
        if i % 10 == 0 and i < 50:
            s.append(f'<text x="{x + 2}" y="{104 + 22}" font-size="7" fill="currentColor" stroke="none" font-family="monospace">{i // 10}</text>')
    # kątomierz
    cx, cy, r = 340, 128, 78
    s.append(f'<path d="M{cx - r} {cy} A{r} {r} 0 0 1 {cx + r} {cy} Z"/>')
    s.append(f'<path d="M{cx - 52} {cy} A52 52 0 0 1 {cx + 52} {cy}"/>')
    for a in range(0, 181, 5):
        rad = math.radians(a)
        l = 9 if a % 10 == 0 else 5
        x1, y1 = cx + r * math.cos(rad), cy - r * math.sin(rad)
        x2, y2 = cx + (r - l) * math.cos(rad), cy - (r - l) * math.sin(rad)
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
    s.append(f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - 10}"/><circle cx="{cx}" cy="{cy}" r="2"/>')
    # cyrkiel
    hx, hy = 275, 18
    s.append(f'<circle cx="{hx}" cy="{hy}" r="5"/><line x1="{hx}" y1="{hy - 5}" x2="{hx}" y2="2"/>')
    s.append(f'<line x1="{hx - 3}" y1="{hy + 4}" x2="{hx - 38}" y2="96"/><line x1="{hx + 3}" y1="{hy + 4}" x2="{hx + 36}" y2="92"/>')
    s.append(f'<path d="M{hx - 38} 96 l-1.5 8 l3 -2 z" fill="currentColor"/><rect x="{hx + 30}" y="86" width="8" height="12" transform="rotate(-8 {hx + 34} 92)"/>')
    s.append(f'<path d="M{hx - 38} 100 A64 64 0 0 1 {hx + 28} 100" stroke-dasharray="3 3"/>')
    s.append('</g></svg>')
    return "".join(s)

DECO = _deco_svg()

# Spis modułów (ten sam na /moduly/ i w menu na stronach modułów)
MOD_LIST = [("sportowy", "Moduł sportowy"), ("panel-narzedziowy", "Panel narzędziowy"), ("ogrod-wertykalny", "Ogród wertykalny"),
            ("plac-zabaw", "Plac zabaw"), ("przechowalnia-rowerow", "Moduł rowerowy")]

def mod_menu(current=""):
    """Menu tekstem nad arkuszem strony modułu: moduły ze spisu, bieżący zaznaczony."""
    items = []
    for n, (sl, nm) in enumerate(MOD_LIST, 1):
        cur = ' aria-current="page"' if sl == current else ""
        items.append(f'<a href="/moduly/{sl}/"{cur}>{e(nm)}</a>')
    return '<nav class="mod-menu" aria-label="Moduły">' + "".join(items) + '</nav>'


# ===================== Jeden szablon arkusza dla wszystkich stron (poza główną) =====================
# Ramka, tabliczka, zakładki i wyspa są zawsze te same. W ramce zawsze ten sam układ:
#   górny pasek: małe menu działu tekstem | lewa kolumna: ścieżka + tekst (kartkowany, strzałki pod tekstem)
#   + opcjonalny rysunek pod tekstem | prawa kolumna: Spis + plik zdjęć (bez spinacza, strzałki po bokach).
# Zmienia się tylko treść: tekst, spis, zdjęcia, ewentualnie rysunek.

BOOK_NAV = ('<div class="book-nav" aria-label="Kartkowanie"><button type="button" class="bk-prev" aria-label="Poprzednia strona">&#8592;</button>'
            '<span class="bk-pos">1 / 1</span><button type="button" class="bk-next" aria-label="Następna strona">&#8594;</button></div>')

INSPIRACJE_MENU = [("/inspiracje/", "Wszystkie inspiracje"), ("/inspiracje/wiata-wspornikowa/", "Wiata wspornikowa"),
                   ("/inspiracje/wiata-ukosne-podpory/", "Wiata na ukośnych podporach")]

def _menu_links(items, current_url=""):
    return "".join(f'<a href="{u}"{" aria-current=" + chr(34) + "page" + chr(34) if u == current_url else ""}>{e(t)}</a>' for u, t in items)

def town_menu(url=""):
    """Menu działu Realizacje / obszar działania: wybór miejscowości z listy (otwiera jej stronę) + wszystkie miejscowości."""
    try:
        from make_okolice import TOWNS, slug as town_slug
    except Exception:
        return '<nav class="mod-menu" aria-label="Obszar działania"><a href="/okolice/">Wszystkie miejscowości</a></nav>'
    opts = "".join(f'<option value="{e(n)}" data-href="/okolice/{town_slug(n)}/"></option>' for n, _, _ in sorted(TOWNS, key=lambda x: x[0]))
    return (f'<nav class="mod-menu real-menu" aria-label="Obszar działania">'
            f'<label class="go-town">Twoja miejscowość: <input type="text" list="towns-list" placeholder="wpisz nazwę" data-go autocomplete="off"></label>'
            f'<datalist id="towns-list">{opts}</datalist>{"" if url == "/realizacje/" else '<a href="/realizacje/">Realizacje</a>'}'
            f'<a href="/okolice/">Wszystkie miejscowości ({len(TOWNS)})</a></nav>')

def section_menu(path):
    """Małe menu w górnym pasku ramki - zależy tylko od działu, wygląda wszędzie tak samo."""
    parts = path.strip("/").split("/")
    sec = parts[0] if parts and parts[0] else ""
    url = "/" + "/".join(parts) + "/" if sec else "/"
    if sec == "moduly":
        if len(parts) == 1:  # na /moduly/ te same moduły są w Spisie
            return '<nav class="mod-menu" aria-label="Menu działu"></nav>'
        return mod_menu(parts[1])
    if sec in ("realizacje", "okolice"):
        return town_menu(url)
    if sec == "poradnik":
        return ('<nav class="mod-menu real-menu" aria-label="Poradnik"><form class="go-town" action="/poradnik/" method="get" role="search">'
                '<label>Szukaj w poradniku: <input type="search" name="q" placeholder="np. rowery, śnieg" autocomplete="off"></label></form>'
                f'{"" if url == "/poradnik/" else _menu_links([("/poradnik/", "Wszystkie porady")])}</nav>')
    if sec == "inspiracje":
        return f'<nav class="mod-menu" aria-label="Inspiracje">{_menu_links([m for m in INSPIRACJE_MENU if not (m[0] == "/inspiracje/" == url)], url)}</nav>'
    if sec == "montaz":
        return f'<nav class="mod-menu" aria-label="Montaż">{_menu_links([("/montaz/#jak-kupic", "Jak kupić"), ("/realizacje/", "Realizacje")], url)}</nav>'
    if sec == "dodatki":
        return f'<nav class="mod-menu" aria-label="Dodatki">{_menu_links([("/dodatki/ca-stand/", "Stojaki CA-Stand"), ("/moduly/", "Moduły do wiaty")], url)}</nav>'
    return '<nav class="mod-menu" aria-label="Menu działu"></nav>'

def photo_stack(items, label="Zdjęcia"):
    """Plik zdjęć bez spinacza: items = [(src, alt, podpis, link lub None)], numer n / N na ramce, strzałki po bokach."""
    if not items:
        return ""
    rots = [-3, 2, -2, 3, -1, 2]
    n = len(items)
    cards = []
    for i, (src, alt, cap, href) in enumerate(items):
        lazy = ' loading="lazy"' if i else ""
        img = f'<img src="{src}" alt="{e(alt)}" width="800" height="600"{lazy} decoding="async" draggable="false">'
        if href:
            img = f'<a href="{href}" draggable="false">{img}</a>'
        cards.append(f'<figure class="sticker" style="--r:{rots[i % len(rots)]}deg">{img}'
                     f'<figcaption><span>{e(cap)}</span><b>{i + 1} / {n}</b></figcaption></figure>')
    return f'<div class="hub-photos">{stack(cards, label, "no-drag")}</div>'

def spis_list(title, items, current=""):
    """Spis jako lista stron działu: items = [(href, tekst, znak po prawej, data-i lub None)]."""
    li = "".join(f'<li><a href="{h}"{" aria-current=" + chr(34) + "page" + chr(34) if h == current else ""}'
                 f'{" data-i=" + chr(34) + str(di) + chr(34) if di is not None else ""}><span>{e(t)}</span><i>{e(m)}</i></a></li>'
                 for h, t, m, di in items)
    return f'<nav class="toc" aria-label="{e(title)}"><p class="toc-title">{e(title)}</p><ol>{li}</ol></nav>'

def toc_from_h2(main, min_heads=2):
    """Nadaje nagłówkom h2 id s1, s2... i zwraca (main, spis). Numery stron w spisie wpisuje skrypt książki."""
    spans = [m.span() for m in _re.finditer(r'<aside class="solution">.*?</aside>', main, _re.S)]
    heads = []
    def _addid(m):
        if any(a <= m.start() < b for a, b in spans):
            return m.group(0)
        k = len(heads) + 1
        heads.append((k, _text(m.group(2))))
        return f'<h2{m.group(1) or ""} id="s{k}">{m.group(2)}</h2>'
    main = _re.sub(r'<h2( class="[^"]*")?>(.*?)</h2>', _addid, main, flags=_re.S)
    toc = ""
    if len(heads) >= min_heads:
        toc = '<nav class="toc" aria-label="Spis treści"><p class="toc-title">Spis</p><ol>' + "".join(
            f'<li><a href="#s{k}"><span>{e(t)}</span><i data-toc="s{k}"></i></a></li>' for k, t in heads[:12]) + '</ol></nav>'
    return main, toc

def sheet_layout(active, code, stamp_html, docs, path, crumbs="", text="", spis="", photos="", drawing="", draw_w="48%",
                 draw_ar=1.0, draw_max=0.75, strip_items=None):
    """Jeden układ ramki dla każdej strony. drawing = rysunek (np. detale, mapa): stoi po prawej w tekście,
       tekst go opływa (jak w Wordzie); draw_w = szerokość rysunku względem kolumny tekstu."""
    menu = section_menu(path)
    if drawing:
        fig = f'<figure class="sh-fig" style="--fig-w:{draw_w};--fig-ar:{draw_ar}" data-max="{draw_max}">{drawing}</figure>'
        k = text.find("</p>") + 4 if text.startswith('<p class="page-title"') else 0
        text = text[:k] + fig + text[k:]
    draw = ""
    field = f'''      <div class="fg fg-book book-swap fg-sheet">
        {menu}<div class="book-left">
          {spis}
          {photos}
        </div>
        <div class="book-right">
          <div class="book-pages view-text">
{text}
          </div>{BOOK_NAV}
          {draw}
        </div>
      </div>
      <div class="fg-foot">
        <div class="foot-cta"></div>
        {stamp_html}
      </div>'''
    return desk(field, active=active, docs=docs, code=code, sheet_cls="sheet-book", strip_items=strip_items)


def legacy_to_sheet(body, canonical):
    """Zamienia starą stronę (header + sekcje + footer) na arkusz wg jednego szablonu (sheet_layout).
       Treść i adresy bez zmian, cały tekst zostaje w HTML."""
    if 'class="site-head"' not in body or '<main>' not in body:
        return body
    am = _re.search(r'<a href="([^"]+)" aria-current="page">', body)
    active = ACTIVE_BY_HREF.get(am.group(1), "") if am else ""
    path = canonical.replace(SITE, "")
    if not active and path.startswith("/okolice/"):
        active = "realizacje"  # obszar działania jest częścią zakładki Realizacje
    if path.startswith("/zadaszenia/"):
        active = "zadaszenia"
    main = _re.search(r"<main>(.*)</main>", body, _re.S).group(1)
    hm = _re.search(r'<section class="(?:page-hero|art-head)">(.*?)</section>', main, _re.S)
    hero = hm.group(1) if hm else ""
    if hm:
        main = main.replace(hm.group(0), "", 1)
    def g(pat, src=hero):
        m = _re.search(pat, src, _re.S)
        return m.group(1) if m else ""
    crumbs = g(r'(<nav class="crumbs".*?</nav>)')
    kicker = _text(g(r'<p class="kicker">(.*?)</p>'))
    h1 = _text(g(r"<h1[^>]*>(.*?)</h1>")) or "CarportActive"
    lead = g(r'<p class="(?:lead|art-lead)"[^>]*>(.*?)</p>')
    price = _text(g(r'<p class="price">(.*?)</p>').replace("</small>", " "))
    pnote = g(r'<span class="price-note">(.*?)</span>')
    cm = _re.search(r'<section class="sec sec-dark" id="kontakt">(.*?)</section>', main, _re.S)
    if cm:
        main = main.replace(cm.group(0), "", 1)
        c = cm.group(1)
        ctitle = _text(_re.search(r"<h2[^>]*>(.*?)</h2>", c, _re.S).group(1)) if "<h2" in c else "Zapytanie o wycenę"
        intro = g(r'<p class="sec-intro">(.*?)</p>', c)
        extras = "".join(f'<p class="doc-small">{p}</p>' for p in _re.findall(r'<p style="[^"]*">(.*?)</p>', c, _re.S))
        fm = _re.search(r'(<form.*?</form>\s*<div class="form-ok".*?</div>)', c, _re.S)
        docs = doc("kontakt", ctitle, f'<p class="doc-lead">{intro}</p>{extras}{MAIL_LINE}{fm.group(1) if fm else ""}', "Karta zapytania")
    else:
        docs = contact_doc()
    sec = path.strip("/").split("/")[0]
    code, material, label = SECTION_INFO.get(sec, ("CA", "CarportActive", "Strona"))
    code = page_code(path) or code
    st = stamp(code, h1, kicker=kicker, material=material,
               big_label="Cena" if price else "", big_value=e(price) if price else "")
    # zdjęcia: zdjęcie z nagłówka + figury z bloków .works i zdjęcia z .gallery -> plik zdjęć po prawej
    items = []
    def attr(tag, a):
        m = _re.search(a + r'="([^"]*)"', tag)
        return html.unescape(m.group(1)) if m else ""
    im = _re.search(r"<img [^>]*>", hero)
    if im:
        items.append((attr(im.group(0), "src"), attr(im.group(0), "alt"), attr(im.group(0), "alt"), None))
    for blk in _re.findall(r'<div class="(?:works[^"]*|gallery)">.*?</div>', main, _re.S):
        for fig in _re.findall(r"<figure>.*?</figure>|<img [^>]*>", blk, _re.S):
            t = _re.search(r"<img [^>]*>", fig).group(0)
            hm2 = _re.search(r'<a href="([^"]+)"', fig)
            cap = _text(_re.search(r"<figcaption>(.*?)</figcaption>", fig, _re.S).group(1)) if "<figcaption>" in fig else attr(t, "alt")
            items.append((attr(t, "src"), attr(t, "alt"), cap, hm2.group(1) if hm2 and not hm2.group(1).endswith(".jpg") else None))
        main = main.replace(blk, "", 1)
    # lista porad: wyszukiwarka i tematy idą w miejsce spisu
    tools = ""
    pm = _re.search(r'<div class="plist-bar">.*?</div>\s*<div class="chips".*?</div>', main, _re.S)
    if pm:
        tools = '<div class="plist-tools">' + pm.group(0) + "</div>"
        main = main.replace(pm.group(0), "", 1)
    main, toc = toc_from_h2(main)
    text = (f'<p class="page-title" aria-hidden="true">{e(h1)}</p>' + (f'<p class="page-lead">{lead}</p>' if lead else "")
            + (f'<p class="note">{pnote}</p>' if pnote else "") + main)
    return sheet_layout(active, code, st, docs, path, crumbs=crumbs, text=text, spis=tools or toc,
                        photos=photo_stack(items, "Zdjęcia"))
