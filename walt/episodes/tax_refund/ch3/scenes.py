"""The Anatomy of a Tax Refund (Walt #2), chapter 3 "The flat stamp". 16:9, 60 fps, voice D @ 1.0, long-form tempo, Walt v1.5.
v2, fewer numbers (CEO, 10 Dec 2026 13:09): the voice says only 22% and 12%; the screen adds only the episode's ≈ $3,850; the bonus and its
pieces are sizes, not amounts (v1 is kept in build/tax_refund/preview/ch3-v1).
Own plot: December. A big bonus bill drifts down toward a thin Walt's raised hands; before it reaches him a rubber stamp FLAT 22%
comes down on it, a perforation runs across, and the stamped piece tears off and flies away; only the rest drops into his hands (the owner
pencils "but... it's a bonus"). On the return the bonus is just more pay: it joins the end of the year's pay on the return's ruler and sits
in the 12% step. The torn piece splits 12 : 10: what the return asks for sinks under the line, the difference goes above it, into the slice the Fridays of
chapter 2 left empty. The outline is full and becomes the brick of the cold open: about $3,850. Back on PLATE II (chapter 1) both pieces sit
on the cut-off refund and part 1 lights up (what payroll withheld); part 2, "credits that pay out", blinks: not every refund is made of that.
Figures: episodes/tax_refund/figures.py and sources.json (opened 9-10 Dec 2026): Pub. 15 (2026) section 7 (flat 22% on supplemental wages);
IR-2025-103 (12% step); the example: bonus $2,000, withheld $440, its tax $240, over $200; line 34 $3,845.73 (on screen ≈ $3,850).
Chapter 1 is a library (K1, part.json "after": ["ch1"]): PLATE II, its columns and key.
usage: walt build tax_refund/ch3 · walt sheet tax_refund/ch3 T ... · walt check tax_refund/ch3"""
import math, random
import skia
from waltkit.scene import *
from waltkit.marks import T, L, pin, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I
from waltkit.props.pencil import Note, Pencil, stroke, loop
from waltkit.props.plate import numdot, wipe, leader
from episodes.tax_refund.figures import F as FG   # FG: the figures (F is the fill paint of waltkit.draw)
from episodes.tax_refund.props import brick, walt, calendar, BRH
from episodes.tax_refund.ch1 import scenes as K1
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS
def said(name): return FG.fig[name].said[0][1]
BON, BWH, BTX, BOV, SOVER = int(FG["bonus"]), int(FG["bonus_wh"]), int(FG["bonus_tax"]), int(FG["bonus_over"]), said("refund")
assert (BON, BWH, BTX, BOV, SOVER) == (2000, 440, 240, 200, 3850) and BWH - BTX == BOV and abs(FG["bonus_wh"] - 0.22 * FG["bonus"]) < 1e-9
DGOLD, PALE, WOODS = "#B98A26", "#EDDDA9", "#7A5326"

CUT = [0.0, CS("c5") - 0.4, CS("c8") - 0.4, CS("c10") - 0.4, DUR]   # the bonus and the stamp · on the return · the last slice · the plate
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
def flight(a, b, u, arc): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - arc * 4 * u * (1 - u))

# ================================================================== scene 1: December, the bonus and the stamp
WX1, WS1, WY = 560.0, 0.9, 885
BW, BH = 500.0, 210.0; TEAR = 0.78; PW = BW * (1 - TEAR)                          # the bonus bill; where it tears; the torn piece's width
assert abs(PW / BW - FG["supp_rate"]) < 1e-9                                      # the piece is 22% of the bill
HOVX, HOVY = 1070.0, 440.0                                                        # the bill hovering, just out of his reach
HANDX, HANDY = WX1, WY + WS1 * (-LEG1 - 330.0) - BH / 2 + 22                      # resting on his raised hands
TDROP0 = 0.35; TBON = WT("c1", "bonus"); TSH = TBON + 0.45
TSTIN = WT("c2", "payroll"); TFLAT = WT("c2", "flat"); T22 = WT("c3", "twenty-two"); TLIFT = T22 + 0.22; TSTOUT = WT("c3", "whatever") + 0.25
TPERF = WT("c3", "rest"); TPIECE = WT("c4", "piece"); TGONE = WT("c4", "gone"); TREACH = WT("c4", "reaches")
THOP1, THOP2, TDODGE = TBON + 0.8, CS("c2") + 0.45, CS("c2") + 0.62
TP0 = CE("c4") + 0.12; TLOOP0, TLOOP1 = TP0 + 0.3, TP0 + 0.75; TW0, TW1 = TP0 + 0.85, TP0 + 1.4; TSHRUG = TW1 + 0.1
def bill_xy(t):
    if t < TBON: u = E("out", (t - TDROP0) / (TBON - TDROP0)); x, y = 1560 + (HOVX - 1560) * u, -220 + (HOVY + 220) * u
    elif t < TREACH:
        x, y = HOVX + 60 * E("io", (t - TDODGE) / 0.3) * (t >= TDODGE), HOVY + 5 * math.sin((t - TBON) * 2.6)
        if T22 <= t < T22 + 0.6: y += 26 * dmp(t - T22, 2.8, 0.3) + 18 * (t < TLIFT) * lin(t, T22, T22 + 0.08)
    else: u = E("io", (t - TREACH) / 0.42); x, y = flight((HOVX + 60, HOVY), (HANDX, HANDY), u, 60)
    return x, y
def bill_y(t): return bill_xy(t)[1]
def bonus_bill(c, x, y, rot, part, a=1.0, imp=0.0, perf=0.0, sh=1.0, hl=0.0):
    """part: "all", "left" (what stays) or "right" (the 22% piece); x, y = the whole bill's centre"""
    c.save(); c.translate(x, y); c.rotate(rot); x0, y0, x1, y1 = -BW / 2, -BH / 2, BW / 2, BH / 2; xt = x0 + BW * TEAR
    if part == "left": c.clipRect(R(x0 - 20, y0 - 20, xt, y1 + 20))
    if part == "right": c.clipRect(R(xt, y0 - 20, x1 + 20, y1 + 20))
    A_ = 255 * a; c.drawRect(R(x0 + 8, y0 + 10, x1 + 8, y1 + 10), F(NAVY, 40 * a)); c.drawRRect(RR(x0, y0, x1, y1, 10), F(GREEN, A_))
    c.drawRRect(RR(x0 + 12, y0 + 12, x1 - 12, y1 - 12, 6), S(DGREEN, 4, A_)); c.drawOval(R(-118, -62, 118, 62), F(PALE, A_)); c.drawOval(R(-118, -62, 118, 62), S(DGREEN, 4, A_))
    L(c, "$", 0, 4, 96, DGREEN, MONT, 900, a=a, sc=sh); L(c, "BONUS", x0 + 30, y0 + 36, 28, NAVY, MONT, 900, "l", a=a)
    c.drawCircle(x1 - 56, y0 + 52, 26, F(GOLD, A_)); c.drawCircle(x1 - 56, y0 + 52, 26, S(NAVY, 4, A_))
    if imp > 0:                                                                   # the stamp's mark, on the piece
        c.save(); c.translate(xt + PW / 2, 34); c.rotate(-9); c.scale(imp, imp); c.drawRRect(RR(-48, -30, 48, 30, 8), S(CORAL, 6, 235 * a)); L(c, "22%", 0, 1, 34, CORAL, MONT, 900, a=0.92 * a); c.restore()
    c.drawRRect(RR(x0, y0, x1, y1, 10), S(NAVY, 6, A_))
    if perf > 0: c.drawLine(xt, y0 + 4, xt, y0 + 4 + (BH - 8) * perf, S(NAVY, 4, A_, dash=(9, 8)))
    if hl > 0: c.drawRect(R(xt + 6, y0 + 6, x1 - 6, y1 - 6), S(CORAL, 6 * hl, 255 * min(1.0, hl) * a))   # "that piece"
    c.restore()
def piece_pose1(t):
    """the 22% piece after it tears: (x, y, rot) of the whole bill it is drawn from, or None while it is still attached"""
    if t < TGONE: return None
    u = E("in", (t - TGONE) / 0.6); x0, y0 = bill_xy(TGONE); return (x0 + 1100 * u, y0 - 300 * u + 120 * u * u, 40 * u)
def rubber(c, t):
    if not TSTIN <= t < TSTOUT + 0.45: return
    bx_, by = bill_xy(t); xs = bx_ + BW * TEAR - BW / 2 + PW / 2
    if t < TLIFT and t >= T22: yb = by - BH / 2 - 4 + 30 * (1 - lin(t, T22, T22 + 0.07))
    elif t < T22: yb = -60 + (by - BH / 2 - 90 + 60) * E("out", (t - TSTIN) / 0.5) + 6 * math.sin((t - TSTIN) * 5) * (t > TSTIN + 0.5)
    elif t < TSTOUT: yb = by - BH / 2 - 4 - 86 * E("out", (t - TLIFT) / 0.35)
    else: yb = by - BH / 2 - 90 - 700 * E("in", (t - TSTOUT) / 0.45)
    k = 1 + 0.18 * max(0.0, dmp(t - TFLAT, 3.0, 0.3))
    c.save(); c.translate(xs, yb); c.drawRect(R(-72, -16, 72, 0), F(CORAL)); c.drawRect(R(-72, -16, 72, 0), S(NAVY, 4))       # the rubber
    c.drawRect(R(-84, -86, 84, -16), F(WOODS)); c.drawRect(R(-84, -86, 84, -16), S(NAVY, 5)); c.save(); c.translate(0, -51); c.scale(k, k)
    c.drawRect(R(-68, -24, 68, 24), F(WHITE)); c.drawRect(R(-68, -24, 68, 24), S(NAVY, 3)); L(c, "FLAT 22%", 0, 1, 25, CORAL, MONT, 900); c.restore()
    c.drawRect(R(-12, -124, 12, -86), F(WOODS)); c.drawRect(R(-12, -124, 12, -86), S(NAVY, 4)); c.drawOval(R(-46, -158, 46, -118), F(CORAL)); c.drawOval(R(-46, -158, 46, -118), S(NAVY, 5)); c.restore()
_bw = T("BONUS", 28, NAVY, MONT, 900).width() - 8; LOOP, LOOPB = loop(HANDX - BW / 2 + 30 + _bw / 2 - 4, HANDY - BH / 2 + 36, _bw / 2 + 20, 28, random.Random(31), rot=-3)
NOTE = Note("but… it's a bonus", (1180, 700), -4.0, 92); PEN = Pencil(TP0).trace(LOOP, TLOOP0, TLOOP1).write(NOTE, TW0, TW1)
SNOW = [(random.Random(i).uniform(60, 1860), random.Random(i + 99).uniform(0, 1), random.Random(i + 7).uniform(3, 7)) for i in range(34)]
def s_bonus(c, t):
    ground(c); calendar(c, 250, 150, "DEC")
    for x, ph, r in SNOW: y = (ph * 900 + 38 * t) % 900 + 60; c.drawCircle(x + 14 * math.sin(t * 0.8 + ph * 9), y, r, F(WHITE, 210)); c.drawCircle(x + 14 * math.sin(t * 0.8 + ph * 9), y, r, S(GRID, 1.5))
    bx_, by = bill_xy(t); imp = stamp_k = 0.0
    imp = stamp_k = (0 if t < T22 else (1.0 if t >= T22 + 0.16 else 1.6 - 0.6 * (t - T22) / 0.16)); perf = lin(t, TPERF, TPERF + 0.5)
    hop = sum(34 * math.sin(math.pi * (t - h) / 0.38) for h in (THOP1, THOP2) if h <= t < h + 0.38)
    walt(c, WX1, WY, WS1, A.params(t, fat=0.86, bills=2, lift=hop))
    if t < TGONE: bonus_bill(c, bx_, by, -2.0, "all", imp=imp, perf=perf, sh=1 + 0.3 * max(0.0, dmp(t - TSH, 3.0, 0.3)), hl=(1 + 0.9 * max(0.0, dmp(t - TPIECE, 3.0, 0.3))) * lin(t, TPIECE, TPIECE + 0.2))
    else:
        bonus_bill(c, bx_, by, -2.0, "left", perf=1.0); p = piece_pose1(t)
        if p and p[0] < 2600: bonus_bill(c, p[0], p[1], -2.0 + p[2], "right", imp=1.0, hl=1.0)
    rubber(c, t)
    if t >= TLOOP0: stroke(c, LOOP, LOOPB, lin(t, TLOOP0, TLOOP1))
    NOTE.draw(c, lin(t, TW0, TW1)); PEN.draw(c, t) if TP0 <= t < TW1 + 0.6 else None
def stamp_scale(t, t0): return 0.0 if t < t0 else 1.7 - 0.7 * ease((t - t0) / 0.18)

# ================================================================== scenes 2-3: on the return; the last slice (the jar of chapters 1-2, further away)
WX2, WS2 = 430.0, 0.92
JX, JHW = 1260.0, 112.0; YB = 846.0; SCJ = 225.0 / FG["refund"]
YT = YB - FG["tax"] * SCJ; HREF = FG["refund"] * SCJ; HCB = FG["extra_yr"] * SCJ; DROPH = FG["extra_wk"] * SCJ
assert abs(HREF - 225) < 1e-9 and HREF - HCB > 10
GLASS = RR(JX - JHW - 8, YT - HREF - 34, JX + JHW + 8, 858, 24); INNER = RR(JX - JHW - 3, YT - HREF - 30, JX + JHW + 3, 852, 19)
RIM = RR(JX - JHW - 16, YT - HREF - 48, JX + JHW + 16, YT - HREF - 26, 10)
XM, PXM = 150.0, 0.0125                                                           # the return's ruler, small: $1 = 0.0125 px
YMP0, YMP1, YMR0, YMR1 = 178.0, 218.0, 228.0, 266.0
XPE = XM + FG["box1"] * PXM; XBE = XPE + FG["bonus"] * PXM
STD = [0.0, FG["std_ded"], FG["std_ded"] + FG["b10"], FG["std_ded"] + FG["b12_top"], FG["std_ded"] + FG["b22_top"]]
assert XM + STD[2] * PXM < XPE < XBE < XM + STD[3] * PXM                         # with the bonus, the year's pay still ends in the 12% step
ZC = [PAPER2, PALE, GOLD, CORAL]; ZL = ["TAX-FREE", "10%", "12%", "22%"]; XMEND = 1010.0
PS = 0.8; PH2 = BH * PS; PW2 = PW * PS; HOV2 = (985.0, 480.0)                     # the piece in scenes 2-3
TRET = WT("c5", "return"); TPIN = WT("c5", "bonus"); TMORE = WT("c5", "pay")
TJOIN = WT("c6", "joins"); TSTEP = WT("c6", "step"); T12 = WT("c6", "twelve")
T2K = WT("c7", "twenty-two"); TSPL = WT("c7", "twelve"); T12P = TSPL + 0.15; TTOOK = WT("c7", "owed")
TDIFF = WT("c8", "difference"); TGO = WT("c8", "goes"); THOP3 = min(TDIFF, TGO - 0.42); TSLICE = max(WT("c8", "slice"), TGO + 0.85); TFRI = WT("c8", "fridays"); TEMPTY = WT("c8", "empty")
TFULL = WT("c9", "full"); T3850 = WT("c9", "whole")
HG2 = PH2 * BTX / BWH; HO2 = PH2 - HG2                                           # the piece: $240 below (green), $200 on top (gold)
def mini_ruler(c, t):
    if t < TRET: return
    dx = -1000 * (1 - E("out", (t - TRET) / 0.45)); c.save(); c.translate(dx, 0)
    L(c, "THE RETURN", XM, YMP0 - 24, 24, NAVY, LORA, 700, "l")
    c.drawRect(R(XM + 6, YMR0 + 8, XMEND + 6, YMR1 + 8), F(NAVY, 30)); c.drawRect(R(XM, YMR0, XMEND, YMR1), F("#D9B486"))
    for i in range(4):
        x0, x1 = XM + STD[i] * PXM, min(XM + STD[i + 1] * PXM, XMEND); c.drawRect(R(x0, YMR0 + 12, x1, YMR1), F(ZC[i], 235))
        if i: c.drawLine(x0, YMR0 + 10, x0, YMR1, S(NAVY, 3))
        if i == 2 and t >= T12: L(c, ZL[i], (x0 + x1) / 2, (YMR0 + 12 + YMR1) / 2 + 1, 22, NAVY, MONT, 900, sc=pop(t, T12, 0.22))   # v2: only the step that is said
    c.drawRect(R(XM, YMR0, XMEND, YMR1), S(NAVY, 4))
    c.drawRect(R(XM + 6, YMP0 + 8, XPE + 6, YMP1 + 8), F(NAVY, 36)); c.drawRect(R(XM, YMP0, XPE, YMP1), F(GREEN))
    for i in range(1, 52): x = XM + (XPE - XM) * i / 52; c.drawLine(x, YMP0 + 4, x, YMP1 - 4, S(DGREEN, 1.4, 140))
    c.drawRect(R(XM, YMP0, XPE, YMP1), S(NAVY, 4)); c.restore()
    if t >= TMORE:                                                                # the bonus: just more pay, at the end of the rest
        u = E("out", (t - TMORE) / 0.4); j = E("io", (t - TJOIN) / 0.45) if t >= TJOIN else 0.0; xb = XPE + 70 * (1 - j); yb = YMP0 - 60 * (1 - j)
        c.save(); c.translate(xb, yb); c.scale(u, u); c.drawRect(R(0, 0, XBE - XPE, YMP1 - YMP0), F(PALE)); c.drawRect(R(0, 0, XBE - XPE, YMP1 - YMP0), S(NAVY, 3.5)); c.restore()
        L(c, "+ BONUS", xb + (XBE - XPE) / 2, yb - 18, 20, NAVY, MONT, 900, a=u)
    if TSTEP <= t < TSTEP + 0.7: xg = XM + (XBE - XM) * E("io", (t - TSTEP) / 0.7); c.drawRect(R(max(XM, xg - 26), YMP0 + 3, min(XBE, xg + 26), YMP1 - 3), F(WHITE, 180))
    if t >= TSTEP: k = E("out", (t - TSTEP) / 0.35); c.drawLine(XBE, YMP0 - 4, XBE, YMP0 - 4 + (YMR1 + 10 - YMP0 + 4) * k, S(NAVY, 4, dash=(9, 7)))
    if t >= T12: k12 = lin(t, T12, T12 + 0.3); c.drawRect(R(XM + STD[2] * PXM, YMR0 + 12, XM + STD[3] * PXM, YMR1), S(NAVY, 5, 255 * k12))
def jar(c, t):
    c.drawOval(R(JX - JHW - 26, 850, JX + JHW + 26, 866), F(NAVY, 34)); c.drawRRect(GLASS, F(WHITE, 120)); c.save(); c.clipRRect(INNER, True)
    c.drawRect(R(JX - JHW - 4, YT, JX + JHW + 4, YB + 12), F(GREEN)); y = YT + 6
    while y < YB: c.drawLine(JX - JHW - 2, y, JX + JHW + 2, y, S(DGREEN, 1.4, 130)); y += 6
    kt = max(0.0, dmp(t - TTOOK - 0.75, 2.6, 0.3)); c.drawRect(R(JX - JHW - 4, YT, JX + JHW + 4, YT + 34), F(WHITE, 100 * kt))
    c.drawRect(R(JX - JHW - 4, YT - HCB, JX + JHW + 4, YT), F(GOLD))                      # the Fridays of chapter 2
    for j in range(1, 52): c.drawLine(JX - JHW - 2, YT - j * DROPH, JX + JHW + 2, YT - j * DROPH, S(DGOLD, 1.2, 150))
    if t >= TSLICE: c.drawRect(R(JX - JHW - 4, YT - HREF, JX + JHW + 4, YT - HCB), F(GOLD)); c.drawLine(JX - JHW - 2, YT - HCB, JX + JHW + 2, YT - HCB, S(CORAL, 2.5, 220))
    if TFRI <= t < TFRI + 0.6: yg = YT - HCB * E("io", (t - TFRI) / 0.6); c.drawRect(R(JX - JHW - 4, yg - 7, JX + JHW + 4, yg + 7), F(WHITE, 170))
    c.restore()
    fl = max(0.0, dmp(t - TEMPTY, 2.2, 0.3)); c.drawRect(R(JX - JHW + 3, YT - HREF, JX + JHW - 3, YT - 3), S(DGOLD, 3.5 + 5 * fl, 200, dash=(10, 8)))
    if t >= TFULL: kb = lin(t, TFULL, TFULL + 0.4); brick(c, JX, YT - HREF / 2, 1.0, 0.0, w=2 * JHW + 2, h=HREF, a=kb)   # full: the brick of the cold open
    c.drawLine(JX - JHW - 16, YT, JX + JHW + 54, YT, S(CORAL, 7)); plate(c, "THE TAX", JX + JHW + 112, YT, 24, CORAL, CREAM, 1 + 0.15 * kt, 0, pad=16)
    c.drawRRect(GLASS, S(NAVY, 6)); c.drawRRect(RIM, F(PAPER2)); c.drawRRect(RIM, S(NAVY, 6))
def piece2(c, t):
    """the torn $440 in scenes 2-3: in from the right, splits into $240 (under the line) and $200 (into the slice)"""
    if t < TPIN or t >= TSLICE + 0.05: return
    x, y = HOV2
    if t < TPIN + 0.55: u = E("out", (t - TPIN) / 0.55); x, y = 2150 + (HOV2[0] - 2150) * u, 260 + (HOV2[1] - 260) * u; rot = 30 * (1 - u)
    else: y += 5 * math.sin((t - TPIN) * 2.4); rot = 2.0 + 9 * dmp(t - T2K, 2.4, 0.22)
    gap = 14 * E("io", (t - TSPL) / 0.3) if t >= TSPL else 0.0; top = y - PH2 / 2 - gap / 2
    # the $240: under the line, the tax on the bonus
    if t < TTOOK: gx, gy, ga = x, top + HO2 + gap, 1.0
    else:
        u = E("io", (t - TTOOK) / 0.5); m = (JX, YT - HREF - 60); gx, gy = flight((x, top + HO2 + gap), m, u, 60); ga = 1.0
        if t >= TTOOK + 0.5: v = (t - TTOOK - 0.5) / 0.45; gx, gy, ga = JX, m[1] + (YT + 20 - m[1]) * E("in", v), 1 - lin(v, 0.4, 1.0)
    if ga > 0: c.save(); c.translate(gx, gy); c.rotate(rot if t < TTOOK else 0); c.drawRect(R(-PW2 / 2, 0, PW2 / 2, HG2), F(GREEN, 255 * ga)); c.drawRect(R(-PW2 / 2, 0, PW2 / 2, HG2), S(NAVY, 4, 255 * ga)); c.restore()
    # the $200: above the line, into the slice
    if t < TGO: ox, oy, w, h = x, top - (30 * math.sin(math.pi * (t - THOP3) / 0.4) if THOP3 <= t < THOP3 + 0.4 else 0.0), PW2, HO2
    else:
        u = (t - TGO) / 0.45
        if u < 1: ox, oy = flight((x, top), (JX, YT - HREF - 90), E("io", u), 60); w, h = PW2, HO2
        else: v = E("in", (t - TGO - 0.45) / 0.4); ox, oy = JX, YT - HREF - 90 + (YT - HREF - (YT - HREF - 90)) * v; w, h = PW2 + (2 * JHW + 6 - PW2) * v, HO2 + (HREF - HCB - HO2) * v
    c.save(); c.translate(ox, oy); c.rotate(rot if t < TGO else 0); c.drawRect(R(-w / 2, 0, w / 2, h), F(GOLD)); c.drawRect(R(-w / 2, 0, w / 2, h), S(NAVY, 4 if h > 20 else 2.5))
    if t < TSPL: c.drawRect(R(-w / 2, 0, w / 2, HO2 + HG2), S(NAVY, 0.1))
    c.restore()
    if t < TSPL:                                                                  # before the split: one piece with the stamp's mark
        c.save(); c.translate(x, top + PH2 / 2); c.rotate(rot); c.save(); c.translate(0, -PH2 / 2 + 30); c.rotate(-9); k22 = 1 + 0.45 * max(0.0, dmp(t - T2K, 3.0, 0.3)); c.scale(k22, k22); c.drawRRect(RR(-38, -24, 38, 24, 7), S(CORAL, 5, 235)); L(c, "22%", 0, 1, 27, CORAL, MONT, 900); c.restore(); c.restore()
def s_return(c, t):
    ground(c); mini_ruler(c, t); jar(c, t); piece2(c, t)
    xl, yp = HOV2[0] - 150, HOV2[1]
    if T12P <= t < TTOOK + 0.6: plate(c, "12%", xl + 30, yp + 48, 34, GREEN, NAVY, pop(t, T12P, 0.22) * (1 - lin(t, TTOOK + 0.3, TTOOK + 0.6)), 0, pad=11)   # v2: no dollar plates
    if t >= T3850: plate(c, f"≈ ${SOVER:,}", 900, YT - HREF / 2, 60, NAVY, CREAM, stamp_scale(t, T3850), -3)
    walt(c, WX2, WY, WS2, A.params(t, fat=0.88 + 0.04 * lin(t, TFULL, TFULL + 0.5), bills=2))

# ================================================================== scene 4: PLATE II again (chapter 1's plate, finished), part 1 lit, part 2 blinks
TPL = CUT[3] + 0.05; TBOTH = WT("c10", "both"); TPCS = WT("c10", "pieces"); TLINE = WT("c10", "line"); TWH = WT("c10", "withheld")
TOWN = WT("c11", "own"); TBACK = WT("c11", "back"); TNOT = WT("c12", "not"); TREF = WT("c12", "refund")
def plate_final(c, t):
    P = K1; PL = P.PL; topA, topB = P.BASE - P.HA, P.BASE - P.HB; cxA = (P.CA0 + P.CA1) / 2
    PL.begin(c, t, TPL, "Fig. 1 — one tax return, two measurements · to scale, from Walt's example", TPL)
    k1, k2 = lin(t, TLINE, TLINE + 0.35), lin(t, TNOT, TNOT + 0.35)
    for n, nm, ref in P.LEG:
        y = P.LY0 + P.LDY * (n - 1); w_ = T(nm, 28, NAVY, LORA, 600).width() - 8
        if n == 1 and k1 > 0: c.drawRect(R(P.LX + 28, y - 26, P.LX + 28 + (w_ + 18) * k1, y + 8), F(GOLD, 120))
        if n == 2 and k2 > 0: c.drawRect(R(P.LX + 28, y - 26, P.LX + 28 + (w_ + 18) * k2, y + 8), F(CORAL, 90))
        numdot(c, P.LX, y, n, 1.0); wipe(c, nm, P.LX + 34, y - 5, 28, LORA, 600, 1.0); wipe(c, ref, P.LX + 34, y + 25, 20, ELITE, None, 1.0, a=0.75)
    c.drawLine(P.CA0 - 36, P.BASE + 2, P.PX0 + P.CW + 40, P.BASE + 2, S(NAVY, 3.5))
    P.column(c, P.CA0, P.CA1, topB, GREEN, DGREEN); c.drawRect(R(P.CA0 + 3, topA + 3, P.CA1 - 3, topB - 6), F(CORAL, 18)); c.drawRect(R(P.CA0 + 3, topA + 3, P.CA1 - 3, topB - 6), S(P.DGOLD, 3.5, 210, dash=(10, 8)))
    if TLINE + 0.45 <= t < TLINE + 1.25: yg = P.BASE - P.HB * E("io", (t - TLINE - 0.45) / 0.8); c.drawRect(R(P.CA0 + 3, max(topB + 3, yg - 12), P.CA1 - 3, min(P.BASE - 3, yg + 12)), F(WHITE, 170))
    wipe(c, "PAID IN", cxA - T("PAID IN", 28, NAVY, LORA, 600).width() / 2, P.BASE + 36, 28, LORA, 600, 1.0)
    P.column(c, P.CB0, P.CB1, topB, CORAL, "#8E3A2A"); wipe(c, "THE TAX", (P.CB0 + P.CB1) / 2 - T("THE TAX", 28, NAVY, LORA, 600).width() / 2, P.BASE + 36, 28, LORA, 600, 1.0); pin(c, P.CB0 + 26, topB + 26)
    c.drawLine(P.CB0, topB, P.CA0 - 12, topB, S(NAVY, 4, dash=(12, 8)))
    px, py, ph = P.PX0 + P.CW / 2, (topA + topB) / 2 - 3, P.HO - 6; y0p = py - ph / 2; hs = ph * FG["bonus_over"] / FG["refund"]   # the cut piece: the stamp's slice on top
    brick(c, px, py, 1.0, 0.0, w=P.CW, h=ph, band=False); pin(c, P.PX0 + 22, topA + 20)
    kb, ks = lin(t, TBOTH, TBOTH + 0.35), lin(t, TPCS, TPCS + 0.35)
    if kb > 0: c.drawRect(R(px - P.CW / 2 + 3, y0p + hs, px + P.CW / 2 - 3, y0p + ph - 3), F(GOLD, 150 * kb)); wipe(c, "one", px - 24, py - 6, 24, LORA, 700, kb); wipe(c, "checkbox", px - 50, py + 22, 24, LORA, 700, kb)
    if ks > 0:
        c.drawRect(R(px - P.CW / 2 + 3, y0p + 1, px + P.CW / 2 - 3, y0p + hs + 1), F(CORAL, 235 * ks)); tw_ = T("flat stamp", 20, CORAL, ELITE).width() - 8
        wipe(c, "flat stamp", px - tw_ / 2, topA - 14, 20, ELITE, None, ks, col=CORAL)
    dots = {1: (cxA, P.BASE - 84), 2: (cxA, topA - 74), 3: (P.CA0 - 64, P.BASE - P.HA + 34), 4: ((P.CB0 + P.CB1) / 2, P.BASE - 84),
            5: ((P.PX0 - 4 + P.PX0 + P.CW + 32) / 2, topA - 62), 6: (P.PX0 + P.CW / 2, topB + 46), 7: (P.PX0 + P.CW + 44, topB + 46)}
    c.drawRect(R(P.CA0 + 3, topA - 30, P.CA1 - 3, topA - 8), S(NAVY, 3, dash=(8, 7))); leader(c, [(cxA, topA - 34), (cxA, topA - 50)], 1.0)
    x = P.CA0 - 30; c.drawLine(x, P.BASE, x, topA, S(NAVY, 3)); c.drawLine(x, P.BASE, x + 12, P.BASE, S(NAVY, 3)); c.drawLine(x, topA, x + 12, topA, S(NAVY, 3))
    x0, x1, yb = P.PX0 - 4, P.PX0 + P.CW + 32, topA - 30; c.drawLine(x0, yb, x1, yb, S(NAVY, 3)); c.drawLine(x0, yb, x0, yb + 12, S(NAVY, 3)); c.drawLine(x1, yb, x1, yb + 12, S(NAVY, 3))
    leader(c, [(P.PX0 + P.CW / 2, topB - 2), (P.PX0 + P.CW / 2, topB + 22)], 1.0)
    c.drawRect(R(P.PX0 + P.CW + 10, topA + 3, P.PX0 + P.CW + 30, topB - 9), S(NAVY, 3, dash=(8, 7))); leader(c, [(P.PX0 + P.CW + 20, topB - 2), (P.PX0 + P.CW + 20, topB + 22)], 1.0)
    if k2 > 0: bl = 0.5 + 0.5 * math.sin((t - TNOT) * 10) if t < TNOT + 1.6 else 1.0; c.drawRect(R(P.CA0 + 3, topA - 30, P.CA1 - 3, topA - 8), F(CORAL, 120 * k2 * bl))   # part 2: none here
    for n, (dx_, dy_) in dots.items():
        k = 1 + (0.45 * max(0.0, dmp(t - TLINE, 3.2, 0.3)) if n == 1 else 0.0) + (0.45 * max(0.0, dmp(t - TREF, 3.2, 0.3)) if n == 2 else 0.0); numdot(c, dx_, dy_, n, k)
    if t >= TLINE: c.drawCircle(dots[1][0], dots[1][1], 33, S(GOLD, 6, 255 * k1))
    if t >= TREF: c.drawCircle(dots[2][0], dots[2][1], 33, S(CORAL, 6, 255 * lin(t, TREF, TREF + 0.3)))
    xa = (P.CA1 + P.CB0) / 2; ym = (topA + topB) / 2; hh = (topB - topA) / 2 - 8; c.drawLine(xa, ym - hh, xa, ym + hh, S(CORAL, 6))
    for sgn in (-1, 1): ye = ym + sgn * hh; c.drawLine(xa, ye, xa - 11, ye - sgn * 15, S(CORAL, 6)); c.drawLine(xa, ye, xa + 11, ye - sgn * 15, S(CORAL, 6))
    wipe(c, P.FORMULA, P.FMX - T(P.FORMULA, 28, NAVY, ELITE).width() / 2, P.BASE + 84, 28, ELITE, None, 1.0)
    PL.end(c, "Sources: IRS Form 1040 (2026), lines 24c–36 · IRS Form W-2 (2026), box 2 — opened 9 Dec 2026")
def s_plate(c, t):
    ground(c); plate_final(c, t); P = A.params(t, fat=1.12, bills=0, facing=-1)
    bx, by = K1.WBX, K1.WBY - K1.WBS * (LEG1 + 380 * P["sq"] + K1.BSP * (BRH / 2 - K1.DEPTH)); brick(c, bx, by - K1.WBS * P["bill_lift"], K1.BSP * K1.WBS); walt(c, K1.WBX, K1.WBY, K1.WBS, P)

# ================================================================== Walt's acting (one Actor; a cut() at every scene change)
UP_L, UP_R = (-100.0, -385.0), (100.0, -385.0); REST_L, REST_R = (-196, -76), (196, -76); HOLD_L, HOLD_R = (-150.0, -330.0), (150.0, -330.0)
A = Actor("neutral", (0.0, -0.9), REST_L, REST_R)
A.look.to(0.4, (0.7, -0.95), 0.3, "io"); A.face(0.8, "surprised", 0.18); A.kick("sq", 0.85, 0.6); A.arms(1.35, L=(-150, -300), R=(232, -262), dur=0.45, lead="R"); A.look.to(1.6, (0.98, -0.35), 0.6, "io"); A.face(TBON - 0.2, "joy", 0.2); A.kick("sq", TBON, 0.8).kick("tab", TBON, 4)
A.kick("sq", TSH, 0.6); A.kick("lift", TSH + 0.05, 5)
A.look.to(TSTIN + 0.1, (0.98, -0.85), 0.14, "out"); A.face(TSTIN + 0.3, "surprised", 0.16, br=0.6); A.look.to(TFLAT, (0.95, -0.7), 0.14, "out"); A.face(TFLAT + 0.15, "worried", 0.25, br=0.7)
A.kick("sq", T22 + 0.02, 1.4).kick("tab", T22 + 0.02, 6); A.face(T22 + 0.05, "surprised", 0.12, br=1.0); A.tremble.to(T22 + 0.3, 0.3, 0.3)
A.look.to(TPERF, (0.98, -0.4), 0.14, "out"); A.face(TPERF + 0.2, "worried", 0.25, br=0.8)
A.look.to(TPIECE - 0.05, (0.98, -0.55), 0.14, "out"); A.kick("sq", TPIECE + 0.05, 0.5); A.look.to(TGONE + 0.05, (0.98, -0.6), 0.45, "io"); A.face(TGONE + 0.1, "surprised", 0.16, br=0.9); A.tremble.to(TGONE, 0.0, 0.2)
A.kick("sq", THOP1, -0.8).kick("sq", THOP1 + 0.38, 0.9).kick("sq", THOP2, -0.8).kick("sq", THOP2 + 0.38, 0.9); A.face(THOP1, "aha", 0.15); A.face(TDODGE + 0.1, "worried", 0.2, br=0.5); A.look.to(TDODGE, (0.98, -0.3), 0.2, "io")
A.arms(TREACH + 0.05, HOLD_L, HOLD_R, 0.35); A.kick("sq", TREACH + 0.3, 0.9); A.look.to(TREACH + 0.1, (0.05, -0.95), 0.2, "io"); A.face(TREACH + 0.35, "worried", 0.25, br=0.6)
A.look.to(TLOOP0 + 0.05, (-0.2, -0.95), 0.14, "out"); A.look.to(TW0, (0.9, 0.2), 0.16, "out"); A.look.to(TSHRUG, (0.0, 0.05), 0.14, "out"); A.face(TSHRUG + 0.05, "worried", 0.25, br=0.8); A.kick("sq", TSHRUG, -0.5)
# on the return
A.cut(CUT[1], "neutral", (0.0, -0.9), 0.0, 0.0, REST_L, REST_R)
A.look.to(TRET + 0.1, (-0.1, -0.98), 0.14, "out"); A.look.to(TRET + 0.25, (0.4, -0.98), 0.45, "io"); A.face(TRET + 0.2, "think", 0.3)
A.look.to(TPIN, (0.98, -0.6), 0.14, "out"); A.look.to(TPIN + 0.15, (0.95, -0.15), 0.5, "io"); A.face(TPIN + 0.3, "worried", 0.25, br=0.5)
A.look.to(TMORE, (0.6, -0.98), 0.14, "out"); A.face(TMORE + 0.1, "think", 0.3); A.look.to(TJOIN, (0.55, -0.98), 0.14, "out"); A.look.to(TSTEP, (0.7, -0.98), 0.14, "out")
A.face(T12 + 0.05, "aha", 0.22); A.kick("sq", T12, 0.6); A.arms(TJOIN + 0.55, R=(215, -230), dur=0.45, lead="R"); A.pdirR.to(TJOIN + 0.55, -30.0, 0.01); A.gesture(TJOIN + 0.85, "pointR", 1.0); A.kick("sq", TSTEP + 0.1, 0.5)
A.gesture(CE("c6") + 0.2, "pointR", 0.0, 0.25); A.arms(CE("c6") + 0.3, R=REST_R, dur=0.45)
A.look.to(T2K, (0.95, -0.2), 0.14, "out"); A.kick("sq", T2K + 0.05, 0.6); A.look.to(TSPL - 0.05, (0.95, -0.15), 0.14, "out"); A.face(TSPL + 0.05, "surprised", 0.16); A.kick("sq", TSPL, 0.7); A.face(TSPL + 0.45, "think", 0.3); A.look.to(TTOOK + 0.05, (0.98, -0.3), 0.14, "out"); A.look.to(TTOOK + 0.55, (0.98, 0.15), 0.4, "io"); A.kick("sq", TTOOK + 0.95, 0.5)
A.cut(CUT[2], "think", (0.95, -0.15), 0.3, 0.0, REST_L, REST_R)
A.look.to(TDIFF, (0.95, -0.2), 0.14, "out"); A.face(TDIFF + 0.1, "aha", 0.22); A.kick("sq", TDIFF + 0.05, 0.5)
A.look.to(TGO, (0.98, -0.5), 0.14, "out"); A.look.to(TGO + 0.5, (0.98, -0.3), 0.4, "io"); A.face(TSLICE, "surprised", 0.16); A.kick("sq", TSLICE, 0.7); A.face(TFRI, "happy", 0.25)
A.look.to(TEMPTY, (0.98, -0.35), 0.14, "out"); A.arms(TEMPTY + 0.15, R=(205, -212), dur=0.45, lead="R"); A.gesture(TEMPTY + 0.45, "thumbR", 1.0); A.kick("sq", TEMPTY + 0.5, 0.6); A.gesture(TFULL - 0.15, "thumbR", 0.0, 0.2); A.face(TFULL - 0.1, "joy", 0.2); A.kick("sq", TFULL, 1.1).kick("tab", TFULL, 5).kick("lift", TFULL, 5)
A.arms(TFULL + 0.1, UP_L, UP_R, 0.4); A.arms(T3850 + 0.6, REST_L, REST_R, 0.45); A.kick("sq", T3850, 0.7); A.face(T3850 + 0.8, "happy", 0.3)
# the plate
A.cut(CUT[3], "happy", (-0.8, -0.5), -0.5, 0.0, REST_L, REST_R)
A.kick("sq", TPL + 0.47, 0.9).kick("lift", TPL + 0.47, 5); A.look.to(TBOTH, (-0.85, -0.45), 0.14, "out"); A.face(TBOTH + 0.1, "think", 0.3); A.look.to(TPCS, (-0.85, -0.6), 0.14, "out")
A.arms(TPCS + 0.05, L=(-225, -230), dur=0.45); A.gesture(TPCS + 0.35, "pointL", 1.0); A.kick("sq", TLINE + 0.5, 0.6); A.gesture(CS("c11") - 0.35, "pointL", 0.0, 0.2)
A.look.to(TLINE, (-0.98, -0.4), 0.14, "out"); A.face(TLINE + 0.1, "aha", 0.22); A.kick("sq", TLINE, 0.6); A.look.to(TWH, (-0.8, 0.1), 0.14, "out")
A.look.to(CS("c11") - 0.1, (0.0, 0.03), 0.14, "out"); A.turn.to(CS("c11") - 0.05, 0.0, 0.4); A.arms(TOWN - 0.15, (-120, -372), (120, -372), 0.4); A.face(TOWN, "joy", 0.2); A.kick("sq", TOWN + 0.2, 0.8).kick("lift", TOWN + 0.2, 6)
A.arms(TBACK + 0.4, REST_L, REST_R, 0.45); A.face(TBACK + 0.5, "happy", 0.3)
A.turn.to(TNOT - 0.2, -0.5, 0.4); A.look.to(TNOT - 0.1, (-0.95, -0.55), 0.14, "out"); A.face(TNOT + 0.1, "surprised", 0.16, br=0.6); A.kick("sq", TREF, 0.6); A.face(TREF + 0.4, "think", 0.3)
A.blinks = [TBON + 0.7, TSTIN + 0.9, TPERF + 0.6, TREACH + 0.9, TW1 + 0.3, CUT[1] + 0.4, TPIN + 0.9, TJOIN + 0.6, T12 + 0.6, TSPL + 0.6,
            CUT[2] + 0.4, TGO + 1.0, TFRI + 0.7, T3850 + 1.0, CUT[3] + 0.6, TPCS + 0.7, TWH + 0.5, TBACK + 0.6, TREF + 0.8]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
SCENES = [s_bonus, s_return, s_return, s_plate]
ZOOM = [(1.03, 900, 520), (1.0, W / 2, 560), (1.07, 1080, 520), (1.0, W / 2, 560)]
CHIPS = [(CS("c1") + 0.3, CS("c2") - 0.1, "Walt's example: a one-time bonus in December"),
         (CS("c2"), CUT[1] - 0.05, "IRS Pub. 15 (2026), section 7, bonuses: “Withhold a flat 22% (no other percentage allowed)”"),
         (CS("c5"), CS("c6") - 0.1, "Simplified example: federal income tax only"),
         (CS("c6"), CUT[2] - 0.05, "IRS IR-2025-103, tax year 2026: with the bonus, this year's pay still ends in the 12% step"),
         (CS("c9"), CUT[3] - 0.05, f"IRS Form 1040 (2026), line 34 · Walt's example, exact: {FG.text('refund', 2)}"),
         (CS("c10"), DUR - 0.4, "Sources: IRS Pub. 15 (2026) · IRS Form 1040 (2026) · IRS IR-2025-103 · opened 9–10 Dec 2026")]
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    P_(0.05, "whoosh"); P_(TDROP0, "whoosh"); P_(0.85, "pop"); P_(1.35, "step"); P_(TBON, "thud"); P_(TBON + 0.15, "sparkle"); P_(TSH, "pop"); P_(TSH + 0.25, "tick")
    P_(THOP1, "step"); P_(THOP1 + 0.38, "thud"); P_(THOP2, "step"); P_(THOP2 + 0.38, "thud"); P_(TDODGE, "zip")
    P_(TSTIN, "whoosh"); P_(TSTIN + 0.5, "tick"); P_(TFLAT, "pop"); P_(TFLAT + 0.2, "tick"); P_(T22, "thud"); P_(T22 + 0.1, "step"); P_(TLIFT, "whoosh"); P_(TSTOUT, "whoosh")
    P_(TPERF, "zip"); [P_(TPERF + 0.1 * i, "tick") for i in range(1, 5)]; P_(TPIECE, "pop"); P_(TPIECE + 0.2, "tick"); P_(TGONE, "zip"); P_(TGONE + 0.15, "whoosh"); P_(TREACH, "whoosh"); P_(TREACH + 0.3, "thud"); P_(TREACH + 0.4, "step")
    P_(TP0, "whoosh"); [P_(TLOOP0 + 0.02 + (TLOOP1 - TLOOP0) * i / 6, "tick") for i in range(6)]; [P_(TW0 + (TW1 - TW0) * i / 7, "tick") for i in range(7)]; P_(TSHRUG, "step")
    P_(TRET, "whoosh"); P_(TRET + 0.45, "thud"); P_(TPIN, "whoosh"); P_(TPIN + 0.55, "tick"); P_(TMORE, "pop"); P_(TMORE + 0.4, "tick"); P_(TJOIN, "zip"); P_(TJOIN + 0.45, "tick"); P_(TSTEP, "zip"); P_(TSTEP + 0.35, "tick"); P_(T12, "thud"); P_(T12 + 0.3, "tick")
    P_(T2K, "pop"); P_(T2K + 0.25, "tick"); P_(TSPL, "zip"); P_(T12P, "pop"); P_(TTOOK, "whoosh"); P_(TTOOK + 0.5, "zip"); P_(TTOOK + 0.95, "step")
    P_(THOP3, "pop"); P_(TGO, "whoosh"); P_(TGO + 0.45, "tick"); P_(TGO + 0.85, "thud"); P_(TSLICE + 0.05, "sparkle"); P_(TFRI, "zip"); P_(TFRI + 0.3, "tick"); P_(TEMPTY, "tick"); P_(TEMPTY + 0.2, "tick")
    P_(TFULL, "zip"); P_(TFULL + 0.1, "step"); P_(TFULL + 0.3, "sparkle"); P_(T3850, "thud"); P_(T3850 + 0.6, "sparkle"); P_(T3850 + 0.7, "step")
    P_(TPL, "whoosh"); P_(TPL + 0.47, "thud"); P_(TBOTH, "zip"); P_(TBOTH + 0.3, "tick"); P_(TPCS, "zip"); P_(TPCS + 0.3, "tick"); P_(TLINE, "pop"); P_(TLINE + 0.2, "tick"); P_(TWH, "zip"); P_(TWH + 0.3, "tick")
    P_(TOWN, "pop"); P_(TOWN + 0.2, "step"); P_(TOWN + 0.4, "sparkle"); P_(TBACK + 0.4, "tick"); P_(TNOT, "zip"); P_(TNOT + 0.3, "tick"); P_(TREF, "pop"); P_(TREF + 0.4, "tick"); P_(TREF + 0.8, "tick")
    return E_

if __name__ == "__main__": film.cli(events)
