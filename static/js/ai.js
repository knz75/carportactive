/* CarportActive - Wizualizacja AI na arkuszu. Logika jak w dotychczasowej stronie /ai/ (ten sam serwis i to samo
   zapytanie api/generate: zdjęcie, kratki, model, e-mail, telefon, życzenia, zgoda), zmieniony tylko układ:
   kroki w tabeli po lewej, zdjęcie z siatką jako główny widok, oczekiwanie i wyniki w tym samym polu. */
(function () {
  function T(s) { return (window.CA_T && window.CA_T[s]) || s; }
  const $ = id => document.getElementById(id);
  if (!$("aiview")) return;
  document.querySelectorAll(".bp-wait,.bp-empty").forEach(svg => svg.innerHTML = $("bp").innerHTML);
  const COLS = "ABCDEFGH";
  let blob = null, selected = new Set();

  for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) {
    const b = document.createElement("button");
    b.type = "button"; b.className = "cell"; b.dataset.id = COLS[c] + (r + 1);
    b.setAttribute("aria-label", "Kratka " + b.dataset.id);
    b.onclick = () => { const id = b.dataset.id;
      selected.has(id) ? selected.delete(id) : selected.add(id);
      b.classList.toggle("on"); update(); };
    $("grid").appendChild(b);
  }
  function update() {
    const n = selected.size;
    $("count").textContent = n ? T("Zaznaczono kratek: ") + n : T("Nie zaznaczono miejsca");
    $("s3").classList.toggle("off", !n);
    $("s4").classList.toggle("off", !n);
  }
  // siatka 8 x 8 dokładnie na zdjęciu (zdjęcie jest wyśrodkowane w polu widoku)
  function fitGrid() {
    const im = $("preview"), gr = $("grid");
    if ($("stage").hidden || !im.naturalWidth) return;
    gr.style.left = im.offsetLeft + "px"; gr.style.top = im.offsetTop + "px";
    gr.style.width = im.offsetWidth + "px"; gr.style.height = im.offsetHeight + "px";
  }
  $("preview").addEventListener("load", fitGrid);
  window.addEventListener("resize", fitGrid);
  // limit prób jak w serwisie: 3 wizualizacje na dobę (na e-mail albo IP) - tu licznik z ostatnich 24 h w tej przeglądarce
  const MAX_TRIES = 3, TKEY = "ca-ai-proby-czas", DAY = 864e5;
  function stamps() { try { return JSON.parse(localStorage.getItem(TKEY) || "[]").filter(t => Date.now() - t < DAY); } catch { return []; } }
  function used() { return Math.min(MAX_TRIES, stamps().length); }
  function showTries() {
    const u = used(), left = u >= MAX_TRIES;
    $("tries").textContent = left ? `Wykorzystano ${MAX_TRIES} z ${MAX_TRIES} prób na dobę.` : `Próba ${u + 1} z ${MAX_TRIES} na dobę`;
    $("tries2").textContent = `Wykorzystano ${u} z ${MAX_TRIES} prób na dobę.`;
    $("go").disabled = left;
    $("go").textContent = left ? T("Limit na dziś wykorzystany") : T("Pokaż wizualizację");
    $("again").hidden = left;
    if (left) $("err").innerHTML = T('Kolejne próby jutro. Chcesz więcej wariantów od razu? <a href="#kontakt">Napisz do nas</a> - przygotujemy projekt.');
  }
  function clearCells() { selected.clear(); document.querySelectorAll(".cell.on").forEach(c => c.classList.remove("on")); update(); }
  $("clear").onclick = clearCells;

  $("file").onchange = async e => {
    const f = e.target.files[0]; if (!f) return;
    $("err").textContent = "";
    try {
      const url = URL.createObjectURL(f);
      const img = new Image();
      await new Promise((ok, bad) => { img.onload = ok; img.onerror = bad; img.src = url; });
      const k = Math.min(1, 1600 / Math.max(img.naturalWidth, img.naturalHeight));
      const cv = document.createElement("canvas");
      cv.width = Math.round(img.naturalWidth * k); cv.height = Math.round(img.naturalHeight * k);
      cv.getContext("2d").drawImage(img, 0, 0, cv.width, cv.height);
      URL.revokeObjectURL(url);
      blob = await new Promise(r => cv.toBlob(r, "image/jpeg", 0.9));
      $("preview").src = URL.createObjectURL(blob);
      $("stage").hidden = false; $("empty").hidden = true; fitGrid();
      $("s2").classList.remove("off");
      $("repick").hidden = false; $("s1hint").textContent = T("Zdjęcie dodane. Zaznacz miejsce na słupy (krok 2).");
      clearCells();
    } catch {
      alert(T("Nie udało się otworzyć zdjęcia. Spróbuj zdjęcia w formacie JPG."));
    }
    e.target.value = "";
  };

  $("go").onclick = async () => {
    const size = document.querySelector("input[name=size]:checked");
    const email = $("email").value.trim();
    const err = m => { $("err").textContent = m; };
    if (used() >= MAX_TRIES) return showTries();
    if (!blob) return err(T("Dodaj zdjęcie."));
    if (!selected.size) return err(T("Zaznacz na zdjęciu miejsce na wiatę."));
    if (!size) return err("Wybierz model wiaty.");
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return err(T("Sprawdź adres e-mail."));
    if (!$("consent").checked) return err(T("Zaznacz zgodę na przetwarzanie danych."));
    err("");

    const fd = new FormData();
    fd.append("photo", blob, "photo.jpg");
    fd.append("cells", [...selected].join(","));
    fd.append("size", size.value);
    fd.append("email", email);
    fd.append("phone", $("phone").value.trim());
    fd.append("wish", $("wish").value.trim().slice(0, 120));
    fd.append("consent", "1");

    $("form").classList.add("busy"); $("stage").hidden = true; $("wait").hidden = false;
    try {
      const r = await fetch("api/generate", {method: "POST", body: fd});
      const d = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(d.detail || T("Coś poszło nie tak. Spróbuj ponownie za chwilę."));
      const box = $("results"); box.innerHTML = "";
      if (!d.images || !d.images.length) {
        const p = document.createElement("p"); p.className = "empty";
        p.textContent = d.note || T("Tym razem AI nie przygotowało wizualizacji. Twoje zgłoszenie dotarło do nas - specjalista przygotuje projekt ręcznie.");
        box.appendChild(p);
      }
      (d.images || []).forEach((src, i) => {
        const fig = document.createElement("figure");
        const im = new Image(); im.src = src; im.alt = `Wariant ${i + 1} wizualizacji wiaty`;
        const cap = document.createElement("figcaption");
        const b = document.createElement("button");
        b.type = "button"; b.className = "save";
        b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M12 3v12M7 10l5 5 5-5M4 20h16"/></svg>' + SAVE_LABEL;
        b.onclick = () => saveImage(src, `wiata-wariant-${i + 1}.jpg`);
        cap.append(`Wariant ${i + 1}`, b);
        fig.append(im, cap); box.appendChild(fig);
      });
      const none = !(d.images && d.images.length);
      if (!none) localStorage.setItem(TKEY, JSON.stringify(stamps().concat(Date.now())));
      document.querySelector("#done .note").hidden = none;
      $("again").hidden = none && !!d.note;
      $("wait").hidden = true; $("done").hidden = false;
      $("form").classList.remove("busy"); $("form").hidden = true; $("doneside").hidden = false; showTries();
    } catch (e) {
      $("wait").hidden = true; $("stage").hidden = false; $("form").classList.remove("busy"); err(e.message);
    }
  };
  const TOUCH = matchMedia("(pointer: coarse)").matches;
  const SAVE_LABEL = TOUCH ? T("Zapisz lub udostępnij") : T("Pobierz zdjęcie");
  async function saveImage(src, name) {
    try {
      const blob = await (await fetch(src)).blob();
      const file = new File([blob], name, {type: "image/jpeg"});
      if (TOUCH && navigator.canShare && navigator.canShare({files: [file]})) {
        await navigator.share({files: [file], title: "Wizualizacja wiaty"});
        return;
      }
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob); a.download = name;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    } catch (e) {
      if (e.name !== "AbortError") window.open(src, "_blank");  // zapasowo: otwórz zdjęcie, użytkownik zapisze sam
    }
  }
  $("again").onclick = () => { $("done").hidden = true; $("doneside").hidden = true; $("form").hidden = false; $("stage").hidden = !blob; $("empty").hidden = !!blob; fitGrid(); };
  showTries();
})();
