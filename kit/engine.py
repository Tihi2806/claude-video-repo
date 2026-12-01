"""Chat kit v2 engine: one-continuous-scene finance Shorts, code-drawn (numpy + OpenCV + PIL), black and gold.
A scene file imports * from here, calls configure(...), defines render(f) and calls main(render, CHORDS).
Time unit inside the engine is the TICK (30 per second); the film is rendered at 60 fps in half-tick steps.
Locked format: see claude/format-standard-v1.md. Do not change constants here without the CEO saying so."""
import json, math, subprocess, sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = json.load(open(os.environ.get("CUES", "cues.json")))
CUES = {c["id"]: c for c in D["cues"]}
N = int(round(D["duration"] * FPS))
MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
if not os.path.exists(MONT):
    import glob as _g
    _c = _g.glob("/usr/share/fonts/**/Montserrat*wght*.ttf", recursive=True) + _g.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Montserrat*.ttf"))
    if not _c: raise SystemExit("Montserrat variable font not found; the look depends on it")
    MONT = _c[0]

NAVY = (12, 11, 10); TEAL = (84, 204, 255); CORAL = (84, 104, 255); WHITE = (245, 245, 245)
DTEAL = (38, 132, 178); MINT = (188, 234, 255); GREY = (165, 165, 165); DARK = (14, 12, 10)

def fr(t): return int(round(t * FPS))
def clean(w): return w.lower().strip(".,?!:")
LEAD = 3          # a reaction lands 3 ticks (0.1 s) before its word; captions stay on the word
def WF(cue, word, nth=0, lead=None):
    hits = [w for w in CUES[cue]["words"] if clean(w["text"]) == word.lower()]
    return fr(hits[nth]["start"]) - (LEAD if lead is None else lead)
LOG = {}          # sound events, filled by the drawing calls themselves
def log(kind, at, key="", gain=1.0, pan=0.0, **kw):
    LOG.setdefault((kind, round(float(at), 2), key), dict(kind=kind, f=float(at), gain=gain, pan=max(-0.8, min(0.8, pan)), **kw))
def roll(v0, v1, f, f0, dur, key=""):
    """figure that counts from v0 to v1 with a hard ease-out (half the remaining distance every ~3 ticks)"""
    log("count", f0, key, dur=float(dur))
    u = min(1.0, max(0.0, (f - f0) / dur))
    return v1 if u >= 1 else v0 + (v1 - v0) * (1 - 2 ** (-9 * u)) / (1 - 2 ** -9)
def CS(cue): return fr(CUES[cue]["start"])
def CE(cue): return fr(CUES[cue]["end"])
ALLW = [w for c in D["cues"] for w in c["words"]]

def ease(t): t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)
def ramp(f, a, b): return ease((f - a) / max(1e-6, b - a))
def lin(f, a, b): return min(1.0, max(0.0, (f - a) / max(1e-6, b - a)))
def out_back(t):
    t = min(1.0, max(0.0, t)); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

# ---------------------------------------------------------------- text
_fc, _tc = {}, {}
def font(size, wght):
    k = (size, wght)
    if k not in _fc:
        f = ImageFont.truetype(MONT, size)
        try: f.set_variation_by_axes([wght])
        except Exception: pass
        _fc[k] = f
    return _fc[k]

def text_sprite(txt, size, wght, color, stroke=0, stroke_col=DARK, glow=0):
    key = (txt, size, wght, color, stroke, stroke_col, glow)
    if key in _tc: return _tc[key]
    f = font(size, wght)
    l, t, r, b = f.getbbox(txt, stroke_width=stroke)
    pad = 8 + glow * 3
    im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    rgb = lambda c: (c[2], c[1], c[0], 255)
    ImageDraw.Draw(im).text((pad - l, pad - t), txt, font=f, fill=rgb(color), stroke_width=stroke, stroke_fill=rgb(stroke_col))
    a = np.array(im)[..., [2, 1, 0, 3]].copy()
    if glow:
        g = cv2.GaussianBlur(a, (0, 0), glow)
        g[..., :3] = color
        g[..., 3] = np.clip(g[..., 3].astype(np.float32) * 1.3, 0, 200).astype(np.uint8)
        al = a[..., 3:4] / 255.0
        out = g.astype(np.float32)
        out[..., :3] = a[..., :3] * al + g[..., :3] * (1 - al)
        out[..., 3] = np.maximum(a[..., 3], g[..., 3])
        a = out.astype(np.uint8)
    if len(_tc) > 4000: _tc.clear()
    _tc[key] = a
    return a

def paste(canvas, spr, cx, cy, scale=1.0, angle=0.0, alpha=1.0, anchor="c"):
    if alpha <= 0.01 or scale <= 0.02: return
    h, w = spr.shape[:2]
    if abs(scale - 1) > 1e-3 or angle != 0.0:
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, scale)
        cos, sin = abs(M[0, 0]), abs(M[0, 1])
        nw, nh = int(w * cos + h * sin) + 2, int(w * sin + h * cos) + 2
        M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
        spr = cv2.warpAffine(spr, M, (nw, nh), flags=cv2.INTER_AREA if scale < 0.8 else cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        h, w = nh, nw
    x0 = int(round(cx - w / 2)); y0 = int(round(cy - h / 2 if anchor == "c" else cy - h))
    x1, y1 = max(0, x0), max(0, y0); x2, y2 = min(W, x0 + w), min(H, y0 + h)
    if x2 <= x1 or y2 <= y1: return
    s = spr[y1 - y0:y2 - y0, x1 - x0:x2 - x0]
    a = (s[..., 3:4].astype(np.float32) / 255.0) * alpha
    canvas[y1:y2, x1:x2] = (s[..., :3] * a + canvas[y1:y2, x1:x2] * (1 - a)).astype(np.uint8)

def label(canvas, txt, cx, cy, f, at, size=64, color=WHITE, wght=800, glow=5, angle=0, until=None, pop=8):
    log("pop", at, txt, gain=0.6, pan=(cx - 540) / 900)
    if f < at or (until is not None and f > until + 8): return
    s = text_sprite(txt, size, wght, color, stroke=5, glow=glow)
    a = 1.0 if until is None else 1 - lin(f, until, until + 8)
    paste(canvas, s, cx, cy, scale=out_back((f - at) / pop), angle=angle, alpha=a)

_sc = {}
def stamp_sprite(txt, size, color):
    k = (txt, size, color)
    if k not in _sc:
        t = text_sprite(txt, size, 900, color)
        h, w = t.shape[:2]; pad = 26
        im = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.uint8)
        cv2.rectangle(im, (6, 6), (w + 2 * pad - 7, h + 2 * pad - 7), (*NAVY, 235), -1)
        cv2.rectangle(im, (6, 6), (w + 2 * pad - 7, h + 2 * pad - 7), (*color, 255), 9)
        reg = im[pad:pad + h, pad:pad + w]; a = t[..., 3:4] / 255.0
        reg[..., :3] = (t[..., :3] * a + reg[..., :3] * (1 - a)).astype(np.uint8); reg[..., 3] = np.maximum(reg[..., 3], t[..., 3])
        _sc[k] = im
    return _sc[k]

def stamp(canvas, txt, cx, cy, f, at, color=CORAL, size=72, angle=-7, until=None):
    log("thud", at, txt, gain=0.9, pan=(cx - 540) / 900, pitch=0.85 if color == CORAL else 1.0)
    if f < at or (until is not None and f > until + 8): return
    k = (f - at) / 5
    sc = 2.4 - 1.4 * ease(k)
    sh = 10 * math.sin((f - at) * 2.3) * max(0, 1 - (f - at) / 9) if f - at >= 5 else 0
    a = min(1, 0.3 + k) * (1.0 if until is None else 1 - lin(f, until, until + 8))
    paste(canvas, stamp_sprite(txt, size, color), cx + sh, cy, scale=sc, angle=angle, alpha=a)

def money(v):
    return "$" + f"{int(round(v)):,}"

# ---------------------------------------------------------------- camera
ST = {}      # station name -> world x (configure fills it)
SEQ = []     # (station, first tick, "whip" | "glide" [, dict(z=, ty=, y=)])
WHIP, GLIDE = 7, 18
FOCAL, CX, CY = 1500.0, 540.0, 960.0
def _pose(k, f):
    name, s0 = SEQ[k][0], SEQ[k][1]; o = SEQ[k][3] if len(SEQ[k]) > 3 else {}
    s1 = SEQ[k + 1][1] if k + 1 < len(SEQ) else N
    u = lin(f, s0, s1)
    pos = np.array([ST[name] - 70 + 140 * u, o.get("y", 400) + 25 * math.sin(f / 40), o.get("z", 1620) - 190 * ease(u)])
    tgt = np.array([ST[name] + 20 * math.sin(f / 50), o.get("ty", 330.0), 0.0])
    return pos, tgt
def _dur(k): return WHIP if SEQ[k][2] == "whip" else GLIDE
def cam_state(f):
    """Returns (pos, target, blur speed)."""
    k = 0
    for j in range(1, len(SEQ)):
        if f >= SEQ[j][1] - _dur(j) / 2: k = j
    pos, tgt = _pose(k, f); speed = 0.0
    if k > 0:
        d = _dur(k); a = SEQ[k][1] - d / 2
        if f < a + d:
            w = ease((f - a) / d); pp, pt = _pose(k - 1, f)
            pos = pp * (1 - w) + pos * w; tgt = pt * (1 - w) + tgt * w
            speed = math.sin(math.pi * (f - a) / d) * (1.0 if d == WHIP else 0.28)
    return pos, tgt, speed

class Cam:
    def __init__(self, f):
        self.p, t, self.speed = cam_state(f)
        fw = t - self.p; fw /= np.linalg.norm(fw)
        r = np.cross(fw, [0, 1, 0]); r /= np.linalg.norm(r)
        self.fw, self.r, self.u = fw, r, np.cross(r, fw)
    def proj(self, pts):
        pts = np.atleast_2d(np.asarray(pts, float)) - self.p
        z = np.maximum(pts @ self.fw, 1.0)
        return np.stack([CX + FOCAL * (pts @ self.r) / z, CY - FOCAL * (pts @ self.u) / z], 1), z
    def pt(self, p):
        q, z = self.proj(p); return q[0][0], q[0][1], FOCAL / z[0]

# ---------------------------------------------------------------- wire drawing
def draw_edges(layer, cam, edges, color, thick=3, alpha=1.0, mirror=False, off=(0, 0, 0)):
    if not len(edges) or alpha <= 0.01: return
    a = np.array([e[0] for e in edges], float) + off; b = np.array([e[1] for e in edges], float) + off
    if mirror: a = a * [1, -1, 1]; b = b * [1, -1, 1]
    pa, za = cam.proj(a); pb, zb = cam.proj(b)
    col = tuple(int(c * alpha) for c in color)
    for (x0, y0), (x1, y1), z0, z1 in zip(pa, pb, za, zb):
        if z0 < 20 or z1 < 20: continue
        if max(x0, x1) < -300 or min(x0, x1) > W + 300: continue
        t = max(1, int(round(thick * 1700 / ((z0 + z1) / 2))))
        cv2.line(layer, (int(x0 * 4), int(y0 * 4)), (int(x1 * 4), int(y1 * 4)), col, t, cv2.LINE_AA, 2)

def poly(pts, closed=False):
    E = list(zip(pts[:-1], pts[1:]))
    if closed: E.append((pts[-1], pts[0]))
    return E

def box_edges(x0, x1, y0, y1, z0, z1):
    c = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    return [(c[i], c[j]) for i in range(8) for j in range(i + 1, 8) if sum(a != b for a, b in zip(c[i], c[j])) == 1]

def ring(cx, y, cz, r, n=16):
    return poly([(cx + r * math.cos(a), y, cz + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)])

def yacht():
    E = []
    for z in (-70, 70):
        hull = [(-330, 120, z), (-300, 20, z * 0.9), (240, 20, z * 0.7), (400, 130, 0)]
        E += poly(hull); E.append(((-330, 120, z), (400, 130, 0)))
        for x in (-200, -80, 40, 160): E.append(((x, 22, z * 0.85), (x, 122, z)))
        E += poly([(-250, 122, z * .8), (-250, 205, z * .7), (110, 205, z * .7), (190, 124, z * .8)])
        E += poly([(-180, 205, z * .6), (-180, 270, z * .5), (20, 270, z * .5), (70, 205, z * .6)])
        for x in (-200, -120, -40, 40): E.append(((x, 150, z * .75), (x + 50, 150, z * .75)))
    for p in ((-330, 120), (-300, 20), (240, 20)): E.append(((p[0], p[1], -70 if p[1] > 50 else -63), (p[0], p[1], 70 if p[1] > 50 else 63)))
    for p in ((-250, 205), (110, 205), (-180, 270), (20, 270)): E.append(((p[0], p[1], -45), (p[0], p[1], 45)))
    E += [((-80, 270, 0), (-80, 380, 0)), ((-120, 350, 0), (-40, 350, 0)), ((-80, 380, 0), (-130, 330, 0))]
    return E
YACHT = yacht()

def bank(cx):
    E = box_edges(cx - 175, cx + 175, 0, 36, -90, 90)
    for i in range(4):
        x = cx - 135 + i * 90
        E += box_edges(x - 16, x + 16, 36, 300, -70, -38) + box_edges(x - 16, x + 16, 36, 300, 38, 70)
    E += box_edges(cx - 185, cx + 185, 300, 336, -95, 95)
    for z in (-95, 95): E += poly([(cx - 185, 336, z), (cx, 430, z), (cx + 185, 336, z)])
    E.append(((cx, 430, -95), (cx, 430, 95)))
    return E

def slabs(cx, n, w=170, d=110, h=20, gap=5):
    E = []
    for i in range(int(n)):
        y = i * (h + gap); E += box_edges(cx - w / 2, cx + w / 2, y, y + h, -d / 2, d / 2)
    return E
def slab_top(n, h=20, gap=5): return int(n) * (h + gap)

def hourglass(cx):
    E = ring(cx, 0, 0, 80) + ring(cx, 300, 0, 80) + ring(cx, 150, 0, 10, 8)
    for a in np.linspace(0, 2 * math.pi, 9)[:-1]:
        c, s_ = math.cos(a), math.sin(a)
        E += [((cx + 80 * c, 0, 80 * s_), (cx + 10 * c, 150, 10 * s_)), ((cx + 10 * c, 150, 10 * s_), (cx + 80 * c, 300, 80 * s_))]
    for a in (0.6, 2.2, 3.8, 5.4): E.append(((cx + 95 * math.cos(a), -8, 95 * math.sin(a)), (cx + 95 * math.cos(a), 308, 95 * math.sin(a))))
    return E

def floor_grid(layer, cam):
    x0 = int(cam.p[0] // 250) * 250
    E = [((x, 0, -1800), (x, 0, 1400)) for x in range(x0 - 3000, x0 + 3001, 250)]
    E += [((x0 - 3000, 0, z), (x0 + 3000, 0, z)) for z in range(-1800, 1401, 250)]
    draw_edges(layer, cam, E, TEAL, 1, 0.07)

# ---------------------------------------------------------------- characters
POSE = {
    #            armL(sh,el)  armR(sh,el)   lean  mouth
    "idle":   dict(al=(-12, 8), ar=(12, -8), lean=0, mouth=0.6),
    "point":  dict(al=(-10, 8), ar=(105, 20), lean=4, mouth=0.8),
    "pointL": dict(al=(-105, -20), ar=(10, -8), lean=-4, mouth=0.8),
    "cheer":  dict(al=(-150, -25), ar=(150, 25), lean=0, mouth=1.0),
    "hat":    dict(al=(-12, 8), ar=(150, 105), lean=3, mouth=0.9),
    "hold":   dict(al=(-55, -70), ar=(55, 70), lean=2, mouth=0.5),
    "sad":    dict(al=(-6, 4), ar=(6, -4), lean=7, mouth=-1.0),
    "shrug":  dict(al=(-75, -95), ar=(75, 95), lean=0, mouth=-0.3),
    "worry":  dict(al=(-150, -150), ar=(150, 150), lean=-3, mouth=-0.9),
    "think":  dict(al=(-10, 8), ar=(140, 150), lean=3, mouth=0.1),
    "walkoff": dict(al=(-20, 10), ar=(20, -10), lean=6, mouth=0.4),
    "wave":   dict(al=(-12, 8), ar=(160, 30), lean=0, mouth=1.0),
}
def blend(p, q, u):
    o = {}
    for k in p:
        if isinstance(p[k], tuple): o[k] = tuple(a * (1 - u) + b * u for a, b in zip(p[k], q[k]))
        else: o[k] = p[k] * (1 - u) + q[k] * u
    return o

LOOKS = {
    "vault": dict(body=TEAL, limb=DTEAL, head=MINT, scale=1.0, hat="top"),
    "sam":   dict(body=(235, 232, 228), limb=GREY, head=(205, 222, 245), scale=0.96, hat="cap"),
    "heir":  dict(body=(150, 226, 255), limb=(60, 150, 200), head=MINT, scale=0.78, hat="bow"),
}

def draw_char(canvas, cam, who, x, f, track, alpha=1.0, lift=0.0, hat_off=0.0, shake=0.0, z=60):
    """track: list of (frame, pose). Pose eases over 7 frames. x may be a (frame,x) list for walking."""
    walking = 0.0; facing = 1
    if isinstance(x, list):
        xs = x; xv = xs[0][1]
        if f < xs[0][0]: return None
        for (f0, x0), (f1, x1) in zip(xs[:-1], xs[1:]):
            if f >= f1: xv = x1
            elif f >= f0:
                u = (f - f0) / (f1 - f0); xv = x0 + (x1 - x0) * u; walking = 1.0 if x1 != x0 else 0; facing = 1 if x1 > x0 else -1
        x = xv
    cur = track[0]; prev = track[0]
    for a, b in zip(track[:-1], track[1:]):
        if f >= b[0]: prev, cur = a, b
    p = blend(POSE[prev[1]], POSE[cur[1]], ease((f - cur[0]) / 7)) if cur is not prev else POSE[cur[1]]
    L = LOOKS[who]; sx, sy, sc = cam.pt([x, 0, z])
    s = sc * L["scale"] * (1 + 0.07 * max(0, 1 - (f - cur[0]) / 5) * (cur is not track[0]))
    if sx < -250 or sx > W + 250: return
    ov = canvas if alpha >= 0.99 else canvas.copy()
    bob = math.sin(f / 7 + x) * 4 + (abs(math.sin(f * 0.55)) * 14 if walking else 0)
    sy = sy - (lift + bob) * s
    sx = sx + shake
    def P(wx, wy): return (int(round((sx + wx * s) * 4)), int(round((sy - wy * s) * 4)))
    lean = math.radians(p["lean"]) * facing if walking else math.radians(p["lean"])
    hipy, shy = 175, 300
    def tors(wx, wy):  # apply lean around hips
        dy = wy - hipy; return (wx + dy * math.sin(lean), hipy + dy * math.cos(lean))
    th = max(2, int(30 * s))
    def limb(o, ang1, ang2, l1, l2, col, hand=True, foot=False):
        a1 = math.radians(ang1); a2 = math.radians(ang1 + ang2)
        j = (o[0] + l1 * math.sin(a1), o[1] - l1 * math.cos(a1)); e = (j[0] + l2 * math.sin(a2), j[1] - l2 * math.cos(a2))
        cv2.line(ov, P(*o), P(*j), col, th, cv2.LINE_AA, 2); cv2.line(ov, P(*j), P(*e), col, th, cv2.LINE_AA, 2)
        cv2.circle(ov, P(*j), int(th * 2), col, -1, cv2.LINE_AA, 2)
        if hand: cv2.circle(ov, P(*e), int(th * 2.6), L["head"], -1, cv2.LINE_AA, 2)
        if foot: cv2.ellipse(ov, P(e[0] + 12 * facing, e[1] - 4), (int(26 * s * 4), int(13 * s * 4)), 0, 0, 360, col, -1, cv2.LINE_AA, 2)
        return e
    # shadow
    cv2.ellipse(ov, P(0, -6 + (lift + bob)), (int(95 * s * 4), int(16 * s * 4)), 0, 0, 360, (26, 24, 22), -1, cv2.LINE_AA, 2)
    sw = math.sin(f * 0.55) * 34 * walking
    idle = math.sin(f / 11 + x) * 3
    # legs
    limb((-28, hipy), -sw - 2, sw * 0.4 * (sw > 0), 88, 88, L["limb"], hand=False, foot=True)
    limb((28, hipy), sw + 2, -sw * 0.4 * (sw < 0), 88, 88, L["limb"], hand=False, foot=True)
    # back arm
    sl, sr = tors(-58, shy - 8), tors(58, shy - 8)
    al = (p["al"][0] + sw * 0.8 + idle, p["al"][1]); ar = (p["ar"][0] - sw * 0.8 - idle, p["ar"][1])
    # torso
    b0, b1 = tors(0, hipy + 10), tors(0, shy - 10)
    cv2.line(ov, P(*b0), P(*b1), L["body"], int(118 * s), cv2.LINE_AA, 2)
    cv2.circle(ov, P(*b0), int(59 * s * 4), L["body"], -1, cv2.LINE_AA, 2); cv2.circle(ov, P(*b1), int(59 * s * 4), L["body"], -1, cv2.LINE_AA, 2)
    if who == "vault":   # bow tie
        c = tors(0, shy + 6)
        for d in (-1, 1): cv2.fillPoly(ov, [np.array([P(c[0], c[1]), P(c[0] + d * 30, c[1] + 16), P(c[0] + d * 30, c[1] - 16)])], WHITE, cv2.LINE_AA, 2)
    hl = limb(sl, al[0], al[1], 78, 78, L["limb"]); hr = limb(sr, ar[0], ar[1], 78, 78, L["limb"])
    # head
    hc = tors(0, shy + 82); R = 66
    cv2.circle(ov, P(*hc), int(R * s * 4), L["head"], -1, cv2.LINE_AA, 2)
    blink = (f + int(x)) % 97 < 4
    look = 9 * facing if walking else 6 * math.sin(f / 23 + x)
    for d in (-1, 1):
        ex, ey = hc[0] + d * 24 + look * 0.6, hc[1] + 8
        if blink: cv2.line(ov, P(ex - 9, ey), P(ex + 9, ey), DARK, max(1, int(5 * s)), cv2.LINE_AA, 2)
        else:
            cv2.circle(ov, P(ex, ey), int(13 * s * 4), (255, 255, 255), -1, cv2.LINE_AA, 2)
            cv2.circle(ov, P(ex + look * 0.4, ey - 1), int(6.5 * s * 4), DARK, -1, cv2.LINE_AA, 2)
        if p["mouth"] < -0.5:  # worried brows
            cv2.line(ov, P(ex - 13, ey + 20 + 6 * d), P(ex + 13, ey + 20 - 6 * d), DARK, max(1, int(5 * s)), cv2.LINE_AA, 2)
    m = p["mouth"]; mw = 22
    pts = [P(hc[0] + look * 0.5 + t * mw, hc[1] - 26 - m * 11 * (1 - t * t) + (5 if m < 0 else 0)) for t in np.linspace(-1, 1, 9)]
    cv2.polylines(ov, [np.array(pts)], False, DARK, max(2, int(6 * s)), cv2.LINE_AA, 2)
    # hat
    if L["hat"] == "top":
        hy = hc[1] + R - 10 + hat_off; hx = hc[0]
        if cur[1] == "hat": hy += 26 * ease((f - cur[0]) / 7); hx += 12
        cv2.fillPoly(ov, [np.array([P(hx - 42, hy), P(hx - 46, hy + 78), P(hx + 46, hy + 78), P(hx + 42, hy)])], WHITE, cv2.LINE_AA, 2)
        cv2.fillPoly(ov, [np.array([P(hx - 43, hy + 8), P(hx - 44, hy + 26), P(hx + 44, hy + 26), P(hx + 43, hy + 8)])], TEAL, cv2.LINE_AA, 2)
        cv2.line(ov, P(hx - 74, hy), P(hx + 74, hy), WHITE, max(2, int(13 * s)), cv2.LINE_AA, 2)
    elif L["hat"] == "cap":
        hy = hc[1] + 22
        cv2.ellipse(ov, P(hc[0], hy), (int(R * s * 4), int((R - 4) * s * 4)), 0, 180, 360, CORAL, -1, cv2.LINE_AA, 2)
        cv2.line(ov, P(hc[0] + 20, hy + 2), P(hc[0] + 96, hy - 4), CORAL, max(2, int(14 * s)), cv2.LINE_AA, 2)
    elif L["hat"] == "bow":
        c = (hc[0] + 30, hc[1] + R - 8)
        for d in (-1, 1): cv2.fillPoly(ov, [np.array([P(*c), P(c[0] + d * 30, c[1] + 18), P(c[0] + d * 30, c[1] - 18)])], CORAL, cv2.LINE_AA, 2)
    if ov is not canvas: cv2.addWeighted(ov, alpha, canvas, 1 - alpha, 0, dst=canvas)
    return dict(hl=(sx + hl[0] * s, sy - hl[1] * s), hr=(sx + hr[0] * s, sy - hr[1] * s), head=(sx + hc[0] * s, sy - (hc[1] + R + 90) * s), s=s, x=x)

# ---------------------------------------------------------------- small props (screen space)
def coin(layer, x, y, r, f, color, k=0):
    sq = abs(math.cos(f * 0.35 + k))
    cv2.ellipse(layer, (int(x), int(y)), (max(3, int(r * (0.25 + 0.75 * sq))), int(r)), 0, 0, 360, color, max(3, int(r / 5)), cv2.LINE_AA)

def arc_pt(a, b, u, lift):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - lift * math.sin(math.pi * u))

def stream(layer, cam, a3, b3, f, t0, t1, n, color, kind="coin", lift=260, dur=24):
    """n items flying from world point a3 to b3 between frames t0..t1."""
    for k in range(n):
        s0 = t0 + (t1 - t0 - dur) * k / max(1, n - 1); u = (f - s0) / dur
        log("coin" if kind == "coin" else "paper", s0 + dur, "%s%d" % (color, k), gain=0.45, pan=0.5 * (k / max(1, n - 1)) - 0.25, pitch=1.0 + 0.06 * ((k * 7) % 5 - 2))
        if 0 <= u <= 1:
            ax, ay, sa = cam.pt(a3); bx, by, sb = cam.pt(b3)
            x, y = arc_pt((ax, ay), (bx, by), ease(u), lift * sa)
            if kind == "coin": coin(layer, x, y, 30 * sa, f, color, k)
            else:
                w, h = 58 * sa, 30 * sa; ang = f * 9 + k * 40
                box = cv2.boxPoints(((x, y), (w, h), ang)).astype(np.int32)
                cv2.polylines(layer, [box], True, color, max(2, int(5 * sa)), cv2.LINE_AA)

def lock_icon(canvas, x, y, s, color):
    x, y = int(x), int(y); w = int(54 * s); h = int(44 * s)
    cv2.ellipse(canvas, (x, y - h // 2), (int(w * 0.33), int(h * 0.55)), 0, 180, 360, color, max(3, int(8 * s)), cv2.LINE_AA)
    cv2.rectangle(canvas, (x - w // 2, y - h // 2), (x + w // 2, y + h // 2), color, -1, cv2.LINE_AA)
    cv2.circle(canvas, (x, y), max(2, int(7 * s)), NAVY, -1, cv2.LINE_AA)

# ---------------------------------------------------------------- background
def make_bg():
    y = np.arange(H, dtype=np.float32)[:, None]; x = np.arange(W, dtype=np.float32)[None, :]
    g = np.ones((H, W, 3), np.float32) * np.array(NAVY, np.float32)
    hz = np.exp(-((y - 1130) / 330) ** 2) * 0.5
    g = g * (1 + hz[..., None]) + hz[..., None] * np.array([6, 16, 26], np.float32)
    g *= (1 - 0.3 * (((x - 540) / 780) ** 2 + ((y - 960) / 1350) ** 2))[..., None]
    return np.clip(g, 0, 255).astype(np.uint8)
BG = make_bg()

# ---------------------------------------------------------------- UI
STEPS = []        # frame at which each step lights
STEP_NAMES = []   # label under each node
STEP_SHOW = []    # frame at which each label appears
STEP_FROM = [0]   # frame at which the stepper fades in
def stepper(canvas, f):
    if not STEPS or f < STEP_FROM[0]: return
    a = lin(f, STEP_FROM[0], STEP_FROM[0] + 8)
    lit = sum(1 for s in STEPS if f >= s)
    xs = [300, 540, 780]; y = 175
    ov = canvas.copy()
    for i in range(2): cv2.line(ov, (xs[i] + 46, y), (xs[i + 1] - 46, y), TEAL if lit > i + 1 else (95, 95, 95), 5, cv2.LINE_AA)
    for i, x in enumerate(xs):
        on = lit > i; pop = 1 + (0.4 * max(0, 1 - (f - STEPS[i]) / 8) if on else 0)
        r = int(36 * pop)
        if on: cv2.circle(ov, (x, y), r, TEAL, -1, cv2.LINE_AA)
        else: cv2.circle(ov, (x, y), r, (135, 135, 135), 4, cv2.LINE_AA)
        paste(ov, text_sprite(str(i + 1), 46, 900, NAVY if on else (185, 185, 185)), x, y - 1, scale=pop)
        shown = f >= STEP_SHOW[i]
        if shown: paste(ov, text_sprite(STEP_NAMES[i], 40, 800, TEAL if on else (185, 185, 185)), x, y + 68)
    cv2.addWeighted(ov, a, canvas, 1 - a, 0, dst=canvas)

CORAL_W = set()   # caption words drawn coral (cost, tax)
TEAL_W = set()    # caption words drawn teal (the mechanism, key figures)
def caption(canvas, f):
    cur = None
    for w in ALLW:
        if fr(w["start"]) <= f: cur = w
    if cur is None or f > fr(cur["end"]) + 10: return
    key = clean(cur["text"]); txt = cur["text"].strip(",.:?!")
    col = CORAL if key in CORAL_W else TEAL if key in TEAL_W else WHITE
    size = 96
    while True:
        s = text_sprite(txt, size, 800, col, stroke=4, stroke_col=(0, 0, 0))
        if s.shape[1] <= 760 or size <= 60: break
        size -= 6
    paste(canvas, s, 540, 1510, alpha=0.55 if f - fr(cur["start"]) < 1 else 1.0)


def configure(stations, seq, steps=(), step_names=(), step_show=(), step_from=0, coral=(), teal=()):
    """stations: {name: world_x}; seq: [(name, first_frame)]; the stepper and caption colours are optional."""
    ST.clear(); ST.update(stations); SEQ[:] = list(seq)
    STEPS[:] = list(steps); STEP_NAMES[:] = list(step_names); STEP_SHOW[:] = list(step_show) or list(steps); STEP_FROM[0] = step_from
    CORAL_W.clear(); CORAL_W.update(coral); TEAL_W.clear(); TEAL_W.update(teal)
    for i, st in enumerate(STEPS): log("step", st, "s%d" % i)
    for k in range(1, len(SEQ)): log("whoosh", SEQ[k][1] - 2, "w%d" % k, gain=1.0 if SEQ[k][2] == "whip" else 0.38, pitch=1.0 if SEQ[k][2] == "whip" else 0.7)
def snd(kind, at, key="", **kw): log(kind, at, key, **kw)

OUT_FPS = 60
def main(render, chords=None):
    """test T1 T2 ..  -> test.jpg | events -> events.json | part A B out.mp4 -> ticks [A,B) at 60 fps, no sound"""
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    if mode == "test":
        fs = [float(a) for a in sys.argv[2:]]
        cv2.imwrite("test.jpg", np.hstack([cv2.resize(render(f), (540, 960), interpolation=cv2.INTER_AREA) for f in fs])); print("ok", fs, "of", N)
    elif mode == "events":
        for f in range(0, N, 2): render(float(f))
        E = []
        for e in LOG.values():
            if e["kind"] == "count":
                n = max(2, int(e["dur"] / 2))
                for i in range(n): E.append(dict(kind="tick", f=e["f"] + 2 * i, gain=0.4, pan=0.0, pitch=1.0 + 0.6 * i / (n - 1)))
                E.append(dict(kind="ding", f=e["f"] + e["dur"], gain=0.7, pan=0.0))
            else: E.append(dict(e))
        for e in E: e["t"] = round(e["f"] / FPS, 4)
        E = sorted([e for e in E if 0 <= e["t"] < N / FPS], key=lambda e: e["t"])
        st = [dict(name=(chords[i] if chords else "ABCDEFGH"[i % 8]), t=round(max(0, s[1]) / FPS, 4)) for i, s in enumerate(SEQ)]
        json.dump(dict(duration=N / FPS, events=E, stations=st), open("events.json", "w"), indent=0); print("events", len(E))
    elif mode == "part":
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; tmp = out + ".tmp.mp4"; m = OUT_FPS // FPS
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(OUT_FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for i in range(a * m, b * m): p.stdin.write(render(i / m).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.rename(tmp, out); print("done", out)
