#!/usr/bin/env python3
# Использование: python3 studio/nalozyc.py <slug>
# Берёт studio/surowe/<slug>.mp4, накладывает мягкую плашку со слоганом (город) или заголовком (статья),
# кладёт результат в studio/finisz/<slug>.mp4. Нужны ffmpeg и Pillow.
import subprocess, sys, tempfile, textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prompt import BASE, miasto, artykul  # те же функции, что в prompt.py

STUDIO = BASE / "studio"
OD, DO = 5.5, 7.6          # секунды, когда плашка видна
FADE = 0.5                 # плавное появление и исчезновение
KOLOR_PLASZKI = (56, 62, 66, 205)   # RAL 7016 #383e42, полупрозрачный
KOLOR_AKCENT = (63, 127, 51, 255)   # зелёный сайта #3f7f33
FONTY = [
    STUDIO / "font.ttf",   # свой шрифт: положи сюда файл, если хочешь другой
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def znajdz_font(rozmiar):
    from PIL import ImageFont
    for f in FONTY:
        if Path(f).exists():
            return ImageFont.truetype(str(f), rozmiar)
    sys.exit("Не нашёл шрифт. Положи любой .ttf с польскими буквами в studio/font.ttf")


def rozmiar_wideo(plik):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                   "-show_entries", "stream=width,height,r_frame_rate,duration",
                                   "-of", "csv=p=0", str(plik)], text=True).strip().split(",")
    w, h = int(out[0]), int(out[1])
    a, b = out[2].split("/")
    return w, h, float(a) / float(b), float(out[3])


def linie(slug):
    m = miasto(slug)
    if m:
        return [("montaż wiaty samochodowej", 0.052), (m, 0.085)]
    a = artykul(slug)
    if a:
        return [(l, 0.050) for l in textwrap.wrap(a["tytul"], 26)[:3]]
    sys.exit(f"Не нашёл страницу '{slug}'")


def zrob_plaszke(wiersze, szer_wideo, plik):
    from PIL import Image, ImageDraw
    pad_x, pad_y, odstep = int(szer_wideo * 0.05), int(szer_wideo * 0.035), int(szer_wideo * 0.015)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    elementy = []
    for tekst, wzgl in wiersze:
        font = znajdz_font(int(szer_wideo * wzgl))
        box = tmp.textbbox((0, 0), tekst, font=font)
        elementy.append((tekst, font, box[2] - box[0], box[3] - box[1], box[1]))
    szer = max(e[2] for e in elementy) + 2 * pad_x
    akcent = max(4, int(szer_wideo * 0.008))
    wys = sum(e[3] for e in elementy) + odstep * (len(elementy) - 1) + 2 * pad_y + akcent + 2 * odstep
    img = Image.new("RGBA", (szer, wys), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, szer - 1, wys - 1), radius=int(szer_wideo * 0.04), fill=KOLOR_PLASZKI)
    y = pad_y
    for tekst, font, w, h, off in elementy:
        d.text(((szer - w) // 2, y - off), tekst, font=font, fill=(255, 255, 255, 255))
        y += h + odstep
    dl = int(szer * 0.22)
    y += odstep
    d.rounded_rectangle(((szer - dl) // 2, y, (szer + dl) // 2, y + akcent), radius=akcent // 2, fill=KOLOR_AKCENT)
    img.save(plik)


def main():
    if len(sys.argv) != 2:
        sys.exit("Użycie: python3 studio/nalozyc.py <slug>")
    slug = sys.argv[1].strip("/").split("/")[-1]
    wejscie = STUDIO / "surowe" / (slug + ".mp4")
    if not wejscie.exists():
        sys.exit(f"Нет файла {wejscie}")
    w, h, fps, dur = rozmiar_wideo(wejscie)
    wyjscie = STUDIO / "finisz" / (slug + ".mp4")
    wyjscie.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        png = Path(t) / "plaszka.png"
        zrob_plaszke(linie(slug), w, png)
        filtr = (f"[1:v]format=rgba,fade=t=in:st={OD}:d={FADE}:alpha=1,"
                 f"fade=t=out:st={DO - FADE}:d={FADE}:alpha=1[p];"
                 f"[0:v][p]overlay=x=(W-w)/2:y=H*0.07:shortest=1,format=yuv420p[v]")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wejscie),
                        "-loop", "1", "-framerate", str(fps), "-t", str(dur), "-i", str(png),
                        "-filter_complex", filtr, "-map", "[v]", "-map", "0:a?", "-c:a", "copy",
                        "-movflags", "+faststart", str(wyjscie)], check=True)
    print("Готово:", wyjscie)


if __name__ == "__main__":
    main()
