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
  /* ---- Wersje językowe (src/make_jezyki.py). Wybrany język pamiętamy (localStorage "ca-jezyk"):
     - strona po polsku, która ma tłumaczenie -> od razu wersja w wybranym języku;
     - strona tylko po polsku (Poradnik, miejscowości) -> tekst po polsku, menu/przyciski/stopka w wybranym języku;
     - pierwsza wizyta, przeglądarka w innym języku -> mała podpowiedź u góry (bez automatycznego przekierowania,
       bo Google odwiedza stronę jak przeglądarka angielska). ---- */
  var LANGS = ['en', 'de', 'uk', 'ru', 'es', 'fr', 'it', 'tr'], LK = 'ca-jezyk', ready = null, shellLang = null;
  var NAMES = { pl: 'Polski', en: 'English', de: 'Deutsch', uk: 'Українська', ru: 'Русский', es: 'Español', fr: 'Français', it: 'Italiano', tr: 'Türkçe' };
  var HINT = { en: 'This site is also available in English', de: 'Diese Seite gibt es auch auf Deutsch', uk: 'Цей сайт є також українською',
    ru: 'Этот сайт есть и на русском', es: 'Este sitio también está en español', fr: 'Ce site existe aussi en français',
    it: 'Questo sito è disponibile anche in italiano', tr: 'Bu site Türkçe olarak da mevcut' };
  var PAGES = ['/', '/wiaty/', '/konfigurator/', '/moduly/', '/moduly/sportowy/', '/moduly/panel-narzedziowy/', '/moduly/ogrod-wertykalny/',
    '/moduly/plac-zabaw/', '/moduly/przechowalnia-rowerow/', '/moduly/solar-box/', '/moduly/przeslo-zaluzjowe/', '/moduly/zamknieta-wiata/',
    '/dodatki/ca-stand/', '/realizacje/', '/inspiracje/', '/inspiracje/wiata-wspornikowa/', '/inspiracje/wiata-ukosne-podpory/',
    '/zadaszenia/', '/zadaszenia/pinela-carport/', '/montaz/', '/ai/', '/wiata-na-dzialce/', '/polityka-prywatnosci/'];
  var VER = ((document.currentScript && document.currentScript.src) || '').split('v=')[1] || '';
  function getL() { try { return localStorage.getItem(LK); } catch (e) { return null; } }
  function setL(c) { try { localStorage.setItem(LK, c); } catch (e) {} }
  function norm(s) { return s.replace(/\s+/g, ' ').trim(); }
  function fixLinks(root, c) {
    [].forEach.call(root.querySelectorAll('a[href^="/"]'), function (a) {
      var h = a.getAttribute('href'), p = h.split(/[?#]/)[0];
      if (PAGES.indexOf(p) >= 0) a.setAttribute('href', '/' + c + h);
    });
  }
  function translate(root, d, c) {
    var html = {}, txt = {}, tmp = document.createElement('div');
    Object.keys(d).forEach(function (k) {
      if (k.indexOf('js:') === 0) return;
      tmp.innerHTML = k;
      if (k.indexOf('<') >= 0) html[norm(tmp.innerHTML)] = d[k]; else txt[norm(tmp.textContent)] = d[k];
    });
    [].forEach.call(root.querySelectorAll('p,li,h1,h2,h3,h4,h5,label,button,summary,a,span,small,b,strong,td,th,dt,dd,figcaption,legend,div'), function (el) {
      if (!el.children.length || !root.contains(el)) return;
      var t = html[norm(el.innerHTML)];
      if (t) el.innerHTML = t;
    });
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), n, list = [];
    while ((n = w.nextNode())) list.push(n);
    list.forEach(function (n) {
      var p = n.parentNode && n.parentNode.nodeName;
      if (p === 'SCRIPT' || p === 'STYLE') return;
      var t = txt[norm(n.data)];
      if (t) n.data = n.data.match(/^\s*/)[0] + t + n.data.match(/\s*$/)[0];
    });
    [].forEach.call(root.querySelectorAll('[placeholder],[aria-label],[title],[alt]'), function (el) {
      ['placeholder', 'aria-label', 'title', 'alt'].forEach(function (a) {
        var v = el.getAttribute(a), t = v && txt[norm(v)];
        if (t) el.setAttribute(a, t);
      });
    });
    fixLinks(root, c);
  }
  function switcherHere(c) {
    if (document.querySelector('.lang-sw')) return;
    var box = document.createElement('details'); box.className = 'lang-sw';
    box.innerHTML = '<summary aria-label="Language">' + c.toUpperCase() + '</summary><div class="lang-list">' +
      ['pl'].concat(LANGS).map(function (k) {
        return '<a href="#" hreflang="' + k + '" lang="' + k + '" data-here' + (k === c ? ' aria-current="true"' : '') + '>' + NAMES[k] + '</a>';
      }).join('') + '</div>';
    document.body.insertBefore(box, document.body.firstChild);
  }
  function shell(c) {
    shellLang = c;
    // zapytanie z formularza: widać, w jakim języku pisał klient
    var fa = FormData.prototype.append;
    FormData.prototype.append = function (k, v) {
      if (k === 'msg' && typeof v === 'string' && v.charAt(0) !== '[') arguments[1] = '[' + c.toUpperCase() + '] ' + v;
      return fa.apply(this, arguments);
    };
    return fetch('/i18n/' + c + '.json?v=' + VER).then(function (r) { return r.json(); }).then(function (d) {
      var js = {}; Object.keys(d).forEach(function (k) { if (k.indexOf('js:') === 0) js[k.slice(3)] = d[k]; });
      window.CA_T = js; window.CA_LANG = c;
      var go = function () { switcherHere(c); translate(document.body, d, c); };
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
    }).catch(function () {});
  }
  function hint() {
    if (/bot|crawl|spider|slurp|lighthouse|inspection/i.test(navigator.userAgent)) return;
    var c = null, ls = navigator.languages || [navigator.language || ''];
    for (var i = 0; i < ls.length; i++) {
      var b = String(ls[i]).slice(0, 2).toLowerCase();
      if (b === 'pl') return;
      if (LANGS.indexOf(b) >= 0) { c = b; break; }
    }
    if (!c) return;
    var p = location.pathname, bar = document.createElement('div');
    bar.setAttribute('lang', c);
    bar.style.cssText = 'position:fixed;top:8px;left:50%;transform:translateX(-50%);z-index:950;display:flex;align-items:center;gap:4px;' +
      'max-width:calc(100% - 16px);background:#f7f6f0;border:1px solid #383e42;box-shadow:0 4px 14px rgba(0,0,0,.45);font:14px/1.3 sans-serif';
    bar.innerHTML = '<a href="' + (PAGES.indexOf(p) >= 0 ? '/' + c + p + location.hash : '#') + '" style="padding:8px 12px;color:#383e42;text-decoration:none">' +
      HINT[c] + ' &#8594;</a><button type="button" aria-label="×" style="border:0;background:none;font-size:20px;line-height:1;padding:4px 10px;cursor:pointer;color:#383e42">&times;</button>';
    bar.querySelector('a').addEventListener('click', function (ev) {
      setL(c);
      if (this.getAttribute('href') === '#') { ev.preventDefault(); location.reload(); }
    });
    bar.querySelector('button').addEventListener('click', function () { setL('pl'); bar.remove(); });
    var put = function () { document.documentElement.appendChild(bar); };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', put); else put();
  }
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('.lang-sw a[hreflang]'); if (!a) return;
    setL(a.getAttribute('hreflang'));
    if (a.hasAttribute('data-here')) { ev.preventDefault(); location.reload(); }
  });
  var here = (document.documentElement.getAttribute('lang') || 'pl').slice(0, 2);
  if (here !== 'pl') setL(here);
  else {
    var want = getL();
    if (want && LANGS.indexOf(want) >= 0) {
      if (PAGES.indexOf(location.pathname) >= 0) { location.replace('/' + want + location.pathname + location.search + location.hash); return; }
      ready = shell(want);
    } else if (!want) hint();
  }

  var v = read();
  if (v === 'tak') load();
  else if (v !== 'nie') {
    var showNow = function () { if (ready) ready.then(function () { show(); if (shellLang) fixLinks(box, shellLang); }); else show(); };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', showNow); else showNow();
  }
})();
