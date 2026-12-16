/* Zgoda na Google Analytics (RODO). Bez zgody nic nie wysyłamy do Google Analytics - skrypt Google ładuje się dopiero po "Zgadzam się".
   Wybór pamiętamy 12 miesięcy. Zmiana decyzji: link "Ustawienia cookies" w stopce (element z atrybutem data-cookies). */
(function () {
  function T(s) { return (window.CA_T && window.CA_T[s]) || s; }
  var GA = 'G-GMETJ7HQE9', KEY = 'ca-zgoda', YEAR = 365 * 24 * 3600 * 1000, box = null, loaded = false;
  function read() {
    try { var v = JSON.parse(localStorage.getItem(KEY) || 'null'); return v && Date.now() - v.t < YEAR ? v.a : null; } catch (e) { return null; }
  }
  function save(a) { try { localStorage.setItem(KEY, JSON.stringify({ a: a, t: Date.now() })); } catch (e) {} }
  function load() {
    if (loaded) return; loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { dataLayer.push(arguments); };
    gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'granted' });
    gtag('js', new Date());
    gtag('config', GA);
    var s = document.createElement('script'); s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA;
    document.head.appendChild(s);
  }
  function clearGa() {
    // po cofnięciu zgody usuwamy ciasteczka Analytics (_ga, _ga_...)
    document.cookie.split(';').forEach(function (c) {
      var n = c.split('=')[0].trim();
      if (/^_ga/.test(n)) {
        var host = location.hostname.replace(/^www\./, '');
        ['', '; domain=' + host, '; domain=.' + host].forEach(function (d) { document.cookie = n + '=; Max-Age=0; path=/' + d; });
      }
    });
  }
  function choose(a) {
    var was = read();
    save(a); hide();
    if (a === 'tak') load();
    else if (was === 'tak' || loaded) { clearGa(); location.reload(); }
  }
  function show() {
    if (!box) {
      box = document.createElement('div');
      box.className = 'zgoda'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', 'Zgoda na statystyki');
      box.innerHTML = T('<p><b>Statystyki odwiedzin</b>Za Twoją zgodą używamy Google Analytics (pliki cookies), żeby wiedzieć, które strony są czytane, i ulepszać serwis. ') +
        T('Bez zgody strona działa tak samo. Decyzję zmienisz w stopce: „Ustawienia cookies”. <a href="/polityka-prywatnosci/">Polityka prywatności</a></p>') +
        T('<div class="zgoda-btn"><button type="button" data-z="tak">Zgadzam się</button><button type="button" data-z="nie">Nie zgadzam się</button></div>');
      box.addEventListener('click', function (ev) { var b = ev.target.closest('[data-z]'); if (b) choose(b.getAttribute('data-z')); });
      // poza <body>: na telefonie body ma zoom (pomniejszony arkusz), a pasek ma być czytelny
      document.documentElement.appendChild(box);
    }
    box.hidden = false;
  }
  function hide() { if (box) box.hidden = true; }
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest('[data-cookies]'); if (!a) return;
    ev.preventDefault(); show();
  });
  var v = read();
  if (v === 'tak') load();
  else if (v !== 'nie') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', show); else show();
  }
})();
