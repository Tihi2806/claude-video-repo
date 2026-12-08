"""[waltkit.rig = walt15.py, moved as it is (Phase 1).]
Walt rig v1.5 (CEO, 2.12.2026 22:05): the original Walt (pilot / cold open v4, look B) with the v2.1 eyes only
(eyelids, smiling lower lids, happy closed eyes, pupil size, two highlights). Brows stay the original straight lines (driven by the
same expression values), mouths stay the original ones (+ "side" and "smirk" drawn in the same line style).
Hands are simple: HANDS="mitt" = a round glove with a thumb nub and a cuff, screen-aligned (it never flips or spins), with two
gestures that grow out smoothly (index finger, thumb up); HANDS="circle" = the original two circles.
Arms bend toward a fixed pole (out and down), so the elbow never jumps sides. API: walt15(c, x, y, s, P) -> top centre of the body (screen).
v1.5.1 (cold open port, 2.12.2026): held=(side, fn) prop drawn under that hand (fn(c, wrist) in body units, like the old walt());
dangle 0..1 = legs hanging when Walt is lifted (as the old walt()); brow 0..1 = extra brow raise on top of the expression
(old walt() brow: 12 px per unit -> 0.85 "br"); blink_at() = soft blinks (close 0.05 s, hold 0.03 s, open 0.09 s)."""
import math, os
import skia
from .draw import *
from .rig2 import FACES, FACE_KEYS, face_side, eye, mixc, toon, _union, _stroked, _poly, _circ, _oval

GLOVE, GLOVE_SH, MOUTH_C = STYLE["glove"], "#DCD3C0", "#7A2E2A"
HANDS = os.environ.get("HANDS", "mitt")
BW1, BH1, LEG1, ARM1 = 300, 380, 118, 205

def arm_curve(c, sh, wr, side, L=ARM1, w=18):
    dx, dy = wr[0] - sh[0], wr[1] - sh[1]; cl = math.hypot(dx, dy) + 1e-6
    sag = min(34.0, math.sqrt(max(0.0, 3 * cl * (L - cl) / 8))) if cl < L else 0.0
    nx, ny = -dy / cl, dx / cl; mx, my = (sh[0] + wr[0]) / 2, (sh[1] + wr[1]) / 2
    px, py = sh[0] + side * 420, sh[1] + 300                                   # pole: out and down
    if (px - mx) * nx + (py - my) * ny < 0: nx, ny = -nx, -ny
    cx, cy = mx + nx * 2 * sag, my + ny * 2 * sag
    p = skia.Path(); p.moveTo(*sh); p.quadTo(cx, cy, *wr); c.drawPath(p, S(NAVY, w + 12)); c.drawPath(p, S(LIMB, w))
    ux, uy = wr[0] - cx, wr[1] - cy; n = math.hypot(ux, uy) + 1e-6; return ux / n, uy / n

def mitt(c, x, y, side, adir, point=0.0, pdir=0.0, thumb=0.0, mode=None):
    mode = mode or HANDS
    if mode == "circle":                                                      # the original hands
        c.drawCircle(x, y, 30, F(GLOVE)); c.drawCircle(x, y, 30, S(NAVY, 7))
        c.drawCircle(x - side * 20, y - 18, 12, F(GLOVE)); c.drawCircle(x - side * 20, y - 18, 12, S(NAVY, 6)); return
    ax, ay = adir; g = max(point, thumb)
    cuff = skia.Path(); cuff.addRRect(RR(-11, -25, 11, 25, 10)); m = skia.Matrix(); m.setRotate(math.degrees(math.atan2(ay, ax))); m.postTranslate(x - ax * 24, y - ay * 24); cuff.transform(m)
    toon(c, cuff, GLOVE, GLOVE_SH, (-3, -4), 6)
    parts = [_oval(x, y, 31 - 3 * g, 29 - 2 * g)]
    if point > 0.02:
        r = math.radians(pdir); L = 14 + 50 * point; tip = (x + math.cos(r) * L, y + math.sin(r) * L)
        parts += [_stroked(_poly([(x, y), tip]), 21), _circ(*tip, 11.5)]
    if thumb > 0.02:                                                          # raised thumb is part of the hand's outline (no line inside)
        b = (x - side * 15, y - 12); tip = (b[0] - side * 2, b[1] - 10 - 40 * thumb)
        parts += [_stroked(_poly([b, tip]), 22), _circ(*tip, 12)]
    toon(c, _union(parts), GLOVE, GLOVE_SH, (-4, -5), 6.5)
    if thumb <= 0.02: toon(c, _oval(x - side * 20, y - 18, 12, 13), GLOVE, GLOVE_SH, (-3, -4), 6)

def mouth1(c, mx, my, name, mw):
    c.save(); c.translate(mx, my); c.scale(mw, mw); m = skia.Path()
    if name == "open": m.moveTo(-40, -4); m.quadTo(0, 44, 40, -4); m.quadTo(0, 10, -40, -4); c.drawPath(m, F(MOUTH_C)); c.drawPath(m, S(NAVY, 7))
    elif name == "o": c.drawOval(R(-16, -6, 16, 30), F(MOUTH_C)); c.drawOval(R(-16, -6, 16, 30), S(NAVY, 7))
    elif name == "worried": m.moveTo(-34, 22); m.quadTo(-12, -6, 8, 12); m.quadTo(22, 22, 36, 8); c.drawPath(m, S(NAVY, 8))
    elif name == "side": m.moveTo(-6, 14); m.quadTo(10, 16, 26, 8); c.drawPath(m, S(NAVY, 8))
    elif name == "smirk": m.moveTo(-28, 8); m.quadTo(6, 24, 34, -2); c.drawPath(m, S(NAVY, 8))
    else: m.moveTo(-30, 8); m.quadTo(0, 20, 30, 8); c.drawPath(m, S(NAVY, 8))
    c.restore()

def blink_at(t, times):
    """soft blink: 0 open .. 1 closed; close 0.05 s, hold 0.03 s, open 0.09 s from each start time"""
    b = 0.0
    for t0 in times:
        u = t - t0
        if 0 <= u < 0.05: b = max(b, u / 0.05)
        elif 0.05 <= u < 0.08: b = 1.0
        elif 0.08 <= u < 0.17: b = max(b, 1 - (u - 0.08) / 0.09)
    return b

DEFAULT15 = dict(face="happy", fp=None, mouth=None, look=(0.0, 0.0), blink=0.0, turn=0.0, lean=0.0, sq=1.0, fat=1.0, lift=0.0,
                 bills=4, bill_sway=0.0, bill_lift=0.0, tremble=0.0, tab_rot=0.0, armL=(-196, -76), armR=(196, -76),
                 pointL=0.0, pointR=0.0, pdirL=180.0, pdirR=0.0, thumbL=0.0, thumbR=0.0,
                 feet=((-62, 0), (62, 0)), feet_lift=(0.0, 0.0), facing=1, legs=True, shadow=1.0, t=0.0,
                 held=None, dangle=0.0, brow=0.0)

def walt15(c, x, y, s=1.0, P=None):
    P = dict(DEFAULT15, **(P or {})); t = P["t"]; fp = dict(FACES[P["face"]]); fp.update(P["fp"] or {}); mname = P["mouth"] or FACES[P["face"]]["mouth"]
    if P["brow"]: fp["br"] = tuple(v + 0.85 * P["brow"] for v in fp["br"]) if isinstance(fp["br"], tuple) else fp["br"] + 0.85 * P["brow"]
    sq, lift, dg = P["sq"], P["lift"], P["dangle"]; bw, bh = BW1 * P["fat"] / math.sqrt(sq), BH1 * sq
    c.save(); c.translate(x, y); c.scale(s, s); by = -LEG1 - lift
    if P["shadow"] > 0 and dg <= 0:
        k = 1 / (1 + max(0.0, lift) / 260); c.drawOval(R(-bw * 0.52 * k, -14 * k, bw * 0.52 * k, 14 * k), F(NAVY, 40 * k * P["shadow"]))
    if P["legs"]:
        for i, sx in enumerate((-1, 1)):
            if dg > 0:                                                           # lifted: feet come in, hang lower and swing (as the old walt())
                fx, fy = sx * (62 - 30 * dg) + dg * 14 * math.sin(t * 9 + i * 2), dg * 20; rot = dg * sx * 18
            else:
                fx, fy = P["feet"][i]; fy -= P["feet_lift"][i]; rot = 0.0
            hose(c, (sx * bw * 0.2, by + 6), (fx, fy - 20), 16 * sx)
            c.save(); c.translate(fx + 16 * P["facing"], fy - 14); c.rotate(rot); box(c, RR(-44, -20, 44, 20, 20), NAVY, 7); c.drawLine(-28, -9, 6, -11, S("#3A4262", 5)); c.restore()
    c.translate(0, by); lr = P["lean"]; c.rotate(lr * 0.5); c.skew(-math.tan(math.radians(lr * 0.5)), 0)
    nb = int(P["bills"])                                                         # bills behind the top edge
    for i in range(nb):
        k = i - (nb - 1) / 2; ang = (-16 + i * (32 / max(1, nb - 1))) if nb > 1 else 0.0
        jit = P["tremble"] * 3.5 * math.sin(t * 61 + i * 2.1)
        bill(c, k * 44, -bh - 22 - P["bill_lift"] + 3 * math.sin(t * 5 + i), ang + P["bill_sway"] * (1 + 0.35 * abs(k)) + jit + 2 * math.sin(t * 3 + i * 2), 1.15)
    body = RR(-bw / 2, -bh, bw / 2, 0, 46)
    c.drawRRect(body, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(points=[(0, -bh), (0, 0)], colors=[C(LEATH_L), C(LEATH)])))
    c.save(); c.clipRRect(body, True); c.drawRect(R(-bw, -bh * 0.3, bw, 10), F(LEATH_D)); c.restore()
    c.drawRRect(body, S(NAVY, 10)); c.drawLine(-bw / 2, -bh * 0.3, bw / 2, -bh * 0.3, S(NAVY, 7))
    c.drawRRect(RR(-bw / 2 + 20, -bh + 20, bw / 2 - 20, -20, 30), S(STITCH, 5, dash=(14, 12)))
    tx, ty = bw / 2 - 74, -bh * 0.3
    c.save(); c.translate(tx, ty); c.rotate(P["tab_rot"]); c.translate(-tx, -ty)
    box(c, RR(bw / 2 - 74, ty - 24, bw / 2 + 8, ty + 24, 14), LEATH, 7); c.drawCircle(bw / 2 - 34, ty, 13, F(GOLD)); c.drawCircle(bw / 2 - 34, ty, 13, S(NAVY, 5)); c.restore()
    # face: v2.1 eyes, original brows and mouth
    fx = 22 * P["turn"]; fy, ex = -bh * 0.66, min(66, bw * 0.24); skin = mixc(LEATH_L, LEATH, 0.34)
    for i, sx in enumerate((-1, 1)):
        es = face_side(fp, "eye", i); eye(c, fx + sx * ex, fy, 30 * es, 38 * es, P["look"], fp, i, skin, P["blink"])
    for i, sx in enumerate((-1, 1)):
        es = face_side(fp, "eye", i); yb = fy - 38 * es - 15 - face_side(fp, "br", i) * 14
        if face_side(fp, "squint", i) > 0.5: yb += 8
        c.drawLine(fx + sx * (ex - 24), yb + face_side(fp, "bi", i) * 0.8, fx + sx * (ex + 24), yb + face_side(fp, "bo", i) * 0.8, S(NAVY, 9))
    mouth1(c, fx, fy + 62, mname, face_side(fp, "mw", 0))
    # arms (over the body edge, as in the original) and hands; a held prop goes under its hand
    for side, key in ((-1, "L"), (1, "R")):
        sh = (side * (bw / 2 - 8), -bh * 0.5); wr = P["arm" + key]
        d = arm_curve(c, sh, wr, side)
        if P["held"] and P["held"][0] == side: P["held"][1](c, wr)
        mitt(c, wr[0], wr[1], side, d, P["point" + key], P["pdir" + key], P["thumb" + key])
    c.restore(); c.restore()
    return (x, y - s * (LEG1 + lift + bh))
