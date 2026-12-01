#!/usr/bin/env python3
# Отчёт в Telegram: сколько человек зашло по коротким адресам carportactive.pl/<город> за вчера.
# Использование: python3 studio/raport.py          - отправить отчёт за вчера
#                python3 studio/raport.py --dry    - только показать на экране, ничего не отправлять
#                python3 studio/raport.py --dzis   - считать за сегодня (для проверки)
import os, re, sys, urllib.parse, urllib.request
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
LOG = os.environ.get("RAPORT_LOG", "/var/log/nginx/carportactive.access.log")
MIESIACE = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}
BOT = re.compile(r"bot|crawl|spider|slurp|preview|monitor|uptime|curl|python|wget|headless", re.I)
LINIA = re.compile(r'^(\S+) \S+ \S+ \[(\d+)/(\w+)/(\d+):[^\]]*\] "(?:GET|HEAD) (\S+) [^"]*" (\d{3}) \S+ "[^"]*" "([^"]*)"')


def env():
    d = {}
    f = BASE / "pseo" / ".env"
    if f.exists():
        for l in f.read_text(encoding="utf-8").splitlines():
            if "=" in l and not l.startswith("#"):
                k, v = l.split("=", 1)
                d[k.strip()] = v.strip().strip('"').strip("'")
    return d


def wyslij(tekst, dry):
    print(tekst)
    if dry:
        return
    e = env()
    if not (e.get("TG_TOKEN") and e.get("TG_CHAT")):
        sys.exit("Нет TG_TOKEN/TG_CHAT в pseo/.env")
    data = urllib.parse.urlencode({"chat_id": e["TG_CHAT"], "text": tekst, "disable_web_page_preview": "true"}).encode()
    urllib.request.urlopen(f"https://api.telegram.org/bot{e['TG_TOKEN']}/sendMessage", data=data, timeout=20)


def main():
    dry = "--dry" in sys.argv
    dzien = date.today() if "--dzis" in sys.argv else date.today() - timedelta(days=1)
    miasta = {p.name for p in (BASE / "static" / "okolice").iterdir() if p.is_dir()}
    hity = defaultdict(list)
    przeczytano = 0
    for plik in (LOG, LOG + ".1"):
        if not os.path.exists(plik):
            continue
        try:
            with open(plik, encoding="utf-8", errors="replace") as f:
                for l in f:
                    m = LINIA.match(l)
                    if not m:
                        continue
                    ip, d, mon, y, sciezka, kod, ua = m.groups()
                    if (int(y), MIESIACE.get(mon), int(d)) != (dzien.year, dzien.month, dzien.day):
                        continue
                    przeczytano += 1
                    slug = sciezka.split("?")[0].strip("/")
                    if kod == "302" and slug in miasta and "/" not in sciezka.strip("/") and not BOT.search(ua):
                        hity[slug].append(ip)
        except PermissionError:
            wyslij(f"Короткие ссылки: не могу прочитать лог {plik} (нет прав)", dry)
            sys.exit(1)
    ds = dzien.strftime("%d.%m")
    if not hity:
        wyslij(f"Короткие ссылки carportactive.pl за {ds}: заходов не было.", dry)
        return
    wiersze = sorted(hity.items(), key=lambda kv: -len(kv[1]))
    linie = [f"/{s} - {len(ips)} (уник. {len(set(ips))})" for s, ips in wiersze]
    wszystkich = sum(len(v) for v in hity.values())
    wyslij(f"Короткие ссылки carportactive.pl за {ds}:\n" + "\n".join(linie) + f"\nВсего: {wszystkich}", dry)


main()
