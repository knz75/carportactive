"""Polityka prywatności - /polityka-prywatnosci/ (bez danych firmy, opis tego, co serwis faktycznie robi)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout import *

URL = SITE + "/polityka-prywatnosci/"

SEKCJE = [
    ("Administrator", [
        f'Administratorem danych jest właściciel serwisu carportactive.pl. Kontakt: <a href="mailto:{EMAIL}">{EMAIL}</a>.']),
    ("Formularz zapytania", [
        "Zapisujemy imię, telefon lub e-mail, wybrany moduł, treść wiadomości, adres IP (ochrona przed spamem) i datę. "
        "Powiadomienie o zapytaniu trafia do nas przez komunikator Telegram.",
        "Dane służą tylko do odpowiedzi i kontaktu w sprawie wiaty (art. 6 ust. 1 lit. b RODO)."]),
    ("Wizualizacja AI", [
        "Zapisujemy zdjęcie podwórka, zaznaczone miejsce, wybrany model, e-mail, telefon (jeśli podasz), krótką notatkę, adres IP i datę.",
        "Zdjęcie przesyłamy do usługi Google Gemini, która przygotowuje wizualizację. Wyniki wysyłamy na Twój e-mail, "
        "a zapytanie trafia do nas e-mailem i przez Telegram.",
        "Podstawa: Twoja zgoda zaznaczona w formularzu (art. 6 ust. 1 lit. a RODO), którą możesz wycofać w każdej chwili."]),
    ("Statystyki (Google Analytics)", [
        "Działają tylko po Twojej zgodzie i używają plików cookies. Nie używamy reklam ani profilowania. "
        'Decyzję zmienisz w stopce: <a href="#cookies" data-cookies>„Ustawienia cookies”</a>.']),
    ("Usługi zewnętrzne", [
        "Czcionki pobierane z Google Fonts (Google widzi adres IP).",
        "Miniatury filmów z YouTube; sam film ładuje się dopiero po kliknięciu.",
        "Mapa na stronie „Wiata na działce” pochodzi z Geoportalu (GUGiK), a wpisany adres jest wysyłany do wyszukiwarki GUGiK.",
        "Google może przetwarzać dane także poza Europejskim Obszarem Gospodarczym, zgodnie ze swoimi zasadami."]),
    ("Pamięć przeglądarki", [
        "Zapisujemy w niej tylko Twój wybór w sprawie cookies (na 12 miesięcy), licznik wizualizacji (limit dzienny) "
        "i to, że zamknąłeś powitalną karteczkę, oraz wybrany język strony. Nie służy to do śledzenia."]),
    ("Jak długo", [
        "Dane przechowujemy tak długo, jak są potrzebne do kontaktu w sprawie zapytania. Możesz w każdej chwili poprosić o ich usunięcie."]),
    ("Twoje prawa", [
        "Masz prawo do dostępu do danych, ich poprawienia, usunięcia, ograniczenia przetwarzania, sprzeciwu, przeniesienia oraz wycofania zgody. "
        f'Napisz na <a href="mailto:{EMAIL}">{EMAIL}</a>. Możesz też złożyć skargę do Prezesa UODO '
        '(<a href="https://uodo.gov.pl/" rel="noopener">uodo.gov.pl</a>).',
        "Nie sprzedajemy i nie udostępniamy danych innym firmom poza usługami opisanymi wyżej."]),
]


def build():
    secs = "\n".join(f"<h2>{e(h)}</h2>\n" + "\n".join(f"<p>{p}</p>" for p in ps) for h, ps in SEKCJE)
    body = f'''{header("")}
<main>
<section class="page-hero">
  <div class="wrap">
    <p class="kicker">Dokument</p>
    <h1>Polityka prywatności</h1>
    <p class="lead">Ta strona opisuje, jakie dane zbiera serwis carportactive.pl i co się z nimi dzieje. Aktualizacja: 12.12.2026.</p>
  </div>
</section>
<section class="sec sec-paper">
  <div class="wrap"><div class="narrow">
{secs}
  </div></div>
</section>
</main>
{FOOTER}'''
    return page("Polityka prywatności | CarportActive",
                "Jakie dane zbiera serwis carportactive.pl: formularz zapytania, wizualizacja AI, statystyki Google Analytics za zgodą, Twoje prawa wg RODO.",
                URL, body)


if __name__ == "__main__":
    os.makedirs("static/polityka-prywatnosci", exist_ok=True)
    open("static/polityka-prywatnosci/index.html", "w", encoding="utf-8").write(build())
    print("ok polityka-prywatnosci")
