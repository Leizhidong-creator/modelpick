#!/usr/bin/env python3
"""Render the ModelPick 0.3 intro film.

Voice: Kokoro ONNX, am_michael at 0.93 — the same voice and pace as the 0.2 cut.
Visuals: Pillow at 1920x1080, 24fps, in the "Instrument" palette (ink, ivory, one
gold signal, hairline rules) so the film and the site are the same object.

    python scripts/make_film.py
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
WORK = ASSETS / "_film"
FRAMES = WORK / "frames"

W, H, FPS = 1920, 1080, 24
VOICE, RATE, GAP = "am_michael", 0.93, 0.62
SR = 24000

INK = (8, 8, 10)
PAPER = (237, 233, 224)
PAPER2 = (201, 196, 186)
DIM = (139, 136, 128)
DIM2 = (106, 103, 96)
GOLD = (214, 178, 107)
SAGE = (143, 191, 159)
LINE = (35, 35, 41)

GEORGIA = "C:/Windows/Fonts/georgia.ttf"
GEORGIA_I = "C:/Windows/Fonts/georgiai.ttf"
CONSOLA = "C:/Windows/Fonts/consola.ttf"


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def text(draw, xy, body, f, fill, anchor="la"):
    draw.text(xy, body, font=f, fill=fill, anchor=anchor)


def rule(draw, y, x0=140, x1=W - 140, fill=LINE, w=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=w)


def fade_in(t, start, dur=0.55):
    return max(0.0, min(1.0, (t - start) / dur))


def mix(colour, alpha, bg=INK):
    return tuple(int(bg[i] + (colour[i] - bg[i]) * alpha) for i in range(3))


def rise(t, start, dur=0.7, dist=26):
    """Return an (alpha, dy) pair for a soft upward entrance."""
    a = fade_in(t, start, dur)
    return a, int(dist * (1 - a))


# ---------------------------------------------------------------- scenes

def scene_title(d, t):
    a, dy = rise(t, 0.15, 0.9, 34)
    text(d, (140, 300 + dy), "ModelPick", font(GEORGIA, 132), mix(PAPER, a))
    a2, dy2 = rise(t, 0.55, 0.9, 22)
    text(d, (146, 452 + dy2), "The model router for AI agents.", font(GEORGIA_I, 52), mix(PAPER2, a2))
    if t > 1.1:
        rule(d, 540, 140, 140 + int((W - 280) * fade_in(t, 1.1, 0.7)), mix(GOLD, fade_in(t, 1.1, 0.7)))
    a3 = fade_in(t, 1.45)
    text(d, (140, 578), "priced per solved task", font(CONSOLA, 22), mix(DIM, a3))


def scene_problem(d, t):
    a, dy = rise(t, 0.0, 0.7)
    text(d, (140, 430 + dy), "One model", font(GEORGIA, 118), mix(PAPER, a))
    a2, dy2 = rise(t, 0.45, 0.7, 26)
    text(d, (140, 556 + dy2), "for everything.", font(GEORGIA, 118), mix(GOLD, a2))


ROWS = [
    ("classify a support ticket", "frontier price"),
    ("draft a caption", "frontier price"),
    ("generate a barrel prop", "frontier price"),
]


def scene_rows(d, t, base):
    for i, (task, cost) in enumerate(ROWS):
        a, dy = rise(t, base + i * 0.55, 0.5, 18)
        y = 320 + i * 118
        text(d, (170, y + dy), task, font(GEORGIA, 54), mix(PAPER2, a))
        text(d, (W - 170, y + dy), cost, font(CONSOLA, 24), mix(DIM2, a), anchor="ra")
        rule(d, y + 62, 170, W - 170, mix(LINE, a))


def scene_verdict(d, t, base):
    a, dy = rise(t, base, 0.7, 24)
    text(d, (140, 780 + dy), "Most of that spend", font(GEORGIA, 72), mix(PAPER, a))
    a2, dy2 = rise(t, base + 0.4, 0.7, 24)
    text(d, (140, 866 + dy2), "never needed a frontier model.", font(GEORGIA_I, 72), mix(GOLD, a2))


FORMULA = [
    ("unit price", "list price of one call"),
    ("×  expected attempts", "the retries a weaker model needs"),
    ("=  cost per solved task", "dollars per usable output"),
]


def scene_formula(d, t, base, upto=3):
    a, dy = rise(t, base, 0.6, 20)
    text(d, (140, 300 + dy), "The number that matters", font(CONSOLA, 20), mix(GOLD, a))
    for i, (head, sub) in enumerate(FORMULA[:upto]):
        ai, dyi = rise(t, base + 0.3 + i * 0.5, 0.5, 16)
        y = 380 + i * 150
        text(d, (150, y + dyi), head, font(GEORGIA, 62), mix(PAPER, ai))
        text(d, (150, y + 74 + dyi), sub, font(CONSOLA, 22), mix(DIM, ai))


STATS = [("42", "models"), ("5", "modalities"), ("20", "task nodes")]


def scene_stats(d, t, base):
    a, dy = rise(t, base, 0.6, 20)
    text(d, (140, 300 + dy), "Coverage", font(CONSOLA, 20), mix(GOLD, a))
    for i, (n, label) in enumerate(STATS):
        ai, dyi = rise(t, base + 0.25 + i * 0.3, 0.5, 16)
        y = 400 + i * 170
        text(d, (150, y + dyi), n, font(GEORGIA, 112), mix(PAPER, ai))
        text(d, (300, y + 60 + dyi), label, font(CONSOLA, 26), mix(DIM, ai))


CHIPS = ["text in the image", "rigging", "a 30-second take", "1M context", "open weights"]


def scene_chips(d, t, base):
    a, dy = rise(t, base, 0.6, 20)
    text(d, (140, 330 + dy), "Constraints first.", font(GEORGIA, 86), mix(PAPER, a))
    a2, dy2 = rise(t, base + 0.35, 0.6, 18)
    text(d, (146, 432 + dy2), "The wrong model is rejected before it is scored.", font(CONSOLA, 24), mix(DIM, a2))
    x, y = 146, 520
    f = font(CONSOLA, 24)
    for i, chip in enumerate(CHIPS):
        ai = fade_in(t, base + 0.6 + i * 0.22)
        w = d.textlength(chip, font=f) + 44
        if x + w > W - 140:
            x, y = 146, y + 78
        d.rounded_rectangle([x, y, x + w, y + 54], radius=4, outline=mix(GOLD, ai * 0.55), width=1)
        text(d, (x + 22, y + 26), chip, f, mix(PAPER2, ai))
        x += w + 14


PICK = [
    ("3D asset generation", "high confidence", DIM),
    ("Tripo H3.1  · Tripo", "", PAPER),
    ("quality   94      score  80.6 / 100", "", PAPER2),
    ("cost      $0.21  per usable asset", "", GOLD),
    ("          $0.20 raw  ×  1.07 attempts", "", DIM2),
    ("#2  Hunyuan3D 3.1 Pro   $0.59", "", DIM),
    ("#3  Meshy 7.1           $1.34", "", DIM),
]


def scene_pick(d, t, base):
    a, dy = rise(t, base, 0.6, 20)
    text(d, (140, 250 + dy), "One node, priced", font(CONSOLA, 20), mix(GOLD, a))
    x0, y0, x1, y1 = 140, 310, 1240, 830
    d.rectangle([x0, y0, x1, y1], outline=mix(LINE, fade_in(t, base + 0.1)), width=1)
    d.rectangle([x0, y0, x1, y0 + 52], fill=mix((16, 16, 20), fade_in(t, base + 0.1)))
    text(d, (x0 + 22, y0 + 26), "modelpick — bash", font(CONSOLA, 18), mix(DIM2, fade_in(t, base + 0.1)))
    d.line([(x0, y0 + 52), (x1, y0 + 52)], fill=mix(LINE, fade_in(t, base + 0.1)), width=1)
    y = y0 + 108
    f = font(CONSOLA, 26)
    for i, (body, note, colour) in enumerate(PICK):
        ai = fade_in(t, base + 0.45 + i * 0.34)
        text(d, (x0 + 30, y), body, f, mix(colour, ai))
        if note:
            text(d, (x0 + 30 + d.textlength(body, font=f) + 22, y), note, font(CONSOLA, 20), mix(DIM2, ai))
        y += 30 if not body.startswith("#") else 30
        y += 30
        if i == 5:
            y += 12


PIPE = [
    ("1", "Writing", "Gemini 4 Hydrogen", "$0.03"),
    ("2", "Image", "Nano Banana 2.1", "$0.04"),
    ("3", "Video", "Veo 3.1 Fast", "$0.60"),
    ("4", "Voice", "Voxtral TTS 3", "$0.02"),
    ("5", "Music", "Lyria 3.5", "$0.09"),
]


def scene_pipeline(d, t, base):
    a, dy = rise(t, base, 0.6, 20)
    text(d, (140, 250 + dy), "A deliverable is not one call", font(CONSOLA, 20), mix(GOLD, a))
    for i, (n, label, model, cost) in enumerate(PIPE):
        ai, dyi = rise(t, base + 0.3 + i * 0.3, 0.45, 14)
        y = 330 + i * 92
        text(d, (150, y + dyi), n, font(CONSOLA, 22), mix(GOLD, ai))
        text(d, (200, y + dyi), label, font(CONSOLA, 24), mix(DIM2, ai))
        text(d, (430, y + dyi), model, font(GEORGIA, 40), mix(PAPER, ai))
        text(d, (W - 150, y + dyi), cost, font(CONSOLA, 26), mix(SAGE, ai), anchor="ra")
        rule(d, y + 52, 150, W - 150, mix(LINE, ai * 0.8))
    at, dyt = rise(t, base + 1.9, 0.5, 12)
    text(d, (150, 810 + dyt), "Total $0.77 per run", font(GEORGIA, 44), mix(GOLD, at))
    text(d, (560, 828 + dyt), "retries included", font(CONSOLA, 22), mix(DIM2, at))


SOURCES = [
    ("Step 5", "stepfun pricing", "2026-12-03"),
    ("GLM-5.4", "zhipuai pricing", "2026-12-03"),
    ("Tripo H3.1", "tripo docs", "2026-11-19"),
]


def scene_evidence(d, t, base, upto=3):
    a, dy = rise(t, base, 0.6, 20)
    text(d, (140, 300 + dy), "Every number is dated.", font(GEORGIA, 76), mix(PAPER, a))
    a2, dy2 = rise(t, base + 0.35, 0.6, 20)
    text(d, (140, 392 + dy2), "And says where it came from.", font(GEORGIA, 76), mix(PAPER2, a2))
    for i, (model, source, date) in enumerate(SOURCES[:upto]):
        ai, dyi = rise(t, base + 0.7 + i * 0.4, 0.45, 14)
        y = 520 + i * 86
        text(d, (150, y + dyi), model, font(GEORGIA, 36), mix(PAPER, ai))
        text(d, (560, y + 12 + dyi), source, font(CONSOLA, 22), mix(DIM, ai))
        text(d, (W - 160, y + 12 + dyi), date, font(CONSOLA, 22), mix(GOLD, ai), anchor="ra")
        rule(d, y + 44, 150, W - 160, mix(LINE, ai * 0.85))
    a3, dy3 = rise(t, base + 2.0, 0.6, 18)
    text(d, (146, 830 + dy3), "Where a score is a guess, the tool says so.", font(CONSOLA, 26), mix(GOLD, a3))


def scene_close(d, t):
    a, dy = rise(t, 0.0, 0.8, 30)
    text(d, (W // 2, 470 + dy), "ModelPick", font(GEORGIA, 150), mix(PAPER, a), anchor="mm")
    a2 = fade_in(t, 0.5)
    text(d, (W // 2, 596), "Pick the model. Show the price.", font(GEORGIA_I, 46), mix(GOLD, a2), anchor="mm")
    a3 = fade_in(t, 0.9)
    text(d, (W // 2, 690), "npm install -g modelpick", font(CONSOLA, 28), mix(DIM, a3), anchor="mm")


# ---------------------------------------------------------------- timeline

SEGMENTS = [
    {"vo": "Your agent can build almost anything.", "draw": "title", "hold": 0.5},
    {"vo": "But it still sends every step through one model.", "draw": "problem", "hold": 0.45},
    {"vo": "A frontier model to classify a ticket. To draft a caption. To make a barrel prop.",
     "draw": "rows", "hold": 0.35},
    {"vo": "Most of that spend never needed a frontier model.", "draw": "verdict", "hold": 0.55},
    {"vo": "ModelPick asks a different question at every node. Which model actually solves this one?",
     "draw": "formula", "hold": 0.3},
    {"vo": "Not the cheapest. The cheapest that still solves it.", "draw": "formula2", "hold": 0.35},
    {"vo": "Cost per solved task. Unit price, times the attempts it really takes.",
     "draw": "formula3", "hold": 0.4},
    {"vo": "Forty two models. Five modalities. Twenty task nodes.", "draw": "stats", "hold": 0.4},
    {"vo": "Constraints come first. Text in the image. Rigging. A thirty second take.",
     "draw": "chips", "hold": 0.4},
    {"vo": "Then the price. Then the key, and the endpoint.", "draw": "pick", "hold": 0.45},
    {"vo": "For a launch video, it plans the whole pipeline. Five models, one budget, before a single frame renders.",
     "draw": "pipeline", "hold": 0.45},
    {"vo": "Every number is dated, and says where it came from.", "draw": "evidence", "hold": 0.4},
    {"vo": "Where a score is a guess, it says so.", "draw": "evidence2", "hold": 0.4},
    {"vo": "That is the difference between a router and a price list.", "draw": "evidence3", "hold": 0.5},
    {"vo": "ModelPick. Pick the model. Show the price.", "draw": "close", "hold": 0.9},
]


def synth(kokoro, body):
    samples, sr = kokoro.create(body, voice=VOICE, speed=RATE, lang="en-us")
    if sr != SR:
        n = int(len(samples) * SR / sr)
        samples = np.interp(np.linspace(0, len(samples) - 1, n), np.arange(len(samples)), samples)
    return samples.astype(np.float32)


def build_audio(kokoro):
    pieces, cursor, timeline, srt = [], 0.0, [], []
    for i, seg in enumerate(SEGMENTS):
        audio = synth(kokoro, seg["vo"])
        dur = len(audio) / SR
        start = cursor
        pieces.append((start, audio))
        srt.append((i + 1, start, start + dur, seg["vo"]))
        timeline.append({**seg, "index": i, "start": start, "dur": dur, "end": start + dur})
        cursor = start + dur + seg["hold"] + GAP
    return pieces, cursor, timeline, srt


def bed(total):
    """A slow, quiet pad so the voice is not sitting on silence."""
    t = np.arange(int(total * SR)) / SR
    signal = np.zeros((len(t), 1), dtype=np.float32)
    for freq, amp in ((55.0, 0.020), (82.5, 0.012), (110.0, 0.008), (164.8, 0.004)):
        signal[:, 0] += amp * np.sin(2 * math.pi * freq * t + 0.6 * np.sin(2 * math.pi * 0.05 * t))
    swell = (0.55 + 0.45 * np.sin(2 * math.pi * 0.035 * t - 1.2)).astype(np.float32)
    return signal[:, 0] * swell


def srt_stamp(x):
    h, rem = divmod(x, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def main():
    if FRAMES.exists():
        shutil.rmtree(FRAMES)
    FRAMES.mkdir(parents=True)
    WORK.mkdir(exist_ok=True)

    print("loading voice…")
    kokoro = Kokoro(str(ASSETS / "_tts" / "kokoro-v1.0.onnx"), str(ASSETS / "_tts" / "voices-v1.0.bin"))
    pieces, total, timeline, srt = build_audio(kokoro)
    total += 1.0
    print(f"{len(SEGMENTS)} lines · {total:.1f}s")

    voice = np.zeros(int(total * SR), dtype=np.float32)
    for start, audio in pieces:
        i = int(start * SR)
        voice[i:i + len(audio)] += audio
    env = np.abs(voice).astype(np.float32)
    win = int(SR * 0.25)
    kernel = np.ones(win, dtype=np.float32) / win
    env = np.convolve(env, kernel, mode="same")
    duck = np.clip(1.0 - np.clip(env / 0.05, 0, 1) * 0.85, 0.15, 1.0).astype(np.float32)
    pad = bed(total) * duck * 0.9

    peak = float(np.max(np.abs(voice))) or 1.0
    mixed = (voice / peak * 0.82) + pad
    mixed = np.clip(mixed, -1.0, 1.0)
    sf.write(WORK / "mix.wav", np.stack([mixed, mixed], axis=1), SR)

    total_frames = int(total * FPS)
    for n in range(total_frames):
        t = n / FPS
        img = Image.new("RGB", (W, H), INK)
        d = ImageDraw.Draw(img)
        # hairline frame, always present
        d.rectangle([54, 54, W - 54, H - 54], outline=LINE, width=1)
        text(d, (140, H - 96), "MODELPICK  ·  0.3", font(CONSOLA, 17), DIM2)
        text(d, (W - 140, H - 96), "leizhidong-creator.github.io/modelpick", font(CONSOLA, 17), DIM2, anchor="ra")
        d.line([(140, H - 74), (W - 140, H - 74)], fill=LINE, width=1)
        d.line([(140, H - 74), (140 + (W - 280) * (t / total)), H - 74], fill=GOLD, width=1)

        seg = next((s for s in reversed(timeline) if t >= s["start"]), None)
        if seg:
            local = t - seg["start"]
            kind = seg["draw"]
            base = 0.0
            if kind == "title":
                scene_title(d, t)
            elif kind == "problem":
                scene_problem(d, local)
            elif kind == "rows":
                scene_rows(d, local, 0.0)
            elif kind == "verdict":
                scene_verdict(d, local, 0.0)
            elif kind == "formula":
                scene_formula(d, local, 0.0, 1)
            elif kind == "formula2":
                scene_formula(d, local, 0.0, 2)
            elif kind == "formula3":
                scene_formula(d, local, 0.0, 3)
            elif kind == "stats":
                scene_stats(d, local, 0.0)
            elif kind == "chips":
                scene_chips(d, local, 0.0)
            elif kind == "pick":
                scene_pick(d, local, 0.0)
            elif kind == "pipeline":
                scene_pipeline(d, local, 0.0)
            elif kind == "evidence":
                scene_evidence(d, local, 0.0, 1)
            elif kind == "evidence2":
                scene_evidence(d, local, 0.0, 2)
            elif kind == "evidence3":
                scene_evidence(d, local, 0.0, 3)
            elif kind == "close":
                scene_close(d, local)
        img.save(FRAMES / f"{n:05d}.png")
        if n % 240 == 0:
            print(f"  frame {n}/{total_frames}")

    print("encoding…")
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    out = ASSETS / "modelpick-intro.mp4"
    subprocess.run([
        ffmpeg, "-y", "-framerate", str(FPS), "-i", str(FRAMES / "%05d.png"),
        "-i", str(WORK / "mix.wav"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "160k",
        "-shortest", str(out)
    ], check=True, capture_output=True)

    still = Image.open(FRAMES / f"{int(1.2 * FPS):05d}.png")
    still.save(ASSETS / "modelpick-intro-thumb.png")

    with open(ASSETS / "modelpick-intro.srt", "w", encoding="utf-8") as fh:
        for i, a, b, body in srt:
            fh.write(f"{i}\n{srt_stamp(a)} --> {srt_stamp(b)}\n{body}\n\n")

    (WORK / "timeline.json").write_text(json.dumps(timeline, indent=2), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB, {total:.1f}s)")


if __name__ == "__main__":
    main()
