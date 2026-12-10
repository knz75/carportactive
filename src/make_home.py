import os, sys
from layout import *

MODS = [
 ("sportowy", "sport.jpg", "Moduł sportowy", "Drabinka szwedzka, drążek i poręcze na słupach wiaty. Zadaszone miejsce do treningu przy domu."),
 ("panel-narzedziowy", "diy.jpg", "Panel narzędziowy", "Panel perforowany na bocznej ścianie. Łopaty, klucze i przedłużacze na hakach pod dachem."),
 ("ogrod-wertykalny", "garden.jpg", "Ogród wertykalny", "Zioła, kwiaty albo pnącza na bocznym panelu. Zielona ściana zamiast gołej stali."),
 ("plac-zabaw", "kids.jpg", "Plac zabaw", "Ścianka wspinaczkowa, siatka i liny pod dachem. Dzieci bawią się także w deszczu."),
 ("przechowalnia-rowerow", "rower.jpg", "Przechowalnia rowerów", "Wieszaki i stojaki na rowery, hulajnogi i box dachowy. Garaż zostaje wolny."),
 ("solar-box", "solar.jpg", "Solar Box (PV)", "Wzmocniona wiata pod 6-12 paneli PV i gotowość pod Wallbox."),
 ("przeslo-zaluzjowe", "realizacje/r03-wiata-przesla-ciemny-orzech.jpg", "Przęsło żaluzjowe", "Boczna osłona od sąsiada, ulicy i wiatru. Orzech, ciemny orzech albo antracyt."),
 ("zamknieta-wiata", "realizacje/z03-wiata-zamknieta-z-brama-segmentowa.jpg", "Zamknięta wiata", "Ściany i brama zamiast blaszaka. Także wersja przelotowa z bramą z dwóch stron."),
]

WORKS = [
 ("r01-wiata-przesla-orzech", "Wiata dwustanowiskowa z przęsłami w kolorze orzech", None),
 ("r04-wiata-przy-garazu", "Wiata dobudowana do garażu - Otwock Mały", "wiata-otwock-maly"),
 ("r06-wiata-wielostanowiskowa", "Wiata wielostanowiskowa dla karetek - Warszawa", "wiata-warszawa"),
 ("r03-wiata-przesla-ciemny-orzech", "Wiata z przęsłami ciemny orzech - Serock", "wiata-serock"),
 ("r11-wiata-przeszklona", "Przeszklona wiata garażowa - Konstancin-Jeziorna", "wiata-konstancin-jeziorna"),
 ("r14-zadaszenie-tarasu", "Zadaszenie tarasu w kolorze dopasowanym do domu", None),
]

FAQ = [
 ("Czy na wiatę garażową potrzebne jest pozwolenie na budowę?",
  "Zazwyczaj nie. Wiaty o powierzchni zabudowy do 50 m² na działce z budynkiem mieszkalnym nie wymagają pozwolenia na budowę ani zgłoszenia (limit: 2 wiaty na każde 1000 m² działki). Wszystkie nasze modele bazowe - 18, 24 i 36 m² - mieszczą się w tym limicie. Miejscowy plan zagospodarowania może nakładać dodatkowe warunki, dlatego zasady zawsze potwierdź w urzędzie gminy lub starostwie."),
 ("Czy mogę zamówić samą wiatę, a moduły dokupić w przyszłości?",
  "Tak. Każda wiata CarportActive ma zunifikowane otwory montażowe i zapas wytrzymałości konstrukcyjnej. Możesz zamontować samo zadaszenie dziś, a moduł sportowy, ściankę dla dzieci czy panel narzędziowy dokręcić w kolejnym sezonie."),
 ("Jak wygląda przygotowanie podłoża i montaż?",
  "Wiatę montujemy na stopach fundamentowych (punktowych) albo na istniejącej płycie betonowej lub kostce z odpowiednim podbudowaniem. Czas montażu wiaty zależy od jej wielkości i złożoności, ustalamy go indywidualnie."),
]

# Wyposażenie wiaty: pola wyboru obok rysunku (zwykły HTML - tekst czytają wyszukiwarki)
# pole obok rysunku: rozmiary bazowe (zawsze widoczne) i trzy rozwijane działy.
# Wyposażenie rysuje się na rysunku (pola wyboru). Moduły i zadaszenia to na razie tylko odnośniki "?" do ich stron
# (modułów nie ma czego rysować; zadaszenia - później osobny rysunek zamiast wiaty).
from make_zadaszenia import TYPES as ZAD_TYPES
CFG_MODS = [("sportowy", "Moduł sportowy"), ("panel-narzedziowy", "Panel narzędziowy"), ("ogrod-wertykalny", "Ogród wertykalny"),
            ("plac-zabaw", "Plac zabaw"), ("przechowalnia-rowerow", "Przechowalnia rowerów"), ("solar-box", "Solar Box (PV)")]
_q = lambda href, n: f'<a class="cfg-q" href="{href}" target="_blank" rel="noopener" title="{n} - opis" aria-label="{n} - opis">?</a>'
_li = lambda href, n: f'          <p class="cfg-li"><span>{n}</span>{_q(href, n)}</p>'
CFG = '''        <aside class="cfg" aria-label="Wyposażenie wiaty">
          <p class="cfg-title cfg-pt">Rozmiary bazowe</p>
          <div class="cfg-pre"><button type="button" data-pre="3000x6000">3 × 6 m<small>16 500 zł</small></button><button type="button" data-pre="4000x6000">4 × 6 m<small>17 605 zł</small></button><button type="button" data-pre="6000x6000">6 × 6 m<small>21 949 zł</small></button></div>
          <details class="cfg-sec" open><summary class="cfg-title">Wyposażenie</summary><div class="cfg-body">
          <label><input type="checkbox" data-opt="walls"><span>Ściany ''' + _q("/moduly/przeslo-zaluzjowe/", "Przęsło żaluzjowe") + '''</span><small>przęsła żaluzjowe, kliknij + na rysunku</small></label>
          <label><input type="checkbox" data-opt="gut" checked><span>Rynna i rura spustowa</span></label>
          <label><input type="checkbox" data-opt="shed"><span>Pomieszczenie gospodarcze</span><small>z tyłu wiaty</small></label>
          <label><input type="checkbox" data-opt="garage"><span>Garaż ''' + _q("/moduly/zamknieta-wiata/", "Zamknięta wiata") + '''</span><small>ściany z 3 stron, bramy z przodu</small></label>
          </div></details>
          <details class="cfg-sec"><summary class="cfg-title">Moduły <small>wyceniamy osobno</small></summary><div class="cfg-body">
''' + "\n".join(_li(f"/moduly/{s}/", n) for s, n in CFG_MODS) + '''
          </div></details>
          <details class="cfg-sec"><summary class="cfg-title">Zadaszenia <small>aluminiowe</small></summary><div class="cfg-body">
''' + "\n".join(_li(f"/zadaszenia/{t['slug']}/", t["short"]) for t in ZAD_TYPES) + '''
          </div></details>
          <a class="cfg-open" href="/konfigurator/" target="_blank" rel="noopener">Otwórz w osobnym oknie &#8599;</a>
          <a class="cfg-plot" href="/wiata-na-dzialce/" target="_blank" rel="noopener">Postaw na swojej działce &#8599;</a>
        </aside>'''

VIEWS = '''        <figure class="view">
          <svg id="view-a" role="img" aria-label="Widok z przodu (główny) wiaty"></svg>
        </figure>
        <figure class="view">
          <svg id="view-b" role="img" aria-label="Widok z lewej wiaty"></svg>
        </figure>
        <figure class="view">
          <svg id="view-c" role="img" aria-label="Widok z góry wiaty"></svg>
        </figure>
        <figure class="view view-iso">
          <svg id="view-d" role="img" aria-label="Widok poglądowy wiaty"></svg>
          <span class="iso-hint">przeciągnij - obrót, kółko - zoom</span>
        </figure>'''

# specyfikacja z cenami: dokument na głównej i treść strony /wiaty/ (jeden tekst w dwóch miejscach)
SPEC_INNER = '''<p class="doc-lead">Trzy sprawdzone rozmiary bazowe, wysokość 2,7 m, słupy z profilu 100 x 100 x 2 mm. Każdy wymiar możemy też zrobić indywidualnie.</p>
    <div class="table-scroll">
    <table class="spec-table">
      <thead><tr><th class="poz">Poz.</th><th>Wymiar</th><th>Wariant</th><th>Dla kogo</th><th class="num">Cena brutto*</th></tr></thead>
      <tbody>
        <tr><td class="poz">1</td><td class="dim">3 × 6 m</td><td>Jednostanowiskowa<br><small>18 m²</small></td><td class="desc">Jeden samochód osobowy, wąskie podjazdy i mniejsze działki.</td><td class="num">16 500 zł</td></tr>
        <tr><td class="poz">2</td><td class="dim">4 × 6 m</td><td>Jednostanowiskowa szeroka<br><small>24 m²</small></td><td class="desc">Duży SUV i miejsce z boku na moduł sportowy, rowery albo warsztat.</td><td class="num">17 605 zł</td></tr>
        <tr><td class="poz">3</td><td class="dim">6 × 6 m</td><td>Dwustanowiskowa<br><small>36 m²</small></td><td class="desc">Dwa samochody i duża połać pod Solar Box, do 12 paneli PV.</td><td class="num">21 949 zł</td></tr>
        <tr class="spec-group"><td colspan="5">Prace i dodatki</td></tr>
        <tr><td class="poz">4</td><td colspan="2" class="item">Fundamenty i montaż</td><td class="desc">Stopy fundamentowe poniżej strefy przemarzania i montaż konstrukcji. Dwa przyjazdy ekipy.</td><td class="num">od ok. 4 000 zł*</td></tr>
        <tr><td class="poz">5</td><td colspan="2" class="item">Wywóz ziemi i gruzu</td><td class="desc">Ziemia z wykopów pod słupy i gruz po pracach.</td><td class="num">do uzgodnienia*</td></tr>
        <tr><td class="poz">6</td><td colspan="2" class="item">Elektryka i oświetlenie</td><td class="desc">Prąd i oświetlenie pod wiatą.</td><td class="num">do uzgodnienia*</td></tr>
        <tr><td class="poz">7</td><td colspan="2" class="item">Wymiar niestandardowy</td><td class="desc">Inny wymiar, kształt albo układ słupów.</td><td class="num">do uzgodnienia*</td></tr>
        <tr><td class="poz">8</td><td colspan="2" class="item">Pomiar na miejscu</td><td class="desc">Przyjazd, pomiar i sprawdzenie podłoża. Zwracamy przy zakupie wiaty u nas.</td><td class="num">300 zł*</td></tr>
      </tbody>
    </table>
    </div>
    <p class="footnote">*Ceny poz. 1-3 to ceny bazowe konstrukcji, bez fundamentów i montażu. Żadna cena nie jest ostateczna. Pozycje „do uzgodnienia” wyceniamy po pomiarze. To projekty policzone przez inżyniera - każdy inny wymiar i układ liczymy indywidualnie po pomiarze na miejscu. Jak liczymy fundamenty i montaż, opisujemy na stronie <a href="/montaz/">Montaż wiat</a>.</p>
    <p class="footnote">Wiaty do 50 m² na działce z domem nie wymagają pozwolenia ani zgłoszenia. Zasady zależą od lokalizacji i MPZP - zweryfikuj je w urzędzie gminy lub starostwie.</p>'''

def build_app():
    """Konfigurator w osobnym oknie: ten sam rysunek i wyposażenie, bez arkusza. Konfiguracja przychodzi w adresie (#w=...)."""
    # zamiast linku "osobne okno" - podsumowanie wiaty (to samo, co w wycenie) i przycisk wyceny z tą wiatą
    cfg = CFG.replace('<a class="cfg-open" href="/konfigurator/" target="_blank" rel="noopener">Otwórz w osobnym oknie &#8599;</a>',
                      '<table class="cfg-spec"><tbody data-k="spec"></tbody></table><a class="cfg-open app-quote" href="/#wycena">Wyślij do wyceny &#8594;</a>')
    body = f'''<header class="app-bar">
  <a class="island-logo" href="/"><img class="island-icon" src="/favicon.svg" alt="" width="26" height="26">Carport<span>Active</span></a>
  <span class="app-name">Konfigurator wiaty</span>
  <nav class="app-links"><a class="cfg-plot" href="/wiata-na-dzialce/" target="_blank" rel="noopener">Na działce</a><a class="app-quote" href="/#wycena">Wycena tej wiaty</a><a class="app-back" href="/">Wróć do arkusza</a></nav>
</header>
<main class="app-sheet">
  <h1 class="visually-hidden">Konfigurator wiaty CarportActive</h1>
  <div class="fg fg-cfg" id="rysunek" data-app="1" data-w="6000" data-l="6000" data-h="2700">
{cfg}
{VIEWS}
  </div>
</main>
<script src="{ver("/js/arkusz.js")}" defer></script>'''
    return page("Konfigurator wiaty | CarportActive", "Konfigurator stalowej wiaty CarportActive: wymiary, ściany, rynna, pomieszczenie gospodarcze i garaż.",
                SITE + "/konfigurator/", body, robots="noindex, follow").replace("<body>", '<body class="app">', 1)

def build_plot():
    """Wiata na działce (plan sytuacyjny): ortofotomapa Geoportal (GUGiK) i wiata w prawdziwej skali, widok z góry,
       na tym samym arkuszu co reszta strony (ramka, zakładki, tabliczka). Bez podawania adresu."""
    panel = '''        <aside class="cfg plot-panel" aria-label="Wiata na działce - ustawienia">
          <p class="cfg-title">Plan sytuacyjny</p>
          <div class="pp-sec pp-noprint">
            <form id="pfind" class="plot-find" role="search"><input id="pq" type="search" placeholder="Miejscowość, ulica (opcjonalnie)" autocomplete="off" aria-label="Miejscowość albo adres"><button type="submit">Szukaj</button></form>
            <ul id="pres" class="plot-res"></ul>
            <button type="button" id="pgps" class="pp-btn pp-ghost">Moja lokalizacja (GPS)</button>
            <label class="pp-check"><input type="checkbox" id="padrbox" checked> Ulice i numery domów</label>
          </div>
          <div class="pp-sec pp-noprint"><button type="button" id="pput" class="pp-btn">Postaw wiatę na środku mapy</button></div>
          <div class="pp-sec pp-grid">
            <label>Szerokość, m <input type="number" id="pwid" step="0.1" min="3" max="20"></label>
            <label>Długość, m <input type="number" id="plen" step="0.1" min="3" max="20"></label>
            <label>Obrót, ° <input type="number" id="pa" step="1"></label>
            <div class="pp-row"><button type="button" data-r="-90" aria-label="Obróć o 90° w lewo">&#8630;90°</button><button type="button" data-r="-5" aria-label="Obróć o 5° w lewo">&#8630;5°</button><button type="button" data-r="5" aria-label="Obróć o 5° w prawo">5°&#8631;</button><button type="button" data-r="90" aria-label="Obróć o 90° w prawo">90°&#8631;</button></div>
            <label>Krycie dachu <input type="range" id="pop" min="0.2" max="1" step="0.05" value="0.85"></label>
          </div>
          <div class="pp-sec pp-info"><span>Powierzchnia: <b id="i-area">-</b></span><span>Słupy 100 × 100: <b id="i-posts">-</b></span></div>
        </aside>'''
    view = '''        <figure class="view plot-view">
          <div class="plot-map" id="pmap">
            <div id="ptiles" aria-hidden="true"></div><img id="pstr" class="plot-ov" alt="" draggable="false"><img id="padr" class="plot-ov" alt="" draggable="false">
            <svg id="psvg" aria-hidden="true"><g id="pfound" class="pw-found" style="display:none"><path d="M0 0L-9 -16A11 11 0 1 1 9 -16Z"/><circle cx="0" cy="-22" r="4"/></g><g id="pw"></g><text id="plab" class="pw-lab" text-anchor="middle"></text>
              <circle id="prot" class="pw-rot" r="9" style="display:none"><title>obróć</title></circle></svg>
            <div class="plot-zoom"><button type="button" id="pzin" aria-label="Przybliż">+</button><button type="button" id="pzout" aria-label="Oddal">&#8722;</button></div>
            <div class="plot-scale"><span id="pscale-bar"></span><b id="pscale-txt"></b></div>
            <div class="plot-north" aria-hidden="true">N</div>
            <p class="plot-attr">Ortofotomapa, ulice i adresy &copy; <a href="https://www.geoportal.gov.pl/" target="_blank" rel="noopener">GUGiK, geoportal.gov.pl</a></p>
          </div>
        </figure>'''
    field = f'''      <div class="fg fg-plot" id="plotfg">
{panel}
{view}
      </div>
      <div class="fg-foot">
        <div class="notes">
          <h2>Uwagi</h2>
          <p class="opis">Postaw wiatę CarportActive w prawdziwej skali na zdjęciu lotniczym swojej działki. Adresu nie trzeba podawać - przybliż mapę do swojego domu.</p>
          <ol>
            <li>Przeciągnij mapę, kółkiem przybliż. Wiatę przeciągnij, obróć zielonym uchwytem albo kółkiem nad dachem.</li>
            <li>Przerywana zielona linia - wjazd, biały pas - rynna z tyłu. Słupy rozstawione jak w naszych wiatach.</li>
            <li>Zdjęcie lotnicze może być sprzed kilku lat. Dokładne miejsce i wymiary potwierdzamy po pomiarze.</li>
          </ol>
        </div>
        {stamp("CA-01-PZT", "Wiata na działce", kicker="Plan sytuacyjny - zdjęcie lotnicze",
               extra=[("Wymiary", "6,0 × 6,0 m", "plot-dims"), ("Obrót", "0°", "plot-rot"), ("Słupy", "-", "plot-posts"), ("Zdjęcie", "GUGiK", "")],
               material="Ortofotomapa GUGiK, wiata w prawdziwej skali",
               big_label="Powierzchnia wiaty", big_value='<span data-k="plot-area">-</span>')}
      </div>'''
    body = desk(field, active="konfigurator", docs=contact_doc(), code="CA-01-PZT") + '\n<script src="' + ver("/js/dzialka.js") + '" defer></script>'
    return page("Wiata na działce - zobacz wiatę w skali na zdjęciu lotniczym | CarportActive",
                "Postaw wiatę CarportActive w prawdziwej skali na zdjęciu lotniczym swojej działki (Geoportal). Bez podawania adresu.",
                SITE + "/wiata-na-dzialce/", body, robots="noindex, follow")

def build_ai():
    """Wizualizacja AI na arkuszu (ten sam serwis i zapytanie api/generate co dotychczas; strona dla viaty.pl bez zmian).
       Po lewej kroki 1-4 jak tabela na rysunku, po prawej zdjęcie z siatką jako główny widok."""
    bp = '''<template id="bp"><g fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="square">
      <path class="d" pathLength="1" d="M14 170H306"/>
      <path class="d d2" pathLength="1" d="M58 170V64M64 170V64M157 170V68M163 170V68M256 170V72M262 170V72"/>
      <path class="d d3" pathLength="1" d="M44 56L276 66L276 74L44 64Z"/>
      <path class="d d3" pathLength="1" d="M44 52L52 50L60 53L68 51L76 54L84 52L92 55L100 53L108 56L116 54L124 57L132 55L140 58L148 56L156 59L164 57L172 60L180 58L188 61L196 59L204 62L212 60L220 63L228 61L236 64L244 62L252 65L260 63L268 66L276 64"/>
      <path class="d d4" pathLength="1" stroke-width="1" d="M58 188H262M58 183V193M262 183V193M26 170V60M21 170H31M21 60H31"/>
    </g>
    <text x="160" y="184" fill="currentColor" font-size="12" font-style="italic" text-anchor="middle">6000</text>
    <text x="20" y="118" fill="currentColor" font-size="12" font-style="italic" text-anchor="middle" transform="rotate(-90 20 118)">2700</text></template>'''
    panel = '''        <aside class="cfg ai-panel" aria-label="Wizualizacja AI - kroki">
          <div id="form">
            <p class="cfg-title">Wizualizacja AI - 4 kroki</p>
            <section class="ai-step" id="s1side">
              <h2><i>1</i>Zdjęcie miejsca</h2>
              <p class="hint" id="s1hint">Zacznij od zdjęcia - przycisk na środku arkusza.</p>
              <label class="ai-repick" for="file" id="repick" hidden>Zmień zdjęcie</label>
            </section>
            <section id="s2" class="ai-step off">
              <h2><i>2</i>Gdzie ma stać wiata?</h2>
              <p class="hint">Dotknij kratek na zdjęciu w miejscu, gdzie mają stać słupy wiaty.</p>
              <div class="ai-row"><span class="count" id="count">Nie zaznaczono miejsca</span><button type="button" class="linkbtn" id="clear">Wyczyść</button></div>
            </section>
            <section id="s3" class="ai-step off">
              <h2><i>3</i>Model wiaty</h2>
              <div class="models">
                <label class="model"><input type="radio" name="size" value="300x600"><span><b>Jednostanowiskowa</b> 3 × 6 m, wys. 2,7 m</span></label>
                <label class="model"><input type="radio" name="size" value="400x600"><span><b>Jednostanowiskowa szeroka</b> 4 × 6 m, wys. 2,7 m</span></label>
                <label class="model"><input type="radio" name="size" value="600x600"><span><b>Dwustanowiskowa</b> 6 × 6 m, wys. 2,7 m</span></label>
              </div>
              <label class="f" for="wish">Twoje życzenia (opcjonalnie)</label>
              <textarea id="wish" maxlength="120" rows="2" placeholder="np. bliżej garażu, z bocznymi ściankami"></textarea>
              <p class="small">Krótko, kilka słów. AI uwzględni je w 2 z 3 wariantów, a nasz specjalista zobaczy je w zgłoszeniu.</p>
            </section>
            <section id="s4" class="ai-step off">
              <h2><i>4</i>Twoje dane kontaktowe</h2>
              <label class="f" for="email">E-mail</label>
              <input type="email" id="email" autocomplete="email" inputmode="email" required>
              <label class="f" for="phone">Telefon (opcjonalnie - oddzwonimy)</label>
              <input type="tel" id="phone" autocomplete="tel" inputmode="tel">
              <label class="consent"><input type="checkbox" id="consent"><span>Zgadzam się na przetwarzanie moich danych i przesłanego zdjęcia w celu przygotowania wizualizacji i kontaktu w sprawie oferty.</span></label>
              <p class="ai-tries" id="tries"></p>
              <p class="err" id="err" role="alert"></p>
              <button type="button" class="pp-btn ai-go" id="go">Pokaż wizualizację</button>
            </section>
          </div>
          <div id="doneside" hidden>
            <p class="cfg-title">Gotowe</p>
            <div class="ai-step"><p class="ai-tries" id="tries2"></p><p class="hint"><b>Nie do końca tak?</b> Nasz specjalista przygotuje dokładny projekt i wycenę dla Twojego podwórka. Odezwiemy się na podany kontakt.</p>
              <button type="button" class="pp-btn pp-ghost" id="again">Spróbuj jeszcze raz</button></div>
          </div>
        </aside>'''
    view = '''        <figure class="view ai-view" id="aiview">
          <div class="ai-empty" id="empty">
            <section id="s1" class="ai-start">
              <h2><i>1</i>Zdjęcie miejsca</h2>
              <p>Zrób zdjęcie tak, żeby było widać miejsce pod wiatę i trochę otoczenia - dom, bramę, ogrodzenie.</p>
              <label class="ai-pick-big" for="file" id="pick">Zrób lub wybierz zdjęcie</label>
              <input type="file" id="file" accept="image/*" class="visually-hidden">
              <p class="ai-start-note">Potem zaznaczysz na zdjęciu miejsce na słupy, wybierzesz model i podasz e-mail. AI przygotuje 3 warianty.</p>
              <svg class="bp-empty" viewBox="0 0 320 200" aria-hidden="true"></svg>
            </section>
          </div>
          <div class="ai-stage" id="stage" hidden><img id="preview" alt="Twoje zdjęcie z siatką do zaznaczenia"><div class="grid" id="grid"></div></div>
          <div class="ai-wait" id="wait" hidden>
            <h2>Rysujemy Twoją wiatę</h2>
            <p>AI przygotowuje 3 warianty - to trwa zwykle 30-60 sekund. Nie zamykaj strony.</p>
            <svg class="bp-wait" viewBox="0 0 320 200" aria-hidden="true"></svg>
          </div>
          <div class="ai-done" id="done" hidden>
            <p class="note">Wysyłamy je też na Twój e-mail (jeśli nie widzisz wiadomości, zajrzyj do folderu Spam). Wizualizacje AI są poglądowe - dokładne miejsce, wymiary i układ dobierze nasz specjalista na miejscu.</p>
            <div class="results" id="results"></div>
          </div>
        </figure>'''
    field = f'''      <div class="fg fg-ai">
{panel}
{view}
      </div>
      <div class="fg-foot">
        <div class="notes">
          <h2>Uwagi</h2>
          <p class="opis">Wgraj zdjęcie, zaznacz miejsce i wybierz model. AI przygotuje 3 warianty wizualizacji wiaty na Twoim podwórku.</p>
          <ol>
            <li>Otrzymasz 3 poglądowe wizualizacje AI - to pomysł na start.</li>
            <li>Dokładne miejsce, wymiary i układ dobierze nasz specjalista na miejscu.</li>
          </ol>
        </div>
        {stamp("CA-01-AI", "Zobacz wiatę na swoim podwórku", kicker="Wizualizacja AI",
               material="Wiata na zdjęciu Twojego podjazdu, 3 warianty",
               big_label="Warianty", big_value="3")}
      </div>'''
    body = bp + "\n" + desk(field, active="konfigurator", docs=contact_doc(), code="CA-01-AI") + '\n<script src="' + ver("/js/ai.js") + '" defer></script>'
    return page("Wiata na Twoim podwórku - wizualizacja AI | CarportActive",
                "Wgraj zdjęcie podjazdu, zaznacz miejsce i wybierz model. AI przygotuje 3 warianty wizualizacji stalowej wiaty CarportActive.",
                SITE + "/ai/", body)

AREA_TOWNS = ["Warszawa", "Pruszków", "Piaseczno", "Raszyn", "Michałowice", "Grodzisk Mazowiecki",
              "Konstancin-Jeziorna", "Otwock", "Serock", "Żyrardów"]

def area_links():
    from make_okolice import slug as town_slug
    return ", ".join(f'<a href="/okolice/{town_slug(t)}/">{e(t)}</a>' for t in AREA_TOWNS)

def build(robots="index, follow", guides_html=""):
    AREA = area_links()
    # --- dokumenty nad arkuszem ---
    mods = "\n".join(f'''      <a href="/moduly/{s}/">
        <img src="/img/{img}" alt="Wiata CarportActive - {e(n.lower())}" width="800" height="600" loading="lazy" decoding="async">
        <span><h3>{e(n)}</h3><p>{e(d)}</p></span>
      </a>''' for s, img, n, d in MODS) + '''
      <a href="/dodatki/ca-stand/">
        <img src="/img/ca-stand/ca-stand-linia.jpg" alt="Metalowe stojaki na narzędzia ogrodowe CA-Stand" width="800" height="600" loading="lazy" decoding="async">
        <span><h3>Stojaki CA-Stand</h3><p>Łopata do śniegu, miotła i grabie w jednym miejscu. Stoją same, bez wiercenia w elewacji. Od 300 zł.</p></span>
      </a>'''
    doc_mod = doc("moduly", "Jedna wiata, wiele zastosowań", f'''<p class="doc-lead">Każdy moduł mocujemy do słupów tej samej wiaty. Możesz zacząć od samego zadaszenia i dołożyć moduł w kolejnym sezonie.</p>
    <div class="doc-mods">
{mods}
    </div>''', "Moduły i dodatki")

    doc_spec = doc("wymiary", "Wymiary i ceny", SPEC_INNER, "Specyfikacja")

    doc_kup = doc("jak-kupic", "Jak kupić", '''<p class="doc-lead">Od pierwszego kontaktu do rozpoczęcia prac - krok po kroku.</p>
    <ol class="steps steps-light">
      <li><div><strong>Kontakt</strong><span>Dzwonisz, piszesz albo wysyłasz formularz. Najlepiej dołącz zdjęcia miejsca i przybliżone wymiary.</span></div></li>
      <li><div><strong>Pomiar na miejscu - 300 zł</strong><span>Przyjeżdżamy, mierzymy i sprawdzamy podłoże. 300 zł zwracamy przy zakupie wiaty u nas.</span></div></li>
      <li><div><strong>Umowa</strong><span>Po pomiarze dostajesz wycenę całości. Jeśli pasuje, podpisujemy umowę z zakresem prac i terminem.</span></div></li>
      <li><div><strong>Płatność</strong><span>Według warunków zapisanych w umowie.</span></div></li>
      <li><div><strong>Rozpoczęcie prac</strong><span>Najpierw fundamenty, a gdy beton dojrzeje - montaż konstrukcji.</span></div></li>
    </ol>
    <p class="footnote">Jak wyglądają fundamenty i montaż, opisujemy na stronie <a href="/montaz/">Montaż wiat</a>.</p>
    <p class="footnote"><b>Obszar działania.</b> Montujemy na całym Mazowszu, najczęściej w okolicy: ''' + AREA + '''. <a href="/okolice/">Wszystkie miejscowości</a>.</p>''', "Jak kupić")

    faq = "\n".join(f'    <details class="faq-item"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in FAQ)
    doc_faq = doc("faq", "Pytania", f'''{faq}
    <!--PORADNIK-HOME:START-->{guides_html}<!--PORADNIK-HOME:END-->''', "Pytania i porady")

    doc_ai = doc("ai", "Zobacz wiatę na swoim podwórku", '''<p class="doc-lead">Nie musisz sobie wyobrażać, jak to będzie wyglądać. Wizualizator AI pokaże wiatę na zdjęciu Twojego podjazdu.</p>
    <ol class="steps">
      <li><div><strong>Zrób zdjęcie podjazdu</strong><span>Wystarczy zwykłe zdjęcie z telefonu.</span></div></li>
      <li><div><strong>Zaznacz miejsce na wiatę</strong><span>Na siatce pokazujesz, gdzie mają stanąć słupy.</span></div></li>
      <li><div><strong>Dostajesz 3 warianty</strong><span>Porównujesz je i wysyłasz nam ten, który pasuje.</span></div></li>
    </ol>
    <p style="margin-top:22px"><a class="btn btn-green" href="/ai/">Wgraj zdjęcie podjazdu</a></p>''', "Wizualizacja AI")

    # wycena wiaty z rysunku: specyfikację wypełnia skrypt rysunku; do zapytania dołączamy specyfikację i link do tego rysunku
    doc_quote = doc("wycena", "Wycena wiaty", f'''<p class="doc-lead">Wyślij nam wiatę, którą narysowałeś na arkuszu. Odezwiemy się z wyceną w ciągu 24 godzin.</p>
    <div class="table-scroll">
    <table class="spec-table quote-table"><tbody data-k="spec"><tr><td>Wymiary</td><td>6000 × 6000 × 2700 mm</td></tr></tbody></table>
    </div>
    <p class="footnote"><a data-k="speclink" href="/konfigurator/" target="_blank" rel="noopener">Otwórz ten rysunek &#8599;</a> - link do rysunku dołączamy do zapytania.</p>
    {form([], placeholder="Miejscowość, termin, pytania", button="Wyślij do wyceny", fid="q", spec=True)}''', "Karta wyceny")

    # karteczka dla nowego gościa (pokazuje ją kulman.js tylko przy pierwszej wizycie); tekst jest w HTML
    welcome = f'''<aside class="welcome" id="witaj" hidden aria-labelledby="witaj-t">
  <div class="welcome-paper">{CLIP}
    <button type="button" class="welcome-x" aria-label="Zamknij">&#10005;</button>
    <h2 id="witaj-t">Jak korzystać z arkusza</h2>
    <p class="welcome-lead">Projektujemy i montujemy stalowe wiaty garażowe na wymiar.</p>
    <ul>
      <li><b>Zmień wymiary</b> - przeciągnij zielone znaczniki na rysunku albo kliknij liczbę. Cena przelicza się od razu.</li>
      <li><b>Przymierz</b> - postaw wiatę na mapie działki albo na zdjęciu podwórka (AI) - pieczęć u góry.</li>
      <li><b>Wyślij do wyceny</b> - jednym kliknięciem, razem z Twoim rysunkiem.</li>
    </ul>
    <p class="welcome-small">Zakładki u góry: oferta, realizacje, porady i kontakt.</p>
    <button type="button" class="welcome-go">Zaczynam &#8594;</button>
  </div>
</aside>'''
    docs = "\n".join([doc_quote, doc_spec, doc_kup, doc_faq, doc_ai, contact_doc(), welcome])

    # --- naklejki: realizacje ---
    rots = [-4, 3, -2, 5, -6, 2]
    works = [sticker(f"/img/realizacje/{f}.jpg", c, c, ("/realizacje/" + sl + "/") if sl else "/realizacje/", rots[i % len(rots)], lazy=i > 0)
             for i, (f, c, sl) in enumerate(WORKS)]

    # telefon: uproszczony arkusz - gotowe rozmiary, wymiary z przyciskami -/+, 3D, cena i wycena; rysunek techniczny po rozwinięciu
    dim_row = lambda k, t, d: (f'<label class="mob-dim"><span>{t}</span><button type="button" data-step="{k}:-{d}" aria-label="{t} mniej">&#8722;</button>'
                               f'<input type="number" inputmode="numeric" data-mdim="{k}" step="100"><button type="button" data-step="{k}:{d}" aria-label="{t} więcej">+</button><i>mm</i></label>')
    mob = f'''        <div class="mob mob-size" id="mob">
          <p class="mob-t">Rozmiar wiaty</p>
          <div class="mob-pre"><button type="button" data-pre="3000x6000">3 × 6 m<small>16 500 zł</small></button><button type="button" data-pre="4000x6000">4 × 6 m<small>17 605 zł</small></button><button type="button" data-pre="6000x6000">6 × 6 m<small>21 949 zł</small></button></div>
          {dim_row("w", "Szerokość", 500)}{dim_row("lmax", "Długość", 500)}{dim_row("h", "Wysokość", 100)}
        </div>
        <div class="mob mob-buy">
          <p class="mob-price">Cena konstrukcji*<b data-k="price">21 949 zł brutto</b><small>*Bez fundamentów i montażu.</small></p>
          <p class="permit" data-k="permit">Do 50 m² bez pozwolenia i zgłoszenia**</p>
          <a class="mob-go" href="#wycena">Wyślij do wyceny &#8594;</a>
          <a class="mob-mail" href="mailto:{EMAIL}">{EMAIL}</a>
        </div>
        <button type="button" class="mob-tech" aria-expanded="false">Pokaż rysunek techniczny &#8595;</button>'''
    field = f'''      <div class="fg fg-cfg" id="rysunek" data-w="6000" data-l="6000" data-h="2700">
{CFG}
{mob}
        <figure class="view">
          <svg id="view-a" role="img" aria-label="Widok z przodu (główny) wiaty: szerokość 6000 mm, wysokość 2700 mm"></svg>
        </figure>
        <figure class="view">
          <svg id="view-b" role="img" aria-label="Widok z lewej: długość 6000 mm, rozstaw słupów 3000 mm, dach ze spadkiem, rynna i rura spustowa"></svg>
        </figure>
        <figure class="view">
          <svg id="view-c" role="img" aria-label="Widok z góry wiaty z dwoma samochodami i rynną"></svg>
        </figure>
        <figure class="view view-iso">
          <svg id="view-d" role="img" aria-label="Widok poglądowy konstrukcji stalowej wiaty"></svg>
          <span class="iso-hint">przeciągnij - obrót, kółko - zoom</span>
        </figure>
      </div>
      <div class="fg-foot">
        <div class="notes">
          <h2>Uwagi</h2>
          <p class="opis">Wiata <span data-k="n-dims">6000 × 6000 × 2700 mm</span>, powierzchnia <span data-k="n-area">36,0 m²</span>. Stal S235, ocynk + proszek RAL 7016.</p>
          <ol>
            <li>Słupy 100 × 100 mm: <span data-k="n-posts">9 szt.</span>, 15-35 cm pod kostką. Boki co ok. 2,2 m, tył co ok. 3 m, przód do 6 m (wjazd).</li>
            <li>Dach: blacha T55, spadek 2°, poprzeczki: <span data-k="n-purlins">4 szt.</span><span data-k="n-longs"></span><span data-k="n-gut">, rynna i rura spustowa Ø90 za słupem</span>.</li>
            <li>Wyposażenie: <span data-k="n-equip">bez ścian</span>.</li>
            <li>Rysunek poglądowy - wymiary i cenę potwierdzamy po pomiarze.</li>
          </ol>
          <p class="price-note" data-k="pricenote">*Bez fundamentów i montażu.</p>
          <p class="permit" data-k="permit">Do 50 m² bez pozwolenia i zgłoszenia**</p>
          <p class="price-note">**Na działce z domem jednorodzinnym, limit 2 wiaty na każde 1000 m² działki. Zasady zależą też od MPZP - zweryfikuj je w urzędzie gminy lub starostwie.</p>
        </div>
        {stamp("CA-01-W6000×6000×2700", "Wiata, która robi więcej", kicker="Stalowe wiaty garażowe z modułami",
               extra=[("Masa wiaty", "ok. 640 kg", "mass"), ("Blacha T55", "ok. 200 kg", "sheet"), ("Ściany", "-", "walls"), ("Pow. wiaty", "36,0 m²", "area")],
               material="Stal S235, ocynk + malowanie proszkowe RAL 7016",
               big_label="Cena konstrukcji*", big_value='<span data-k="price">21 949 zł brutto</span>')}
      </div>'''

    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": SITE + "/#organization", "name": "CarportActive", "url": SITE + "/", "email": EMAIL,
         "description": "Producent stalowych wiat modułowych i carportów fotowoltaicznych ze stali konstrukcyjnej S235.", "areaServed": "PL"},
        {"@type": "Product", "name": "Modułowa Wiata Garażowa CarportActive S235",
         "description": "Stalowa wiata samochodowa (carport) ocynkowana ogniowo z możliwością rozbudowy o moduł fotowoltaiczny Solar Box, moduł sportowy, warsztat, ogród wertykalny i plac zabaw.",
         "brand": {"@type": "Brand", "name": "CarportActive"}, "material": "Stal konstrukcyjna S235 ocynkowana ogniowo",
         "image": [SITE + "/img/realizacje/r01-wiata-przesla-orzech.jpg"],
         "offers": {"@type": "AggregateOffer", "priceCurrency": "PLN", "lowPrice": "16500", "highPrice": "21949", "offerCount": "3",
                    "availability": "https://schema.org/MadeToOrder", "url": SITE + "/#wymiary"}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]}
    body = desk(field, active="konfigurator", home=True, docs=docs, code="CA-01-W6000×6000×2700",
                strip_items=[("#wycena", "Wycena wiaty"), ("/wiata-na-dzialce/", "Wiata na działce"), ("#wymiary", "Specyfikacja i ceny"), ("#jak-kupic", "Jak kupić"), ("#faq", "Pytania i porady"), ("#kontakt", "Kontakt"), ("#ai", "Wizualizacja AI")]) + \
        '\n<script src="' + ver("/js/arkusz.js") + '" defer></script>'
    return page("CarportActive - Nowoczesne Wiaty Garażowe i Modułowe Carporty Stalowe",
                "Stalowe wiaty garażowe S235 ocynkowane ogniowo. Modułowa konstrukcja: carport pod fotowoltaikę (Solar Box), moduł sportowy, warsztat, plac zabaw i ogród wertykalny. Sprawdź wizualizację AI!",
                SITE + "/", body, robots=robots, ld=ld, og_image="/img/realizacje/r01-wiata-przesla-orzech.jpg")

def build_wiaty():
    """Oferta -> Wiaty: zwykły arkusz jak u modułów - trzy rozmiary bazowe z cenami (ten sam tekst co specyfikacja na głównej),
       zdjęcia z realizacji, odnośniki do rysunku na głównej z wybranym rozmiarem."""
    url = SITE + "/wiaty/"
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "CarportActive", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Wiaty garażowe", "item": url}]}
    sizes = [("3000", "3 × 6 m - jednostanowiskowa"), ("4000", "4 × 6 m - jednostanowiskowa szeroka"), ("6000", "6 × 6 m - dwustanowiskowa")]
    cfg = lambda w: "/?cfg=" + f"w%3D{w}%26l%3D6000%26lr%3D6000%26h%3D2700%26o%3Dgut"
    spis = spis_list("Rozmiary bazowe", [(cfg(w), t, f"W{n}", None) for n, (w, t) in enumerate(sizes, 1)])
    imgs = [("r03-wiata-przesla-ciemny-orzech", "Wiata z przęsłami - Serock", "/realizacje/wiata-serock/"),
            ("r04-wiata-przy-garazu", "Wiata dobudowana do garażu - Otwock Mały", "/realizacje/wiata-otwock-maly/"),
            ("r05-wiata-z-oswietleniem", "Wiata na kampera przy garażu - Chrzanów Mały", "/realizacje/wiata-chrzanow-maly/"),
            ("r08-wiata-wzdluz-sciany", "Wiata wzdłuż ściany budynku - Żyrardów", "/realizacje/wiata-zyrardow/")]
    photos = photo_stack([(f"/img/realizacje/{f}.jpg", t, t, h) for f, t, h in imgs], "Zdjęcia z realizacji")
    code = page_code("/wiaty/")
    st = stamp(code, "Wiaty garażowe", kicker="Stalowe wiaty garażowe z modułami", material="Stal S235, ocynk + malowanie proszkowe RAL 7016",
               big_label="Cena konstrukcji*", big_value="od 16 500 zł brutto")
    # zwykły tekst zamiast tabeli (tabela specyfikacji zostaje jako dodatek do rysunku na głównej)
    size_txt = [
        ("3000", "3 × 6 m - jednostanowiskowa, 18 m²", "16 500 zł",
         "Na jeden samochód osobowy. Dobra na wąski podjazd i mniejszą działkę."),
        ("4000", "4 × 6 m - jednostanowiskowa szeroka, 24 m²", "17 605 zł",
         "Duży SUV i jeszcze miejsce z boku - na moduł sportowy, rowery albo mały warsztat."),
        ("6000", "6 × 6 m - dwustanowiskowa, 36 m²", "21 949 zł",
         "Dwa samochody pod jednym dachem i duża połać pod Solar Box, do 12 paneli PV."),
    ]
    sizes_html = "".join(
        f'<h3>{t}</h3><p>{d} Cena konstrukcji: <b>{pr} brutto*</b>. <a href="{cfg(w)}">Zobacz ten rozmiar na rysunku &#8594;</a></p>'
        for w, t, pr, d in size_txt)
    text = ('<p class="page-title" aria-hidden="true">Wiaty garażowe</p>'
            '<p class="page-lead">Stalowa wiata garażowa na wymiar: konstrukcja ze stali S235, ocynk ogniowy i malowanie proszkowe '
            'w kolorze antracyt RAL 7016. Mamy trzy sprawdzone rozmiary bazowe o wysokości 2,7 m, a każdy inny wymiar '
            'liczymy indywidualnie.</p>'
            '<h2>Rozmiary bazowe i ceny</h2>' + sizes_html +
            '<p class="footnote">*Cena samej konstrukcji, bez fundamentów i montażu. Żadna cena nie jest ostateczna - '
            'całość potwierdzamy po pomiarze na miejscu.</p>'
            '<h2>Co dostajesz w konstrukcji</h2>'
            '<p>Słupy z profilu 100 x 100 x 2 mm, rama dachu z tego samego profilu i dach z blachy trapezowej T55 ze spadkiem ok. 2°. '
            'Rynnę i rurę spustową Ø90 chowamy za słupem. Liczbę słupów i poprzeczek dobieramy do wymiaru wiaty - '
            'na <a href="/">rysunku na stronie głównej</a> widzisz je od razu po zmianie wymiarów.</p>'
            '<h2>Co dochodzi do ceny</h2>'
            '<p><b>Fundamenty i montaż - od ok. 4 000 zł.</b> Stopy fundamentowe poniżej strefy przemarzania i montaż konstrukcji, '
            'dwa przyjazdy ekipy. Szczegóły na stronie <a href="/montaz/">Montaż wiat</a>.</p>'
            '<p><b>Wywóz ziemi i gruzu, elektryka i oświetlenie</b> - do uzgodnienia, wyceniamy po pomiarze.</p>'
            '<p><b>Pomiar na miejscu - 300 zł.</b> Przyjeżdżamy, mierzymy i sprawdzamy podłoże. 300 zł zwracamy przy zakupie wiaty u nas.</p>'
            '<h2>Ściany, garaż i moduły</h2>'
            '<p>Wiatę możesz zamknąć <a href="/moduly/przeslo-zaluzjowe/">przęsłami żaluzjowymi</a>, dodać z tyłu pomieszczenie '
            'gospodarcze albo zrobić z niej <a href="/moduly/zamknieta-wiata/">zamkniętą wiatę z bramą</a>. Do słupów dokręcisz też '
            'moduły - sportowy, plac zabaw, przechowalnię rowerów, ogród wertykalny, panel narzędziowy albo Solar Box pod fotowoltaikę. '
            'Moduły wyceniamy osobno, wszystkie opisujemy w zakładce <a href="/moduly/">Moduły</a>.</p>'
            '<h2>Czy potrzebne jest pozwolenie?</h2>'
            '<p>Wiaty do 50 m² na działce z domem jednorodzinnym nie wymagają pozwolenia na budowę ani zgłoszenia '
            '(limit: 2 wiaty na każde 1000 m² działki). Wszystkie trzy rozmiary bazowe mieszczą się w tym limicie. '
            'Zasady zależą też od miejscowego planu (MPZP) - zweryfikuj je w urzędzie gminy lub starostwie.</p>'
            '<h2>Jak zamówić</h2>'
            '<p>Ustaw wymiary i wyposażenie na <a href="/">rysunku na stronie głównej</a> i wyślij go do wyceny jednym kliknięciem. '
            'Dalej: pomiar na miejscu, umowa, płatność i rozpoczęcie prac.</p>')
    body = sheet_layout("wiaty", code, st, contact_doc(), "/wiaty/", text=text, spis=spis, photos=photos)
    return page("Wiaty garażowe stalowe - wymiary i ceny 3×6, 4×6, 6×6 m | CarportActive",
                "Stalowe wiaty garażowe CarportActive: 3 × 6 m 16 500 zł, 4 × 6 m 17 605 zł, 6 × 6 m 21 949 zł brutto (konstrukcja, bez fundamentów i montażu). Inne wymiary na zamówienie.",
                url, body, og_image="/img/realizacje/r03-wiata-przesla-ciemny-orzech.jpg", ld=ld)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "static/index.html"
    rob = "noindex, nofollow" if "podglad" in out else "index, follow"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(build(rob))
    print("ok", out)
    if out == "static/index.html":
        os.makedirs("static/konfigurator", exist_ok=True)
        open("static/konfigurator/index.html", "w", encoding="utf-8").write(build_app())
        print("ok static/konfigurator/index.html")
        os.makedirs("static/wiata-na-dzialce", exist_ok=True)
        open("static/wiata-na-dzialce/index.html", "w", encoding="utf-8").write(build_plot())
        print("ok static/wiata-na-dzialce/index.html")
        os.makedirs("static/ai", exist_ok=True)
        open("static/ai/index.html", "w", encoding="utf-8").write(build_ai())
        print("ok static/ai/index.html")
        os.makedirs("static/wiaty", exist_ok=True)
        open("static/wiaty/index.html", "w", encoding="utf-8").write(build_wiaty())
        print("ok static/wiaty/index.html")
