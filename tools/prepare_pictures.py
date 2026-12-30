"""Turns the photos and screenshots into what the brushes paint from.

    uv run --with pillow --with numpy --with opencv-python-headless tools/prepare_pictures.py

For each picture it makes a painted version (an edge-keeping oil filter) and a pencil
version (thresholded difference of gaussians), then packs them all into js/pictures.js
as data URLs. They have to be inlined: browsers refuse to hand local image files to
WebGL when the page is opened by double-click.
"""
import base64, io, json, pathlib
import cv2, numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, MEDIA = ROOT / "tools/source", ROOT / "media"


def oil(rgb, r):
    """Kuwahara filter with eight soft sectors: flat dabs of colour, crisp edges."""
    img = rgb.astype(np.float32) / 255
    k = 2 * r + 1
    y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    ang, rad = np.arctan2(y, x), np.hypot(x, y)
    g = np.exp(-(rad / (r * .55)) ** 2 / 2) * (rad <= r)
    num, den = 0, 0
    for i in range(8):
        d = np.angle(np.exp(1j * (ang - i * np.pi / 4)))
        w = g * np.exp(-(d / .42) ** 2 / 2)
        w[r, r] = g[r, r] * .5
        w /= w.sum()
        m = cv2.filter2D(img, -1, w)
        v = (cv2.filter2D(img * img, -1, w) - m * m).clip(0).sum(2, keepdims=True)
        a = 1 / (1 + (v * 900) ** 4)
        a = np.maximum(a, 1e-6)
        num, den = num + m * a, den + a
    return ((num / den).clip(0, 1) * 255).astype(np.uint8)


def pencil(rgb, alpha=None, sigma=1.3, tone=.30):
    """Graphite: 0 = bare paper, 255 = full dark. Lines plus a light hatch in the shadows."""
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    if alpha is not None:
        g = g * alpha + (1 - alpha)
    g = cv2.createCLAHE(2.2, (6, 6)).apply((g * 255).astype(np.uint8)).astype(np.float32) / 255
    g = cv2.bilateralFilter(g, 9, .12, 7)
    a, b = cv2.GaussianBlur(g, (0, 0), sigma), cv2.GaussianBlur(g, (0, 0), sigma * 1.7)
    line = np.clip((b - a) * 17 - .10, 0, 1) ** .8
    h, w = g.shape
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    rng = np.random.default_rng(4)
    wob = cv2.GaussianBlur(rng.random((h, w)).astype(np.float32), (0, 0), 14) * 60
    hatch = (.5 + .5 * np.sin((x * .8 + y + wob) * .95)) ** 1.5
    shade = np.clip((.40 - cv2.GaussianBlur(g, (0, 0), 3)) * 2.2, 0, 1) * hatch * tone * 1.8
    grain = .72 + .5 * cv2.GaussianBlur(rng.random((h, w)).astype(np.float32), (0, 0), .8)
    dark = np.clip((.17 - a) * 7, 0, 1) * .75 if alpha is not None else 0
    out = np.clip(np.maximum(np.maximum(line, shade), dark) * grain, 0, 1)
    if alpha is not None:
        out *= cv2.GaussianBlur(alpha, (0, 0), 1.5)
        edge = cv2.morphologyEx((alpha > .5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)
        out = np.maximum(out, cv2.GaussianBlur(edge, (0, 0), .9) * .8 * grain)
    return (out * 255).astype(np.uint8)


def url(im, q=86):
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=q, method=6, exact=True)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode(), len(buf.getvalue())


def portrait(name, crop, width, radius):
    im = Image.open(SRC / name).convert("RGBA").crop(crop)
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    al = a[..., 3] / 255
    # bleed the colour outwards so the oil filter never pulls black in from the cut-out edge
    rgb, m = a[..., :3] * al[..., None], al.copy()
    fill, mm = cv2.GaussianBlur(rgb, (0, 0), 12), cv2.GaussianBlur(m, (0, 0), 12)
    full = rgb + (1 - al[..., None]) * fill / np.maximum(mm, 1e-3)[..., None]
    full = full.clip(0, 255).astype(np.uint8)
    paint = oil(full, radius)
    hsv = cv2.cvtColor(paint, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[..., 1] = (hsv[..., 1] * 1.22).clip(0, 255)
    paint = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
    hard = np.clip((al - .35) / .4, 0, 1)
    return np.dstack([paint, (hard * 255).astype(np.uint8)]), pencil(oil(full, radius + 1), hard)


def sketch(name, crop, size, brows):
    """The big drawing in "Your turn": clean contours, hatched shadows and hair drawn strand by strand.
    brows: centre x, y, half width and strength of each eyebrow, so they stay clear of hair and glasses."""
    im = Image.open(SRC / name).convert("RGBA").crop(crop).resize(size, Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    w, h = size
    blur = lambda x, s: cv2.GaussianBlur(x.astype(np.float32), (0, 0), s)
    m, al = a[..., 3] / 255, np.clip((a[..., 3] / 255 - .35) / .4, 0, 1)
    full = a[..., :3] * m[..., None] + (1 - m[..., None]) * blur(a[..., :3] * m[..., None], 14) / np.maximum(blur(m, 14), 1e-3)[..., None]
    g = cv2.bilateralFilter(cv2.cvtColor(full.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255, 9, .06, 5)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    down = y / h
    rng = np.random.default_rng(4)
    noise = lambda s: blur(rng.random((h, w)), s)

    # hair is the dark area joined to the top of the head
    seed = ((blur(g, 2) < .21) & (al > .5) & (down < .4)).astype(np.uint8)
    seed = cv2.morphologyEx(seed, cv2.MORPH_OPEN, cv2.getStructuringElement(2, (13, 13)))
    _, lab, stats, _ = cv2.connectedComponentsWithStats(seed)
    hair = cv2.morphologyEx((lab == 1 + stats[1:, 4].argmax()).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(2, (41, 41)))
    skin, hm = al * (1 - hair), blur(hair, 2.2)

    # even out the side light, so both halves of the face are drawn the same way
    lum = blur(g * skin, 55) / np.maximum(blur(skin, 55), .05)
    even = cv2.bilateralFilter(np.clip(g / np.maximum(lum, .12) * .5, 0, 1).astype(np.float32), 9, .08, 7)
    floor = .045 + .075 * np.clip((.36 - lum) / .16, 0, 1) * np.clip((down - .44) * 20, 0, 1) * np.clip((.72 - down) * 20, 0, 1)
    tones = np.clip(1 - blur(even, 1) / np.maximum(blur(even, 11), .02) - floor, 0, 1) * 2.8
    around = blur(g * skin, 34) / np.maximum(blur(skin, 34), .05)
    fine = .72 + .28 * np.sin((x * .9 - y * .9 + noise(9) * 60) * .9)
    for bx, by, half, press in brows:
        spot = np.zeros((h, w), np.float32)
        cv2.ellipse(spot, (bx, by), (half, 25), 4 if bx > w / 2 else -4, 0, 360, 1, -1)
        tones = np.maximum(tones, np.clip((1 - blur(g, 1.2) / np.maximum(around, .02) - .05) * press, 0, .86) * fine * blur(spot, 5))
    lines = np.clip((blur(even, 2.2) - blur(even, 1.25)) * 24 - .10, 0, 1) ** .85
    shade = np.clip(.46 - blur(even, 7), 0, 1) * 1.8 * (.55 + .45 * np.sin((x * .75 + y + noise(16) * 70) * .8))
    face = np.maximum(np.maximum(tones, lines), shade) * (1 - hm)

    detail = g - blur(g, 7)
    strands = np.clip(.70 - detail / (blur(np.abs(detail), 14) + .006) * .17 - np.clip(blur(g, 3) - .13, 0, .3) * 1.2, .16, .95) * hm
    ring = np.zeros((h, w), np.uint8)
    cv2.drawContours(ring, cv2.findContours((al > .5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, 255, 3, cv2.LINE_AA)
    ring = blur(ring / 255, .8) * .72
    ring[-6:] = ring[:, :5] = ring[:, -5:] = 0
    out = np.maximum(np.maximum(face, strands) * np.clip(blur(al, 1.5) * 1.2, 0, 1), ring)
    return (np.clip(out * (.86 + .84 * (noise(.7) - .5)), 0, 1) * 255).astype(np.uint8)


out, total = {}, 0


def add(key, paint, line):
    global total
    e = {"w": line.shape[1], "h": line.shape[0]}
    if paint is not None:
        e["paint"], n = url(Image.fromarray(paint)); total += n
    e["pencil"], n = url(Image.fromarray(line), 82 if key == "front" else 70); total += n
    out[key] = e


p, l = portrait("portrait-hero.webp", (0, 20, 1422, 1466), 1200, 5)
add("portrait", p, l)
add("front", None, sketch("portrait-front.webp", (13, 0, 1409, 1466), (1200, 1260), [(496, 414, 96, 4.8), (712, 414, 92, 3.4)]))
for n in ["data-warehouse", "genquery", "ipl-dashboard", "customer-segments", "duelyard", "tasky"]:
    im = np.asarray(Image.open(MEDIA / f"{n}.jpg").convert("RGB").resize((1120, 700), Image.LANCZOS))
    add(n, oil(im, 2), pencil(im, sigma=1.0, tone=.12))

(ROOT / "js/pictures.js").write_text("/* Made by tools/prepare_pictures.py. Don't edit by hand. */\nwindow.PICTURES = " + json.dumps(out) + ";\n", encoding="utf-8", newline="\n")
print(f"{len(out)} pictures, {total / 1024:.0f} KB before base64")
