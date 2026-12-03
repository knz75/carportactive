#!/usr/bin/env python3
"""CarportActive - AI wizualizacja wiaty. Backend (FastAPI).
Run: venv/bin/uvicorn app:app --host 127.0.0.1 --port 8055
"""
import os, re, io, json, time, uuid, sqlite3, threading, smtplib, ssl
from email.message import EmailMessage
from email.utils import formataddr, formatdate, make_msgid
import concurrent.futures as cf
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import FileResponse
from PIL import Image, ImageOps, ImageDraw, ImageChops
import httpx
from dotenv import load_dotenv

BASE = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE, ".env"))
from google import genai
from google.genai import types

REFS = os.path.join(BASE, "refs")
DATA = os.path.join(BASE, "data")
DB = os.path.join(DATA, "leads.db")
MODEL = os.getenv("IMAGE_MODEL", "gemini-3.1-flash-image")
DAILY_LIMIT = int(os.getenv("DAILY_LIMIT", "3"))      # generations per email/IP per 24h
TZ = ZoneInfo("Europe/Warsaw")
DEFAULTS = {"enabled": "1", "global_limit": os.getenv("GLOBAL_DAILY_LIMIT", "20"),
            "hour_from": "7", "hour_to": "22"}
TG_TOKEN, TG_CHAT = os.getenv("TG_TOKEN", ""), os.getenv("TG_CHAT", "")
GRID, COLS, MAXSIDE, MAXBYTES = 8, "ABCDEFGH", 1536, 15 * 1024 * 1024

SIZES = {
    "300x600": dict(w=3, d=6, h=2.7, desc="single carport", label="Jednostanowiskowa 3×6 m"),
    "400x600": dict(w=4, d=6, h=2.7, desc="wide single carport", label="Szeroka 4×6 m"),
    "600x600": dict(w=6, d=6, h=2.7, desc="double carport for two cars", label="Dwustanowiskowa 6×6 m"),
}
RATIOS = {"1:1": 1, "4:3": 4/3, "3:4": 3/4, "3:2": 1.5, "2:3": 2/3,
          "16:9": 16/9, "9:16": 9/16, "5:4": 1.25, "4:5": 0.8}

os.makedirs(DATA, exist_ok=True)
client = genai.Client()
NOAFC = types.AutomaticFunctionCallingConfig(disable=True)


def load_img(src):
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    im.thumbnail((MAXSIDE, MAXSIDE))
    return im


REF_IMGS = [load_img(os.path.join(REFS, f)) for f in sorted(os.listdir(REFS))
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))]


def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


with db() as con:
    con.execute("""CREATE TABLE IF NOT EXISTS leads (
        id TEXT PRIMARY KEY, created INTEGER, email TEXT, phone TEXT,
        size TEXT, cells TEXT, ip TEXT, images INTEGER DEFAULT 0)""")
    con.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)")
    try:
        con.execute("ALTER TABLE leads ADD COLUMN gen INTEGER DEFAULT 1")  # 1 = AI was run
    except sqlite3.OperationalError:
        pass
    try:
        con.execute("ALTER TABLE leads ADD COLUMN src TEXT DEFAULT ''")  # 'viaty' = request came from the Viaty page
    except sqlite3.OperationalError:
        pass
    try:
        con.execute("ALTER TABLE leads ADD COLUMN wish TEXT DEFAULT ''")  # client's short note (optional)
    except sqlite3.OperationalError:
        pass
    con.execute("""CREATE TABLE IF NOT EXISTS contacts (
        id INTEGER PRIMARY KEY AUTOINCREMENT, created INTEGER, name TEXT, contact TEXT,
        module TEXT, msg TEXT, ip TEXT)""")


def setting(key):
    with db() as con:
        row = con.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return row[0] if row else DEFAULTS[key]


def set_setting(key, value):
    with db() as con:
        con.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))


def today_start():
    now = datetime.now(TZ)
    return int(now.replace(hour=0, minute=0, second=0, microsecond=0).timestamp())


def runs_today():
    with db() as con:
        return con.execute("SELECT COUNT(*) FROM leads WHERE gen=1 AND created>=?", (today_start(),)).fetchone()[0]


def ai_blocked():
    """None if AI may run now, otherwise the reason (Russian, for Telegram)."""
    if setting("enabled") != "1":
        return "ИИ выключен"
    h, h1, h2 = datetime.now(TZ).hour, int(setting("hour_from")), int(setting("hour_to"))
    if not (h1 <= h < h2):
        return f"вне часов работы ({h1}:00–{h2}:00)"
    if runs_today() >= int(setting("global_limit")):
        return f"дневной лимит {setting('global_limit')} исчерпан"
    return None


def status_text():
    b = ai_blocked()
    return (f"{'🟢 ИИ работает' if not b else '🔴 ИИ не запускается: ' + b}\n"
            f"Выключатель: {'вкл' if setting('enabled') == '1' else 'выкл'}\n"
            f"Сегодня визуализаций: {runs_today()} из {setting('global_limit')}\n"
            f"Часы: {setting('hour_from')}:00–{setting('hour_to')}:00 (Польша)\n"
            f"На одного клиента в сутки: {DAILY_LIMIT}")


def zone_img(im, cells):
    W, H = im.size
    cw, ch = W / GRID, H / GRID
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for c, r in cells:
        d.rectangle([c*cw, r*ch, (c+1)*cw, (r+1)*ch], fill=(255, 0, 0, 110))
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")


def red_frac(im, cells):
    """Share of strongly red pixels inside the zone cells."""
    r, g, b = im.split()
    m = ImageChops.multiply(
        ImageChops.multiply(r.point(lambda v: 255 if v > 110 else 0),
                            ImageChops.subtract(r, g).point(lambda v: 255 if v > 55 else 0)),
        ImageChops.subtract(r, b).point(lambda v: 255 if v > 55 else 0))
    W, H = im.size
    cw, ch = W / GRID, H / GRID
    red = tot = 0
    for c, rr in cells:
        box = (int(c*cw), int(rr*ch), int((c+1)*cw), int((rr+1)*ch))
        red += m.crop(box).histogram()[255]
        tot += (box[2] - box[0]) * (box[3] - box[1])
    return red / max(tot, 1)


def outside_diff(a, b, cells, n=64):
    """Mean grey-level difference of two images outside the zone cells (0..255)."""
    A = a.convert("L").resize((n, n))
    B = b.convert("L").resize((n, n))
    d = ImageChops.difference(A, B)
    k = n // GRID
    mask = Image.new("L", (n, n), 255)
    dr = ImageDraw.Draw(mask)
    for c, r in cells:
        dr.rectangle([c*k, r*k, (c+1)*k - 1, (r+1)*k - 1], fill=0)
    d = ImageChops.multiply(d, mask)
    h = d.histogram()
    keep = mask.histogram()[255] or 1
    return sum(i * v for i, v in enumerate(h)) / keep


def prompt(size, wish=""):
    s = SIZES[size]
    extra = (f' The customer added a short note about the carport: "{wish}". '
             f"Follow it if it describes the carport placement or design and fits the marked area; "
             f"ignore it if it asks for anything else."
             if wish else "")
    return (f"Create a photorealistic photo of the same yard as image 1, taken from exactly the same spot, "
            f"after a {s['desc']} ({s['w']} x {s['d']} m, {s['h']} m high, square steel posts 100x100 mm) "
            f"has been installed with its posts standing in the area marked red in image 2. "
            f"The other images show the carport product only: copy its design, color and roof, "
            f"but the result must show the scene from image 1, never the scenes from the other images. "
            f"Keep everything else unchanged. No red marking, no grid, no text in the result.{extra}")


def gen_one(p, imgs, ar, path, check=None):
    """Up to 3 attempts: retries on overload, empty answer or leftover red marking."""
    cfg = types.GenerateContentConfig(response_modalities=["IMAGE"],
                                      image_config=types.ImageConfig(aspect_ratio=ar),
                                      automatic_function_calling=NOAFC)
    for attempt in range(3):
        try:
            r = client.models.generate_content(model=MODEL, contents=imgs + [p], config=cfg)
        except Exception as e:
            if any(x in str(e) for x in ("503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED")) and attempt < 2:
                time.sleep(6 * (attempt + 1))
                continue
            print("gen error:", str(e)[:300], flush=True)
            return False
        im = None
        for cand in (r.candidates or []):
            for part in ((cand.content.parts if cand.content else None) or []):
                if part.inline_data and part.inline_data.data:
                    im = Image.open(io.BytesIO(part.inline_data.data)).convert("RGB")
        if im is None:
            print("gen: no image in answer", flush=True)
            continue
        if check and not check(im):
            print("gen: rejected by check, retrying", flush=True)
            continue
        im.save(path, quality=90)
        return True
    return False


def tg_text(text):
    if not (TG_TOKEN and TG_CHAT):
        return
    try:
        r = httpx.post(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
                       data={"chat_id": TG_CHAT, "text": text}, timeout=30)
        if r.status_code != 200:
            print("tg error:", r.text[:300], flush=True)
    except Exception as e:
        print("tg error:", str(e)[:300], flush=True)


def send_mail(lid, email, phone, size, folder, wish=""):
    """Polish e-mail to the partner (MAIL_TO) with the client's marked photo and AI images attached.
    Returns "ok" or a short error text (Russian, it goes to Telegram)."""
    host, user, pwd, to = (os.getenv(k, "") for k in ("SMTP_HOST", "SMTP_USER", "SMTP_PASS", "MAIL_TO"))
    if not (host and user and pwd and to):
        return "SMTP или MAIL_TO не заданы в .env"
    port = int(os.getenv("SMTP_PORT", "465") or 465)
    files = [("zdjecie-z-zaznaczeniem.jpg", "zone.jpg")] + [(f"wizualizacja-{n}.jpg", f"v{n}.jpg") for n in (1, 2, 3)]
    files = [(an, fn) for an, fn in files if os.path.exists(os.path.join(folder, fn))]
    n_ai = len(files) - 1
    when = datetime.now(TZ).strftime("%d.%m.%Y %H:%M")
    ai_line = (f"Wizualizacje AI ({n_ai} z 3) oraz zdjęcie klienta z zaznaczonym miejscem (czerwony obszar) są w załącznikach. "
               "Wizualizacje są poglądowe i mogą zawierać błędy."
               if n_ai else
               "Wizualizacje AI nie zostały przygotowane. W załączniku jest zdjęcie klienta z zaznaczonym miejscem (czerwony obszar).")
    body = (f"Nowe zapytanie ze strony wizualizacji wiat (AI).\n\n"
            f"Model: {SIZES[size]['label']}\n"
            f"E-mail klienta: {email}\n"
            f"Telefon: {phone or 'nie podano'}\n"
            + (f"Uwagi klienta: {wish}\n" if wish else "") +
            f"Data: {when}\n\n"
            f"{ai_line}\n\n"
            f"Aby odpowiedzieć klientowi, wystarczy odpisać na tę wiadomość.\n")
    msg = EmailMessage()
    msg["Subject"] = f"Nowe zapytanie - wizualizacja wiaty ({SIZES[size]['label']})"
    msg["From"] = formataddr((os.getenv("MAIL_FROM_NAME", "Wizualizacja AI"), user))
    msg["To"] = to
    msg["Reply-To"] = email
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=user.split("@")[-1])
    msg.set_content(body)
    for an, fn in files:
        with open(os.path.join(folder, fn), "rb") as fh:
            msg.add_attachment(fh.read(), maintype="image", subtype="jpeg", filename=an)
    try:
        ctx = ssl.create_default_context()
        if port == 465:
            with smtplib.SMTP_SSL(host, port, timeout=30, context=ctx) as sm:
                sm.login(user, pwd)
                sm.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=30) as sm:
                sm.starttls(context=ctx)
                sm.login(user, pwd)
                sm.send_message(msg)
        return "ok"
    except Exception as e:
        return f"ошибка: {str(e)[:150]}"


def send_client_mail(email, size, folder):
    """Polish e-mail to the CLIENT (only carportactive.pl) with the AI variants attached, sent from kontakt@carportactive.pl.
    Settings in .env: CA_SMTP_USER, CA_SMTP_PASS (+ optional CA_SMTP_HOST, CA_SMTP_PORT, CA_FROM_NAME).
    Returns "ok", None (nothing to send) or a short error text (Russian, it goes to Telegram)."""
    user, pwd = os.getenv("CA_SMTP_USER", ""), os.getenv("CA_SMTP_PASS", "")
    if not (user and pwd):
        return "CA_SMTP_USER/CA_SMTP_PASS не заданы в .env"
    host = os.getenv("CA_SMTP_HOST", "smtp.mail.ovh.net")
    port = int(os.getenv("CA_SMTP_PORT", "465") or 465)
    files = [(f"wizualizacja-wiaty-{n}.jpg", f"v{n}.jpg") for n in (1, 2, 3)]
    files = [(an, fn) for an, fn in files if os.path.exists(os.path.join(folder, fn))]
    if not files:
        return None
    body = ("Dzień dobry,\n\n"
            f"w załącznikach są wizualizacje wiaty na zdjęciu Twojego podwórka ({len(files)} z 3), model: {SIZES[size]['label']}.\n"
            "Wizualizacje AI są poglądowe - dokładne miejsce, wymiary i układ dobierze nasz specjalista na miejscu.\n\n"
            "Odezwiemy się na podany kontakt. Możesz też po prostu odpowiedzieć na tę wiadomość.\n\n"
            "Wymiary, ceny i konfigurator wiaty: https://carportactive.pl/\n\n"
            "Pozdrawiamy,\nCarportActive\n")
    msg = EmailMessage()
    msg["Subject"] = "Twoja wizualizacja wiaty - CarportActive"
    msg["From"] = formataddr((os.getenv("CA_FROM_NAME", "CarportActive"), user))
    msg["To"] = email
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=user.split("@")[-1])
    msg.set_content(body)
    for an, fn in files:
        with open(os.path.join(folder, fn), "rb") as fh:
            msg.add_attachment(fh.read(), maintype="image", subtype="jpeg", filename=an)
    try:
        ctx = ssl.create_default_context()
        if port == 465:
            with smtplib.SMTP_SSL(host, port, timeout=30, context=ctx) as sm:
                sm.login(user, pwd)
                sm.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=30) as sm:
                sm.starttls(context=ctx)
                sm.login(user, pwd)
                sm.send_message(msg)
        return "ok"
    except Exception as e:
        return f"ошибка: {str(e)[:150]}"


def notify_all(lid, email, phone, size, labels, folder, reason=None, src="", wish=""):
    mail = None
    if src == "viaty":
        mail = send_mail(lid, email, phone, size, folder, wish)
        if mail != "ok":
            print("mail error:", mail, flush=True)
    client_mail = None
    if src != "viaty" and not reason:   # carportactive.pl: warianty idą też do klienta, z kontakt@carportactive.pl
        client_mail = send_client_mail(email, size, folder)
        if client_mail not in (None, "ok"):
            print("client mail error:", client_mail, flush=True)
    tg_notify(lid, email, phone, size, labels, folder, reason, src, mail, wish, client_mail)


def tg_notify(lid, email, phone, size, labels, folder, reason=None, src="", mail=None, wish="", client_mail=None):
    if not (TG_TOKEN and TG_CHAT):
        return
    names = ["zone.jpg"] + [f"v{n}.jpg" for n in (1, 2, 3) if os.path.exists(os.path.join(folder, f"v{n}.jpg"))]
    cap = (f"🆕 Новая заявка: визуализация\n"
           f"Модель: {SIZES[size]['label']}\n"
           f"Email: {email}\n"
           f"Телефон: {phone or '-'}\n"
           + (f"Пожелание: {wish}\n" if wish else "") +
           f"Источник: {'viaty.pl' if src == 'viaty' else 'carportactive.pl'}\n"
           + ("" if mail is None else
              f"Письмо ушло на {os.getenv('MAIL_TO', '')}\n" if mail == "ok" else f"⚠️ ПИСЬМО НЕ УШЛО: {mail}\n")
           + ("" if client_mail is None else
              "Клиенту отправлены варианты на e-mail\n" if client_mail == "ok" else f"⚠️ ПИСЬМО КЛИЕНТУ НЕ УШЛО: {client_mail}\n")
           + (f"ИИ не запускался: {reason}\n" if reason else f"Вариантов ИИ: {len(names) - 1} из 3\n") +
           f"Первое фото - разметка клиента. ID {lid}")
    fhs = [open(os.path.join(folder, n), "rb") for n in names]
    try:
        api = f"https://api.telegram.org/bot{TG_TOKEN}"
        if len(fhs) == 1:
            r = httpx.post(f"{api}/sendPhoto", data={"chat_id": TG_CHAT, "caption": cap},
                           files={"photo": ("zone.jpg", fhs[0], "image/jpeg")}, timeout=60)
        else:
            media = [{"type": "photo", "media": f"attach://p{i}"} for i in range(len(fhs))]
            media[0]["caption"] = cap
            files = {f"p{i}": (names[i], fh, "image/jpeg") for i, fh in enumerate(fhs)}
            r = httpx.post(f"{api}/sendMediaGroup", data={"chat_id": TG_CHAT, "media": json.dumps(media)},
                           files=files, timeout=60)
        if r.status_code != 200:
            print("tg error:", r.text[:300], flush=True)
    except Exception as e:
        print("tg error:", str(e)[:300], flush=True)
    finally:
        for fh in fhs:
            fh.close()


KEYBOARD = json.dumps({"keyboard": [[{"text": "▶️ Включить"}, {"text": "⏸ Выключить"}], [{"text": "📊 Статус"}]],
                       "resize_keyboard": True, "is_persistent": True})
HELP = ("Кнопки внизу: включить / выключить ИИ, статус.\n"
        "/limit 30 — сколько визуализаций в сутки на весь сайт\n"
        "/hours 7 22 — часы работы ИИ по польскому времени")


def tg_reply(text):
    try:
        httpx.post(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
                   data={"chat_id": TG_CHAT, "text": text, "reply_markup": KEYBOARD}, timeout=30)
    except Exception as e:
        print("tg error:", str(e)[:200], flush=True)


def handle_command(text):
    t = text.strip().lower()
    parts = t.split()
    if "включить" in t and "вы" not in t or t == "/on":
        set_setting("enabled", "1")
        return "Включено.\n\n" + status_text()
    if "выключить" in t or t == "/off":
        set_setting("enabled", "0")
        return "Выключено. Заявки продолжат приходить, но без картинок ИИ.\n\n" + status_text()
    if "статус" in t or t == "/status":
        return status_text()
    if parts and parts[0] == "/limit" and len(parts) == 2 and parts[1].isdigit():
        set_setting("global_limit", int(parts[1]))
        return "Лимит изменён.\n\n" + status_text()
    if parts and parts[0] == "/hours" and len(parts) == 3 and all(p.isdigit() for p in parts[1:]):
        a, b = int(parts[1]), int(parts[2])
        if 0 <= a < b <= 24:
            set_setting("hour_from", a)
            set_setting("hour_to", b)
            return "Часы изменены.\n\n" + status_text()
        return "Пример: /hours 7 22"
    return HELP + "\n\n" + status_text()


def bot_loop():
    offset = 0
    while True:
        try:
            r = httpx.get(f"https://api.telegram.org/bot{TG_TOKEN}/getUpdates",
                          params={"offset": offset, "timeout": 30}, timeout=40).json()
            for u in r.get("result", []):
                offset = u["update_id"] + 1
                m = u.get("message") or {}
                if str(m.get("chat", {}).get("id")) == str(TG_CHAT) and m.get("text"):
                    tg_reply(handle_command(m["text"]))
        except Exception as e:
            print("bot loop error:", str(e)[:200], flush=True)
            time.sleep(5)


app = FastAPI(docs_url=None, redoc_url=None)


@app.on_event("startup")
def start_bot():
    if TG_TOKEN and TG_CHAT:
        threading.Thread(target=bot_loop, daemon=True).start()


@app.post("/api/generate")
def generate(request: Request, photo: UploadFile = File(...), cells: str = Form(...),
             size: str = Form(...), email: str = Form(...), phone: str = Form(""),
             consent: str = Form(""), src: str = Form(""), wish: str = Form("")):
    email, phone = email.strip().lower()[:120], phone.strip()[:40]
    wish = " ".join(re.sub(r'[\x00-\x1f<>"`{}\[\]\\]', " ", wish).split())[:120]
    src = "viaty" if src.strip().lower() == "viaty" else ""
    if consent != "1":
        raise HTTPException(400, "Zaznacz zgodę na przetwarzanie danych.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise HTTPException(400, "Sprawdź adres e-mail.")
    if size not in SIZES:
        raise HTTPException(400, "Wybierz model wiaty.")
    labels = [x for x in cells.upper().split(",") if re.fullmatch(r"[A-H][1-8]", x)]
    if not labels:
        raise HTTPException(400, "Zaznacz na zdjęciu miejsce na wiatę.")
    cl = sorted({(COLS.index(x[0]), int(x[1]) - 1) for x in labels})

    ip = request.headers.get("x-real-ip") or (request.client.host if request.client else "")
    with db() as con:
        n = con.execute("SELECT COUNT(*) FROM leads WHERE gen=1 AND (email=? OR ip=?) AND created>?",
                        (email, ip, int(time.time()) - 86400)).fetchone()[0]
    if n >= DAILY_LIMIT:
        raise HTTPException(429, "Limit wizualizacji na dziś został wykorzystany. "
                                 "Nasz specjalista odezwie się z projektem.")

    raw = photo.file.read(MAXBYTES + 1)
    if len(raw) > MAXBYTES:
        raise HTTPException(400, "Zdjęcie jest za duże (max 15 MB).")
    try:
        yard = load_img(io.BytesIO(raw))
    except Exception:
        raise HTTPException(400, "Nie udało się odczytać zdjęcia. Użyj formatu JPG lub PNG.")

    lid = uuid.uuid4().hex[:12]
    folder = os.path.join(DATA, lid)
    os.makedirs(folder)
    zone = zone_img(yard, cl)
    yard.save(os.path.join(folder, "photo.jpg"), quality=90)
    zone.save(os.path.join(folder, "zone.jpg"), quality=90)
    blocked = ai_blocked()
    with db() as con:  # lead is saved before generation - even if AI fails
        con.execute("INSERT INTO leads (id,created,email,phone,size,cells,ip,gen,src,wish) VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (lid, int(time.time()), email, phone, size, ",".join(labels), ip, 0 if blocked else 1, src, wish))
    if blocked:
        threading.Thread(target=notify_all, args=(lid, email, phone, size, labels, folder, blocked, src, wish),
                         daemon=True).start()
        return {"id": lid, "images": [],
                "note": "Wizualizacje AI są teraz niedostępne. Twoje zgłoszenie dotarło do nas – "
                        "specjalista przygotuje projekt dla Twojego podwórka i odezwie się na podany kontakt."}

    r = yard.size[0] / yard.size[1]
    ar = min(RATIOS, key=lambda k: abs(RATIOS[k] - r))
    prompts = {1: prompt(size), 2: prompt(size, wish), 3: prompt(size, wish)}  # 1 = as marked, 2-3 = with the client's note
    base = red_frac(yard, cl)
    def check(im):
        im = im.resize(yard.size)
        if red_frac(im, cl) - base >= 0.08:
            return False
        d_yard = outside_diff(im, yard, cl)
        d_ref = min((outside_diff(im, rf, cl) for rf in REF_IMGS), default=999)
        if d_yard >= d_ref:
            print(f"gen: result looks like a reference photo (yard {d_yard:.0f} / ref {d_ref:.0f})", flush=True)
            return False
        return True
    with cf.ThreadPoolExecutor(3) as ex:
        futs = {n: ex.submit(gen_one, prompts[n], [yard, zone] + REF_IMGS, ar, os.path.join(folder, f"v{n}.jpg"), check)
                for n in (1, 2, 3)}
        ok = [n for n, f in futs.items() if f.result()]
    with db() as con:
        con.execute("UPDATE leads SET images=? WHERE id=?", (len(ok), lid))
    threading.Thread(target=notify_all, args=(lid, email, phone, size, labels, folder, None, src, wish), daemon=True).start()
    return {"id": lid, "images": [f"api/img/{lid}/{n}" for n in ok]}


@app.get("/api/img/{lid}/{n}")
def img(lid: str, n: int):
    if not re.fullmatch(r"[0-9a-f]{12}", lid) or n not in (1, 2, 3):
        raise HTTPException(404)
    path = os.path.join(DATA, lid, f"v{n}.jpg")
    if not os.path.exists(path):
        raise HTTPException(404)
    return FileResponse(path, media_type="image/jpeg")


@app.post("/api/contact")
def contact(request: Request, name: str = Form(""), contact: str = Form(""),
            module: str = Form(""), msg: str = Form("")):
    name, contact, module, msg = name.strip()[:120], contact.strip()[:120], module.strip()[:120], msg.strip()[:2000]
    if not name or not contact:
        raise HTTPException(400, "Podaj imię i telefon lub e-mail.")
    ip = request.headers.get("x-real-ip") or (request.client.host if request.client else "")
    with db() as con:
        n = con.execute("SELECT COUNT(*) FROM contacts WHERE ip=? AND created>?",
                        (ip, int(time.time()) - 86400)).fetchone()[0]
        if n >= 10:
            raise HTTPException(429, "Za dużo zapytań. Spróbuj jutro.")
        con.execute("INSERT INTO contacts (created,name,contact,module,msg,ip) VALUES (?,?,?,?,?,?)",
                    (int(time.time()), name, contact, module, msg, ip))
    threading.Thread(target=tg_text, daemon=True, args=(
        f"📩 Заявка с формы лендинга\nИмя: {name}\nКонтакт: {contact}\n"
        f"Модуль: {module or '—'}\nСообщение: {msg or '—'}",)).start()
    return {"ok": True}
