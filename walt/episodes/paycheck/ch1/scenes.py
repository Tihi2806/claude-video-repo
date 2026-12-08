"""The Anatomy of a Paycheck, chapter 1 "On the table" (16:9, 60 fps, voice D @ 1.0, long-form tempo v4, Walt v1.5 driven by anim15.Actor).
Round, estimated figures on screen and speed 1.0 (pass before the join, 6.12.2026; made from the approved ch1.py by patch_r_ch1.py).
Follows the cold open (title stamp, the owner lifts Walt). Own plot: the owner sets Walt down; Walt unrolls his whole paycheck ($1,232), the
right end of it turns out to be a ghost ($1,033.15 is what he holds) and the unseen owner pencils "where's the rest?"; so the paycheck goes
on the table: pinned to PLATE I, cut to scale into four pieces, each traced to its line (Social Security, Medicare -- a sliver --, federal
income tax, net), the three cuts bracketed as "withheld before payday", and what Fig. 1 leaves out listed as empty boxes.
First use of two identity marks (owner, 3.12.2026): the owner's pencil (scene 1) and the atlas plate (scenes 2-4). The receipt ends the episode, not this chapter.
Figures opened 3.12.2026: BLS USDL-26-1604 ($1,232), SSA cbb.html (6.2%), IRS Topic 751 (1.45%), IRS IR-2026-133 (2027: $16,600, 10% to $12,800, 12% above),
IRS "Depositing and reporting employment taxes" (the employer deposits what it withheld).
usage: python3 ch1.py test T1 T2 ... | full T | chunk I N out.mp4 | events | n | cuts"""
import json, math, os, random, subprocess, sys
import numpy as np
from waltkit.scene import *
from waltkit.marks import T, L, wob, path_of, pin, the_pencil, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS

GROSS = 1232.00; TAX_YR = 0.10 * 12800 + 0.12 * (GROSS * 52 - 16600 - 12800)
FED, SS, MED = round(TAX_YR / 52, 2), round(GROSS * 0.062, 2), round(GROSS * 0.0145, 2); NET = round(GROSS - FED - SS - MED, 2); GAP = round(GROSS - NET, 2)
assert (FED, SS, MED, NET, GAP) == (104.61, 76.38, 17.86, 1033.15, 198.85) and round(TAX_YR, 2) == 5439.68 and GROSS * 52 - 16600 < 52025
assert (round(SS), round(MED), round(FED), round(NET), round(GAP)) == (76, 18, 105, 1033, 199) and 76 + 18 + 105 == 199 and 1232 - 199 == 1033   # what the screen rounds to; the rounded pieces still add up

CUT = [0.0, CS("c5") - 0.35, CS("c7") - 0.3, CS("c11") - 0.3, DUR]            # the desk · the plate (wide) · the plate (close) · the plate (wide)
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
def mixc3(a, b, u): return mixc(a, b, u)

# ================================================================== scene 1: the desk
WX, WY, WS = 380, 885, 0.92                                                    # Walt (feet on the floor line)
BX0, BW, BY, BH = 560, 820, 560, 150                                           # the paycheck as a strip he unrolls to the right
GHF = GAP / GROSS                                                              # the share that never arrives (16.1%), drawn to scale
LAND = 0.45
TPULL = WT("c1", "whole") - 0.15; TAMT = WT("c1", "twelve") - 0.08; TWEEK = WT("c1", "one") - 0.05
TMED = WT("c2", "median"); TFLAP = WT("c2", "worker") - 0.05; TGROSS = WT("c3", "gross") - 0.05
TACT = WT("c4", "actually") - 0.05; TGH = WT("c4", "holding") - 0.1; TDROP = TGH + 0.62; TNET = WT("c4", "one") - 0.05
TP0 = CE("c4") + 0.1; TLOOP0, TLOOP1 = TP0 + 0.35, TP0 + 0.9; TW0, TW1 = TP0 + 1.05, TP0 + 1.75; TSHRUG = TW1 + 0.12
GHX = BX0 + BW * (1 - GHF / 2)                                                 # centre of the ghost end
NOTE, NOTE_XY, NOTE_ROT, NOTE_SZ = "where's the rest?", (1330, 772), -5.0, 112
_r = random.Random(5)
LOOP_PTS = wob([(GHX + 104 * (1 + 0.06 * u) * math.cos(math.radians(205) + u * 1.12 * 2 * math.pi) * math.cos(math.radians(-4)) - 118 * (1 + 0.06 * u) * math.sin(math.radians(205) + u * 1.12 * 2 * math.pi) * math.sin(math.radians(-4)),
                 BY + 104 * (1 + 0.06 * u) * math.cos(math.radians(205) + u * 1.12 * 2 * math.pi) * math.sin(math.radians(-4)) + 118 * (1 + 0.06 * u) * math.sin(math.radians(205) + u * 1.12 * 2 * math.pi) * math.cos(math.radians(-4)))
                for u in [i / 63 for i in range(64)]], 1.6, _r, 9)
LOOP_PTS2 = wob([(x + 1.5, y - 1.2) for x, y in LOOP_PTS], 1.0, _r, 9)
def pencil_part(c, pts, pts2, frac, w=7):
    m = max(2, int(len(pts) * clamp(frac))); c.drawPath(path_of(pts[:m]), S(PENCIL, w, 225)); m2 = max(2, int(len(pts2) * clamp(frac))); c.drawPath(path_of(pts2[:m2]), S(PENCIL, w * 0.45, 125))
def note_tip(frac):
    im = T(NOTE, NOTE_SZ, PENCIL, CAVEAT, 700); w = im.width(); r = math.radians(NOTE_ROT); lx, ly = -w / 2 + w * frac, 14 + 9 * math.sin(frac * 46)
    return (NOTE_XY[0] + lx * math.cos(r) - ly * math.sin(r), NOTE_XY[1] + lx * math.sin(r) + ly * math.cos(r))
def pencil_pos(t):
    """the tip of the owner's pencil on the paper"""
    off = (2120.0, 1210.0)
    if t < TLOOP0: return mix(off, LOOP_PTS[0], E("out", (t - TP0) / (TLOOP0 - TP0)))
    if t < TLOOP1: return LOOP_PTS[min(len(LOOP_PTS) - 1, int(len(LOOP_PTS) * lin(t, TLOOP0, TLOOP1)))]
    if t < TW0: return mix(LOOP_PTS[-1], note_tip(0.0), E("io", (t - TLOOP1) / (TW0 - TLOOP1)))
    if t < TW1: return note_tip(lin(t, TW0, TW1))
    return mix(note_tip(1.0), (note_tip(1.0)[0] + 70, note_tip(1.0)[1] + 46), E("out", (t - TW1) / 0.4))

def strip(c, x0, y0, w, h, ghost=0.0, unroll=1.0):
    """the paycheck: a long bill. ghost 0..1 turns the right GHF of it into a dashed outline (the money that never arrives)"""
    if unroll <= 0: return
    c.save(); c.clipRect(R(x0 - 20, y0 - 30, x0 + w * unroll + 12, y0 + h + 40))
    xs = x0 + w * (1 - GHF)                                                     # where the ghost end begins
    c.drawRect(R(x0 + 8, y0 + 10, (xs if ghost > 0.5 else x0 + w) + 8, y0 + h + 10), F(NAVY, 40))
    c.drawRect(R(x0, y0, x0 + w, y0 + h), F(GREEN)); c.drawRect(R(x0 + 16, y0 + 16, x0 + w - 16, y0 + h - 16), S(DGREEN, 3))
    if ghost > 0:
        c.drawRect(R(xs, y0 - 4, x0 + w + 4, y0 + h + 14), F(CREAM, 255 * ghost)); c.drawRect(R(xs, y0, x0 + w, y0 + h), F(CORAL, 30 * ghost))
    mx = x0 + w * (1 - GHF) / 2; c.drawOval(R(mx - 50, y0 + 22, mx + 50, y0 + h - 22), F(DGREEN)); L(c, "$", mx, y0 + h / 2 - 2, 76, GREEN, LORA, 700)
    if ghost < 1: c.drawRect(R(x0, y0, x0 + w, y0 + h), S(NAVY, 6, 255 * (1 - ghost)))
    if ghost > 0:
        c.drawRect(R(x0, y0, xs, y0 + h), S(NAVY, 6, 255 * ghost)); c.drawRect(R(xs + 10, y0 + 4, x0 + w - 3, y0 + h - 4), S(CORAL, 6, 255 * ghost, dash=(14, 10)))
    c.restore()
    if unroll < 1: xe = x0 + w * unroll; c.drawRRect(RR(xe - 10, y0 - 10, xe + 16, y0 + h + 10, 12), F(GREEN)); c.drawRRect(RR(xe - 10, y0 - 10, xe + 16, y0 + h + 10, 12), S(NAVY, 6))

def s_desk(c, t):
    ground(c)
    un = E("out", (t - TPULL) / 0.55) if t >= TPULL else 0.0; gh = E("io", (t - TGH) / 0.5) if t >= TGH else 0.0
    c.save(); c.translate(BX0, BY); c.rotate(2.2 * dmp(t - TFLAP, 2.3, 0.2)); c.translate(-BX0, -BY); strip(c, BX0, BY - BH / 2, BW, BH, gh, un); c.restore()
    # plates above and below the strip (one at a time)
    dr = E("in", (t - TDROP) / 0.45) if t >= TDROP else 0.0
    if dr < 1: plate(c, "GROSS PAY", 702, 322 + 520 * dr, 44, TEAL, CREAM, stamp(t, TGROSS, 0.18), -3 + 38 * dr, a=1 - dr * 0.4)
    k_old = pop(t, TAMT) * (1 - E("io", (t - (TNET - 0.12)) / 0.12))
    if t < TNET: plate(c, "$1,232", 1122, 322, 84, NAVY, CREAM, k_old, -3)
    else: plate(c, f"≈ ${NET:,.0f}", 1122, 322, 84, NAVY, CREAM, stamp(t, TNET, 0.18), -3)
    plate(c, "ONE WEEK", 1122, 420, 34, CREAM, NAVY, pop(t, TWEEK), -3)
    plate(c, "US MEDIAN · FULL-TIME", 800, 690, 30, WHITE, NAVY, pop(t, TMED), 2)
    # Walt: set down by the owner's hand, then he unrolls the paycheck
    drop = 250 * (1 - E("io", t / LAND)); dg = 1 - lin(t, LAND - 0.14, LAND); ks = 1 / (1 + drop / 260); bw = 300 * WS * FAT(t)
    c.drawOval(R(WX - bw * 0.52 * ks, WY - 13 * ks, WX + bw * 0.52 * ks, WY + 13 * ks), F(NAVY, 40 * ks))
    top = walt15(c, WX, WY - drop, WS, A.params(t, fat=FAT(t), bills=0, dangle=dg, shadow=0.0))
    if t < LAND + 0.75:                                                           # the owner: never seen, only a hand
        P = (WX, top[1] - 52); base = (WX + 50, -520); up = E("in", (t - (LAND + 0.22)) / 0.5) if t >= LAND + 0.22 else 0.0
        arm(c, base, mix(P, base, up), SHADOW, 20, w=96, grip=1 - lin(t, LAND + 0.04, LAND + 0.2), glove=SHADOW, hs=1.7)
    # the owner's pencil
    if t >= TLOOP0: pencil_part(c, LOOP_PTS, LOOP_PTS2, lin(t, TLOOP0, TLOOP1))
    if t >= TW0:
        im = T(NOTE, NOTE_SZ, PENCIL, CAVEAT, 700); w, h = im.width(), im.height(); fr = lin(t, TW0, TW1)
        c.save(); c.translate(*NOTE_XY); c.rotate(NOTE_ROT); c.clipRect(R(-w / 2, -h, -w / 2 + w * fr, h)); pp = skia.Paint(AntiAlias=True); pp.setAlphaf(0.92)
        c.drawImage(im, -w / 2, -h / 2, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), pp); c.restore()
    if t >= TP0: the_pencil(c, pencil_pos(t), 34, 640)

# ================================================================== scenes 2-4: the atlas plate
X0, Y0, X1, Y1 = 70, 62, 1390, 928; PCX, PCY, PROT = (X0 + X1) / 2, (Y0 + Y1) / 2, -0.7
SX0, SW, SY, SH, SGAP = X0 + 110, 1034.0, Y0 + 368, 176, 22
ORDER = [("net", NET, GREEN), ("ss", SS, TEAL), ("med", MED, GOLD), ("fed", FED, CORAL)]
ROWY = {"ss": SY + SH + 66, "med": SY + SH + 138, "fed": SY + SH + 210}; NETY = SY + SH + 66
def P2S(x, y):
    r = math.radians(PROT); dx, dy = x - PCX, y - PCY; return (PCX + dx * math.cos(r) - dy * math.sin(r), PCY + dx * math.sin(r) + dy * math.cos(r))
WBX, WBY, WBS = 1665, 905, 0.74                                                  # Walt beside the plate
# beats
TSHEET = CUT[1]; TSTRIP = WT("c5", "paycheck") - 0.1; TPIN = [WT("c5", "table"), WT("c5", "table") + 0.22]; TFIG = CE("c5") + 0.1
TCUTS = [CS("c6") + 0.04 + 0.3 * i for i in range(3)]; TSEP = WT("c6", "apart") + 0.1; TPINS = [TSEP + 0.66 + 0.17 * i for i in range(3)]
TL = {"ss": CS("c7") + 0.05, "med": CS("c8") + 0.05, "fed": CS("c9") + 0.05, "net": CS("c10") + 0.05}      # leader lines
TA = {"ss": WT("c7", "six"), "med": WT("c8", "five"), "fed": WT("c9", "biggest"), "net": WT("c10", "hold") - 0.3}   # amounts
TTHIN = WT("c8", "thin"); TBUMP = WT("c11", "never") - 0.04; TBR = WT("c11", "employer"); TBL = WT("c11", "holds") + 0.3; TBAMT = WT("c11", "payday") - 0.2
TNOT = WT("c12", "simple"); TITEM = [WT("c12", "state"), WT("c12", "health"), WT("c12", "retirement")]
TDOT = [CS("c13") + 0.05 + 0.33 * i for i in range(4)]; TEND = WT("c14", "one")
def geo(t):
    """slice rectangles on the plate at time t: k -> (x0, x1, top, bot)"""
    g = E("io", (t - TSEP) / 0.5) if t >= TSEP else 0.0; out = {}; x = SX0
    for i, (k, v, col) in enumerate(ORDER):
        w = SW * v / GROSS; lift = 0.0
        if k != "net":
            lift = -18 * g - 9 * dmp(t - TA[k], 2.6, 0.3) - 12 * dmp(t - TBUMP, 2.4, 0.25) - 14 * dmp(t - TDOT[i], 2.6, 0.3)
            if k == "med": lift += 0.0
        x0 = x + i * SGAP * g + (2.5 * dmp(t - TTHIN, 5.0, 0.18) if k == "med" else 0.0); out[k] = (x0, x0 + w, SY + lift, SY + SH + lift); x += w
    return out, g
GEO1 = geo(1e3)[0]                                                              # resting layout, for the pointer targets
def tgt(k): x0, x1, top, bot = GEO1[k]; return P2S((x0 + x1) / 2 + 9, bot + 15)
REST = (1462.0, 452.0)
TIP = Track(REST, "pt")
_G0 = geo(-1e3)[0]
for _i, _k in enumerate(("ss", "med", "fed")):                                   # he draws each cut line himself, top to bottom
    TIP.to(TCUTS[_i] - (0.42 if _i == 0 else 0.07), P2S(_G0[_k][0] + 4, SY - 16), 0.4 if _i == 0 else 0.07, "io", 0.08 if _i == 0 else 0.0); TIP.to(TCUTS[_i], P2S(_G0[_k][0] + 4, SY + SH + 14), 0.24, "io")
TIP.to(TCUTS[2] + 0.27, REST, 0.32, "io", 0.08)
TIP.to(CE("c6") + 0.38, tgt("ss"), 0.5, "io", 0.08).to(CS("c8") - 0.45, tgt("med"), 0.45, "io", 0.1).to(CS("c9") - 0.45, tgt("fed"), 0.45, "io", 0.1)
TIP.to(CS("c10") - 0.5, REST, 0.5, "io", 0.08).to(CS("c11") + 0.0, tgt("med"), 0.5, "io", 0.08).to(WT("c11", "his") - 0.25, REST, 0.5, "io", 0.08).to(CS("c12") + 0.02, P2S(PCX + 392, Y0 + 198), 0.5, "io", 0.08).to(TITEM[0] - 0.9, REST, 0.4, "io", 0.08).to(CS("c14") - 0.1, (1470.0, 846.0), 0.5, "io", 0.06)
LEAN = Track(0.0).to(TTHIN - 0.5, -7.0, 0.45).to(CS("c9") - 0.5, 0.0, 0.45)
def hand_and_stick(t):
    """left wrist (body units) reaching toward the pointer tip, and the stick"""
    tx, ty = TIP(t); tb = ((tx - WBX) / WBS, (ty - WBY) / WBS + LEG1); sh = (-127.0, -190.0); dx, dy = tb[0] - sh[0], tb[1] - sh[1]; n = math.hypot(dx, dy) + 1e-6
    wr = (sh[0] + dx / n * 178, sh[1] + dy / n * 178)
    def stick(c, w_):
        c.drawLine(w_[0], w_[1], tb[0], tb[1], S(NAVY, 16)); c.drawLine(w_[0], w_[1], tb[0], tb[1], S("#8A6A3E", 8)); c.drawCircle(tb[0], tb[1], 10, F(CORAL)); c.drawCircle(tb[0], tb[1], 10, S(NAVY, 4))
    return wr, stick
def numdot(c, x, y, n, k=1.0):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k); c.drawCircle(0, 0, 22, F(PAPER2)); c.drawCircle(0, 0, 22, S(NAVY, 3.5)); L(c, str(n), 0, -1, 30, NAVY, LORA, 600); c.restore()
def wipe(c, txt, x, y, size, font, wght, k, anchor="l", a=1.0, col=NAVY):
    if k <= 0: return
    im = T(txt, size, col, font, wght); w, h = im.width(), im.height(); x0 = x if anchor == "l" else x - w
    c.save(); c.clipRect(R(x0 - 4, y - h, x0 + w * k + 4, y + h)); L(c, txt, x, y, size, col, font, wght, anchor, a=a); c.restore()
def leader(c, pts, k):
    """a polyline drawn up to the fraction k of its length"""
    if k <= 0: return
    tot = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])); left = tot * clamp(k); p = skia.Path(); p.moveTo(*pts[0])
    for a, b in zip(pts, pts[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        if d <= left: p.lineTo(*b); left -= d
        else: u = left / d; p.lineTo(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); break
    c.drawPath(p, S(NAVY, 2.6)); c.drawCircle(pts[0][0], pts[0][1], 6, F(NAVY))
def dotk(t, n): return pop(t, TDOT[n - 1], 0.2) and (1 + 0.45 * dmp(t - TDOT[n - 1], 3.2, 0.3))
ROWS = [("ss", 2, "Social Security", "6.2%", f"≈ ${SS:.0f}"), ("med", 3, "Medicare", "1.45% · drawn to scale", f"≈ ${MED:.0f}"), ("fed", 4, "Federal income tax", "the biggest piece", f"≈ ${FED:.0f}")]
NOT_ITEMS = ["state tax", "health insurance", "retirement plan"]
def plate_sheet(c, t):
    dy = -1050 * (1 - E("out", (t - TSHEET) / 0.5)); rot = PROT + 2.2 * (1 - E("out", (t - TSHEET) / 0.6))
    c.save(); c.translate(PCX, PCY + dy); c.rotate(rot); c.translate(-PCX, -PCY)
    c.drawRect(R(X0 + 12, Y0 + 16, X1 + 12, Y1 + 16), F(NAVY, 36)); c.drawRect(R(X0, Y0, X1, Y1), F(PAPER2)); c.drawRect(R(X0, Y0, X1, Y1), S(NAVY, 4)); c.drawRect(R(X0 + 16, Y0 + 16, X1 - 16, Y1 - 16), S(NAVY, 1.6))
    L(c, "PLATE I", X0 + 54, Y0 + 56, 30, NAVY, LORA, 600, "l"); L(c, "·  WALLET ANATOMY", X0 + 54 + T("PLATE I", 30, NAVY, LORA, 600).width() + 4, Y0 + 57, 21, NAVY, LORA, 600, "l", a=0.65)
    L(c, "The Anatomy of a Paycheck", PCX, Y0 + 120, 62, NAVY, LORA_I, 600)
    L(c, "Fig. 1 — one week of US median full-time pay · single · federal taxes only", PCX, Y0 + 178, 25, NAVY, LORA_I, 500, a=0.8 * lin(t, TFIG, TFIG + 0.4))
    # what Fig. 1 leaves out: empty boxes
    kn = lin(t, TNOT, TNOT + 0.35); x = X0 + 112; y = Y0 + 228
    if kn > 0:
        L(c, "Not in Fig. 1:", x, y, 28, NAVY, LORA_I, 600, "l", a=0.85 * kn); x += T("Not in Fig. 1:", 28, NAVY, LORA_I, 600).width() + 14
        for i, nm in enumerate(NOT_ITEMS):
            w = T(nm, 28, NAVY, LORA_I, 500).width(); t0 = TITEM[i] - 0.42; u = E("io", (t - t0) / 0.45) if t >= t0 else 0.0
            if u > 0:                                                            # a ghost piece leaves the specimen and shrinks into its box
                sx_, sy_ = SX0 + SW + 3 * SGAP + 46, SY + SH / 2 - 9; ex, ey = x + 14, y; gx, gy = sx_ + (ex - sx_) * u, sy_ + (ey - sy_) * u - 90 * 4 * u * (1 - u)
                hw, hh = 28 + (12 - 28) * u, 88 + (17 - 88) * u; ka = min(1.0, u / 0.25)
                c.drawRect(R(gx - hw, gy - hh, gx + hw, gy + hh), F(CORAL, 26 * ka)); c.drawRect(R(gx - hw, gy - hh, gx + hw, gy + hh), S(CORAL, 3.5, 255 * ka, dash=(7, 5)))
                L(c, nm, x + 36, y, 28, NAVY, LORA_I, 500, "l", a=lin(t, TITEM[i], TITEM[i] + 0.25))
            x += 36 + w + 26
    # the specimen
    G, g = geo(t); sx = 760 * (1 - E("out", (t - TSTRIP) / 0.5)) if t < TSTRIP + 0.5 else 0.0
    if t >= TSTRIP:
        c.save(); c.translate(sx, 0)
        if g <= 0:                                                               # whole, then the cut lines
            xa, xb = G["net"][0], G["fed"][1]; c.drawRect(R(xa + 7, SY + 9, xb + 7, SY + SH + 9), F(NAVY, 40)); c.drawRect(R(xa, SY, xb, SY + SH), F(GREEN))
            c.drawRect(R(xa + 16, SY + 16, xb - 16, SY + SH - 16), S(DGREEN, 3)); mx = (G["net"][0] + G["net"][1]) / 2
            c.drawOval(R(mx - 56, SY + 26, mx + 56, SY + SH - 26), F(DGREEN)); L(c, "$", mx, SY + SH / 2 - 2, 84, GREEN, LORA, 700); c.drawRect(R(xa, SY, xb, SY + SH), S(NAVY, 5))
            for i, k in enumerate(("ss", "med", "fed")):
                u = lin(t, TCUTS[i], TCUTS[i] + 0.24)
                if u > 0: c.drawLine(G[k][0], SY - 12, G[k][0], SY - 12 + (SH + 24) * u, S(NAVY, 4, dash=(12, 8)))
        else:
            for k, v, col in ORDER:
                xa, xb, top, bot = G[k]; fill = GREEN if k == "net" else mixc3(GREEN, col, g)
                c.drawRect(R(xa + 7, top + 9, xb + 7, bot + 9), F(NAVY, 40)); c.drawRect(R(xa, top, xb, bot), F(fill)); c.drawRect(R(xa, top, xb, bot), S(NAVY, 5))
                if k == "net":
                    kb = 1 + 0.03 * dmp(t - TA["net"], 2.6, 0.3) + 0.12 * dmp(t - TDOT[0], 2.6, 0.3); c.drawRect(R(xa + 16, top + 16, xb - 16, bot - 16), S(DGREEN, 3)); mx = (xa + xb) / 2
                    c.drawOval(R(mx - 56 * kb, top + 26, mx + 56 * kb, bot - 26), F(DGREEN)); L(c, "$", mx, top + SH / 2 - 2, 84, GREEN, LORA, 700, sc=kb)
        for i, tp in enumerate(TPIN):
            if t >= tp: k = pop(t, tp, 0.18); c.save(); xp, yp = ((G["net"][0] + 28, SY + 28), (G["net"][1] - 28, SY + SH - 28))[i]; c.translate(xp, yp); c.scale(k, k); pin(c, 0, 0); c.restore()
        for i, k in enumerate(("ss", "med", "fed")):
            if t >= TPINS[i]: kk = pop(t, TPINS[i], 0.18); xa, xb, top, bot = G[k]; c.save(); c.translate((xa + xb) / 2, top + 22); c.scale(kk, kk); pin(c, 0, 0); c.restore()
        c.restore()
    # the legend, numbered, with leader lines
    nx0, nx1 = SX0, SX0 + SW * NET / GROSS; px = nx0 + 46; tx0, tx1 = nx0 + 334, nx1 - 6
    for k, n, nm, note, amt in ROWS:
        xa, xb, top, bot = G[k]; cxk = (xa + xb) / 2; y = ROWY[k]; kl = E("io", (t - TL[k]) / 0.45) if t >= TL[k] else 0.0
        leader(c, [(cxk, bot - 24), (cxk, y), (tx1 + 14, y)], kl)
        numdot(c, tx0, y, n, pop(t, TL[k] + 0.4, 0.2) * (dotk(t, n) or 1.0 if t >= TDOT[0] else 1.0)); wipe(c, nm, tx0 + 40, y - 2, 32, LORA, 600, lin(t, TL[k] + 0.45, TL[k] + 0.8))
        ka = pop(t, TA[k], 0.2)
        if ka > 0: L(c, amt, tx1, y, 32, NAVY, ELITE, None, "r", sc=ka)
        an = lin(t, TA[k] + 0.2, TA[k] + 0.5) if k != "med" else lin(t, TTHIN, TTHIN + 0.3)
        if k == "med": L(c, "1.45%", tx0 + 40, y + 34, 23, NAVY, LORA_I, 500, "l", a=0.75 * lin(t, WT("c8", "one"), WT("c8", "one") + 0.3)); L(c, " · drawn to scale", tx0 + 40 + T("1.45%", 23, NAVY, LORA_I, 500).width() - 10, y + 34, 23, NAVY, LORA_I, 500, "l", a=0.75 * an)
        else: L(c, note, tx0 + 40, y + 34, 23, NAVY, LORA_I, 500, "l", a=0.75 * an)
    kl = E("io", (t - TL["net"]) / 0.4) if t >= TL["net"] else 0.0
    leader(c, [(px, SY + SH - 26), (px, NETY - 22)], kl); numdot(c, px, NETY, 1, pop(t, TL["net"] + 0.35, 0.2) * (dotk(t, 1) or 1.0 if t >= TDOT[0] else 1.0))
    wipe(c, "Net pay", px + 40, NETY - 2, 38, LORA, 600, lin(t, TL["net"] + 0.4, TL["net"] + 0.7)); ka = pop(t, TA["net"], 0.2)
    if ka > 0: L(c, f"≈ ${NET:,.0f}", px + 40, NETY + 52, 40, NAVY, ELITE, None, "l", sc=ka)
    L(c, "what arrives", px + 40, NETY + 100, 26, NAVY, LORA_I, 500, "l", a=0.75 * lin(t, TA["net"] + 0.25, TA["net"] + 0.55))
    # the bracket over what never arrives
    kb = E("io", (t - TBR) / 0.45) if t >= TBR else 0.0
    if kb > 0:
        bx0, bx1 = G["ss"][0] - 6, G["fed"][1] + 6; by = min(G[k][2] for k in ("ss", "med", "fed")) - 28; xe = bx0 + (bx1 - bx0) * kb
        c.drawLine(bx0, by, xe, by, S(NAVY, 3)); c.drawLine(bx0, by, bx0, by + 16, S(NAVY, 3))
        if kb >= 1: c.drawLine(bx1, by, bx1, by + 16, S(NAVY, 3)); c.drawLine((bx0 + bx1) / 2, by, (bx0 + bx1) / 2, by - 18, S(NAVY, 3))
        wipe(c, "withheld before payday", bx1 - 186, by - 46, 30, LORA_I, 600, lin(t, TBL, TBL + 0.45), "r"); ks = stamp(t, TBAMT, 0.18, 1.6)
        if ks > 0: L(c, f"≈ ${GAP:.0f}", bx1 + 4 - 84, by - 42, 36, NAVY, ELITE, None, "c", sc=ks)
    L(c, "Sources: BLS USDL-26-1604 · SSA · IRS Topic 751 · IRS IR-2026-133 — opened 3 Dec 2026", PCX, Y1 - 40, 22, NAVY, LORA_I, 500, a=0.7)
    c.restore()
def s_plate(c, t):
    ground(c); plate_sheet(c, t); wr, stick = hand_and_stick(t)
    walt15(c, WBX, WBY, WBS, A.params(t, fat=0.9, bills=3, armL=wr, held=(-1, stick), lean=LEAN(t), facing=-1))

# ================================================================== Walt's acting (one Actor, a cut() at every scene change)
FAT = Track(1.0).to(TGH + 0.12, 0.88, 0.5, "back")
GRIP = (205, -200)
A = Actor("neutral", (0.0, -0.8))
A.cut(0.0, "neutral", (0.0, -0.8), 0.0, 0.4, (-150, -120), (150, -120))
A.kick("sq", LAND, 1.5).kick("tab", LAND, 5); A.arms(LAND + 0.05, (-196, -76), (196, -76), 0.35, "out", 0.04); A.face(LAND + 0.2, "happy", 0.25); A.look.to(LAND + 0.2, (0.2, 0.0), 0.15, "out"); A.brow.to(LAND + 0.2, 0.0, 0.2)
A.arms(TPULL - 0.4, R=GRIP, dur=0.4); A.look.to(TPULL - 0.1, (0.85, -0.05), 0.14, "out"); A.turn.to(TPULL - 0.04, 0.4, 0.4); A.face(TPULL + 0.3, "joy", 0.25)
A.face(TAMT - 0.1, "happy", 0.2); A.look.to(TAMT, (0.8, -0.55), 0.14, "out"); A.kick("sq", TAMT, 0.5)
A.look.to(TWEEK + 0.05, (0.85, -0.3), 0.12, "out")
A.arms(TMED - 0.05, L=(-205, -212), dur=0.45); A.gesture(TMED + 0.3, "thumbL", 1.0); A.look.to(TMED - 0.1, (0.0, 0.0), 0.14, "out"); A.turn.to(TMED - 0.04, 0.0, 0.4)
A.kick("sq", TFLAP, 0.8).kick("tab", TFLAP, 4); A.look.to(TFLAP - 0.1, (0.85, -0.05), 0.14, "out"); A.look.to(TFLAP + 0.75, (0.0, 0.0), 0.14, "out")
A.gesture(CE("c2") + 0.25, "thumbL", 0.0, 0.2); A.arms(CE("c2") + 0.4, L=(-196, -76), dur=0.45)
A.look.to(TGROSS - 0.35, (0.75, -0.6), 0.14, "out"); A.turn.to(TGROSS - 0.3, 0.4, 0.4); A.kick("sq", TGROSS, 0.6); A.face(TGROSS + 0.1, "happy", 0.2, br=0.6)
A.look.to(TACT, (0.95, -0.02), 0.14, "out"); A.face(TACT + 0.05, "neutral", 0.25)
A.face(TGH + 0.2, "surprised", 0.18); A.kick("sq", TGH + 0.12, -1.0).kick("tab", TGH + 0.12, -4)
A.look.to(TDROP + 0.05, (0.6, 0.5), 0.3, "io"); A.look.to(TNET - 0.1, (0.8, -0.55), 0.14, "out"); A.face(TNET + 0.2, "worried", 0.3); A.kick("sq", TNET, 0.6)
A.arms(TNET + 0.3, L=(-140, -166), dur=0.5)
A.look.to(TP0 + 0.22, (0.95, 0.25), 0.14, "out"); A.face(TLOOP0 + 0.1, "think", 0.3); A.look.to(TW0 + 0.05, (0.9, 0.55), 0.16, "out")
A.look.to(TSHRUG, (0.0, 0.05), 0.14, "out"); A.turn.to(TSHRUG + 0.05, 0.0, 0.4); A.arms(TSHRUG, L=(-232, -150), dur=0.4); A.face(TSHRUG + 0.05, "worried", 0.25, br=0.8)
# the plate, wide
A.cut(CUT[1], "happy", (-0.75, -0.75), -0.5, 0.3, (-196, -76), (160, -62)); A.look.to(CUT[1] + 0.3, (-0.8, -0.1), 0.25, "io"); A.kick("sq", CUT[1] + 0.47, 0.9).kick("lift", CUT[1] + 0.47, -6); A.brow.to(CUT[1] + 0.6, 0.0, 0.3)
A.look.to(TSTRIP, (-0.55, -0.15), 0.14, "out"); A.look.to(TSTRIP + 0.45, (-0.9, -0.15), 0.4, "io"); A.face(TPIN[0], "joy", 0.2); A.face(TPIN[1] + 0.45, "happy", 0.25)
A.face(TCUTS[0] - 0.1, "think", 0.3); A.look.to(TCUTS[0], (-0.85, -0.3), 0.14, "out"); A.face(TSEP + 0.15, "aha", 0.22); A.kick("sq", TSEP + 0.1, -0.7)
A.face(TPINS[2] + 0.4, "happy", 0.3); A.look.to(CE("c6") + 0.4, (-0.9, 0.05), 0.14, "out")
# the plate, close
A.cut(CUT[2], "neutral", (-0.9, 0.1), -0.5, 0.0, (-196, -76), (160, -62))
A.look.to(TL["ss"] + 0.3, (-0.95, 0.4), 0.3, "io"); A.face(TA["ss"] + 0.1, "neutral", 0.2, br=0.5); A.kick("sq", TA["ss"], 0.4)
A.look.to(CS("c8") - 0.4, (-0.9, 0.1), 0.14, "out"); A.look.to(TL["med"] + 0.3, (-0.95, 0.5), 0.3, "io"); A.kick("sq", WT("c8", "one"), 0.5); A.kick("sq", TA["med"], 0.4)
A.face(TTHIN - 0.45, "think", 0.3); A.look.to(TTHIN - 0.4, (-0.95, 0.05), 0.14, "out")
A.face(CS("c9") - 0.45, "neutral", 0.3); A.look.to(TL["fed"] + 0.3, (-0.95, 0.55), 0.3, "io"); A.face(TA["fed"] + 0.08, "worried", 0.22); A.kick("sq", TA["fed"], 1.0).kick("lift", TA["fed"], -5)
A.face(CS("c10") - 0.3, "neutral", 0.3); A.look.to(CS("c10") - 0.3, (-0.95, 0.2), 0.14, "out"); A.face(TA["net"] - 0.5, "happy", 0.3)
A.arms(TA["net"] - 0.1, R=(205, -212), dur=0.45, lead="R"); A.gesture(TA["net"] + 0.25, "thumbR", 1.0); A.face(TA["net"] + 0.1, "joy", 0.22); A.kick("sq", TA["net"], 0.6)
# the plate, wide again
A.cut(CUT[3], "neutral", (-0.85, -0.05), -0.5, 0.0, (-196, -76), (160, -62))
A.face(TBUMP + 0.05, "worried", 0.25); A.kick("sq", TBUMP, 0.7); A.look.to(TBR - 0.1, (-0.85, -0.55), 0.14, "out"); A.face(TBR + 0.2, "neutral", 0.3, br=0.6)
A.kick("sq", TBAMT, 1.0).kick("lift", TBAMT, -5); A.face(TBAMT + 0.06, "surprised", 0.18); A.face(TBAMT + 0.8, "worried", 0.35)
A.face(TNOT - 0.1, "think", 0.3); A.look.to(TNOT, (-0.95, -0.7), 0.14, "out")
for i, ti in enumerate(TITEM): A.look.to(ti, (-0.98 + 0.07 * i, -0.72), 0.12, "out"); A.kick("tab", ti, 2.5)
A.look.to(CE("c12") - 0.3, (0.0, 0.03), 0.14, "out"); A.turn.to(CE("c12") - 0.25, 0.0, 0.4); A.face(CE("c12") - 0.2, "worried", 0.3, br=0.9); A.kick("sq", CE("c12") - 0.2, -0.6)
A.turn.to(CS("c13") - 0.3, -0.5, 0.4); A.face(CS("c13") - 0.15, "neutral", 0.3); A.look.to(CS("c13") - 0.3, (-0.9, 0.3), 0.14, "out")
A.look.to(CS("c14") - 0.05, (0.0, 0.02), 0.14, "out"); A.turn.to(CS("c14"), 0.0, 0.45); A.face(CS("c14") + 0.1, "happy", 0.3)
A.arms(TEND - 0.35, R=(205, -212), dur=0.45, lead="R"); A.gesture(TEND + 0.05, "thumbR", 1.0); A.face(TEND + 0.4, "joy", 0.25); A.kick("sq", TEND + 0.1, 0.6)
A.blinks = [LAND + 0.5, TAMT + 0.9, TMED + 0.5, TGROSS + 0.7, TGH + 0.75, TNET + 1.0, TW1 + 0.25, CUT[1] + 0.9, TPIN[1] + 0.5, TSEP + 1.2, CE("c6") + 0.6,
            TA["ss"] + 0.9, TA["med"] + 0.9, TTHIN + 0.75, TA["fed"] + 0.9, TA["net"] + 1.0, CUT[3] + 0.7, TBR + 0.9, TBAMT + 1.2, TITEM[1] + 0.5, CS("c13") + 0.9, TEND + 0.9, TEND + 2.3]

SCENES = [s_desk, s_plate, s_plate, s_plate]
ZOOM = [(1.0, W / 2, 560), (1.0, W / 2, 560), (1.15, 920, 700), (1.0, W / 2, 560)]
# ================================================================== chips, subtitles, render
CHIPS = [(TAMT, CS("c3") - 0.1, "BLS USDL-26-1604: median weekly pay, full-time, Q3 2026 = $1,232"),
         (TGH, TP0, "exact: $1,033.15 take-home here · single · federal taxes only · 2027 rules"),
         (CS("c7"), CS("c8") - 0.1, "SSA · exact: 6.2% × $1,232 = $76.38"),
         (CS("c8"), CS("c9") - 0.1, "IRS Topic 751 · exact: 1.45% × $1,232 = $17.86"),
         (CS("c9"), CS("c10") - 0.1, "IRS IR-2026-133 · exact: $5,439.68 ÷ 52 = $104.61"),
         (CS("c10"), CUT[3] - 0.05, "exact: $1,232.00 − $198.85 = $1,033.15"),
         (TBR, CS("c12") - 0.1, "IRS: employers deposit the taxes they withhold · exact: $198.85 a week here"),
         (CS("c12"), CS("c13") - 0.1, "Example only: single · standard deduction · no state tax · no benefits"),
         (CS("c13"), DUR - 0.4, "Sources: BLS · SSA · IRS (Topic 751, IR-2026-133) · opened 3 Dec 2026")]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    P_(0.05, "whoosh"); P_(LAND, "thud"); P_(LAND + 0.5, "whoosh"); P_(TPULL, "zip"); P_(TPULL + 0.5, "tick"); P_(TAMT); P_(TWEEK); P_(TMED); P_(TMED + 0.35, "tick"); P_(TFLAP, "whoosh"); P_(TFLAP + 0.22, "step"); P_(TGROSS, "thud")
    P_(TGH, "whoosh"); [P_(TGH + 0.12 + 0.12 * i, "tick") for i in range(3)]; P_(TDROP, "whoosh"); P_(TDROP + 0.45, "tick"); P_(TNET, "thud")
    P_(TP0, "whoosh"); [P_(TLOOP0 + 0.02 + (TLOOP1 - TLOOP0) * i / 6, "tick") for i in range(6)]; [P_(TW0 + (TW1 - TW0) * i / 9, "tick") for i in range(9)]; P_(TSHRUG, "step")
    P_(TSHEET + 0.47, "thud"); P_(TSTRIP, "whoosh"); P_(TSTRIP + 0.48, "tick"); [P_(x) for x in TPIN]; P_(TCUTS[0] - 0.42, "whoosh"); [P_(x, "zip") for x in TCUTS]; [P_(x + 0.22, "tick") for x in TCUTS]
    P_(TSEP, "whoosh"); P_(TSEP + 0.45, "step"); [P_(x) for x in TPINS]; P_(CE("c6") + 0.38, "whoosh")
    for k in ("ss", "med", "fed", "net"): P_(TL[k], "tick"); P_(TL[k] + 0.4, "tick"); P_(TA[k], "pop" if k != "fed" else "thud")
    P_(CS("c8") - 0.45, "whoosh"); P_(CS("c9") - 0.45, "whoosh"); P_(CS("c10") - 0.5, "whoosh"); P_(TTHIN, "tick"); P_(TTHIN + 0.12, "tick"); P_(TA["net"] + 0.3, "sparkle")
    P_(CS("c11"), "whoosh"); P_(CS("c12") + 0.02, "whoosh"); P_(CE("c12") - 0.25, "step"); P_(TBUMP, "step"); P_(TBR, "zip"); P_(TBL, "tick"); P_(TBAMT, "thud"); P_(TNOT, "tick"); [P_(x - 0.42, "whoosh") for x in TITEM]; [P_(x + 0.03) for x in TITEM]; P_(WT("c8", "one"), "tick"); [P_(x, "step") for x in TDOT]
    P_(CS("c14") - 0.1, "whoosh"); P_(TEND + 0.1); P_(TEND + 0.5, "sparkle")
    return E_

if __name__ == "__main__": film.cli(events)
