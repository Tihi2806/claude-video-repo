"""[waltkit.rig2: what rig.py (Walt v1.5) takes from rig v2.1 (walt2.py): FACES, FACE_KEYS, face_side(), eye(), toon(), mixc() and the path
helpers they use. The rest of rig v2.1 (walt2(), DEFAULT, body sizes, the v2.1 gloves hand(), brow(), mouth(), shoe(), bill2(), hose_c() and
their colours) no film reached: out in Phase 3e; the whole file is in paycheck/phase3/3de/before/ and in git history.]
Walt rig v2.1 (2.12.2026). Look B. Reference: the CEO's Gemini avatars; drawn entirely in code.
Here: eyelids (blink, skeptical, worried, smiling eyes) and the expressions (FACES: brows, lids, pupils, mouth names) that rig.py draws."""
import math
import skia
from .draw import *

EYEW = "#FFFDF7"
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
def _moved(path, dx, dy): q = skia.Path(path); q.offset(dx, dy); return q
def _hex(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mixc(a, b, u): A, B = _hex(a), _hex(b); u = clamp(u); return "#%02X%02X%02X" % tuple(int(round(A[i] + (B[i] - A[i]) * u)) for i in range(3))

def toon(c, path, fill, shade=None, light=(-4, -5), ol=OLW, oc=NAVY):
    """outline (ol visible), base shade, lit fill shifted toward the light: the shade stays as a rim on the far side"""
    c.drawPath(path, S(oc, ol * 2))
    if shade:
        c.drawPath(path, F(shade)); c.save(); c.clipPath(path, doAntiAlias=True); c.drawPath(_moved(path, *light), F(fill)); c.restore()
    else: c.drawPath(path, F(fill))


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
