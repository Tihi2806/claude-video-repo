"""The Harvest v2 (tax-loss harvesting): fifth film, and the first made under the CEO's note of 1.12.2026 ("too alike; same manner, own animations").
Same style, characters, voice, stepper, receipt and outro as The Swap; its own hook, first frame and station animations
(falling chart, gain stack, balance, year line, rolling wheel, 30-day timeline, salary sliver). Camera and timings are The Swap's.
Run from the film folder (cues.json there): python3 scene.py test 30 200 | events | part A B out.mp4  (normally through $KIT/build.sh)"""
import os, sys; sys.path.insert(0, os.environ.get("KIT", os.path.dirname(os.path.abspath(__file__))))
from engine import *

NAMES = "A C D E F G H I J K L M N O P Q".split()
X = {n: i * 1400 for i, n in enumerate(NAMES)}
X["K"] = X["J"] + 260
configure(
    stations=X,
    seq=[("A", 0, "cut"), ("C", CS("s4"), "whip"), ("D", CS("s5"), "glide"), ("E", CS("s6"), "whip"), ("F", CS("s7"), "glide"),
         ("G", CS("s8"), "glide"), ("H", CS("s9"), "glide"), ("I", CS("s10"), "glide"), ("J", CS("s11"), "whip", dict(z=2250, ty=400)),
         ("K", CS("s12"), "glide", dict(z=1750, ty=330)), ("L", CS("s13"), "glide"), ("M", CS("s15"), "whip"), ("N", CS("s16"), "glide"),
         ("O", CS("s17"), "whip"), ("P", CS("s19"), "glide"), ("Q", CS("s20"), "whip")],
    steps=[WF("s7", "one"), WF("s8", "two"), WF("s11", "three")], step_names=["HARVEST", "OFFSET", "REPEAT"], step_from=CS("s6"),
    coral={"tax", "taxable", "catch", "panic", "loser", "count", "worst"},
    teal={"vault", "harvesting", "harvest", "offset", "cancels", "repeat", "shield", "zero", "forward", "fresh", "vanish", "similar", "delayed", "purpose"})
CHORDS = list("ABCDCDBAEEBFFGAH")

# ---------------------------------------------------------------- wire models
def chart(cx, up=True, w=300, h=260, y0=40, z=100, d=26, prog=1.0):
    """a stock chart on a board with two legs: frame, axes, a zigzag line ending in an arrow (up = winner, down = loser)"""
    x0, x1, yt = cx - w / 2, cx + w / 2, y0 + h
    E = []
    for zz in (z, z - d): E += poly([(x0, y0, zz), (x0, yt, zz), (x1, yt, zz), (x1, y0, zz)], True)
    for xx in (x0, x1):
        for yy in (y0, yt): E.append(((xx, yy, z), (xx, yy, z - d)))
    E += [((x0 + 40, y0, z - d / 2), (x0 + 10, 0, z - d / 2 + 40)), ((x1 - 40, y0, z - d / 2), (x1 - 10, 0, z - d / 2 + 40))]
    ax, ay = x0 + 26, y0 + 24
    E += [((ax, ay, z), (ax, yt - 20, z)), ((ax, ay, z), (x1 - 20, ay, z))]
    Q = [(0.04, 0.1), (0.24, 0.36), (0.4, 0.26), (0.6, 0.58), (0.74, 0.48), (0.92, 0.86)]
    if not up: Q = [(u, 0.96 - v) for u, v in Q]
    gx0, gx1, gy0, gy1 = ax + 12, x1 - 30, ay + 12, yt - 34
    pts = [(gx0 + (gx1 - gx0) * u, gy0 + (gy1 - gy0) * v, z) for u, v in Q]
    if prog < 1:   # the line is still being drawn
        seg = [math.dist(a, b) for a, b in zip(pts[:-1], pts[1:])]; left = sum(seg) * max(0.0, prog)
        for (a, b), s in zip(zip(pts[:-1], pts[1:]), seg):
            if left <= 0: break
            t = min(1.0, left / s); E.append((a, tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))); left -= s
        return E
    E += poly(pts)
    (ax_, ay_, _), (bx_, by_, _) = pts[-2], pts[-1]; ang = math.atan2(by_ - ay_, bx_ - ax_)
    for s in (2.6, -2.6): E.append(((bx_, by_, z), (bx_ + 32 * math.cos(ang + s), by_ + 32 * math.sin(ang + s), z)))
    return E

def balance(cx, ang, bh=400, arm=230, z=60, drop=150, pr=85):
    """a balance scale; ang in degrees, positive = left side down. Returns (edges, [(x, y) of the left pan, of the right pan])"""
    a = math.radians(ang); E = box_edges(cx - 80, cx + 80, 0, 22, z - 55, z + 55) + [((cx, 22, z), (cx, bh, z))]
    E += poly([(cx - 16, bh - 6, z), (cx, bh + 26, z), (cx + 16, bh - 6, z)], True)
    ends = [(cx - arm * math.cos(a), bh - arm * math.sin(a)), (cx + arm * math.cos(a), bh + arm * math.sin(a))]
    E += [((ends[0][0], ends[0][1] + k, z), (ends[1][0], ends[1][1] + k, z)) for k in (0, 12)]
    pans = []
    for ex, ey in ends:
        py = ey - drop; E += ring(ex, py, z, pr, 14)
        for t in (0.5, 2.6, 4.7): E.append(((ex, ey, z), (ex + pr * math.cos(t), py, z + pr * math.sin(t))))
        pans.append((ex, py))
    return E, pans

def fund(cx, w=220, h=200, d=200):
    """the replacement fund: a box with three small bars on its face (a basket of stocks)"""
    E = box_edges(cx - w / 2, cx + w / 2, 0, h, -d / 2, d / 2); z = d / 2
    for bxx, bh in ((-62, 0.38), (0, 0.7), (62, 0.52)):
        top = 26 + (h - 60) * bh
        E += poly([(cx + bxx - 22, 26, z), (cx + bxx - 22, top, z), (cx + bxx + 22, top, z), (cx + bxx + 22, 26, z)])
    return E

def shares(cx, w=280, h=230, y0=50, z=100):
    """a small stack of share certificates on a stand (from The Hold)"""
    E = []
    for i in range(3):
        a, b, yy, zz = cx - w / 2 + 22 * i, cx + w / 2 + 22 * i, y0 + 14 * i, z - 34 * i
        E += poly([(a, yy, zz), (a, yy + h, zz), (b, yy + h, zz), (b, yy, zz)], True)
    E += poly([(cx - w / 2 + 20, y0 + 20, z), (cx - w / 2 + 20, y0 + h - 20, z), (cx + w / 2 - 20, y0 + h - 20, z), (cx + w / 2 - 20, y0 + 20, z)], True)
    for i, ww in enumerate((150, 190, 190)): E.append(((cx - ww / 2, y0 + h - 56 - i * 36, z), (cx + ww / 2, y0 + h - 56 - i * 36, z)))
    E += poly([(cx + 70 + 26 * math.cos(a), y0 + 62 + 26 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 13)])
    E += [((cx - 90, y0, z), (cx - 120, 0, z + 40)), ((cx + 90, y0, z), (cx + 120, 0, z + 40)), ((cx, y0 + 28, z - 68), (cx, 0, z - 150))]
    return E

def shield(cx, w=400, h=580, y0=24, z=0, d=40):
    """a shield standing on its point, with a check mark"""
    cy = y0 + h / 2
    def outline(s):
        hw, top, mid, bot = w / 2 * s, cy + h / 2 * s, cy + h * 0.05 * s, cy - h / 2 * s
        pts = [(-hw, top), (hw, top), (hw, mid)]
        for t in np.linspace(0, 1, 9)[1:]: pts.append((hw * math.cos(t * math.pi / 2), mid - (mid - bot) * math.sin(t * math.pi / 2)))
        for t in np.linspace(1, 0, 9)[1:]: pts.append((-hw * math.cos(t * math.pi / 2), mid - (mid - bot) * math.sin(t * math.pi / 2)))
        return pts + [(-hw, top)]
    E = []
    for zz in (z, z - d): E += poly([(cx + x, y, zz) for x, y in outline(1.0)])
    E += poly([(cx + x, y, z) for x, y in outline(0.78)])
    E += [((cx - w / 2, y0 + h, z), (cx - w / 2, y0 + h, z - d)), ((cx + w / 2, y0 + h, z), (cx + w / 2, y0 + h, z - d)), ((cx, y0, z), (cx, y0, z - d))]
    E += poly([(cx - 80, cy + 20, z), (cx - 20, cy - 50, z), (cx + 95, cy + 95, z)])
    return E

def grow(E, u):
    u = max(0.001, min(1.0, u)); return [((a[0], a[1] * u, a[2]), (b[0], b[1] * u, b[2])) for a, b in E]

_cards = {}
def card(lines, color, pad=22):
    """outlined card: lines = [(text, size, weight, colour)]"""
    k = (tuple(lines), color)
    if k not in _cards:
        sp = [text_sprite(t, s, w, c) for t, s, w, c in lines]
        w = max(x.shape[1] for x in sp) + 2 * pad; h = sum(x.shape[0] - 8 for x in sp) + 2 * pad
        im = np.zeros((h, w, 4), np.uint8); cv2.rectangle(im, (4, 4), (w - 5, h - 5), (*NAVY, 235), -1); cv2.rectangle(im, (4, 4), (w - 5, h - 5), (*color, 255), 6)
        y = pad
        for x in sp:
            x0 = (w - x.shape[1]) // 2; reg = im[y - 4:y - 4 + x.shape[0], x0:x0 + x.shape[1]]; a = x[..., 3:4] / 255.0
            reg[..., :3] = (x[..., :3] * a + reg[..., :3] * (1 - a)).astype(np.uint8); reg[..., 3] = np.maximum(reg[..., 3], x[..., 3]); y += x.shape[0] - 8
        _cards[k] = im
    return _cards[k]

def bar(canvas, cx, cy, w, h, u, color, over=0.0):
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    cv2.rectangle(canvas, (x0, y0), (x0 + w, y0 + h), (120, 120, 120), 3, cv2.LINE_AA)
    if u > 0: cv2.rectangle(canvas, (x0 + 4, y0 + 4), (x0 + 4 + int((w - 8) * min(1, u)), y0 + h - 4), color, -1)
    if over > 0: cv2.rectangle(canvas, (x0 + w + 6, y0), (x0 + w + 6 + int(70 * over), y0 + h), CORAL, -1)

def big(canvas, txt, cx, cy, f, at, color=TEAL, size=104, until=None):
    if f < at: return
    a = 1.0 if until is None else 1 - lin(f, until, until + 8)
    paste(canvas, text_sprite(txt, size, 900, color, stroke=6, glow=7), cx, cy, scale=out_back((f - at) / 7), alpha=a)

def inx(x, txt, size, wght=800, lo=60, hi=1020):
    """screen x for a text tied to a world point, kept inside the safe zone (x 60 to 1020)"""
    w = font(size, wght).getlength(txt) + 12; return min(max(x, lo + w / 2), hi - w / 2)

def sinx(x, txt, size, lo=60, hi=1020):
    """the same for a stamp (weight 900 text plus its plate)"""
    w = font(size, 900).getlength(txt) + 70; return min(max(x, lo + w / 2), hi - w / 2)

# ---------------------------------------------------------------- the scene
def render(f):
    cam = Cam(f)
    canvas = BG.copy()
    L = np.zeros((H, W, 3), np.uint8)
    floor_grid(L, cam)
    px = cam.p[0]
    near = lambda n, r=1300: abs(px - X[n]) < r
    P = lambda p: cam.pt(p)[:2]
    wire = lambda E, col, th=3, a=1.0, off=(0, 0, 0): (draw_edges(L, cam, E, col, th, 0.2 * a, mirror=True, off=off), draw_edges(L, cam, E, col, th, a, off=off))
    post = []

    # ===== A: hook. A losing stock falling from the first frame, sold on purpose; Mr. Vault is already there
    def _blk():
        x0 = X["A"]; cxh = x0 - 170
        wire(chart(cxh, False, w=380, h=440, y0=40, z=60, prog=0.12 + 0.88 * lin(f, 0, 34)), WHITE)
        fon = WF("s1", "on")
        def a_ui():
            x, y = P([cxh, 640, 0]); x = inx(x, "-$50,000", 104, 900); a = 1 - lin(f, CS("s3") - 8, CS("s3"))
            paste(canvas, text_sprite("A LOSING STOCK", 40, 800, WHITE, stroke=3), x, y - 88, alpha=a)
            paste(canvas, text_sprite("-" + money(roll(0, 50_000, f, 0, 36, "a")), 104, 900, CORAL, stroke=6, glow=7), x, y, alpha=a)
            sx, sy = P([cxh, 250, 100]); stamp(canvas, "SOLD", sx, sy, f, WF("s1", "sell"), color=WHITE, size=66, angle=-8, until=CS("s3") - 6)
            stamp(canvas, "DEC 31", 540, 420, f, WF("s1", "december"), color=TEAL, size=86, angle=-5, until=WF("s1", "stocks"))
            stamp(canvas, "ON PURPOSE", 540, 420, f, fon, color=TEAL, size=86, angle=-5, until=CS("s2") + 2)
            label(canvas, "PANIC?", 540, 420, f, WF("s2", "panic"), size=76, color=CORAL, until=WF("s2", "called") - 2)
            stamp(canvas, "TAX-LOSS HARVESTING", 540, 420, f, WF("s2", "tax"), color=TEAL, size=60, angle=4, until=CS("s4") - 6)
            st = draw_char(canvas, cam, "vault", x0 + 330, f, [(0, "think"), (fon, "cheer"), (CS("s2") + 4, "idle"), (CS("s3"), "hat"), (CE("s3") - 4, "idle")])
            if st: label(canvas, "MR. VAULT", min(st["head"][0], 850), st["head"][1] - 20, f, WF("s3", "mister"), size=56, color=TEAL)
        post.append(a_ui)

    if near("A"): _blk()
    # ===== C: Sam sells his winning stock; the gain stacks up beside him
    def _blk():
        x0 = X["C"]; fs, f5 = WF("s4", "sells"), WF("s4", "fifty")
        wire(chart(x0 - 230, True, prog=lin(f, CS("s4") - 6, CS("s4") + 10)), WHITE, a=0.95)
        n = min(5, int((f - f5) // 5) + 1) if f >= f5 else 0
        for i in range(5): snd("coin", f5 + 5 * i, "c%d" % i, gain=0.5, pitch=1.0 + 0.06 * i)
        if n: wire(slabs(x0 + 60, n, w=190, d=120, h=34, gap=8), TEAL, off=(0, 0, 80))
        def c_ui():
            st = draw_char(canvas, cam, "sam", x0 + 330, f, [(0, "idle"), (fs, "pointL"), (f5 + 22, "cheer")])
            if st: label(canvas, "SAM", min(st["head"][0], 940), st["head"][1] - 10, f, WF("s4", "sam"), size=54)
            x, y = P([x0 - 230, 350, 100]); label(canvas, "WINNER", inx(x, "WINNER", 48), y, f, WF("s4", "winning"), size=48)
            x, y = P([x0 - 230, 130, 100]); stamp(canvas, "SOLD", sinx(x, "SOLD", 64), y, f, fs, color=WHITE, size=64, angle=-7)
            x, y = P([x0 + 60, 640, 0]); x = inx(x, "+$50,000", 96, 900, 80, 1000)
            big(canvas, "+" + money(roll(0, 50_000, f, f5, 30, "c")), x, y, f, f5, TEAL, 96)
            label(canvas, "GAIN", x, y - 84, f, f5 + 2, size=42)
        post.append(c_ui)

    if near("C"): _blk()
    # ===== D: the tax office takes one slab in five
    def _blk():
        x0 = X["D"]; ft, f10 = WF("s5", "take"), WF("s5", "ten")
        wire(bank(x0 + 310), CORAL, a=0.95)
        sx_ = x0 - 110; u = ease((f - ft) / 18)
        wire(slabs(sx_, 5 if f < ft else 4, w=190, d=120, h=34, gap=8), TEAL, off=(0, 0, 80))
        if ft <= f < ft + 18:
            snd("slide", ft, "d", gain=0.6); snd("coin", ft + 18, "d", gain=0.6)
            ax, ay = sx_ + (x0 + 250 - sx_) * u, 168 + 40 * u + 220 * math.sin(math.pi * u)
            wire(box_edges(ax - 95, ax + 95, ay, ay + 34, 20, 140), CORAL)
        def d_ui():
            draw_char(canvas, cam, "sam", x0 - 330, f, [(0, "hold"), (ft, "worry"), (f10 + 16, "sad")])
            x, y = P([x0 + 310, 500, 0]); label(canvas, "TAX OFFICE", min(x, 800), y, f, WF("s5", "tax"), size=54, color=CORAL)
            big(canvas, "-" + money(roll(0, 10_000, f, f10, 28, "d")), 470, 470, f, f10, CORAL, 100)
            label(canvas, "AT THE 20% RATE", 470, 560, f, f10 + 12, size=40)
            sx, sy = P([x0 - 330, 560, 60]); stamp(canvas, "TAXED", max(sx, 250), sy + 40, f, f10 + 22, color=CORAL, size=70)
        post.append(d_ui)

    if near("D"): _blk()
    # ===== E: Mr. Vault sells a winner too, but never alone: a loser rises beside it
    def _blk():
        x0 = X["E"]; fs, fwn, fnv = WF("s6", "sells"), WF("s6", "winner"), WF("s6", "never")
        wire(chart(x0 - 20, True, w=260, h=280), TEAL)
        if f >= fnv - 2: snd("rise", fnv, "e", gain=0.5, dur=0.45); wire(grow(chart(x0 + 320, False, w=260, h=280), ease((f - fnv + 2) / 12)), WHITE)
        def e_ui():
            draw_char(canvas, cam, "vault", x0 - 380, f, [(0, "idle"), (fs, "point"), (fnv, "shrug")])
            x, y = P([x0 - 20, 150, 100]); stamp(canvas, "SOLD", x, y, f, fs, color=TEAL, size=60, angle=-7)
            x, y = P([x0 - 20, 372, 100]); label(canvas, "WINNER", inx(x, "WINNER", 44), y, f, fwn, size=44, color=TEAL)
            x, y = P([x0 + 320, 372, 100]); label(canvas, "LOSER", inx(x, "LOSER", 44), y, f, fnv + 10, size=44)
            stamp(canvas, "NEVER ALONE", 540, 430, f, fnv, color=TEAL, size=84, angle=-5)
        post.append(e_ui)

    if near("E"): _blk()
    # ===== F: step 1, harvest. The loser is sold; the money flies over into a similar fund
    def _blk():
        x0 = X["F"]; fm, fls, fby = WF("s7", "sells"), WF("s7", "loser"), WF("s7", "buys")
        wire(chart(x0 - 330, False, w=260, h=280), WHITE, a=0.95)
        wire(fund(x0 + 330), TEAL if f >= fby else WHITE, a=0.95)
        stream(L, cam, [x0 - 330, 250, 100], [x0 + 330, 215, 0], f, fls + 4, fby + 32, 12, TEAL, "bill", lift=380, dur=26)
        def f_ui():
            draw_char(canvas, cam, "vault", x0 - 90, f, [(0, "think"), (fm, "pointL"), (fby, "point")], z=-60)
            x, y = P([x0 - 330, 372, 100]); label(canvas, "LOSER", inx(x, "LOSER", 44), y, f, CS("s7") + 4, size=44, until=fls - 2)
            label(canvas, "AT A LOSS", inx(x, "AT A LOSS", 44), y, f, fls + 6, size=44, color=CORAL)
            x, y = P([x0 - 330, 150, 100]); stamp(canvas, "SOLD", sinx(x, "SOLD", 60), y, f, fls, color=CORAL, size=60, angle=-7)
            x, y = P([x0 + 330, 330, 0]); label(canvas, "SIMILAR FUND", inx(x, "SIMILAR FUND", 44), y - 30, f, fby, size=44)
            label(canvas, "NOT THE SAME STOCK", inx(x, "NOT THE SAME STOCK", 34, 700), y + 24, f, fby + 8, size=34, wght=700, glow=0)
        post.append(f_ui)

    if near("F"): _blk()
    # ===== G: step 2, offset. A balance: the $50,000 loss lands opposite the gain and the beam levels
    def _blk():
        x0 = X["G"]; f50, fcn = WF("s8", "fifty"), WF("s8", "cancels")
        land = f50 + 8; ang = 14 * (1 - out_back((f - land) / 16)) if f >= land else 14
        E, pans = balance(x0 + 190, ang, arm=220); wire(E, WHITE)
        (lx, ly), (rx, ry) = pans
        wire(box_edges(lx - 50, lx + 50, ly, ly + 80, 20, 100), TEAL)
        if f >= f50:
            snd("fall", f50, "g", gain=0.6); snd("coin", land, "g", gain=0.6)
            dy = 320 * (1 - ease((f - f50) / 8)); wire(box_edges(rx - 50, rx + 50, ry + dy, ry + 80 + dy, 20, 100), WHITE)
        def g_ui():
            x, y = P([lx, ly + 215, 60]); label(canvas, "+$50,000", inx(x, "+$50,000", 50), y, f, CS("s8") + 4, size=50, color=TEAL)
            x, y = P([rx, ry + 215, 60]); label(canvas, "-$50,000", inx(x, "-$50,000", 50), y, f, land, size=50)
            stamp(canvas, "CANCELS OUT", 540, 430, f, fcn, color=TEAL, size=84, angle=-5)
            draw_char(canvas, cam, "vault", x0 - 300, f, [(0, "think"), (fcn, "point")])
        post.append(g_ui)

    if near("G"): _blk()
    # ===== H: the balance is level; his taxable gain counts down to zero
    def _blk():
        x0 = X["H"]; f1, fz = WF("s9", "taxable"), WF("s9", "zero")
        E, pans = balance(x0 + 190, 1.5 * math.sin(f / 9), arm=220); wire(E, WHITE)
        (lx, ly), (rx, ry) = pans
        wire(box_edges(lx - 50, lx + 50, ly, ly + 80, 20, 100), TEAL); wire(box_edges(rx - 50, rx + 50, ry, ry + 80, 20, 100), WHITE)
        def h_ui():
            d = roll(50_000, 0, f, f1, max(20, fz - f1 - 4), "h")
            big(canvas, money(d), 540, 440, f, CS("s9") - 2, TEAL, 110)
            bar(canvas, 540, 540, 640, 30, d / 50_000, TEAL)
            label(canvas, "TAXABLE GAIN", 540, 606, f, WF("s9", "gain"), size=40, wght=700)
            for (px_, py_), t, c in (((lx, ly), "+$50,000", TEAL), ((rx, ry), "-$50,000", WHITE)):
                x, y = P([px_, py_ + 215, 60]); paste(canvas, text_sprite(t, 50, 800, c, stroke=5, glow=5), inx(x, t, 50), y)
            x, y = P([x0 + 190, 140, 60]); stamp(canvas, "TAX: $0", sinx(x, "TAX: $0", 62), y, f, fz, color=TEAL, size=62, angle=-6)
            draw_char(canvas, cam, "vault", x0 - 250, f, [(0, "point"), (fz, "cheer")])
        post.append(h_ui)

    if near("H"): _blk()
    # ===== I: the new fund starts lower, so the tax bill hops over the year line into "later"
    def _blk():
        x0 = X["I"]; fst, flw, ftx, fd = WF("s10", "starts"), WF("s10", "lower"), WF("s10", "tax"), WF("s10", "pushed")
        wire(fund(x0 - 400), TEAL, a=0.6); gx = x0 + 290
        draw_edges(L, cam, [((gx, 4, -220 + i * 60), (gx, 4, -190 + i * 60)) for i in range(7)], WHITE, 3, 0.8)
        def i_ui():
            x, y = P([x0 - 400, 270, 0]); label(canvas, "STARTS LOWER", inx(x, "STARTS LOWER", 34), y, f, flw, size=34)
            x, y = P([x0 + 120, 0, 60]); label(canvas, "THIS YEAR", x, y + 60, f, CS("s10") + 6, size=40)
            x, y = P([x0 + 480, 0, 60]); label(canvas, "LATER", inx(x, "LATER", 40), y + 60, f, fd + 8, size=40, color=TEAL)
            u = ease((f - fd) / 14); x, y = P([x0 + 170 + 280 * u, 250 + 170 * math.sin(math.pi * u), 160]); x = min(x, 830)
            if f >= fd: snd("slide", fd, "i", gain=0.6)
            if f >= fst - 6: paste(canvas, card((("TAX ON THE GAIN", 40, 800, CORAL), ("$10,000", 64, 900, CORAL)), CORAL), x, y, scale=out_back((f - fst + 6) / 7), angle=-4 + 8 * u)
            stamp(canvas, "DELAYED", 540, 430, f, fd, color=TEAL, size=92, angle=-5)
            label(canvas, "UNTIL HE SELLS THE FUND", 540, 545, f, fd + 10, size=44)
            draw_char(canvas, cam, "vault", x0 - 110, f, [(0, "idle"), (ftx, "point"), (fd, "wave")], z=-40)
        post.append(i_ui)

    if near("I"): _blk()
    # ===== J + K: step 3, repeat. Dip -> loss -> shield; then the unused loss rolls forward through the years
    def _blk():
        x0 = X["J"]; fh, fb, ft = WF("s11", "dip"), WF("s11", "loss"), WF("s11", "shield")
        bx = (x0 - 560, x0 - 60, x0 + 500)
        wire(grow(chart(bx[0], False, w=280, h=250), ease((f - fh + 4) / 10)), TEAL)
        if f >= fb - 2: snd("rise", fb, "jb", gain=0.5, dur=0.45); wire(grow(shares(bx[1], w=280, h=300), ease((f - fb + 2) / 14)), TEAL)
        if f >= ft - 2: snd("rise", ft, "jt", gain=0.6, dur=0.55); wire(grow(shield(bx[2]), ease((f - ft + 2) / 16)), TEAL)
        stream(L, cam, [bx[0], 300, 0], [bx[1], 440, 0], f, fb - 10, fb + 14, 4, TEAL, "bill", lift=200, dur=16)
        stream(L, cam, [bx[1], 440, 0], [bx[2], 700, 0], f, ft - 10, ft + 16, 4, TEAL, "bill", lift=200, dur=18)
        k0, k1, kend = CS("s12") - 8, WF("s12", "roll"), CE("s12") - 4
        yx = (x0 - 300, x0 + 130, x0 + 560); uu = ease(lin(f, k1, kend)); wx = yx[0] + (yx[2] - yx[0]) * uu; R = 100
        if f >= k0:
            snd("slide", k1, "k", gain=0.6); r = R * out_back((f - k0) / 7); rot = -(wx - yx[0]) / R
            Ew = poly([(wx + r * math.cos(t), r + r * math.sin(t), 230) for t in np.linspace(0, 2 * math.pi, 25)])
            Ew += [((wx, r, 230), (wx + r * math.cos(rot + k * math.pi / 3), r + r * math.sin(rot + k * math.pi / 3), 230)) for k in range(6)]
            wire(Ew, TEAL)
        def j_ui():
            for i, (nm, at, hh) in enumerate((("DIP", fh, 340), ("LOSS", fb + 8, 440), ("SHIELD", ft + 10, 680))):
                x, y = P([bx[i], hh, 0]); label(canvas, nm, inx(x, nm, 46), y, f, at, size=46, until=CS("s12") - 2 if i == 0 else None)
            if f >= k0:
                x, y = P([wx, 2 * R + 70, 230]); paste(canvas, card((("UNUSED LOSS", 44, 900, TEAL),), TEAL), x, y, scale=out_back((f - k0) / 7), angle=-4)
                for i, (yr, at) in enumerate((("2026", CS("s12") + 2), ("2027", (k1 + kend) // 2 - 2), ("2028", kend - 5))):
                    lx, ly = P([yx[i], 0, 230]); label(canvas, yr, inx(lx, yr, 40), ly + 66, f, at, size=40, color=TEAL)
            draw_char(canvas, cam, "vault", x0 + 880, f, [(0, "idle"), (ft, "pointL"), (WF("s12", "forward"), "cheer")], z=200)
        post.append(j_ui)

    if near("J", 1700): _blk()
    # ===== L: held for life, the heirs get a fresh starting price
    def _blk():
        x0 = X["L"]; fd, fhr, fv, fvan = WF("s13", "life"), WF("s13", "heirs"), WF("s13", "fresh"), WF("s14", "vanish")
        draw_edges(L, cam, hourglass(x0 - 470), WHITE, 3, 0.9, off=(0, 0, -160))
        tw = x0 + 60; top = 560; wire(chart(tw, True, w=300, h=520, y0=40, z=100), TEAL)
        basis = 60 + (top - 60) * ease((f - fv) / 18); gx = tw + 175
        if top - basis > 4:
            E = [((gx, basis, 100), (gx, top, 100))] + [((gx - 16, yv, 100), (gx + 16, yv, 100)) for yv in (basis, top)]
            E += [((gx - 16, yv, 100), (gx + 16, yv + 18, 100)) for yv in np.arange(basis + 10, top - 18, 26)]
            draw_edges(L, cam, E, CORAL, 4, 1.0)
        draw_edges(L, cam, [((tw - 150, basis, 100), (gx + 20, basis, 100))], WHITE, 4, 1.0)
        def l_ui():
            x, y = P([gx + 30, (basis + top) / 2, 100])
            if top - basis > 60: label(canvas, "DELAYED GAIN", inx(x + 120, "DELAYED GAIN", 42), y, f, CS("s13") + 4, size=42, color=CORAL, until=fhr - 4)
            gone = lin(f, fd + 4, fd + 26)
            if f >= fd + 4: snd("shimmer", fd + 4, "l", gain=0.7)
            draw_char(canvas, cam, "vault", x0 - 250, f, [(0, "idle"), (fd - 6, "hat"), (fd + 8, "wave")], alpha=1 - gone, lift=260 * ease(gone))
            draw_char(canvas, cam, "heir", [(fhr - 6, x0 + 800), (fhr + 14, x0 + 420)], f, [(0, "idle"), (fv, "pointL"), (fvan, "cheer")])
            x, y = P([x0 + 420, 470, 60]); label(canvas, "HEIRS", min(x, 900), y, f, fhr + 10, size=50)
            label(canvas, "FRESH STARTING PRICE", 540, 430, f, fv, size=54, color=TEAL)
            stamp(canvas, "GAIN: $0", 540, 560, f, fvan, color=TEAL, size=84, angle=-5)
        post.append(l_ui)

    if near("L"): _blk()
    # ===== M: the catch. A timeline: the sale in the middle, 30 days each side; a rebuy on day 12 lands inside it
    def _blk():
        x0 = X["M"]; fc, fm, f30, fw = WF("s15", "catch"), WF("s15", "buy"), WF("s15", "thirty"), WF("s15", "loss")
        wire(chart(x0 + 300, False, w=300, h=300), WHITE, a=0.5)
        def m_ui():
            stamp(canvas, "THE CATCH", 540, 420, f, fc, color=CORAL, size=92, angle=-5)
            t0, yl = fm - 6, 640
            if f >= t0:
                ov = canvas.copy(); hot = lin(f, f30, f30 + 6)
                if hot > 0: cv2.rectangle(ov, (240, yl - 28), (840, yl + 28), tuple(int(c * 0.5 * hot) for c in CORAL), -1)
                cv2.rectangle(ov, (240, yl - 28), (840, yl + 28), CORAL, 4, cv2.LINE_AA)
                cv2.line(ov, (120, yl), (960, yl), WHITE, 4, cv2.LINE_AA); cv2.circle(ov, (540, yl), 13, WHITE, -1, cv2.LINE_AA)
                a = lin(f, t0, t0 + 6); cv2.addWeighted(ov, a, canvas, 1 - a, 0, dst=canvas)
            label(canvas, "SALE", 540, 712, f, t0 + 4, size=36)
            label(canvas, "-30 DAYS", 240, 712, f, f30, size=34, color=CORAL); label(canvas, "+30 DAYS", 840, 712, f, f30 + 3, size=34, color=CORAL)
            if f >= fm:
                snd("fall", fm, "m0", gain=0.6); my = yl - 170 * (1 - ease((f - fm) / 6)); mx = 660
                cv2.fillPoly(canvas, [np.array([(mx, my - 22), (mx + 18, my), (mx, my + 22), (mx - 18, my)], np.int32)], WHITE, cv2.LINE_AA)
            label(canvas, "BOUGHT BACK · DAY 12", 660, 566, f, fm + 6, size=36)
            if f >= fw: snd("rumble", fw, "m", gain=0.8)
            stamp(canvas, "LOSS DISALLOWED", 540, 1385, f, fw, color=CORAL, size=72, angle=4)
            draw_char(canvas, cam, "vault", x0 - 330, f, [(0, "idle"), (fm, "worry")], shake=6 * math.sin(f * 2.1) * (1 - lin(f, fw, fw + 14)) * (f >= fw))
        post.append(m_ui)

    if near("M"): _blk()
    # ===== N: only a $3,000 sliver of his salary can be offset each year
    def _blk():
        x0 = X["N"]; f3, fof = WF("s16", "three"), WF("s16", "offset")
        bxs, top = x0 + 310, 420
        wire(box_edges(bxs - 110, bxs + 110, 0, top, -100, 100), WHITE, a=0.95)
        u = ease((f - f3) / 20)
        if f >= f3:
            snd("slide", f3, "n", gain=0.6)
            ax, ay, hw, zc, hd = bxs + (x0 - 205 - bxs) * u, top + (300 - top) * u + 150 * math.sin(math.pi * u), 110 - 45 * u, 60 * u, 100 - 45 * u
            wire(box_edges(ax - hw, ax + hw, ay, ay + 22, zc - hd, zc + hd), TEAL)
        else: wire(box_edges(bxs - 110, bxs + 110, top, top + 22, -100, 100), TEAL)
        def n_ui():
            x, y = P([bxs, top + 90, 0]); label(canvas, "HIS SALARY", inx(x, "HIS SALARY", 46), y, f, CS("s16") + 2, size=46)
            st = draw_char(canvas, cam, "vault", x0 - 310, f, [(0, "idle"), (f3, "hold"), (fof, "sad")])
            if st: label(canvas, "PER YEAR", inx(st["head"][0], "PER YEAR", 50), st["head"][1] - 20, f, WF("s16", "year"), size=50)
            stamp(canvas, "MAX $3,000", 420, 470, f, fof, color=CORAL, size=96, angle=-6)
        post.append(n_ui)

    if near("N"): _blk()
    # ===== O: the receipt. Sam sold once, Mr. Vault twice
    def _blk():
        x0 = X["O"]
        rows = [("SAM  ·  SOLD 1×", None, WHITE, WF("s17", "sam")), ("TAX PAID", "$10,000", CORAL, WF("s17", "ten")),
                ("MR. VAULT  ·  SOLD 2×", None, WHITE, WF("s18", "mister")), ("TAX THIS YEAR", "$0", TEAL, WF("s18", "zero"))]
        def o_ui():
            draw_char(canvas, cam, "sam", x0 - 340, f, [(0, "idle"), (WF("s17", "ten"), "sad")], z=150)
            draw_char(canvas, cam, "vault", x0 + 340, f, [(0, "idle"), (WF("s18", "zero"), "cheer")], z=150)
            rh = 100; hh = 70 + rh * len(rows) + 30; w = 820; shown = [r for r in rows if f >= r[3]]
            vis = int(60 + (hh - 60) * (0.18 + 0.82 * len(shown) / len(rows)) * lin(f, CS("s17") - 4, CS("s17") + 8))
            cd = np.zeros((hh, w, 4), np.uint8); cd[..., :3] = (236, 240, 244); cd[..., 3] = 255
            def put(spr, x, y):
                reg = cd[y:y + spr.shape[0], x:x + spr.shape[1]]; a = spr[..., 3:4] / 255.0
                reg[..., :3] = (spr[..., :3] * a + reg[..., :3] * (1 - a)).astype(np.uint8)
            put(text_sprite("RECEIPT", 44, 900, NAVY), 30, 14)
            for i, (name, val, col, at) in enumerate(rows):
                if f < at: continue
                snd("print", at, "o%d" % i, gain=0.8); y = 74 + i * rh
                if i == 2: cv2.line(cd, (30, y - 6), (w - 30, y - 6), (150, 140, 130), 3)
                ink = NAVY if col == WHITE else ((60, 80, 220) if col == CORAL else (10, 110, 160))
                put(text_sprite(name, 54, 800, ink), 30, y + 12)
                if val: v = text_sprite(val, 70, 900, ink); put(v, w - 40 - v.shape[1], y + 4)
            for xx in range(0, w, 40): cv2.fillPoly(cd, [np.array([(xx, vis), (xx + 20, vis - 16), (xx + 40, vis)])], (0, 0, 0, 0))
            cd[vis:] = 0
            paste(canvas, cd, 540, 300 + hh / 2, angle=-1.5)
        post.append(o_ui)

    if near("O"): _blk()
    # ===== P: the honest line. The loss was real; the tax is delayed, not erased
    def _blk():
        x0 = X["P"]; fg, fw = WF("s19", "real"), WF("s19", "delayed")
        draw_edges(L, cam, hourglass(x0 + 230), CORAL, 3, 0.95)
        u = lin(f, CS("s19"), CE("s19") + 20)
        draw_edges(L, cam, ring(x0 + 230, 300 - 110 * u, 0, 70 - 45 * u, 12) + ring(x0 + 230, 4 + 70 * u, 0, 76 - 30 * u, 12), CORAL, 3, 1.0)
        def p_ui():
            x, y = P([x0 + 230, 420, 0]); paste(canvas, card((("TAX BILL", 44, 900, CORAL),), CORAL), min(x, 800), y, angle=5)
            label(canvas, "REAL LOSS", 540, 430, f, fg, size=72)
            stamp(canvas, "DELAYED", 540, 560, f, fw, color=CORAL, size=92, angle=-5)
            draw_char(canvas, cam, "vault", x0 - 320, f, [(0, "idle"), (fg, "shrug"), (fw, "think")])
        post.append(p_ui)

    if near("P"): _blk()
    # ===== Q: outro, the follow button
    def _blk():
        x0 = X["Q"]; fo, click = CS("s20") + 2, WF("s20", "money")
        wire(chart(x0 + 20, True, w=300, h=560, y0=40, z=0), TEAL, th=2, a=0.5, off=(0, 0, -900))
        def q_ui():
            draw_char(canvas, cam, "sam", x0 - 330, f, [(0, "idle"), (click, "cheer")])
            draw_char(canvas, cam, "vault", x0 + 340, f, [(0, "idle"), (fo, "wave")])
            label(canvas, "MORE MONEY MECHANICS", 540, 400, f, fo, size=40, wght=700, glow=0)
            if f >= fo:
                on = f >= click; t = text_sprite("FOLLOWING" if on else "FOLLOW", 70, 900, NAVY)
                bw, bh = t.shape[1] + (190 if on else 110), 130; cx, cy = 540, 520
                sc = out_back((f - fo) / 6) * (1 - 0.08 * max(0, 1 - abs(f - click) / 3)); colb = WHITE if on else TEAL
                btn = np.zeros((bh, bw, 4), np.uint8); cv2.rectangle(btn, (bh // 2, 0), (bw - bh // 2, bh), (*colb, 255), -1)
                for c in (bh // 2, bw - bh // 2): cv2.circle(btn, (c, bh // 2), bh // 2, (*colb, 255), -1, cv2.LINE_AA)
                if on: cv2.polylines(btn, [np.array([(bw - 120, 66), (bw - 98, 90), (bw - 58, 40)])], False, (*DTEAL, 255), 13, cv2.LINE_AA)
                paste(canvas, btn, cx, cy, scale=sc); paste(canvas, t, cx - (38 if on else 0), cy - 2, scale=sc)
                u = ease((f - fo - 2) / max(1, click - fo - 2)); px_, py_ = 900 - 300 * u, 800 - 250 * u
                cur = np.array([(0, 0), (0, 62), (17, 47), (30, 76), (42, 70), (29, 42), (50, 42)], np.float32)
                cv2.fillPoly(canvas, [(cur + (px_, py_)).astype(np.int32)], (255, 255, 255), cv2.LINE_AA)
                cv2.polylines(canvas, [(cur + (px_, py_)).astype(np.int32)], True, DARK, 4, cv2.LINE_AA)
                snd("lock", click, "q"); snd("sparkle", click + 1, "q", gain=0.9)
                if on:
                    for k in range(12):
                        d = (f - click) * 16; ang = k * math.pi / 6
                        if d < 230: coin(canvas, cx + d * 1.6 * math.cos(ang), cy + d * 0.7 * math.sin(ang), 22, f, TEAL, k)
                label(canvas, "Simplified example · not tax advice", 540, 1368, f, fo + 6, size=34, color=(200, 190, 180), wght=600, glow=0)
        post.append(q_ui)

    if near("Q"): _blk()
    # ---- composite: wires + glow, then characters and labels
    glow = cv2.GaussianBlur(L, (0, 0), 11); glow2 = cv2.GaussianBlur(L, (0, 0), 3)
    canvas = cv2.add(canvas, cv2.add(L, cv2.addWeighted(glow, 1.1, glow2, 0.7, 0)))
    for cb in post: cb()
    if cam.speed > 0.05:
        k = int(90 * cam.speed) | 1
        canvas = cv2.blur(canvas, (k, 1))
    stepper(canvas, f)
    caption(canvas, f)
    return canvas


main(render, CHORDS)
