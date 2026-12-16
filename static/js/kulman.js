
/* узкие экраны (телефон): лист рисуется как на 1000 px и целиком уменьшается под ширину экрана - никакой отдельной "телефонной" версии */
(function () {
  function T(s) { return (window.CA_T && window.CA_T[s]) || s; }
  var DESIGN = 1000;
  var printing = false;
  function fitZoom() {
    if (printing) return; var w = document.documentElement.clientWidth; document.body.style.zoom = w < DESIGN ? (w / DESIGN) : '';
    // telefon i pionowy tablet: rysunek na głównej w jednej kolumnie - każdy widok na całą szerokość;
    // --zs = o ile powiększyć napisy, żeby po pomniejszeniu arkusza były czytelne
    var h = document.documentElement;
    h.classList.toggle('narrow', w < DESIGN && window.innerHeight > window.innerWidth);
    h.style.setProperty('--zs', w < DESIGN ? Math.max(1, 0.85 * DESIGN / w) : 1);
  }
  fitZoom(); window.addEventListener('resize', fitZoom); window.addEventListener('orientationchange', fitZoom);
  // druk: arkusz A3 1:1 - bez pomniejszenia z wąskiego okna; klasa printing włącza układ druku jeszcze przed drukiem,
  // żeby rysunek (arkusz.js) dopasował skalę do arkusza A3
  window.addEventListener('beforeprint', function () { printing = true; document.body.style.zoom = ''; document.documentElement.classList.remove('narrow'); document.documentElement.classList.add('printing'); });
  window.addEventListener('afterprint', function () { printing = false; document.documentElement.classList.remove('printing'); fitZoom(); });
})();
/* CarportActive - "kulman": dokumenty kładzione na arkusz i naklejki ze zdjęciami.
   Treść stron jest w HTML; ten skrypt tylko otwiera/zamyka dokumenty i przesuwa zdjęcia. */
(function () {
  var shade = document.querySelector('.doc-shade');
  var opened = null, lastFocus = null;

  // ---------- Dokumenty (#kontakt, #wymiary, #moduly, #faq, ...) ----------
  function openDoc(id, push) {
    var d = document.getElementById(id);
    if (!d || !d.classList.contains('doc')) return false;
    if (opened && opened !== d) opened.classList.remove('open');
    lastFocus = document.activeElement;
    d.classList.add('open');
    opened = d;
    if (shade) shade.hidden = false;
    document.documentElement.style.overflow = 'hidden';
    d.scrollTop = 0;
    var t = d.querySelector('.doc-close');
    if (t) t.focus({ preventScroll: true });
    if (push && location.hash !== '#' + id) history.pushState(null, '', '#' + id);
    return true;
  }
  function closeDoc(fromHistory) {
    if (!opened) return;
    opened.classList.remove('open');
    opened = null;
    if (shade) shade.hidden = true;
    document.documentElement.style.overflow = '';
    if (!fromHistory && location.hash) history.pushState(null, '', location.pathname + location.search);
    if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
  }
  function fromHash() {
    var id = decodeURIComponent(location.hash.slice(1));
    if (id && openDoc(id, false)) return;
    closeDoc(true);
  }
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest('a');
    if (!a) return;
    if (a.classList.contains('doc-close')) { ev.preventDefault(); closeDoc(false); return; }
    var href = a.getAttribute('href') || '';
    var m = href.match(/^\/?#([\w-]+)$/);
    if (m && (href[0] === '#' || location.pathname === '/') && document.getElementById(m[1]) && document.getElementById(m[1]).classList.contains('doc')) {
      ev.preventDefault();
      openDoc(m[1], true);
    }
  });
  if (shade) shade.addEventListener('click', function () { closeDoc(false); });
  document.querySelectorAll('.doc').forEach(function (d) { d.addEventListener('click', function (ev) { if (ev.target === d) closeDoc(false); }); });
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') closeDoc(false); });
  window.addEventListener('popstate', fromHash);
  window.addEventListener('hashchange', fromHash);
  fromHash();

  // ---------- Pliki zdjęć: strzałki ----------
  document.querySelectorAll('.stack').forEach(function (st) {
    var cards = Array.prototype.slice.call(st.querySelectorAll(':scope > .sticker'));
    var order = cards.slice(), count = st.querySelector('.stack-count'), pos = 0;
    function paint() {
      order.forEach(function (c, i) { c.style.zIndex = String(20 - i); c.classList.toggle('is-top', i === 0); c.setAttribute('aria-hidden', i === 0 ? 'false' : 'true'); });
      if (count) count.textContent = (pos + 1) + ' / ' + cards.length;
    }
    function go(dir) {
      if (dir > 0) order.push(order.shift()); else order.unshift(order.pop());
      pos = (pos + dir + cards.length) % cards.length;
      paint();
    }
    var p = st.querySelector('.stack-prev'), n = st.querySelector('.stack-next');
    if (p) p.addEventListener('click', function () { go(-1); });
    if (n) n.addEventListener('click', function () { go(1); });
    st.caShow = function (i) { if (!cards[i]) return; while (order[0] !== cards[i]) order.push(order.shift()); pos = i; paint(); };
    paint();
  });

  // ---------- Spis modułów: najechanie na pozycję pokazuje jej zdjęcie ----------
  var hubStack = document.querySelector('.hub-photos .stack');
  if (hubStack) document.querySelectorAll('a[data-i]').forEach(function (a) {
    function show() { hubStack.caShow(+a.getAttribute('data-i')); }
    a.addEventListener('mouseenter', show);
    a.addEventListener('focus', show);
  });

  // ---------- Wybór miejscowości (Realizacje): wpisz nazwę z listy - otwiera się jej strona ----------
  document.querySelectorAll('input[data-go]').forEach(function (inp) {
    var list = document.getElementById(inp.getAttribute('list'));
    function go() {
      var v = inp.value.trim().toLowerCase();
      if (!v || !list) return;
      var opt = Array.prototype.find.call(list.options, function (o) { return o.value.toLowerCase() === v; });
      if (opt) location.href = opt.getAttribute('data-href');
    }
    inp.addEventListener('change', go);
    inp.addEventListener('keydown', function (ev) { if (ev.key === 'Enter') { ev.preventDefault(); go(); } });
  });

  // ---------- Przesuwanie naklejek (mysz / duży ekran) ----------
  var canDrag = window.matchMedia('(pointer: fine) and (min-width: 900px)');
  function setDrag() { document.documentElement.classList.toggle('can-drag', canDrag.matches); }
  setDrag();
  if (canDrag.addEventListener) canDrag.addEventListener('change', setDrag);
  var z = 40;
  document.querySelectorAll('.sticker').forEach(function (s) {
    if (s.closest('.no-drag')) return; // te zdjęcia tylko się przełącza, nie przesuwa
    var sx, sy, ox, oy, moved = false, active = false;
    s.addEventListener('pointerdown', function (ev) {
      if (!canDrag.matches || ev.button !== 0) return;
      active = true; moved = false;
      sx = ev.clientX; sy = ev.clientY;
      ox = parseFloat(s.style.getPropertyValue('--dx')) || 0;
      oy = parseFloat(s.style.getPropertyValue('--dy')) || 0;
      s.setPointerCapture(ev.pointerId);
    });
    s.addEventListener('pointermove', function (ev) {
      if (!active) return;
      var dx = ev.clientX - sx, dy = ev.clientY - sy;
      if (!moved && Math.abs(dx) + Math.abs(dy) < 5) return;
      if (!moved) { moved = true; s.classList.add('dragging'); s.style.zIndex = String(++z); }
      s.style.setProperty('--dx', (ox + dx) + 'px');
      s.style.setProperty('--dy', (oy + dy) + 'px');
    });
    function end() { if (!active) return; active = false; s.classList.remove('dragging'); }
    s.addEventListener('pointerup', end);
    s.addEventListener('pointercancel', end);
    s.addEventListener('click', function (ev) { if (moved) { ev.preventDefault(); ev.stopPropagation(); moved = false; } }, true);
  });
})();

/* Wyspa nad arkuszem: trzy kreski rozwijają menu */
(function () {
  var isl = document.getElementById('island');
  if (!isl) return;
  var btn = isl.querySelector('.island-burger');
  function set(open) { isl.classList.toggle('open', open); btn.setAttribute('aria-expanded', open ? 'true' : 'false'); }
  btn.addEventListener('click', function (ev) { ev.stopPropagation(); set(!isl.classList.contains('open')); });
  isl.addEventListener('click', function (ev) { if (ev.target.closest('.island-menu a')) set(false); });
  document.addEventListener('click', function (ev) { if (!isl.contains(ev.target)) set(false); });
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') set(false); });
})();

/* Wyspa zwija się do kółka po przewinięciu, żeby nie zasłaniać rysunku */
(function () {
  var isl = document.getElementById('island');
  if (!isl) return;
  function check() { isl.classList.remove('mini'); }
  window.addEventListener('scroll', check, { passive: true });
  check();
})();

/* Zdjęcia: karteczka na spinaczu otwiera plik zdjęć, krzyżyk go chowa */
(function () {
  document.querySelectorAll('.photos').forEach(function (box) {
    var tag = box.querySelector('.photos-tag'), pile = box.querySelector('.photos-pile'), x = box.querySelector('.photos-close');
    function set(open) {
      box.classList.toggle('open', open);
      pile.hidden = !open;
      tag.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (open) { pile.querySelectorAll('img[loading="lazy"]').forEach(function (i) { i.loading = 'eager'; }); x.focus({ preventScroll: true }); }
      else tag.focus({ preventScroll: true });
    }
    tag.addEventListener('click', function () { set(true); });
    x.addEventListener('click', function () { set(false); });
    pile.addEventListener('click', function (ev) { if (ev.target === pile) set(false); });
    document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && box.classList.contains('open')) set(false); });
  });
})();

/* Data wejścia na stronę w tabliczce i na polu do wpięcia */
(function () {
  var d = new Date(), t = ('0' + d.getDate()).slice(-2) + '.' + ('0' + (d.getMonth() + 1)).slice(-2) + '.' + d.getFullYear();
  document.querySelectorAll('[data-k="date"]').forEach(function (el) { el.textContent = el.closest('.stamp') ? t.slice(0, 6) + t.slice(8) : t; });
})();

/* Просмотр фото на листе: клик по фото открывает карточку с крестиком, стрелками и Esc (а не голый файл) */
(function () {
  function T(s) { return (window.CA_T && window.CA_T[s]) || s; }
  var IMG = /\.(jpe?g|png|webp)(\?.*)?$/i;
  var box = null, list = [], idx = 0;
  function items() {
    return Array.prototype.slice.call(document.querySelectorAll('.sheet a[href]')).filter(function (a) { return IMG.test(a.getAttribute('href')) && a.querySelector('img'); });
  }
  function caption(a) {
    var fig = a.closest('figure'), c = fig && fig.querySelector('figcaption');
    var t = c ? c.textContent.trim() : '';
    return t && t.length > 3 && !/^[A-D]\s/.test(t) ? t : (a.querySelector('img').alt || '');
  }
  function build() {
    box = document.createElement('div');
    box.className = 'lightbox'; box.hidden = true; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-label', T('Podgląd zdjęcia'));
    box.innerHTML = '<div class="lb-card"><button class="lb-btn lb-close" type="button" aria-label="Zamknij">&#10005;</button>' +
      '<button class="lb-btn lb-prev" type="button" aria-label="Poprzednie">&#8592;</button><button class="lb-btn lb-next" type="button" aria-label="Następne">&#8594;</button>' +
      '<img alt=""><div class="lb-cap"><span></span><span></span></div></div>';
    document.body.appendChild(box);
    box.addEventListener('click', function (ev) { if (ev.target === box) close(); });
    box.querySelector('.lb-close').addEventListener('click', close);
    box.querySelector('.lb-prev').addEventListener('click', function () { go(-1); });
    box.querySelector('.lb-next').addEventListener('click', function () { go(1); });
  }
  function show() {
    var a = list[idx], im = box.querySelector('img');
    im.src = a.getAttribute('href'); im.alt = a.querySelector('img').alt || '';
    var sp = box.querySelectorAll('.lb-cap span'); sp[0].textContent = caption(a); sp[1].textContent = list.length > 1 ? (idx + 1) + ' / ' + list.length : '';
    var multi = list.length > 1;
    box.querySelector('.lb-prev').style.display = box.querySelector('.lb-next').style.display = multi ? '' : 'none';
  }
  function open(a) { if (!box) build(); list = items(); idx = Math.max(0, list.indexOf(a)); show(); box.hidden = false; box.querySelector('.lb-close').focus(); }
  function close() { if (box) box.hidden = true; }
  function go(d) { idx = (idx + d + list.length) % list.length; show(); }
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest('a[href]');
    if (!a || !IMG.test(a.getAttribute('href')) || !a.querySelector('img') || !a.closest('.sheet')) return;
    ev.preventDefault(); open(a);
  });
  document.addEventListener('keydown', function (ev) {
    if (!box || box.hidden) return;
    if (ev.key === 'Escape') close(); else if (ev.key === 'ArrowLeft') go(-1); else if (ev.key === 'ArrowRight') go(1);
  });
})();

/* Poradnik: поиск, темы и порции по 20 (все ссылки остаются в HTML для индексации) */
(function () {
  function T(s) { return (window.CA_T && window.CA_T[s]) || s; }
  var wrap = document.querySelector('.plist'); if (!wrap) return;
  var root = document, book = !!document.querySelector('.fg-book');
  var items = Array.prototype.slice.call(root.querySelectorAll('.pcards li')), input = root.querySelector('.plist-bar input'), chips = root.querySelectorAll('.chips button');
  var more = root.querySelector('.plist-more'), count = root.querySelector('.plist-count'), PAGE = book ? 100000 : 20, shown = PAGE, cat = '';
  function norm(s) { return (s || '').toLowerCase().replace(/\u0142/g, 'l').normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }
  function stem(w) { return w.length > 5 ? w.slice(0, w.length - 2) : (w.length > 3 ? w.slice(0, w.length - 1) : w); }
  function plural(n) { return n === 1 ? ' wynik' : (n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 > 20) ? ' wyniki' : ' wyników'); }
  var empty = document.createElement('p'); empty.className = 'plist-empty'; empty.hidden = true;
  empty.innerHTML = T('Nic nie znaleziono. <button type="button">Pokaż wszystkie porady</button>');
  wrap.querySelector('.pcards').after(empty);
  empty.querySelector('button').addEventListener('click', function () { input.value = ''; cat = ''; chips.forEach(function (x) { x.classList.toggle('on', !x.dataset.cat); }); shown = PAGE; apply(); });
  function apply() {
    var q = norm(input.value).trim(), toks = q.split(/\s+/).filter(Boolean).map(stem), hit = 0, vis = 0;
    items.forEach(function (li) {
      var hay = li._h || (li._h = norm(li.dataset.q));
      var ok = (!cat || li.dataset.cat === cat) && (toks.length === 0 || toks.every(function (t) { return hay.indexOf(t) > -1; }));
      if (ok) hit++;
      var show = ok && (q || cat ? true : vis < shown);
      if (ok && show) vis++;
      li.hidden = !show;
    });
    count.textContent = hit + (q || cat ? plural(hit) : ' porad');
    empty.hidden = hit > 0;
    if (window.CarportBook) window.CarportBook.refresh(true);
    more.hidden = !!(q || cat) || vis >= hit;
  }
  input.addEventListener('input', function () { shown = PAGE; apply(); });
  chips.forEach(function (b) { b.addEventListener('click', function () { chips.forEach(function (x) { x.classList.remove('on'); }); b.classList.add('on'); cat = b.dataset.cat || ''; shown = PAGE; apply(); }); });
  more.addEventListener('click', function () { shown += PAGE; apply(); });
  var qp = new URLSearchParams(location.search).get('q'); if (qp) input.value = qp; // szukanie z menu u góry arkusza
  apply();
})();


/* Filmy YouTube w tekście: zamiast wysokiego okna z filmem (rozbijało strony książki) - mała karta z miniaturą.
   Klik otwiera film nad arkuszem. Film ładuje się dopiero po kliknięciu. */
(function () {
  var frames = document.querySelectorAll('.sheet iframe[src*="youtube"]'); if (!frames.length) return;
  var box = null, onKey;
  function close() { if (!box) return; box.hidden = true; box.querySelector('.yt-player').innerHTML = ''; }
  function open(src, title, tall) {
    if (!box) {
      box = document.createElement('div');
      box.className = 'lightbox yt-box'; box.hidden = true; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true');
      box.innerHTML = '<div class="lb-card yt-pop"><button class="lb-btn lb-close" type="button" aria-label="Zamknij">&#10005;</button><div class="yt-player"></div><div class="lb-cap"><span></span></div></div>';
      // poza <body>: na telefonie body ma zoom (cały arkusz pomniejszony), a film ma być w pełnym rozmiarze ekranu
      document.documentElement.appendChild(box);
      box.addEventListener('click', function (ev) { if (ev.target === box) close(); });
      box.querySelector('.lb-close').addEventListener('click', close);
      // strzałki i Esc nie przewracają stron książki pod filmem
      document.addEventListener('keydown', function (ev) {
        if (box.hidden) return;
        if (ev.key === 'Escape') close();
        ev.stopPropagation();
      }, true);
    }
    box.setAttribute('aria-label', title);
    box.querySelector('.yt-pop').classList.toggle('yt-tall', tall);
    box.querySelector('.lb-cap span').textContent = title;
    var f = document.createElement('iframe');
    f.src = src + (src.indexOf('?') < 0 ? '?' : '&') + 'autoplay=1';
    f.title = title; f.allow = 'autoplay; encrypted-media; picture-in-picture'; f.allowFullscreen = true;
    box.querySelector('.yt-player').appendChild(f);
    box.hidden = false; box.querySelector('.lb-close').focus();
  }
  Array.prototype.forEach.call(frames, function (fr) {
    var src = fr.getAttribute('src'), m = src.match(/embed\/([\w-]{6,})/); if (!m) return;
    var title = fr.getAttribute('title') || 'Film', wrap = fr.parentNode;
    var tall = /9\s*\/\s*16/.test(wrap.getAttribute('style') || '') || /shorts/.test(src);
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'yt-card' + (tall ? ' yt-tall' : '');
    b.innerHTML = '<span class="yt-thumb"><img alt="" loading="lazy" decoding="async"><i aria-hidden="true">&#9654;</i></span>' +
      '<span class="yt-txt"><b></b><small>Obejrzyj film &middot; YouTube</small></span>';
    b.querySelector('img').src = 'https://i.ytimg.com/vi/' + m[1] + '/hqdefault.jpg';
    b.querySelector('b').textContent = title;
    b.addEventListener('click', function () { open(src, title, tall); });
    // okno filmu miało własny blok z proporcjami - zastępujemy cały blok, inaczej sam iframe
    if (wrap !== document.body && wrap.children.length === 1 && /aspect-ratio/.test(wrap.getAttribute('style') || '')) wrap.parentNode.replaceChild(b, wrap);
    else fr.parentNode.replaceChild(b, fr);
  });
})();


/* Книга: справа страницы листаются (текст делит на колонки браузер), слева статика */
(function () {
  var fg = document.querySelector('.fg-book'); if (!fg) return;
  var pages = fg.querySelector('.book-pages'), pos = fg.querySelector('.bk-pos'), prev = fg.querySelector('.bk-prev'), next = fg.querySelector('.bk-next');
  var mq = window.matchMedia('(min-width: 0px)'), GAP = 56, cur = 0, count = 1, step = 0, tm;
  function pageOf(el) {
    if (!step) return 0;
    var r = el.getBoundingClientRect(), b = pages.getBoundingClientRect();
    return Math.max(0, Math.min(count - 1, Math.floor((r.left - b.left + pages.scrollLeft + 4) / step)));
  }
  function updateToc() {
    fg.querySelectorAll('[data-toc]').forEach(function (i) {
      var t = document.getElementById(i.getAttribute('data-toc'));
      i.textContent = t && fg.classList.contains('book-on') ? (pageOf(t) + 1) : '';
    });
  }
  function go(i, instant) {
    cur = Math.max(0, Math.min(count - 1, i));
    pages.scrollTo({ left: cur * step, behavior: instant ? 'auto' : 'smooth' });
    pos.textContent = (cur + 1) + ' / ' + count;
    prev.disabled = cur === 0; next.disabled = cur >= count - 1;
    pos.parentNode.style.visibility = count > 1 ? '' : 'hidden'; // jedna strona - strzałki niepotrzebne, miejsce zostaje
  }
  function layout() {
    if (!mq.matches) { fg.classList.remove('book-on'); pages.style.columnWidth = ''; pages.style.columnGap = ''; pages.style.columnFill = ''; pages.scrollLeft = 0; updateToc(); return; }
    fg.classList.add('book-on');
    var w = pages.clientWidth;
    pages.style.columnFill = 'auto'; pages.style.columnWidth = w + 'px'; pages.style.columnGap = GAP + 'px';
    step = w + GAP;
    fitFig();
    count = Math.max(1, Math.round((pages.scrollWidth + GAP) / step));
    updateToc();
    go(Math.min(cur, count - 1), true);
  }
  // rysunek w tekście: największy rozmiar, przy którym tekst + rysunek mieszczą się na jednej stronie;
  // jeśli tekst i tak jest dłuższy niż strona - rysunek zostaje w rozmiarze domyślnym (CSS)
  function fitFig() {
    var fig = pages.querySelector('.sh-fig'); if (!fig) return;
    var fits = function () { return pages.scrollWidth <= pages.clientWidth + 2; };
    var max = parseFloat(fig.getAttribute('data-max')) || 0.75, lo = 0.3, hi = max;
    fig.style.width = (lo * 100) + '%';
    if (!fits()) { fig.style.width = ''; return; }
    for (var k = 0; k < 8; k++) {
      var mid = (lo + hi) / 2;
      fig.style.width = (mid * 100) + '%';
      if (fits()) lo = mid; else hi = mid;
    }
    fig.style.width = (lo * 100) + '%';
  }
  function refresh(reset) { if (reset) cur = 0; layout(); }
  window.CarportBook = { refresh: refresh, go: go };
  prev.addEventListener('click', function () { go(cur - 1); });
  next.addEventListener('click', function () { go(cur + 1); });
  document.addEventListener('keydown', function (ev) {
    if (!fg.classList.contains('book-on')) return;
    var tag = (document.activeElement && document.activeElement.tagName) || '';
    if (/INPUT|TEXTAREA|SELECT/.test(tag) || document.querySelector('.doc.open') || (document.querySelector('.lightbox') && !document.querySelector('.lightbox').hidden)) return;
    if (ev.key === 'ArrowRight' || ev.key === 'PageDown') { go(cur + 1); ev.preventDefault(); }
    else if (ev.key === 'ArrowLeft' || ev.key === 'PageUp') { go(cur - 1); ev.preventDefault(); }
  });
  // свайп
  var sx = 0, sy = 0, sd = false;
  pages.addEventListener('pointerdown', function (ev) { sd = true; sx = ev.clientX; sy = ev.clientY; });
  pages.addEventListener('pointerup', function (ev) {
    if (!sd) return; sd = false;
    var dx = ev.clientX - sx, dy = ev.clientY - sy;
    if (Math.abs(dx) > 60 && Math.abs(dy) < 50) go(cur + (dx < 0 ? 1 : -1));
  });
  // ссылки на разделы страницы (#s1...) листают к нужной странице
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest('a[href^="#s"]');
    if (!a || !fg.classList.contains('book-on')) return;
    var t = document.getElementById(a.getAttribute('href').slice(1));
    if (!t || !pages.contains(t)) return;
    ev.preventDefault(); go(pageOf(t));
  });
  function later() { clearTimeout(tm); tm = setTimeout(function () { layout(); }, 80); }
  mq.addEventListener ? mq.addEventListener('change', later) : mq.addListener(later);
  window.addEventListener('resize', later);
  window.addEventListener('load', later);
  // druk: strony tekstu liczone od nowa pod arkusz A3 (klasa printing jest już włączona), po druku - pod okno
  window.addEventListener('beforeprint', function () { layout(); });
  window.addEventListener('afterprint', later);
  pages.querySelectorAll('img').forEach(function (im) { if (!im.complete) im.addEventListener('load', later); });
  var lw = 0, lh = 0;
  if (window.ResizeObserver) new ResizeObserver(function () { var w = pages.clientWidth, h = pages.clientHeight; if (Math.abs(w - lw) < 2 && Math.abs(h - lh) < 2) return; lw = w; lh = h; later(); }).observe(pages);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(later);
  layout();
})();

/* pieczęć: kliknięcie pokazuje / chowa dwie karteczki (Wizualizacja AI, Wiata na działce); klik obok albo Esc - zamyka */
(function () {
  var seal = document.querySelector('[data-seal]'), pop = document.getElementById('seal-pop'); if (!seal || !pop) return;
  function set(open) { pop.hidden = !open; seal.setAttribute('aria-expanded', open ? 'true' : 'false'); }
  seal.addEventListener('click', function (ev) { ev.stopPropagation(); set(pop.hidden); });
  document.addEventListener('click', function (ev) { if (!pop.hidden && !pop.contains(ev.target)) set(false); });
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && !pop.hidden) { set(false); seal.focus(); } });
})();
/* Karteczka dla nowego gościa: tylko na głównej, tylko przy pierwszej wizycie (i nie gdy adres otwiera dokument).
   Po zamknięciu zielone znaczniki na rysunku kilka razy pulsują - widać, co można ciągnąć. */
(function () {
  var w = document.getElementById('witaj'); if (!w) return;
  var KEY = 'ca-witaj';
  try { if (localStorage.getItem(KEY) || location.hash) return; } catch (e) { return; }
  w.hidden = false;
  // telefon: cały arkusz jest pomniejszony (zoom na body), karteczka ma mieć normalny, czytelny rozmiar
  function unzoom() { var z = parseFloat(document.body.style.zoom) || 1; w.style.zoom = z < 1 ? (1 / z) : ''; }
  unzoom(); window.addEventListener('resize', unzoom);
  function close() {
    if (w.hidden) return;
    w.hidden = true;
    try { localStorage.setItem(KEY, '1'); } catch (e) {}
    var h = document.documentElement; h.classList.add('hint-pulse');
    setTimeout(function () { h.classList.remove('hint-pulse'); }, 3200);
  }
  w.querySelector('.welcome-go').addEventListener('click', close);
  w.querySelector('.welcome-x').addEventListener('click', close);
  document.addEventListener('click', function (ev) { if (!w.contains(ev.target)) close(); }, true);
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') close(); });
  w.querySelector('.welcome-go').focus({ preventScroll: true });
})();
/* Zakładki z podrozdziałami: klik na zakładkę otwiera listę podrozdziałów, klik obok albo Esc zamyka. */
(function () {
  var open = null;
  function set(a, on) {
    var d = a.parentNode.querySelector('.tab-drop'); if (!d) return;
    d.hidden = !on; a.setAttribute('aria-expanded', on ? 'true' : 'false'); open = on ? a : null;
  }
  document.querySelectorAll('[data-drop]').forEach(function (a) {
    a.addEventListener('click', function (ev) {
      ev.preventDefault(); ev.stopPropagation();
      var was = open === a;
      if (open) set(open, false);
      if (!was) set(a, true);
    });
  });
  document.addEventListener('click', function (ev) { if (open && !open.parentNode.contains(ev.target)) set(open, false); });
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && open) { var a = open; set(a, false); a.focus(); } });
})();
