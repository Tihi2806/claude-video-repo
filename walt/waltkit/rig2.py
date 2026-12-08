"""[waltkit.rig2 = walt2.py, moved as it is (Phase 1). rig.py takes FACES, eye(), toon() ... from here; the rest (walt2(), shoe, mouth, bill2, hose_c) no film reaches: out in Phase 3e.]
Walt rig v2.1 (2.12.2026). Look B. Reference: the CEO's Gemini avatars; drawn entirely in code.
v2.1 over v2: union-path gloves (thumb + 3 fingers, curl, creases, cuff, shading), eyelids (blink, skeptical, worried, smiling eyes),
tapered brows, more mouths, body turn (3/4 depth moves with the head), extruded wallet with an opening, squash/stretch, lean as a bend,
rubber-hose arms and legs of constant length (they bend instead of stretching), walking feet, spring-driven bills and tab.
API: walt2(c, x, y, s, P) with P a dict (see DEFAULT); hand(...) and FACES are usable on their own."""
import math
import skia
from .draw import *

TAN_L, TAN, BAND, BACK, INSIDE, TAB, STI = "#E8BA7C", "#D49A5A", "#B98147", "#A86F37", "#6B4220", "#C98C4E", "#7A4C22"
GLOVE, GLOVE_SH, MOUTH, TONGUE, EYEW = "#F8F3E8", "#DCD0BA", "#4A1C22", "#E07562", "#FFFDF7"
SHOE_HI = "#3A4262"
OLW = 6.5                                     # visible outline width, body units

# ------------------------------------------------------------------ paths
def _paint_stroke(w):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w)
    p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join); return p
def _stroked(path, w): d = skia.Path(); _paint_stroke(w).getFillPath(path, d); return d
def _poly(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    return p
def _union(paths):
    b = skia.OpBuilder()
    for p in paths: b.add(p, skia.PathOp.kUnion_PathOp)
    return b.resolve()
def _oval(cx, cy, rx, ry): p = skia.Path(); p.addOval(R(cx - rx, cy - ry, cx + rx, cy + ry)); return p
def _circ(cx, cy, r): p = skia.Path(); p.addCircle(cx, cy, r); return p
def _rr(x0, y0, x1, y1, r): p = skia.Path(); p.addRRect(RR(x0, y0, x1, y1, r)); return p
def _moved(path, dx, dy): q = skia.Path(path); q.offset(dx, dy); return q
def _hex(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mixc(a, b, u): A, B = _hex(a), _hex(b); u = clamp(u); return "#%02X%02X%02X" % tuple(int(round(A[i] + (B[i] - A[i]) * u)) for i in range(3))
def _pol(o, a, L): r = math.radians(a); return (o[0] + L * math.cos(r), o[1] + L * math.sin(r))

def toon(c, path, fill, shade=None, light=(-4, -5), ol=OLW, oc=NAVY):
    """outline (ol visible), base shade, lit fill shifted toward the light: the shade stays as a rim on the far side"""
    c.drawPath(path, S(oc, ol * 2))
    if shade:
        c.drawPath(path, F(shade)); c.save(); c.clipPath(path, doAntiAlias=True); c.drawPath(_moved(path, *light), F(fill)); c.restore()
    else: c.drawPath(path, F(fill))

# ------------------------------------------------------------------ gloves (local frame: wrist at 0,0; fingers toward +x; thumb on the -y side)
def _finger(base, ang, L, curl): j = _pol(base, ang, L * 0.55); return [base, j, _pol(j, ang + curl, L * 0.45)]
HANDS = {
    # palm (cx, cy, rx, ry); fingers: (base, angle, length, curl, width) from index (−y) to ring (+y); thumb same; rolls = curled fingers as capsules
    "open":   dict(palm=(42, 0, 33, 33), fingers=[((62, -20), -40, 40, -6, 26), ((68, -1), -8, 44, -2, 26), ((62, 19), 22, 38, 4, 25)],
                   thumb=((30, -24), -112, 32, -14, 26)),
    "rest":   dict(palm=(42, 2, 33, 32), fingers=[((62, -16), -12, 36, 32, 26), ((68, 1), 0, 38, 30, 26), ((62, 18), 12, 33, 28, 25)],
                   thumb=((32, -24), -62, 26, 24, 25), creases=True),
    "flat":   dict(palm=(42, 2, 33, 31), fingers=[((62, -16), -5, 42, 4, 26), ((68, 1), 0, 44, 2, 26), ((62, 18), 5, 39, 0, 25)],
                   thumb=((28, -24), -58, 30, 6, 25), creases=True),
    "point":  dict(palm=(42, 2, 33, 32), fingers=[((62, -14), -2, 56, 0, 25)], rolls=[((50, 6), (70, 6), 24), ((48, 23), (66, 23), 23)],
                   fthumb=((28, -4), 4, 32, 20, 23)),
    "thumbs": dict(palm=(40, 6, 32, 33), rolls=[((44, -10), (70, -10), 24), ((46, 10), (73, 10), 24), ((44, 29), (68, 29), 23)],
                   thumb=((36, -22), -93, 46, -6, 27)),
    "fist":   dict(palm=(40, 6, 32, 33), rolls=[((44, -10), (70, -10), 24), ((46, 10), (73, 10), 24), ((44, 29), (68, 29), 23)],
                   fthumb=((24, -2), 2, 40, 30, 24)),
    "grip":   dict(palm=(42, 2, 33, 32), fingers=[((62, -15), -8, 36, 70, 26), ((67, 1), 2, 38, 68, 26), ((62, 17), 12, 33, 66, 25)],
                   thumb=((32, -24), -40, 30, 40, 25), creases=True),
}
def _finger_path(base, ang, L, curl, w):
    pts = _finger(base, ang, L, curl); return _union([_stroked(_poly(pts), w), _circ(*pts[-1], w * 0.56)]), pts

def hand(c, x, y, ang, kind="rest", sc=1.2, flip=1, light=(-4, -5), ol=OLW):
    H_ = HANDS[kind]; c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc * flip)
    r = math.radians(-ang); lx, ly = light; L_ = ((lx * math.cos(r) - ly * math.sin(r)) / sc, (lx * math.sin(r) + ly * math.cos(r)) / (sc * flip))
    olw = ol / sc
    parts = [_oval(*H_["palm"])]; fpts = []
    for f in H_.get("fingers", []):
        p, pts = _finger_path(*f); parts.append(p); fpts.append((pts, f[4]))
    if "thumb" in H_: parts.append(_finger_path(*H_["thumb"])[0])
    for a, b, w in H_.get("rolls", []): parts.append(_union([_stroked(_poly([a, b]), w), _circ(*b, w * 0.55)]))
    sil = _union(parts); toon(c, sil, GLOVE, GLOVE_SH, L_, olw)
    c.save(); c.clipPath(sil, doAntiAlias=True)
    if H_.get("creases"):
        for i in range(1, len(fpts)):
            pts, w = fpts[i]; off = []
            for k in range(len(pts)):
                a_ = pts[max(0, k - 1)]; b_ = pts[min(len(pts) - 1, k + 1)]; dx, dy = b_[0] - a_[0], b_[1] - a_[1]; n_ = math.hypot(dx, dy) + 1e-6
                off.append((pts[k][0] + dy / n_ * w * 0.48, pts[k][1] - dx / n_ * w * 0.48))
            q = skia.Path(); q.moveTo(off[0][0] + (off[1][0] - off[0][0]) * 0.35, off[0][1] + (off[1][1] - off[0][1]) * 0.35); [q.lineTo(*o) for o in off[1:]]
            c.drawPath(q, S(NAVY, 4.2 / sc))
    for i, (a, b, w) in enumerate(H_.get("rolls", [])):
        if i or "fingers" in H_: c.drawLine(a[0] - 2, a[1] - w * 0.5, b[0] + 2, b[1] - w * 0.5, S(NAVY, 4.2 / sc))
    c.restore()
    if "fthumb" in H_:
        tp = _finger_path(*H_["fthumb"])[0]; toon(c, tp, GLOVE, GLOVE_SH, L_, olw)
    cf = _rr(-4, -26, 20, 26, 11); toon(c, cf, GLOVE, GLOVE_SH, L_, olw)
    c.save(); c.clipPath(cf, doAntiAlias=True); c.drawLine(8, -30, 8, 30, S(NAVY, 3.6 / sc)); c.restore()
    c.restore()

# ------------------------------------------------------------------ limbs
def hose_c(c, a, b, side, L, w=18, mode="out", front_col=LIMB):
    """rubber hose of constant length L: bends (sagitta from arc length) instead of stretching. side -1/+1 = which way 'out' is"""
    dx, dy = b[0] - a[0], b[1] - a[1]; cl = math.hypot(dx, dy) + 1e-6
    sag = math.sqrt(max(0.0, 3 * cl * (L - cl) / 8)) if cl < L else 3.0
    sag = min(sag, cl * 0.75 + 18); nx, ny = -dy / cl, dx / cl
    if (mode == "out" and nx * side < 0) or (mode == "down" and ny < 0) or (mode == "up" and ny > 0): nx, ny = -nx, -ny
    mx, my = (a[0] + b[0]) / 2 + nx * 2 * sag, (a[1] + b[1]) / 2 + ny * 2 * sag
    p = skia.Path(); p.moveTo(*a); p.quadTo(mx, my, *b); c.drawPath(p, S(NAVY, w + OLW * 2)); c.drawPath(p, S(front_col, w))
    c.drawPath(p, S("#8A5A30", 4, 150))  # a lighter core line keeps the hose round

def shoe(c, x, y, toe, sc=1.0):
    c.save(); c.translate(x, y); c.scale(math.copysign(max(0.3, abs(toe)), toe) * sc, sc)
    p = _union([_rr(-34, -24, 30, 14, 18), _oval(22, -2, 26, 17)]); toon(c, p, NAVY, None)
    c.drawLine(-22, -15, 10, -17, S(SHOE_HI, 5)); c.drawLine(-30, 10, 44, 10, S("#141827", 4))
    c.restore()

# ------------------------------------------------------------------ face
FACES = {   # bi/bo = inner/outer brow offset (+ down), ba = arch, br = raise, lid = upper lid 0..1, lidt = lid tilt (+ inner down),
            # bot = smiling lower lid, pup = pupil size, eye = eye size, squint = happy closed arcs, mouth, mw = mouth scale. (L, R) tuples allowed.
    "neutral":   dict(bi=0, bo=0, ba=5, br=0.0, lid=0.08, lidt=0, bot=0.0, pup=1.0, eye=1.0, squint=0, mouth="flat", mw=1.0),
    "happy":     dict(bi=3, bo=-1, ba=10, br=0.25, lid=0.0, lidt=0, bot=0.16, pup=1.0, eye=1.0, squint=0, mouth="open", mw=1.0),
    "joy":       dict(bi=2, bo=-2, ba=12, br=0.45, lid=0.0, lidt=0, bot=0.0, pup=1.0, eye=1.0, squint=1, mouth="open", mw=1.12),
    "aha":       dict(bi=-2, bo=-5, ba=14, br=0.75, lid=0.0, lidt=0, bot=0.1, pup=0.92, eye=1.06, squint=0, mouth="open", mw=1.12),
    "surprised": dict(bi=-3, bo=-6, ba=17, br=1.0, lid=0.0, lidt=0, bot=0.0, pup=0.66, eye=1.12, squint=0, mouth="o", mw=1.2),
    "worried":   dict(bi=-15, bo=7, ba=2, br=0.35, lid=0.2, lidt=-16, bot=0.0, pup=0.95, eye=1.0, squint=0, mouth="worried", mw=1.0),
    "think":     dict(bi=(-7, 5), bo=(-11, 3), ba=(15, 0), br=(0.55, 0.0), lid=(0.05, 0.4), lidt=(0, 8), bot=0.0, pup=1.0, eye=1.0, squint=0, mouth="side", mw=1.0),
    "smug":      dict(bi=(4, -2), bo=(-4, -8), ba=(6, 12), br=(0.1, 0.4), lid=0.34, lidt=4, bot=0.12, pup=1.0, eye=1.0, squint=0, mouth="smirk", mw=1.0),
}
FACE_KEYS = ("bi", "bo", "ba", "br", "lid", "lidt", "bot", "pup", "eye", "squint", "mw")
def face_side(fp, k, i):
    v = fp[k]; return v[i] if isinstance(v, tuple) else v

def brow(c, x0, y0, x1, y1, arch, w0=13, w1=8):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - arch * 2; L_, Rr = [], []; N = 14
    for i in range(N + 1):
        u = i / N; px = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * cx + u * u * x1; py = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cy + u * u * y1
        tx = 2 * (1 - u) * (cx - x0) + 2 * u * (x1 - cx); ty = 2 * (1 - u) * (cy - y0) + 2 * u * (y1 - cy); n = math.hypot(tx, ty) + 1e-6
        w = (w0 + (w1 - w0) * u) / 2; L_.append((px - ty / n * w, py + tx / n * w)); Rr.append((px + ty / n * w, py - tx / n * w))
    p = _poly(L_ + Rr[::-1]); p.close(); c.drawPath(p, F(NAVY)); c.drawCircle(x0, y0, w0 / 2, F(NAVY)); c.drawCircle(x1, y1, w1 / 2, F(NAVY))

def eye(c, cx, cy, rx, ry, look, fp, i, skin, blink):
    side = -1 if i == 0 else 1
    if face_side(fp, "squint", i) > 0.5:
        p = skia.Path(); p.moveTo(cx - rx * 0.95, cy + ry * 0.25); p.quadTo(cx, cy - ry * 1.05, cx + rx * 0.95, cy + ry * 0.25); c.drawPath(p, S(NAVY, 9)); return
    if max(face_side(fp, "lid", i), blink) >= 0.9:                       # closed: a soft curved line, no white
        p = skia.Path(); p.moveTo(cx - rx * 0.92, cy + 4); p.quadTo(cx, cy + ry * 0.42, cx + rx * 0.92, cy + 4); c.drawPath(p, S(NAVY, 8)); return
    o = _oval(cx, cy, rx, ry); c.drawPath(o, F(EYEW)); c.save(); c.clipPath(o, doAntiAlias=True)
    pr = 17.5 * face_side(fp, "pup", i); px = cx + look[0] * (rx - pr * 0.85 - 2); py = cy + 3 + look[1] * (ry - pr * 1.05 - 2)
    c.drawOval(R(px - pr, py - pr * 1.2, px + pr, py + pr * 1.2), F(NAVY))
    c.drawCircle(px - pr * 0.36, py - pr * 0.52, pr * 0.42, F(WHITE)); c.drawCircle(px + pr * 0.42, py + pr * 0.55, pr * 0.19, F(WHITE))
    lid = max(face_side(fp, "lid", i), blink); bot = face_side(fp, "bot", i) * (1 - blink)
    if bot > 0.01:
        yb = cy + ry - 2 * ry * bot; p = skia.Path(); p.moveTo(cx - rx - 6, cy + ry + 20); p.lineTo(cx - rx - 6, yb + 8); p.quadTo(cx, yb - 10, cx + rx + 6, yb + 8)
        p.lineTo(cx + rx + 6, cy + ry + 20); p.close(); c.drawPath(p, F(skin)); q = skia.Path(); q.moveTo(cx - rx - 6, yb + 8); q.quadTo(cx, yb - 10, cx + rx + 6, yb + 8); c.drawPath(q, S(NAVY, 5))
    if lid > 0.01:
        yl = cy - ry + 2 * ry * min(1.0, lid) + (3 if lid >= 0.98 else 0); dt = math.tan(math.radians(face_side(fp, "lidt", i))) * rx * (1 - lid * 0.6)
        yi, yo = yl + dt, yl - dt; xL, xR = cx - rx - 6, cx + rx + 6; yL, yR = (yo, yi) if side < 0 else (yi, yo)
        p = skia.Path(); p.moveTo(xL, cy - ry - 30); p.lineTo(xR, cy - ry - 30); p.lineTo(xR, yR); p.quadTo(cx, (yL + yR) / 2 + 8 * (1 - lid), xL, yL); p.close()
        c.drawPath(p, F(skin)); q = skia.Path(); q.moveTo(xR, yR); q.quadTo(cx, (yL + yR) / 2 + 8 * (1 - lid), xL, yL); c.drawPath(q, S(NAVY, 6))
    c.restore(); c.drawPath(o, S(NAVY, 7))

def mouth(c, mx, my, name, mw):
    c.save(); c.translate(mx, my); c.scale(mw, mw); p = skia.Path()
    if name == "open":
        p.moveTo(-36, -2); p.quadTo(0, 8, 36, -2); p.cubicTo(30, 50, -30, 50, -36, -2); p.close()
        c.drawPath(p, F(MOUTH)); c.save(); c.clipPath(p, doAntiAlias=True); c.drawOval(R(-22, 24, 22, 56), F(TONGUE)); c.restore(); c.drawPath(p, S(NAVY, 7))
        for sx in (-1, 1): c.drawLine(sx * 36, -2, sx * 43, -9, S(NAVY, 5))
    elif name == "o": c.drawOval(R(-15, -4, 15, 34), F(MOUTH)); c.save(); c.clipPath(_oval(0, 15, 15, 19), doAntiAlias=True); c.drawOval(R(-10, 20, 10, 40), F(TONGUE)); c.restore(); c.drawOval(R(-15, -4, 15, 34), S(NAVY, 7))
    elif name == "side": c.drawLine(-4, 10, 22, 4, S(NAVY, 8)); c.drawLine(22, 4, 27, -2, S(NAVY, 5))
    elif name == "smirk":
        p.moveTo(-24, 6); p.quadTo(4, 18, 30, -4); c.drawPath(p, S(NAVY, 8)); c.drawLine(30, -4, 35, -11, S(NAVY, 5))
    elif name == "worried":
        p.moveTo(-30, 20); p.cubicTo(-22, -6, 22, -6, 30, 20); p.quadTo(0, 12, -30, 20); p.close(); c.drawPath(p, F(MOUTH)); c.drawPath(p, S(NAVY, 7))
    else: c.drawLine(-24, 8, 24, 8, S(NAVY, 8))
    c.restore()

# ------------------------------------------------------------------ bills
def bill2(c, x, y, rot, sc=1.0, a=1.0):
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc); al = 255 * a
    c.drawRRect(RR(-46, -170, 46, 0, 8), S(NAVY, 12, al)); c.drawRRect(RR(-46, -170, 46, 0, 8), F(GREEN, al)); c.drawRRect(RR(-36, -160, 36, -10, 5), S(DGREEN, 4, al))
    c.drawCircle(0, -85, 19, F(DGREEN, 190 * a)); c.drawCircle(0, -85, 11, F(GREEN, al))
    for sx in (-1, 1):
        for sy in (-138, -32): c.drawCircle(sx * 22, sy, 7, S(DGREEN, 3, al))
    c.restore()

# ------------------------------------------------------------------ Walt
DEFAULT = dict(face="happy", fp=None, mouth=None, look=(0.0, 0.0), blink=0.0, turn=0.0, lean=0.0, sq=1.0, fat=1.0, lift=0.0,
               bills=4, bill_sway=0.0, bill_lift=0.0, tremble=0.0, tab_rot=0.0,
               armL=(-176, -80), armR=(176, -74), angL=104, angR=76, handL="rest", handR="rest", flipL=1, flipR=1, frontL=False, frontR=False,
               feet=((-58, 0), (58, 0)), feet_lift=(0.0, 0.0), toe=(-1, 1), legs=True, shadow=1.0, t=0.0)
BW, BH, LEG, ARM_L, LEG_L = 290, 380, 100, 168, 108

def walt2(c, x, y, s=1.0, P=None):
    P = dict(DEFAULT, **(P or {})); t = P["t"]; fp = dict(FACES[P["face"]]); fp.update(P["fp"] or {}); mname = P["mouth"] or FACES[P["face"]]["mouth"]
    bw, bh = BW * P["fat"], BH; turn, sq, lift = P["turn"], P["sq"], P["lift"]
    c.save(); c.translate(x, y); c.scale(s, s)
    by = -LEG - lift                                                            # body bottom
    if P["shadow"] > 0:
        k = 1 / (1 + max(0.0, lift) / 260); c.drawOval(R(-bw * 0.55 * k, -12 * k, bw * 0.55 * k, 12 * k), F(NAVY, 42 * k * P["shadow"]))
    if P["legs"]:
        for i, sx in enumerate((-1, 1)):
            fx, fy = P["feet"][i]; fy -= P["feet_lift"][i]; hip = (sx * bw * 0.2, by + 2)
            hose_c(c, hip, (fx, fy - 16), sx, LEG_L, 18)
            shoe(c, fx + 8 * P["toe"][i], fy - 8, P["toe"][i])
    c.translate(0, by); lr = P["lean"]; c.rotate(lr * 0.45); c.skew(-math.tan(math.radians(lr * 0.55)), 0)
    shx = 1 / math.sqrt(sq)
    shL, shR = ((-bw / 2 + 16) * shx, -bh * 0.42 * sq), ((bw / 2 - 16) * shx, -bh * 0.31 * sq)
    hs = [(shL, P["armL"], -1, P["frontL"]), (shR, P["armR"], 1, P["frontR"])]
    for sh, hd, sd, fr in hs:
        if not fr: hose_c(c, sh, hd, sd, ARM_L, 18)
    # ---- body (squash and stretch about the bottom)
    c.save(); c.scale(shx, sq)
    dx, dy = clamp(22 - 50 * turn, -60, 70), -14; front = _rr(-bw / 2, -bh, bw / 2, 0, 36)
    ext = _union([_moved(front, dx * k / 6, dy * k / 6) for k in range(7)]); toon(c, ext, BACK, None, ol=OLW * 1.25)
    top = skia.Path(); top.addRect(R(-bw, -bh - 40, bw, -bh + 26)); opening = skia.Op(skia.Op(ext, front, skia.PathOp.kDifference_PathOp), top, skia.PathOp.kIntersect_PathOp)
    if opening: c.drawPath(opening, F(INSIDE)); c.drawPath(opening, S(NAVY, 5))
    nb = int(P["bills"])
    for i in range(nb):
        k = i - (nb - 1) / 2; tr = P["tremble"] * 3.5 * math.sin(t * 61 + i * 2.1)
        bill2(c, k * 44 + dx * 0.5, -bh + 72 - P["bill_lift"] - 10 * (1 - abs(k) / 2), k * 11 + P["bill_sway"] * (1 + 0.35 * abs(k)) + tr)
    c.drawPath(front, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(points=[(0, -bh), (0, 0)], colors=[C(TAN_L), C(TAN)])))
    c.save(); c.clipPath(front, doAntiAlias=True)
    sdx = 1 if dx >= 0 else -1; edge = bw / 2 * sdx
    c.drawRect(R(min(edge, edge - sdx * 30), -bh, max(edge, edge - sdx * 30), 0), F(BAND, 95))           # turning side in shade
    c.drawLine(-bw / 2 + 34, -bh + 13, bw / 2 - 74, -bh + 13, S("#F6D7A2", 8))                            # top highlight
    y0, y1 = -bh * 0.27, -bh * 0.12; c.drawRect(R(-bw, y0, bw, y1), F(BAND)); c.drawLine(-bw, y0, bw, y0, S(NAVY, 6)); c.drawLine(-bw, y1, bw, y1, S(NAVY, 6))
    for yy in (y0 + 10, y1 - 10): c.drawLine(-bw / 2 + 14, yy, bw / 2 - 14, yy, S(STI, 4, dash=(12, 9)))
    c.restore()
    c.drawPath(_rr(-bw / 2 + 15, -bh + 15, bw / 2 - 15, -15, 24), S(STI, 4, dash=(14, 10))); c.drawPath(front, S(NAVY, OLW * 1.35))
    # tab (wobbles about its root)
    tx0, ty0, tx1, ty1 = bw / 2 - 74, -bh * 0.575, bw / 2 + 34, -bh * 0.355
    c.save(); c.translate(tx0 + 20, (ty0 + ty1) / 2); c.rotate(P["tab_rot"]); c.translate(-(tx0 + 20), -(ty0 + ty1) / 2)
    tab = _rr(tx0, ty0, tx1, ty1, 26); toon(c, tab, TAB, BAND, (-3, -4)); c.drawPath(_rr(tx0 + 10, ty0 + 10, tx1 - 10, ty1 - 10, 18), S(STI, 4, dash=(10, 8)))
    bx_, by_ = tx1 - 42, (ty0 + ty1) / 2; c.drawCircle(bx_, by_, 19, F(GOLD)); c.drawCircle(bx_, by_, 19, S(NAVY, 6)); c.drawCircle(bx_ - 6, by_ - 6, 5, F("#F6DC97")); c.restore()
    # face (moves with the turn; the far eye narrows)
    fx = -18 + 34 * turn; ey, ex = -bh * 0.665, 60 * (1 - 0.1 * abs(turn))
    skin = mixc(TAN_L, TAN, 0.335)
    for i, sx in enumerate((-1, 1)):
        far = (sx < 0 and turn > 0) or (sx > 0 and turn < 0); wk = 1 - (0.12 * abs(turn) if far else 0); es = face_side(fp, "eye", i)
        eye(c, fx + sx * ex, ey, 30 * es * wk, 38 * es, P["look"], fp, i, skin, P["blink"])
    for i, sx in enumerate((-1, 1)):
        es = face_side(fp, "eye", i)
        if face_side(fp, "squint", i) > 0.5: by0 = ey - 38 * es - 16 - face_side(fp, "br", i) * 14
        else: by0 = ey - 38 * es - 18 - face_side(fp, "br", i) * 16
        bi, bo, ba = face_side(fp, "bi", i), face_side(fp, "bo", i), face_side(fp, "ba", i)
        brow(c, fx + sx * (ex - 30), by0 + bi, fx + sx * (ex + 30), by0 + bo, ba)
    mouth(c, fx + (6 * turn), -bh * 0.49, mname, face_side(fp, "mw", 0))
    c.restore()
    # ---- front arms, then hands (hands always on top)
    for sh, hd, sd, fr in hs:
        if fr: hose_c(c, sh, hd, sd, ARM_L, 18, mode="down")
    hand(c, *P["armL"], P["angL"], P["handL"], 1.2, P["flipL"]); hand(c, *P["armR"], P["angR"], P["handR"], 1.2, P["flipR"])
    c.restore()
    return (x, y + s * (by - bh * sq))
