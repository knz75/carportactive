/* CarportActive - "Wiata na działce": ortofotomapa Geoportal (GUGiK) i wiata w prawdziwej skali, widok z góry.
   Mapa liczona w metrach układu PL-1992 (EPSG:2180): zdjęcie z gotowych kafelków WMTS, ulice i numery z WMS,
   więc skala wiaty jest dokładna. Bez adresu: użytkownik sam przybliża i szuka domu (opcjonalnie miejscowość lub GPS). */
(function () {
  function T(s) { return (window.CA_T && window.CA_T[s]) || s; }
  var box = document.getElementById('pmap'); if (!box) return;
  var svg = document.getElementById('psvg');
  function $(id) { return document.getElementById(id); }
  // widok: środek (E, N w metrach) i rozdzielczość (m na piksel ekranu); start - Pruszków i okolice
  var V = { E: 627500, N: 481500, res: 12 };
  var RES_MIN = 0.04, RES_MAX = 400;
  // wiata: środek w metrach, wymiary, obrót (° zgodnie z zegarem, 0 = wjazd od północy)
  var W = null, A = { w: 6, l: 6, a: 0, op: 0.85 }, FOUND = null;   // FOUND - znaleziony adres (znacznik)
  var POST = 0.1, SIDE = 2.2, BACK = 3.0, FRONT = 6.0, OH = 0.06, MASK = 0.025, LIP = 0.15, GUT = 0.14, PITCH = 0.188;
  var q = new URLSearchParams(location.search);
  if (+q.get('w')) A.w = Math.min(20, Math.max(3, +q.get('w') / 1000));
  if (+q.get('l')) A.l = Math.min(20, Math.max(3, +q.get('l') / 1000));

  function size() { return { w: box.clientWidth, h: box.clientHeight }; }
  function toScreen(E, N) { var s = size(); return [(E - V.E) / V.res + s.w / 2, (V.N - N) / V.res + s.h / 2]; }
  function toMap(x, y) { var s = size(); return [V.E + (x - s.w / 2) * V.res, V.N - (y - s.h / 2) * V.res]; }

  // ---------- zdjęcie lotnicze z gotowych kafelków WMTS Geoportalu (szybkie, w pamięci podręcznej) ----------
  // układ EPSG:2180, kafelki 512 px, lewy górny róg siatki: N 850000, E 100000; poziomy 0-16 (8,5 km - 6,6 cm na piksel)
  var WMTS = 'https://mapy.geoportal.gov.pl/wss/service/PZGIK/ORTO/WMTS/StandardResolution?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=ORTOFOTOMAPA&STYLE=default&FORMAT=image/jpeg&TILEMATRIXSET=EPSG:2180';
  var SD = [30238155.36, 15119077.68, 7559538.84, 3779769.42, 1889884.71, 944942.36, 472471.18, 236235.59, 94494.24, 47247.12,
            23623.56, 9449.42, 4724.71, 1889.88, 944.94, 472.47, 236.24];
  var TRES = SD.map(function (d) { return d * 0.00028; }), TPX = 512, TN0 = 850000, TE0 = 100000;
  var tilesBox = $('ptiles'), tiles = {}, curLevel = -1;
  function level() {   // najdokładniejszy poziom, którego piksel nie jest drobniejszy niż piksel ekranu (z ostrością na ekranach HiDPI)
    var dpr = Math.min(window.devicePixelRatio || 1, 2), want = V.res / dpr, L = 0;
    for (var i = 0; i < TRES.length; i++) if (TRES[i] >= want * 0.7) L = i;
    return L;
  }
  function drawTiles() {
    var L = level(), r = TRES[L], ts = TPX * r, s = size();
    var E0 = V.E - s.w / 2 * V.res, E1 = V.E + s.w / 2 * V.res, N0 = V.N - s.h / 2 * V.res, N1 = V.N + s.h / 2 * V.res;
    var c0 = Math.floor((E0 - TE0) / ts), c1 = Math.floor((E1 - TE0) / ts), r0 = Math.floor((TN0 - N1) / ts), r1 = Math.floor((TN0 - N0) / ts);
    var need = {}, pending = 0, k = ts / V.res;
    for (var row = r0; row <= r1; row++) for (var col = c0; col <= c1; col++) {
      var key = L + '/' + row + '/' + col; need[key] = 1;
      var t = tiles[key];
      if (!t) {
        t = tiles[key] = { L: L, row: row, col: col, el: new Image(), ok: false };
        t.el.className = 'ptile'; t.el.alt = ''; t.el.draggable = false;
        t.el.onload = (function (tt) { return function () { tt.ok = true; tidy(); }; })(t);
        t.el.onerror = (function (tt) { return function () { tt.ok = true; tt.el.style.visibility = 'hidden'; tidy(); }; })(t);
        t.el.src = WMTS + '&TILEMATRIX=EPSG:2180:' + L + '&TILEROW=' + row + '&TILECOL=' + col;
        tilesBox.appendChild(t.el);
      }
      if (!t.ok) pending++;
    }
    // ustawienie wszystkich kafelków (także starszego poziomu, który zostaje pod spodem, dopóki nowy się wczytuje)
    Object.keys(tiles).forEach(function (key) {
      var t = tiles[key], rr = TRES[t.L], tt = TPX * rr, p = toScreen(TE0 + t.col * tt, TN0 - t.row * tt), sz = tt / V.res;
      t.el.style.transform = 'translate(' + p[0] + 'px,' + p[1] + 'px)';
      t.el.style.width = t.el.style.height = (sz + 0.6) + 'px';
      t.el.style.zIndex = t.L === L ? 2 : 1;
      t.need = !!need[key];
    });
    curLevel = L;
    box.classList.toggle('loading', pending > 0);
    tidy();
  }
  function tidy() {   // gdy kafelki bieżącego poziomu są gotowe - usuń niepotrzebne (inne poziomy i poza widokiem)
    var keys = Object.keys(tiles), allOk = keys.every(function (k) { var t = tiles[k]; return !(t.need && t.L === curLevel) || t.ok; });
    if (allOk) box.classList.remove('loading');
    keys.forEach(function (k) {
      var t = tiles[k];
      if (!t.need && (allOk || t.L === curLevel)) { t.el.remove(); delete tiles[k]; }
    });
  }

  // ---------- ulice z nazwami i numery domów (WMS, nakładka; nie blokuje zdjęcia) ----------
  var WMS_ADR = 'https://mapy.geoportal.gov.pl/wss/ext/KrajowaIntegracjaNumeracjiAdresowej';
  var ADR_MAX_RES = 3;   // ulice i numery pokazujemy dopiero po przybliżeniu (wyżej są nieczytelne)
  var LAYERS = [
    { el: $('pstr'), url: function (bb, w, h) { return WMS_ADR + '?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=A08_Ulice&STYLES=default&CRS=EPSG:2180&BBOX=' + bb + '&WIDTH=' + w + '&HEIGHT=' + h + '&FORMAT=image/png&TRANSPARENT=TRUE'; } },
    { el: $('padr'), url: function (bb, w, h) { return WMS_ADR + '?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=A07_Punkty_adresowe&STYLES=default&CRS=EPSG:2180&BBOX=' + bb + '&WIDTH=' + w + '&HEIGHT=' + h + '&FORMAT=image/png&TRANSPARENT=TRUE'; } }
  ];
  var shown = null, tm = null, seq = 0;
  function ovOn() { var c = $('padrbox'); return (!c || c.checked) && V.res <= ADR_MAX_RES; }
  function placeImg() {
    LAYERS.forEach(function (L) {
      if (!ovOn()) { L.el.style.display = 'none'; return; }
      if (!L.shown) return;
      L.el.style.display = '';
      var k = L.shown.res / V.res, p = toScreen(L.shown.E0, L.shown.N1);
      L.el.style.transform = 'translate(' + p[0] + 'px,' + p[1] + 'px) scale(' + k + ')';
      L.el.style.width = L.shown.w + 'px'; L.el.style.height = L.shown.h + 'px';
    });
  }
  function load() {
    if (!ovOn()) return;
    var s = size(), dpr = Math.min(window.devicePixelRatio || 1, 2);
    var pw = Math.min(2500, Math.round(s.w * dpr)), ph = Math.min(2500, Math.round(s.h * dpr));
    var E0 = V.E - s.w / 2 * V.res, E1 = V.E + s.w / 2 * V.res, N0 = V.N - s.h / 2 * V.res, N1 = V.N + s.h / 2 * V.res;
    var bb = [N0, E0, N1, E1].map(function (v) { return v.toFixed(2); }).join(','), my = ++seq;
    LAYERS.forEach(function (L) {
      var im = new Image();
      im.onload = function () { if (my !== seq) return; L.el.src = im.src; L.shown = { E0: E0, N1: N1, res: V.res, w: s.w, h: s.h }; placeImg(); };
      im.src = L.url(bb, pw, ph);
    });
  }
  function later() { clearTimeout(tm); tm = setTimeout(load, 300); }
  function view() { if (!document.documentElement.classList.contains('printing')) screenSize = size(); drawTiles(); placeImg(); drawWiata(); scaleBar(); later(); }

  // ---------- wiata ----------
  function div(len, max) { var n = Math.max(1, Math.ceil(len / max - 1e-9)), out = []; for (var i = 0; i <= n; i++) out.push(len * i / n); return out; }
  function posts() {
    var p = [], key = {};
    function add(x, y) { var k = x.toFixed(2) + ',' + y.toFixed(2); if (!key[k]) { key[k] = 1; p.push([x, y]); } }
    div(A.l, SIDE).forEach(function (y) { add(0, y); add(A.w, y); });
    div(A.w, FRONT).forEach(function (x) { add(x, 0); });
    div(A.w, BACK).forEach(function (x) { add(x, A.l); });
    return p;
  }
  function f(n) { return Math.round(n * 1000) / 1000; }
  function drawFound() {
    var m = $('pfound');
    if (!FOUND) { m.style.display = 'none'; return; }
    var p = toScreen(FOUND.E, FOUND.N);
    m.style.display = ''; m.setAttribute('transform', 'translate(' + f(p[0]) + ' ' + f(p[1]) + ')');
  }
  function drawWiata() {
    drawFound();
    var g = $('pw'), lab = $('plab');
    if (!W) { g.innerHTML = ''; lab.textContent = ''; return; }
    var w = A.w, l = A.l, s = '';
    // układ lokalny wiaty w metrach: x od lewego boku, y od przodu (wjazdu)
    s += '<rect class="pw-roof" id="proof" x="' + f(-OH - MASK) + '" y="' + f(-OH - MASK) + '" width="' + f(w + 2 * (OH + MASK)) + '" height="' + f(l + 2 * OH + MASK) + '" style="fill-opacity:' + A.op + '"/>';
    for (var x = -OH + PITCH / 2; x < w + OH; x += PITCH) s += '<line class="pw-rib" x1="' + f(x) + '" y1="' + f(-OH) + '" x2="' + f(x) + '" y2="' + f(l + OH) + '"/>';
    s += '<path class="pw-mask" d="M' + f(-OH - MASK + LIP / 2) + ' ' + f(l + OH) + 'V' + f(-OH - MASK + LIP / 2) + 'H' + f(w + OH + MASK - LIP / 2) + 'V' + f(l + OH) + '"/>';
    s += '<rect class="pw-gut" x="' + f(-OH) + '" y="' + f(l + OH) + '" width="' + f(w + 2 * OH) + '" height="' + GUT + '"/>';
    posts().forEach(function (p) { s += '<rect class="pw-post" x="' + f(p[0] - POST / 2) + '" y="' + f(p[1] - POST / 2) + '" width="' + POST + '" height="' + POST + '"/>'; });
    s += '<line class="pw-front" x1="' + f(-OH) + '" y1="' + f(-OH - 0.4) + '" x2="' + f(w + OH) + '" y2="' + f(-OH - 0.4) + '"/>';
    g.innerHTML = s;
    var c = toScreen(W.E, W.N), k = 1 / V.res;
    g.setAttribute('transform', 'translate(' + f(c[0]) + ' ' + f(c[1]) + ') rotate(' + A.a + ') scale(' + k + ') translate(' + f(-w / 2) + ' ' + f(-l / 2) + ')');
    // podpis i uchwyt obrotu w pikselach ekranu (czytelne przy każdym przybliżeniu)
    var rad = A.a * Math.PI / 180, hy = -(l / 2 + 1.2) / V.res - 14;
    var hx = c[0] - Math.sin(rad) * hy, hyy = c[1] + Math.cos(rad) * hy;
    $('prot').setAttribute('cx', f(hx)); $('prot').setAttribute('cy', f(hyy));
    $('prot').style.display = '';
    lab.setAttribute('x', f(c[0])); lab.setAttribute('y', f(c[1] + 5));
    lab.textContent = w.toFixed(1).replace('.', ',') + ' × ' + l.toFixed(1).replace('.', ',') + ' m';
    lab.style.display = l / V.res > 40 ? '' : 'none';
    $('i-area').textContent = (w * l).toFixed(1).replace('.', ',') + ' m²';
    $('i-posts').textContent = posts().length + ' szt.';
    stampInfo();
  }
  // tabliczka arkusza: wymiary, obrót, słupy, powierzchnia aktualnej wiaty
  function setK(k, v) { document.querySelectorAll('[data-k="' + k + '"]').forEach(function (e) { e.textContent = v; }); }
  function stampInfo() {
    var dm = A.w.toFixed(1).replace('.', ',') + ' × ' + A.l.toFixed(1).replace('.', ',') + ' m';
    setK('plot-dims', dm); setK('plot-rot', (((Math.round(A.a) % 360) + 360) % 360) + '°');
    setK('plot-posts', posts().length + ' szt.'); setK('plot-area', (A.w * A.l).toFixed(1).replace('.', ',') + ' m²');
  }
  function scaleBar() {
    var target = 120 * V.res, steps = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000], m = steps[0];
    steps.forEach(function (v) { if (v <= target) m = v; });
    $('pscale-bar').style.width = (m / V.res) + 'px';
    $('pscale-txt').textContent = m >= 1000 ? (m / 1000) + ' km' : m + ' m';
  }

  // ---------- przesuwanie, przybliżanie, wiata myszą / palcem ----------
  var ptrs = {}, drag = null;
  box.addEventListener('pointerdown', function (ev) {
    ptrs[ev.pointerId] = [ev.clientX, ev.clientY];
    var r = box.getBoundingClientRect(), x = ev.clientX - r.left, y = ev.clientY - r.top;
    if (ev.target.id === 'prot') drag = { mode: 'rot' };
    else if (ev.target.id === 'proof') { var m = toMap(x, y); drag = { mode: 'move', dE: W.E - m[0], dN: W.N - m[1] }; }
    else if (Object.keys(ptrs).length === 2) { var k = Object.keys(ptrs), a = ptrs[k[0]], b = ptrs[k[1]]; drag = { mode: 'pinch', d: Math.hypot(a[0] - b[0], a[1] - b[1]), res: V.res }; }
    else drag = { mode: 'pan', x: ev.clientX, y: ev.clientY, E: V.E, N: V.N };
    try { box.setPointerCapture(ev.pointerId); } catch (e) {}
    ev.preventDefault();
  });
  box.addEventListener('pointermove', function (ev) {
    if (!drag || !ptrs[ev.pointerId]) return;
    ptrs[ev.pointerId] = [ev.clientX, ev.clientY];
    var r = box.getBoundingClientRect(), x = ev.clientX - r.left, y = ev.clientY - r.top;
    if (drag.mode === 'pan') { V.E = drag.E - (ev.clientX - drag.x) * V.res; V.N = drag.N + (ev.clientY - drag.y) * V.res; view(); }
    else if (drag.mode === 'move') { var m = toMap(x, y); W.E = m[0] + drag.dE; W.N = m[1] + drag.dN; drawWiata(); }
    else if (drag.mode === 'rot') { var c = toScreen(W.E, W.N); A.a = Math.round(Math.atan2(x - c[0], -(y - c[1])) * 180 / Math.PI); syncForm(); drawWiata(); }
    else if (drag.mode === 'pinch') { var k = Object.keys(ptrs); if (k.length < 2) return; var a = ptrs[k[0]], b = ptrs[k[1]]; zoomTo(drag.res * drag.d / Math.max(10, Math.hypot(a[0] - b[0], a[1] - b[1]))); }
  });
  function up(ev) { delete ptrs[ev.pointerId]; if (!Object.keys(ptrs).length) drag = null; }
  box.addEventListener('pointerup', up); box.addEventListener('pointercancel', up);
  function zoomTo(res, x, y) {
    res = Math.min(RES_MAX, Math.max(RES_MIN, res));
    if (x != null) { var m = toMap(x, y); V.res = res; var m2 = toMap(x, y); V.E += m[0] - m2[0]; V.N += m[1] - m2[1]; } else V.res = res;
    view();
  }
  box.addEventListener('wheel', function (ev) {
    ev.preventDefault();
    if (ev.target.id === 'proof') { A.a += ev.deltaY > 0 ? 2 : -2; syncForm(); drawWiata(); return; }
    var r = box.getBoundingClientRect();
    zoomTo(V.res * Math.exp(ev.deltaY * 0.0015), ev.clientX - r.left, ev.clientY - r.top);
  }, { passive: false });
  $('pzin').addEventListener('click', function () { zoomTo(V.res / 1.6); });
  $('pzout').addEventListener('click', function () { zoomTo(V.res * 1.6); });

  // ---------- panel ----------
  function syncForm() { $('pa').value = ((Math.round(A.a) % 360) + 360) % 360; $('pwid').value = A.w.toFixed(1); $('plen').value = A.l.toFixed(1); }
  $('pwid').addEventListener('input', function () { var v = parseFloat(this.value.replace(',', '.')); if (v >= 3 && v <= 20) { A.w = v; drawWiata(); } });
  $('plen').addEventListener('input', function () { var v = parseFloat(this.value.replace(',', '.')); if (v >= 3 && v <= 20) { A.l = v; drawWiata(); } });
  $('pa').addEventListener('input', function () { var v = parseFloat(this.value); if (!isNaN(v)) { A.a = v; drawWiata(); } });
  $('pop').addEventListener('input', function () { A.op = +this.value; drawWiata(); });
  $('padrbox').addEventListener('change', function () { placeImg(); load(); });
  document.querySelectorAll('[data-r]').forEach(function (b) { b.addEventListener('click', function () { A.a += +b.getAttribute('data-r'); syncForm(); drawWiata(); }); });
  $('pput').addEventListener('click', function () {
    W = { E: V.E, N: V.N };
    if (V.res > 0.15) zoomTo(Math.max(0.06, Math.min(0.15, A.l * 1.6 / Math.min(size().w, size().h) * 4)));
    drawWiata(); $('pput').textContent = T('Przenieś wiatę na środek mapy');
  });

  // ---------- szukanie miejscowości (opcjonalnie, bez adresu) i GPS ----------
  $('pfind').addEventListener('submit', function (ev) {
    ev.preventDefault();
    var t = $('pq').value.trim(), out = $('pres'); if (!t) return;
    out.innerHTML = T('<li>Szukam...</li>');
    findAny(variants(t)).then(function (d) {
      var res = d && d.results ? Object.keys(d.results).map(function (k) { var r = d.results[k]; r._t = d.type; return r; }) : [];
      if (!res.length) { out.innerHTML = T('<li>Nie znaleziono</li>'); return; }
      out.innerHTML = '';
      // najpierw Mazowsze (tam pracujemy); przy wielu miejscowościach o tej samej nazwie - podpowiedź, żeby dopisać ulicę
      res.sort(function (x, y) { return (/mazowieck/.test(y.voivodeship || y.jednostka || '') ? 1 : 0) - (/mazowieck/.test(x.voivodeship || x.jednostka || '') ? 1 : 0); });
      if (d.type === 'city' && (+d['found objects'] || 0) > res.length) {
        var hint = document.createElement('li'); hint.textContent = T('Dużo miejscowości o tej nazwie - dopisz ulicę, np. "Nowa Wieś, Lipowa".'); out.appendChild(hint);
      }
      res.slice(0, 10).forEach(function (r) {
        var li = document.createElement('li'), b = document.createElement('button');
        b.type = 'button';
        b.textContent = [r.city, r.street, r.number].filter(Boolean).join(' ') + (r.voivodeship ? ' (' + r.voivodeship + ', ' + r.county + ')' : (r.jednostka ? ' (' + String(r.jednostka).replace(/[{}]/g, '').split(',').slice(1, 3).join(', ') + ')' : ''));
        b.addEventListener('click', function () { V.E = +r.x; V.N = +r.y; FOUND = r._t === 'address' ? { E: +r.x, N: +r.y } : null; zoomTo(r._t === 'address' ? 0.12 : r._t === 'street' ? 0.6 : 3); out.innerHTML = ''; });
        li.appendChild(b); out.appendChild(li);
      });
      if (res.length === 1) out.querySelector('button').click();
    }).catch(function () { out.innerHTML = T('<li>Wyszukiwarka nie odpowiada - przybliż mapę ręcznie</li>'); });
  });
  // wyszukiwarka GUGiK rozumie tylko "Miejscowość, ulica numer" - próbujemy po kolei kilku układów wpisanego tekstu
  function variants(t) {
    t = t.replace(/\b\d{2}-\d{3}\b/g, ' ').replace(/\s+/g, ' ').trim();
    var out = [t];
    if (t.indexOf(',') >= 0) {
      var p = t.split(',').map(function (x) { return x.trim(); }).filter(Boolean);
      if (p.length === 2) out.push(p[1] + ', ' + p[0]);
    } else {
      var w = t.split(' '), ni = -1;
      w.forEach(function (x, i) { if (ni < 0 && /\d/.test(x)) ni = i; });
      if (ni > 0 && ni < w.length - 1) out.push(w.slice(ni + 1).join(' ') + ', ' + w.slice(0, ni + 1).join(' '));   // "Lipowa 7 Nowa Wieś"
      var end = ni >= 0 ? ni : w.length;
      for (var k = 1; k < end; k++) out.push(w.slice(0, k).join(' ') + ', ' + w.slice(k).join(' '));                 // "Nowa Wieś Lipowa 7"
    }
    if (t.indexOf(',') < 0 && out.length > 1) out.push(out.shift());   // bez przecinka: najpierw warianty z przecinkiem (tekst "jak jest" i tak nie przejdzie, chyba że to sama miejscowość)
    return out.filter(function (v, i) { return out.indexOf(v) === i; }).slice(0, 6);
  }
  function findAny(list) {
    var i = 0;
    function next() {
      if (i >= list.length) return Promise.resolve(null);
      var q = list[i++];
      return fetch('https://services.gugik.gov.pl/uug/?request=GetAddress&address=' + encodeURIComponent(q))
        .then(function (r) { return r.json(); }).catch(function () { return null; })
        .then(function (d) { return d && d.results ? d : next(); });
    }
    return next();
  }
  function puwg92(lat, lon) { // WGS84 -> PL-1992 (EPSG:2180), odwzorowanie Gaussa-Krügera, południk 19°, k0 = 0,9993
    var a = 6378137, fl = 1 / 298.257222101, e2 = fl * (2 - fl), ep2 = e2 / (1 - e2), k0 = 0.9993, d = Math.PI / 180;
    var p = lat * d, dl = (lon - 19) * d, s = Math.sin(p), c = Math.cos(p), t = Math.tan(p);
    var N = a / Math.sqrt(1 - e2 * s * s), T = t * t, C = ep2 * c * c, Al = c * dl, e4 = e2 * e2, e6 = e4 * e2;
    var M = a * ((1 - e2 / 4 - 3 * e4 / 64 - 5 * e6 / 256) * p - (3 * e2 / 8 + 3 * e4 / 32 + 45 * e6 / 1024) * Math.sin(2 * p) + (15 * e4 / 256 + 45 * e6 / 1024) * Math.sin(4 * p) - (35 * e6 / 3072) * Math.sin(6 * p));
    var x = k0 * (M + N * t * (Al * Al / 2 + (5 - T + 9 * C + 4 * C * C) * Math.pow(Al, 4) / 24 + (61 - 58 * T + T * T + 600 * C - 330 * ep2) * Math.pow(Al, 6) / 720));
    var y = k0 * N * (Al + (1 - T + C) * Math.pow(Al, 3) / 6 + (5 - 18 * T + T * T + 72 * C - 58 * ep2) * Math.pow(Al, 5) / 120);
    return [y + 500000, x - 5300000];
  }
  $('pgps').addEventListener('click', function () {
    if (!navigator.geolocation) return;
    navigator.geolocation.getCurrentPosition(function (pos) {
      var m = puwg92(pos.coords.latitude, pos.coords.longitude); V.E = m[0]; V.N = m[1]; zoomTo(0.2);
    }, function () { $('pres').innerHTML = T('<li>Brak dostępu do lokalizacji</li>'); });
  });

  window.addEventListener('resize', view);
  // druk (arkusz A3): mapa zostaje w rozmiarze z ekranu (kafelki już wczytane), tylko pomniejszona do miejsca na arkuszu
  var screenSize = null;
  window.addEventListener('beforeprint', function () {
    var s0 = screenSize || size(), host = box.parentNode, k = Math.min(1, (host.clientWidth - 4) / s0.w, (host.clientHeight - 4) / s0.h);
    box.style.width = s0.w + 'px'; box.style.height = s0.h + 'px'; box.style.zoom = k > 0.05 ? k : 1;
  });
  window.addEventListener('afterprint', function () { box.style.width = box.style.height = box.style.zoom = ''; view(); });
  syncForm(); stampInfo(); view();
})();
