#!/usr/bin/env python3
"""Generate the README assets in the "Instrument" palette.

    python scripts/make_readme_assets.py

Writes:
  assets/social-preview.png   1280x640 social card / README banner
  assets/terminal-pick.png    CLI output, restyled
  assets/readme.gif           short loop for the top of the README
  assets/btn-site.png         gold call-to-action button
  assets/btn-film.png         outlined secondary button
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets"

INK = (8, 8, 10)
INK2 = (11, 11, 14)
SURF = (16, 16, 20)
PAPER = (237, 233, 224)
PAPER2 = (201, 196, 186)
DIM = (139, 136, 128)
DIM2 = (106, 103, 96)
GOLD = (214, 178, 107)
GOLD2 = (232, 205, 151)
SAGE = (143, 191, 159)
LINE = (35, 35, 41)
LINE2 = (26, 26, 32)

GEORGIA = "C:/Windows/Fonts/georgia.ttf"
GEORGIA_I = "C:/Windows/Fonts/georgiai.ttf"
CONSOLA = "C:/Windows/Fonts/consola.ttf"
CONSOLAB = "C:/Windows/Fonts/consolab.ttf"


def f(path, size):
    return ImageFont.truetype(path, size)


def grain(img, strength=10):
    """A whisper of noise so flat black does not band."""
    import random
    rnd = random.Random(7)
    px = img.load()
    w, h = img.size
    for y in range(0, h, 1):
        for x in range(0, w, 3):
            n = rnd.randint(-strength, strength)
            r, g, b = px[x, y]
            px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))
    return img


# ---------------------------------------------------------------- social card

def social_card():
    W, H = 1280, 640
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)

    # frame
    d.rectangle([28, 28, W - 28, H - 28], outline=LINE, width=1)

    d.text((70, 92), "MODELPICK  ·  0.3  ·  CATALOG 2026.12.03", font=f(CONSOLA, 13), fill=GOLD)
    d.text((66, 132), "ModelPick", font=f(GEORGIA, 78), fill=PAPER)
    d.text((70, 236), "The model router for AI agents.", font=f(GEORGIA_I, 34), fill=PAPER2)
    d.line([(70, 300), (70 + 250, 300)], fill=GOLD, width=1)
    d.text((70, 320), "priced per solved task", font=f(CONSOLA, 16), fill=DIM)
    d.text((70, 352), "coding · image · video · 3D · audio", font=f(CONSOLA, 16), fill=DIM2)

    # terminal panel
    x0, y0, x1, y1 = 636, 112, 1210, 528
    d.rectangle([x0, y0, x1, y1], fill=INK2, outline=LINE, width=1)
    d.rectangle([x0, y0, x1, y0 + 40], fill=SURF, outline=LINE, width=1)
    d.text((x0 + 16, y0 + 13), "modelpick — bash", font=f(CONSOLA, 12), fill=DIM2)
    for i, c in enumerate([DIM2, DIM2, GOLD]):
        d.ellipse([x1 - 66 + i * 18, y0 + 16, x1 - 60 + i * 18, y0 + 22], fill=c)

    lines = [
        ("$ modelpick pick \"3D sword for a Unity game\"", PAPER, 15),
        ("", None, 15),
        ("3D asset generation · high confidence", DIM, 14),
        ("", None, 14),
        ("Tripo H3.1  · Tripo", PAPER, 16),
        ("quality  94      score  80.6 / 100", PAPER2, 14),
        ("cost      $0.21  per usable asset", GOLD, 15),
        ("          $0.20 raw × 1.07 attempts", DIM2, 13),
        ("", None, 14),
        ("#2  Hunyuan3D 3.1 Pro   $0.59", DIM, 14),
        ("#3  Meshy 7.1           $1.34", DIM, 14),
        ("", None, 14),
        ("saves 6.2× vs Meshy 7.1", SAGE, 15),
        ("connect: export TRIPO_API_KEY=…", DIM2, 13),
    ]
    y = y0 + 62
    for body, colour, size in lines:
        if body:
            d.text((x0 + 20, y), body, font=f(CONSOLA, size), fill=colour)
        y += size + 11

    d.text((70, H - 86), "leizhidong-creator.github.io/modelpick", font=f(CONSOLA, 15), fill=GOLD)
    d.text((W - 70, H - 86), "MIT  ·  42 models  ·  zero dependencies", font=f(CONSOLA, 15), fill=DIM2, anchor="ra")

    grain(img, 6).save(A / "social-preview.png", optimize=True)
    print("social-preview.png")


# ---------------------------------------------------------------- CLI still

def terminal_still():
    W, H = 1400, 720
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], fill=INK2, outline=LINE, width=1)
    d.rectangle([0, 0, W, 46], fill=SURF)
    d.line([(0, 46), (W, 46)], fill=LINE, width=1)
    d.text((20, 15), "modelpick — bash", font=f(CONSOLA, 13), fill=DIM2)
    for i, c in enumerate([DIM2, DIM2, GOLD]):
        d.ellipse([W - 78 + i * 20, 19, W - 71 + i * 20, 26], fill=c)

    rows = [
        ("$ modelpick pick \"3D sword for a Unity game\"", PAPER, 19),
        ("", None, 19),
        ("3D asset generation  ·  high confidence", DIM, 17),
        ("", None, 17),
        ("Tripo H3.1  ·  Tripo", PAPER, 21),
        ("quality  94        score  80.6 / 100", PAPER2, 17),
        ("cost      $0.21  per usable asset", GOLD, 19),
        ("          $0.20 raw  ×  1.07 attempts", DIM2, 16),
        ("", None, 16),
        ("#2  Hunyuan3D 3.1 Pro    $0.59 / asset", DIM, 17),
        ("#3  Meshy 7.1            $1.34 / asset", DIM, 17),
        ("", None, 17),
        ("saves 6.2× vs Meshy 7.1", SAGE, 19),
        ("connect: export TRIPO_API_KEY=…", DIM2, 16),
    ]
    y = 78
    for body, colour, size in rows:
        if body:
            d.text((30, y), body, font=f(CONSOLA, size), fill=colour)
        y += size + 13
    grain(img, 5).save(A / "terminal-pick.png", optimize=True)
    print("terminal-pick.png")


# ---------------------------------------------------------------- loop

def readme_gif():
    """A single, controlled beat: type, pause, reveal, hold, loop."""
    W, H = 1040, 430
    FPS = 20
    PAD = 26

    command = 'modelpick pick "headline image for the launch"'
    result = [
        ("Image generation  ·  text-in-image required", DIM, 15),
        ("", None, 12),
        ("Nano Banana 2.1  ·  Google", PAPER, 19),
        ("cost  $0.04 per usable image", GOLD, 17),
        ("vs  GPT Image 2.6   $0.19", DIM2, 15),
        ("", None, 12),
        ("saved 78% on this node", SAGE, 17),
    ]

    row_y = []
    y = 150
    for body, colour, size in result:
        row_y.append(y)
        y += size + 16

    def base():
        img = Image.new("RGB", (W, H), INK)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W - 1, H - 1], outline=LINE, width=1)
        d.rectangle([0, 0, W, 44], fill=SURF)
        d.line([(0, 44), (W, 44)], fill=LINE, width=1)
        d.text((PAD, 15), "modelpick — bash", font=f(CONSOLA, 13), fill=DIM2)
        for i, c in enumerate([DIM2, DIM2, GOLD]):
            d.ellipse([W - 84 + i * 20, 18, W - 76 + i * 20, 26], fill=c)
        d.text((PAD, 78), "$", font=f(CONSOLA, 18), fill=GOLD)
        return img, d

    frames = []

    # 1. type the command, two characters per frame
    for n in range(0, len(command) + 1, 2):
        img, d = base()
        d.text((PAD + 22, 78), command[:n], font=f(CONSOLA, 18), fill=PAPER)
        if n < len(command):
            tail = d.textlength(command[:n], font=f(CONSOLA, 18))
            d.rectangle([PAD + 24 + tail, 78, PAD + 34 + tail, 100], fill=GOLD)
        frames.append(img)

    # 2. a short, honest pause — three dots, not a fake spinner
    for n in range(8):
        img, d = base()
        d.text((PAD + 22, 78), command, font=f(CONSOLA, 18), fill=PAPER)
        dots = "." * (1 + n % 3)
        d.text((PAD + 22, y - 26), dots, font=f(CONSOLA, 18), fill=DIM2)
        frames.append(img)

    # 3. results fade in, one line per beat
    for step in range(1, len(result) + 1):
        for sub in (0.45, 1.0):
            img, d = base()
            d.text((PAD + 22, 78), command, font=f(CONSOLA, 18), fill=PAPER)
            for idx in range(step):
                body, colour, size = result[idx]
                if not body:
                    continue
                alpha = sub if idx == step - 1 else 1.0
                tone = tuple(int(c * alpha) for c in colour)
                d.text((PAD + 22, row_y[idx]), body, font=f(CONSOLA, size), fill=tone)
            frames.append(img)

    # 4. hold on the finished frame
    img, d = base()
    d.text((PAD + 22, 78), command, font=f(CONSOLA, 18), fill=PAPER)
    for idx, (body, colour, size) in enumerate(result):
        if body:
            d.text((PAD + 22, row_y[idx]), body, font=f(CONSOLA, size), fill=colour)
    for _ in range(30):
        frames.append(img)

    # 5. a clean reset beat so the loop does not slam back
    for n in range(3):
        frames.append(frames[0])

    pal = frames[0].quantize(colors=48, method=Image.MEDIANCUT)
    qframes = [fr.quantize(palette=pal, dither=Image.NONE) for fr in frames]
    qframes[0].save(
        A / "readme-loop.gif",
        save_all=True,
        append_images=qframes[1:],
        duration=int(1000 / FPS),
        loop=0,
        optimize=True,
        disposal=1,
    )
    size = (A / "readme-loop.gif").stat().st_size / 1024
    print(f"readme-loop.gif ({len(frames)} frames, {size:.0f} KB)")


# ---------------------------------------------------------------- buttons

def button(name, label, filled, width=None):
    h = 54
    fnt = f(CONSOLA, 17)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    tw = int(tmp.textlength(label, font=fnt))
    w = width or tw + 64
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if filled:
        d.rounded_rectangle([0, 0, w - 1, h - 1], radius=4, fill=GOLD)
        d.text((w // 2, h // 2 - 1), label, font=fnt, fill=(10, 10, 12), anchor="mm")
    else:
        d.rounded_rectangle([0, 0, w - 1, h - 1], radius=4, outline=GOLD, width=1)
        d.text((w // 2, h // 2 - 1), label, font=fnt, fill=GOLD, anchor="mm")
    img.save(A / name, optimize=True)
    print(name)


if __name__ == "__main__":
    social_card()
    terminal_still()
    readme_gif()
    button("btn-site.png", "OPEN THE WEBSITE  →", True)
    button("btn-film.png", "WATCH THE 78s FILM", False)
