#!/usr/bin/env python3
"""Render the ModelPick intro film — v3, paper edition.

Design brief:
  - Warm paper ground, not black. Dark is reserved for the one moment a
    terminal appears, so the contrast means something.
  - Motion carries the argument: a bar grows and splits, a pipeline draws
    itself, a filter strikes models out, a counter climbs.
  - Bilingual subtitles are burned in, so the film works muted.

Voice: Kokoro ONNX, am_michael at 0.93 — unchanged from the previous cut.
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
VOICE, RATE, GAP = "am_michael", 0.93, 0.55
SR = 24000

PAPER = (243, 238, 228)
PAPER2 = (233, 226, 213)
INK = (24, 22, 26)
INK2 = (58, 55, 62)
INK3 = (110, 105, 112)
GOLD = (172, 128, 52)
SAGE = (72, 118, 88)
RUST = (170, 78, 58)
LINE = (206, 197, 182)
DARK = (20, 20, 24)
DARKL = (232, 228, 220)

SERIF = "C:/Windows/Fonts/georgia.ttf"
SERIF_I = "C:/Windows/Fonts/georgiai.ttf"
MONO = "C:/Windows/Fonts/consola.ttf"
SANS = "C:/Windows/Fonts/segoeui.ttf"
CJK = "C:/Windows/Fonts/Noto Sans SC.ttf"

MARGIN = 120
SUB_Y = 892


def f(path, size):
    return ImageFont.truetype(path, size)


def ease(t, dur=1.0):
    x = max(0.0, min(1.0, t / dur if dur else 1.0))
    return 1 - (1 - x) ** 3


def clip(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def lerp(a, b, p):
    return a + (b - a) * p


def mix(a, b, p):
    p = clip(p)
    return tuple(int(a[i] + (b[i] - a[i]) * p) for i in range(3))


_GRAIN = None


def paper(size):
    """Warm ground with a whisper of grain and a soft vignette."""
    global _GRAIN
    if _GRAIN is None or _GRAIN.shape[:2] != (size[1], size[0]):
        rnd = np.random.default_rng(11)
        _GRAIN = np.clip(rnd.normal(0, 5.5, (size[1], size[0], 1)), -12, 12).astype(np.int16)
    base = np.zeros((size[1], size[0], 3), dtype=np.int16)
    base[:, :, :] = np.array(PAPER, dtype=np.int16)
    base += _GRAIN
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    d = np.sqrt(((xx - size[0] / 2) / size[0]) ** 2 + ((yy - size[1] / 2) / size[1]) ** 2)
    vig = (1 - np.clip(d * 1.55, 0, 1) * 0.09)[:, :, None]
    base = (base * vig).astype(np.int16)
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")


# ---------------------------------------------------------------- chrome

def chrome(d, t, total, section, idx, n):
    d.line([(MARGIN, 70), (W - MARGIN, 70)], fill=LINE, width=1)
    d.text((MARGIN, 40), "MODELPICK", font=f(MONO, 15), fill=INK3)
    if section:
        d.text((W - MARGIN, 40), section.upper(), font=f(MONO, 15), fill=GOLD, anchor="ra")
    d.line([(MARGIN, 1014), (W - MARGIN, 1014)], fill=LINE, width=1)
    d.line([(MARGIN, 1014), (MARGIN + (W - 2 * MARGIN) * clip(t / total if total else 0), 1014)], fill=GOLD, width=2)
    d.text((MARGIN, 1028), f"{idx:02d} / {n:02d}", font=f(MONO, 13), fill=INK3)
    d.text((W - MARGIN, 1028), "catalog 2026.12.03", font=f(MONO, 13), fill=INK3, anchor="ra")


def subtitle(img, d, en, zh, p=1.0):
    """Burned-in bilingual caption. Drawn on a translucent band so it always reads."""
    if p <= 0.02:
        return
    band = Image.new("RGBA", (W, 128), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rectangle([0, 0, W, 128], fill=(243, 238, 228, int(226 * p)))
    img.paste(band, (0, SUB_Y - 26), band)
    d.text((W // 2, SUB_Y + 10), en, font=f(SANS, 30), fill=INK, anchor="mm")
    d.text((W // 2, SUB_Y + 58), zh, font=f(CJK, 28), fill=INK2, anchor="mm")


# ---------------------------------------------------------------- scenes

def s_title(d, t):
    p1 = ease(t, 0.75)
    d.text((W // 2, 372 - int(24 * (1 - p1))), "One model", font=f(SERIF, 148), fill=mix(PAPER, INK, p1), anchor="mm")
    p2 = ease(t - 0.5, 0.75)
    d.text((W // 2, 508 - int(24 * (1 - p2))), "for everything.", font=f(SERIF_I, 148), fill=mix(PAPER, GOLD, p2), anchor="mm")
    p3 = ease(t - 1.15, 0.9)
    d.line([(W // 2 - 290 * p3, 622), (W // 2 + 290 * p3, 622)], fill=mix(PAPER, INK, p3), width=2)
    p4 = ease(t - 1.55, 0.8)
    d.text((W // 2, 676), "MODELPICK  ·  THE MODEL ROUTER FOR AI AGENTS", font=f(MONO, 21), fill=mix(PAPER, INK3, p4), anchor="mm")


TASKS = [("classify a ticket", "$0.012"), ("draft a caption", "$0.019"), ("make a barrel prop", "$0.210")]


def s_problem(d, t):
    p = ease(t, 0.7)
    d.text((MARGIN, 236), "Your agent", font=f(SERIF, 88), fill=mix(PAPER, INK, p))
    d.text((MARGIN, 330), "uses one model", font=f(SERIF, 88), fill=mix(PAPER, INK, p))
    d.text((MARGIN, 424), "for every step.", font=f(SERIF_I, 88), fill=mix(PAPER, GOLD, ease(t - 0.35, 0.7)))

    for i, (label, price) in enumerate(TASKS):
        q = ease(t - 0.85 - i * 0.26, 0.55)
        if q <= 0:
            continue
        x = lerp(W + 40, W - MARGIN - 540, q)
        y = 250 + i * 112
        d.rounded_rectangle([x, y, x + 540, y + 92], radius=6, fill=mix(PAPER, PAPER2, q), outline=mix(PAPER, LINE, q), width=1)
        d.text((x + 26, y + 28), label, font=f(SANS, 26), fill=mix(PAPER, INK, q))
        d.text((x + 514, y + 24), price, font=f(MONO, 23), fill=mix(PAPER, RUST, q), anchor="ra")
        d.text((x + 514, y + 58), "frontier price", font=f(MONO, 14), fill=mix(PAPER, INK3, q), anchor="ra")


def s_bill(d, t):
    d.text((MARGIN, 190), "What you pay", font=f(SERIF, 74), fill=mix(PAPER, INK, ease(t, 0.6)))
    d.text((MARGIN, 276), "versus what it needed", font=f(SERIF_I, 74), fill=mix(PAPER, GOLD, ease(t - 0.25, 0.6)))

    x0, x1 = MARGIN, W - MARGIN
    y = 420
    grow = ease(t - 0.6, 1.1)
    wide = (x1 - x0) * grow
    d.rounded_rectangle([x0, y, x0 + wide, y + 92], radius=4, fill=mix(PAPER, (240, 220, 210), grow))
    if grow > 0.9:
        need = wide * 0.14
        d.rounded_rectangle([x0, y, x0 + need, y + 92], radius=4, fill=SAGE)
        for xx in range(int(x0 + need) + 8, int(x0 + wide) - 8, 13):
            d.line([(xx, y + 92), (xx + 30, y)], fill=mix((240, 220, 210), RUST, 0.45), width=2)

    lab = ease(t - 1.7, 0.6)
    d.text((x0 + 4, y + 110), "14% needed a frontier model", font=f(MONO, 19), fill=mix(PAPER, SAGE, lab))
    d.text((x1, y + 110), "86% did not", font=f(MONO, 19), fill=mix(PAPER, RUST, lab), anchor="ra")

    c = ease(t - 2.1, 1.1)
    d.text((MARGIN, 600), f"${3.40 * c:0.2f}", font=f(SERIF, 112), fill=mix(PAPER, INK, c))
    d.text((MARGIN + 300, 660), "per run, on work that never", font=f(MONO, 20), fill=mix(PAPER, INK3, c))
    d.text((MARGIN + 300, 692), "needed this model", font=f(MONO, 20), fill=mix(PAPER, INK3, c))


def s_formula(d, t, upto=3):
    d.text((MARGIN, 196), "COST PER SOLVED TASK", font=f(MONO, 19), fill=GOLD)
    rows = [("unit price", "the list price of one call", INK),
            ("× expected attempts", "the retries a weaker model really needs", INK),
            ("= cost per solved task", "dollars per usable output", GOLD)]
    for i, (head, sub, colour) in enumerate(rows[:upto]):
        p = ease(t - 0.2 - i * 0.5, 0.5)
        if p <= 0:
            continue
        y = 286 + i * 152
        d.text((MARGIN + int(26 * (1 - p)), y), head, font=f(SERIF, 72), fill=mix(PAPER, colour, p))
        d.text((MARGIN + 6, y + 84), sub, font=f(MONO, 19), fill=mix(PAPER, INK3, p))
        d.line([(MARGIN, y + 122), (MARGIN + 640 * ease(t - 0.2 - i * 0.5 - 0.3, 0.6), y + 122)], fill=LINE, width=1)


NODES = [("script", "Gemini 4 Hydrogen", "$0.03"), ("image", "Nano Banana 2.1", "$0.04"),
         ("video", "Veo 3.1 Fast", "$0.60"), ("voice", "Voxtral TTS 3", "$0.02")]


def s_nodes(d, t):
    d.text((MARGIN, 176), "One model per node", font=f(SERIF, 66), fill=INK)
    d.text((MARGIN, 250), "42 models · 5 modalities · 20 task nodes", font=f(SANS, 25), fill=INK3)

    y = 400
    x0 = MARGIN + 40
    step = (W - 2 * MARGIN - 80) / 3
    d.line([(x0, y), (x0 + step * 3 * ease(t - 0.3, 1.5), y)], fill=LINE, width=3)
    for i, (label, model, cost) in enumerate(NODES):
        p = ease(t - 0.5 - i * 0.38, 0.5)
        if p <= 0:
            continue
        x = x0 + step * i
        r = 16 * p
        d.ellipse([x - r, y - r, x + r, y + r], fill=mix(PAPER, GOLD, p))
        if r > 7:
            d.ellipse([x - r + 5, y - r + 5, x + r - 5, y + r - 5], fill=PAPER)
        d.text((x, y + 58), label, font=f(MONO, 17), fill=mix(PAPER, INK3, p), anchor="ma")
        d.text((x, y + 98), model, font=f(SANS, 21), fill=mix(PAPER, INK, p), anchor="ma")
        d.text((x, y + 136), cost, font=f(MONO, 21), fill=mix(PAPER, SAGE, p), anchor="ma")

    tot = ease(t - 2.6, 0.9)
    if tot > 0:
        d.text((MARGIN, 660), "total", font=f(MONO, 19), fill=INK3)
        d.text((MARGIN, 688), f"${0.77 * tot:0.2f}", font=f(SERIF, 88), fill=INK)
        d.text((MARGIN + 236, 744), "per run · retries included", font=f(MONO, 18), fill=INK3)


CHIPS = ["text in the image", "rigging", "30-second take", "1M context", "open weights"]
DEAD = {1, 3}


def s_filter(d, t):
    d.text((MARGIN, 176), "Constraints decide first", font=f(SERIF, 66), fill=INK)
    d.text((MARGIN, 250), "a wrong model is rejected before it is scored", font=f(SANS, 25), fill=INK3)

    for i, chip in enumerate(CHIPS):
        p = ease(t - 0.35 - i * 0.2, 0.5)
        if p <= 0:
            continue
        y = 360 + i * 82
        dead = i in DEAD
        kill = ease(t - 1.8 - i * 0.1, 0.6) if dead else 0
        x = MARGIN + int(28 * (1 - p)) - int(70 * kill)
        width = 460
        d.rounded_rectangle([x, y, x + width, y + 60], radius=4,
                            fill=mix(PAPER2, PAPER, kill), outline=mix(LINE, PAPER, kill), width=1)
        d.text((x + 22, y + 14), chip, font=f(MONO, 22), fill=mix(INK, INK3, kill))
        if kill > 0.05:
            d.line([(x + 18, y + 30), (x + 18 + (width - 36) * clip(kill * 1.4), y + 30)], fill=RUST, width=2)

    p = ease(t - 3.0, 0.7)
    if p > 0:
        d.text((W - MARGIN, 560), "5", font=f(SERIF, 104), fill=mix(PAPER, RUST, p), anchor="ra")
        d.text((W - MARGIN, 700), "models left from 42", font=f(MONO, 18), fill=mix(PAPER, INK3, p), anchor="ra")


PIPE = [("01", "writing", "Gemini 4 Hydrogen", 0.03), ("02", "image", "Nano Banana 2.1", 0.04),
        ("03", "video", "Veo 3.1 Fast", 0.60), ("04", "voice", "Voxtral TTS 3", 0.02),
        ("05", "music", "Lyria 3.5", 0.09)]


def s_pipeline(d, t):
    d.text((MARGIN, 168), "A deliverable is not one call", font=f(SERIF, 62), fill=INK)
    d.text((MARGIN, 236), "it is a pipeline, priced before anything renders", font=f(SANS, 24), fill=INK3)

    x = MARGIN + 46
    top = 336
    d.line([(x, top), (x, top + 480 * ease(t - 0.25, 1.5))], fill=LINE, width=2)

    running = 0.0
    for i, (num, label, model, cost) in enumerate(PIPE):
        p = ease(t - 0.4 - i * 0.36, 0.5)
        y = top + i * 92
        if p <= 0:
            continue
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=mix(PAPER, GOLD, p))
        d.text((x + 38, y - 20), num, font=f(MONO, 15), fill=mix(PAPER, INK3, p))
        d.text((x + 80, y - 24), label, font=f(SANS, 24), fill=mix(PAPER, INK2, p))
        d.text((x + 240, y - 26), model, font=f(SERIF, 32), fill=mix(PAPER, INK, p))
        d.text((W - MARGIN, y - 16), f"${cost:0.2f}", font=f(MONO, 23), fill=mix(PAPER, SAGE, p), anchor="ra")
        running += cost

    tot = ease(t - 2.4, 0.8)
    if tot > 0:
        d.text((MARGIN, 740), f"${running * tot:0.2f}", font=f(SERIF, 84), fill=INK)
        d.text((MARGIN + 236, 792), "estimated total, before a single frame renders", font=f(MONO, 18), fill=INK3)


SOURCES = [("Step 5", "stepfun pricing page", "2026-12-03"),
           ("GLM-5.4", "zhipuai pricing page", "2026-12-03"),
           ("Tripo H3.1", "tripo docs", "2026-11-19")]


def s_evidence(d, t, upto=3):
    d.text((MARGIN, 196), "Every number is dated,", font=f(SERIF, 70), fill=INK)
    d.text((MARGIN, 278), "and says where it came from.", font=f(SERIF_I, 70), fill=GOLD)

    for i, (model, source, date) in enumerate(SOURCES[:upto]):
        p = ease(t - 0.55 - i * 0.4, 0.5)
        if p <= 0:
            continue
        y = 430 + i * 92
        d.text((MARGIN, y), model, font=f(SERIF, 36), fill=mix(PAPER, INK, p))
        d.text((MARGIN + 400, y + 8), source, font=f(MONO, 20), fill=mix(PAPER, INK3, p))
        d.text((W - MARGIN, y + 8), date, font=f(MONO, 20), fill=mix(PAPER, GOLD, p), anchor="ra")
        d.line([(MARGIN, y + 58), (MARGIN + (W - 2 * MARGIN) * p, y + 58)], fill=LINE, width=1)

    q = ease(t - 2.0, 0.7)
    if q > 0:
        d.rounded_rectangle([MARGIN, 760, MARGIN + 680 * q, 824], radius=4, fill=mix(PAPER, PAPER2, q))
        d.text((MARGIN + 20, 776), "a guess is labelled a guess", font=f(MONO, 21), fill=mix(PAPER, RUST, q))


def s_close(d, t):
    d.text((W // 2, 320), "ModelPick", font=f(SERIF, 160), fill=mix(PAPER, INK, ease(t, 0.8)), anchor="mm")
    q = ease(t - 0.45, 0.8)
    d.line([(W // 2 - 250 * q, 428), (W // 2 + 250 * q, 428)], fill=mix(PAPER, GOLD, q), width=3)
    d.text((W // 2, 502), "Pick the model. Show the price.", font=f(SERIF_I, 48), fill=mix(PAPER, INK2, ease(t - 0.8, 0.8)), anchor="mm")
    s = ease(t - 1.25, 0.8)
    d.rounded_rectangle([W // 2 - 310, 596, W // 2 + 310, 668], radius=5, fill=mix(PAPER, DARK, s))
    d.text((W // 2, 632), "npm install -g modelpick", font=f(MONO, 27), fill=mix(DARK, DARKL, s), anchor="mm")
    u = ease(t - 1.8, 0.8)
    d.text((W // 2, 734), "leizhidong-creator.github.io/modelpick", font=f(MONO, 21), fill=mix(PAPER, GOLD, u), anchor="mm")


# ---------------------------------------------------------------- timeline

SEGMENTS = [
    {"vo": "Your agent can build almost anything.", "zh": "你的 agent，几乎什么都能做。",
     "scene": "title", "section": "the problem", "hold": 0.35},
    {"vo": "But it still sends every step through one model.", "zh": "但它把每一步，都交给同一个模型。",
     "scene": "problem", "section": "the problem", "hold": 0.25},
    {"vo": "A frontier model to classify a ticket. To draft a caption. To make a barrel prop.",
     "zh": "分类工单用旗舰模型，写文案也用，连一个木桶道具也是。", "scene": "problem", "section": "the problem", "hold": 0.25},
    {"vo": "Most of that spend never needed a frontier model.", "zh": "这些开销里，大部分根本不需要旗舰模型。",
     "scene": "bill", "section": "the bill", "hold": 0.35},
    {"vo": "ModelPick asks a different question at every node. Which model actually solves this one?",
     "zh": "ModelPick 在每个节点换一个问题：哪个模型真的能解决这一步？", "scene": "formula", "section": "the idea", "hold": 0.25},
    {"vo": "Not the cheapest. The cheapest that still solves it.", "zh": "不是最便宜的，而是能解决它里面最便宜的。",
     "scene": "formula2", "section": "the idea", "hold": 0.25},
    {"vo": "Cost per solved task. Unit price, times the attempts it really takes.",
     "zh": "每次解决成本：单价，乘以实际需要的尝试次数。", "scene": "formula3", "section": "the idea", "hold": 0.3},
    {"vo": "Forty two models. Five modalities. Twenty task nodes.", "zh": "42 个模型，5 种模态，20 个任务节点。",
     "scene": "nodes", "section": "coverage", "hold": 0.25},
    {"vo": "Constraints come first. Text in the image. Rigging. A thirty second take.",
     "zh": "先过硬约束：图里要有文字、模型要能绑定骨骼、片段要三十秒。", "scene": "filter", "section": "coverage", "hold": 0.25},
    {"vo": "Then the price. Then the key, and the endpoint.", "zh": "然后才看价格，再看密钥和接入点。",
     "scene": "filter2", "section": "coverage", "hold": 0.3},
    {"vo": "For a launch video, it plans the whole pipeline. Five models, one budget, before a single frame renders.",
     "zh": "做一支发布视频，它会把整条流水线规划好：五个模型，一个预算，在渲染第一帧之前。",
     "scene": "pipeline", "section": "the plan", "hold": 0.3},
    {"vo": "Every number is dated, and says where it came from.", "zh": "每一个数字都有日期，也写明了出处。",
     "scene": "evidence", "section": "evidence", "hold": 0.25},
    {"vo": "Where a score is a guess, it says so.", "zh": "哪一项是估的，就标明是估的。",
     "scene": "evidence2", "section": "evidence", "hold": 0.25},
    {"vo": "That is the difference between a router and a price list.", "zh": "这就是路由器和一张价目表的区别。",
     "scene": "evidence3", "section": "evidence", "hold": 0.3},
    {"vo": "ModelPick. Pick the model. Show the price.", "zh": "ModelPick：选对模型，看见价格。",
     "scene": "close", "section": "modelpick", "hold": 0.9},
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
        pieces.append((cursor, audio))
        srt.append((i + 1, cursor, cursor + dur, seg["vo"], seg["zh"]))
        timeline.append({**seg, "index": i, "start": cursor, "dur": dur, "end": cursor + dur})
        cursor += dur + seg["hold"] + GAP
    return pieces, cursor, timeline, srt


def bed(total):
    t = np.arange(int(total * SR)) / SR
    out = np.zeros(len(t), dtype=np.float32)
    for freq, amp in ((55.0, 0.016), (82.5, 0.010), (110.0, 0.006), (164.8, 0.003)):
        out += amp * np.sin(2 * math.pi * freq * t + 0.6 * np.sin(2 * math.pi * 0.05 * t))
    return out * (0.55 + 0.45 * np.sin(2 * math.pi * 0.035 * t - 1.2)).astype(np.float32)


def stamp(x):
    h, rem = divmod(x, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def preview(times):
    """Render a handful of timestamps for review, without touching the film."""
    import sys
    kokoro = Kokoro(str(ASSETS / "_tts" / "kokoro-v1.0.onnx"), str(ASSETS / "_tts" / "voices-v1.0.bin"))
    _, total, timeline, _ = build_audio(kokoro)
    total += 0.8
    base = paper((W, H))
    outdir = WORK / "preview"
    outdir.mkdir(parents=True, exist_ok=True)
    for ts in times:
        seg = next((s for s in reversed(timeline) if ts >= s["start"]), None)
        img = base.copy()
        d = ImageDraw.Draw(img)
        kind = seg["scene"] if seg else "title"
        local = (ts - seg["start"]) if seg else ts
        globals()["_render"](d, kind, local)
        chrome(d, ts, total, seg["section"] if seg else "", (seg["index"] + 1) if seg else 1, len(SEGMENTS))
        if seg:
            p = clip(local / 0.22) * clip((seg["end"] + seg["hold"] - ts) / 0.22)
            subtitle(img, d, seg["vo"], seg["zh"], p)
        img.save(outdir / ("t" + f"{ts:05.1f}".replace(".", "_") + ".png"))
        print("preview", ts)


def _render(d, kind, local):
    table = {
        "title": lambda: s_title(d, local), "problem": lambda: s_problem(d, local),
        "bill": lambda: s_bill(d, local), "formula": lambda: s_formula(d, local, 1),
        "formula2": lambda: s_formula(d, local, 2), "formula3": lambda: s_formula(d, local, 3),
        "nodes": lambda: s_nodes(d, local), "filter": lambda: s_filter(d, local),
        "filter2": lambda: s_filter(d, local + 2.4), "pipeline": lambda: s_pipeline(d, local),
        "evidence": lambda: s_evidence(d, local, 1), "evidence2": lambda: s_evidence(d, local, 2),
        "evidence3": lambda: s_evidence(d, local, 3), "close": lambda: s_close(d, local),
    }
    table.get(kind, lambda: None)()


def main():
    import sys
    if "--preview" in sys.argv:
        arg = sys.argv[sys.argv.index("--preview") + 1]
        preview([float(x) for x in arg.split(",")])
        return
    if FRAMES.exists():
        shutil.rmtree(FRAMES)
    FRAMES.mkdir(parents=True)
    WORK.mkdir(exist_ok=True)

    print("voice…")
    kokoro = Kokoro(str(ASSETS / "_tts" / "kokoro-v1.0.onnx"), str(ASSETS / "_tts" / "voices-v1.0.bin"))
    pieces, total, timeline, srt = build_audio(kokoro)
    total += 0.8
    print(f"{len(SEGMENTS)} lines · {total:.1f}s")

    voice = np.zeros(int(total * SR), dtype=np.float32)
    for start, audio in pieces:
        i = int(start * SR)
        voice[i:i + len(audio)] += audio
    env = np.abs(voice).astype(np.float32)
    k = np.ones(int(SR * 0.25), dtype=np.float32) / int(SR * 0.25)
    env = np.convolve(env, k, mode="same")
    duck = np.clip(1.0 - np.clip(env / 0.05, 0, 1) * 0.85, 0.15, 1.0).astype(np.float32)
    peak = float(np.max(np.abs(voice))) or 1.0
    mixed = np.clip(voice / peak * 0.84 + bed(total) * duck * 0.85, -1, 1)
    sf.write(WORK / "mix.wav", np.stack([mixed, mixed], axis=1), SR)

    base = paper((W, H))
    total_frames = int(total * FPS)
    n_seg = len(SEGMENTS)
    for n in range(total_frames):
        t = n / FPS
        seg = next((s for s in reversed(timeline) if t >= s["start"]), None)
        img = base.copy()
        d = ImageDraw.Draw(img)
        kind = seg["scene"] if seg else "title"
        local = (t - seg["start"]) if seg else t

        if kind == "title":
            s_title(d, local)
        elif kind == "problem":
            s_problem(d, local)
        elif kind == "bill":
            s_bill(d, local)
        elif kind == "formula":
            s_formula(d, local, 1)
        elif kind == "formula2":
            s_formula(d, local, 2)
        elif kind == "formula3":
            s_formula(d, local, 3)
        elif kind == "nodes":
            s_nodes(d, local)
        elif kind == "filter":
            s_filter(d, local)
        elif kind == "filter2":
            s_filter(d, local + 2.4)
        elif kind == "pipeline":
            s_pipeline(d, local)
        elif kind == "evidence":
            s_evidence(d, local, 1)
        elif kind == "evidence2":
            s_evidence(d, local, 2)
        elif kind == "evidence3":
            s_evidence(d, local, 3)
        elif kind == "close":
            s_close(d, local)

        chrome(d, t, total, seg["section"] if seg else "", (seg["index"] + 1) if seg else 1, n_seg)
        if seg:
            p = clip(local / 0.22) * clip((seg["end"] + seg["hold"] - t) / 0.22)
            subtitle(img, d, seg["vo"], seg["zh"], p)

        img.save(FRAMES / f"{n:05d}.png")
        if n % 300 == 0:
            print(f"  {n}/{total_frames}")

    print("encode…")
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    out = ASSETS / "modelpick-intro.mp4"
    subprocess.run([ff, "-y", "-framerate", str(FPS), "-i", str(FRAMES / "%05d.png"),
                    "-i", str(WORK / "mix.wav"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "23", "-preset", "slow", "-profile:v", "high", "-level", "4.0",
                    "-movflags", "+faststart", "-c:a", "aac", "-b:a", "128k",
                    "-shortest", str(out)], check=True, capture_output=True)

    Image.open(FRAMES / f"{int(1.6 * FPS):05d}.png").save(ASSETS / "modelpick-intro-thumb.png")

    with open(ASSETS / "modelpick-intro.srt", "w", encoding="utf-8") as fh:
        for i, a, b, en, zh in srt:
            fh.write(f"{i}\n{stamp(a)} --> {stamp(b)}\n{en}\n{zh}\n\n")
    (WORK / "timeline.json").write_text(json.dumps(timeline, indent=2), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB, {total:.1f}s)")


if __name__ == "__main__":
    main()
