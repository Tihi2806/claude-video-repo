"""[waltkit.marks = identity.py, moved as it is (Phase 1); fonts from the package, imports from the package.]
Wallet Anatomy identity sheet v1 (3.12.2026): four recognisable marks drawn with the approved Walt v1.5 kit.
1 plate (anatomy atlas page) · 2 the owner's pencil · 3 hand finish (wobble + paper + ink) · 4 the receipt.
Usage: python3 identity.py [1|2|3|4|sheet]   (kit path: KIT, fonts: FONTS, output: OUT)"""
import os, sys, math, random
from . import paths as _paths
FONTS = os.environ.get("FONTS", _paths.FONTS); OUT = os.environ.get("OUT", "/home/claude/out")
import numpy as np, cv2, skia
from PIL import Image, ImageDraw, ImageFont
from .draw import *
from .rig import walt15

CAVEAT = FONTS + "/Caveat[wght].ttf"; ELITE = FONTS + "/SpecialElite-Regular.ttf"
LORA = _paths.FONTS + "/Lora-Variable.ttf"; LORA_I = _paths.FONTS + "/Lora-Italic-Variable.ttf"
PENCIL, PAPER2, INK = "#4B4B52", "#FBF8F0", NAVY
GROSS, SS, MED, FED = 1232.00, 76.38, 17.86, 104.61
NET = GROSS - SS - MED - FED; TAKEN = SS + MED + FED
assert abs(NET - 1033.15) < 0.005 and abs(TAKEN - 198.85) < 0.005 and round(TAKEN * 52) == 10340

_tc2 = {}
def T(txt, size, col=NAVY, font=MONT, wght=None):
    k = (txt, size, col, font, wght)
    if k not in _tc2:
        f = ImageFont.truetype(font, size)
        if wght is not None:
            try: f.set_variation_by_axes([wght])
            except Exception: pass
        l, t, r, b = f.getbbox(txt); pad = 8
        im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - l, pad - t), txt, font=f, fill=col)
        _tc2[k] = skia.Image.fromarray(np.array(im))
    return _tc2[k]
def L(c, txt, x, y, size, col=NAVY, font=MONT, wght=None, anchor="c", rot=0.0, a=1.0, sc=1.0): put(c, T(txt, size, col, font, wght), x, y, sc, rot, a, anchor)

def surf(): s = skia.Surface(W, H); return s, s.getCanvas()
def grab(s): return np.ascontiguousarray(s.toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3])
def chip(c, txt):
    im = text(txt, 25, NAVY, 700); w = im.width() + 44; x1 = W - 50
    c.drawRRect(RR(x1 - w, 36, x1, 92, 28), F(WHITE, 240)); c.drawRRect(RR(x1 - w, 36, x1, 92, 28), S(NAVY, 4)); put(c, im, x1 - 22, 64, anchor="r")
def disclaimer(c): label(c, "Simplified example · not tax advice", W / 2, 1052, 22, NAVY, 600, a=0.6)
def subtitle(c, s):
    im = text(s, 46, NAVY, 700); w = im.width() / 2 + 34; c.drawRRect(RR(W / 2 - w, 942, W / 2 + w, 1022, 18), F(CREAM, 235)); put(c, im, W / 2, 982)

# ------------------------------------------------------------------ hand-drawn pencil strokes
def wob(pts, amp, rnd, step=14):
    """resample a polyline and push it around a little, the way a hand does"""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for i in range(n): u = i / n; out.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u))
    out.append(pts[-1]); ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    return [(x + amp * (math.sin(i * 0.37 + ph[0]) + 0.5 * math.sin(i * 0.91 + ph[1])), y + amp * (math.sin(i * 0.29 + ph[2]) + 0.5 * math.sin(i * 1.07 + ph[3]))) for i, (x, y) in enumerate(out)]
def path_of(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for i in range(1, len(pts) - 1): mx, my = (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2; p.quadTo(pts[i][0], pts[i][1], mx, my)
    p.lineTo(*pts[-1]); return p
def pencil(c, pts, w=6, amp=2.2, seed=1, col=PENCIL, a=225):
    rnd = random.Random(seed); p = path_of(wob(pts, amp, rnd)); c.drawPath(p, S(col, w, a))
    q = path_of(wob([(x + 1.5, y - 1.2) for x, y in pts], amp * 0.8, rnd)); c.drawPath(q, S(col, w * 0.45, a * 0.55))   # second pass: graphite is never one clean line
def loop(c, cx, cy, rx, ry, seed=1, turns=1.12, rot=-4, w=6):
    rnd = random.Random(seed); a0 = math.radians(205); pts = []
    for i in range(64):
        u = i / 63; a = a0 + u * turns * 2 * math.pi; g = 1 + 0.06 * u
        x, y = rx * g * math.cos(a), ry * g * math.sin(a); r = math.radians(rot); pts.append((cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)))
    pencil(c, pts, w, 1.6, seed)
def arrow(c, a, b, bend=40, seed=3, w=6):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy) + 1e-6
    ctrl = (mx - dy / n * bend, my + dx / n * bend); pts = [((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * ctrl[0] + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * ctrl[1] + u * u * b[1]) for u in [i / 12 for i in range(13)]]
    pencil(c, pts, w, 1.4, seed); ux, uy = b[0] - pts[-3][0], b[1] - pts[-3][1]; m = math.hypot(ux, uy) + 1e-6; ux, uy = ux / m, uy / m
    for sgn in (-1, 1):
        r = math.radians(150 * sgn); hx, hy = ux * math.cos(r) - uy * math.sin(r), ux * math.sin(r) + uy * math.cos(r); pencil(c, [b, (b[0] + hx * 34, b[1] + hy * 34)], w, 0.6, seed + sgn)
def the_pencil(c, tip, ang, length=560):
    """the owner's pencil: the only part of the owner the page ever sees besides a hand-shadow"""
    c.save(); c.translate(*tip); c.rotate(ang)
    c.save(); c.translate(10, 16); sh = skia.Path(); sh.moveTo(0, 0); sh.lineTo(60, -22); sh.lineTo(length, -22); sh.lineTo(length, 22); sh.lineTo(60, 22); sh.close(); c.drawPath(sh, F(NAVY, 34)); c.restore()
    body = skia.Path(); body.moveTo(60, -22); body.lineTo(length, -22); body.lineTo(length, 22); body.lineTo(60, 22); body.close(); c.drawPath(body, F(GOLD)); c.drawRect(R(60, -22, length, -8), F("#E8BE5C")); c.drawRect(R(60, 9, length, 22), F("#B98A26"))
    c.drawPath(body, S(NAVY, 6)); c.drawLine(60, -8, length, -8, S(NAVY, 3, 150)); c.drawLine(60, 9, length, 9, S(NAVY, 3, 150))
    cone = skia.Path(); cone.moveTo(0, 0); cone.lineTo(60, -22); cone.lineTo(60, 22); cone.close(); c.drawPath(cone, F("#E9CFA4")); c.drawPath(cone, S(NAVY, 6))
    lead = skia.Path(); lead.moveTo(0, 0); lead.lineTo(20, -7.4); lead.lineTo(20, 7.4); lead.close(); c.drawPath(lead, F(PENCIL)); c.restore()

# ------------------------------------------------------------------ 3. hand finish (post-process; the rig is not touched)
def fbm(h, w, cell, rnd):
    g = rnd.standard_normal((max(2, h // cell + 2), max(2, w // cell + 2))).astype(np.float32); return cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
def finish(rgb, seed=0, wobble=2.1, grain=1.0, dry=1.0):
    """line wobble (low-frequency displacement, so lines bow like a hand's instead of jittering; reseeded ~8x a second in motion = 'boil'),
    paper tooth and a faint uneven wash in the fills, slightly dry ink in the dark lines. The rig and the drawing are not touched."""
    h, w = rgb.shape[:2]; rnd = np.random.default_rng(seed)
    dx = fbm(h, w, 84, rnd) * wobble + fbm(h, w, 20, rnd) * wobble * 0.16; dy = fbm(h, w, 84, rnd) * wobble + fbm(h, w, 20, rnd) * wobble * 0.16
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); out = cv2.remap(rgb, xx + dx, yy + dy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    prn = np.random.default_rng(7)                                              # the paper does not boil: same sheet in every frame
    tooth = cv2.GaussianBlur(prn.standard_normal((h, w)).astype(np.float32), (0, 0), 1.3) * 2.2
    wash = fbm(h, w, 70, prn) * 0.55 + fbm(h, w, 240, prn) * 0.6
    lum = out.mean(axis=2, keepdims=True) / 255.0
    out *= 1 + tooth[:, :, None] * 0.013 * grain + wash[:, :, None] * 0.017 * grain
    ink = np.clip((0.40 - lum) / 0.25, 0, 1)                                    # dark lines only
    streak = np.clip(fbm(h, w, 7, rnd) * 0.6 + fbm(h, w, 40, rnd) * 0.5, 0, 1.4)[:, :, None]
    out += ink * streak * 13 * dry
    out *= 1 - 0.03 * (((xx / w - 0.5) ** 2 + (yy / h - 0.5) ** 2) * 2)[:, :, None]
    return np.clip(out, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ panels
def pin(c, x, y):
    c.drawCircle(x + 3, y + 5, 11, F(NAVY, 50)); c.drawCircle(x, y, 11, F(CORAL)); c.drawCircle(x, y, 11, S(NAVY, 4)); c.drawCircle(x - 3, y - 4, 3, F(WHITE, 200))
def numdot(c, x, y, n): c.drawCircle(x, y, 22, F(PAPER2)); c.drawCircle(x, y, 22, S(NAVY, 3.5)); L(c, str(n), x, y - 1, 30, NAVY, LORA, 600)

def pointer(c, wr):
    tip = (wr[0] - 245, wr[1] - 290); c.drawLine(wr[0], wr[1], *tip, S(NAVY, 16)); c.drawLine(wr[0], wr[1], *tip, S("#8A6A3E", 8)); c.drawCircle(*tip, 10, F(CORAL)); c.drawCircle(*tip, 10, S(NAVY, 4))
def p1():
    """THE PLATE: once per video the subject is laid out like a page of an anatomy atlas"""
    s, c = surf(); ground(c)
    X0, Y0, X1, Y1 = 70, 62, 1390, 912; CX = (X0 + X1) / 2
    c.save(); c.translate(CX, (Y0 + Y1) / 2); c.rotate(-0.7); c.translate(-CX, -(Y0 + Y1) / 2)
    c.drawRect(R(X0 + 12, Y0 + 16, X1 + 12, Y1 + 16), F(NAVY, 36)); c.drawRect(R(X0, Y0, X1, Y1), F(PAPER2)); c.drawRect(R(X0, Y0, X1, Y1), S(NAVY, 4)); c.drawRect(R(X0 + 16, Y0 + 16, X1 - 16, Y1 - 16), S(NAVY, 1.6))
    L(c, "PLATE I", X0 + 54, Y0 + 58, 30, NAVY, LORA, 600, "l"); L(c, "WALLET ANATOMY", X1 - 54, Y0 + 58, 24, NAVY, LORA, 600, "r", a=0.75)
    L(c, "The Anatomy of a Paycheck", CX, Y0 + 128, 64, NAVY, LORA_I, 600)
    L(c, "Fig. 1 — one week of US median full-time pay · single · federal only", CX, Y0 + 188, 26, NAVY, LORA_I, 500, a=0.8)
    # the specimen: one paycheck, cut to scale and pinned
    sx0, sw, sy, sh = X0 + 110, 1100, Y0 + 330, 176; parts = [("net", NET, GREEN), ("fed", FED, CORAL), ("ss", SS, TEAL), ("med", MED, GOLD)]
    gap = 22; x = sx0; pos = {}
    for k, v, col in parts:
        w = (sw - gap * 3) * v / GROSS; lift = 0 if k == "net" else -18
        c.drawRect(R(x + 7, sy + lift + 9, x + w + 7, sy + sh + lift + 9), F(NAVY, 40)); c.drawRect(R(x, sy + lift, x + w, sy + sh + lift), F(col)); c.drawRect(R(x, sy + lift, x + w, sy + sh + lift), S(NAVY, 5))
        if k == "net":
            c.drawRect(R(x + 16, sy + 16, x + w - 16, sy + sh - 16), S(DGREEN, 3)); c.drawOval(R(x + w / 2 - 56, sy + 26, x + w / 2 + 56, sy + sh - 26), F(DGREEN)); L(c, "$", x + w / 2, sy + sh / 2 - 2, 84, GREEN, LORA, 700)
            pin(c, x + 28, sy + 28); pin(c, x + w - 28, sy + sh - 28)
        else: pin(c, x + w / 2, sy + lift + 22)
        pos[k] = (x, x + w, sy + lift, sy + sh + lift); x += w + gap
    # the bracket over what never arrives
    bx0, bx1, by = pos["fed"][0] - 6, pos["med"][1] + 6, sy - 46
    c.drawLine(bx0, by, bx1, by, S(NAVY, 3)); c.drawLine(bx0, by, bx0, by + 16, S(NAVY, 3)); c.drawLine(bx1, by, bx1, by + 16, S(NAVY, 3)); c.drawLine((bx0 + bx1) / 2, by, (bx0 + bx1) / 2, by - 18, S(NAVY, 3))
    L(c, "−$198.85", bx1 + 4, by - 42, 36, NAVY, ELITE, None, "r"); L(c, "withheld before payday", bx1 - 190, by - 46, 30, NAVY, LORA_I, 600, "r")
    # legend: numbered, with leader lines, as in an atlas
    bot = sy + sh; ry = [bot + 70, bot + 146, bot + 222]
    nx0, nx1 = pos["net"][0], pos["net"][1]; px = nx0 + 46
    c.drawCircle(px, bot - 26, 6, F(NAVY)); c.drawLine(px, bot - 26, px, ry[0] - 22, S(NAVY, 2.4)); numdot(c, px, ry[0], 1)
    L(c, "Net pay", px + 40, ry[0] - 2, 38, NAVY, LORA, 600, "l"); L(c, "$1,033.15", px + 40, ry[0] + 52, 40, NAVY, ELITE, None, "l")
    L(c, "what arrives", px + 40, ry[0] + 100, 26, NAVY, LORA_I, 500, "l", a=0.75)
    tx0, tx1 = nx0 + 362, nx1 - 6
    for i, (k, nm, note, amt) in enumerate([("fed", "Federal income tax", "the biggest bite", "−$104.61"), ("ss", "Social Security", "6.2%", "−$76.38"), ("med", "Medicare", "1.45% · drawn to scale", "−$17.86")]):
        cxk = (pos[k][0] + pos[k][1]) / 2; kb = pos[k][3]; y = ry[i]
        c.drawCircle(cxk, kb - 24, 6, F(NAVY)); p = skia.Path(); p.moveTo(cxk, kb - 24); p.lineTo(cxk, y); p.lineTo(tx1 + 14, y); c.drawPath(p, S(NAVY, 2.4))
        numdot(c, tx0, y, i + 2); L(c, nm, tx0 + 40, y - 2, 32, NAVY, LORA, 600, "l"); L(c, amt, tx1, y, 32, NAVY, ELITE, None, "r")
        L(c, note, tx0 + 40, y + 34, 23, NAVY, LORA_I, 500, "l", a=0.75)
    L(c, "Sources: BLS USDL-26-1604 · SSA · IRS Topic 751 · IRS IR-2026-133 — opened 2 Dec 2026", CX, Y1 - 44, 22, NAVY, LORA_I, 500, a=0.7)
    c.restore()
    walt15(c, 1665, 905, 0.74, dict(face="aha", look=(-0.8, -0.35), armL=(-215, -150), armR=(180, -60), held=(-1, pointer), bills=3, fat=0.9, turn=-0.5, t=0.4))
    disclaimer(c)
    return grab(s)

def p2():
    """THE OWNER'S PENCIL: the unseen owner reacts in the margin. It only asks or reacts; it never states a figure."""
    s, c = surf(); ground(c)
    walt15(c, 520, 885, 0.98, dict(face="worried", look=(0.75, -0.1), armL=(-150, -235), armR=(150, -235), bills=2, fat=0.84, tremble=1.0, t=0.3, brow=0.3))
    plate(c, "−$198.85", 1230, 380, 150, CORAL, CREAM, 1.0, -3); plate(c, "THIS WEEK", 1230, 560, 60, NAVY, CREAM, 1.0, -3)
    loop(c, 1228, 384, 420, 150, seed=5, rot=-5, w=7)
    L(c, "every WEEK?!", 1500, 742, 118, PENCIL, CAVEAT, 700, rot=-7, a=0.92)
    arrow(c, (1300, 716), (1150, 640), bend=-36, seed=9, w=7)
    pencil(c, [(1275, 800), (1730, 760)], 6, 2.0, 11); pencil(c, [(1290, 818), (1700, 783)], 5, 2.0, 12)
    the_pencil(c, (1738, 770), 33, 620)
    chip(c, "$1,232.00 − $1,033.15 = $198.85 a week"); subtitle(c, "Walt steps off almost $200 lighter."); disclaimer(c)
    return grab(s)

def p3_base():
    s, c = surf(); ground(c)
    walt15(c, 520, 900, 1.02, dict(face="happy", look=(0.5, -0.1), armL=(-196, -76), armR=(205, -210), thumbR=1.0, bills=4, t=0.2))
    plate(c, "$1,232", 1000, 300, 120, NAVY, CREAM, 1.0, -3); plate(c, "GROSS PAY", 1000, 440, 48, TEAL, CREAM, 1.0, -3)
    return grab(s)
def p3():
    """HAND FINISH: same drawing, same rig; left = now, right = with the finish (1.5x crop of the same frame)"""
    base = p3_base(); fin = finish(base, 3)
    def crop(im): return cv2.resize(im[190:190 + 720, 250:250 + 640], (960, 1080), interpolation=cv2.INTER_CUBIC)
    out = np.concatenate([crop(base), crop(fin)], axis=1); out[:, 957:963] = (32, 38, 58)
    arr = np.ascontiguousarray(np.dstack([out, np.full((H, W), 255, np.uint8)])); s2 = skia.Surface(arr); c = s2.getCanvas()
    plate(c, "NOW", 130, 1000, 40, NAVY, CREAM); plate(c, "HAND FINISH", 960 + 210, 1000, 40, CORAL, CREAM)
    return arr[:, :, :3].copy()

def zig(x0, x1, y, n=26, d=14):
    pts = []; w = (x1 - x0) / n
    for i in range(n + 1): pts.append((x0 + i * w, y + (d if i % 2 else 0)))
    return pts
def p4():
    """THE RECEIPT: the last seconds of every video; the items are that episode's sources"""
    s, c = surf(); ground(c)
    rx0, rx1, ry0, ry1 = 930, 1650, -40, 925
    c.save(); c.translate((rx0 + rx1) / 2, 500); c.rotate(1.6); c.translate(-(rx0 + rx1) / 2, -500)
    sh = skia.Path(); sh.moveTo(rx0 + 14, ry0); sh.lineTo(rx1 + 14, ry0); sh.lineTo(rx1 + 14, ry1 + 16)
    for x, y in reversed(zig(rx0 + 14, rx1 + 14, ry1 + 16)): sh.lineTo(x, y)
    sh.close(); c.drawPath(sh, F(NAVY, 40))
    pp = skia.Path(); pp.moveTo(rx0, ry0); pp.lineTo(rx1, ry0); pp.lineTo(rx1, ry1)
    for x, y in reversed(zig(rx0, rx1, ry1)): pp.lineTo(x, y)
    pp.close(); c.drawPath(pp, F(WHITE)); c.drawPath(pp, S(NAVY, 5))
    cx = (rx0 + rx1) / 2; y = 42
    L(c, "WALLET ANATOMY", cx, y, 50, NAVY, ELITE); y += 52
    L(c, "RECEIPT No. 001", cx, y, 32, NAVY, ELITE); y += 42
    L(c, "THE ANATOMY OF A PAYCHECK", cx, y, 28, NAVY, ELITE); y += 36
    def rule(yy): c.drawLine(rx0 + 40, yy, rx1 - 40, yy, S(NAVY, 3, dash=(10, 9)))
    rule(y); y += 42
    items = [("GROSS PAY, 1 WEEK", "$1,232.00", "BLS · USDL-26-1604 · median, full-time"), ("SOCIAL SECURITY 6.2%", "−$76.38", "SSA · Contribution and Benefit Base"),
             ("MEDICARE 1.45%", "−$17.86", "IRS · Topic 751"), ("FEDERAL INCOME TAX", "−$104.61", "IRS · IR-2026-133 · 2027 brackets")]
    for nm, amt, src in items:
        L(c, nm, rx0 + 44, y, 31, NAVY, ELITE, None, "l"); L(c, amt, rx1 - 44, y, 31, NAVY, ELITE, None, "r"); y += 37
        L(c, src, rx0 + 74, y, 23, NAVY, ELITE, None, "l", a=0.62); y += 49
    y -= 10; rule(y); y += 46
    L(c, "WALT KEEPS", rx0 + 44, y, 42, NAVY, ELITE, None, "l"); L(c, "$1,033.15", rx1 - 44, y, 42, NAVY, ELITE, None, "r"); y += 52
    L(c, "52 PAYDAYS LIKE THIS", rx0 + 44, y, 28, NAVY, ELITE, None, "l", a=0.8); L(c, "−$10,340", rx1 - 44, y, 28, NAVY, ELITE, None, "r", a=0.8); y += 40
    rule(y); y += 42
    L(c, "EVERY NUMBER OPENED AT ITS SOURCE", cx, y, 25, NAVY, ELITE); y += 36
    L(c, "02 DEC 2026 · DRAWN IN CODE", cx, y, 25, NAVY, ELITE); y += 36
    L(c, "SIMPLIFIED EXAMPLE · NOT TAX ADVICE", cx, y, 25, NAVY, ELITE, a=0.75); y += 76
    y -= 8
    for i in range(26):                                                         # the barcode is the episode number
        bw_ = 3 + ((i * 7 + 1) % 4) * 3; c.drawRect(R(rx0 + 60 + i * 13, y - 28, rx0 + 60 + i * 13 + bw_, y + 28), F(NAVY))
    
    c.save(); c.translate(rx1 - 160, y + 2); c.rotate(-7); c.drawRRect(RR(-104, -34, 104, 34, 10), S(CORAL, 7, 225)); label(c, "CHECKED", 0, 0, 36, CORAL, 900, a=0.9); c.restore()
    c.restore()
    walt15(c, 480, 890, 1.0, dict(face="smug", look=(0.85, -0.2), armL=(-196, -76), armR=(205, -230), pointR=1.0, pdirR=-18, bills=3, fat=0.9, t=0.6, turn=0.5))
    disclaimer(c)
    return grab(s)

PANELS = {"1": p1, "2": p2, "3": p4, "4": p3}                                   # sheet order: plate, pencil, receipt, hand finish
LABELS = [("1", "TABLA", "The Plate", "Jednom po videu tema se raščlani kao strana anatomskog atlasa.", "Ime kanala postaje slika. Ista tabla je i thumbnail i kraj Shorta."),
          ("2", "VLASNIKOVA OLOVKA", "The Owner's Pencil", "Vlasnik se i dalje ne vidi, ali piše po papiru.", "Samo reaguje i pita; nikad ne tvrdi broj. Jedna beleška u isto vreme."),
          ("3", "RAČUN", "The Receipt", "Poslednje sekunde svakog videa: stavke su izvori te epizode.", "Broj epizode, datum provere, pečat. Odgovor i gledaocu i YouTube recenzentu."),
          ("4", "RUČNA ZAVRŠNICA", "Hand Finish", "Isti Walt, isti crtež: linija i papir kao rukom. Uvećano 1,5×.", "Levo sada, desno predlog. Presuda tek na klipu (linija se blago pomera).")]
def sheet():
    SW, PH, LH, HH = 1440, 810, 150, 190; n = len(LABELS); TH = HH + n * (LH + PH) + 40
    s = skia.Surface(SW, TH); c = s.getCanvas(); c.drawRect(R(0, 0, SW, TH), F(NAVY))
    L(c, "WALLET ANATOMY", 48, 62, 62, CREAM, MONT, 900, "l"); L(c, "4 znaka po kojima se kanal prepoznaje", 50, 122, 34, GOLD, MONT, 700, "l")
    L(c, "predlog savetnika · 3.12.2026 · isti Walt v1.5, ista paleta, isti glas", 50, 164, 24, CREAM, MONT, 500, "l", a=0.75)
    for i, (num, name, en, l1, l2) in enumerate(LABELS):
        y = HH + i * (LH + PH); c.drawCircle(88, y + LH / 2, 44, F(CORAL)); L(c, num, 88, y + LH / 2 - 2, 56, CREAM, MONT, 900)
        L(c, name, 156, y + 40, 40, CREAM, MONT, 900, "l"); wn = T(name, 40, CREAM, MONT, 900).width(); L(c, en, 156 + wn + 10, y + 43, 26, GOLD, MONT, 600, "l")
        L(c, l1, 156, y + 86, 25, CREAM, MONT, 600, "l"); L(c, l2, 156, y + 120, 25, CREAM, MONT, 500, "l", a=0.72)
        arr = PANELS[num](); im = cv2.resize(arr, (SW, PH), interpolation=cv2.INTER_AREA)
        c.drawImage(skia.Image.fromarray(np.ascontiguousarray(np.dstack([im, np.full(im.shape[:2], 255, np.uint8)]))), 0, y + LH)
    out = np.ascontiguousarray(s.toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]); Image.fromarray(out).save(os.path.join(OUT, "walt-identity-sheet-v1.jpg"), quality=92, subsampling=0)
    print("wrote walt-identity-sheet-v1.jpg", out.shape)
def save(arr, name): Image.fromarray(arr).save(os.path.join(OUT, name)); print("wrote", name)
if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "sheet"
    if which == "sheet": sheet()
    else:
        for k, fn in PANELS.items():
            if which in (k, "all"): save(fn(), f"panel{k}.png")
