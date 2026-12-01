from layout import *

def article_html(a, f, related, base="/poradnik/", robots="index, follow"):
    url = f"{SITE}{base}{a['adres']}/"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": a["tytul"], "description": a["opis_meta"], "inLanguage": "pl",
         "datePublished": a.get("wydano", a.get("wygenerowano", "")), "author": {"@type": "Organization", "name": "CarportActive"},
         "publisher": {"@type": "Organization", "name": "CarportActive"}, "mainEntityOfPage": url},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "CarportActive", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Poradnik", "item": SITE + "/poradnik/"},
            {"@type": "ListItem", "position": 3, "name": a["tytul"], "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q["pytanie"],
            "acceptedAnswer": {"@type": "Answer", "text": q["odpowiedz"]}} for q in a["faq"]]}]}
    body_html = "\n".join(f"<h2>{e(s['h2'])}</h2>\n" + "\n".join(f"<p>{e(p)}</p>" for p in s["akapity"]) for s in a["sekcje"])
    faq = "\n".join(f'<details class="faq-item"><summary>{e(q["pytanie"])}</summary><p>{e(q["odpowiedz"])}</p></details>' for q in a["faq"])
    rel = ""
    if related:
        rel = '<section class="art-sec sec-paper"><div class="wrap-narrow"><h2>Podobne porady</h2><ul class="link-list">' + \
              "".join(f'<li><a href="{base}{r["adres"]}/">{e(r["tytul"])}</a></li>' for r in related) + "</ul></div></section>"
    body = f'''{header("poradnik")}
<main>
<section class="art-head">
  <div class="wrap-narrow">
    <nav class="crumbs" aria-label="Ścieżka"><a href="/">CarportActive</a> / <a href="/poradnik/">Poradnik</a></nav>
    <h1>{e(a["tytul"])}</h1>
    <p class="art-lead">{e(a["wstep"])}</p>
  </div>
</section>
<div class="wrap-narrow">
  <article class="art-body">
{body_html}
  </article>
  <aside class="solution">
    <img src="{f["img"]}" alt="{e(f["h1"])}" width="480" height="400" loading="lazy" decoding="async">
    <div class="solution-text">
      <h2>{e(f["h1"])}</h2>
      <p>{e(a["rozwiazanie"])}</p>
      <div class="actions"><a class="btn btn-green btn-small" href="{f["url"]}">Zobacz szczegóły</a><a class="btn btn-outline btn-small" href="{f["url"]}#kontakt">Zapytaj o wycenę</a></div>
    </div>
  </aside>
</div>
<section class="art-sec">
  <div class="wrap-narrow">
    <h2>Pytania</h2>
{faq}
  </div>
</section>
{rel}
</main>
{FOOTER}'''
    return page(a["tytul"] + " | CarportActive", a["opis_meta"], url, body, robots=robots, og_image=f["img"], og_type="article", ld=ld)

def index_html(arts, facts, base="/poradnik/", robots="index, follow"):
    """Lista porad: wyszukiwarka, tematy, karty z opisem i datą. Wszystkie linki są w HTML (indeksacja), JS tylko filtruje."""
    arts = sorted(arts, key=lambda a: (a.get("wydano", ""), a.get("nr", 0)), reverse=True)
    cats = {}
    for a in arts: cats[a["link"]] = cats.get(a["link"], 0) + 1
    chips = f'<button type="button" class="on" data-cat="">Wszystkie<b>{len(arts)}</b></button>' + "".join(
        f'<button type="button" data-cat="{e(k)}">{e(facts[k]["name"])}<b>{n}</b></button>' for k, n in cats.items())
    cards = "\n".join(
        f'<li data-cat="{e(a["link"])}" data-q="{e((a["tytul"] + " " + a.get("opis_meta", "") + " " + " ".join(x.get("h2", "") for x in a.get("sekcje", []))).lower())}"><a href="{base}{a["adres"]}/">'
        f'<strong>{e(a["tytul"])}</strong><span>{e(a.get("opis_meta", ""))}</span><small>{e(facts[a["link"]]["name"])} · {e(a.get("wydano", ""))}</small></a></li>' for a in arts)
    body = f'''{header("poradnik")}
<main>
<section class="art-head">
  <div class="wrap-narrow">
    <nav class="crumbs" aria-label="Ścieżka"><a href="/">CarportActive</a> / Poradnik</nav>
    <h1>Poradnik</h1>
    <p class="art-lead">Praktyczne porady o podjeździe, ogrodzie i przechowywaniu rzeczy przy domu.</p>
  </div>
</section>
<section class="art-sec"><div class="wrap-narrow">
<div class="plist">
  <div class="plist-bar"><input type="search" placeholder="Szukaj, np. rowery, śnieg..." aria-label="Szukaj w poradniku"><span class="plist-count"></span></div>
  <div class="chips" role="group" aria-label="Tematy">{chips}</div>
  <ul class="pcards">
{cards}
  </ul>
  <button type="button" class="plist-more">Pokaż więcej porad</button>
</div>
</div></section>
</main>
{FOOTER}'''
    return page("Poradnik - wiata, ogród, narzędzia, rowery | CarportActive",
                "Praktyczne porady: jak przechowywać narzędzia, rowery i drewno, jak urządzić podjazd, kącik do ćwiczeń i plac zabaw przy domu.",
                SITE + base, body, robots=robots)

def home_guides(arts):
    if not arts: return ""
    return ('\n<section class="sec sec-paper"><div class="wrap"><div class="narrow"><h2 class="sec-title">Poradnik</h2>'
            '<p class="sec-intro">Praktyczne porady o podjeździe, ogrodzie i przechowywaniu rzeczy przy domu.</p><ul class="link-list">' +
            "".join(f'<li><a href="/poradnik/{a["adres"]}/">{e(a["tytul"])}</a></li>' for a in arts[:6]) +
            '</ul><p style="margin-top:20px"><a href="/poradnik/" style="font-weight:600">Wszystkie porady</a></p></div></div></section>\n')
