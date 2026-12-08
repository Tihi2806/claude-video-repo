"""[waltkit.draw = waltlib.py, moved as it is (Phase 1); only the Montserrat path changed: the package carries the font.]
Walt look B drawing kit (from the pilot, claude/walt-cartoon/pilot/walt_pilot.py) + new: arm() for the taker hands and the owner's hand."""
import skia, numpy as np, math
from PIL import Image, ImageDraw, ImageFont
W, H, GY = 1920, 1080, 860
from . import paths as _paths
MONT = _paths.FONTS + "/Montserrat[wght].ttf"
NAVY, TEAL, CORAL, GOLD, CREAM, WHITE = "#20263A", "#3E8E8A", "#C8553D", "#D9A63A", "#F3EEE2", "#FFFFFF"
LEATH, LEATH_L, LEATH_D, STITCH, LIMB, GREEN, DGREEN = "#C99A5B", "#DDB77C", "#A8783A", "#7A5326", "#6A4424", "#8ED79A", "#3E9B57"
GRID, FLOOR, SHADOW = "#DED5BF", "#E7DFCC", "#2E3550"
STYLE = dict(blush=0, glove="#F3EEE2", eye=0.82, shoe="#20263A")

def C(h, a=255): h = h.lstrip("#"); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(max(0, min(255, a))))
def F(col, a=255): return skia.Paint(AntiAlias=True, Color=C(col, a))
def S(col, w, a=255, dash=None):
    p = skia.Paint(AntiAlias=True, Color=C(col, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w)
    p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if dash: p.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
    return p
def R(x0, y0, x1, y1): return skia.Rect.MakeLTRB(x0, y0, x1, y1)
def RR(x0, y0, x1, y1, r): return skia.RRect.MakeRectXY(R(x0, y0, x1, y1), r, r)
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def lin(t, a, b): return clamp((t - a) / max(1e-6, b - a))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def ein(u): u = clamp(u); return u * u * u
def back(u): u = clamp(u); c = 1.2; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
def pop(t, t0, d=0.22): return back((t - t0) / d) if t >= t0 else 0.0
def stamp(t, t0, d=0.16, big=1.8): return 0.0 if t < t0 else big - (big - 1) * ease((t - t0) / d)
def box(c, rr, col, ow=7, oc=NAVY, a=255): c.drawRRect(rr, F(col, a)); c.drawRRect(rr, S(oc, ow, a))
def mix(a, b, u): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)

_tc = {}
def text(txt, size, col=NAVY, wght=800):
    k = (txt, size, col, wght)
    if k not in _tc:
        f = ImageFont.truetype(MONT, size); f.set_variation_by_axes([wght]); l, t, r, b = f.getbbox(txt); pad = 6
        im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - l, pad - t), txt, font=f, fill=col)
        _tc[k] = skia.Image.fromarray(np.array(im))
    return _tc[k]
def put(c, img, x, y, sc=1.0, rot=0.0, a=1.0, anchor="c"):
    if a <= 0 or sc <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc); p = skia.Paint(AntiAlias=True); p.setAlphaf(clamp(a))
    ox = {"c": -img.width() / 2, "l": 0, "r": -img.width()}[anchor]
    c.drawImage(img, ox, -img.height() / 2, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p); c.restore()
def label(c, txt, x, y, size, col=NAVY, wght=800, sc=1.0, a=1.0, anchor="c", rot=0.0): put(c, text(txt, size, col, wght), x, y, sc, rot, a, anchor)
def plate(c, txt, x, y, size, col, fg=CREAM, sc=1.0, rot=0.0, pad=22, a=1.0):
    if sc <= 0: return
    im = text(txt, size, fg, 900); w, h = im.width() / 2 + pad, im.height() / 2 + pad * 0.7
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc); box(c, RR(-w, -h, w, h, 16), col, 7, a=255 * a); c.restore(); put(c, im, x, y, sc, rot, a)
    return w, h
def board(c, x0, y0, x1, y1, title, hh=74, size=34, a=255):
    c.drawRRect(RR(x0 + 10, y0 + 12, x1 + 10, y1 + 12, 14), F(NAVY, 28 * a / 255)); box(c, RR(x0, y0, x1, y1, 14), WHITE, 7, a=a)
    c.save(); c.clipRRect(RR(x0, y0, x1, y1, 14), True); c.drawRect(R(x0, y0, x1, y0 + hh), F(NAVY, a)); c.restore()
    c.drawRRect(RR(x0, y0, x1, y1, 14), S(NAVY, 7, a)); label(c, title, (x0 + x1) / 2, y0 + hh / 2, size, CREAM, 800, a=a / 255)

def ground(c):
    c.drawRect(R(-200, -200, W + 200, GY), F(CREAM))
    for x in range(-180, W + 200, 60): c.drawLine(x, -200, x, GY, S(GRID, 2))
    for y in range(-160, GY, 60): c.drawLine(-200, y, W + 200, y, S(GRID, 2))
    c.drawRect(R(-200, GY, W + 200, H + 200), F(FLOOR)); c.drawLine(-200, GY, W + 200, GY, S(NAVY, 6))

def bill(c, x, y, rot=0.0, sc=1.0, a=1.0, band=None):
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    box(c, RR(-66, -38, 66, 38, 8), GREEN, 6, a=255 * a); c.drawOval(R(-20, -22, 20, 22), F(DGREEN, 255 * a)); c.drawRRect(RR(-56, -28, 56, 28, 4), S(DGREEN, 3, 255 * a))
    if band: c.drawRect(R(-14, -35, 14, 35), F(band, 255 * a)); c.drawLine(-14, -35, -14, 35, S(NAVY, 3, 255 * a)); c.drawLine(14, -35, 14, 35, S(NAVY, 3, 255 * a))
    c.restore()

def hose(c, a, b, bend, w=20):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy) + 1e-6
    p = skia.Path(); p.moveTo(*a); p.quadTo(mx - dy / n * bend, my + dx / n * bend, *b); c.drawPath(p, S(NAVY, w + 12)); c.drawPath(p, S(LIMB, w))

def arm(c, base, tip, col, bend=0.0, w=46, grip=0.0, held=0, point=False, glove=WHITE, a=255, band=CORAL, hs=1.0):
    """a sleeve from an off-screen base to a gloved hand at tip. grip 0 = open, 1 = fist; held = bills in the hand; point = index finger out"""
    bx, by = base; tx, ty = tip; dx, dy = tx - bx, ty - by; n = math.hypot(dx, dy) + 1e-6
    ctrl = ((bx + tx) / 2 - dy / n * bend, (by + ty) / 2 + dx / n * bend)
    ux, uy = tx - ctrl[0], ty - ctrl[1]; m = math.hypot(ux, uy) + 1e-6; ux, uy = ux / m, uy / m
    p = skia.Path(); p.moveTo(bx, by); p.quadTo(ctrl[0], ctrl[1], tx - ux * 30, ty - uy * 30)
    c.drawPath(p, S(NAVY, w + 14, a)); c.drawPath(p, S(col, w, a))
    cx_, cy_ = tx - ux * 40, ty - uy * 40; c.drawLine(cx_ - uy * 34, cy_ + ux * 34, cx_ + uy * 34, cy_ - ux * 34, S(NAVY, 30, a)); c.drawLine(cx_ - uy * 30, cy_ + ux * 30, cx_ + uy * 30, cy_ - ux * 30, S(CREAM if glove == WHITE else col, 16, a))
    c.save(); c.translate(tx, ty); c.rotate(math.degrees(math.atan2(uy, ux))); c.scale(hs, hs)
    for i in range(held): bill(c, 46 + i * 8, -4 + i * 10, 78 + i * 14, 0.85, band=band)
    L = 14 + 40 * (1 - grip); fing = [(-20, L if not point else 10), (0, L if not point else 56), (20, L if not point else 10)]
    for off, ln in fing: c.drawLine(16, off, 16 + ln, off * 1.08, S(NAVY, 30, a))
    c.drawLine(-4, -28, 12, -48, S(NAVY, 30, a))
    c.drawCircle(0, 0, 38, F(glove, a)); c.drawCircle(0, 0, 38, S(NAVY, 7, a))
    for off, ln in fing: c.drawLine(10, off, 16 + ln, off * 1.08, S(glove, 16, a))
    c.drawLine(-2, -24, 12, -48, S(glove, 16, a))
    c.restore()

def walt(c, x, y, s=1.0, t=0.0, fat=1.0, sq=1.0, lean=0.0, face="happy", look=(0, 0), armL=None, armR=None, walk=None, bills=2, blink=None, facing=1, brow=0.0, held=None, legs=True, dangle=0.0):
    """x = centre on the ground line y. Arms: hand targets in body coordinates (origin = bottom centre of the body, y up negative). dangle 0..1 = legs hanging (lifted)."""
    if blink is None: blink = (t * 0.31 + 0.13) % 1 < 0.035
    c.save(); c.translate(x, y); c.scale(s, s); bw, bh, leg = 300 * fat / math.sqrt(sq), 380 * sq, 118
    ph = walk; bob = abs(math.sin(ph)) * 14 if ph is not None else 3 * math.sin(t * 4)
    if legs:
        if dangle <= 0: c.drawOval(R(-bw * 0.52, -14, bw * 0.52, 14), F(NAVY, 40))
        for i, sx in enumerate((-1, 1)):
            hip = (sx * bw * 0.2, -leg - bob + 6)
            if ph is not None: fx = sx * 30 + 58 * math.cos(ph + i * math.pi) * facing; fy = -max(0.0, math.sin(ph + i * math.pi)) * 42
            else: fx, fy = sx * (62 - 30 * dangle) + dangle * 14 * math.sin(t * 9 + i * 2), dangle * 20
            hose(c, hip, (fx, fy - 20), 16 * sx)
            c.save(); c.translate(fx + 16 * facing, fy - 14); c.rotate(dangle * sx * 18); box(c, RR(-44, -20, 44, 20, 20), STYLE["shoe"] or TEAL, 7); c.restore()
    c.save(); c.translate(0, -leg - bob); c.rotate(lean)
    for i in range(bills):
        ang = -16 + i * (32 / max(1, bills - 1)) if bills > 1 else 0
        bill(c, (i - (bills - 1) / 2) * 44, -bh - 22 + 3 * math.sin(t * 5 + i), ang + 2 * math.sin(t * 3 + i * 2), 1.15)
    body = RR(-bw / 2, -bh, bw / 2, 0, 46)
    c.drawRRect(body, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(points=[(0, -bh), (0, 0)], colors=[C(LEATH_L), C(LEATH)])))
    c.save(); c.clipRRect(body, True); c.drawRect(R(-bw, -bh * 0.3, bw, 10), F(LEATH_D)); c.restore()
    c.drawRRect(body, S(NAVY, 10)); c.drawLine(-bw / 2, -bh * 0.3, bw / 2, -bh * 0.3, S(NAVY, 7))
    c.drawRRect(RR(-bw / 2 + 20, -bh + 20, bw / 2 - 20, -20, 30), S(STITCH, 5, dash=(14, 12)))
    box(c, RR(bw / 2 - 74, -bh * 0.3 - 24, bw / 2 + 8, -bh * 0.3 + 24, 14), LEATH, 7); c.drawCircle(bw / 2 - 34, -bh * 0.3, 13, F(GOLD)); c.drawCircle(bw / 2 - 34, -bh * 0.3, 13, S(NAVY, 5))
    e = STYLE["eye"]; fy, ex = -bh * 0.66, min(66, bw * 0.24); ew, eh = 27 * e, 34 * e
    if face == "surprised": ew, eh = 31 * e, 40 * e
    for sx in (-1, 1):
        if blink: c.drawArc(R(sx * ex - ew, fy - 14, sx * ex + ew, fy + 14), 20, 140, False, S(NAVY, 8))
        else:
            c.drawOval(R(sx * ex - ew, fy - eh, sx * ex + ew, fy + eh), F(WHITE)); c.drawOval(R(sx * ex - ew, fy - eh, sx * ex + ew, fy + eh), S(NAVY, 7))
            px, py = sx * ex + look[0] * 10 * e, fy + 4 + look[1] * 10 * e; pr = (13 if face == "surprised" else 16) * e
            c.drawCircle(px, py, pr, F(NAVY)); c.drawCircle(px - 5 * e, py - 6 * e, 5 * e, F(WHITE))
        by = fy - eh - 16 - brow * 12 - (10 if face == "surprised" else 0)
        inner, outer = {"happy": (-3, 1), "neutral": (0, 0), "worried": (-12, 6), "surprised": (-3, -5)}[face]
        c.drawLine(sx * (ex - 24), by + inner, sx * (ex + 24), by + outer, S(NAVY, 9))
    my = fy + 62; m = skia.Path()
    if face == "happy": m.moveTo(-40, my - 4); m.quadTo(0, my + 44, 40, my - 4); m.quadTo(0, my + 10, -40, my - 4); c.drawPath(m, F("#7A2E2A")); c.drawPath(m, S(NAVY, 7))
    elif face == "surprised": c.drawOval(R(-16, my - 6, 16, my + 30), F("#7A2E2A")); c.drawOval(R(-16, my - 6, 16, my + 30), S(NAVY, 7))
    elif face == "worried": m.moveTo(-34, my + 22); m.quadTo(-12, my - 6, 8, my + 12); m.quadTo(22, my + 22, 36, my + 8); c.drawPath(m, S(NAVY, 8))
    else: m.moveTo(-30, my + 8); m.quadTo(0, my + 20, 30, my + 8); c.drawPath(m, S(NAVY, 8))
    aL = armL or (-bw / 2 - 46, -bh * 0.2 + 4 * math.sin(t * 4)); aR = armR or (bw / 2 + 46, -bh * 0.2 - 4 * math.sin(t * 4))
    for sx, hand in ((-1, aL), (1, aR)):
        hose(c, (sx * (bw / 2 - 8), -bh * 0.5), hand, -26 * sx, 18)
        if held and sx == held[0]: held[1](c, hand)
        c.drawCircle(hand[0], hand[1], 30, F(STYLE["glove"])); c.drawCircle(hand[0], hand[1], 30, S(NAVY, 7))
        c.drawCircle(hand[0] - sx * 20, hand[1] - 18, 12, F(STYLE["glove"])); c.drawCircle(hand[0] - sx * 20, hand[1] - 18, 12, S(NAVY, 6))
    c.restore(); c.restore()
    return (x, y - s * (leg + bob + bh))

def glass(c, hand):
    c.drawLine(hand[0], hand[1], hand[0] + 50, hand[1] - 70, S(NAVY, 22)); c.drawLine(hand[0], hand[1], hand[0] + 50, hand[1] - 70, S(LIMB, 12))
    c.drawCircle(hand[0] + 88, hand[1] - 124, 62, F("#CFE8E6", 150)); c.drawCircle(hand[0] + 88, hand[1] - 124, 62, S(NAVY, 12))
def zoom(c, z, cx=W / 2, cy=H / 2): c.translate(cx, cy); c.scale(z, z); c.translate(-cx, -cy)
