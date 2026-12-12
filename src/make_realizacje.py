import os
from layout import *

# (plik, podpis, slug strony realizacji lub None)
ALL = [
 ("r01-wiata-przesla-orzech", "Wiata dwustanowiskowa z przęsłami żaluzjowymi w kolorze orzech", None),
 ("r03-wiata-przesla-ciemny-orzech", "Wiata dwustanowiskowa z przęsłami w kolorze ciemny orzech - Serock", "wiata-serock"),
 ("r02-wiata-orzech-przy-domu", "Wiata przy domu z przęsłami w kolorze orzech", None),
 ("r13-przeslo-orzech-przy-domu", "Przęsło orzech przy wiacie i dopasowana osłona na ścianie domu", None),
 ("r04-wiata-przy-garazu", "Wiata dobudowana do garażu - Otwock Mały", "wiata-otwock-maly"),
 ("r05-wiata-z-oswietleniem", "Wiata na kampera przy garażu z oświetleniem - Chrzanów Mały", "wiata-chrzanow-maly"),
 ("r06-wiata-wielostanowiskowa", "Wiata wielostanowiskowa dla karetek - Warszawa", "wiata-warszawa"),
 ("r08-wiata-wzdluz-sciany", "Wiata wzdłuż ściany budynku - Żyrardów", "wiata-zyrardow"),
 ("r07-wiata-nad-wjazdem", "Wiata nad wjazdem od strony ulicy", None),
 ("r09-schowek-pod-wiata", "Wiata z zamykanym schowkiem - Piskórka", "wiata-piskorka"),
 ("r10-zabudowa-boczna", "Pełna zabudowa boczna wiaty - Piskórka", "wiata-piskorka"),
 ("r11-wiata-przeszklona", "Wiata z przeszkleniem i bramą garażową - Konstancin-Jeziorna", "wiata-konstancin-jeziorna"),
 ("r12-wiata-przeszklona-detal", "Przeszklona wiata z bliska - Konstancin-Jeziorna", "wiata-konstancin-jeziorna"),
 ("r15-domek-narzedziowy-konstancin", "Domek narzędziowy z blachy falistej - Konstancin-Jeziorna", "domek-narzedziowy-konstancin-jeziorna"),
 ("r16-domek-narzedziowy-pod-dachem", "Pod dachem domku: od środka jasna blacha - Konstancin-Jeziorna", "domek-narzedziowy-konstancin-jeziorna"),
 ("r17-blacha-falista-detal", "Ściana z blachy falistej w kolorze antracyt - Konstancin-Jeziorna", "domek-narzedziowy-konstancin-jeziorna"),
 ("r24-garaz-falenica-front", "Garaż z płyt warstwowych 6 x 6 m z bramą segmentową - Warszawa-Falenica", "garaz-warszawa-falenica"),
 ("r25-garaz-falenica-otwarta-brama", "Garaż z płyt warstwowych z otwartą bramą i oświetleniem - Warszawa-Falenica", "garaz-warszawa-falenica"),
 ("z03-wiata-zamknieta-z-brama-segmentowa", "Zamknięta wiata z bramą segmentową i ścianą z żaluzji", None),
 ("z02-wiata-przelotowa-dwie-bramy", "Wiata przelotowa z bramą z przodu i z tyłu - Konstancin-Jeziorna", "domek-narzedziowy-konstancin-jeziorna"),
 ("r14-zadaszenie-tarasu", "Zadaszenie tarasu w kolorze dopasowanym do domu", None),
]

CASES = [
 dict(slug="wiata-warszawa", town="Warszawa", h1="Wiata wielostanowiskowa dla karetek - Warszawa",
      lead="Wiata na kilka pojazdów służbowych - karetek pogotowia - ze ścianą tylną i boczną z przęseł żaluzjowych.",
      imgs=["r06-wiata-wielostanowiskowa"],
      done=["Długa wiata na kilka stanowisk dla karetek pogotowia", "Konstrukcja stalowa w kolorze antracyt RAL 7016", "Dach z blachy trapezowej", "Ściana tylna i boczna z przęseł żaluzjowych w kolorze antracyt"],
      module=("/moduly/przeslo-zaluzjowe/", "Przęsło żaluzjowe")),
 dict(slug="wiata-piskorka", town="Piskórka", h1="Wiata z zamykanym schowkiem - Piskórka",
      lead="Wiata z pełną zabudową ściany i zamykanym schowkiem z drzwiami pod tym samym dachem.",
      imgs=["r09-schowek-pod-wiata", "r10-zabudowa-boczna"],
      done=["Zamykany schowek z drzwiami pod wiatą", "Pełna zabudowa boczna w kolorze antracyt", "Oświetlenie pod dachem", "Rynny i odprowadzenie wody"],
      module=("/moduly/przechowalnia-rowerow/", "Przechowalnia rowerów i zamknięta strefa")),
 dict(slug="wiata-serock", town="Serock", h1="Wiata z przęsłami ciemny orzech - Serock",
      lead="Wiata dwustanowiskowa z płaskim dachem, osłonięta z boku i z tyłu przęsłami w kolorze ciemny orzech.",
      imgs=["r03-wiata-przesla-ciemny-orzech"],
      done=["Wiata dwustanowiskowa z płaskim dachem", "Konstrukcja w kolorze antracyt RAL 7016", "Przęsła żaluzjowe w kolorze ciemny orzech z boku i z tyłu", "Rynna i rura spustowa przy słupie"],
      module=("/moduly/przeslo-zaluzjowe/", "Przęsło żaluzjowe")),
 dict(slug="wiata-otwock-maly", town="Otwock Mały", h1="Wiata dobudowana do garażu - Otwock Mały",
      lead="Wiata przy domu, dostawiona do bryły garażu, z boczną ścianą z przęseł żaluzjowych.",
      imgs=["r04-wiata-przy-garazu"],
      done=["Wiata dostawiona do garażu przy domu", "Konstrukcja w kolorze antracyt RAL 7016", "Boczna ściana z przęseł żaluzjowych w kolorach antracyt i orzech"],
      module=("/moduly/przeslo-zaluzjowe/", "Przęsło żaluzjowe")),
 dict(slug="wiata-chrzanow-maly", town="Chrzanów Mały", h1="Wiata na kampera przy garażu - Chrzanów Mały",
      lead="Długa wiata obok garażu, pod którą mieści się kamper, z pełną ścianą boczną i tylną oraz oświetleniem pod dachem.",
      imgs=["r05-wiata-z-oswietleniem"],
      done=["Długa wiata dostawiona do garażu, wysokość dopasowana do kampera", "Ściana tylna i boczna z przęseł w ciemnym kolorze", "Oświetlenie pod dachem", "Konstrukcja w kolorze antracyt RAL 7016"],
      module=("/moduly/przeslo-zaluzjowe/", "Przęsło żaluzjowe")),
 dict(slug="wiata-konstancin-jeziorna", town="Konstancin-Jeziorna", h1="Przeszklona wiata garażowa - Konstancin-Jeziorna",
      lead="Wiata z przeszklonymi ścianami, bramą segmentową i lampami na słupach.",
      imgs=["r11-wiata-przeszklona", "r12-wiata-przeszklona-detal"],
      done=["Wiata z płaskim dachem na dwa stanowiska", "Ściany z przeszkleń", "Brama segmentowa od frontu", "Lampy na słupach konstrukcji"],
      module=None),
 dict(slug="wiata-zyrardow", town="Żyrardów", h1="Wiata wzdłuż ściany budynku - Żyrardów",
      lead="Wiata z płaskim dachem postawiona wzdłuż ściany budynku, na rzędzie słupów.",
      imgs=["r08-wiata-wzdluz-sciany"],
      done=["Wiata wzdłuż ściany budynku", "Płaski dach", "Konstrukcja w kolorze antracyt RAL 7016"],
      module=None),
 dict(slug="domek-narzedziowy-konstancin-jeziorna", town="Konstancin-Jeziorna", spis="Konstancin-Jeziorna - domek", h1="Domek narzędziowy z blachy falistej - Konstancin-Jeziorna",
      lead="Domek narzędziowy 3 x 4 m z dachem jednospadowym, postawiony przy domu. Ściany z blachy falistej w kolorze antracyt, od środka jasne. "
           "U tego samego klienta stoi nasza wiata przelotowa z bramami z przodu i z tyłu.",
      imgs=["r15-domek-narzedziowy-konstancin", "r16-domek-narzedziowy-pod-dachem", "r17-blacha-falista-detal",
            "r18-domek-wieczorem-otwarte-drzwi", "r19-domek-polki-na-listwach", "r20-domek-wnetrze-polki",
            "r21-domek-polki-i-drzwi", "r22-domek-przy-scianie-domu", "r23-domek-dach-z-rynna", "z02-wiata-przelotowa-dwie-bramy"],
      done=["Domek narzędziowy 3 x 4 m z dachem jednospadowym", "Dach z blachy trapezowej T55 z powłoką antykondensacyjną",
            "Ściany z blachy falistej, od środka jasne", "Drzwi zewnętrzne", "Rynna i rura spustowa",
            "Wzmocnienia ścian i system półek na listwach ściennych z wieszakami - 3 rzędy półek"],
      films=[dict(id="OJ8rwUh7tHQ", pion=True, date="2026-12-06", label="Było: domek przed wykończeniem wnętrza",
                  title="Nowoczesny domek narzędziowy - realizacja Konstancin-Jeziorna"),
             dict(id="D0rHwKa0OhM", pion=True, date="2026-12-10", label="Jest: gotowy domek z półkami i wieszakami",
                  title="Domek narzędziowy z blachy falistej 3x4 m - Konstancin-Jeziorna")],
      module=None),
 dict(slug="garaz-warszawa-falenica", town="Warszawa", map_label="Falenica", spis="Warszawa-Falenica - garaż", h1="Garaż z płyt warstwowych 6 x 6 m - Warszawa-Falenica",
      lead="Garaż 6 x 6 m zbudowany na stalowej konstrukcji wiaty z profili 100 x 100 mm i obłożony płytą warstwową 60 mm w kolorze antracyt. "
           "Brama segmentowa z napędem Hörmann, drzwi boczne z wąskim oknem, oświetlenie w środku i na elewacji. "
           "Robimy takie garaże pod klucz: bramę, okna i drzwi można kupić osobno, a my je montujemy.",
      imgs=["r24-garaz-falenica-front", "r25-garaz-falenica-otwarta-brama", "r26-garaz-falenica-oswietlenie", "r27-garaz-falenica-bok",
            "r28-garaz-falenica-drzwi-okno", "r29-garaz-falenica-od-drogi", "r30-garaz-falenica-brama-od-srodka",
            "r31-garaz-falenica-naped-hormann", "r32-garaz-falenica-plyta-detal", "r33-garaz-falenica-gniazdo-napedu"],
      done=["Konstrukcja stalowa jak w wiacie, profile 100 x 100 mm", "Ściany i dach z płyty warstwowej 60 mm",
            "Montaż bramy segmentowej z napędem Hörmann", "Montaż drzwi bocznych i wąskiego okna",
            "Montaż oświetlenia: 16 punktów w środku i lampy na elewacji. Oprawy wybrał i kupił klient",
            "Instalacja elektryczna schowana w konstrukcji: kable prowadzimy wewnątrz słupów 100 x 100 mm, z otworem w profilu i puszką elektryczną, "
            "a w tej wiacie także w poprzeczkach typu omega, gdzie trzymają je klipsy. Na wierzchu nic nie wisi",
            "Gniazdo zasilania napędu bramy zamontowane przy poprzeczce, kabel do napędu schowany w profilu",
            "Rynna i rura spustowa",
            "Kostka brukowa: rozebrana w miejscach słupów i ułożona z powrotem (wyceniamy osobno)"],
      note="Montaż całości zajął 7 dni roboczych. Koszt montażu w tej realizacji: ok. 8-9 tys. zł*. "
           "*Kwota orientacyjna, bez materiałów. Każdy garaż wyceniamy indywidualnie.",
      module=("/moduly/zamknieta-wiata/", "Zamknięta wiata")),
]

CAPTION = {f: c for f, c, s in ALL}
# zdjęcia tylko na stronie realizacji (nie w galerii /realizacje/)
CAPTION.update({
    "r18-domek-wieczorem-otwarte-drzwi": "Domek wieczorem, otwarte drzwi, w środku półki - Konstancin-Jeziorna",
    "r19-domek-polki-na-listwach": "Półki na listwach ściennych, 3 rzędy - Konstancin-Jeziorna",
    "r20-domek-wnetrze-polki": "Wnętrze domku: półki wzdłuż dwóch ścian - Konstancin-Jeziorna",
    "r21-domek-polki-i-drzwi": "Półki i drzwi od środka - Konstancin-Jeziorna",
    "r22-domek-przy-scianie-domu": "Domek przy ścianie domu - Konstancin-Jeziorna",
    "r23-domek-dach-z-rynna": "Dach z rynną i ściana z blachy falistej - Konstancin-Jeziorna",
    "r26-garaz-falenica-oswietlenie": "Otwarta brama i lampy na elewacji garażu - Warszawa-Falenica",
    "r27-garaz-falenica-bok": "Garaż z płyt warstwowych od strony działki - Warszawa-Falenica",
    "r28-garaz-falenica-drzwi-okno": "Drzwi boczne i wąskie okno w ścianie z płyty - Warszawa-Falenica",
    "r29-garaz-falenica-od-drogi": "Garaż przy drodze, za nim dom - Warszawa-Falenica",
    "r30-garaz-falenica-brama-od-srodka": "Brama segmentowa od środka garażu - Warszawa-Falenica",
    "r31-garaz-falenica-naped-hormann": "Napęd bramy Hörmann pod dachem z płyty - Warszawa-Falenica",
    "r32-garaz-falenica-plyta-detal": "Narożnik garażu: płyta warstwowa i obróbka - Warszawa-Falenica",
    "r33-garaz-falenica-gniazdo-napedu": "Gniazdo napędu bramy i kabel schowany w poprzeczce omega - Warszawa-Falenica",
})

def contact(town):
    return f'''<section class="sec sec-dark" id="kontakt">
  <div class="wrap contact-grid">
    <div>
      <h2 class="sec-title">Chcesz podobną wiatę?</h2>
      <p class="sec-intro">Montujemy w całej Polsce, także w okolicy miejscowości {e(town)}. Napisz, jaki rozmiar Cię interesuje i gdzie ma stanąć wiata. Odezwiemy się w ciągu 24 godzin.</p>
      <p style="color:#aab1b8">Masz zdjęcie podjazdu? <a href="/ai/" style="color:var(--green-hi)">Wizualizator AI pokaże wiatę na Twoim podwórku w 3 wariantach.</a></p>
    </div>
    <div>
    {form(MODULE_OPTIONS, placeholder=f"Wymiary (np. 4x6 m), miejscowość, pytania", button="Wyślij zapytanie o wycenę")}
    </div>
  </div>
</section>'''

def town_link(c):
    """Link do strony miejscowości z /okolice/ - tej samej albo najbliższej z listy."""
    from make_okolice import TOWNS, CASE_POS, slug as town_slug
    names = [t[0] for t in TOWNS]
    if c["town"] in names:
        t = c["town"]
        lead = "Wiaty garażowe w tej okolicy"
    else:
        la, lo = CASE_POS[c["slug"]]
        t = min(TOWNS, key=lambda x: (x[1] - la) ** 2 + ((x[2] - lo) * 0.61) ** 2)[0]
        lead = "Najbliższa miejscowość z naszej listy"
    return f'<p class="spec-more">{lead}: <a href="/okolice/{town_slug(t)}/">wiaty garażowe - {e(t)}</a>.</p>'

def case_page(c):
    url = f"{SITE}/realizacje/{c['slug']}/"
    imgs = c["imgs"]
    done = "".join(f'<li><b>{i}</b><span>{e(x)}</span></li>' for i, x in enumerate(c["done"], 1))
    mod = f'<p class="spec-more">Zobacz więcej o tym rozwiązaniu: <a href="{c["module"][0]}">{e(c["module"][1])}</a>.</p>' if c["module"] else ""
    code = sheet_code("realizacje", f"R{CASES.index(c) + 1}")
    st = stamp(code, c["h1"], kicker="Realizacja",
               material="Realizacja u klienta. Stal S235, profile 100 × 100 mm",
               big_label="Miejscowość", big_value=e(c["town"]))
    note = f'<p class="note">{e(c["note"])}</p>' if c.get("note") else ""
    films = c.get("films") or ([c["film"]] if c.get("film") else [])
    film_html = ""
    if films:
        for f in films:
            box = "max-width:360px;aspect-ratio:9/16" if f.get("pion") else "max-width:800px;aspect-ratio:16/9"
            film_html += (f'<div style="{box};margin:16px auto 0"><iframe src="https://www.youtube-nocookie.com/embed/{f["id"]}?rel=0" '
                          f'title="{e(f.get("label") or f["title"])}" loading="lazy" allow="encrypted-media; picture-in-picture" allowfullscreen '
                          f'style="width:100%;height:100%;border:0"></iframe></div>')
        film_html = ("<h2>Film: było - jest</h2>" if len(films) > 1 else "<h2>Film</h2>") + film_html
    text = (f'<p class="page-title" aria-hidden="true">{e(c["h1"])}</p><p class="page-lead">{e(c["lead"])}</p>{film_html}'
            f'<h2>Co zrobiliśmy</h2><ol class="spec-list">{done}</ol>{note}{mod}{town_link(c)}')
    spis = spis_list("Realizacje", [(f"/realizacje/{o['slug']}/", o.get("spis", o["town"]), f"R{n}", None) for n, o in enumerate(CASES, 1)],
                     current=f"/realizacje/{c['slug']}/")
    items = [(f"/img/realizacje/{f}.jpg", CAPTION[f], CAPTION[f], None) for f in imgs]
    items += [(f"/img/realizacje/{o['imgs'][0]}.jpg", o["h1"], o["h1"], f"/realizacje/{o['slug']}/") for o in CASES if o is not c]
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "CarportActive", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Realizacje", "item": SITE + "/realizacje/"},
        {"@type": "ListItem", "position": 3, "name": c["h1"], "item": url}]}
    if films:
        ld = {"@context": "https://schema.org", "@graph": [{k: v for k, v in ld.items() if k != "@context"}] + [
              {"@type": "VideoObject", "name": f["title"], "description": c["lead"],
               "thumbnailUrl": [f"https://i.ytimg.com/vi/{f['id']}/hqdefault.jpg"],
               "uploadDate": f["date"] + ("" if "T" in f["date"] else "T12:00:00+01:00"), "embedUrl": f"https://www.youtube.com/embed/{f['id']}"} for f in films]}
    docs = contact_doc(f"Chcesz podobną wiatę? Montujemy w całej Polsce, także w okolicy miejscowości {c['town']}. Napisz, jaki rozmiar Cię interesuje i gdzie ma stanąć wiata. Odezwiemy się w ciągu 24 godzin.")
    body = sheet_layout("realizacje", code, st, docs, f"/realizacje/{c['slug']}/", text=text, spis=spis,
                        photos=photo_stack(items, "Zdjęcia realizacji"))
    return page(f'{c["h1"]} | CarportActive', f'{c["lead"]} Realizacja CarportActive, miejscowość {c["town"]}.', url, body,
                og_image=f'/img/realizacje/{imgs[0]}.jpg', ld=ld)

LEAD = ("Montujemy wiaty na terenie całego Mazowsza, ze szczególnym uwzględnieniem podwarszawskich miejscowości i okolic stolicy. "
        "Dalsze wyjazdy w Polskę realizujemy po indywidualnym uzgodnieniu. Realizujemy montaże wszędzie tam, gdzie potrzebne są solidne wiaty.")

def mazowsze_map(case_idx):
    """Schemat Mazowsza w stylu rysunku: granice województw linią przerywaną, Mazowsze "podniesione" nad arkusz (cień),
       rzeki, miasta orientacyjne, okręgi 20/40 km od bazy, miejscowości z obszaru działania (linki do /okolice/...)
       i realizacje (linki; najechanie pokazuje zdjęcie). W rogu mała Polska z zaznaczonym Mazowszem."""
    from make_okolice import TOWNS, CASE_POS, BASE, slug as town_slug
    import map_data as M
    KX, KY = 613.0, 1000.0
    W, H = M.W, M.H
    X = lambda lon: round((lon - M.LON0) * KX, 1)
    Y = lambda lat: round((M.LAT1 - lat) * KY, 1)
    LIFT = "translate(-16 -20)"
    o = [f'<svg class="map" viewBox="0 0 {W} {H}" style="aspect-ratio:{W}/{H}" role="img" aria-label="Schemat województwa mazowieckiego: miejscowości, w których montujemy wiaty, i nasze realizacje">']
    o.append('<defs><filter id="m-shadow" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="16"/></filter>'
             f'<clipPath id="m-clip"><path d="{M.MAZ}"/></clipPath></defs>')
    o.append(f'<rect class="m-frame" x="2" y="2" width="{W - 4}" height="{H - 4}"/>')
    # siatka co 0,5°
    lon = 19.5
    while lon < 23.3:
        o.append(f'<path class="m-grid" d="M{X(lon)} 0V{H}"/><text class="m-tick" x="{X(lon) + 12}" y="{H - 22}">{str(lon).replace(".", ",")}°E</text>')
        lon += 0.5
    lat = 51.0
    while lat < 53.6:
        o.append(f'<path class="m-grid" d="M0 {Y(lat)}H{W}"/><text class="m-tick" x="18" y="{Y(lat) - 14}">{str(lat).replace(".", ",")}°N</text>')
        lat += 0.5
    # sąsiednie województwa
    o.append('<g class="m-woj">' + "".join(f'<path d="{p}"/>' for p in M.NEIGH) + '</g>')
    # cień i podniesione Mazowsze
    o.append(f'<path class="m-shadow" d="{M.MAZ}" filter="url(#m-shadow)" transform="translate(10 14)"/>')
    o.append(f'<g transform="{LIFT}"><path class="m-maz" d="{M.MAZ}"/>')
    # rzeki (schematycznie), przycięte do Mazowsza
    rivers = [("Wisła", [(51.42, 21.97), (51.56, 21.86), (51.69, 21.56), (51.80, 21.28), (51.93, 21.23), (51.98, 21.21), (52.05, 21.17), (52.10, 21.13),
                         (52.17, 21.07), (52.23, 21.045), (52.29, 20.99), (52.33, 20.95), (52.37, 20.92), (52.40, 20.86), (52.42, 20.77), (52.44, 20.70),
                         (52.43, 20.60), (52.39, 20.45), (52.39, 20.20), (52.47, 19.95), (52.55, 19.70), (52.60, 19.45), (52.65, 19.07)], (51.62, 21.70)),
              ("Narew", [(53.08, 21.57), (52.88, 21.40), (52.75, 21.15), (52.70, 21.08), (52.58, 21.05), (52.51, 21.06), (52.47, 20.98), (52.44, 20.86),
                         (52.43, 20.76), (52.44, 20.70)], (52.86, 21.42)),
              ("Bug", [(52.62, 22.70), (52.70, 21.86), (52.59, 21.46), (52.53, 21.20), (52.51, 21.10)], (52.66, 22.05)),
              ("Pilica", [(51.55, 20.05), (51.63, 20.58), (51.70, 20.90), (51.78, 21.19), (51.82, 21.26)], (51.60, 20.35))]
    o.append('<g clip-path="url(#m-clip)">')
    for nm, pts, _ in rivers:
        o.append('<path class="m-river" d="M' + " L".join(f"{X(b)} {Y(a)}" for a, b in pts) + '"/>')
    o.append('</g>')
    for nm, _, (a, b) in rivers:
        o.append(f'<text class="m-river-t" x="{X(b)}" y="{Y(a)}">{nm}</text>')
    # miasta orientacyjne
    for nm, a, b in (("Radom", 51.4027, 21.1471), ("Płock", 52.5463, 19.7065), ("Siedlce", 52.1676, 22.2902),
                     ("Ostrołęka", 53.0786, 21.5752), ("Ciechanów", 52.8813, 20.6198)):
        x, y = X(b), Y(a)
        o.append(f'<g class="m-ref"><rect x="{x - 9}" y="{y - 9}" width="18" height="18"/><text x="{x + 24}" y="{y + 16}">{nm}</text></g>')
    # okręgi od bazy
    bx, by = X(BASE[2]), Y(BASE[1])
    for r_km in (20, 40):
        r = round(r_km * KY / 111.2, 1)
        o.append(f'<circle class="m-ring" cx="{bx}" cy="{by}" r="{r}"/>')
    r40 = round(40 * KY / 111.2, 1)
    o.append(f'<text class="m-ring-t" x="{round(bx - r40 * 0.71 - 10, 1)}" y="{round(by + r40 * 0.71 + 40, 1)}" text-anchor="end">R 40 km</text>')
    # miejscowości z obszaru działania
    for n, la, lo in TOWNS:
        if n == "Pruszków":
            continue
        x, y = X(lo), Y(la)
        o.append(f'<a class="m-town" href="/okolice/{town_slug(n)}/"><title>Wiaty garażowe - {e(n)}</title>'
                 f'<circle cx="{x}" cy="{y}" r="13"/><text x="{x + 24}" y="{y - 22}">{e(n)}</text></a>')
    # baza
    o.append(f'<a class="m-base" href="/okolice/pruszkow/"><title>Baza - Pruszków</title><rect x="{bx - 16}" y="{by - 16}" width="32" height="32"/>'
             f'<text x="{bx - 30}" y="{by - 34}" text-anchor="end">Baza - Pruszków</text></a>')
    # realizacje (podpisy rozsunięte ręcznie, żeby się nie nakładały)
    LBL = {"wiata-warszawa": (34, -40, "start"), "wiata-serock": (44, 18, "start"), "wiata-konstancin-jeziorna": (44, -16, "start"),
           "wiata-otwock-maly": (44, 58, "start"), "wiata-piskorka": (0, 86, "middle"), "wiata-chrzanow-maly": (-40, 2, "end"),
           "wiata-zyrardow": (-30, 72, "end"), "garaz-warszawa-falenica": (40, -34, "start")}
    seen = set()
    for c in CASES:
        # kilka realizacji w jednej miejscowości - na mapie jeden punkt (pierwsza z nich), reszta w spisie
        la, lo = CASE_POS[c["slug"]]
        if (la, lo) in seen:
            continue
        seen.add((la, lo))
        x, y = X(lo), Y(la)
        dx, dy, an = LBL.get(c["slug"], (40, 16, "start"))
        o.append(f'<a class="m-case" href="/realizacje/{c["slug"]}/" data-i="{case_idx[c["slug"]]}"><title>{e(c["h1"])}</title>'
                 f'<circle class="m-halo" cx="{x}" cy="{y}" r="38"/><circle cx="{x}" cy="{y}" r="22"/>'
                 f'<text x="{x + dx}" y="{y + dy}" text-anchor="{an}">{e(c.get("map_label", c["town"]))}</text></a>')
    o.append('</g>')
    # legenda (lewy górny róg)
    lx, ly = 40, 40
    o.append(f'<g class="m-legend"><rect x="{lx}" y="{ly}" width="660" height="290"/>'
             f'<circle class="m-leg-case" cx="{lx + 50}" cy="{ly + 60}" r="20"/><text x="{lx + 100}" y="{ly + 76}">nasze realizacje</text>'
             f'<circle class="m-leg-town" cx="{lx + 50}" cy="{ly + 128}" r="13"/><text x="{lx + 100}" y="{ly + 144}">obszar działania</text>'
             f'<rect class="m-leg-base" x="{lx + 34}" y="{ly + 180}" width="32" height="32"/><text x="{lx + 100}" y="{ly + 210}">baza</text>'
             f'<path class="m-leg-woj" d="M{lx + 24} {ly + 256}H{lx + 76}"/><text x="{lx + 100}" y="{ly + 268}">granica województwa</text></g>')
    # mała Polska (lewy dolny róg)
    x0, y0, x1, y1 = M.PL_BOX
    s = 640 / (x1 - x0)
    iw, ih = round((x1 - x0) * s), round((y1 - y0) * s)
    ix, iy = 40, H - ih - 120
    o.append(f'<g class="m-inset"><rect x="{ix - 20}" y="{iy - 20}" width="{iw + 40}" height="{ih + 90}"/>'
             f'<g transform="translate({ix - x0 * s:.1f} {iy - y0 * s:.1f}) scale({s:.4f})">'
             + "".join(f'<path class="m-pl" d="{p}"/>' for p in M.PL) + f'<path class="m-pl-maz" d="{M.PL_MAZ}"/></g>'
             f'<text x="{ix + iw / 2:.0f}" y="{iy + ih + 52}" text-anchor="middle">Polska</text></g>')
    # podziałka i północ (prawy dolny / górny róg)
    s50 = round(50 * KY / 111.2, 1)
    sx, sy = round(W - s50 - 80, 1), H - 90
    o.append(f'<g class="m-scale"><path d="M{sx} {sy}H{round(sx + s50, 1)}M{sx} {sy - 16}V{sy + 16}M{round(sx + s50, 1)} {sy - 16}V{sy + 16}M{round(sx + s50 / 2, 1)} {sy - 9}V{sy + 9}"/>'
             f'<text x="{round(sx + s50 / 2, 1)}" y="{sy - 30}" text-anchor="middle">50 km</text></g>')
    nx, ny = W - 130, 120
    o.append(f'<g class="m-north"><path d="M{nx} {ny + 110}L{nx} {ny}M{nx - 26} {ny + 50}L{nx} {ny}L{nx + 26} {ny + 50}"/><text x="{nx}" y="{ny + 170}" text-anchor="middle">N</text></g>')
    o.append('</svg>')
    return "".join(o)

def index_page():
    url = SITE + "/realizacje/"
    case_idx = {}
    items = []
    for i, (f, cap, sl) in enumerate(ALL):
        if sl and sl not in case_idx:
            case_idx[sl] = i
        items.append((f"/img/realizacje/{f}.jpg", cap, cap, f"/realizacje/{sl}/" if sl else None))
    spis = spis_list("Spis realizacji", [(f"/realizacje/{c['slug']}/", c.get("spis", c["town"]), f"R{n}", case_idx[c["slug"]]) for n, c in enumerate(CASES, 1)])
    st = stamp(page_code("/realizacje/"), "Nasze realizacje", kicker="Realizacje i obszar działania", material="Wiaty u klientów, Warszawa i Mazowsze")
    text = f'<p class="page-title" aria-hidden="true">Nasze realizacje</p><p class="page-lead">{e(LEAD)}</p>'
    drawing = f'<div class="map-box">{mazowsze_map(case_idx)}<p class="map-more"><a href="/okolice/">Lista miejscowości, do których dojeżdżamy &#8594;</a></p></div>'
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "CarportActive", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Realizacje", "item": url}]}
    body = sheet_layout("realizacje", page_code("/realizacje/"), st, contact_doc(), "/realizacje/", text=text, spis=spis,
                        photos=photo_stack(items, "Zdjęcia realizacji"), drawing=drawing, draw_w="54%", draw_ar=0.93)
    return page("Realizacje - stalowe wiaty garażowe i przęsła żaluzjowe | CarportActive",
                "Zdjęcia wiat CarportActive u klientów: Warszawa, Serock, Konstancin-Jeziorna, Otwock Mały, Żyrardów i okolice. Montujemy na całym Mazowszu, dalsze wyjazdy po uzgodnieniu.",
                url, body, og_image="/img/realizacje/r01-wiata-przesla-orzech.jpg", ld=ld)

if __name__ == "__main__":
    os.makedirs("static/realizacje", exist_ok=True)
    open("static/realizacje/index.html", "w", encoding="utf-8").write(index_page())
    for c in CASES:
        d = f"static/realizacje/{c['slug']}"; os.makedirs(d, exist_ok=True)
        open(f"{d}/index.html", "w", encoding="utf-8").write(case_page(c))
    print("ok", len(CASES))
