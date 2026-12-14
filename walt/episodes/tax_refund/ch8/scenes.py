"""The Anatomy of a Tax Refund (Walt #2), chapter 8 "Friday". 16:9, 60 fps, voice D @ 1.0, long-form tempo, Walt v1.5.
Own plot: the cold open's landing plays again (the same set, the same flight), but this time Walt knows what hit him. He pulls the brick out, drops
it on the floor and the band comes off: a stack of slips, about $3,650 from one checkbox, and one thin slab, about $200 from one flat stamp. He
looks for a third piece; there isn't one. PLATE II returns as Fig. 2: the same two columns, the piece that sticks out now in its two parts, to
scale. None of it changed the tax (the tax column does not move); it changed when the money was in the wallet: the parts leave the plate and
land in Walt, who holds on to them when the form's other line (kept toward next year's tax) lights up. Then it's Friday: Walt walks in feeling
rich, the drawer of chapter 2 opens, the same Form W-4 comes out with the same box checked, as it was every Friday since New Year (the calendar
drops seven gold slips on the floor). Payroll takes its piece out of Walt once more; the part that is too much lands on the seven: next
spring's refund has already started. The owner's pencil hovers over the check mark and writes "…again?"; the film cuts before anything is
decided. Then RECEIPT No. 2 prints, and the next episode is named.
"Fewer numbers": the voice says two figures (about $3,650, about $200); the screen adds the episode's one figure (about $3,850) on the plate. The
tax, what was paid in and the 2027 Friday are shown by size only; exact amounts are on the receipt. No advice: the film ends before a decision.
Figures: episodes/tax_refund/figures.py and sources.json; every source behind this chapter and the receipt was opened on 14 Dec 2026 (the rest
of the episode: 9-13 Dec 2026). New: Pub. 15-T (2027) and IR-2026-133 for the Fridays of 2027 (the same pay, the same Form W-4).
usage: walt build tax_refund/ch8 · walt sheet tax_refund/ch8 T ... · walt check tax_refund/ch8"""
import math, random
import skia
from waltkit.scene import *
from waltkit.marks import T, L, pin, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I
from waltkit.props.pencil import Note, Pencil
from waltkit.props.plate import numdot, wipe, leader
from waltkit.props.counter import count
from waltkit.props.receipt import Receipt
from episodes.tax_refund.figures import F as FG   # FG: the figures (F is the fill paint of waltkit.draw)
from episodes.tax_refund.props import brick, walt, calendar, BRW, BRH
from episodes.tax_refund.ch1 import scenes as K1  # the plate of chapter 1: its sheet, its columns, its key
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS
def said(name): return FG.fig[name].said[0][1]                                    # the round figure of figures.py (asserted there)
S3650, S200, S3850 = said("extra_yr"), said("bonus_over"), said("refund"); CBV, STV, REFV = FG["cb_over"], FG["bonus_over"], FG["refund"]
assert (S3650, S200, S3850) == (3650, 200, 3850) and S3650 + S200 == S3850 and said("cb_over") == S3650 and abs(CBV + STV - REFV) < 0.005
KST = STV / REFV                                                                  # the stamp's share of the refund: its slab is that part of the brick's height
DGOLD, DUST, WOOD, WOODD, WOODL = "#B98A26", "#8F877A", "#B88A55", "#8A6236", "#D9B486"
HOPD, DEPTH, BS = 0.36, 30.0, 1.25

CUT = [0.0, CS("c4") - 0.45, CS("c8") - 0.4, CS("c15") - 0.4, CS("c18") - 0.4, CS("c19") - 0.4, CS("c21") - 0.4, DUR]   # the landing · the band · the plate · Friday · payroll (close) · the pile · the receipt
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
def flight(a, b, u, arc): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - arc * 4 * u * (1 - u))
def hop_x(hops, x0, t): return x0 + sum(dx * E("io", (t - t0) / HOPD) for t0, dx, _ in hops if t0 <= t)
def hop_l(hops, t, ws): return sum(h * math.sin(math.pi * (t - t0) / HOPD) for t0, _, h in hops if t0 <= t < t0 + HOPD) / ws   # in Walt's body units
def lodged(x, y, s, sq=1.0, bs=BS): return (x, y - s * (LEG1 + 380 * sq + bs * (BRH / 2 - DEPTH)))   # centre of the brick when it sits in Walt's top
def in_top(x, y, s, P, bs=BS): return (x, y - s * (LEG1 + P.get("lift", 0.0) + 380 * P["sq"] + bs * (BRH / 2 - DEPTH)) - s * P["bill_lift"])
def nslips(h): return 52 if h / 52 >= 4 else max(2, int(round(h / 6.35)))
def part(c, cx, cy, w, h, n, col, tint=0.0, rot=0.0, a=1.0):
    """n slips seen from the side (the brick without its band: the ends no longer line up); tint 0..1 = painted in its part's colour on the plate (gold: the checkbox; coral: the stamp)"""
    if a <= 0: return
    c.save(); c.translate(cx, cy); c.rotate(rot); x0, y0, x1 = -w / 2, -h / 2, w / 2; A_ = 255 * a; hs = h / n; jit = 0.0 if n < 3 else min(3.0, hs * 0.6)
    dx = [jit * math.sin(i * 12.9898 + 0.7) for i in range(n)]; p = skia.Path(); p.moveTo(x0 + dx[0], y0)
    for i in range(n): p.lineTo(x0 + dx[i], y0 + hs * i); p.lineTo(x0 + dx[i], y0 + hs * (i + 1))
    for i in range(n - 1, -1, -1): p.lineTo(x1 + dx[i], y0 + hs * (i + 1)); p.lineTo(x1 + dx[i], y0 + hs * i)
    p.close(); c.save(); c.translate(7, 9); c.drawPath(p, F(NAVY, 40 * a)); c.restore(); c.drawPath(p, F(GREEN, A_))
    if tint > 0: c.drawPath(p, F(col, (150 if col == GOLD else 235) * tint * a))
    for i in range(1, n): yy = y0 + hs * i; c.drawLine(x0 + 3 + max(dx[i - 1], dx[i]), yy, x1 - 3 + min(dx[i - 1], dx[i]), yy, S(NAVY, 1.6, 100 * a))
    c.drawPath(p, S(NAVY, 5 if h > 24 else 4, A_)); c.restore()
def stack(c, cx, cy, w, h, rot=0.0, tint=1.0, a=1.0):
    """the whole refund without its band, centred at (cx, cy): the checkbox's slips and, on top, the stamp's slab; both to scale"""
    hs = h * KST; c.save(); c.translate(cx, cy); c.rotate(rot)
    part(c, 0, hs / 2, w, h - hs, nslips(h - hs), GOLD, tint, a=a); part(c, 0, -h / 2 + hs / 2, w, hs, 1, CORAL, tint, a=a); c.restore()

# ================================================================== 1. the landing, again (the cold open's first scene: the same set, the same flight)
W1X, W1Y, W1S = 960, 885, 0.92; TI = 0.45; B0 = (120.0, 350.0)
TFEB = WT("c1", "february") - 0.1; TTHIN = WT("c2", "thin") - 0.1; TWASNT = WT("c2", "wasn't"); TSAME = WT("c3", "same")
TREACH = WT("c3", "knows") - 0.1; TPULL = TREACH + 0.35; TTOSS = CE("c3") + 0.2; TFLOOR = TTOSS + 0.55
GRAB1, HOLD1 = (115.0, -385.0), (252.0, -150.0); FLOOR1 = (1315.0, GY - BS * W1S * BRH / 2)
assert TPULL + 0.45 < TTOSS and TFLOOR + 0.5 < CUT[1], "a beat does not fit (the landing)"
FAT1 = Track(0.80).to(TI, 1.15, 0.34, "back").to(TPULL + 0.08, 0.80, 0.42, "back"); LEAN1 = Track(5.0).to(TI - 0.02, 0.0, 0.18, "out")
def held1(t):
    u = E("io", (t - TPULL) / 0.45); off = mix((-GRAB1[0], -(380 + BS * (BRH / 2 - DEPTH)) - GRAB1[1]), (75.0, -100.0), u); wr = A.AR(t)
    return (W1X + W1S * (wr[0] + off[0]), W1Y + W1S * (-LEG1 + wr[1] + off[1])), -9 * math.sin(math.pi * u)
def brick1(t, sq):
    """centre and tilt of the brick: in flight (frame 0), in Walt's top, pulled out in his right hand, dropped on the floor beside him"""
    end = lodged(W1X, W1Y, W1S, sq)
    if t < TI: u = t / TI; return (B0[0] + (end[0] - B0[0]) * u, B0[1] + (end[1] - 44 - B0[1]) * u - 150 * 4 * u * (1 - u)), -26 * (1 - u) ** 2
    if t < TPULL: return (end[0], end[1] - 44 * (1 - E("out", (t - TI) / 0.12))), 2.5 * dmp(t - TI, 2.6, 0.25)
    if t < TTOSS: return held1(t)
    p0, _ = held1(TTOSS)
    if t < TFLOOR: u = (t - TTOSS) / 0.55; return flight(p0, FLOOR1, u, 150), 14 * math.sin(math.pi * u)
    return (FLOOR1[0], FLOOR1[1] - 16 * abs(dmp(t - TFLOOR, 2.6, 0.32))), 2.0 * dmp(t - TFLOOR, 2.6, 0.3)
def s_land(c, t):
    ground(c); calendar(c, 1540, 150)
    P = A.params(t, fat=FAT1(t), bills=0, lean=LEAN1(t)); (bx, by), rot = brick1(t, P["sq"])
    if t < TI: P["blink"] = 1.0
    brick(c, bx, by, BS * W1S, rot); walt(c, W1X, W1Y, W1S, P); top = W1Y - W1S * (LEG1 + 380)
    if t < TI:                                                                    # asleep
        for i in range(3): label(c, "Z", W1X + 156 + 40 * i + 26 * t, top - 6 - 52 * i - 40 * t, 34 + 13 * i, NAVY, 800, a=0.7 - 0.14 * i, rot=-12)
    else:
        k = lin(t, TI, TI + 0.22); end = lodged(W1X, W1Y, W1S)
        if k < 1:
            for j in range(7):
                q = math.radians(-150 + 20 * j); r0, r1 = 150 + 70 * k, 190 + 120 * k
                c.drawLine(end[0] + r0 * math.cos(q), end[1] + r0 * math.sin(q) * 0.8, end[0] + r1 * math.cos(q), end[1] + r1 * math.sin(q) * 0.8, S(CORAL, 7, 255 * (1 - k)))
    k = lin(t, TFLOOR, TFLOOR + 0.3)
    if 0 < k < 1:                                                                 # it lands
        for sx in (-1, 1): c.drawLine(FLOOR1[0] + sx * (120 + 50 * k), GY - 6, FLOOR1[0] + sx * (150 + 90 * k), GY - 16 - 20 * k, S(NAVY, 5, 200 * (1 - k)))

# ================================================================== 2. the band comes off (the same floor, closer)
W2X, W2Y, W2S = 430.0, 885, 1.3
PW, PH = BS * W2S * BRW, BS * W2S * BRH; PX, PB = 930.0, float(GY); HST = PH * KST; HCB = PH - HST; SLX = 1490.0   # the brick, closer; to scale: the stamp's slab and the checkbox's stack; where the slab lands
PLX, PLY, SPX, SPY = 985.0, 512.0, SLX, 716.0                                     # the two figures: above the stack, above the slab
TPOKE = WT("c4", "band") - 0.3; TSNAP = WT("c4", "off"); TSL0 = TSNAP + 0.55; TSL1 = TSL0 + 0.6
T3650A = WT("c5", "thirty-six") - 0.05; T3650B = WT("c5", "dollars") + 0.3; TCBX = WT("c5", "checkbox") - 0.05
T200 = WT("c6", "two") - 0.05; TSTP = WT("c6", "stamp") - 0.05
TCHK3 = WT("c7", "checks") - 0.05; T3RD = WT("c7", "third"); TNONE = WT("c7", "isn't"); TBACK2 = CE("c7") + 0.35; TONE2 = TBACK2 + 0.55; TTWO2 = TONE2 + 0.6
HOPS2 = [(TCHK3, 0.0, 44.0), (TBACK2, 0.0, 40.0), (TONE2, 0.0, 30.0), (TTWO2, 0.0, 30.0)]
assert TSL1 < CS("c5") - 0.2 and T3650B < TCBX and TTWO2 + 0.75 < CUT[2], "a beat does not fit (the band)"
def slab_pos(t):
    """centre and tilt of the stamp's slab: on the stack, then it slides off to its own place on the floor"""
    a = (PX, PB - HCB - HST / 2); b = (SLX, PB - HST / 2)
    if t < TSL0: return (a[0], a[1] - 6 * max(0.0, dmp(t - TSNAP, 3.0, 0.3))), 0.0
    if t < TSL1: u = E("io", (t - TSL0) / 0.6); return flight(a, b, u, 120), -10 * math.sin(math.pi * u)
    return (b[0], b[1] - 8 * abs(dmp(t - TSL1, 2.8, 0.35))), 1.2 * dmp(t - TSL1, 2.6, 0.3)
def band_half(c, t, sx):
    u = (t - TSNAP) / 0.7                                                         # the band's two halves spring off, up and out, and are gone before they could land
    if not 0 <= u < 1: return
    bw = PW * 0.56 / 2; x = PX + sx * (bw / 2 + 270 * E("out", u)); y = PB - PH / 2 - 250 * E("out", u); a_ = 255 * (1 - lin(u, 0.45, 0.9))
    c.save(); c.translate(x, y); c.rotate(sx * 190 * u); r_ = R(-bw / 2, -PH / 2 - 4, bw / 2, PH / 2 + 4)
    c.drawRect(r_, F(PAPER2, a_)); c.drawRect(R(-bw / 2, -PH / 2 + 12, bw / 2, -PH / 2 + 22), F(CORAL, a_)); c.drawRect(R(-bw / 2, PH / 2 - 22, bw / 2, PH / 2 - 12), F(CORAL, a_)); c.drawRect(r_, S(NAVY, 4.5, a_)); c.restore()
def icon_box(c, x, y, k=1.0):
    """a checked box, as on the form of chapter 2"""
    c.save(); c.translate(x, y); c.scale(k, k); c.drawRect(R(-19, -19, 19, 19), F(WHITE)); c.drawRect(R(-19, -19, 19, 19), S(NAVY, 4.5))
    p = skia.Path(); p.moveTo(-13, 1); p.lineTo(-4, 11); p.lineTo(15, -14); c.drawPath(p, S(NAVY, 7)); c.restore()
def icon_stamp(c, x, y, k=1.0):
    """the rubber stamp of chapter 3, small"""
    c.save(); c.translate(x, y + 6); c.scale(k, k); c.drawRect(R(-24, 10, 24, 18), F(CORAL)); c.drawRect(R(-24, 10, 24, 18), S(NAVY, 3.5)); c.drawRect(R(-28, -12, 28, 10), F(WOOD)); c.drawRect(R(-28, -12, 28, 10), S(NAVY, 4))
    c.drawRect(R(-5, -26, 5, -12), F(WOOD)); c.drawRect(R(-5, -26, 5, -12), S(NAVY, 3.5)); c.drawOval(R(-16, -40, 16, -22), F(CORAL)); c.drawOval(R(-16, -40, 16, -22), S(NAVY, 4)); c.restore()
def caption(c, txt, x, y, k, icon):
    if k <= 0: return
    im = text(txt, 34, NAVY, 900); w = im.width(); icon(c, x - w / 2 - 12, y, k); put(c, im, x + 26, y, k)
def s_band(c, t):
    ground(c); tcb, tst = lin(t, TCBX, TCBX + 0.4), lin(t, TSTP, TSTP + 0.4)
    if t < TSNAP: brick(c, PX, PB - PH / 2, BS * W2S * (1 + 0.03 * max(0.0, dmp(t - TPOKE - 0.3, 3.0, 0.3))), 0.0)
    else:
        br = 1 + 0.04 * max(0.0, dmp(t - TSNAP, 2.6, 0.3)); part(c, PX, PB - HCB * br / 2, PW, HCB * br, 52, GOLD, tcb)       # the checkbox: 52 slips
        (sx_, sy_), srot = slab_pos(t); part(c, sx_, sy_ - (HCB * (br - 1) if t < TSL0 else 0.0), PW, HST, 1, CORAL, tst, srot)   # the stamp: one slab
        band_half(c, t, -1); band_half(c, t, 1); k = lin(t, TSNAP, TSNAP + 0.22)
        if k < 1:
            for j in range(8):
                q = math.radians(-170 + 23 * j); r0, r1 = 190 + 60 * k, 230 + 110 * k
                c.drawLine(PX + r0 * math.cos(q), PB - PH / 2 + r0 * math.sin(q) * 0.75, PX + r1 * math.cos(q), PB - PH / 2 + r1 * math.sin(q) * 0.75, S(CORAL, 7, 255 * (1 - k)))
    if t >= T3650A:                                                               # the figure counts while it is said
        n = int(round(count(t, T3650A, T3650B, 0, S3650) / 50) * 50); sc = pop(t, T3650A, 0.25) * (stamp(t, T3650B, 0.16, 1.3) if t >= T3650B else 1.0)
        plate(c, f"≈ ${n:,}", PLX, PLY, 84, GOLD, NAVY, sc, -2)
    caption(c, "ONE CHECKBOX", PLX, PLY - 96, pop(t, TCBX, 0.22) * (1 + 0.1 * max(0.0, dmp(t - TCBX - 0.22, 3.0, 0.3))), icon_box)
    if t >= T200:
        plate(c, f"≈ ${S200}", SPX, SPY, 84, CORAL, CREAM, stamp(t, T200, 0.2), 2); kl = lin(t, T200 + 0.15, T200 + 0.4)
        c.drawLine(SPX, SPY + 66, SPX, SPY + 66 + (PB - HST - 10 - SPY - 66) * kl, S(NAVY, 4, dash=(7, 7)))
    caption(c, "ONE FLAT STAMP", SPX, SPY - 96, stamp(t, TSTP, 0.18, 1.6) if t >= TSTP else 0.0, icon_stamp)
    walt(c, W2X, W2Y, W2S, A.params(t, fat=0.80, bills=0, lift=hop_l(HOPS2, t, W2S)))

# ================================================================== 3. PLATE II, Fig. 2 (chapter 1's sheet, columns and key; the piece that sticks out in its two parts)
PK = K1; PL = PK.PL; TOPA, TOPB = PK.BASE - PK.HA, PK.BASE - PK.HB; CXA, CXB = (PK.CA0 + PK.CA1) / 2, (PK.CB0 + PK.CB1) / 2
PPX, PPH = PK.PX0 + PK.CW / 2, PK.HO - 6; PPY = (TOPA + TOPB) / 2 - 3; PY0 = PPY - PPH / 2; PHS = PPH * KST     # the pinned piece; its top slice is the stamp's, to scale
W3X, W3Y, W3S, BSP = PK.WBX, PK.WBY, PK.WBS, PK.BSP; SW3, SH3 = BSP * W3S * BRW, BSP * W3S * BRH             # Walt beside the plate; the stack's size in his top
assert abs(PK.HA - PK.HB - PK.HO) < 1e-6 and abs(PK.HO / PK.HA - REFV / FG["paid_in"]) < 1e-9, "the plate is not to scale"
TPL = CUT[2] + 0.05; TGLP = WT("c8", "picture"); TPIECE = WT("c9", "piece") - 0.05; TSTK = WT("c9", "sticks"); TTWO = WT("c9", "two")
TTALL = WT("c9b", "tall") - 0.08; TSLIM = WT("c9b", "thin") - 0.08; TSCALE = WT("c9b", "scale") - 0.05
TTAXP = WT("c10", "tax") - 0.05; TUNPIN = WT("c11", "changed"); TFLYW = WT("c11", "money") - 0.1; TINW = TFLYW + 0.6
TLEAVE = WT("c12", "leaving") - 0.05; THOME = WT("c13", "home"); TFULL = WT("c14", "full"); TPAT3 = CE("c14") + 0.05
HOPS3 = [(CS("c9") - 0.4, 0.0, 30.0), (TTALL + 0.05, 0.0, 26.0), (TSLIM + 0.05, 0.0, 26.0), (TLEAVE + 1.1, 30.0, 34.0), (TLEAVE + 1.7, 30.0, 34.0), (THOME + 0.2, -30.0, 34.0), (THOME + 0.62, -30.0, 34.0),
         (CE("c14") + 0.42, 0.0, 34.0), (CE("c14") + 0.82, 0.0, 34.0)]      # Walt beside the plate: he backs away from the form's other line, and comes back
assert TUNPIN + 0.25 < TFLYW and TINW < CS("c12") - 0.4 and HOPS3[-1][0] + HOPD < CUT[3] - 0.08 and TLEAVE + 1.7 + HOPD < THOME and THOME + 0.62 + HOPD < TFULL - 0.5, "a beat does not fit (the plate)"
FAT3 = Track(0.80).to(TINW, 1.15, 0.34, "back")
DOTS = {1: (CXA, PK.BASE - 84), 2: (CXA, TOPA - 74), 3: (PK.CA0 - 64, PK.BASE - PK.HA + 34), 4: (CXB, PK.BASE - 84),
        5: ((PK.PX0 - 4 + PK.PX0 + PK.CW + 32) / 2, TOPA - 84), 6: (PK.PX0 + PK.CW / 2, TOPB + 46), 7: (PK.PX0 + PK.CW + 44, TOPB + 46)}
def fig2(c, t):
    PL.begin(c, t, TPL, "Fig. 2 — the same return: the piece that sticks out, in its two parts · to scale", TPL + 0.35)
    k5 = lin(t, TPIECE, TPIECE + 0.35) * (1 - lin(t, TTALL - 0.25, TTALL)); k4 = lin(t, TTAXP, TTAXP + 0.35) * (1 - lin(t, TUNPIN, TUNPIN + 0.3)); k7 = lin(t, TLEAVE, TLEAVE + 0.35) * (1 - lin(t, THOME - 0.25, THOME)); k6 = lin(t, THOME, THOME + 0.35)
    bl7 = 0.5 + 0.5 * math.sin((t - TLEAVE) * 10)
    for n, nm, ref in PK.LEG:                                                     # the key of Fig. 1; a part lights up when the voice comes to it
        y = PK.LY0 + PK.LDY * (n - 1); w_ = T(nm, 28, NAVY, LORA, 600).width() - 8; hl = {5: (GOLD, 150 * k5), 4: (CORAL, 100 * k4), 6: (GREEN, 190 * k6), 7: (GOLD, 150 * k7)}.get(n)
        if hl and hl[1] > 0: c.drawRect(R(PK.LX + 28, y - 26, PK.LX + 28 + w_ + 18, y + 8), F(hl[0], hl[1]))
        numdot(c, PK.LX, y, n, 1.0); wipe(c, nm, PK.LX + 34, y - 5, 28, LORA, 600, 1.0); wipe(c, ref, PK.LX + 34, y + 25, 20, ELITE, None, 1.0, a=0.75)
    c.drawLine(PK.CA0 - 36, PK.BASE + 2, PK.PX0 + PK.CW + 40, PK.BASE + 2, S(NAVY, 3.5))
    PK.column(c, PK.CA0, PK.CA1, TOPB, GREEN, DGREEN); c.drawRect(R(PK.CA0 + 3, TOPA + 3, PK.CA1 - 3, TOPB - 6), F(CORAL, 18)); c.drawRect(R(PK.CA0 + 3, TOPA + 3, PK.CA1 - 3, TOPB - 6), S(DGOLD, 3.5, 210, dash=(10, 8)))
    wipe(c, "PAID IN", CXA - T("PAID IN", 28, NAVY, LORA, 600).width() / 2, PK.BASE + 36, 28, LORA, 600, 1.0)
    PK.column(c, PK.CB0, PK.CB1, TOPB, CORAL, "#8E3A2A"); wipe(c, "THE TAX", CXB - T("THE TAX", 28, NAVY, LORA, 600).width() / 2, PK.BASE + 36, 28, LORA, 600, 1.0); pin(c, PK.CB0 + 26, TOPB + 26)
    for x0_, x1_ in ((PK.CA0, PK.CA1), (PK.CB0, PK.CB1)):                         # the same picture: a glint runs up both columns
        if TGLP <= t < TGLP + 0.6: yg = PK.BASE - PK.HB * E("io", (t - TGLP) / 0.6); c.drawRect(R(x0_ + 3, max(TOPB + 3, yg - 12), x1_ - 3, min(PK.BASE - 3, yg + 12)), F(WHITE, 170))
    if TTAXP <= t < TTAXP + 0.7: yg = PK.BASE - PK.HB * E("io", (t - TTAXP) / 0.7); c.drawRect(R(PK.CB0 + 3, max(TOPB + 3, yg - 14), PK.CB1 - 3, min(PK.BASE - 3, yg + 14)), F(WHITE, 190))   # the tax: looked at again, and the same
    pt = max(0.0, dmp(t - TTAXP - 0.5, 2.2, 0.25)); c.drawLine(PK.CB0, TOPB, PK.CA0 - 12, TOPB, S(NAVY, 4, dash=(12, 8)))
    if k4 > 0: c.drawLine(PK.CA0 - 12, TOPB, PK.CB1 + 14, TOPB, S(CORAL, 5 + 6 * pt, 255 * k4))
    # the cut piece: gold = the checkbox's part, the coral slice on top = the stamp's (chapter 3 lit them the same way)
    ksp = E("out", (t - TTWO) / 0.3) if t >= TTWO else 0.0; gap = 7 * ksp + 9 * max(0.0, dmp(t - TSLIM, 3.0, 0.3)); kp = 1 + 0.06 * max(0.0, dmp(t - TSTK, 3.0, 0.3)) + 0.06 * max(0.0, dmp(t - TTALL, 3.0, 0.3)); gone = t >= TFLYW
    if gone:                                                                      # where it was pinned: an empty outline (and the form's other line: it could have stayed)
        c.drawRect(R(PPX - PK.CW / 2 + 3, PY0 + 3, PPX + PK.CW / 2 - 3, PY0 + PPH - 3), F(GOLD, 24 + 130 * k7 * bl7)); c.drawRect(R(PPX - PK.CW / 2 + 3, PY0 + 3, PPX + PK.CW / 2 - 3, PY0 + PPH - 3), S(DGOLD, 3.5, 210, dash=(10, 8)))
    else:
        c.save(); c.translate(PPX, PPY); c.scale(kp, kp); c.translate(-PPX, -PPY)
        part(c, PPX, PY0 + PHS + (PPH - PHS) / 2, PK.CW, PPH - PHS, nslips(PPH - PHS), GOLD, ksp); part(c, PPX, PY0 + PHS / 2 - gap, PK.CW, PHS, 1, CORAL, ksp); c.restore()
        kpin = 1 - E("in", (t - TUNPIN) / 0.2) if t >= TUNPIN else 1.0
        if kpin > 0: c.save(); c.translate(PK.PX0 + 22, PY0 + PHS + 20); c.scale(kpin, kpin); pin(c, 0, 0); c.restore()
        fade = 1 - lin(t, TUNPIN, TUNPIN + 0.25); kt = lin(t, TTALL, TTALL + 0.35); kn = lin(t, TSLIM, TSLIM + 0.35); s1, s2 = f"≈ ${S3650:,}", f"≈ ${S200} · one flat stamp"
        if kt > 0: wipe(c, s1, PPX - T(s1, 30, NAVY, ELITE).width() / 2, PPY, 30, ELITE, None, kt, a=fade); wipe(c, "one checkbox", PPX - T("one checkbox", 21, NAVY, LORA, 700).width() / 2, PPY + 32, 21, LORA, 700, kt, a=fade)
        if kn > 0: wipe(c, s2, PPX - T(s2, 22, CORAL, ELITE).width() / 2, PY0 - gap - 18, 22, ELITE, None, kn, a=fade, col=CORAL)
    ks_ = lin(t, TSCALE, TSCALE + 0.4); wipe(c, "THE REFUND", PPX - T("THE REFUND", 28, NAVY, LORA, 600).width() / 2, PK.BASE + 36, 28, LORA, 600, ks_)
    if t >= TSCALE + 0.25: L(c, f"≈ ${S3850:,}", PPX, PK.BASE + 82, 34, NAVY, ELITE, None, sc=stamp(t, TSCALE + 0.25, 0.18, 1.6))
    # the numbers on the specimen, as in Fig. 1 (part 5's bracket sits a little higher: the stamp's label is under it)
    c.drawRect(R(PK.CA0 + 3, TOPA - 30, PK.CA1 - 3, TOPA - 8), S(NAVY, 3, dash=(8, 7))); leader(c, [(CXA, TOPA - 34), (CXA, TOPA - 50)], 1.0)
    x = PK.CA0 - 30; c.drawLine(x, PK.BASE, x, TOPA, S(NAVY, 3)); c.drawLine(x, PK.BASE, x + 12, PK.BASE, S(NAVY, 3)); c.drawLine(x, TOPA, x + 12, TOPA, S(NAVY, 3))
    x0, x1, yb = PK.PX0 - 4, PK.PX0 + PK.CW + 32, TOPA - 52; c.drawLine(x0, yb, x1, yb, S(NAVY, 3)); c.drawLine(x0, yb, x0, yb + 12, S(NAVY, 3)); c.drawLine(x1, yb, x1, yb + 12, S(NAVY, 3))
    leader(c, [(PK.PX0 + PK.CW / 2, TOPB - 2), (PK.PX0 + PK.CW / 2, TOPB + 22)], 1.0)
    c.drawRect(R(PK.PX0 + PK.CW + 10, TOPA + 3, PK.PX0 + PK.CW + 30, TOPB - 9), F(GOLD, 170 * k7 * bl7)); c.drawRect(R(PK.PX0 + PK.CW + 10, TOPA + 3, PK.PX0 + PK.CW + 30, TOPB - 9), S(NAVY, 3, dash=(8, 7))); leader(c, [(PK.PX0 + PK.CW + 20, TOPB - 2), (PK.PX0 + PK.CW + 20, TOPB + 22)], 1.0)
    for n, (dx_, dy_) in DOTS.items():
        k = 1 + (0.45 * max(0.0, dmp(t - TPIECE, 3.2, 0.3)) if n == 5 else 0.0) + (0.45 * max(0.0, dmp(t - TTAXP, 3.2, 0.3)) if n == 4 else 0.0) + (0.45 * max(0.0, dmp(t - TLEAVE, 3.2, 0.3)) if n == 7 else 0.0) + (0.45 * max(0.0, dmp(t - THOME, 3.2, 0.3)) if n == 6 else 0.0); numdot(c, dx_, dy_, n, k)
    if k5 > 0: c.drawCircle(DOTS[5][0], DOTS[5][1], 33, S(GOLD, 6, 255 * k5))
    if k4 > 0: c.drawCircle(DOTS[4][0], DOTS[4][1], 33, S(CORAL, 6, 255 * k4))
    if k7 > 0: c.drawCircle(DOTS[7][0], DOTS[7][1], 33, S(GOLD, 6, 255 * k7))
    if k6 > 0: c.drawCircle(DOTS[6][0], DOTS[6][1], 33, S(DGREEN, 6, 255 * k6))
    PL.end(c, "Sources: IRS Form 1040 (2026), lines 24c–36 · IRS Pub. 15-T (2026) · IRS Pub. 15 (2026) — opened 14 Dec 2026")
def s_plate(c, t):
    ground(c); fig2(c, t); x = hop_x(HOPS3, W3X, t); P = A.params(t, fat=FAT3(t), bills=0, facing=-1, lift=hop_l(HOPS3, t, W3S))
    if t >= TINW: bx, by = in_top(x, W3Y, W3S, P, BSP); stack(c, bx, by, SW3, SH3)
    elif t >= TFLYW:                                                              # the two parts leave the plate together and land in Walt
        u = E("io", (t - TFLYW) / 0.6); a = PL.to_screen(PPX, PPY); b = lodged(W3X, W3Y, W3S, 1.0, BSP); p = flight(a, (b[0], b[1] - 40 * (1 - u)), u, 110)
        stack(c, p[0], p[1], PK.CW + (SW3 - PK.CW) * u, PPH + (SH3 - PPH) * u, PL.PROT * (1 - u) - 10 * math.sin(math.pi * u))
    walt(c, x, W3Y, W3S, P)

# ================================================================== 4-6. Friday: the drawer of chapter 2 (one set; wide, close on Walt when payroll takes its piece, wide again)
CX0, CX1, CTOP, CBOT = 640.0, 940.0, 470.0, 852.0; DRS = [(490.0, 592.0), (604.0, 718.0), (730.0, 842.0)]; DOUT = 170.0; DXD = CX0 - DOUT / 2
WY4, WS4, WXA, WXB = 885, 0.9, 380.0, 210.0; KNOB = (CX0 - 24, 541.0); HKNOB = ((KNOB[0] - WXA) / WS4, (KNOB[1] - WY4) / WS4 + LEG1)
SX0, SY0, SX1, SY1 = 1050.0, 140.0, 1830.0, 702.0; SCX, SCY = (SX0 + SX1) / 2, (SY0 + SY1) / 2; CBX, CBY = SX1 - 76, SY0 + 427   # chapter 2's sheet, in its own coordinates; its Step 2(c) box
FCX, FCY, FSC, FROT = 1210.0, 350.0, 0.62, 0.8                                    # where the form hangs now: centre, size, tilt
CALX, CALY = 1720.0, 150.0; OX, OW, OH = CALX, PW, PH; SLH = OH * FG["extra_27"] / REFV; NPRE = int(FG["fridays_27"]) - 1   # the calendar; under it an outline the size of this year's refund; one Friday of 2027 in it, to scale
SW4, SH4 = BS * WS4 * BRW, BS * WS4 * BRH; PKA = (WXB, 212.0); PKW, PKH = 124.0, 68.0; HG4 = PKH * FG["wh_std_27"] / FG["wh_cb_27"]; HO4 = PKH - HG4   # the stack in Walt; a Friday's piece: the tax on the paycheck (green) and what is too much (gold), to scale
assert abs(SLH * REFV / OH - FG["extra_27"]) < 1e-9 and abs(HO4 / PKH - FG["extra_27"] / FG["wh_cb_27"]) < 1e-9 and NPRE == 7
TFRI = WT("c15", "friday"); TH4 = [CUT[3] + 0.12, CUT[3] + 0.62, CS("c15b") - 0.05, CS("c15b") + 0.45]; TPAT4 = CE("c15b") + 0.2
TGRAB4 = CS("c16") - 0.75; TYANK = CS("c16") - 0.35; TOUTD = TYANK + 0.42; TW4R = TOUTD + 0.06; TW4F = TW4R + 0.42; TW4L = TW4F + 0.5; TDUSTF = WT("c16b", "touched")
TMARK = WT("c17", "box") - 0.05; TCHK4 = WT("c17", "checked")
TFLJ = CS("c17b") - 0.35; TJ = [WT("c17b", "all") + 0.16 * i for i in range(5)]; TFLF = CE("c17b") + 0.2; TF2 = [TFLF + 0.35, TFLF + 0.55]; FALL4 = 0.34
TPK = WT("c18", "takes") - 0.1; TSPL4 = WT("c18", "same"); TGONE = WT("c18", "last"); TREACH4 = TGONE + 0.75; TGFLY = CS("c19") - 0.25; TGL = TGFLY + 1.0
TOUTL = WT("c20", "reefund"); TLAB4 = WT("c20", "started")
TP0 = CE("c20") + 0.2; TPH0 = TP0 + 0.4; TW0 = TPH0 + 0.7; TW1 = TW0 + 0.6; TPH1 = TW1 + 0.45; TDIP = CUT[6] - 0.95
HOPS4 = [(x, 137.5, 52.0) for x in TH4] + [(CS("c16b") - 0.1, 0.0, 30.0), (CE("c16b") + 0.3, 0.0, 30.0), (TCHK4 + 0.5, 0.0, 26.0), (TREACH4, 0.0, 46.0), (TGL + 0.5, 0.0, 26.0), (TGL + 1.6, 0.0, 26.0), (TLAB4 + 0.5, 0.0, 24.0)]
assert TH4[1] + HOPD < TH4[2] and TH4[3] + HOPD < TPAT4 and TPAT4 + 0.7 < TGRAB4 and TW4L < CS("c16b") - 0.2 and TF2[1] + FALL4 < CUT[4] - 0.15 and TREACH4 + HOPD < CUT[5] - 0.3 and TGONE + 0.4 < TREACH4 and TREACH4 + HOPD < TGFLY and TGL + 2.5 < TOUTL and TPH1 + 0.3 < TDIP, "a beat does not fit (Friday)"
def dout4(t): return DOUT * E("out", (t - TYANK) / 0.42) if t >= TYANK else 0.0
def wx4(t): return hop_x(HOPS4[:4], -170.0, t) - dout4(t)
def lift4(t): return hop_l(HOPS4, t, WS4) + (24 * math.sin(math.pi * clamp((t - TYANK) / 0.42)) / WS4 if TYANK <= t < TOUTD else 0.0)
FAT4 = Track(1.15).to(TPK, 1.11, 0.3, "out")
def f2s(x, y): r = math.radians(FROT); dx, dy = (x - SCX) * FSC, (y - SCY) * FSC; return (FCX + dx * math.cos(r) - dy * math.sin(r), FCY + dx * math.sin(r) + dy * math.cos(r))
_r = random.Random(7); SPECK = [(_r.uniform(SX0 + 20, SX1 - 20), _r.uniform(SY0 + 20, SY1 - 20), _r.uniform(1.6, 3.8)) for _ in range(150)]
FALL = [(_r.uniform(-300, 300), _r.uniform(-200, 200), _r.uniform(-60, 60), _r.uniform(2, 4.5)) for _ in range(30)]; PUFF = [(_r.uniform(-1, 1), _r.uniform(-1, 0.4), _r.uniform(14, 30)) for _ in range(16)]
CLINE = "(c) If there are only two jobs total,"
def step_tag(c, n, title, y, a=1.0):
    c.drawRRect(RR(SX0 + 30, y - 19, SX0 + 124, y + 19, 6), F(NAVY, 255 * a)); L(c, f"Step {n}", SX0 + 77, y, 21, CREAM, MONT, 800, a=a); L(c, title, SX0 + 142, y, 26, NAVY, LORA, 700, "l", a=a)
def faint(c, x0, x1, y): c.drawLine(x0, y, x1, y, S(NAVY, 2.5, 90, dash=(4, 8)))
def w4(c, t):
    """the form of chapter 2 (Form W-4, 2024), drawn where chapter 2 drew it (the caller moves it): the same lines, the same check"""
    c.drawRect(R(SX0 + 10, SY0 + 14, SX1 + 10, SY1 + 14), F(NAVY, 34)); c.drawRect(R(SX0, SY0, SX1, SY1), F(PAPER2)); c.drawRect(R(SX0, SY0, SX1, SY1), S(NAVY, 5))
    L(c, "Form W-4", SX0 + 40, SY0 + 56, 46, NAVY, LORA, 700, "l"); L(c, "2024", SX1 - 40, SY0 + 58, 40, NAVY, ELITE, None, "r")
    L(c, "Employee's Withholding Certificate", SX0 + 40, SY0 + 100, 22, NAVY, LORA_I, 500, "l", a=0.7); c.drawLine(SX0 + 30, SY0 + 124, SX1 - 30, SY0 + 124, S(NAVY, 3))
    step_tag(c, 1, "Personal information", SY0 + 162); faint(c, SX0 + 142, SX1 - 60, SY0 + 200); faint(c, SX0 + 142, SX1 - 200, SY0 + 226)
    c.drawLine(SX0 + 30, SY0 + 250, SX1 - 30, SY0 + 250, S(NAVY, 2.5, 160)); step_tag(c, 2, "Multiple jobs or spouse works", SY0 + 290)
    if t >= TMARK: km = E("out", (t - TMARK) / 0.35); c.drawRect(R(SX0 + 28, SY0 + 384, SX0 + 28 + (SX1 - 30 - SX0 - 28) * km, SY0 + 468), F(GOLD, 110))
    for lab, y in (("(a)", SY0 + 332), ("(b)", SY0 + 366)): L(c, lab, SX0 + 44, y, 24, NAVY, LORA, 600, "l", a=0.45); faint(c, SX0 + 96, SX1 - 140, y + 6)
    L(c, CLINE, SX0 + 44, SY0 + 410, 26, NAVY, LORA, 600, "l"); L(c, "you may check this box.", SX0 + 88, SY0 + 444, 26, NAVY, LORA, 600, "l")
    c.drawLine(SX0 + 30, SY0 + 484, SX1 - 30, SY0 + 484, S(NAVY, 2.5, 160)); step_tag(c, 3, "Claim dependents", SY0 + 524, 0.45)
    kb = 1 + 0.4 * max(0.0, dmp(t - TCHK4, 3.0, 0.3)) + 0.25 * max(0.0, dmp(t - TDIP, 3.0, 0.3))
    c.save(); c.translate(CBX, CBY); c.scale(kb, kb); c.drawRect(R(-25, -25, 25, 25), F(WHITE)); c.drawRect(R(-25, -25, 25, 25), S(NAVY, 4))
    p = skia.Path(); p.moveTo(-17, 1); p.lineTo(-5, 15); p.lineTo(20, -18); c.drawPath(p, S(NAVY, 9)); c.restore()
    if t >= TCHK4: g = max(0.0, dmp(t - TCHK4, 1.2, 0.25)); c.drawCircle(CBX, CBY, 46, S(GOLD, 9, 220 * g))
    dl = 0.8 if t < TDUSTF else 0.8 - 0.6 * E("io", (t - TDUSTF) / 0.5)
    for x, y, r in SPECK: c.drawCircle(x, y, r, F(DUST, 150 * dl))
def sheet_pose(t):
    """(cx, cy, size, tilt) of the form: rising out of the drawer, flying, hanging"""
    sm = 0.16
    if t < TW4F: u = E("out", (t - TW4R) / 0.35); return (DXD, 600 - 200 * u, sm, -4 * u)
    if t < TW4L: u = E("io", (t - TW4F) / 0.5); p = flight((DXD, 400), (FCX, FCY), u, 60); return (p[0], p[1], sm + (FSC - sm) * u, -4 + (4 + FROT) * u)
    return (FCX, FCY, FSC * (1 + 0.025 * dmp(t - TW4L, 3.0, 0.3)), FROT + 0.6 * dmp(t - TDUSTF, 2.2, 0.25))
def chest(c, t):
    d = dout4(t)
    c.drawRect(R(CX0 + 8, CTOP + 10, CX1 + 8, CBOT + 4), F(NAVY, 30)); c.drawRect(R(CX0, CTOP, CX1, CBOT), F(WOOD)); c.drawRect(R(CX0, CTOP, CX1, CBOT), S(NAVY, 6))
    for x in (CX0 + 90, CX0 + 190): c.drawLine(x, CTOP + 30, x, CBOT - 30, S(WOODD, 2, 90))
    box(c, RR(CX0 - 18, CTOP - 22, CX1 + 18, CTOP + 2, 5), WOODD, 6)
    for x0, x1 in ((CX0 + 14, CX0 + 44), (CX1 - 44, CX1 - 14)): c.drawRect(R(x0, CBOT, x1, GY + 2), F(NAVY))
    if d > 0:                                                                     # the top drawer, pulled out: its side, the papers' edges
        y0, y1 = DRS[0]; c.drawRect(R(CX0 - d, y0 + 10, CX0, y1 - 4), F(WOODL)); c.drawRect(R(CX0 - d, y0 + 10, CX0, y1 - 4), S(NAVY, 4))
        for i in range(3): c.drawRect(R(CX0 - d + 10 + 4 * i, y0 + 1 + 3 * i, CX0 - 2, y0 + 4 + 3 * i), F(PAPER2)); c.drawLine(CX0 - d + 10 + 4 * i, y0 + 1 + 3 * i, CX0 - 2, y0 + 1 + 3 * i, S(NAVY, 1.5, 150))
    for i, (y0, y1) in enumerate(DRS):                                            # the fronts and their knobs
        dx = d if i == 0 else 0.0; c.drawRect(R(CX0 - 14 - dx, y0, CX0 + 4 - dx, y1), F(WOODD)); c.drawRect(R(CX0 - 14 - dx, y0, CX0 + 4 - dx, y1), S(NAVY, 5))
        ym = (y0 + y1) / 2; c.drawLine(CX0 - 14 - dx, ym, CX0 - 24 - dx, ym, S(NAVY, 5)); c.drawCircle(CX0 - 26 - dx, ym, 10, F(GOLD)); c.drawCircle(CX0 - 26 - dx, ym, 10, S(NAVY, 4))
def dusts(c, t):
    u = (t - TOUTD) / 0.9
    if 0 <= u < 1:                                                                # the drawer comes out in a puff
        for dx, dy, r in PUFF: c.drawCircle(CX0 - DOUT - 10 + dx * 110 * E("out", u), 520 + dy * 90 * E("out", u), r * (0.6 + 0.8 * u), F(DUST, 120 * (1 - u)))
    u = (t - TDUSTF) / 1.1
    if 0 <= u < 1:                                                                # nobody has touched it: the dust lets go
        for dx, dy, vx, r in FALL: c.drawCircle(FCX + dx * FSC + vx * u, FCY + dy * FSC + 380 * u * u, r, F(DUST, 190 * (1 - u)))
def cell_xy(first, d): r, q = divmod(first + d - 1, 7); return (CALX - 113 + q * 33 + 12.5, CALY + 92 + r * 37 + 13)
JAN, FEB = (4, 31), (0, 28)                                                       # 2027, weeks from Monday: January starts on a Friday, February on a Monday (figures.py: FRI_27)
SL_T = [(TJ[i], cell_xy(JAN[0], 1 + 7 * i)) for i in range(5)] + [(TF2[i], cell_xy(FEB[0], 5 + 7 * i)) for i in range(2)]   # the Fridays before this one: when each slip drops, and from which day
assert len(SL_T) == NPRE
def cal4(c, t):
    """the wall calendar of the cold open with its days: a Friday that has paid turns gold; today is circled"""
    jan = TFLJ + 0.15 <= t < TFLF + 0.15; first, days = JAN if jan else FEB; rows = (first + days + 6) // 7; hgt = 102 + rows * 37; fl = 1.0
    for t0 in (TFLJ, TFLF):
        if t0 <= t < t0 + 0.3: fl = abs(1 - 2 * E("io", (t - t0) / 0.3))
    gold = {1 + 7 * i: TJ[i] for i in range(5)} if jan else {5: TF2[0], 12: TF2[1], 19: TGL}
    c.save(); c.translate(CALX, CALY + 125); c.scale(max(0.03, fl), 1.0); c.translate(-CALX, -(CALY + 125)); x, y = CALX, CALY
    c.drawRRect(RR(x - 122, y + 12, x + 138, y + hgt + 12, 12), F(NAVY, 28)); box(c, RR(x - 130, y, x + 130, y + hgt, 12), WHITE, 7)
    c.save(); c.clipRRect(RR(x - 130, y, x + 130, y + hgt, 12), True); c.drawRect(R(x - 130, y, x + 130, y + 72), F(CORAL)); c.restore(); c.drawRRect(RR(x - 130, y, x + 130, y + hgt, 12), S(NAVY, 7))
    label(c, "JAN" if jan else "FEB", x, y + 37, 42, CREAM, 900)
    for d in range(1, days + 1):
        cx_, cy_ = cell_xy(first, d); g = gold.get(d); on = g is not None and t >= g; k = 1 + 0.5 * max(0.0, dmp(t - g, 3.0, 0.3)) if on else 1.0
        c.save(); c.translate(cx_, cy_); c.scale(k, k); c.drawRRect(RR(-12.5, -13, 12.5, 13, 5), F(GOLD if on else GRID))
        if on: c.drawRRect(RR(-12.5, -13, 12.5, 13, 5), S(NAVY, 2.5))
        c.restore()
    if not jan and t >= TFRI:                                                     # today: the third Friday of February
        cx_, cy_ = cell_xy(FEB[0], 19); kc = E("out", (t - TFRI) / 0.35); p = skia.Path(); p.addArc(R(cx_ - 22, cy_ - 22, cx_ + 22, cy_ + 22), -100, 359.5 * kc); c.drawPath(p, S(CORAL, 5))
    c.drawCircle(x - 78, y - 2, 10, F(NAVY)); c.drawCircle(x + 78, y - 2, 10, F(NAVY)); c.restore()
def n_pile(t): return sum(1 for t0, _ in SL_T if t >= t0 + FALL4) + (1 if t >= TGL else 0)
def pile4(c, t):
    """what the Fridays of 2027 have put above the line so far, a slip each, in an outline the size of this year's refund"""
    n = n_pile(t); yb = float(GY); x0, x1 = OX - OW / 2, OX + OW / 2
    if t >= TOUTL: ko = lin(t, TOUTL, TOUTL + 0.4); pu = max(0.0, dmp(t - TLAB4, 2.0, 0.3)); c.drawRect(R(x0 + 3, yb - OH, x1 - 3, yb - 3), F(GOLD, 20 * ko)); c.drawRect(R(x0 + 3, yb - OH, x1 - 3, yb - 3), S(DGOLD, 3.5 * (1 + 0.6 * pu), 210 * ko, dash=(10, 8)))
    if n:
        top = yb - n * SLH; c.drawRect(R(x0 + 6, top + 6, x1 + 6, yb + 4), F(NAVY, 36)); c.drawRect(R(x0, top, x1, yb), F(GOLD))
        for j in range(1, n): c.drawLine(x0 + 2, yb - j * SLH, x1 - 2, yb - j * SLH, S(DGOLD, 1.4, 190))
        c.drawRect(R(x0, top, x1, yb), S(NAVY, 3.5))
    for i, (t0, (xs, ys)) in enumerate(SL_T):                                     # a slip on its way down from its Friday
        u = (t - t0) / FALL4
        if 0 <= u < 1: w_ = 26 + (OW - 26) * E("in", u); xm = xs + (OX - xs) * u; ym = ys + (yb - (i + 0.5) * SLH - ys) * E("in", u); r_ = R(xm - w_ / 2, ym - 5, xm + w_ / 2, ym + 5); c.drawRect(r_, F(GOLD)); c.drawRect(r_, S(NAVY, 2.5))
    if t >= TLAB4: plate(c, "NEXT SPRING", OX, yb - OH + 36, 26, DGOLD, CREAM, pop(t, TLAB4, 0.22), 0, pad=14)
def gold_pos(t):
    """centre and size of the gold part of this Friday's piece: on the packet, pulled aside, out of reach, then over the chest to the pile"""
    sp = E("io", (t - TSPL4) / 0.4) if t >= TSPL4 else 0.0; bob = 4 * math.sin((t - TPK) * 3.1); up = 34 * E("io", (t - TREACH4) / 0.4) if t >= TREACH4 else 0.0
    g0 = (PKA[0] + 78 * sp, PKA[1] - HG4 / 2 - 8 * sp + bob - up)
    if t < TGFLY: return g0, PKW, HO4
    a = (PKA[0] + 78, PKA[1] - HG4 / 2 - 8 + 4 * math.sin((TGFLY - TPK) * 3.1) - 34); u = lin(t, TGFLY, TGL); b = (OX, GY - (NPRE + 0.5) * SLH)
    return flight(a, b, E("io", u), 170), PKW + (OW - PKW) * E("in", u), HO4 + (SLH - HO4) * E("in", u)
def packet4(c, t):
    """this Friday's piece comes out of Walt; the tax on the paycheck goes its way, what is too much goes to the pile"""
    if t < TPK or t >= TGL: return
    if t < TSPL4:
        u = E("out", (t - TPK) / 0.35); s = 0.4 + 0.6 * u; cy = 437 + (PKA[1] - 437) * u + (4 * math.sin((t - TPK) * 3.1) if t > TPK + 0.35 else 0.0); w, h = PKW * s, PKH * s; ho = h * HO4 / PKH
        c.drawRect(R(PKA[0] - w / 2, cy - h / 2, PKA[0] + w / 2, cy - h / 2 + ho), F(GOLD)); c.drawRect(R(PKA[0] - w / 2, cy - h / 2, PKA[0] + w / 2, cy - h / 2 + ho), S(NAVY, 4)); c.drawRect(R(PKA[0] - w / 2, cy - h / 2 + ho, PKA[0] + w / 2, cy + h / 2), F(GREEN)); c.drawRect(R(PKA[0] - w / 2, cy - h / 2 + ho, PKA[0] + w / 2, cy + h / 2), S(NAVY, 4))
        c.drawRect(R(PKA[0] - 16 * s, cy - h / 2 - 4, PKA[0] + 16 * s, cy + h / 2 + 4), F(PAPER2)); c.drawRect(R(PKA[0] - 16 * s, cy - h / 2 - 4, PKA[0] + 16 * s, cy + h / 2 + 4), S(NAVY, 3.5)); return
    sp = E("io", (t - TSPL4) / 0.4); ug = E("in", (t - TGONE) / 0.4) if t >= TGONE else 0.0; bob = 4 * math.sin((t - TPK) * 3.1)
    if ug < 1:                                                                    # the green part: payroll's, gone to the upper left
        gx, gy = PKA[0] - 26 * sp - 560 * ug, PKA[1] + HO4 / 2 + 8 * sp + bob * (1 - ug) - 330 * ug; c.save(); c.translate(gx, gy); c.rotate(-18 * ug)
        c.drawRect(R(-PKW / 2, -HG4 / 2, PKW / 2, HG4 / 2), F(GREEN)); c.drawRect(R(-PKW / 2, -HG4 / 2, PKW / 2, HG4 / 2), S(NAVY, 4)); c.restore()
    (gx, gy), w, h = gold_pos(t); c.drawRect(R(gx - w / 2, gy - h / 2, gx + w / 2, gy + h / 2), F(GOLD)); c.drawRect(R(gx - w / 2, gy - h / 2, gx + w / 2, gy + h / 2), S(NAVY, 4 if h > 12 else 2.5))
def ring(cx, cy, rx, ry, n, turns, sink=None):
    """a slow circle in the air above (cx, cy); with sink the tip comes down toward that point at the end"""
    out = []
    for i in range(n):
        u = i / (n - 1); q = -math.pi / 2 + 2 * math.pi * turns * u; k = 1 - 0.85 * u ** 3 if sink else 1.0; x, y = cx + rx * k * math.cos(q), cy + ry * k * math.sin(q)
        if sink: x, y = x + (sink[0] - cx) * u ** 3, y + (sink[1] - cy) * u ** 3
        out.append((x, y))
    return out
_bx = f2s(CBX, CBY); HOVC = (_bx[0] + 4, _bx[1] - 30)
NOTE = Note("…again?", (1410, 626), -4.0, 92)
PEN = Pencil(TP0).trace(ring(HOVC[0], HOVC[1], 22, 9, 40, 1.0), TPH0, TPH0 + 0.6).write(NOTE, TW0, TW1).trace(ring(HOVC[0], HOVC[1], 22, 9, 140, 1.75, sink=(_bx[0] + 4, _bx[1] - 6)), TPH1, CUT[6] + 0.02)
def s_friday(c, t):
    ground(c); cal4(c, t); pile4(c, t); chest(c, t)
    if t >= TW4R: cx, cy, s, rot = sheet_pose(t); c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(s, s); c.translate(-SCX, -SCY); w4(c, t); c.restore()
    dusts(c, t); packet4(c, t)
    x = wx4(t); P = A.params(t, fat=FAT4(t), bills=0, lift=lift4(t)); bx, by = in_top(x, WY4, WS4, P); stack(c, bx, by, SW4, SH4); walt(c, x, WY4, WS4, P)
    NOTE.draw(c, lin(t, TW0, TW1)); PEN.draw(c, t, ang=22)

# ================================================================== 7. RECEIPT No. 2
W6X, W6Y, W6S = 480.0, 890.0, 0.8; SW6, SH6 = BS * W6S * BRW, BS * W6S * BRH; TS6 = CUT[6]
TREC = WT("c21", "receipt") - 0.05; TNEXT = WT("c22", "next") - 0.05; TANAT = WT("c22", "anatomy") - 0.08; TCARD = WT("c22", "credit") - 0.08; TSTAMP6 = CE("c22") + 0.4
RC = Receipt(x0=900.0, x1=1690.0, y1=918.0, top=34)
def src(i, note=None): s = FG.sources[i].receipt; return f"{s} · {note}" if note else s
ROWS_A = [("WITHHELD, 52 PAYCHECKS", FG.text("paid_wages", 2), src("irs-p15t-2026", "W-4 Step 2 box checked")), (f"WITHHELD, {FG.text('bonus')} BONUS", FG.text("bonus_wh", 2), src("irs-p15-2026", "flat " + FG.text("supp_rate"))),
          ("THE YEAR'S TAX", FG.text("tax", 2, sign="−"), src("irs-ir-2025-103"))]
# "rounded each week": 52 of these are a cent less than the year's line above, because payroll rounds every week
ROWS_B = [("EXTRA WITHHELD, EACH FRIDAY", FG.text("extra_wk", 2), src("irs-p15t-2026", "rounded each week")), ("AVERAGE REFUND, 2026 SEASON", FG.text("avg_refund", 0), src("irs-season")), ("LARGEST EARNED INCOME CREDIT", FG.text("eitc_max", 0), src("irs-eitc")),
          ("E-FILED REFUND: LESS THAN", f"{int(FG['refund_days'])} days", src("irs-ir-2025-94")), ("TIME TO CLAIM A REFUND", f"{int(FG['claim_years'])} years", src("irs-claim"))]
assert abs(FG["paid_wages"] + FG["bonus_wh"] - FG["tax"] - REFV) < 0.005, "the receipt does not add up"
for _l, _a, _s in ROWS_A + ROWS_B: assert T(_l, 31, NAVY, ELITE).width() + T(_a, 31, NAVY, ELITE).width() < 790 - 88 - 6 and T(_s, 22, NAVY, ELITE).width() < 790 - 74 - 30, ("a receipt line is too long", _l, _s)
TITA = [WT("c21", "numbers") - 0.25 + 0.42 * i for i in range(len(ROWS_A))]; TTOT = TITA[-1] + 0.5; TITB = [TTOT + 0.95 + 0.42 * i for i in range(len(ROWS_B))]; TFOOT = TITB[-1] + 0.5; TBAR = TFOOT + 0.5
RC.c("WALLET ANATOMY", 46, TS6 + 0.10, after=47).c("RECEIPT No. 2", 30, TS6 + 0.26, after=35).c("THE ANATOMY OF A TAX REFUND", 26, TS6 + 0.42, after=25).rule(TS6 + 0.56, after=33)
RC.items(ROWS_A, TITA, after=56); RC.skip(-6).rule(TTOT - 0.1, after=36).total("OVERPAID: THE REFUND", FG.text("refund", 2), TTOT, after=38)
RC.sub("ONE CHECKBOX, 52 FRIDAYS", FG.text("cb_over", 2), TTOT + 0.24, after=26).sub("ONE FLAT STAMP", FG.text("bonus_over", 2), TTOT + 0.40, after=28).rule(TTOT + 0.56, after=30)
RC.items(ROWS_B, TITB, after=56); RC.skip(-6).rule(TFOOT - 0.1, after=28).c("EVERY NUMBER OPENED AT ITS SOURCE", 23, TFOOT, after=27).c("9–14 DEC 2026 · DRAWN IN CODE", 23, TFOOT + 0.14, after=27)
RC.c("SIMPLIFIED EXAMPLE · NOT TAX ADVICE", 23, TFOOT + 0.28, a=0.75, after=34).bar(TBAR).stamp_at(TSTAMP6, "CHECKED")
assert TBAR + 0.3 < CS("c22") - 0.3 and TSTAMP6 + 2.0 < DUR, "a beat does not fit (the receipt)"
HOPS6 = [(TBAR + 0.45, 0.0, 30.0), (TSTAMP6 + 0.5, 0.0, 36.0), (TSTAMP6 + 2.3, 0.0, 28.0)]
def s_receipt(c, t):
    ground(c); RC.draw(c, t)
    kn = pop(t, TNEXT, 0.22)
    if kn > 0: plate(c, "NEXT", W6X, 142, 26, TEAL, CREAM, kn, -3, pad=13)
    ks = stamp(t, TANAT, 0.18)
    if ks > 0: plate(c, "THE ANATOMY OF", W6X, 208, 36, NAVY, CREAM, ks, -2, pad=16)
    ks = stamp(t, TCARD, 0.18)
    if ks > 0: plate(c, "A CREDIT CARD BILL", W6X, 290, 50, CORAL, CREAM, ks, -2, pad=20)
    P = A.params(t, fat=FAT4(TS6), bills=0, lift=hop_l(HOPS6, t, W6S)); bx, by = in_top(W6X, W6Y, W6S, P); stack(c, bx, by, SW6, SH6); walt(c, W6X, W6Y, W6S, P)

# ================================================================== Walt's acting (one Actor; a cut() at every scene change)
REST_L, REST_R, UP_L, UP_R, HUG_L, HUG_R = (-196, -76), (196, -76), (-100, -385), (100, -385), (-150, -108), (150, -108)
A = Actor("neutral", (0.0, 0.5), (-140, -12), (140, -12))
A.cut(0.0, "neutral", (0.0, 0.5), 0.0, 0.0, (-140, -12), (140, -12))
A.face(TI, "surprised", 0.1); A.look.to(TI, (0.0, -0.1), 0.08, "out"); A.brow.to(TI, 1.0, 0.12); A.arms(TI, (-240, -250), (240, -250), 0.3, "back", 0.05, 0.03); A.kick("sq", TI, 1.8).kick("tab", TI, 7)
A.look.to(TI + 0.62, (0.0, -1.0), 0.14, "out"); A.arms(TI + 0.8, REST_L, REST_R, 0.45); A.brow.to(TI + 0.8, 0.3, 0.3)
A.look.to(TFEB, (0.9, -0.55), 0.14, "out"); A.turn.to(TFEB, 0.4, 0.4); A.face(TFEB + 0.1, "think", 0.3); A.kick("tab", TFEB + 0.1, 3)
A.turn.to(CS("c2") - 0.1, 0.0, 0.4); A.look.to(CS("c2") - 0.1, (0.0, 0.9), 0.3, "io"); A.arms(TTHIN - 0.15, HUG_L, HUG_R, 0.3); A.face(TTHIN, "neutral", 0.3, br=0.6)
A.arms(TTHIN + 0.2, (-162, -124), (162, -124), 0.16, "out", 0.0, 0.0); A.arms(TTHIN + 0.4, (-150, -106), (150, -106), 0.16, "io", 0.0, 0.0); A.kick("sq", TTHIN + 0.38, 0.6)
A.face(TWASNT, "joy", 0.2); A.kick("sq", TWASNT + 0.02, 1.2).kick("lift", TWASNT + 0.02, 5).kick("tab", TWASNT, 4); A.look.to(TWASNT, (0.0, 0.02), 0.14, "out"); A.arms(TWASNT + 0.45, REST_L, REST_R, 0.45)
A.look.to(TSAME - 0.1, (0.15, -1.0), 0.14, "out"); A.face(TSAME, "think", 0.3); A.kick("lift", TSAME + 0.05, 4); A.face(TREACH - 0.25, "smug", 0.3)
A.arms(TREACH, R=GRAB1, dur=0.3, lead="R"); A.look.to(TREACH, (0.5, -1.0), 0.14, "out")
A.arms(TPULL, R=HOLD1, dur=0.45, lead="R", arc=0.1); A.kick("sq", TPULL + 0.12, -1.2).kick("tab", TPULL + 0.12, -5); A.look.to(TPULL + 0.08, (0.95, -0.35), 0.4, "io"); A.turn.to(TPULL + 0.1, 0.45, 0.4)
A.arms(TTOSS - 0.16, R=(214, -214), dur=0.16, ez="out", lead="R"); A.arms(TTOSS, R=(246, -96), dur=0.2, ez="out", lead="R"); A.kick("sq", TTOSS + 0.02, 0.8); A.look.to(TTOSS + 0.05, (0.98, 0.45), 0.5, "io")
A.arms(TTOSS + 0.4, R=REST_R, dur=0.4, lead="R"); A.kick("sq", TFLOOR, 0.7).kick("tab", TFLOOR, 3); A.face(TFLOOR + 0.05, "aha", 0.22)
# the band
A.cut(CUT[1], "smug", (0.9, 0.35), 0.45, 0.0)
A.pdirR.to(TPOKE - 0.05, 40.0, 0.01); A.arms(TPOKE, R=(269, -58), dur=0.3, lead="R"); A.gesture(TPOKE + 0.05, "pointR", 1.0, 0.25); A.kick("tab", TPOKE + 0.3, 2.5)
A.face(TSNAP + 0.02, "surprised", 0.1); A.kick("sq", TSNAP, 1.2).kick("tab", TSNAP, 5); A.gesture(TSNAP + 0.05, "pointR", 0.0, 0.2); A.arms(TSNAP + 0.05, R=(215, -190), dur=0.25, ez="back", lead="R")
A.arms(TSNAP + 0.6, R=REST_R, dur=0.45, lead="R"); A.look.to(TSL0, (0.9, 0.1), 0.14, "out"); A.look.to(TSL0 + 0.12, (0.98, 0.55), 0.5, "io"); A.face(TSL1 + 0.05, "think", 0.3); A.kick("sq", TSL1, 0.6)
A.look.to(T3650A - 0.1, (0.85, -0.25), 0.14, "out"); A.face(T3650A + 0.2, "aha", 0.22)
for _i in range(4): A.kick("tab", T3650A + 0.45 * _i, 2.2)
A.kick("sq", T3650B, 0.9); A.face(T3650B + 0.05, "joy", 0.2); A.face(TCBX, "think", 0.3); A.kick("sq", TCBX + 0.05, 0.6); A.look.to(TCBX, (0.8, -0.55), 0.14, "out")
A.look.to(T200 - 0.1, (0.98, 0.3), 0.14, "out"); A.turn.to(T200 - 0.1, 0.5, 0.4); A.face(T200 + 0.1, "neutral", 0.3, br=0.6); A.kick("sq", T200 + 0.05, 0.7).kick("tab", T200 + 0.05, 3); A.kick("sq", TSTP + 0.05, 0.7); A.face(TSTP + 0.1, "think", 0.3)
A.turn.to(TCHK3, 0.0, 0.35); A.look.to(TCHK3, (0.0, -0.9), 0.14, "out"); A.kick("sq", TCHK3 + HOPD, 0.6); A.arms(T3RD - 0.15, UP_L, UP_R, 0.35, "io", 0.06); A.face(T3RD, "think", 0.3)
A.kick("sq", T3RD + 0.3, -1.0).kick("sq", T3RD + 0.55, -1.0); A.kick("tab", T3RD + 0.3, 5).kick("tab", T3RD + 0.55, -5)
A.arms(TNONE, (-232, -150), (232, -150), 0.4, "io"); A.look.to(TNONE, (0.0, 0.03), 0.14, "out"); A.face(TNONE + 0.05, "neutral", 0.25, br=0.8); A.kick("sq", TNONE + 0.3, 0.5)
A.arms(TBACK2, REST_L, REST_R, 0.4); A.kick("sq", TBACK2 + HOPD, 0.6); A.face(TBACK2 + 0.1, "happy", 0.25)
A.look.to(TONE2, (0.8, -0.35), 0.14, "out"); A.turn.to(TONE2, 0.4, 0.35); A.kick("sq", TONE2 + HOPD, 0.6).kick("tab", TONE2, 3)      # he counts them: one,
A.look.to(TTWO2, (0.98, 0.45), 0.14, "out"); A.kick("sq", TTWO2 + HOPD, 0.6).kick("tab", TTWO2, 3); A.face(TTWO2 + 0.3, "smug", 0.25)   # two
# the plate
A.cut(CUT[2], "happy", (-0.8, -0.5), -0.5, 0.2)
A.kick("sq", TPL + 0.47, 0.9); A.look.to(TPL + 0.5, (-0.9, -0.1), 0.25, "io"); A.brow.to(TPL + 0.6, 0.0, 0.3)
A.pdirL.to(TGLP - 0.45, 192.0, 0.01); A.arms(TGLP - 0.4, L=(-236, -180), dur=0.4); A.gesture(TGLP - 0.1, "pointL", 1.0, 0.25); A.face(TGLP, "aha", 0.22)
A.arms(TPIECE - 0.1, L=(-250, -176), dur=0.18, ez="out"); A.arms(TPIECE + 0.14, L=(-236, -180), dur=0.2); A.look.to(TSTK, (-0.95, -0.35), 0.14, "out"); A.kick("sq", TTWO, 0.7); A.face(TTWO + 0.05, "surprised", 0.16, br=0.6)
A.face(TTALL, "think", 0.3); A.kick("tab", TTALL, 2.5).kick("tab", TSLIM, 2.5); A.look.to(TSLIM, (-0.95, -0.6), 0.14, "out"); A.kick("sq", TSCALE + 0.25, 0.7); A.face(TSCALE + 0.3, "happy", 0.25); A.look.to(TSCALE + 0.2, (-0.9, 0.25), 0.14, "out")
A.gesture(CS("c10") - 0.35, "pointL", 0.0, 0.2); A.arms(CS("c10") - 0.25, L=REST_L, dur=0.4); A.look.to(TTAXP - 0.2, (-0.98, 0.05), 0.14, "out"); A.face(TTAXP, "neutral", 0.3, br=0.5); A.kick("sq", TTAXP + 0.05, 0.6)
A.look.to(TUNPIN, (-0.9, -0.3), 0.14, "out"); A.face(TUNPIN + 0.1, "surprised", 0.16); A.arms(TFLYW + 0.1, (-150, -330), (150, -330), 0.4, "io", 0.06); A.look.to(TFLYW + 0.1, (-0.5, -0.9), 0.4, "io")
A.kick("sq", TINW, 1.6).kick("tab", TINW, 6); A.face(TINW + 0.04, "joy", 0.2); A.arms(TINW + 0.35, REST_L, REST_R, 0.45); A.look.to(TINW + 0.4, (0.0, 0.02), 0.14, "out"); A.turn.to(TINW + 0.4, 0.0, 0.4)
A.turn.to(CS("c12"), -0.5, 0.4); A.look.to(CS("c12"), (-0.95, -0.2), 0.14, "out"); A.face(CS("c12") + 0.2, "think", 0.3)
A.face(TLEAVE + 0.1, "worried", 0.22, br=0.7); A.arms(TLEAVE + 0.15, UP_L, UP_R, 0.3, "out", 0.05); A.tremble.to(TLEAVE + 0.3, 0.3, 0.3); A.kick("sq", TLEAVE + 0.42, -0.8)
A.turn.to(TLEAVE + 2.25, -0.15, 0.22); A.turn.to(TLEAVE + 2.5, -0.5, 0.22); A.kick("sq", TLEAVE + 2.6, -0.6)
A.tremble.to(THOME - 0.1, 0.0, 0.2); A.face(THOME, "joy", 0.22); A.arms(THOME + 0.1, REST_L, REST_R, 0.45); A.kick("sq", THOME + 0.05, 1.0).kick("lift", THOME + 0.05, 4); A.turn.to(THOME, 0.0, 0.4); A.look.to(THOME, (0.0, 0.02), 0.14, "out")
A.arms(TFULL - 0.5, HUG_L, HUG_R, 0.3); A.arms(TFULL - 0.08, (-162, -124), (162, -124), 0.16, "out", 0.0, 0.0); A.arms(TFULL + 0.12, (-150, -106), (150, -106), 0.16, "io", 0.0, 0.0); A.kick("sq", TFULL + 0.1, 0.8).kick("lift", TFULL + 0.1, 4)
A.face(TFULL, "smug", 0.3); A.arms(TPAT3, (-162, -124), (162, -124), 0.14, "out", 0.0, 0.0); A.arms(TPAT3 + 0.16, REST_L, REST_R, 0.3); A.kick("sq", TPAT3 + 0.12, 0.7)
for _t, _, _ in HOPS3: A.kick("sq", _t + HOPD, 0.6)
A.look.to(HOPS3[-2][0], (0.6, -0.2), 0.14, "out"); A.face(HOPS3[-2][0] + 0.1, "happy", 0.25)
# Friday: walking in
A.cut(CUT[3], "smug", (0.9, -0.3), 0.45, 0.2)
for _t in TH4: A.kick("sq", _t + HOPD, 0.8).kick("lift", _t + HOPD, 4)
A.look.to(TFRI, (0.98, -0.6), 0.14, "out"); A.face(TFRI + 0.1, "happy", 0.25); A.arms(TH4[2] - 0.2, L=(-205, -212), dur=0.4); A.gesture(TH4[2] + 0.1, "thumbL", 1.0); A.face(TH4[2] + 0.1, "joy", 0.2); A.look.to(TH4[2], (0.0, 0.02), 0.14, "out"); A.turn.to(TH4[2], 0.0, 0.4)
A.gesture(TPAT4 - 0.15, "thumbL", 0.0, 0.2); A.arms(TPAT4, HUG_L, HUG_R, 0.3); A.arms(TPAT4 + 0.36, (-162, -124), (162, -124), 0.14, "out", 0.0, 0.0); A.arms(TPAT4 + 0.52, (-150, -106), (150, -106), 0.16, "io", 0.0, 0.0); A.kick("sq", TPAT4 + 0.5, 0.8).kick("lift", TPAT4 + 0.5, 4); A.face(TPAT4 + 0.3, "smug", 0.3)
A.arms(TGRAB4 - 0.05, L=REST_L, dur=0.35); A.arms(TGRAB4, R=HKNOB, dur=0.4, lead="R"); A.look.to(TGRAB4, (0.9, 0.1), 0.14, "out"); A.turn.to(TGRAB4, 0.45, 0.4); A.face(TGRAB4 + 0.1, "think", 0.3)
A.kick("sq", TYANK, -1.0); A.face(TYANK + 0.05, "surprised", 0.14, br=0.6); A.kick("sq", TOUTD, 1.0).kick("tab", TOUTD, 5); A.look.to(TW4R, (0.85, -0.2), 0.14, "out"); A.look.to(TW4F, (0.98, -0.6), 0.45, "io")
A.arms(TW4F - 0.05, R=REST_R, dur=0.45, lead="R"); A.face(TW4L, "think", 0.3); A.kick("sq", TW4L + 0.02, 0.6)
A.kick("sq", CS("c16b") - 0.1 + HOPD, 0.6); A.face(TDUSTF, "neutral", 0.3, br=0.7); A.look.to(TDUSTF + 0.15, (0.98, -0.1), 0.6, "io"); A.kick("sq", CE("c16b") + 0.3 + HOPD, 0.6); A.look.to(CE("c16b") + 0.3, (0.98, -0.55), 0.14, "out")
# the box
A.kick("tab", TMARK, 2.5); A.face(TCHK4 + 0.05, "surprised", 0.14, br=0.7); A.kick("sq", TCHK4 + 0.03, -1.0); A.face(TCHK4 + 0.55, "worried", 0.25); A.kick("sq", TCHK4 + 0.5 + HOPD, 0.5)
A.look.to(TFLJ, (0.98, -0.85), 0.14, "out"); A.brow.to(TFLJ, 0.6, 0.3)
for _t in TJ: A.kick("tab", _t, 2.4)
A.look.to(TJ[0] + 0.1, (0.98, 0.5), TJ[-1] - TJ[0] + 0.4, "io"); A.look.to(TFLF, (0.98, -0.85), 0.14, "out"); A.look.to(TF2[0] + 0.1, (0.98, 0.5), 0.5, "io"); A.kick("tab", TF2[0], 2.4).kick("tab", TF2[1], 2.4)
# payroll, close
A.cut(CUT[4], "worried", (0.95, 0.4), 0.45, 0.4)
A.look.to(TPK, (0.0, -1.0), 0.12, "out"); A.turn.to(TPK, 0.0, 0.3); A.face(TPK + 0.05, "surprised", 0.14, br=0.8); A.kick("sq", TPK + 0.02, -1.3).kick("tab", TPK, -6); A.arms(TPK + 0.22, (-120, -395), (120, -395), 0.3, "out", 0.05); A.tremble.to(TPK + 0.5, 0.25, 0.3)
A.look.to(TSPL4, (0.25, -1.0), 0.14, "out"); A.face(TSPL4 + 0.1, "worried", 0.25, br=0.8); A.look.to(TGONE, (-0.6, -1.0), 0.14, "out"); A.look.to(TGONE + 0.12, (-0.98, -0.8), 0.3, "io"); A.tremble.to(TGONE + 0.4, 0.0, 0.3)
A.look.to(TREACH4 - 0.2, (0.4, -1.0), 0.14, "out"); A.arms(TREACH4 - 0.1, L=REST_L, R=(132, -392), dur=0.3, ez="out", lead="R"); A.kick("sq", TREACH4 + HOPD, 0.8); A.arms(TREACH4 + 0.55, R=REST_R, dur=0.45, lead="R"); A.face(TREACH4 + 0.6, "worried", 0.3)
# the pile, wide
A.cut(CUT[5], "worried", (0.45, -1.0), 0.0, 0.5)
A.look.to(TGFLY, (0.55, -1.0), 0.12, "out"); A.look.to(TGFLY + 0.1, (0.98, 0.5), 0.85, "io"); A.turn.to(TGFLY + 0.1, 0.5, 0.6); A.kick("tab", TGL, 3); A.kick("sq", TGL + 0.5 + HOPD, 0.5); A.face(TGL + 0.1, "neutral", 0.3, br=0.4)
A.look.to(TGL + 1.2, (0.0, -1.0), 0.14, "out"); A.turn.to(TGL + 1.2, 0.0, 0.4); A.arms(TGL + 1.25, (-120, -395), (120, -395), 0.3, "out", 0.05); A.kick("sq", TGL + 1.6 + HOPD, 0.5); A.arms(TGL + 2.05, REST_L, REST_R, 0.4)
A.look.to(TOUTL - 0.1, (0.98, 0.5), 0.14, "out"); A.turn.to(TOUTL - 0.1, 0.5, 0.4); A.face(TOUTL + 0.15, "surprised", 0.16, br=0.6); A.kick("sq", TOUTL + 0.1, 0.6); A.face(TLAB4 + 0.2, "worried", 0.3); A.kick("sq", TLAB4 + 0.5 + HOPD, 0.5); A.brow.to(TLAB4 + 0.2, 0.8, 0.3)
A.look.to(TP0 + 0.15, (0.98, -0.2), 0.14, "out"); A.look.to(TPH0, (0.95, -0.45), 0.3, "io"); A.face(TPH0 + 0.1, "think", 0.3); A.look.to(TW0, (0.98, 0.15), 0.16, "out"); A.look.to(TW0 + 0.1, (0.98, 0.25), 0.5, "io")
A.look.to(TW1 + 0.25, (0.0, 0.03), 0.14, "out"); A.turn.to(TW1 + 0.25, 0.0, 0.4); A.arms(TW1 + 0.3, (-226, -140), (200, -150), 0.4, "io"); A.face(TW1 + 0.3, "neutral", 0.25, br=0.9); A.kick("sq", TW1 + 0.65, 0.5)
A.look.to(TDIP - 0.2, (0.95, -0.45), 0.14, "out"); A.turn.to(TDIP - 0.2, 0.5, 0.4); A.arms(TDIP - 0.15, REST_L, REST_R, 0.4); A.face(TDIP + 0.1, "surprised", 0.2, br=0.8); A.tremble.to(TDIP + 0.2, 0.3, 0.3); A.kick("sq", TDIP + 0.35, -0.6)
# the receipt
A.cut(CUT[6], "happy", (0.9, -0.9), 0.5, 0.2)
A.look.to(TS6 + 0.2, (0.9, -0.85), 0.2, "io"); A.look.to(TITA[0] - 0.4, (0.9, -0.5), 0.14, "out"); A.look.to(TITA[0] - 0.3, (0.9, 0.35), TFOOT - TITA[0] + 0.3, "lin"); A.face(TREC, "smug", 0.3)
A.pdirR.to(TREC - 0.4, -18.0, 0.01); A.arms(TREC - 0.3, R=(205, -230), dur=0.45, lead="R"); A.gesture(TREC - 0.05, "pointR", 1.0); A.kick("sq", TREC, 0.8)
for _t in TITA + TITB: A.kick("tab", _t, 1.8)
A.kick("sq", TTOT + 0.1, 1.0).kick("lift", TTOT + 0.1, 5); A.face(TTOT + 0.1, "joy", 0.22); A.face(TTOT + 0.8, "happy", 0.3)
A.gesture(TFOOT, "pointR", 0.0, 0.2); A.arms(TFOOT + 0.1, R=REST_R, dur=0.45, lead="R"); A.kick("sq", TBAR + 0.45 + HOPD, 0.6); A.face(TBAR + 0.2, "smug", 0.3)
A.look.to(TNEXT, (0.0, -0.98), 0.14, "out"); A.turn.to(TNEXT, 0.0, 0.45); A.face(TNEXT + 0.2, "surprised", 0.18, br=0.4); A.kick("sq", TANAT + 0.05, -0.8); A.kick("sq", TCARD + 0.05, -1.2).kick("lift", TCARD + 0.05, -6); A.face(TCARD + 0.25, "worried", 0.25, br=0.6)
A.look.to(TSTAMP6 - 0.15, (0.9, 0.6), 0.14, "out"); A.turn.to(TSTAMP6 - 0.1, 0.5, 0.4); A.kick("sq", TSTAMP6 + 0.05, 1.3).kick("lift", TSTAMP6 + 0.05, 6); A.face(TSTAMP6 + 0.1, "joy", 0.22); A.kick("sq", TSTAMP6 + 0.5 + HOPD, 0.7)
A.look.to(TSTAMP6 + 1.0, (0.0, 0.02), 0.14, "out"); A.turn.to(TSTAMP6 + 1.05, 0.0, 0.45); A.arms(TSTAMP6 + 1.0, R=(205, -212), dur=0.45, lead="R"); A.gesture(TSTAMP6 + 1.25, "thumbR", 1.0); A.face(TSTAMP6 + 1.1, "smug", 0.3); A.kick("sq", TSTAMP6 + 1.4, 0.7)
A.kick("sq", TSTAMP6 + 2.3 + HOPD, 0.6); A.face(TSTAMP6 + 2.4, "happy", 0.3)
A.blinks = [TI + 1.02, TFEB + 0.7, TTHIN + 0.75, TWASNT + 0.7, TSAME + 0.5, TPULL + 0.65, TFLOOR + 0.35, CUT[1] + 0.3, TSNAP + 0.45, TSL1 + 0.4, T3650A + 1.2, TCBX + 0.5, T200 + 0.75, TSTP + 0.6, T3RD + 0.9, TNONE + 0.7, TONE2 + 0.4, TTWO2 + 0.25,
            CUT[2] + 0.9, TGLP + 0.5, TTWO + 0.6, TSLIM + 0.5, TSCALE + 0.9, TTAXP + 0.7, TINW + 0.6, CS("c12") + 0.6, TLEAVE + 1.0, THOME + 0.6, TFULL + 0.7,
            CUT[3] + 0.9, TFRI + 0.6, TH4[3] + 0.6, TPAT4 + 0.9, TOUTD + 0.5, TW4L + 0.5, TDUSTF + 0.8, TMARK + 0.3, TCHK4 + 0.9, TJ[-1] + 0.5, CUT[4] + 0.35, TPK + 0.9, TGONE + 0.6, TREACH4 + 0.9, TGL + 0.4, TLAB4 + 0.9, TPH0 + 0.5, TW1 + 0.9,
            CUT[6] + 0.6, TITA[-1] + 0.3, TTOT + 0.6, TITB[2] + 0.2, TFOOT + 0.6, TNEXT + 0.6, TCARD + 0.9, TSTAMP6 + 0.6, TSTAMP6 + 1.9, TSTAMP6 + 3.0]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
SCENES = [s_land, s_band, s_plate, s_friday, s_friday, s_friday, s_receipt]
ZOOM = [(1.0, W / 2, 560), (1.0, W / 2, 560), (1.0, W / 2, 560), (1.0, W / 2, 560), (1.35, 60, 400), (1.0, W / 2, 560), (1.0, W / 2, 560)]
CHIPS = [(0.9, CS("c3") - 0.1, f"Walt's example: tax year 2026 · e-filed at the end of January 2027 · the refund in less than {int(FG['refund_days'])} days"),
         (T3650A, CS("c6") - 0.1, f"{FG.sources['irs-p15t-2026'].chip} · {FG.sources['irs-fw4'].chip} · chapter 2 · exact amounts: on the receipt"),
         (T200, CS("c7") - 0.1, f"{FG.sources['irs-p15-2026'].chip}: a flat {FG.text('supp_rate')} on a bonus · chapter 3"),
         (TPL + 0.6, CS("c10") - 0.1, "Fig. 2, to scale, from Walt's example · the exact amounts: on the receipt"),
         (TTAXP - 0.3, CS("c12") - 0.1, f"{FG.sources['irs-f1040-2026'].chip}, line 24c: the tax · the same whatever payroll withheld"),
         (CS("c12"), CS("c13") - 0.1, f"{FG.sources['irs-f1040-2026'].chip}, line 36: “applied to your 2027 estimated tax”"),
         (CS("c13"), CUT[3] - 0.05, f"{FG.sources['irs-f1040-2026'].chip}, line 35a: the part of line 34 that is sent back as the refund"),
         (CUT[3] + 0.5, TGRAB4, "Walt's example: paid every Friday · here, the third Friday of February 2027"),
         (TW4L, TMARK - 0.1, f"{FG.sources['irs-w4-faq'].chip}: payroll keeps using the most recent Form W-4 it was given"),
         (TMARK, CS("c17b") - 0.1, f"{FG.sources['irs-fw4'].chip} · the form of chapter 2, dated 2024"),
         (CS("c17b"), CUT[4] - 0.05, "Example: the same pay and the same Form W-4 since New Year · a payday every Friday"),
         (TPK, CUT[5] - 0.05, f"{FG.sources['irs-p15t-2027'].chip}, Step 2 checkbox table · the same weekly pay as in 2026"),
         (TOUTL - 0.2, CUT[6] - 0.05, f"If nothing changes: withheld above the 2027 tax ({FG.sources['irs-ir-2026-133'].chip}) · slips to scale"),
         (TS6 + 0.7, TNEXT - 0.2, "Opened 9–14 Dec 2026 · sources: in the description", "l")]
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    # 1. the landing
    P_(0.04, "whoosh"); P_(TI, "thud"); P_(TI + 0.8, "whoosh"); P_(TI + 1.22, "step"); P_(TFEB + 0.1, "tick"); P_(TTHIN - 0.15, "whoosh"); P_(TTHIN + 0.38, "step"); P_(TWASNT + 0.02, "thud"); P_(TWASNT + 0.3, "sparkle")
    P_(TSAME, "tick"); P_(TREACH, "whoosh"); P_(TPULL, "zip"); P_(TPULL + 0.45, "step"); P_(TTOSS, "whoosh"); P_(TFLOOR, "thud"); P_(TFLOOR + 0.2, "tick"); P_(TFLOOR + 0.38, "tick")
    # 2. the band
    P_(TPOKE, "whoosh"); P_(TPOKE + 0.3, "tick"); P_(TSNAP, "pop"); P_(TSNAP + 0.03, "zip"); P_(TSNAP + 0.3, "whoosh"); P_(TSL0, "whoosh"); P_(TSL1, "thud"); P_(TSL1 + 0.22, "tick")
    P_(T3650A); [P_(T3650A + 0.12 + (T3650B - T3650A - 0.12) * i / 9, "tick") for i in range(9)]; P_(T3650B, "thud"); P_(TCBX, "zip"); P_(TCBX + 0.2); P_(T200, "thud"); P_(T200 + 0.3, "tick"); P_(TSTP, "thud"); P_(TSTP + 0.2, "tick")
    P_(TCHK3, "step"); P_(TCHK3 + HOPD, "step"); P_(T3RD - 0.15, "whoosh"); P_(T3RD + 0.3, "tick"); P_(T3RD + 0.55, "tick"); P_(TNONE, "whoosh"); P_(TNONE + 0.4, "step"); P_(TBACK2, "whoosh"); P_(TBACK2 + HOPD, "step")
    P_(TONE2); P_(TONE2 + HOPD, "step"); P_(TTWO2); P_(TTWO2 + HOPD, "step")
    # 3. the plate
    P_(TPL + 0.47, "thud"); P_(TPL + 0.82, "tick"); P_(TGLP - 0.4, "whoosh"); P_(TGLP, "zip"); P_(TGLP + 0.55, "tick"); P_(TSTK); P_(TPIECE, "tick"); P_(TTWO, "zip"); P_(TTWO + 0.3); P_(TTALL, "tick"); P_(TTALL + 0.2, "tick"); P_(TSLIM, "tick"); P_(TSLIM + 0.2, "tick")
    P_(TSCALE, "zip"); P_(TSCALE + 0.25, "thud"); P_(CS("c10") - 0.25, "whoosh"); P_(TTAXP, "zip"); P_(TTAXP + 0.5); P_(TTAXP + 0.75, "tick"); P_(TUNPIN); P_(TUNPIN + 0.18, "tick"); P_(TFLYW, "whoosh"); P_(TINW, "thud"); P_(TINW + 0.12, "step"); P_(TINW + 0.5, "sparkle")
    P_(CS("c12"), "tick"); P_(TLEAVE, "zip"); [P_(TLEAVE + 0.3 + 0.31 * i, "tick") for i in range(4)]; P_(TLEAVE + 0.15, "whoosh"); P_(TLEAVE + 0.45, "step"); P_(THOME); P_(THOME + 0.1, "whoosh"); P_(THOME + 0.4, "sparkle")
    P_(TFULL - 0.5, "whoosh"); P_(TFULL + 0.1, "step"); P_(TPAT3 + 0.12, "step"); [P_(x + HOPD, "step") for x, _, _ in HOPS3]; [P_(x, "tick") for x, _, _ in HOPS3]
    # 4-6. Friday
    [P_(x, "whoosh") for x in TH4[:1] + TH4[2:3]]; [P_(x + HOPD, "step") for x in TH4]; P_(TFRI, "zip"); P_(TFRI + 0.35, "tick"); P_(TH4[2] + 0.1, "sparkle"); P_(TPAT4, "whoosh"); P_(TPAT4 + 0.5, "step")
    P_(TGRAB4, "whoosh"); P_(TGRAB4 + 0.4, "tick"); P_(TYANK, "zip"); P_(TOUTD, "thud"); P_(TOUTD + 0.15, "tick"); P_(TW4R, "whoosh"); P_(TW4F, "whoosh"); P_(TW4L, "thud"); P_(TW4L + 0.25, "tick"); P_(CS("c16b") - 0.1 + HOPD, "step")
    P_(TDUSTF, "whoosh"); [P_(TDUSTF + 0.15 + 0.18 * i, "tick") for i in range(4)]; P_(CE("c16b") + 0.3 + HOPD, "step")
    P_(TMARK, "zip"); P_(TMARK + 0.35, "tick"); P_(TCHK4); P_(TCHK4 + 0.03, "thud"); P_(TCHK4 + 0.5 + HOPD, "step"); P_(TFLJ, "whoosh"); P_(TFLJ + 0.3, "tick"); [P_(x) for x in TJ]; [P_(x + FALL4, "tick") for x in TJ]
    P_(TFLF, "whoosh"); P_(TFLF + 0.3, "tick"); [P_(x) for x in TF2]; [P_(x + FALL4, "tick") for x in TF2]
    P_(TPK); P_(TPK + 0.02, "zip"); P_(TPK + 0.22, "whoosh"); P_(TPK + 0.55, "step"); P_(TSPL4, "zip"); P_(TSPL4 + 0.4, "tick"); P_(TGONE, "whoosh"); P_(TGONE + 0.4, "tick"); P_(TREACH4 - 0.1, "whoosh"); P_(TREACH4 + HOPD, "step"); P_(TREACH4 + 0.4, "tick")
    P_(TGFLY, "whoosh"); P_(TGFLY + 0.5, "tick"); P_(TGL, "thud"); P_(TGL + 0.05); P_(TGL + 0.5 + HOPD, "step"); P_(TGL + 1.25, "whoosh"); P_(TGL + 1.6 + HOPD, "step"); P_(TOUTL, "zip"); P_(TOUTL + 0.4, "tick"); P_(TLAB4); P_(TLAB4 + 0.22, "tick"); P_(TLAB4 + 0.5 + HOPD, "step")
    P_(TP0, "whoosh"); [P_(TPH0 + 0.1 + 0.2 * i, "tick") for i in range(3)]; [P_(TW0 + (TW1 - TW0) * i / 7, "tick") for i in range(7)]; P_(TW1 + 0.3, "whoosh"); P_(TW1 + 0.65, "step"); P_(TPH1, "tick"); P_(TDIP - 0.15, "whoosh"); P_(TDIP + 0.1, "tick"); P_(TDIP + 0.45, "tick")
    # 7. the receipt
    [P_(TS6 + x, "tick") for x in (0.10, 0.26, 0.42, 0.56)]; P_(TREC - 0.3, "whoosh"); P_(TREC)
    for x in TITA + TITB: P_(x, "tick"); P_(x + 0.12, "tick")
    P_(TTOT - 0.1, "zip"); P_(TTOT + 0.1, "thud"); P_(TTOT + 0.24, "tick"); P_(TTOT + 0.40, "tick"); P_(TTOT + 0.56, "tick"); P_(TTOT + 0.45, "sparkle"); [P_(TFOOT + x, "tick") for x in (-0.1, 0.0, 0.14, 0.28)]; P_(TFOOT + 0.1, "whoosh"); P_(TBAR, "zip"); P_(TBAR + 0.3, "tick"); P_(TBAR + 0.45 + HOPD, "step")
    P_(TNEXT); P_(TANAT, "thud"); P_(TCARD, "thud"); P_(TCARD + 0.3, "tick"); P_(TSTAMP6, "thud"); P_(TSTAMP6 + 0.12, "step"); P_(TSTAMP6 + 0.5 + HOPD, "step"); P_(TSTAMP6 + 1.0, "whoosh"); P_(TSTAMP6 + 1.3, "sparkle"); P_(TSTAMP6 + 2.3 + HOPD, "step")
    return E_

if __name__ == "__main__": film.cli(events)
