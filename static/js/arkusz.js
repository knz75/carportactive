/* CarportActive - interaktywny arkusz rysunku (strona główna).
   Skrypt rysuje widoki A (z przodu), B (z lewej), C (z góry), D (aksonometria) i przelicza tabliczkę.
   Cały tekst strony jest w HTML. Jednostki: milimetry.
   Konstrukcja liczona logiką kalkulatora (sklad_profili): poprzeczki wg nośności blachy T55, słupy co ok. 3 m,
   rzędy słupów pośrednich przy dużej szerokości, kształt prostokąt lub trapez (dwie długości boków). */
(function () {
  function T(s) { return (window.CA_T && window.CA_T[s]) || s; }
  var sheet = document.getElementById('rysunek');
  if (!sheet) return;
  var svgA = document.getElementById('view-a'), svgB = document.getElementById('view-b'), svgC = document.getElementById('view-c'), svgD = document.getElementById('view-d');

  var S = { w: +sheet.dataset.w, l: +sheet.dataset.l, lr: +sheet.dataset.l, h: +sheet.dataset.h, car: 'sedan',
            opt: { walls: false, gut: true, shed: false, garage: false },  // wyposażenie (pola wyboru obok rysunku)
            sd: 1500,                                                      // głębokość pomieszczenia gospodarczego z tyłu
            walls: {} };                                                   // ściany dodane plusem: id przęsła -> true
  var WALL_T = 50;                // ściana (przęsło żaluzjowe) w osi słupów
  var SLAT = 150;                 // rozstaw lameli przęsła żaluzjowego (rysunek poglądowy)
  var GATE_SEG = 500;             // wysokość segmentu bramy segmentowej
  var DOOR_W = 900, DOOR_H = 2000;
  var MASK_H = 350, MASK_T = 25, MASK_UP = 20, MASK_LIP = 150;   // maskownica (profil Г): pas 35 cm po bokach, 15 cm półki na dachu, z tyłu pod rynną
  var POST = 100;                 // słup 100 x 100 mm
  var BEAM = 100;                 // rama dachu: poprzeczki i podłużnice z profilu 100 x 100 mm
  var FOOT = 500, FOOT_D = 800;   // stopa fundamentowa 50 x 50 x 80 cm
  var EMBED = 250;                // słup wchodzi ok. 25 cm pod kostkę
  var SIDE_MAX = 2200;            // słupy po bokach (lewy, prawy) co najwyżej co 2,2 m
  var BACK_MAX = 3000;            // słupy z tyłu co najwyżej co 3 m
  var FRONT_MAX = 6000;           // z przodu słupy co najwyżej co 6 m (wjazd samochodów)
  var SHEET_W = 940;              // blacha T55P: szerokość użytkowa 940 mm (Pruszyński)
  var PROF = 55, PITCH = 188;     // T55: wysokość profilu 55 mm; rozstaw fal rysowany schematycznie (940 / 5)
  var DROP_RATIO = 0.035;         // spadek dachu ok. 2° = 3,5 %
  var GUT = 140, PIPE = 90;       // rynna; rura spustowa Ø90 schowana za słupem 100 x 100

  var k = 0.07;                   // px na mm, liczone przy rysowaniu
  var u = 1;                      // na wąskich ekranach mniejsze odstępy wokół rysunku
  function px(n) { return n * u / k; }
  // telefon: kulman.js pomniejsza cały arkusz (zoom na body); getBoundingClientRect zwraca wymiary po pomniejszeniu,
  // a rysunek liczymy w pikselach układu strony - dlatego dzielimy przez zoom
  function ZM() { return parseFloat(document.body.style.zoom) || 1; }
  function pxT(n) { return Math.max(n * u, 11) / k; }

  function f(n) { return Math.round(n * 10) / 10; }
  function el(tag, attrs, inner) {
    var s = '<' + tag;
    for (var a in attrs) s += ' ' + a + '="' + (typeof attrs[a] === 'number' ? f(attrs[a]) : attrs[a]) + '"';
    return s + (inner != null ? '>' + inner + '</' + tag + '>' : '/>');
  }
  function rect(x, y, w, h, cls, extra) { var a = { x: x, y: y, width: w, height: h, 'class': cls }; for (var e in extra || {}) a[e] = extra[e]; return el('rect', a); }
  function line(x1, y1, x2, y2, cls) { return el('line', { x1: x1, y1: y1, x2: x2, y2: y2, 'class': cls }); }
  function path(d, cls) { return el('path', { d: d, 'class': cls }); }
  function text(x, y, t, cls, extra) {
    var a = { x: x, y: y, 'class': cls, 'font-size': pxT(cls.indexOf('dw-num') === 0 ? 14 : 12), 'text-anchor': 'middle' };
    for (var e in extra || {}) a[e] = extra[e];
    return el('text', a, t);
  }
  function nf(n) { return String(Math.round(n)); }

  function arrow(x, y, dx, dy) {
    var L = px(10), W = px(3), nx = -dy, ny = dx;
    return path('M' + f(x) + ' ' + f(y) + 'L' + f(x - dx * L + nx * W) + ' ' + f(y - dy * L + ny * W) + 'L' + f(x - dx * L - nx * W) + ' ' + f(y - dy * L - ny * W) + 'Z', 'dw-arrow');
  }
  function dimH(x1, x2, y, yRef, label, key) {
    var o = px(6) * (y > yRef ? 1 : -1), s = '';
    s += line(x1, yRef + o, x1, y + o, 'dw-dim') + line(x2, yRef + o, x2, y + o, 'dw-dim');
    s += line(x1, y, x2, y, 'dw-dim') + arrow(x1, y, -1, 0) + arrow(x2, y, 1, 0);
    s += text((x1 + x2) / 2, y - px(5), label, key ? 'dw-num dw-edit' : 'dw-num', key ? { 'data-dim': key } : null);
    return s;
  }
  function dimV(y1, y2, x, xRef, label, key, xe1, xe2) {
    var o = px(6) * (x > xRef ? 1 : -1), s = '';
    s += line((xe1 != null ? xe1 : xRef) + o, y1, x + o, y1, 'dw-dim') + line((xe2 != null ? xe2 : xRef) + o, y2, x + o, y2, 'dw-dim');
    s += line(x, y1, x, y2, 'dw-dim') + arrow(x, Math.min(y1, y2), 0, -1) + arrow(x, Math.max(y1, y2), 0, 1);
    var cy = (y1 + y2) / 2, tx = x - px(5);
    var ex = { transform: 'rotate(-90 ' + f(tx) + ' ' + f(cy) + ')' };
    if (key) ex['data-dim'] = key;
    s += text(tx, cy, label, key ? 'dw-num dw-edit' : 'dw-num', ex);
    return s;
  }
  function ground(x0, x1) {
    var s = line(x0, 0, x1, 0, 'dw-ground'), step = px(9);
    for (var x = x0 + step; x < x1; x += step) s += line(x, 0, x - step * 0.8, step * 0.8, 'dw-thin');
    return s;
  }

  // ---------- Nośność blachy T55 (Pruszyński T-55P, grubość 0,50 mm, schemat negatyw) - tabele z kalkulatora ----------
  var SPANS = [1.00, 1.25, 1.50, 1.75, 2.00, 2.25, 2.50, 2.75, 3.00, 3.25, 3.50, 3.75, 4.00, 4.25, 4.50, 4.75, 5.00, 5.25, 5.50, 5.75, 6.00];
  var T55 = {
    1: { sgn: [6.27, 5.02, 4.18, 3.59, 2.83, 2.23, 1.81, 1.50, 1.26, 1.07, 0.92, 0.80, 0.71, 0.63, 0.56, 0.50, 0.45, 0.41, 0.37, 0.34, 0.31],
         d200: [6.27, 5.02, 4.18, 3.23, 2.24, 1.61, 1.20, 0.92, 0.72, 0.58, 0.47, 0.38, 0.32, 0.27, 0.23, 0.20, 0.17, 0.15, 0.13, 0.11, 0.10] },
    2: { sgn: [5.55, 4.03, 3.07, 2.43, 1.98, 1.64, 1.39, 1.19, 1.03, 0.91, 0.80, 0.72, 0.64, 0.58, 0.53, 0.48, 0.44, 0.40, 0.36, 0.33, 0.31],
         d200: [5.55, 4.03, 3.07, 2.43, 1.98, 1.64, 1.39, 1.19, 1.03, 0.91, 0.80, 0.72, 0.64, 0.58, 0.53, 0.47, 0.41, 0.36, 0.31, 0.27, 0.24] },
    3: { sgn: [6.59, 4.80, 3.67, 2.92, 2.38, 1.98, 1.68, 1.44, 1.25, 1.10, 0.97, 0.87, 0.78, 0.71, 0.64, 0.58, 0.54, 0.49, 0.45, 0.42, 0.38],
         d200: [6.59, 4.80, 3.67, 2.92, 2.38, 1.98, 1.68, 1.44, 1.25, 1.02, 0.84, 0.70, 0.59, 0.50, 0.43, 0.37, 0.32, 0.28, 0.24, 0.21, 0.19] }
  };
  // obciążenia jak w kalkulatorze: dach 2°, śnieg 0,9 kN/m2, wiatr 0,30 kN/m2, blacha 0,50 mm + filc
  var G = (0.049 * 1000 / 9.81 + 0.4) * 9.81 / 1000;
  var QD = 1.35 * G + 1.5 * 0.8 * 0.9 + 0.9 * 0.30, QK = G + 0.8 * 0.9;
  var spanCache = {};
  function sheetMaxSpan(ns) { // największy rozstaw poprzeczek [m], jaki wytrzyma blacha przy ns przęsłach
    var key = Math.min(ns, 3);
    if (spanCache[key] != null) return spanCache[key];
    var t = T55[key], best = 0;
    for (var s = 1.0; s <= 6.001; s += 0.05) {
      var i = 0; while (i < SPANS.length - 2 && SPANS[i + 1] < s) i++;
      var x0 = SPANS[i], x1 = SPANS[i + 1], fr = (s - x0) / (x1 - x0);
      var sgn = t.sgn[i] + (t.sgn[i + 1] - t.sgn[i]) * fr, d = t.d200[i] + (t.d200[i + 1] - t.d200[i]) * fr;
      if (sgn >= QD && d >= QK) best = s; else break;
    }
    return (spanCache[key] = best);
  }

  // ---------- Dobór profilu belek dachu - logika kalkulatora (sklad_profili v8): belka swobodnie podparta,
  // nośność Wx przy fy = 235 MPa i ugięcie L/200 (obciążenie charakterystyczne). Profile zamknięte EN 10219
  // (kwadratowe i prostokątne, stojąco). Najmniej: 100 x 100 x 2 - z niego robimy wszystkie belki standardowo. ----------
  var PROFS = [['20 x 20 x 2',1.08,0.72,0.72],['25 x 25 x 2',1.39,1.23,1.54],['20 x 20 x 3',1.48,0.88,0.88],['40 x 20 x 2',1.7,2.09,4.18],['30 x 30 x 2',1.7,1.86,2.8],['25 x 25 x 3',1.95,1.56,1.95],['50 x 30 x 2',2.33,3.9,9.75],['40 x 40 x 2',2.33,3.54,7.07],['40 x 20 x 3',2.42,2.75,5.51],['30 x 30 x 3',2.42,2.45,3.67],['60 x 30 x 2',2.65,5.12,15.35],['60 x 40 x 2',2.96,6.24,18.72],['50 x 50 x 2',2.96,5.74,14.36],['50 x 30 x 3',3.36,5.32,13.3],['40 x 40 x 3',3.36,4.81,9.62],['80 x 40 x 2',3.59,9.48,37.9],['60 x 60 x 2',3.59,8.48,25.45],['60 x 30 x 3',3.84,7.06,21.18],['80 x 60 x 2',4.22,12.52,50.07],['100 x 40 x 2',4.22,13.25,66.23],['70 x 70 x 2',4.22,11.75,41.14],['60 x 40 x 3',4.31,8.69,26.06],['40 x 40 x 4',4.31,5.8,11.6],['50 x 50 x 3',4.31,7.98,19.94],['100 x 50 x 2',4.53,15.17,75.83],['100 x 60 x 2',4.84,17.09,85.44],['80 x 80 x 2',4.84,15.56,62.24],['80 x 40 x 3',5.25,13.37,53.47],['60 x 60 x 3',5.25,11.94,35.82],['90 x 90 x 2',5.47,19.9,89.55],['60 x 40 x 4',5.56,10.73,32.19],['50 x 50 x 4',5.56,9.83,24.56],['100 x 60 x 2.5',6.0,20.88,104.41],['100 x 100 x 2',6.1,24.77,123.86],['80 x 60 x 3',6.19,17.82,71.26],['100 x 40 x 3',6.19,18.85,94.25],['70 x 70 x 3',6.19,16.7,58.46],['100 x 50 x 3',6.66,21.67,108.37],['50 x 50 x 5',6.73,11.33,28.32],['80 x 40 x 4',6.82,16.74,66.95],['60 x 60 x 4',6.82,14.92,44.75],['100 x 60 x 3',7.13,24.5,122.48],['80 x 80 x 3',7.13,22.27,89.06],['100 x 100 x 2.5',7.57,30.39,151.96],['80 x 60 x 4',8.07,22.52,90.07],['100 x 40 x 4',8.07,23.81,119.07],['120 x 60 x 3',8.07,31.98,191.87],['70 x 70 x 4',8.07,21.08,73.76],['90 x 90 x 3',8.07,28.63,128.83],['60 x 60 x 5',8.3,17.45,52.35],['100 x 50 x 4',8.7,27.5,137.52],['120 x 80 x 3',9.02,38.82,232.94],['100 x 100 x 3',9.02,35.79,178.96],['100 x 60 x 4',9.33,31.19,155.96],['80 x 80 x 4',9.33,28.3,113.2],['70 x 70 x 5',9.87,24.91,87.18],['140 x 80 x 3',9.96,48.31,338.14],['120 x 60 x 4',10.59,40.94,245.62],['90 x 90 x 4',10.59,36.59,164.65],['100 x 50 x 5',10.65,32.69,163.44],['160 x 80 x 3',10.9,58.59,468.72],['120 x 120 x 3',10.9,52.52,315.09],['150 x 100 x 3',11.37,61.99,464.94],['100 x 60 x 5',11.44,37.2,186.02],['80 x 80 x 5',11.44,33.7,134.78],['120 x 80 x 4',11.84,49.91,299.47],['100 x 100 x 4',11.84,45.95,229.73],['140 x 140 x 3',12.78,72.44,507.09],['120 x 60 x 5',13.01,49.1,294.57],['90 x 90 x 5',13.01,43.82,197.18],['140 x 80 x 4',13.1,62.32,436.26],['80 x 80 x 6',13.46,38.49,153.96],['160 x 80 x 4',14.35,75.8,606.42],['120 x 120 x 4',14.35,67.86,407.16],['120 x 80 x 5',14.58,60.12,360.74],['100 x 100 x 5',14.58,55.27,276.36],['150 x 100 x 4',14.98,80.3,602.25],['140 x 80 x 5',16.15,75.35,527.43],['180 x 100 x 4',16.87,104.12,937.05],['140 x 140 x 4',16.87,94.04,658.27],['100 x 100 x 6',17.22,63.8,319.01],['160 x 80 x 5',17.72,91.91,735.26],['120 x 120 x 5',17.72,82.18,493.07],['200 x 100 x 4',18.12,121.33,1213.31],['150 x 150 x 4',18.12,108.73,815.44],['150 x 100 x 5',18.5,97.48,731.12],['160 x 160 x 4',19.38,124.48,995.85],['180 x 100 x 5',20.86,126.82,1141.34],['140 x 140 x 5',20.86,114.42,800.93],['160 x 80 x 6',20.99,106.94,855.49],['120 x 120 x 6',20.99,95.51,573.05],['150 x 100 x 6',21.93,113.57,851.79],['200 x 100 x 5',22.43,148.05,1480.51],['150 x 150 x 5',22.43,132.54,994.03],['200 x 120 x 5',24.0,167.06,1670.62],['160 x 160 x 5',24.0,151.98,1215.86],['180 x 100 x 6',24.76,148.24,1334.19],['140 x 140 x 6',24.76,133.62,935.31],['200 x 100 x 6',26.64,173.39,1733.85],['150 x 150 x 6',26.64,155.07,1163.01],['120 x 120 x 8',26.84,115.94,695.64],['180 x 180 x 5',27.14,194.89,1754.0],['200 x 120 x 6',28.53,195.96,1959.62],['160 x 160 x 6',28.53,178.11,1424.84],['200 x 200 x 5',30.28,243.13,2431.28],['140 x 140 x 8',31.86,164.68,1152.74],['180 x 180 x 6',32.3,229.01,2061.1],['200 x 100 x 8',34.38,214.62,2146.21],['150 x 150 x 8',34.38,192.4,1443.0],['250 x 150 x 6',36.06,314.66,3933.28],['200 x 200 x 6',36.06,286.32,2863.17],['200 x 120 x 8',36.89,244.01,2440.12],['160 x 160 x 8',36.89,221.94,1775.51],['180 x 180 x 8',41.91,287.73,2589.55],['150 x 150 x 10',41.94,226.44,1698.33],['250 x 150 x 8',46.94,397.68,4971.06],['200 x 200 x 8',46.94,362.04,3620.45],['200 x 200 x 10',57.64,433.48,4334.75]];   // [nazwa, kg/m, Wx cm3, Ix cm4], od najlżejszego
  var BASE_PROF = (function () { for (var q = 0; q < PROFS.length; q++) if (PROFS[q][0] === '100 x 100 x 2') return PROFS[q]; })();
  // q_trib: szerokość zbierania obciążenia [m], L: rozpiętość [mm]
  function beamProfile(trib, L) {
    var M = QD * trib * Math.pow(L / 1000, 2) / 8;                 // kNm
    var Wreq = M * 1e6 / 235 / 1000;                                 // cm3
    var Ireq = 5 * QK * trib * Math.pow(L, 3) * 200 / (384 * 210000) / 1e4;   // cm4
    if (BASE_PROF[2] >= Wreq && BASE_PROF[3] >= Ireq) return BASE_PROF;
    for (var q = 0; q < PROFS.length; q++) if (PROFS[q][2] >= Wreq && PROFS[q][3] >= Ireq) return PROFS[q];
    return PROFS[PROFS.length - 1];
  }
  // belki dachu: poprzeczki (między rzędami podłużnic) i podłużnice w osiach środkowych słupów przednich
  function roofBeams(st) {
    var out = [], step = Lmax() / (st.n - 1) / 1000, gap = S.w / (st.fx.length - 1), q;   // step [m], gap [mm]
    for (q = 0; q < st.n; q++) {
      var trib = (q === 0 || q === st.n - 1) ? step / 2 : step, p = beamProfile(trib, gap);
      out.push({ kind: 'cross', prof: p, len: st.purlinLen, kg: p[1] * st.purlinLen / 1000 });
    }
    st.rows.forEach(function (r) {
      var p = (r.x === 0 || r.x === S.w) ? BASE_PROF : beamProfile(gap / 1000, r.len);   // boczne leżą na słupach co 2,2 m
      out.push({ kind: 'long', prof: p, len: r.len, kg: p[1] * r.len / 1000 });
    });
    return out;
  }
  // stal ponad standard (gdyby wszystko było ze 100 x 100 x 2), kg
  function extraSteel(st) {
    var m = 0; roofBeams(st).forEach(function (b) { m += b.kg - BASE_PROF[1] * b.len / 1000; }); return m;
  }
  function beamNames(st, kind) {
    var seen = {}, out = [];
    roofBeams(st).forEach(function (b) { if (b.kind === kind && !seen[b.prof[0]]) { seen[b.prof[0]] = 1; out.push(b.prof[0]); } });
    return out.join(' / ') + ' mm';
  }

  // ---------- Konstrukcja: rzędy słupów, słupy, poprzeczki - wszystko liczone z wymiarów ----------
  function Lmax() { return Math.max(S.l, S.lr); }
  function Lmin() { return Math.min(S.l, S.lr); }
  function structure() {
    var W = S.w, i;
    var nF = Math.max(2, Math.ceil(W / FRONT_MAX - 1e-9) + 1), nB = Math.max(2, Math.ceil(W / BACK_MAX - 1e-9) + 1);
    function edge(nn) { var xs = []; for (var q = 0; q < nn; q++) xs.push(W * q / (nn - 1)); return xs; }
    function sideYs(len) { var np = Math.max(2, Math.ceil(len / SIDE_MAX - 1e-9) + 1), ys = []; for (var q = 0; q < np; q++) ys.push(len * q / (np - 1)); return ys; }
    // pomieszczenie gospodarcze: dodatkowy rząd słupów w odległości D od tyłu; boki dzielone osobno przed nim i w nim
    var D = shedD();
    function sideWithShed(len) {
      if (!D) return sideYs(len);
      var ys = sideYs(len - D);
      sideYs(D).slice(1).forEach(function (y) { ys.push(len - D + y); });
      return ys;
    }
    var fx = edge(nF), bx = edge(nB), leftYs = sideWithShed(S.l), rightYs = sideWithShed(S.lr), posts = [];
    leftYs.forEach(function (y) { posts.push({ x: 0, y: y }); });
    rightYs.forEach(function (y) { posts.push({ x: W, y: y }); });
    for (i = 1; i < nF - 1; i++) posts.push({ x: fx[i], y: 0 });
    for (i = 1; i < nB - 1; i++) posts.push({ x: bx[i], y: yBack(bx[i]) });
    if (D) for (i = 1; i < nB - 1; i++) posts.push({ x: bx[i], y: yBack(bx[i]) - D });
    // podłużnice: po bokach oraz w osiach słupów przednich (podpierają poprzeczki)
    var rows = [{ x: 0, len: S.l }];
    for (i = 1; i < nF - 1; i++) rows.push({ x: fx[i], len: yBack(fx[i]) });
    rows.push({ x: W, len: S.lr });
    var n = 2, lm = Lmax();
    while (n < 40 && lm / (n - 1) / 1000 > sheetMaxSpan(Math.max(1, n - 1)) + 1e-9) n++;
    var longLen = 0;
    rows.forEach(function (r) { longLen += r.len; });
    var st = { fx: fx, bx: bx, leftYs: leftYs, rightYs: rightYs, posts: posts, nPosts: posts.length, rows: rows, n: n, longLen: longLen,
               purlinLen: Math.sqrt(W * W + (S.lr - S.l) * (S.lr - S.l)), D: D };
    st.spans = spans(st);
    st.closed = closedSpans(st);
    return st;
  }
  function yBack(x) { return S.l + (S.lr - S.l) * x / S.w; }        // odległość tylnej krawędzi od przodu w przekroju x
  function roofTop(y) { return S.h - DROP_RATIO * y; }                // górna krawędź blachy w odległości y od przodu
  function shedD() { return S.opt.shed ? Math.max(1000, Math.min(S.sd, Lmin() - 1000)) : 0; }
  function Luse() { return Lmin() - (shedD() ? shedD() + POST : 0); } // długość wolna dla aut

  // ---------- Przęsła obwodu (między słupami): tu stawiamy ściany, bramy, drzwi ----------
  // side: L lewy bok, R prawy bok, F przód, B tył, S ściana pomieszczenia gospodarczego od strony wiaty
  function spans(st) {
    var out = [], D = st.D, i;
    function add(id, side, a, b, shed) { out.push({ id: id, side: side, a: a, b: b, shed: !!shed }); }
    for (i = 0; i < st.leftYs.length - 1; i++) add('L' + i, 'L', [0, st.leftYs[i]], [0, st.leftYs[i + 1]], D && st.leftYs[i] >= S.l - D - 1);
    for (i = 0; i < st.rightYs.length - 1; i++) add('R' + i, 'R', [S.w, st.rightYs[i]], [S.w, st.rightYs[i + 1]], D && st.rightYs[i] >= S.lr - D - 1);
    for (i = 0; i < st.fx.length - 1; i++) add('F' + i, 'F', [st.fx[i], 0], [st.fx[i + 1], 0]);
    for (i = 0; i < st.bx.length - 1; i++) add('B' + i, 'B', [st.bx[i], yBack(st.bx[i])], [st.bx[i + 1], yBack(st.bx[i + 1])], D);
    if (D) for (i = 0; i < st.bx.length - 1; i++) add('S' + i, 'S', [st.bx[i], yBack(st.bx[i]) - D], [st.bx[i + 1], yBack(st.bx[i + 1]) - D], true);
    return out;
  }
  // które przęsła są zamknięte i czym: wall (przęsło żaluzjowe), gate (brama segmentowa), door (ściana z drzwiami)
  function closedSpans(st) {
    var out = [], o = S.opt, doorDone = false;
    st.spans.forEach(function (sp) {
      var kind = null;
      if (sp.shed) {
        kind = 'wall';
        if (sp.side === 'L' && !doorDone && Math.abs(sp.b[1] - sp.a[1]) >= DOOR_W + 2 * POST) { kind = 'door'; doorDone = true; }
      } else if (o.garage) kind = sp.side === 'F' ? 'gate' : 'wall';
      else if (o.walls && S.walls[sp.id]) kind = 'wall';
      if (kind) out.push({ sp: sp, kind: kind });
    });
    return out;
  }
  // przęsła, na których można dodać / usunąć ścianę plusem
  function wallSpans(st) {
    if (!S.opt.walls || S.opt.garage) return [];
    return st.spans.filter(function (sp) { return !sp.shed; });
  }

  // ---------- Pojazdy: sedan, SUV, kamper (wymiary orientacyjne, mm) ----------
  var CARS = {
    sedan:  { l: 4600, w: 1800, h: 1450, name: 'sedan' },
    suv:    { l: 4800, w: 1950, h: 1750, name: 'SUV' },
    kamper: { l: 7000, w: 2300, h: 2900, name: 'kamper' }
  };
  var CLEAR = 450;   // zapas po bokach auta (drzwi, wjazd); przy ciasnym przęśle auto stoi pośrodku z mniejszym zapasem
  function carsOnBaysFor(c, st) { // środki aut danego typu w każdym przęśle między słupami przednimi
    var xs = [];
    for (var j = 0; j < st.fx.length - 1; j++) {
      var x0 = st.fx[j], x1 = st.fx[j + 1], avail = x1 - x0 - POST;
      var n = Math.max(0, Math.floor((avail - CLEAR) / (c.w + CLEAR)));
      if (n === 0 && avail >= c.w + 200) n = 1;   // ciasno, ale auto się mieści
      var gap = (avail - n * c.w) / (n + 1);
      for (var i = 0; i < n; i++) xs.push(x0 + POST / 2 + gap + c.w / 2 + i * (c.w + gap));
    }
    return xs;
  }
  // pojazd pokazujemy tylko, gdy mieści się w wiacie (długość, wysokość pod dachem, szerokość przęsła); bez ostrzeżeń
  function carOK(t, st) {
    var c = CARS[t];
    return !!c && Luse() >= c.l && S.h - PROF - BEAM >= c.h + 100 && carsOnBaysFor(c, st).length > 0;
  }
  function activeCar(st) { return carOK(S.car, st) ? S.car : null; }

  var FRONT = {
    sedan:  [[-900, 330], [-905, 560], [-890, 760], [-840, 850], [-700, 900], [-610, 1180], [-560, 1370], [-480, 1440], [480, 1440], [560, 1370], [610, 1180], [700, 900], [840, 850], [890, 760], [905, 560], [900, 330]],
    suv:    [[-975, 360], [-980, 650], [-960, 940], [-900, 1020], [-790, 1070], [-730, 1500], [-680, 1700], [-600, 1750], [600, 1750], [680, 1700], [730, 1500], [790, 1070], [900, 1020], [960, 940], [980, 650], [975, 360]],
    kamper: [[-1150, 380], [-1150, 1250], [-1120, 2700], [-1060, 2860], [-950, 2900], [950, 2900], [1060, 2860], [1120, 2700], [1150, 1250], [1150, 380]]
  };
  var SIDE = {
    sedan:  [[0, 330], [-10, 620], [60, 760], [420, 850], [1150, 930], [1700, 1360], [1950, 1440], [3250, 1440], [3700, 1260], [4050, 1020], [4480, 960], [4600, 820], [4600, 330]],
    suv:    [[0, 360], [-10, 820], [80, 980], [500, 1050], [1250, 1120], [1700, 1660], [1900, 1750], [4550, 1750], [4720, 1600], [4800, 1300], [4800, 360]],
    kamper: [[0, 380], [-10, 900], [150, 1050], [700, 1150], [1150, 2100], [1200, 2420], [100, 2500], [150, 2900], [6900, 2900], [7000, 2800], [7000, 380]]
  };
  var WHEEL = { sedan: [[900, 330], [3700, 330]], suv: [[950, 360], [3850, 360]], kamper: [[1200, 380], [4700, 380]] };
  function poly(pts, ox, cls, extra) {
    var a = { d: 'M' + pts.map(function (p) { return f(ox + p[0]) + ' ' + f(-p[1]); }).join('L') + 'Z', 'class': cls };
    for (var e in extra || {}) a[e] = extra[e];
    return el('path', a);
  }
  function carFront(cx, type, cls) {
    type = type || S.car; cls = cls || 'dw-car';
    var c = CARS[type], s = poly(FRONT[type], cx, cls), tw = c.w * 0.13, tx = c.w * 0.36, th = WHEEL[type][0][1];
    if (cls === 'dw-car') {
      s += rect(cx - tx - tw / 2, -th, tw, th, cls) + rect(cx + tx - tw / 2, -th, tw, th, cls);
      var wz = type === 'kamper' ? 1500 : c.h * 0.66;
      s += line(cx - c.w * 0.36, -wz, cx + c.w * 0.36, -wz, cls);
      s += rect(cx - c.w * 0.42, -c.h * 0.45, c.w * 0.14, c.h * 0.06, cls) + rect(cx + c.w * 0.28, -c.h * 0.45, c.w * 0.14, c.h * 0.06, cls);
    }
    return s;
  }
  function carSide(x0, type) {
    type = type || S.car;
    var s = poly(SIDE[type], x0, 'dw-car');
    WHEEL[type].forEach(function (w) { s += el('circle', { cx: x0 + w[0], cy: -w[1], r: w[1], 'class': 'dw-car' }) + el('circle', { cx: x0 + w[0], cy: -w[1], r: w[1] * 0.45, 'class': 'dw-car' }); });
    return s;
  }
  function carOptions(cx, active) {
    var s = '';
    ['kamper', 'suv', 'sedan'].forEach(function (t) {
      if (t === active) return;
      s += '<g class="dw-car-opt" data-car="' + t + '"><title>' + CARS[t].name + ' - kliknij, aby dopasować wiatę</title>' + carFront(cx, t, 'dw-car-ghost') + '</g>';
    });
    return s;
  }
  function setCar(t) {
    if (!CARS[t]) return;
    var c = CARS[t], st0 = structure(), cur = activeCar(st0), n = cur ? Math.max(1, carsOnBaysFor(CARS[cur], st0).length) : 1;
    S.car = t;
    var needW = n * c.w + (n + 1) * CLEAR + POST, needL = c.l + 400, needH = c.h + PROF + BEAM + 300;
    S.w = clampDim('w', Math.max(S.w, Math.ceil(needW / STEP) * STEP));
    S.l = clampDim('l', Math.max(S.l, Math.ceil(needL / STEP) * STEP));
    S.lr = clampDim('l', Math.max(S.lr, Math.ceil(needL / STEP) * STEP));
    S.h = clampDim('h', Math.max(S.h, Math.ceil(needH / STEP) * STEP));
    touched = true; draw();
  }

  // ---------- Skala wspólna dla A, B i C ----------
  var E = 8000;
  var frozen = null; // podczas przeciągania skala i kadry widoków stoją w miejscu
  var kForce = 0;    // skala wybrana przez dopasowanie do ramki (patrz fit())
  function widthK(wpx) {
    var lm = Lmax();
    return Math.min((wpx - 110 * u) / (S.w + 400), (wpx - 170 * u) / (lm + 400));
  }
  function scaleFor(wpx) {
    if (frozen) { k = frozen.k; E = frozen.E; u = frozen.u; return; }
    // telefon: arkusz pomniejszony ok. 2,5 raza - napisy wymiarów, odstępy i uchwyty odpowiednio większe (czytelne, łatwe do złapania palcem)
    u = document.documentElement.classList.contains('narrow') && !sheet.hasAttribute('data-app') ? Math.max(1, 0.85 / ZM()) : wpx < 520 ? 0.7 : 1;
    k = kForce || widthK(wpx);
    if (!kForce && wpx >= 400 && !(window.innerWidth >= 0 && sheet.clientHeight)) k = Math.min(k, Math.max(window.innerHeight, 560) * 0.57 / (Lmax() + 300));
    E = wpx / k;
  }

  // profil blachy trapezowej (przekrój) od x0 do x1, dół fali na wysokości z (oś y w dół)
  function trapez(x0, x1, z) {
    var d = 'M' + f(x0) + ' ' + f(-z), x = x0;
    while (x < x1) {
      var a = Math.min(x + PITCH * 0.35, x1), b = Math.min(a + PITCH * 0.1, x1), c = Math.min(b + PITCH * 0.45, x1), e2 = Math.min(c + PITCH * 0.1, x1);
      d += 'L' + f(a) + ' ' + f(-z) + 'L' + f(b) + ' ' + f(-(z + PROF)) + 'L' + f(c) + ' ' + f(-(z + PROF)) + 'L' + f(e2) + ' ' + f(-z);
      x = e2;
    }
    return path(d, 'dw-sheet');
  }

  // ---------- Ściany, bramy i drzwi na rysunkach ----------
  function zUnder(y) { return roofTop(y) - PROF - BEAM; }   // spód ramy dachu w odległości y od przodu
  // ściana w widoku z przodu / z boku: pozioma oś u0..u1, góra zt0 (przy u0) i zt1 (przy u1), lamele lub segmenty bramy
  function elevWall(u0, u1, zt0, zt1, kind, far) {
    var cls = far ? 'dw-wall-far' : (kind === 'gate' ? 'dw-gate' : 'dw-wall'), lc = far ? 'dw-slat-far' : 'dw-slat';
    var s = path('M' + f(u0) + ' 0L' + f(u1) + ' 0L' + f(u1) + ' ' + f(-zt1) + 'L' + f(u0) + ' ' + f(-zt0) + 'Z', cls);
    var step = kind === 'gate' ? GATE_SEG : SLAT, zm = Math.min(zt0, zt1);
    for (var z = step; z < zm - 20; z += step) s += line(u0, -z, u1, -z, lc);
    if (kind === 'door' && !far) {
      var uc = (u0 + u1) / 2;
      s += rect(uc - DOOR_W / 2, -DOOR_H, DOOR_W, DOOR_H, 'dw-door') + line(uc + DOOR_W / 2 - 120, -1000, uc + DOOR_W / 2 - 120, -1150, 'dw-line');
    }
    return s;
  }
  // ściana w rzucie z góry: pas w osi słupów między ich licami; drzwi = przerwa z łukiem skrzydła
  function planWall(sp, kind) {
    var ax = sp.a[0], ay = -sp.a[1], bx = sp.b[0], by = -sp.b[1], L = Math.hypot(bx - ax, by - ay);
    var dx = (bx - ax) / L, dy = (by - ay) / L, nx = -dy * WALL_T / 2, ny = dx * WALL_T / 2;
    function seg(t0, t1, cls) {
      var p0 = [ax + dx * t0, ay + dy * t0], p1 = [ax + dx * t1, ay + dy * t1];
      return path('M' + f(p0[0] + nx) + ' ' + f(p0[1] + ny) + 'L' + f(p1[0] + nx) + ' ' + f(p1[1] + ny) + 'L' + f(p1[0] - nx) + ' ' + f(p1[1] - ny) + 'L' + f(p0[0] - nx) + ' ' + f(p0[1] - ny) + 'Z', cls);
    }
    var t0 = POST / 2, t1 = L - POST / 2;
    if (kind === 'gate') return seg(t0, t1, 'dw-gate-p');
    if (kind !== 'door') return seg(t0, t1, 'dw-wall-p');
    var tm = L / 2, g0 = tm - DOOR_W / 2, g1 = tm + DOOR_W / 2, ox = sp.side === 'L' ? -1 : 1;
    var h = [ax + dx * g0, ay + dy * g0], e = [ax + dx * g1, ay + dy * g1], o = [h[0] + ox * DOOR_W, h[1]];
    return seg(t0, g0, 'dw-wall-p') + seg(g1, t1, 'dw-wall-p') +
      path('M' + f(h[0]) + ' ' + f(h[1]) + 'L' + f(o[0]) + ' ' + f(o[1]) + 'A' + f(DOOR_W) + ' ' + f(DOOR_W) + ' 0 0 ' + (ox < 0 ? 0 : 1) + ' ' + f(e[0]) + ' ' + f(e[1]), 'dw-thin');
  }
  // znacznik "+" (dodaj ścianę) albo "×" (usuń) na przęśle; r w jednostkach rysunku
  function plusMark(x, y, r, id, on) {
    var a = r * 0.5, d = on ? 'M' + f(x - a * 0.7) + ' ' + f(y - a * 0.7) + 'L' + f(x + a * 0.7) + ' ' + f(y + a * 0.7) + 'M' + f(x + a * 0.7) + ' ' + f(y - a * 0.7) + 'L' + f(x - a * 0.7) + ' ' + f(y + a * 0.7)
                            : 'M' + f(x - a) + ' ' + f(y) + 'L' + f(x + a) + ' ' + f(y) + 'M' + f(x) + ' ' + f(y - a) + 'L' + f(x) + ' ' + f(y + a);
    return '<g class="dw-plus' + (on ? ' on' : '') + '" data-span="' + id + '"><title>' + (on ? T('Usuń ścianę') : T('Dodaj ścianę')) + '</title>' +
      el('circle', { cx: x, cy: y, r: r }) + path(d, 'dw-plus-sign') + '</g>';
  }
  function toggleWall(id) {
    if (S.walls[id]) delete S.walls[id]; else S.walls[id] = true;
    touched = true; draw();
  }

  function vTop() { return -S.h - px(46); }
  function vBottom() { return FOOT_D + px(86); }

  // ---------- A: widok z przodu (główny). Wymiary: szerokość całkowita, wysokość, przęsło ----------
  function drawFront(svg, st) {
    var W = S.w, E0 = E, x0 = W / 2 - E0 / 2, top = vTop(), bottom = vBottom();
    var s = '', hb = S.h - PROF;
    s += ground(Math.max(x0 + px(4), -700), Math.min(x0 + E0 - px(4), W + 700));
    // ściany w głębi (tył, pomieszczenie gospodarcze) - za słupami i autami
    st.closed.forEach(function (c) {
      var sp = c.sp;
      if (sp.side !== 'B' && sp.side !== 'S') return;
      if (sp.side === 'B' && st.D) return;   // tylną ścianę zasłania ściana pomieszczenia
      s += elevWall(sp.a[0] + POST / 2, sp.b[0] - POST / 2, zUnder(sp.a[1]), zUnder(sp.b[1]), c.kind, true);
    });
    var front = {};
    st.posts.forEach(function (q) { var key = Math.round(q.x); if (!front[key] || q.y < front[key].y) front[key] = q; });
    Object.keys(front).forEach(function (key) {
      var q = front[key], zt = roofTop(q.y) - PROF - BEAM;
      s += rect(q.x - FOOT / 2, 0, FOOT, FOOT_D, 'dw-hidden');
      s += rect(q.x - POST / 2, -zt, POST, zt, 'dw-steel');
    });
    s += rect(-60, -hb, W + 120, BEAM, 'dw-steel-d');
    s += trapez(-60, W + 60, hb);
    var zm0 = roofTop(-60) + MASK_UP;
    s += rect(-60 - MASK_T, -zm0, W + 120 + 2 * MASK_T, MASK_H, 'dw-mask');
    var at = activeCar(st), xs = at ? carsOnBaysFor(CARS[at], st) : [];
    xs.forEach(function (cx) { s += carFront(cx, at); });
    // ściany i bramy z przodu - przed autami
    st.closed.forEach(function (c) {
      if (c.sp.side === 'F') s += elevWall(c.sp.a[0] + POST / 2, c.sp.b[0] - POST / 2, zUnder(0), zUnder(0), c.kind, false);
    });
    s += carOptions(xs.length ? xs[0] : (st.fx[0] + st.fx[1]) / 2, at);
    s += line(W / 2, -S.h - px(14), W / 2, FOOT_D + px(10), 'dw-axis');
    var yw = FOOT_D + px(34);
    if (st.fx.length > 2) { s += dimH(st.fx[0], st.fx[1], yw, FOOT_D, nf(st.fx[1] - st.fx[0])); yw += px(30); }
    s += dimH(0, W, yw, FOOT_D, nf(W), 'w');
    s += dimV(0, -S.h, -px(40), 0, nf(S.h), 'h');
    s += handle(W, yw, 'w') + handle(-px(40), -S.h, 'h');
    if (!touched) s += text(W + px(16), yw + px(4), T('przeciągnij'), 'dw-hint', { 'text-anchor': 'start' });
    return { body: s, vb: [x0, top, E0, bottom - top + (st.fx.length > 2 ? px(30) : 0)] };
  }

  // ---------- B: widok z lewej (na prawo od głównego): tył niżej po lewej, przód po prawej. x = Lmax - y ----------
  function drawSide(svg, st) {
    var lm = Lmax(), xl = -300 - px(80), xr = lm + 60 + px(80), x0 = (xl + xr) / 2 - E / 2, top = vTop(), bottom = vBottom();
    var s = '';
    function zr(x) { return roofTop(lm - x); }
    s += ground(Math.max(x0 + px(4), -900), Math.min(x0 + E - px(4), lm + 700));
    // ściany boku: prawy bok w głębi (za słupami), lewy bok z przodu (przed autami)
    function sideWall(c, far) {
      var y0 = c.sp.a[1], y1 = c.sp.b[1];
      return elevWall(lm - (y1 - POST / 2), lm - (y0 + POST / 2), zUnder(y1 - POST / 2), zUnder(y0 + POST / 2), c.kind, far);
    }
    st.closed.forEach(function (c) { if (c.sp.side === 'R') s += sideWall(c, true); });
    var seen = {};
    st.posts.forEach(function (q) {
      var key = Math.round(q.y);
      if (seen[key]) return; seen[key] = 1;
      var x = lm - q.y, zt = roofTop(q.y) - PROF - BEAM;
      s += rect(x - FOOT / 2, 0, FOOT, FOOT_D, 'dw-hidden');
      s += rect(x - POST / 2, -zt, POST, zt, 'dw-steel');
    });
    var xf = lm + 60, xb = -60;
    s += path('M' + f(0) + ' ' + f(-(zr(0) - PROF)) + 'L' + f(xf) + ' ' + f(-(zr(xf) - PROF)) + 'L' + f(xf) + ' ' + f(-(zr(xf) - PROF - BEAM)) + 'L' + f(0) + ' ' + f(-(zr(0) - PROF - BEAM)) + 'Z', 'dw-steel-d');
    s += path('M' + f(xb) + ' ' + f(-zr(xb)) + 'L' + f(xf) + ' ' + f(-zr(xf)) + 'L' + f(xf) + ' ' + f(-(zr(xf) - PROF)) + 'L' + f(xb) + ' ' + f(-(zr(xb) - PROF)) + 'Z', 'dw-sheet');
    var ma = xb, mb = xf + MASK_T;
    s += path('M' + f(ma) + ' ' + f(-(zr(ma) + MASK_UP)) + 'L' + f(mb) + ' ' + f(-(zr(mb) + MASK_UP)) + 'L' + f(mb) + ' ' + f(-(zr(mb) + MASK_UP - MASK_H)) + 'L' + f(ma) + ' ' + f(-(zr(ma) + MASK_UP - MASK_H)) + 'Z', 'dw-mask');
    var zg = zr(xb) - PROF, g0 = xb - GUT;
    if (S.opt.gut) {
      s += path('M' + f(xb) + ' ' + f(-(zg - 30)) + 'L' + f(xb) + ' ' + f(-(zg - 120)) + 'Q' + f(xb - GUT / 2) + ' ' + f(-(zg - 175)) + ' ' + f(g0) + ' ' + f(-(zg - 120)) + 'L' + f(g0) + ' ' + f(-(zg - 30)), 'dw-water');
      var p0 = -5 - PIPE;
      s += rect(p0, -(zg - 160), PIPE, zg - 160 - 230, 'dw-water');
      s += path('M' + f(p0 + PIPE) + ' ' + f(-230) + 'L' + f(p0 + PIPE) + ' ' + f(-140) + 'L' + f(p0 - 140) + ' ' + f(-140) + 'L' + f(p0 - 140) + ' ' + f(-210) + 'L' + f(p0) + ' ' + f(-210) + 'L' + f(p0) + ' ' + f(-230), 'dw-water');
    }
    var atS = activeCar(st);
    if (atS) s += carSide(lm - (Luse() - CARS[atS].l) / 2 - CARS[atS].l, atS);
    st.closed.forEach(function (c) { if (c.sp.side === 'L') s += sideWall(c, false); });
    // spadek wg ГОСТ 2.307 p. 5.42: znak (ostry kąt w stronę spadku) i wartość w procentach
    var xm = lm * 0.5, zm = zr(xm) + px(12), tw = px(12), th = px(4.5);
    s += path('M' + f(xm - px(30)) + ' ' + f(-zm) + 'L' + f(xm - px(30) + tw) + ' ' + f(-zm) + 'L' + f(xm - px(30) + tw) + ' ' + f(-(zm + th)) + 'Z', 'dw-thin');
    s += text(xm + px(2), -zm, Math.round(Math.atan(DROP_RATIO) * 180 / Math.PI) + '°', 'dw-num', { 'text-anchor': 'start' });
    var yd = FOOT_D + px(34);
    s += dimH(0, lm, yd, FOOT_D, nf(lm), 'lmax');
    // wysokości przy dachu ze spadkiem: z tyłu (niżej, przy rynnie) i z przodu (wyżej)
    var hRear = roofTop(lm), xdR = -250 - px(46), xdF = lm + 60 + px(40);
    s += dimV(0, -hRear, xdR, -60, nf(hRear));
    s += dimV(0, -S.h, xdF, lm + 60, nf(S.h), 'h');
    s += handle(lm, yd, 'lmax') + handle(xdF, -S.h, 'h');
    return { body: s, vb: [x0, top, E, bottom - top] };
  }

  // ---------- C: widok z góry (pod głównym). Przód u dołu (y = 0), tył z rynną u góry (y < 0) ----------
  function drawPlan(svg, st) {
    var W = S.w, lm = Lmax(), x0 = W / 2 - E / 2, top = -lm - 60 - GUT - px(40) - (st.bx.length > 2 ? px(34) : 0), bottom = 60 + px(24) + (st.fx.length > 2 ? px(34) : 0);
    var s = '', atP = activeCar(st), xs = atP ? carsOnBaysFor(CARS[atP], st) : [], i, j;
    function yb(x) { return -yBack(x); }
    // arkusze blachy T55P (szerokość użytkowa 940 mm), układ wzdłuż spadku
    for (var sx = SHEET_W; sx < W; sx += SHEET_W) s += line(sx, 0, sx, yb(sx), 'dw-seam');
    s += path('M-60 60L' + f(W + 60) + ' 60L' + f(W + 60) + ' ' + f(yb(W) - 60) + 'L-60 ' + f(yb(0) - 60) + 'Z', 'dw-line');
    var mT = MASK_T, xa = -60 - mT, xz = W + 60 + mT, yf2 = 60 + mT, L2 = MASK_LIP;
    s += path('M' + f(xa) + ' ' + f(yb(0) - 60) + 'L' + f(xa) + ' ' + f(yf2) + 'L' + f(xz) + ' ' + f(yf2) + 'L' + f(xz) + ' ' + f(yb(W) - 60) +
              'L' + f(xz - L2) + ' ' + f(yb(W) - 60) + 'L' + f(xz - L2) + ' ' + f(yf2 - L2) + 'L' + f(xa + L2) + ' ' + f(yf2 - L2) + 'L' + f(xa + L2) + ' ' + f(yb(0) - 60) + 'Z', 'dw-mask-lip');
    if (S.opt.gut) s += path('M-60 ' + f(yb(0) - 60) + 'L' + f(W + 60) + ' ' + f(yb(W) - 60) + 'L' + f(W + 60) + ' ' + f(yb(W) - 60 - GUT) + 'L-60 ' + f(yb(0) - 60 - GUT) + 'Z', 'dw-water');
    if (st.D) s += text(W / 2, -(yBack(W / 2) - st.D / 2) + px(4), 'pom. gospodarcze', 'dw-text');
    // samochody
    if (atP) xs.forEach(function (cx) {
      var c = CARS[atP], y0 = (Luse() - c.l) / 2, hw = c.w / 2;
      s += rect(cx - hw, -(y0 + c.l), c.w, c.l, 'dw-car', { rx: atP === 'kamper' ? 120 : 260 });
      s += path('M' + f(cx - hw * 0.8) + ' ' + f(-(y0 + c.l * 0.38)) + 'Q' + f(cx) + ' ' + f(-(y0 + c.l * 0.4)) + ' ' + f(cx + hw * 0.8) + ' ' + f(-(y0 + c.l * 0.38)), 'dw-car');
      if (atP !== 'kamper') s += path('M' + f(cx - hw * 0.8) + ' ' + f(-(y0 + c.l * 0.8)) + 'Q' + f(cx) + ' ' + f(-(y0 + c.l * 0.83)) + ' ' + f(cx + hw * 0.8) + ' ' + f(-(y0 + c.l * 0.8)), 'dw-car');
    });
    // rama pod blachą (linie niewidoczne): rzędy podłużnic i poprzeczki liczone z nośności blachy
    st.rows.forEach(function (r) { s += rect(r.x - POST / 2, -r.len, POST, r.len, 'dw-hidden'); });
    for (i = 0; i < st.n; i++) {
      var t = i / (st.n - 1), ya = -t * S.l, yb2 = -t * S.lr;
      s += path('M0 ' + f(ya - POST) + 'L' + f(W) + ' ' + f(yb2 - POST) + 'L' + f(W) + ' ' + f(yb2) + 'L0 ' + f(ya) + 'Z', 'dw-hidden');
    }
    // słupy
    st.posts.forEach(function (q) { s += rect(q.x - POST / 2, -q.y - POST / 2, POST, POST, 'dw-post'); });
    // ściany, bramy, drzwi
    st.closed.forEach(function (c) { s += planWall(c.sp, c.kind); });
    s += line(W / 2, 60 + px(10), W / 2, yb(W / 2) - 60 - GUT - px(10), 'dw-axis');
    // wymiary: odstępy między poprzeczkami (z lewej), między słupami (z prawej), przęsła (u góry i u dołu).
    // Jednakowe odstępy wg GOST 2.307 - jednym wymiarem z liczbą powtórzeń, np. "3×2033" zamiast trzech "2033".
    function groups(pos) {   // kolejne jednakowe odstępy łączymy w grupy [od, do, liczba, krok]
      var g = [], i2;
      for (i2 = 0; i2 < pos.length - 1; i2++) {
        var d = pos[i2 + 1] - pos[i2], last = g[g.length - 1];
        if (last && Math.abs(last[3] - d) < 1) { last[1] = pos[i2 + 1]; last[2]++; }
        else g.push([pos[i2], pos[i2 + 1], 1, d]);
      }
      return g;
    }
    function lab(gr) { return gr[2] > 1 ? gr[2] + '×' + nf(gr[3]) : nf(gr[3]); }
    var xl = -px(36), xr = W + px(36), purl = [];
    for (i = 0; i < st.n; i++) purl.push(i / (st.n - 1) * S.l);
    groups(purl).forEach(function (gr) { s += dimV(-gr[0], -gr[1], xl, 0, lab(gr)); });
    groups(st.rightYs).forEach(function (gr) { s += dimV(-gr[0], -gr[1], xr, W, lab(gr)); });
    if (st.bx.length > 2) {
      var ytop = yb(W / 2) - 60 - GUT - px(26);
      groups(st.bx).forEach(function (gr) { s += dimH(gr[0], gr[1], ytop, yb(gr[0]) - 60 - GUT, lab(gr)); });
    }
    if (st.fx.length > 2) {
      var ybot = 60 + px(26);
      groups(st.fx).forEach(function (gr) { s += dimH(gr[0], gr[1], ybot, 60, lab(gr)); });
    }
    s += handle(0, yb(0) - 60 - GUT - px(12), 'l') + handle(W, yb(W) - 60 - GUT - px(12), 'lr') + handle(W, -Math.min(S.lr, 1e9) / 2, 'w');
    if (S.l !== S.lr) {
      s += dimV(-0, -S.l, xl - px(34), 0, nf(S.l));
      s += dimV(0, -S.lr, xr + px(34), W, nf(S.lr));
    }
    // głębokość pomieszczenia gospodarczego - wymiar z uchwytem
    if (st.D) {
      var xs2 = xl - px(S.l !== S.lr ? 68 : 34);
      s += dimV(-(S.l - st.D), -S.l, xs2, 0, nf(st.D), 'sd') + handle(xs2, -(S.l - st.D), 'sd');
    }
    // plusy: dodaj / usuń ścianę w przęśle
    // (lekko do środka wiaty, żeby nie wchodziły na uchwyty i wymiary na zewnątrz)
    var r = px(9), IN = { L: [1, 0], R: [-1, 0], F: [0, -1], B: [0, 1] };
    wallSpans(st).forEach(function (sp) {
      var o = IN[sp.side];
      s += plusMark((sp.a[0] + sp.b[0]) / 2 + o[0] * r * 1.8, -(sp.a[1] + sp.b[1]) / 2 + o[1] * r * 1.8, r, sp.id, !!S.walls[sp.id]);
    });
    return { body: s, vb: [x0, top, E, bottom - top] };
  }

  // ---------- D: aksonometria obracana myszą / palcem, przybliżana kółkiem - tylko w swoim oknie ----------
  var ISO = { th: 220, ph: 30, zoom: 1 };   // start: widok z przodu-lewej (bramy, drzwi pomieszczenia)
  function drawIso(st) {
    var W = S.w, lm = Lmax(), t = ISO.th * Math.PI / 180, ph = ISO.ph * Math.PI / 180;
    var ct = Math.cos(t), sn = Math.sin(t), cp = Math.cos(ph), sp = Math.sin(ph), cx0 = W / 2, cy0 = lm / 2;
    function R(p) { var x = p[0] - cx0, y = p[1] - cy0; return [x * ct - y * sn, x * sn + y * ct, p[2]]; }
    function scr(p) { var r = R(p); return [r[0], r[1] * sp - r[2] * cp]; }
    function depth(p) { var r = R(p); return r[1] * cp + r[2] * sp; }
    var minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
    function P(p) { var q = scr(p); minX = Math.min(minX, q[0]); maxX = Math.max(maxX, q[0]); minY = Math.min(minY, q[1]); maxY = Math.max(maxY, q[1]); return f(q[0]) + ' ' + f(q[1]); }
    var faces = [];
    function face(pts, cls, center, extra) {
      var a = pts[0], b = pts[1], c = pts[2];
      var uu = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], vv = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
      var n = [uu[1] * vv[2] - uu[2] * vv[1], uu[2] * vv[0] - uu[0] * vv[2], uu[0] * vv[1] - uu[1] * vv[0]];
      var fc = [0, 0, 0]; pts.forEach(function (p) { fc[0] += p[0] / pts.length; fc[1] += p[1] / pts.length; fc[2] += p[2] / pts.length; });
      if (n[0] * (fc[0] - center[0]) + n[1] * (fc[1] - center[1]) + n[2] * (fc[2] - center[2]) < 0) n = [-n[0], -n[1], -n[2]];
      var nr = R([n[0] + cx0, n[1] + cy0, n[2]]);
      if (nr[1] * cp + nr[2] * sp <= 0) return;
      faces.push({ d: depth(fc), pts: pts, cls: cls, extra: extra });
    }
    function prism(bottom, top, cls, topCls, topExtra) {
      var c = [0, 0, 0]; bottom.concat(top).forEach(function (p) { c[0] += p[0] / 8; c[1] += p[1] / 8; c[2] += p[2] / 8; });
      face(bottom, cls, c); face(top, topCls || cls, c, topExtra);
      for (var i = 0; i < 4; i++) { var j = (i + 1) % 4; face([bottom[i], bottom[j], top[j], top[i]], topCls || cls, c); }
    }
    function box(x0, y0, z0, x1, y1, z1, cls) {
      prism([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0]], [[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], cls);
    }
    function zu(y) { return roofTop(y) - PROF; }  // spód blachy
    // słupy
    st.posts.forEach(function (q) { box(q.x - POST / 2, q.y - POST / 2, 0, q.x + POST / 2, q.y + POST / 2, zu(q.y) - BEAM, 'dw-iso'); });
    // podłużnice w każdym rzędzie (rama pod blachą)
    st.rows.forEach(function (r) {
      var yy = r.len, xa = r.x - POST / 2, xb = r.x + POST / 2;
      prism([[xa, 0, zu(0) - BEAM], [xb, 0, zu(0) - BEAM], [xb, yy, zu(yy) - BEAM], [xa, yy, zu(yy) - BEAM]],
            [[xa, 0, zu(0)], [xb, 0, zu(0)], [xb, yy, zu(yy)], [xa, yy, zu(yy)]], 'dw-iso');
    });
    // poprzeczki (liczba z nośności blachy T55), od lewego do prawego boku
    for (var i = 0; i < st.n; i++) {
      var tt = i / (st.n - 1), ya = tt * S.l, yb2 = tt * S.lr;
      prism([[0, ya, zu(ya) - BEAM], [W, yb2, zu(yb2) - BEAM], [W, yb2 + POST, zu(yb2 + POST) - BEAM], [0, ya + POST, zu(ya + POST) - BEAM]],
            [[0, ya, zu(ya)], [W, yb2, zu(yb2)], [W, yb2 + POST, zu(yb2 + POST)], [0, ya + POST, zu(ya + POST)]], 'dw-iso');
    }
    // blacha trapezowa T55P (nieprzezroczysta): fale wzdłuż spadku na wierzchu, z przodu i z tyłu profil trapezowy
    var a = -60, x0 = -60, x1 = W + 60, yb0 = yBack(0) + 60, yb1 = yBack(W) + 60;
    function yE(x) { return yBack(x) + 60; }
    var ribs = [], rx;
    for (rx = x0; rx < x1; rx += PITCH) {
      [rx + PITCH * 0.45, rx + PITCH * 0.9].forEach(function (xr) {
        if (xr < x1) ribs.push([[xr, a, roofTop(a)], [xr, yE(xr), roofTop(yE(xr))]]);
      });
    }
    var rTop = [[x0, a, roofTop(a)], [x1, a, roofTop(a)], [x1, yb1, roofTop(yb1)], [x0, yb0, roofTop(yb0)]];
    var rBot = rTop.map(function (p) { return [p[0], p[1], p[2] - PROF]; });
    var rc = [W / 2, (a + (yb0 + yb1) / 2) / 2, roofTop(lm / 2) - PROF / 2];
    face(rTop, 'dw-iso-roof', rc, ribs); face(rBot, 'dw-iso-roof-u', rc);
    // boki i przód blachy zasłania maskownica - nie rysujemy ich (inaczej przy sortowaniu wychodzą na wierzch)
    // krawędź przednia i tylna: przekrój blachy trapezowej (fale co 188 mm, wysokość 55 mm)
    function wave(yf) {
      var zt = roofTop(yf), zb = zt - PROF, pts = [[x0, yf, zb]], x = x0;
      while (x < x1) {
        var p1 = Math.min(x + PITCH * 0.35, x1), p2 = Math.min(p1 + PITCH * 0.1, x1), p3 = Math.min(p2 + PITCH * 0.45, x1), p4 = Math.min(p3 + PITCH * 0.1, x1);
        pts.push([p1, yf, zb], [p2, yf, zt], [p3, yf, zt], [p4, yf, zb]); x = p4;
      }
      pts.push([x1, yf, zb]);
      return pts;
    }
    if (S.l === S.lr) face(wave(yb0), 'dw-iso-roof-e', rc);
    else face([rTop[2], rTop[3], rBot[3], rBot[2]], 'dw-iso-roof', rc);
    // maskownica po obwodzie dachu
    var mx0 = x0 - MASK_T, mx1 = x1 + MASK_T, my0 = a - MASK_T, LIP = MASK_LIP;
    function zt(y) { return roofTop(y) + MASK_UP; }
    function band(p, q, top) { face([[p[0], p[1], top(p[1])], [q[0], q[1], top(q[1])], [q[0], q[1], top(q[1]) - MASK_H], [p[0], p[1], top(p[1]) - MASK_H]], 'dw-iso-roof-m', rc); }
    function lip(pts) { face(pts.map(function (p) { return [p[0], p[1], zt(p[1])]; }), 'dw-iso-roof-m', rc); }
    band([mx0, my0], [mx1, my0], zt);                      // przód
    band([mx0, my0], [mx0, yb0], zt);                      // lewy bok
    band([mx1, my0], [mx1, yb1], zt);                      // prawy bok
    band([mx0, yb0], [mx1, yb1], function (y) { return roofTop(y) - PROF; });   // tył: pod blachą, rynna na zewnątrz
    lip([[mx0, my0], [mx1, my0], [mx1, my0 + LIP], [mx0, my0 + LIP]]);
    lip([[mx0, my0], [mx0 + LIP, my0], [mx0 + LIP, yb0], [mx0, yb0]]);
    lip([[mx1 - LIP, my0], [mx1, my0], [mx1, yb1], [mx1 - LIP, yb1]]);
    // rynna wzdłuż tylnej krawędzi i rura spustowa przy tylnym słupie
    var zg = roofTop(yb0) - PROF;
    if (S.opt.gut) {
      prism([[x0, yb0, zg - 120], [x1, yb1, zg - 120], [x1, yb1 + GUT, zg - 120], [x0, yb0 + GUT, zg - 120]],
            [[x0, yb0, zg - 20], [x1, yb1, zg - 20], [x1, yb1 + GUT, zg - 20], [x0, yb0 + GUT, zg - 20]], 'dw-iso-roof-gut');
      box(W - POST + 5, S.lr + 5, 150, W - 5, S.lr + 5 + PIPE, zg - 120, 'dw-iso-roof-gut');
    }
    // ściany, bramy, drzwi: płaska ściana w osi słupów, widoczna z obu stron (bez odrzucania tylnych ścian)
    st.closed.forEach(function (c) {
      var sp = c.sp, L = Math.hypot(sp.b[0] - sp.a[0], sp.b[1] - sp.a[1]), dx = (sp.b[0] - sp.a[0]) / L, dy = (sp.b[1] - sp.a[1]) / L;
      var A = [sp.a[0] + dx * POST / 2, sp.a[1] + dy * POST / 2], B = [sp.b[0] - dx * POST / 2, sp.b[1] - dy * POST / 2];
      var za = zu(A[1]) - BEAM, zb = zu(B[1]) - BEAM, step = c.kind === 'gate' ? GATE_SEG : SLAT, extra = [];
      for (var z = step; z < Math.min(za, zb) - 20; z += step) extra.push([[A[0], A[1], z], [B[0], B[1], z]]);
      if (c.kind === 'door') {
        var m = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2], h = DOOR_W / 2;
        var d0 = [m[0] - dx * h, m[1] - dy * h], d1 = [m[0] + dx * h, m[1] + dy * h];
        extra.push([[d0[0], d0[1], 0], [d0[0], d0[1], DOOR_H]], [[d0[0], d0[1], DOOR_H], [d1[0], d1[1], DOOR_H]], [[d1[0], d1[1], DOOR_H], [d1[0], d1[1], 0]]);
      }
      var pts = [[A[0], A[1], 0], [B[0], B[1], 0], [B[0], B[1], zb], [A[0], A[1], za]];
      var fc = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2, (za + zb) / 4];
      faces.push({ d: depth(fc), pts: pts, cls: c.kind === 'gate' ? 'dw-iso-gate' : 'dw-iso-wall', extra: extra });
    });
    var s = path('M' + [[0, 0, 0], [W, 0, 0], [W, S.lr, 0], [0, S.l, 0]].map(P).join('L') + 'Z', 'dw-hidden');
    // dach nieprzezroczysty: przy widoku z góry wszystko pod nim rysujemy wcześniej, dach na końcu (z dołu - odwrotnie)
    function isRoof(fc) { return fc.cls.indexOf('dw-iso-roof') === 0; }
    faces.sort(function (p, q) { return p.d - q.d; });
    // kolejność: konstrukcja -> sama blacha (wierzch/spód) -> maskownica, półki, krawędź blachy z tyłu, rynna (wg głębokości)
    // rynna jest pod dachem: gdy tył wiaty jest daleko od patrzącego, rysujemy ją przed blachą (dach ją zasłania)
    var backFar = depth([W / 2, lm, S.h]) < depth([W / 2, 0, S.h]);
    function isSheet(fc) { return fc.cls === 'dw-iso-roof' || fc.cls === 'dw-iso-roof-u'; }
    function under(fc) { return backFar && fc.cls === 'dw-iso-roof-gut'; }
    var sheetF = faces.filter(isSheet), roofF = faces.filter(function (fc) { return isRoof(fc) && !isSheet(fc) && !under(fc); }),
        restF = faces.filter(function (fc) { return !isRoof(fc) || under(fc); });
    faces = ISO.ph >= 0 ? restF.concat(sheetF, roofF) : sheetF.concat(roofF, restF);
    faces.forEach(function (fc) {
      s += path('M' + fc.pts.map(P).join('L') + 'Z', fc.cls);
      (fc.extra || []).forEach(function (ln) { s += path('M' + P(ln[0]) + 'L' + P(ln[1]), 'dw-seam'); });
    });
    // plusy na przęsłach (w połowie wysokości) - jak w widoku z góry
    var ps = wallSpans(st), rr = Math.max(maxX - minX, maxY - minY) * 0.022;
    ps.forEach(function (sp) {
      var q = scr([(sp.a[0] + sp.b[0]) / 2, (sp.a[1] + sp.b[1]) / 2, 1200]);
      s += plusMark(q[0], q[1], rr, sp.id, !!S.walls[sp.id]);
    });
    var m = Math.max(maxX - minX, maxY - minY) * 0.06, w0 = maxX - minX + 2 * m, h0 = maxY - minY + 2 * m;
    var zw = w0 / ISO.zoom, zh = h0 / ISO.zoom, cxv = (minX + maxX) / 2, cyv = (minY + maxY) / 2;
    return { body: s, vb: [cxv - zw / 2, cyv - zh / 2, zw, zh] };
  }
  function isoControls() {
    if (!svgD) return;
    var st = null, hint = document.querySelector('.iso-hint');
    function seen() { if (hint) { hint.remove(); hint = null; } }
    svgD.addEventListener('click', function (ev) {
      var pl = ev.target.closest('.dw-plus');
      if (pl) toggleWall(pl.getAttribute('data-span'));
    });
    svgD.addEventListener('pointerdown', function (ev) {
      if (ev.button || ev.target.closest('.dw-plus')) return;
      st = { x: ev.clientX, y: ev.clientY, th: ISO.th, ph: ISO.ph };
      try { svgD.setPointerCapture(ev.pointerId); } catch (e) {}
      svgD.classList.add('rotating');
    });
    svgD.addEventListener('pointermove', function (ev) {
      if (!st) return;
      ISO.th = st.th - (ev.clientX - st.x) * 0.5;
      ISO.ph = Math.max(-40, Math.min(70, st.ph + (ev.clientY - st.y) * 0.3));
      put(svgD, drawIso(structure())); seen();
    });
    function end() { st = null; svgD.classList.remove('rotating'); }
    svgD.addEventListener('pointerup', end);
    svgD.addEventListener('pointercancel', end);
    svgD.addEventListener('wheel', function (ev) {
      ev.preventDefault();
      ISO.zoom = Math.max(0.6, Math.min(4, ISO.zoom * Math.exp(-ev.deltaY * 0.0015)));
      put(svgD, drawIso(structure())); seen();
    }, { passive: false });
    svgD.addEventListener('dblclick', function () { ISO.th = 220; ISO.ph = 30; ISO.zoom = 1; put(svgD, drawIso(structure())); });
  }

  function put(svg, d) {
    if (frozen && frozen.vb[svg.id]) d.vb = frozen.vb[svg.id];
    svg.setAttribute('viewBox', d.vb.map(f).join(' '));
    svg.setAttribute('preserveAspectRatio', 'xMidYMid meet');
    svg.innerHTML = d.body;
  }
  function renderViews(wpx, st) {
    scaleFor(wpx);
    put(svgA, drawFront(svgA, st));
    put(svgB, drawSide(svgB, st));
    put(svgC, drawPlan(svgC, st));
  }
  // Największa skala, przy której wszystkie widoki mieszczą się w ramce (mierzone na żywo, bez stałych zapasów):
  // przy większych wymiarach skala sama maleje, przy standardowych rysunek jest jak największy.
  function viewsFit() {
    var fb = sheet.getBoundingClientRect();
    var views = sheet.querySelectorAll('.view'), i;
    for (i = 0; i < views.length; i++) if (views[i].getBoundingClientRect().bottom > fb.bottom - 1) return false;
    return true;
  }
  function fit(wpx, st) {
    var u0 = wpx < 520 ? 0.7 : 1, hi;
    if (svgD) svgD.style.maxHeight = '0px';   // aksonometria nie liczy się do wysokości rzędu
    u = u0; kForce = 0; hi = widthK(wpx);
    kForce = hi; renderViews(wpx, st);
    if (viewsFit()) return;
    var lo = hi * 0.12, mid, i;
    for (i = 0; i < 10; i++) {
      mid = (lo + hi) / 2; kForce = mid; renderViews(wpx, st);
      if (viewsFit()) lo = mid; else hi = mid;
    }
    kForce = lo; renderViews(wpx, st);
  }
  function draw() {
    // na telefonie widoki techniczne mogą być schowane - wtedy szerokość z pola rysunku
    var wpx = svgA.getBoundingClientRect().width / ZM() || svgA.parentNode.clientWidth || sheet.clientWidth;
    if (!wpx) return;
    var st = structure();
    // telefon (html.narrow): widoki jeden pod drugim, arkusz rośnie razem z nimi - skala tylko z szerokości
    var narrow = document.documentElement.classList.contains('narrow') && !sheet.hasAttribute('data-app');
    if (!frozen && !narrow && sheet.clientHeight) fit(wpx, st);
    else { kForce = 0; renderViews(wpx, st); }
    // 3D tak wysoki jak widok z góry; na telefonie widok z góry bywa schowany - wtedy 3D bez ograniczenia (z szerokości)
    var hC = svgC.getBoundingClientRect().height / ZM();
    if (svgD) { svgD.style.maxHeight = hC ? Math.round(hC) + 'px' : ''; put(svgD, drawIso(st)); }
    fillStamp(st);
    mobSync();
    if (typeof afterDraw === 'function') afterDraw();
  }

  // ---------- Tabliczka: parametry liczone z aktualnej konstrukcji ----------
  var PRICES = { '3000x6000': '16 500', '4000x6000': '17 605', '6000x6000': '21 949' }; // jedyne pewne ceny (brutto, bez fundamentów i montażu)
  // Masa stali - orientacyjnie: wszystkie profile 100 x 100 x 2 (ok. 6,15 kg/m), słupy = wysokość + ok. 25 cm pod kostką
  var KG_M = 6.15;
  function steelMass(st) {
    var m = KG_M * (st.nPosts * (S.h + EMBED) + st.longLen + st.n * st.purlinLen) / 1000 + extraSteel(st);
    return Math.round(m / 10) * 10;
  }
  // Blacha T55P 0,50 mm z filcem - jak w kalkulatorze (sklad_profili): 0,049 kN/m2 -> kg/m2 + filc 0,4 kg/m2;
  // powierzchnia blachy = rzut dachu (z okapami 60 mm) / cos spadku
  var SHEET_KG = 0.049 * 1000 / 9.81 + 0.4;
  function roofSheetArea() { return (S.w + 120) * ((S.l + S.lr) / 2 + 120) / Math.cos(Math.atan(DROP_RATIO)) / 1e6; }
  function sheetMass() { return Math.round(SHEET_KG * roofSheetArea() / 10) * 10; }
  // powierzchnia ścian (przęsła żaluzjowe, ściany pomieszczenia) między licami słupów, do spodu ramy dachu
  function wallArea(st) {
    var m2 = 0;
    st.closed.forEach(function (c) {
      if (c.kind === 'gate') return;
      var sp = c.sp, L = Math.hypot(sp.b[0] - sp.a[0], sp.b[1] - sp.a[1]) - POST;
      m2 += L * (zUnder(sp.a[1]) + zUnder(sp.b[1])) / 2 / 1e6;
    });
    return m2;
  }
  // ściany (przęsła żaluzjowe) z tej samej blachy 0,50 mm, bez filcu: ok. 5,0 kg/m2; bramy bez masy
  var WALL_KG = 0.049 * 1000 / 9.81;
  // maskownica: pas 35 cm po obwodzie dachu, z tej samej blachy co ściany
  function maskMass() {
    var per = 2 * (S.w + 120 + 2 * MASK_T) + (S.l + 120) + (S.lr + 120), lipLen = (S.w + 120 + 2 * MASK_T) + (S.l + 120) + (S.lr + 120);
    return WALL_KG * (per * MASK_H + lipLen * MASK_LIP) / 1e6;
  }
  // masa wiaty razem: konstrukcja stalowa + blacha dachu + ściany + maskownica
  function totalMass(st) {
    var m = KG_M * (st.nPosts * (S.h + EMBED) + st.longLen + st.n * st.purlinLen) / 1000 + extraSteel(st) + SHEET_KG * roofSheetArea() + WALL_KG * wallArea(st) + maskMass();
    return Math.round(m / 10) * 10;
  }
  function wallCount(st) { var n = 0; st.closed.forEach(function (c) { if (c.kind !== 'gate') n++; }); return n; }
  function m2f(v) { return v.toFixed(1).replace('.', ',') + ' m²'; }
  // Cena orientacyjna przy innych wymiarach: prosta dopasowana do trzech pewnych cen (zł = A + B * m2, metoda najmniejszych kwadratów),
  // ściany (przęsła żaluzjowe, ściany pomieszczenia i garażu) 550 zł/m2 (górna granica cen sekcji na rynku); bramy i drzwi - osobno
  var WALL_ZL = 550;
  // cena orientacyjna = prosta przez trzy pewne ceny (bez stali ponad standard) + stal ponad standard 100 x 100 x 2
  // (cięższe poprzeczki i podłużnice dobrane jak w kalkulatorze profili) po 15 zł netto za kg gotowej stali
  // (stal, ocynk, malowanie, spawanie) + VAT 23%. W cenie 6 x 6 m cięższe poprzeczki już są - odejmujemy je, zanim policzymy prostą.
  var STEEL_ZL_KG = 15 * 1.23;
  function baseExtraKg(k2) {
    var keep = { w: S.w, l: S.l, lr: S.lr, h: S.h, opt: S.opt }, d = k2.split('x');
    S.h = 2700; S.opt = {}; S.w = +d[0]; S.l = S.lr = +d[1];
    var kg = extraSteel(structure());
    S.w = keep.w; S.l = keep.l; S.lr = keep.lr; S.h = keep.h; S.opt = keep.opt;
    return kg;
  }
  var FIT = (function () {
    var pts = Object.keys(PRICES).map(function (k2) {
      var d = k2.split('x');
      return [d[0] * d[1] / 1e6, +PRICES[k2].replace(/\s/g, '') - baseExtraKg(k2) * STEEL_ZL_KG];
    });
    var mx = 0, my = 0, sxy = 0, sxx = 0;
    pts.forEach(function (p) { mx += p[0] / pts.length; my += p[1] / pts.length; });
    pts.forEach(function (p) { sxy += (p[0] - mx) * (p[1] - my); sxx += (p[0] - mx) * (p[0] - mx); });
    var b = sxy / sxx; return { a: my - b * mx, b: b };
  })();
  function baseFit(m2) { return FIT.a + FIT.b * m2; }
  function steelExtraZl(st) { return extraSteel(st) * STEEL_ZL_KG; }
  // najcięższy pojedynczy element dachu (kg); w 6 x 6 m to ok. 65 kg - do tej granicy dwie osoby, dalej dopłata
  var HEAVY_KG = 70, HEAVY2_KG = 150, HEAVY_ZL = 5000, HEAVY2_ZL = 10000;
  function heaviestKg(st) { var m = 0; roofBeams(st).forEach(function (b) { if (b.kg > m) m = b.kg; }); return m; }
  function zl(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' '); }
  // cena: dokładna dla rozmiaru bazowego bez dodatków, inaczej orientacyjna (z gwiazdką)
  function priceOf(st) {
    var extras = S.opt.shed || S.opt.garage || st.closed.length > 0;
    var exact = (S.h === 2700 && S.l === S.lr && st.fx.length === 2) ? PRICES[S.w + 'x' + S.l] : null;  // rozmiar bazowy
    if (exact && !extras) return { exact: true, text: exact + T(' zł brutto') };
    var m2 = S.w * (S.l + S.lr) / 2 / 1e6;
    var base = exact ? +exact.replace(/\s/g, '') : baseFit(m2) + steelExtraZl(st);
    var sum = base + WALL_ZL * wallArea(st), hv = heaviestKg(st);
    // duże wiaty: element cięższy niż w 6 x 6 m nie da się już spokojnie podnieść we dwóch - wolniejsza praca,
    // podnośnik, rusztowanie, dłuższy montaż. Pokazujemy tylko dolną granicę ceny ("powyżej"), zaokrągloną w dół do 5 000 zł.
    if (hv > HEAVY_KG) {
      sum += hv > HEAVY2_KG ? HEAVY2_ZL : HEAVY_ZL;
      return { exact: false, heavy: true, text: T('powyżej ') + zl(Math.floor(sum / 5000) * 5000) + ' zł*' };
    }
    return { exact: false, text: T('ok. ') + zl(Math.round(sum / 100) * 100) + ' zł*' };
  }
  function setK(key, v) { document.querySelectorAll('[data-k="' + key + '"]').forEach(function (e2) { e2.textContent = v; }); }
  function fillStamp(st) {
    var lm = Lmax(), dims = S.l === S.lr ? S.l : S.l + '/' + S.lr;
    var code = 'CA-01-W' + S.w + '×' + dims + '×' + S.h;
    setK('mass', 'ok. ' + totalMass(st) + ' kg');
    setK('sheet', 'ok. ' + sheetMass() + ' kg');
    var wa = wallArea(st), nw = wallCount(st);
    setK('walls', nw ? nw + T(' szt.') : '-');
    setK('area', m2f(S.w * (S.l + S.lr) / 2 / 1e6));
    var pq = priceOf(st), pr = pq.exact;
    setK('price', pq.text);
    var note = document.querySelector('[data-k="pricenote"]');
    if (note) { note.hidden = false; note.textContent = pr ? T('*Bez fundamentów i montażu.') : pq.heavy ? T('*Duża wiata: ciężkie belki dachu (ok. ') + Math.round(heaviestKg(st) / 5) * 5 + T(' kg jedna) - dokładną cenę podamy po pomiarze.') : T('*Cena orientacyjna.'); }
    var m2 = S.w * (S.l + S.lr) / 2 / 1e6;
    setK('permit', m2 <= 50 ? T('Do 50 m² bez pozwolenia i zgłoszenia**') : T('Powyżej 50 m² (') + m2f(m2) + T(') - zasady sprawdź w urzędzie**'));
    // Uwagi pod rysunkiem: opis aktualnej wiaty (to samo co w wycenie)
    var nW = 0, nG = 0, eq = [];
    st.closed.forEach(function (c) { if (c.sp.shed) return; if (c.kind === 'gate') nG++; else nW++; });
    if (st.D) eq.push(T('pomieszczenie gospodarcze z tyłu, głębokość ') + st.D + ' mm');
    if (S.opt.garage) eq.push(T('garaż (ściany z 3 stron, bramy: ') + nG + ')');
    else if (nW) eq.push(T('ściany z przęseł żaluzjowych: ') + nW);
    setK('n-dims', S.w + ' × ' + (S.l === S.lr ? S.l : S.l + '/' + S.lr) + ' × ' + S.h + ' mm');
    setK('n-area', m2f(S.w * (S.l + S.lr) / 2 / 1e6));
    setK('n-posts', st.nPosts + T(' szt.'));
    setK('n-purlins', st.n + ' szt. (' + beamNames(st, 'cross') + ')');
    var mid = st.rows.length > 2 ? beamNames({ rows: st.rows.slice(1, -1), n: 0, fx: st.fx, purlinLen: 0 }, 'long') : '';
    setK('n-longs', mid ? T(', podłużnica środkowa ') + mid : '');
    setK('n-gut', S.opt.gut ? T(', rynna i rura spustowa Ø90 za słupem') : T(', bez rynny'));
    setK('n-equip', eq.length ? eq.join(', ') : T('bez ścian'));
    document.querySelectorAll('.st-code, .g-extra span').forEach(function (e2) { e2.textContent = code; });
  }

  // ---------- Zmiana wymiarów: uchwyty i wpisanie liczby ----------
  var LIM = { w: [3000, 20000], l: [3000, 20000], h: [2200, 3600], sd: [1000, 5000] }, STEP = 100;
  var touched = false;
  function limOf(key) { return LIM[key === 'lr' || key === 'lmax' ? 'l' : key]; }
  function clampDim(key, v) { var L2 = limOf(key); v = Math.round(v / STEP) * STEP; return Math.min(L2[1], Math.max(L2[0], v)); }
  function handle(x, y, key) {
    var r = px(9), vert = key === 'h' || key === 'l' || key === 'lr' || key === 'sd', a = px(5.5), b = px(2.8), d;
    d = vert ? 'M' + f(x) + ' ' + f(y - a - b) + 'l' + f(-b) + ' ' + f(b) + 'h' + f(2 * b) + 'Z M' + f(x) + ' ' + f(y + a + b) + 'l' + f(-b) + ' ' + f(-b) + 'h' + f(2 * b) + 'Z'
             : 'M' + f(x - a - b) + ' ' + f(y) + 'l' + f(b) + ' ' + f(-b) + 'v' + f(2 * b) + 'Z M' + f(x + a + b) + ' ' + f(y) + 'l' + f(-b) + ' ' + f(-b) + 'v' + f(2 * b) + 'Z';
    return '<g class="dw-handle dw-handle-' + (vert ? 'v' : 'h') + '" data-dim="' + key + '"><title>przeciągnij</title>' + el('circle', { cx: x, cy: y, r: r }) + path(d, 'dw-handle-arrow') + '</g>';
  }
  function setDim(key, v) {
    v = clampDim(key, v);
    if (key === 'sd') v = Math.min(v, Lmin() - 1000);
    var before = JSON.stringify([S.w, S.l, S.lr, S.h, S.sd]);
    if (key === 'lmax') {
      if (S.lr > S.l) S.lr = v; else if (S.lr < S.l) S.l = v; else { S.l = v; S.lr = v; }
    } else if (key === 'l' || key === 'lr') {
      S[key] = v;
      if (Math.abs(S.l - S.lr) <= 150) { S.l = S.lr = v; }   // przyciąganie do prostokąta
    } else S[key] = v;
    if (JSON.stringify([S.w, S.l, S.lr, S.h, S.sd]) === before) return false;
    touched = true; draw(); return true;
  }
  // ---------- Telefon: gotowe rozmiary, wymiary z przyciskami -/+, rysunek techniczny po rozwinięciu ----------
  var mob = document.getElementById('mob');
  function mobSync() {
    document.querySelectorAll('[data-pre]').forEach(function (b) {
      var p = b.getAttribute('data-pre').split('x');
      b.setAttribute('aria-pressed', (S.w === +p[0] && S.l === +p[1] && S.lr === +p[1] && S.h === 2700) ? 'true' : 'false');
    });
    if (!mob) return;
    var v = { w: S.w, lmax: Lmax(), h: S.h };
    mob.querySelectorAll('[data-mdim]').forEach(function (i) { if (document.activeElement !== i) i.value = v[i.getAttribute('data-mdim')]; });
  }
  // gotowe rozmiary (telefon i pole "Rozmiary bazowe" obok rysunku): bazowa wysokość 2,7 m
  document.querySelectorAll('[data-pre]').forEach(function (b) {
    b.addEventListener('click', function () {
      var p = b.getAttribute('data-pre').split('x');
      S.w = +p[0]; S.l = S.lr = +p[1]; S.h = 2700; touched = true; draw();
    });
  });
  if (mob) {
    mob.addEventListener('click', function (ev) {
      var b = ev.target.closest('button'); if (!b || b.hasAttribute('data-pre')) return;
      if (b.hasAttribute('data-step')) {
        var a = b.getAttribute('data-step').split(':'), cur = a[0] === 'lmax' ? Lmax() : S[a[0]];
        setDim(a[0], cur + (+a[1]));
      }
    });
    mob.querySelectorAll('[data-mdim]').forEach(function (i) {
      i.addEventListener('change', function () { if (i.value) setDim(i.getAttribute('data-mdim'), +i.value); mobSync(); });
    });
    var tech = document.querySelector('.mob-tech');
    if (tech) tech.addEventListener('click', function () {
      var on = document.documentElement.classList.toggle('show-tech');
      tech.setAttribute('aria-expanded', on ? 'true' : 'false');
      tech.innerHTML = on ? T('Schowaj rysunek techniczny &#8593;') : T('Pokaż rysunek techniczny &#8595;');
      draw();
    });
    mobSync();
  }
  function svgPoint(svg, ev) { var p = svg.createSVGPoint(); p.x = ev.clientX; p.y = ev.clientY; return p.matrixTransform(svg.getScreenCTM().inverse()); }
  [svgA, svgB, svgC].forEach(function (svg) {
    var drag = null;
    svg.addEventListener('pointerdown', function (ev) {
      var h = ev.target.closest('.dw-handle');
      if (!h) return;
      ev.preventDefault();
      drag = h.getAttribute('data-dim');
      frozen = { k: k, E: E, u: u, vb: {} };
      [svgA, svgB, svgC].forEach(function (sv) { frozen.vb[sv.id] = sv.getAttribute('viewBox').split(' ').map(Number); });
      try { svg.setPointerCapture(ev.pointerId); } catch (e) {}
      document.documentElement.classList.add('dw-dragging');
    });
    svg.addEventListener('pointermove', function (ev) {
      if (!drag) return;
      var pt = svgPoint(svg, ev);
      if (drag === 'sd') setDim('sd', S.l + pt.y);
      else if (drag === 'h' || drag === 'l' || drag === 'lr') setDim(drag, -pt.y);
      else setDim(drag, pt.x);
    });
    function end() {
      if (!drag) return;
      drag = null; frozen = null;
      document.documentElement.classList.remove('dw-dragging');
      draw();
    }
    svg.addEventListener('pointerup', end);
    svg.addEventListener('pointercancel', end);
    svg.addEventListener('click', function (ev) {
      var pl = ev.target.closest('.dw-plus');
      if (pl) { toggleWall(pl.getAttribute('data-span')); return; }
      var opt = ev.target.closest('.dw-car-opt');
      if (opt) { setCar(opt.getAttribute('data-car')); return; }
      var t = ev.target.closest('.dw-edit');
      if (!t) return;
      var key = t.getAttribute('data-dim'), box = t.getBoundingClientRect(), host = svg.parentNode, hb = host.getBoundingClientRect();
      var inp = document.createElement('input'), lim = limOf(key);
      inp.type = 'number'; inp.className = 'dw-input'; inp.value = key === 'lmax' ? Lmax() : key === 'sd' ? shedD() : S[key]; inp.step = STEP; inp.min = lim[0]; inp.max = lim[1];
      inp.setAttribute('aria-label', { w: T('Szerokość, mm'), lmax: T('Długość, mm'), h: T('Wysokość, mm'), sd: T('Głębokość pomieszczenia, mm') }[key]);
      inp.style.left = (box.left - hb.left + box.width / 2) / ZM() + 'px';
      inp.style.top = (box.top - hb.top + box.height / 2) / ZM() + 'px';
      host.appendChild(inp); inp.focus(); inp.select();
      var done = false;
      function commit(ok) { if (done) return; done = true; if (ok && inp.value) setDim(key, +inp.value); inp.remove(); }
      inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') commit(true); if (e.key === 'Escape') commit(false); });
      inp.addEventListener('blur', function () { commit(true); });
    });
  });

  // ---------- Wyposażenie: pola wyboru obok rysunku ----------
  var OPTS = ['walls', 'gut', 'shed', 'garage'];
  var optBoxes = document.querySelectorAll('[data-opt]');
  function syncBoxes() {
    optBoxes.forEach(function (b) { b.checked = !!S.opt[b.getAttribute('data-opt')]; });
  }
  // rozwijane działy pola (wyposażenie, moduły, zadaszenia): po otwarciu sprawdzamy, czy pole mieści się w rysunku
  document.querySelectorAll('.cfg-sec').forEach(function (d) { d.addEventListener('toggle', function () { fitCfg(); }); });
  optBoxes.forEach(function (b) {
    b.addEventListener('change', function () { S.opt[b.getAttribute('data-opt')] = b.checked; touched = true; draw(); });
  });

  // ---------- Konfiguracja w adresie: osobne okno (/konfigurator/) dostaje tę samą wiatę ----------
  function enc() {
    return 'w=' + S.w + '&l=' + S.l + '&lr=' + S.lr + '&h=' + S.h + '&car=' + S.car + '&sd=' + S.sd +
      '&o=' + OPTS.filter(function (k2) { return S.opt[k2]; }).join('.') + '&sc=' + Object.keys(S.walls).join('.');
  }
  function dec(hash) {
    var q = new URLSearchParams(hash.replace(/^#/, ''));
    if (!q.get('w')) return;
    S.w = clampDim('w', +q.get('w') || S.w); S.l = clampDim('l', +q.get('l') || S.l); S.lr = clampDim('l', +q.get('lr') || S.l);
    S.h = clampDim('h', +q.get('h') || S.h); S.sd = clampDim('sd', +q.get('sd') || S.sd);
    if (CARS[q.get('car')]) S.car = q.get('car');
    var o = (q.get('o') || '').split('.');
    OPTS.forEach(function (k2) { S.opt[k2] = o.indexOf(k2) >= 0; });
    S.walls = {};
    (q.get('sc') || '').split('.').forEach(function (id) { if (/^[LRFB]\d+$/.test(id)) S.walls[id] = true; });
    touched = true;
  }
  var isApp = sheet.getAttribute('data-app') === '1';
  if (isApp) dec(location.hash);
  else { var qcfg = new URLSearchParams(location.search).get('cfg'); if (qcfg) dec(qcfg); }   // powrót z osobnego okna z tą samą wiatą
  syncBoxes();
  // pole wyposażenia nie może wyjść poza rysunek (na niskim ekranie przewija się w środku)
  var cfgBox = document.querySelector('.fg-cfg:not([data-app]) .cfg');
  function fitCfg() {
    if (!cfgBox) return;
    cfgBox.style.maxHeight = '';
    if (document.documentElement.classList.contains('narrow')) return;
    var room = (sheet.getBoundingClientRect().bottom - cfgBox.getBoundingClientRect().top) / ZM() - 8;
    if (cfgBox.scrollHeight > room) cfgBox.style.maxHeight = Math.max(160, room) + 'px';
  }
  function afterDraw() {
    fitCfg();
    var h = enc();
    if (isApp && history.replaceState) history.replaceState(null, '', '#' + h);
    document.querySelectorAll('.cfg-open').forEach(function (a) { a.href = '/konfigurator/#' + h; });
    document.querySelectorAll('.cfg-plot').forEach(function (a) { a.href = '/wiata-na-dzialce/?w=' + S.w + '&l=' + Lmax(); });   // ta sama wiata na zdjęciu działki
    fillSpec();
  }

  // ---------- Wycena: specyfikacja aktualnej wiaty (tabela w dokumencie "Wycena" i tekst do zapytania) ----------
  function specRows() {
    var st = structure(), o = S.opt, wa = wallArea(st), nWalls = 0, nGates = 0;
    st.closed.forEach(function (c) { if (c.kind === 'gate') nGates++; else nWalls++; });
    var dims = S.w + ' × ' + (S.l === S.lr ? S.l : S.l + '/' + S.lr) + ' × ' + S.h + ' mm';
    var price = priceOf(st).text;
    return [
      ['Wymiary (szer. × dł. × wys.)', dims],
      ['Powierzchnia', m2f(S.w * (S.l + S.lr) / 2 / 1e6)],
      ['Słupy 100 × 100 mm', st.nPosts + ' szt.'],
      ['Poprzeczki dachu', st.n + ' szt., ' + beamNames(st, 'cross')],
      ['Dach', 'blacha T55, spadek 2°'],
      ['Rynna i rura spustowa', o.gut ? 'tak' : 'nie'],
      ['Ściany', nWalls ? nWalls + ' szt., ' + m2f(wa) : 'nie'],
      ['Pomieszczenie gospodarcze', st.D ? 'tak, głębokość ' + st.D + ' mm' : 'nie'],
      ['Garaż', o.garage ? 'tak, bramy: ' + nGates + ' szt.' : 'nie'],
      ['Masa wiaty', 'ok. ' + totalMass(st) + ' kg'],
      ['Cena konstrukcji', price]
    ];
  }
  function drawingUrl() { return location.origin + '/konfigurator/#' + enc(); }
  function fillSpec() {
    var rows = specRows().map(function (r) { return '<tr><td>' + r[0] + '</td><td>' + r[1] + '</td></tr>'; }).join('');
    document.querySelectorAll('[data-k="spec"]').forEach(function (tb) { tb.innerHTML = rows; });
    // osobne okno: wycena i powrót na arkusz z tą samą wiatą
    var q = '/?cfg=' + encodeURIComponent(enc());
    document.querySelectorAll('.app-quote').forEach(function (a) { a.href = q + '#wycena'; });
    document.querySelectorAll('.app-back').forEach(function (a) { a.href = q; });
    document.querySelectorAll('[data-k="speclink"]').forEach(function (a) { a.href = drawingUrl(); });
  }
  window.CarportSpec = function () {
    return ['Konfiguracja wiaty (' + (document.querySelector('.st-code') || {}).textContent + '):'].concat(
      specRows().map(function (r) { return r[0] + ': ' + r[1]; }), ['Rysunek: ' + drawingUrl()]).join(String.fromCharCode(10));
  };

  // druk: najpierw układ arkusza A3 (klasa printing), potem rysunek dopasowany do niego
  window.addEventListener('beforeprint', function () { document.documentElement.classList.add('printing'); draw(); });
  window.addEventListener('afterprint', function () { document.documentElement.classList.remove('printing'); draw(); });

  draw();
  isoControls();
  var tm;
  var lastW = 0;   // реагируем только на изменение ширины (высоту меняет сам чертёж - иначе бесконечный цикл)
  if (window.ResizeObserver) new ResizeObserver(function () { var w = svgA.parentNode.clientWidth; if (Math.abs(w - lastW) < 2) return; lastW = w; clearTimeout(tm); tm = setTimeout(draw, 60); }).observe(svgA.parentNode);
  else window.addEventListener('resize', function () { clearTimeout(tm); tm = setTimeout(draw, 100); });
  window.addEventListener('resize', function () { clearTimeout(tm); tm = setTimeout(draw, 80); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
  window.CarportArkusz = { state: S, draw: draw, structure: structure, sheetMaxSpan: sheetMaxSpan,
    probe: function (kk) { var wpx = svgA.getBoundingClientRect().width / ZM(); if (svgD) svgD.style.maxHeight = '0px'; kForce = kk; renderViews(wpx, structure()); var r = { fits: viewsFit(), k: k }; kForce = 0; return r; } };
})();
