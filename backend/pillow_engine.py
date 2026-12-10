# backend/pillow_engine.py
"""
Offline prompt-to-image pipeline built on Pillow.

Reads keywords from the prompt (scene, time of day, mood, style, items) and
composes a 512x512 scene from them. The same prompt always gives the same
image, because the random seed comes from a hash of the prompt.
Runs in well under a second on ordinary hardware and needs no GPU or network.
"""

import hashlib
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

SIZE = 512
HORIZON = int(SIZE * 0.62)

SKIES = {  # (top colour, horizon colour)
    "dawn": ((40, 50, 110), (250, 170, 120)),
    "morning": ((90, 160, 230), (200, 230, 250)),
    "day": ((60, 140, 230), (180, 215, 245)),
    "dusk": ((60, 30, 90), (240, 110, 70)),
    "night": ((5, 8, 25), (25, 35, 70)),
}
TIME_WORDS = {
    "dawn": "dawn", "sunrise": "dawn", "morning": "morning", "noon": "day",
    "day": "day", "afternoon": "day", "dusk": "dusk", "sunset": "dusk",
    "evening": "dusk", "twilight": "dusk", "night": "night", "midnight": "night",
}
MOODS = {  # tint colour and strength
    "calm": ((70, 130, 200), 0.12), "peaceful": ((70, 130, 200), 0.12),
    "happy": ((255, 200, 80), 0.14), "joyful": ((255, 200, 80), 0.14),
    "tense": ((200, 30, 30), 0.18), "angry": ((200, 30, 30), 0.2),
    "eerie": ((40, 200, 120), 0.18), "creepy": ((40, 200, 120), 0.18),
    "quiet": ((128, 128, 140), 0.2), "silent": ((128, 128, 140), 0.2),
    "sad": ((80, 90, 140), 0.2), "mysterious": ((110, 60, 160), 0.18),
}
TERRAINS = {
    "desert": "desert", "dune": "desert", "sand": "desert", "bunker": "desert",
    "forest": "forest", "woods": "forest", "jungle": "forest", "tree": "forest",
    "beach": "water", "ocean": "water", "sea": "water", "lake": "water", "harbor": "water",
    "city": "city", "base": "city", "fort": "city", "town": "city", "street": "city",
    "mountain": "mountain", "hill": "mountain", "snow": "mountain",
    "space": "space", "planet": "space", "moon": "space", "orbit": "space",
}
GROUND = {
    "desert": (194, 160, 100), "forest": (40, 80, 45), "water": (30, 90, 140),
    "city": (45, 48, 58), "mountain": (90, 95, 110), "space": (20, 20, 30),
    "plain": (70, 110, 60),
}


def _pick(words, table, default):
    for w in words:
        for key, value in table.items():
            if w.startswith(key):
                return value
    return default


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _font(size):
    for name in ("DejaVuSansMono-Bold.ttf", "DejaVuSansMono.ttf", "Courier New Bold.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def render_scene(prompt):
    text = prompt.lower()
    words = [w.strip(".,!?;:\"'") for w in text.split()]
    seed = int(hashlib.sha256(text.encode()).hexdigest()[:12], 16)
    rnd = random.Random(seed)

    terrain = _pick(words, TERRAINS, "plain")
    tod = _pick(words, TIME_WORDS, "night" if terrain == "space" else "day")
    if terrain == "space":
        tod = "night"
    top, bottom = SKIES[tod]

    img = Image.new("RGB", (SIZE, SIZE))
    d = ImageDraw.Draw(img)

    # sky gradient
    sky_end = SIZE if terrain == "space" else HORIZON
    for y in range(sky_end + 1):
        d.line([(0, y), (SIZE, y)], fill=_lerp(top, bottom, y / sky_end))

    # stars, sun or moon
    if tod in ("night", "dusk") or terrain == "space":
        for _ in range(160 if terrain == "space" else 70):
            x, y = rnd.randrange(SIZE), rnd.randrange(sky_end)
            b = rnd.randint(150, 255)
            d.point((x, y), fill=(b, b, b))
    cx = rnd.randint(80, SIZE - 80)
    if tod == "night":
        d.ellipse([cx - 22, 50, cx + 22, 94], fill=(235, 235, 215))
    else:
        cy = {"dawn": HORIZON - 30, "dusk": HORIZON - 40}.get(tod, 90)
        glow = Image.new("L", (SIZE, SIZE), 0)
        ImageDraw.Draw(glow).ellipse([cx - 60, cy - 60, cx + 60, cy + 60], fill=140)
        img.paste((255, 230, 170), mask=glow.filter(ImageFilter.GaussianBlur(25)))
        d.ellipse([cx - 28, cy - 28, cx + 28, cy + 28], fill=(255, 240, 190))

    # terrain
    ground = GROUND[terrain]
    if tod == "night":
        ground = _lerp(ground, (0, 0, 0), 0.6)
    elif tod == "dusk":
        ground = _lerp(ground, (60, 20, 40), 0.35)

    if terrain == "space":
        r = rnd.randint(120, 200)
        px, py = rnd.randint(100, 400), SIZE + r // 3
        planet = (rnd.randint(60, 200), rnd.randint(60, 160), rnd.randint(120, 230))
        for i in range(r, 0, -4):
            d.ellipse([px - i, py - i, px + i, py + i], fill=_lerp(planet, (10, 10, 20), i / r * 0.7))
    else:
        d.rectangle([0, HORIZON, SIZE, SIZE], fill=ground)

    if terrain == "desert":
        for k in range(4):
            base = HORIZON + 20 + k * 40
            pts = [(x, base - 18 * math.sin(x / (60 + k * 15) + rnd.random() * 6)) for x in range(0, SIZE + 8, 8)]
            d.polygon(pts + [(SIZE, SIZE), (0, SIZE)], fill=_lerp(ground, (120, 80, 40), 0.12 * (k + 1)))
    elif terrain == "forest":
        for _ in range(45):
            x = rnd.randint(-10, SIZE + 10)
            y = rnd.randint(HORIZON - 10, SIZE)
            h = 30 + (y - HORIZON) * 0.6
            shade = _lerp(ground, (10, 30, 15), rnd.random() * 0.6)
            d.polygon([(x, y - h), (x - h / 3, y), (x + h / 3, y)], fill=shade)
    elif terrain == "water":
        d.rectangle([0, HORIZON + 70, SIZE, SIZE], fill=(214, 190, 140) if "beach" in text else ground)
        for y in range(HORIZON + 4, HORIZON + 70, 6):
            x = rnd.randint(0, SIZE)
            d.line([(x, y), (x + rnd.randint(20, 70), y)], fill=_lerp(ground, (255, 255, 255), 0.35))
    elif terrain == "city":
        x = 0
        while x < SIZE:
            w, h = rnd.randint(28, 60), rnd.randint(40, 190)
            d.rectangle([x, HORIZON - h, x + w, HORIZON], fill=_lerp(ground, (0, 0, 0), 0.3))
            for wy in range(HORIZON - h + 8, HORIZON - 8, 14):
                for wx in range(x + 6, x + w - 6, 12):
                    if rnd.random() < (0.45 if tod in ("night", "dusk") else 0.15):
                        d.rectangle([wx, wy, wx + 5, wy + 7], fill=(255, 215, 120))
            x += w + rnd.randint(2, 10)
    elif terrain == "mountain":
        for k in range(3):
            pts = [(0, HORIZON)]
            for px in range(0, SIZE + 80, 80):
                pts.append((px + rnd.randint(-20, 20), HORIZON - rnd.randint(60, 200) + k * 40))
            pts.append((SIZE, HORIZON))
            d.polygon(pts, fill=_lerp(ground, (230, 235, 245), 0.25 - k * 0.1))

    # items from the prompt
    if "drone" in text:
        for _ in range(rnd.randint(1, 3)):
            x, y = rnd.randint(60, SIZE - 60), rnd.randint(60, HORIZON - 80)
            d.rectangle([x - 10, y - 3, x + 10, y + 3], fill=(30, 30, 30))
            for dx in (-16, 16):
                d.line([(x, y), (x + dx, y - 6)], fill=(30, 30, 30), width=2)
                d.ellipse([x + dx - 8, y - 9, x + dx + 8, y - 5], outline=(60, 60, 60))
            d.point((x, y + 4), fill=(255, 40, 40))
    if "tower" in text or "antenna" in text or "radio" in text:
        x = rnd.randint(60, SIZE - 60)
        d.line([(x, HORIZON), (x, HORIZON - 170)], fill=(25, 25, 30), width=4)
        for k in range(6):
            yy = HORIZON - 20 - k * 25
            d.line([(x - 14 + k * 2, yy), (x + 14 - k * 2, yy)], fill=(25, 25, 30), width=2)
        d.ellipse([x - 4, HORIZON - 176, x + 4, HORIZON - 168], fill=(255, 50, 50))

    # mood tint
    tint = _pick(words, MOODS, None)
    if tint:
        colour, amount = tint
        img = Image.blend(img, Image.new("RGB", img.size, colour), amount)

    # art style
    if "blueprint" in text:
        edges = ImageOps.grayscale(img).filter(ImageFilter.FIND_EDGES)
        edges = ImageOps.autocontrast(edges)
        img = Image.new("RGB", img.size, (16, 58, 128))
        d = ImageDraw.Draw(img)
        for g in range(0, SIZE, 32):
            d.line([(g, 0), (g, SIZE)], fill=(40, 90, 160))
            d.line([(0, g), (SIZE, g)], fill=(40, 90, 160))
        img.paste((225, 240, 255), mask=edges)
    elif "infrared" in text or "thermal" in text:
        gray = ImageOps.grayscale(img)
        img = ImageOps.colorize(gray, black=(10, 0, 40), mid=(220, 40, 60), white=(255, 250, 160))
    elif "cyberpunk" in text or "neon" in text:
        img = Image.blend(img, Image.new("RGB", img.size, (200, 0, 200)), 0.15)
        d = ImageDraw.Draw(img)
        for y in range(HORIZON, SIZE, 18):
            d.line([(0, y), (SIZE, y)], fill=(0, 255, 255))
        for x in range(-SIZE, 2 * SIZE, 48):
            d.line([(SIZE / 2, HORIZON), (x, SIZE)], fill=(0, 200, 255))
    elif any(w in text for w in ("sketch", "pencil", "noir", "black and white")):
        img = ImageOps.grayscale(img).convert("RGB")
        if "sketch" in text or "pencil" in text:
            img = ImageOps.invert(ImageOps.grayscale(img).filter(ImageFilter.FIND_EDGES)).convert("RGB")
    elif "painting" in text or "watercolor" in text or "oil" in text:
        img = img.filter(ImageFilter.ModeFilter(7)).filter(ImageFilter.SMOOTH_MORE)

    # caption bar
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, SIZE - 46, SIZE, SIZE], fill=(0, 0, 0, 170))
    d.text((10, SIZE - 40), "GHOST MACHINE LAB // LOCAL RENDER", fill=(0, 255, 255), font=_font(12))
    caption = prompt if len(prompt) <= 70 else prompt[:67] + "..."
    d.text((10, SIZE - 22), caption, fill=(225, 225, 225), font=_font(12))
    return img
