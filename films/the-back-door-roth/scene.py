"""The Back Door (backdoor Roth): third film of format standard v1. A copy of scene_the_swap.py with the topic changed:
wire models, words on labels / stamps / cards / receipt, figures and word keys. Stations, camera, positions and timings are The Swap's.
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
    steps=[WF("s7", "one"), WF("s8", "two"), WF("s11", "three")], step_names=["DEPOSIT", "CONVERT", "REPEAT"], step_from=CS("s6"),
    coral={"tax", "taxed", "catch", "luck", "skipped", "dies", "pre-tax"},
    teal={"vault", "backdoor", "roth", "deposit", "convert", "repeat", "zero", "free", "growth", "heirs", "door", "never"})
CHORDS = list("ABCDCDBAEEBFFGAH")

# ---------------------------------------------------------------- wire models
def circ(cx, cy, z, r, n=20):
    return poly([(cx + r * math.cos(a), cy + r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, n + 1)])

def vault(cx, w=300, h=330, d=200):
    """the retirement account: a safe on two feet, a round door with a spoked wheel, two hinges"""
    E = box_edges(cx - w / 2, cx + w / 2, 30, 30 + h, -d / 2, d / 2); z = d / 2; cy = 30 + h / 2; m = min(w, h)
    for sx in (-1, 1): E += box_edges(cx + sx * (w / 2 - 50) - 22, cx + sx * (w / 2 - 50) + 22, 0, 30, -d / 2 + 20, d / 2 - 20)
    E += circ(cx, cy, z, m * 0.36) + circ(cx, cy, z, m * 0.12, 12)
    for a in np.linspace(0, 2 * math.pi, 7)[:-1]:
        E.append(((cx + m * 0.12 * math.cos(a), cy + m * 0.12 * math.sin(a), z), (cx + m * 0.27 * math.cos(a), cy + m * 0.27 * math.sin(a), z)))
    for yy in (cy - h * 0.3, cy + h * 0.3): E += poly([(cx - w / 2, yy - 16, z), (cx - w / 2 + 26, yy - 16, z), (cx - w / 2 + 26, yy + 16, z), (cx - w / 2, yy + 16, z)])
    return E

def account(cx, w=300, h=250, d=160):
    """an ordinary investment account: a plain box with a bar chart on its front"""
    E = box_edges(cx - w / 2, cx + w / 2, 0, h, -d / 2, d / 2); z = d / 2
    for i, bh in enumerate((60, 100, 140, 185)):
        x = cx - w / 2 + 38 + i * 60
        E += poly([(x, 28, z), (x, 28 + bh, z), (x + 40, 28 + bh, z), (x + 40, 28, z)])
    E.append(((cx - w / 2 + 22, 28, z), (cx + w / 2 - 22, 28, z)))
    return E

def stack(cx, n):
    return slabs(cx, n, w=220, d=160, h=34, gap=10)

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

    # ===== A: hook. A retirement account, the gains rolling from the first frame, tax $0
    def _blk():
        x0 = X["A"]; wire(vault(x0 - 40, w=340, h=440), TEAL)
        fw = WF("s2", "called") - 4
        def a_ui():
            x, y = P([x0 - 40, 640, 0]); a = 1 - lin(f, CS("s3") - 8, CS("s3"))
            paste(canvas, text_sprite("RETIREMENT GAINS", 40, 800, WHITE, stroke=3), x, y - 88, alpha=a)
            paste(canvas, text_sprite(money(roll(0, 1_000_000, f, 0, 36, "a")), 104, 900, TEAL, stroke=6, glow=7), x, y, alpha=a)
            sx, sy = P([x0 - 40, 250, 100]); stamp(canvas, "UNTAXED", sx, sy, f, WF("s1", "earners"), color=WHITE, size=66, angle=-8, until=CS("s3") - 6)
            stamp(canvas, "TAX: $0", 540, 420, f, WF("s1", "tax"), color=TEAL, size=86, angle=-5, until=CS("s2") + 2)
            label(canvas, "LUCK?", 540, 420, f, WF("s2", "luck"), size=76, color=CORAL, until=WF("s2", "called") - 2)
            stamp(canvas, "BACKDOOR ROTH", 540, 420, f, WF("s2", "backdoor"), color=TEAL, size=72, angle=4, until=CS("s4") - 6)
            st = draw_char(canvas, cam, "vault", [(fw, x0 + 900), (fw + 22, x0 + 340)], f, [(0, "idle"), (CS("s3"), "hat"), (CE("s3") - 4, "idle")])
            if st: label(canvas, "MR. VAULT", min(st["head"][0], 850), st["head"][1] - 20, f, WF("s3", "mister"), size=56, color=TEAL)
        post.append(a_ui)

    if near("A"): _blk()
    # ===== C: Sam invests in a normal account
    def _blk():
        x0 = X["C"]; fs, f3 = WF("s4", "invests"), WF("s4", "one")
        wire(account(x0 + 220), WHITE, a=0.95)
        stream(L, cam, [x0 + 220, 220, 100], [x0 - 250, 330, 60], f, f3, f3 + 40, 8, TEAL, "coin", lift=240)
        def c_ui():
            st = draw_char(canvas, cam, "sam", x0 - 290, f, [(0, "idle"), (fs, "point"), (f3 + 22, "cheer")])
            if st: label(canvas, "SAM", st["head"][0], st["head"][1] - 10, f, WF("s4", "sam"), size=54)
            x, y = P([x0 + 220, 330, 100]); label(canvas, "NORMAL ACCOUNT", inx(x, "NORMAL ACCOUNT", 48), y, f, WF("s4", "account"), size=48)
            x, y = P([x0 + 220, 110, 100]); stamp(canvas, "TAXABLE", x, y, f, fs, color=WHITE, size=64, angle=-7)
            x, y = P([x0 - 40, 640, 0]); x = inx(x, "+$100,000", 96, 900, 80, 1000)
            big(canvas, "+" + money(roll(0, 100_000, f, f3, 30, "c")), x, y, f, f3, TEAL, 96)
            label(canvas, "GAIN", x, y - 84, f, f3 + 2, size=42)
        post.append(c_ui)

    if near("C"): _blk()
    # ===== D: the tax office takes its share
    def _blk():
        x0 = X["D"]; ft, f6 = WF("s5", "take"), WF("s5", "twenty")
        wire(bank(x0 + 310), CORAL, a=0.95)
        stream(L, cam, [x0 - 290, 300, 60], [x0 + 230, 250, 100], f, ft, f6 + 30, 8, CORAL, "coin", lift=260)
        def d_ui():
            draw_char(canvas, cam, "sam", x0 - 310, f, [(0, "hold"), (ft, "worry"), (f6 + 16, "sad")])
            x, y = P([x0 + 310, 500, 0]); label(canvas, "TAX OFFICE", min(x, 800), y, f, WF("s5", "tax"), size=54, color=CORAL)
            big(canvas, "-" + money(roll(0, 20_000, f, f6, 28, "d")), 470, 470, f, f6, CORAL, 100)
            label(canvas, "UP TO 20% FEDERAL", 470, 560, f, f6 + 12, size=40)
            sx, sy = P([x0 - 310, 560, 60]); stamp(canvas, "TAXED", max(sx, 250), sy + 40, f, f6 + 22, color=CORAL, size=70)
        post.append(d_ui)

    if near("D"): _blk()
    # ===== E: Mr. Vault invests too, and never uses the front door
    def _blk():
        x0 = X["E"]; fs, fnv = WF("s6", "invests"), WF("s6", "never")
        wire(vault(x0 + 270, w=280, h=310), TEAL)
        if f >= fs + 6: draw_edges(L, cam, slabs(x0 - 20, 6, w=120, d=80, h=14, gap=6), TEAL, 3, lin(f, fs + 6, fs + 14), off=(0, 0, 140))
        def e_ui():
            draw_char(canvas, cam, "vault", x0 - 340, f, [(0, "idle"), (fs, "point"), (fnv, "shrug")])
            x, y = P([x0 + 270, 190, 100]); stamp(canvas, "ROTH", x, y, f, fs, color=TEAL, size=64, angle=-7)
            x, y = P([x0 - 20, 6 * 20 + 60, 140]); label(canvas, "HIS CASH", x, y - 44, f, fs + 12, size=44)
            if f >= fnv: snd("lock", fnv, "e"); lock_icon(canvas, x, y + 4, 1.5 * out_back((f - fnv) / 7), WHITE)
            stamp(canvas, "EARNS TOO MUCH", 540, 430, f, fnv, color=TEAL, size=84, angle=-5)
        post.append(e_ui)

    if near("E"): _blk()
    # ===== F: step 1, deposit. After-tax money goes into a traditional account, not a Roth
    def _blk():
        x0 = X["F"]; fm, fmid, fnot = WF("s7", "puts"), WF("s7", "traditional"), WF("s7", "not")
        wire(box_edges(x0 + 10, x0 + 230, 0, 200, -100, 100), WHITE, a=0.95)
        stream(L, cam, [x0 - 560, 280, 60], [x0 + 120, 215, 0], f, fm, fmid + 26, 12, TEAL, "bill", lift=280, dur=26)
        def f_ui():
            x, y = P([x0 + 120, 330, 0]); label(canvas, "TRADITIONAL IRA", inx(x, "TRADITIONAL IRA", 50), y - 30, f, fmid, size=50)
            label(canvas, "AFTER-TAX · NO DEDUCTION", min(max(x, 330), 750), y + 24, f, fmid + 8, size=34, wght=700, glow=0)
            lx, ly = P([x0 + 120, 100, 100])
            if f >= fmid + 12: snd("lock", fmid + 12, "f"); lock_icon(canvas, lx, ly, 1.6 * out_back((f - fmid - 12) / 7), WHITE)
            st = draw_char(canvas, cam, "vault", x0 - 330, f, [(0, "think"), (fmid, "point"), (fnot, "shrug")])
            if st: stamp(canvas, "NOT A ROTH", max(st["head"][0], 280), st["head"][1] - 40, f, fnot, color=CORAL, size=54, angle=5)
        post.append(f_ui)

    if near("F"): _blk()
    # ===== G: step 2, convert. All $7,500 moves into a Roth; converting has no income limit
    def _blk():
        x0 = X["G"]; f45, fnm = WF("s8", "seventy"), WF("s8", "roth")
        wire(vault(x0 + 290, w=280, h=370), TEAL if f >= fnm else WHITE)
        def g_ui():
            d = roll(0, 7500, f, f45, 34, "g")
            big(canvas, money(d), 540, 440, f, f45 - 4, TEAL, 110)
            if f >= f45 - 4: bar(canvas, 540, 540, 640, 30, d / 7500, TEAL)
            label(canvas, "NO INCOME LIMIT ON CONVERTING", 540, 606, f, WF("s8", "no"), size=40, wght=700)
            x, y = P([x0 + 290, 470, 100]); stamp(canvas, "CONVERTED", min(x, 800), y, f, fnm, color=TEAL, size=58, angle=6)
            draw_char(canvas, cam, "vault", x0 - 340, f, [(0, "think"), (fnm, "point")])
        post.append(g_ui)

    if near("G"): _blk()
    # ===== H: $8,600 a year once he turns fifty
    def _blk():
        x0 = X["H"]; f1, fb = WF("s9", "eighty"), WF("s9", "fifty")
        wire(vault(x0 + 290, w=280, h=370), TEAL)
        stream(L, cam, [x0 - 620, 260, 0], [x0 + 290, 230, 100], f, fb - 10, fb + 26, 8, TEAL, "bill", lift=300, dur=24)
        def h_ui():
            d = roll(7500, 8600, f, f1, max(20, fb - f1 - 4), "h")
            big(canvas, money(d), 540, 440, f, CS("s9") - 2, TEAL, 110)
            bar(canvas, 540, 540, 640, 30, d / 8600, TEAL)
            label(canvas, "A YEAR, FROM AGE 50", 540, 606, f, WF("s9", "year"), size=40, wght=700)
            x, y = P([x0 + 290, 470, 100]); stamp(canvas, "AGE 50+", min(x, 810), y, f, fb, color=TEAL, size=62, angle=-6)
            draw_char(canvas, cam, "vault", x0 - 340, f, [(0, "point"), (fb, "cheer")])
        post.append(h_ui)

    if near("H"): _blk()
    # ===== I: the tax on the growth drops to zero
    def _blk():
        x0 = X["I"]; ftx, fd = WF("s10", "tax"), WF("s10", "zero")
        wire(vault(x0 - 380, w=280, h=370), TEAL, a=0.6)
        E = [((x0 - 150 + i * 60, 4, 160), (x0 - 120 + i * 60, 4, 160)) for i in range(14)]; draw_edges(L, cam, E, WHITE, 3, 0.7)
        def i_ui():
            u = ease((f - ftx) / max(1, WF("s10", "growth") - ftx + 6)); x, y = P([x0 - 60 + 390 * u, 250, 160]); x = min(x, 830)
            if f >= ftx - 6: paste(canvas, card((("TAX ON THE GROWTH", 40, 800, CORAL), ("$20,000", 64, 900, CORAL)), CORAL), x, y, scale=out_back((f - ftx + 6) / 7), angle=-4 + 8 * u)
            stamp(canvas, "TAX: $0", 540, 430, f, fd, color=TEAL, size=86, angle=-5)
            label(canvas, "AFTER AGE 59½ AND 5 YEARS", 540, 560, f, fd + 8, size=44)
            draw_char(canvas, cam, "vault", x0 - 130, f, [(0, "idle"), (ftx, "point"), (fd, "wave")], z=-40)
        post.append(i_ui)

    if near("I"): _blk()
    # ===== J + K: step 3, repeat. Year 1 -> 10 -> 30, and every year the gains stay tax free
    def _blk():
        x0 = X["J"]; fh, fb, ft = WF("s11", "one"), WF("s11", "ten"), WF("s11", "thirty")
        bx = (x0 - 560, x0 - 60, x0 + 500)
        wire(grow(stack(bx[0], 6), ease((f - fh + 4) / 10)), TEAL)
        if f >= fb - 2: snd("rise", fb, "jb", gain=0.5, dur=0.45); wire(grow(stack(bx[1], 9), ease((f - fb + 2) / 14)), TEAL)
        if f >= ft - 2: snd("rise", ft, "jt", gain=0.6, dur=0.55); wire(grow(stack(bx[2], 18), ease((f - ft + 2) / 16)), TEAL)
        stream(L, cam, [bx[0], 300, 0], [bx[1], 440, 0], f, fb - 10, fb + 14, 4, TEAL, "bill", lift=200, dur=16)
        stream(L, cam, [bx[1], 440, 0], [bx[2], 800, 0], f, ft - 10, ft + 16, 4, TEAL, "bill", lift=200, dur=18)
        k1, k2 = WF("s12", "gains"), WF("s12", "tax")
        def j_ui():
            for i, (nm, at, hh) in enumerate((("YEAR 1", fh, 330), ("YEAR 10", fb + 8, 460), ("YEAR 30", ft + 10, 840))):
                x, y = P([bx[i], hh, 0]); label(canvas, nm, inx(x, nm, 46), y, f, at, size=46, until=CS("s12") - 2 if i == 0 else None)
            if f >= CS("s12") - 8:
                u1, u2 = ease((f - k1) / 12), ease((f - k2) / 14)
                wx = bx[0] + (bx[1] - bx[0]) * u1 + (bx[2] - bx[1]) * u2; hop = 170 * (math.sin(math.pi * u1) + math.sin(math.pi * u2))
                x, y = P([wx, 70 + hop, 230]); snd("pop", k1, "k1", gain=0.6); snd("pop", k2, "k2", gain=0.6)
                paste(canvas, card((("TAX ON GAINS", 44, 900, CORAL),), CORAL), x, y, scale=out_back((f - CS("s12") + 8) / 7), angle=-6 + 360 * (u1 + u2))
                for i, at in enumerate((CS("s12") + 2, k1 + 12, k2 + 14)):
                    lx, ly = P([bx[i], 30, 230]); label(canvas, "$0", lx, ly + 86, f, at, size=40, color=TEAL, until=(k1, k2, None)[i])
            draw_char(canvas, cam, "vault", x0 + 880, f, [(0, "idle"), (ft, "pointL"), (WF("s12", "free"), "cheer")], z=200)
        post.append(j_ui)

    if near("J", 1700): _blk()
    # ===== L: held until death, the heirs inherit the account tax free
    def _blk():
        x0 = X["L"]; fd, fhr, fv, fvan = WF("s13", "dies"), WF("s13", "heirs"), WF("s13", "tax"), WF("s14", "never")
        draw_edges(L, cam, hourglass(x0 - 470), WHITE, 3, 0.9, off=(0, 0, -160))
        tw = x0 + 60; top = 8 * 70; wire(vault(tw, w=250, h=530), TEAL)
        basis = 60 + (top - 60) * ease((f - fv) / 18); gx = tw + 175
        if top - basis > 4:
            E = [((gx, basis, 100), (gx, top, 100))] + [((gx - 16, yv, 100), (gx + 16, yv, 100)) for yv in (basis, top)]
            E += [((gx - 16, yv, 100), (gx + 16, yv + 18, 100)) for yv in np.arange(basis + 10, top - 18, 26)]
            draw_edges(L, cam, E, CORAL, 4, 1.0)
        draw_edges(L, cam, [((tw - 150, basis, 100), (gx + 20, basis, 100))], WHITE, 4, 1.0)
        def l_ui():
            x, y = P([gx + 30, (basis + top) / 2, 100])
            if top - basis > 60: label(canvas, "THE GROWTH", min(x + 120, 830), y, f, CS("s13") + 4, size=42, color=CORAL, until=fhr - 4)
            gone = lin(f, fd + 4, fd + 26)
            if f >= fd + 4: snd("shimmer", fd + 4, "l", gain=0.7)
            draw_char(canvas, cam, "vault", x0 - 250, f, [(0, "idle"), (fd - 6, "hat"), (fd + 8, "wave")], alpha=1 - gone, lift=260 * ease(gone))
            draw_char(canvas, cam, "heir", [(fhr - 6, x0 + 800), (fhr + 14, x0 + 420)], f, [(0, "idle"), (fv, "pointL"), (fvan, "cheer")])
            x, y = P([x0 + 420, 470, 60]); label(canvas, "HEIRS", min(x, 900), y, f, fhr + 10, size=50)
            label(canvas, "INHERITED TAX FREE", 540, 430, f, fv, size=58, color=TEAL)
            stamp(canvas, "NEVER TAXED", 540, 545, f, fvan, color=TEAL, size=76, angle=-5)
        post.append(l_ui)

    if near("L"): _blk()
    # ===== M: the catch. Old pre-tax IRA money makes part of the conversion taxable
    def _blk():
        x0 = X["M"]; fc, fm, fw = WF("s15", "catch"), WF("s15", "old"), WF("s15", "part")
        wire(box_edges(x0 + 190, x0 + 410, 0, 200, -100, 100), WHITE, a=0.5)
        def m_ui():
            stamp(canvas, "THE CATCH", 540, 420, f, fc, color=CORAL, size=92, angle=-5)
            d = roll(0, 100_000, f, fm, 16, "m"); late = d >= 1
            big(canvas, money(d), 540, 600, f, fm - 4, CORAL if late else WHITE, 100)
            if f >= fm - 4: bar(canvas, 500, 692, 600, 28, d / 100_000, CORAL if late else WHITE, over=lin(f, fm + 12, fm + 18))
            label(canvas, "OLD PRE-TAX IRA MONEY", 540, 756, f, WF("s15", "money") + 6, size=42, color=CORAL)
            if f >= fw: snd("rumble", fw, "m", gain=0.8)
            stamp(canvas, "PARTLY TAXED", 540, 1385, f, fw, color=CORAL, size=78, angle=4)
            draw_char(canvas, cam, "vault", x0 - 330, f, [(0, "idle"), (fm, "worry")], shake=6 * math.sin(f * 2.1) * (1 - lin(f, fw, fw + 14)) * (f >= fw))
        post.append(m_ui)

    if near("M"): _blk()
    # ===== N: any gain before the switch gets taxed
    def _blk():
        x0 = X["N"]; fcs, ftx = WF("s16", "gain"), WF("s16", "taxed")
        wire(box_edges(x0 + 190, x0 + 410, 0, 200, -100, 100), WHITE, a=0.95)
        stream(L, cam, [x0 + 300, 215, 0], [x0 - 250, 330, 60], f, fcs - 4, ftx + 12, 6, TEAL, "bill", lift=260, dur=22)
        def n_ui():
            x, y = P([x0 + 300, 330, 0]); label(canvas, "TRADITIONAL IRA", inx(x, "TRADITIONAL IRA", 46), y - 20, f, CS("s16") + 2, size=46)
            st = draw_char(canvas, cam, "vault", x0 - 310, f, [(0, "idle"), (fcs, "hold"), (ftx, "sad")])
            if st: label(canvas, "EARLY GAIN", max(st["head"][0], 250), st["head"][1] - 20, f, WF("s16", "before"), size=50)
            stamp(canvas, "TAXED", 420, 470, f, ftx, color=CORAL, size=96, angle=-6)
        post.append(n_ui)

    if near("N"): _blk()
    # ===== O: the receipt. Sam in a normal account, Mr. Vault through the back door
    def _blk():
        x0 = X["O"]
        rows = [("SAM · NORMAL ACCOUNT", None, WHITE, WF("s17", "sam")), ("TAX ON GAINS", "$20,000", CORAL, WF("s17", "twenty")),
                ("MR. VAULT · BACK DOOR", None, WHITE, WF("s18", "mister")), ("TAX ON GAINS", "$0", TEAL, WF("s18", "zero"))]
        def o_ui():
            draw_char(canvas, cam, "sam", x0 - 340, f, [(0, "idle"), (WF("s17", "twenty"), "sad")], z=150)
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
    # ===== P: the honest line. The tax isn't skipped; he paid it before the money went in
    def _blk():
        x0 = X["P"]; fg, fw = WF("s19", "skipped"), WF("s19", "before")
        draw_edges(L, cam, hourglass(x0 + 230), CORAL, 3, 0.95)
        u = lin(f, CS("s19"), CE("s19") + 20)
        draw_edges(L, cam, ring(x0 + 230, 300 - 110 * u, 0, 70 - 45 * u, 12) + ring(x0 + 230, 4 + 70 * u, 0, 76 - 30 * u, 12), CORAL, 3, 1.0)
        def p_ui():
            x, y = P([x0 + 230, 420, 0]); paste(canvas, card((("INCOME TAX", 44, 900, CORAL),), CORAL), min(x, 800), y, angle=5)
            label(canvas, "NOT SKIPPED", 540, 430, f, fg, size=72)
            stamp(canvas, "PAID UP FRONT", 540, 560, f, fw, color=CORAL, size=78, angle=-5)
            draw_char(canvas, cam, "vault", x0 - 320, f, [(0, "idle"), (fg, "shrug"), (fw, "think")])
        post.append(p_ui)

    if near("P"): _blk()
    # ===== Q: outro, the follow button
    def _blk():
        x0 = X["Q"]; fo, click = CS("s20") + 2, WF("s20", "money")
        wire(vault(x0 + 20, w=260, h=670), TEAL, th=2, a=0.5, off=(0, 0, -900))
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
    for fn in post: fn()
    if cam.speed > 0.05:
        k = int(90 * cam.speed) | 1
        canvas = cv2.blur(canvas, (k, 1))
    stepper(canvas, f)
    caption(canvas, f)
    return canvas


main(render, CHORDS)
