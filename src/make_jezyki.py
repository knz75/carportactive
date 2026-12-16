"""Wersje językowe: kopie wybranych polskich stron w /<lang>/... z tekstem ze słownika src/i18n/<lang>.json.

Polskie strony zostają źródłem: najpierw generatory, potem ten skrypt (bierze gotowy HTML ze static/).
Słownik: {"polski fragment": "tłumaczenie"}. Czego nie ma w słowniku - zostaje po polsku.

python src/make_jezyki.py            buduje wszystkie języki + hreflang na polskich stronach
python src/make_jezyki.py --extract  zapisuje src/i18n/_pl.json - wszystkie fragmenty do tłumaczenia
"""
import json, os, re, sys, html

HERE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(HERE, "..", "static")
I18N = os.path.join(HERE, "i18n")
SITE = "https://carportactive.pl"

# kod, nazwa w przełączniku, og:locale
LANGS = [("en", "English", "en_GB"), ("de", "Deutsch", "de_DE"), ("uk", "Українська", "uk_UA"),
         ("ru", "Русский", "ru_RU"), ("es", "Español", "es_ES"), ("fr", "Français", "fr_FR"),
         ("it", "Italiano", "it_IT"), ("tr", "Türkçe", "tr_TR")]

PAGES = ["/", "/wiaty/", "/konfigurator/", "/moduly/",
         "/moduly/sportowy/", "/moduly/panel-narzedziowy/", "/moduly/ogrod-wertykalny/", "/moduly/plac-zabaw/",
         "/moduly/przechowalnia-rowerow/", "/moduly/solar-box/", "/moduly/przeslo-zaluzjowe/", "/moduly/zamknieta-wiata/",
         "/dodatki/ca-stand/", "/realizacje/", "/inspiracje/", "/inspiracje/wiata-wspornikowa/",
         "/inspiracje/wiata-ukosne-podpory/", "/zadaszenia/", "/zadaszenia/pinela-carport/", "/montaz/",
         "/ai/", "/wiata-na-dzialce/", "/polityka-prywatnosci/"]

INLINE = {"a", "strong", "em", "b", "i", "span", "br", "sup", "sub", "small", "code", "abbr", "mark", "s", "u", "wbr"}
TOKEN = re.compile(r"(<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)", re.S | re.I)
WORD = re.compile(r"[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]{2,}")
ATTR = re.compile(r'\b(alt|title|placeholder|aria-label)="([^"]*)"')
META = re.compile(r'(<meta (?:name="description"|property="og:(?:title|description)") content=")([^"]*)(")')


def norm(s):
    return " ".join(s.split())


def tag_name(t):
    m = re.match(r"</?\s*([a-zA-Z0-9]+)", t)
    return m.group(1).lower() if m else ""


def runs(doc):
    """Dzieli HTML na kawałki: ("txt", tekst z tagami inline) albo ("raw", reszta)."""
    out, cur = [], []
    for tok in TOKEN.split(doc):
        if not tok:
            continue
        is_tag = tok.startswith("<")
        if not is_tag or (tag_name(tok) in INLINE and not tok.startswith("<!--")):
            cur.append(tok)
            continue
        if cur:
            out.append(("txt", "".join(cur)))
            cur = []
        out.append(("raw", tok))
    if cur:
        out.append(("txt", "".join(cur)))
    return out


def is_text(run):
    return bool(WORD.search(re.sub(r"<[^>]+>", " ", run)))


def top_text(run):
    """Czy w kawałku jest tekst poza tagami inline (zdanie z linkiem) - wtedy tłumaczymy całość.
    Jeśli same tagi (menu, lista etykiet) - tłumaczymy każdy tekst osobno."""
    s = run
    for _ in range(4):
        s = re.sub(r"<([a-z]+)\b[^>]*>(?:(?!<\1\b).)*?</\1>", " ", s, flags=re.S | re.I)
    return bool(WORD.search(re.sub(r"<[^>]+>", " ", s)))


def pieces(run):
    """Kawałek do tłumaczenia: całość albo pojedyncze teksty między tagami."""
    if top_text(run):
        return [run]
    return [t for t in TOKEN.split(run) if t and not t.startswith("<")]


def segments(doc):
    seg = []
    body = doc[doc.find("<body"):] if "<body" in doc else doc
    for kind, s in runs(body):
        if kind == "txt" and is_text(s):
            seg += [norm(p) for p in pieces(s) if is_text(p)]
        elif kind == "raw" and s.startswith("<") and not s.startswith(("<script", "<style", "<!--")):
            seg += [html.unescape(v) for _, v in ATTR.findall(s) if WORD.search(v)]
    m = re.search(r"<title>(.*?)</title>", doc, re.S)
    if m:
        seg.append(html.unescape(norm(m.group(1))))
    seg += [html.unescape(v) for _, v, _ in META.findall(doc)]
    return seg


def path_of(url):
    return os.path.join(STATIC, url.strip("/"), "index.html") if url != "/" else os.path.join(STATIC, "index.html")


def extract():
    order, where = [], {}
    for u in PAGES:
        for s in segments(open(path_of(u), encoding="utf-8").read()):
            if s not in where:
                order.append(s)
                where[s] = u
    os.makedirs(I18N, exist_ok=True)
    json.dump({s: where[s] for s in order}, open(os.path.join(I18N, "_pl.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(len(order), "fragmentów,", sum(len(s.split()) for s in order), "słów")


def hreflang(url):
    rows = [f'<link rel="alternate" hreflang="pl" href="{SITE}{url}">']
    rows += [f'<link rel="alternate" hreflang="{c}" href="{SITE}/{c}{url}">' for c, _, _ in LANGS]
    rows.append(f'<link rel="alternate" hreflang="x-default" href="{SITE}{url}">')
    return "<!--HREFLANG-->" + "\n".join(rows) + "<!--/HREFLANG-->"


def put_hreflang(doc, url):
    doc = re.sub(r"<!--HREFLANG-->.*?<!--/HREFLANG-->\n?", "", doc, flags=re.S)
    return doc.replace("</head>", hreflang(url) + "\n</head>", 1)


def switcher(url, cur):
    opts = [("pl", "Polski", url)] + [(c, n, f"/{c}{url}") for c, n, _ in LANGS]
    links = "".join(f'<a href="{h}" hreflang="{c}" lang="{c}"{" aria-current=\"true\"" if c == cur else ""}>{n}</a>'
                    for c, n, h in opts)
    return (f'<details class="lang-sw"><summary aria-label="Language">{cur.upper()}</summary>'
            f'<div class="lang-list">{links}</div></details>')


def swap(s, d):
    k = norm(s)
    if k not in d:
        return s
    return s[:len(s) - len(s.lstrip())] + d[k] + s[len(s.rstrip()):]


def translate(doc, d):
    out = []
    for kind, s in runs(doc):
        if kind == "txt" and is_text(s):
            ps = pieces(s)
            if len(ps) == 1 and ps[0] == s:
                s = swap(s, d)
            else:
                s = "".join(swap(t, d) if not t.startswith("<") else t for t in TOKEN.split(s) if t)
        else:
            if s.startswith("<") and not s.startswith(("<script", "<style", "<!--")):
                s = ATTR.sub(lambda m: f'{m.group(1)}="{html.escape(d.get(html.unescape(m.group(2)), html.unescape(m.group(2))), quote=True)}"'
                             if html.unescape(m.group(2)) in d else m.group(0), s)
        out.append(s)
    doc = "".join(out)
    doc = re.sub(r"<title>(.*?)</title>",
                 lambda m: "<title>" + html.escape(d.get(html.unescape(norm(m.group(1))), html.unescape(m.group(1))), quote=False) + "</title>",
                 doc, count=1, flags=re.S)
    doc = META.sub(lambda m: m.group(1) + html.escape(d.get(html.unescape(m.group(2)), html.unescape(m.group(2))), quote=True) + m.group(3), doc)
    return doc


def localize(doc, url, code, locale, d):
    doc = translate(doc, d)
    doc = doc.replace('<html lang="pl">', f'<html lang="{code}">', 1)
    doc = doc.replace('content="pl_PL"', f'content="{locale}"')
    doc = doc.replace(f'<link rel="canonical" href="{SITE}{url}">', f'<link rel="canonical" href="{SITE}/{code}{url}">')
    doc = doc.replace(f'<meta property="og:url" content="{SITE}{url}">', f'<meta property="og:url" content="{SITE}/{code}{url}">')
    # linki do przetłumaczonych stron prowadzą do wersji w tym języku (kotwice zostają)
    tr = set(PAGES)
    doc = re.sub(r'href="(/[^"#?]*)([#?][^"]*)?"',
                 lambda m: f'href="/{code}{m.group(1)}{m.group(2) or ""}"' if m.group(1) in tr else m.group(0), doc)
    doc = re.sub(r'href="(#[^"]*)"', r'href="\1"', doc)
    # słownik dla skryptów (arkusz.js, ai.js...) - teksty rysowane w przeglądarce
    js = {k: re.sub(r'href="(/[^"#?]*)"', lambda m: f'href="/{code}{m.group(1)}"' if m.group(1) in tr else m.group(0), v)
          for k, v in d.items() if k.startswith("js:")}
    tag = f'<script>window.CA_LANG="{code}";window.CA_T={json.dumps({k[3:]: v for k, v in js.items()}, ensure_ascii=False)};</script>'
    doc = doc.replace("</head>", tag + "\n</head>", 1)
    doc = doc.replace("<body>", "<body>\n" + switcher(url, code), 1)
    # zapytanie z formularza: w wiadomości widać, z jakiej wersji językowej przyszło
    doc = doc.replace("fd.append('msg', msg);", "fd.append('msg', '[" + code.upper() + "] ' + msg);")
    return doc


def fresh(doc):
    """Odświeża ?v=... przy CSS/JS (strony modułów nie są przebudowywane, a skrypty się zmieniają)."""
    import hashlib
    def v(m):
        f = os.path.join(STATIC, m.group(1).lstrip("/"))
        return m.group(1) + "?v=" + hashlib.md5(open(f, "rb").read()).hexdigest()[:8] if os.path.exists(f) else m.group(0)
    return re.sub(r"(/(?:css|js)/[\w.-]+)\?v=[0-9a-f]{8}", v, doc)


def build():
    for url in PAGES:
        p = path_of(url)
        src = fresh(open(p, encoding="utf-8").read())
        src = put_hreflang(src, url)
        if "lang-sw" not in src:
            src = src.replace("<body>", "<body>\n" + switcher(url, "pl"), 1)
        else:
            src = re.sub(r'<details class="lang-sw">.*?</details>', switcher(url, "pl"), src, count=1, flags=re.S)
        open(p, "w", encoding="utf-8").write(src)
    for code, _, locale in LANGS:
        f = os.path.join(I18N, code + ".json")
        d = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
        for url in PAGES:
            src = open(path_of(url), encoding="utf-8").read()
            src = re.sub(r'<details class="lang-sw">.*?</details>\n?', "", src, count=1, flags=re.S)
            out = os.path.join(STATIC, code, url.strip("/"), "index.html")
            os.makedirs(os.path.dirname(out), exist_ok=True)
            open(out, "w", encoding="utf-8").write(localize(src, url, code, locale, d))
        # słownik dla stron tylko po polsku (Poradnik, miejscowości): menu, przyciski, stopka - tłumaczy zgoda.js
        shell = {k: v for k, v in d.items() if k.startswith("js:") or len(k) <= 400}
        os.makedirs(os.path.join(STATIC, "i18n"), exist_ok=True)
        json.dump(shell, open(os.path.join(STATIC, "i18n", code + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(code, len(d), "fraz")
    # świeże ?v= na wszystkich stronach (zgoda.js z obsługą języka jest na każdej stronie)
    skip = {os.path.join(STATIC, c) for c, _, _ in LANGS}
    for root, dirs, files in os.walk(STATIC):
        dirs[:] = [x for x in dirs if os.path.join(root, x) not in skip]
        if "index.html" in files:
            f = os.path.join(root, "index.html")
            a = open(f, encoding="utf-8").read()
            b = fresh(a)
            if a != b:
                open(f, "w", encoding="utf-8").write(b)


if __name__ == "__main__":
    extract() if "--extract" in sys.argv else build()
