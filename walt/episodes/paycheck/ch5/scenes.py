"""The Anatomy of a Paycheck, chapter 5 "A year from one week" (federal income tax withholding), v2 "round figures" (owner, 3.12.2026 20:00 and 20:09: round, estimated figures in the voice and on screen; change little else. The exact figures stay in the code and in the source chips). 16:9, 60 fps, voice D @ 1.0, long-form tempo v4, Walt v1.5.
Own plot: Walt feeds this week's paycheck into payroll's copier. Income tax is figured on a whole year, payroll only has this one week, so the
copier prints it 52 times and calls that the year ($58,808.88). The pretend year is laid on the tax stairs, drawn to scale: the first $16,600
at 0%, the next $12,800 at 10%, the rest at 12%. Walt ends up on the top step ("the 12% bracket"), but 12% is only the top step: the three
steps hold $4,809.07, and when the stairs are levelled under his feet they come to 8.2 cents on each dollar. A raise only makes the top step
longer; the steps below are pinned and Walt's jump does not move them. The year's tax is cut back into 52 slices: $92.48 leaves Walt this week.
Payroll's only other clue is the form the owner signed on day one, the W-4 (the owner pencils "I signed this?!"). What the form leaves out the
copier never sees: a month without pay, another job. The real count is the tax return, after the year ends: the needle that would not settle
in chapter 4 swings to REFUND, then to BILL. A mailbox comes up out of the floor (chapter 6: state tax).
Uses chapter 1 as a library (ch1.py + its cues.json: wipe, pencil strokes). The plate is not shown in this chapter.
Figures opened 3.12.2026: IRS IR-2026-133 (2027, single: standard deduction $16,600; 10% on taxable income up to $12,800, 12% above that, 22% above
$52,025), IRS Pub. 15-T draft for 2027 (dated 9.11.2026; Worksheet 1A: wages x pay periods per year (weekly 52) -> annual tax -> divided by the pay
periods; its tables still carry 2026 amounts), IRS Form W-4 draft for 2027 (steps; "too little withheld ... owe", "too much ... refund"),
IRS "Tax withholding" (pay-as-you-go; withholding depends on the amount earned and on Form W-4). $1,130.94 = $1,232.00 - $39.46 - $61.60 (chapter 3).
usage: python3 ch5.py test T1 T2 ... | full T | chunk I N out.mp4 | events | n | cuts"""
import json, math, os, random, subprocess, sys
import numpy as np
from episodes.paycheck.shared import ch1 as K
from waltkit.scene import *
from waltkit.marks import T, L, wob, path_of, pin, the_pencil, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS

# ------------------------------------------------------------------ the example, computed
GROSS, K401, HEALTH = 1232.00, 61.60, 39.46; FEDW = round(GROSS - HEALTH - K401, 2); NPAY = 52                 # what income tax counts this week (chapter 3)
YEARP = round(FEDW * NPAY, 2); STD, B10, B12 = 16600, 12800, 52025                                             # IRS IR-2026-133: 2027, single
REST = round(YEARP - STD - B10, 2); TX10 = round(B10 * 0.10, 2); TX12 = round(REST * 0.12, 2); TAXY = round(TX10 + TX12, 2); FED = round(TAXY / NPAY, 2)
EFF = TAXY / YEARP * 100; LINE22 = B12 + STD; RAISE = 100 * NPAY
DRAFT = round((1240 + 0.12 * (YEARP - 8600 - 19900)) / NPAY, 2)                                                 # the same paycheck on the draft Pub. 15-T tables (2026 amounts)
assert (FEDW, YEARP, REST, TX10, TX12, TAXY, FED) == (1130.94, 58808.88, 29408.88, 1280.00, 3529.07, 4809.07, 92.48)
assert round(YEARP, -4) == 60000 and round(STD, -3) == 17000 and round(B10, -3) == 13000 and round(REST, -3) == 29000 and round(TX10, -2) == 1300 and round(TX12, -2) == 3500 and round(TAXY, -2) == 4800 and round(FED) == 92 and round(EFF) == 8 and round(FEDW) == 1131   # what the voice and the screen round to
assert YEARP - STD < B12 and round(EFF, 1) == 8.2 and LINE22 == 68625 and YEARP + RAISE < LINE22 and DRAFT == 93.79

PALE, PLUM, CORAL_L = "#CFEFD4", "#8F6AA8", "#E0907C"
CUT = [0.0, CS("c4") - 0.4, CS("c8") - 0.4, CS("c11") - 0.4, CS("c14") - 0.4, DUR]   # the copier · the stairs · on the top step · the slice and the form · the real year
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
def flight(a, b, u, arc=150): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - arc * 4 * u * (1 - u))
def BC(wx, wy, ws, px, py): return ((px - wx) / ws, (py - wy) / ws + LEG1)                                      # a scene point in Walt's body coordinates
def gslot(G, i): x, y, w, h, gx, gy = G; return (x + (i % 13) * (w + gx) + w / 2, y + (i // 13) * (h + gy) + h / 2)
def tile(c, G, cx, cy, real=False, k=1.0, rot=0.0, col=None, a=255):
    if k <= 0 or a <= 0: return
    w, h = G[2], G[3]; c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(k, k)
    c.drawRRect(RR(-w / 2, -h / 2, w / 2, h / 2, 6), F(col or (GREEN if real else PALE), a))
    if not col: c.drawOval(R(-w * 0.22, -h * 0.2, w * 0.22, h * 0.2), F(DGREEN, a * (1.0 if real else 0.4)))
    c.drawRRect(RR(-w / 2, -h / 2, w / 2, h / 2, 6), S(NAVY, 4 if real else 2.5, a if real else a * 0.75)); c.restore()
def needle(c, cx, cy, ang, col=CREAM):
    c.drawArc(R(cx - 50, cy - 46, cx + 50, cy + 54), 200, 140, False, S(col, 3)); c.save(); c.translate(cx, cy); c.rotate(ang); c.drawLine(0, 2, 0, -40, S(CORAL, 6)); c.restore(); c.drawCircle(cx, cy, 6, F(col))

# ------------------------------------------------------------------ payroll's copier (scenes 1 and 4)
MW, MTOP = 430, 600
def machine(c, x0, t, disp="", sweep=None, shake=0.0, dk=1.0):
    x1 = x0 + MW; c.save(); c.translate(shake, 0)
    c.drawOval(R(x0 - 16, 848, x1 + 110, 874), F(NAVY, 34))
    c.drawLine(x1 + 84, 720, x1 + 62, 856, S(NAVY, 9)); c.drawRRect(RR(x1 - 10, 706, x1 + 104, 724, 7), F(NAVY))                      # the out tray
    c.drawRRect(RR(x0, MTOP, x1, 860, 18), F(NAVY)); c.drawRRect(RR(x0 + 12, MTOP + 12, x1 - 12, 848, 10), S(CREAM, 2.5, 140))
    c.drawRect(R(x0 + 22, MTOP - 2, x1 - 22, MTOP + 14), F("#CFE8E6"))                                                                # the glass
    if sweep is not None:
        xs = x0 + 22 + (MW - 44 - 70) * sweep; c.drawOval(R(xs - 60, MTOP - 34, xs + 130, MTOP + 44), F(GOLD, 110)); c.drawRect(R(xs, MTOP - 2, xs + 70, MTOP + 14), F(WHITE))
    c.drawRRect(RR(x0 - 14, MTOP - 44, x1 + 14, MTOP, 14), F(LEATH)); c.drawRRect(RR(x0 - 14, MTOP - 44, x1 + 14, MTOP, 14), S(NAVY, 6))  # the lid
    c.drawRRect(RR(x0 + 150, MTOP - 34, x1 - 150, MTOP - 12, 8), S(NAVY, 4, 120))
    for sx_, sy_ in ((x0 - 6, 632), (x1 - 14, 676)): c.drawRRect(RR(sx_, sy_, sx_ + 20, sy_ + 36, 5), F(PAPER2)); c.drawRRect(RR(sx_, sy_, sx_ + 20, sy_ + 36, 5), S(NAVY, 3))
    L(c, "PAYROLL", x0 + MW / 2, 664, 40, CREAM, MONT, 900)
    c.drawRRect(RR(x0 + 44, 712, x0 + 236, 802, 10), F(PAPER2)); c.drawRRect(RR(x0 + 50, 718, x0 + 230, 796, 7), S(NAVY, 2.5, 110))
    if disp: L(c, disp, x0 + 140, 758, 46 if len(disp) < 6 else 38, NAVY, ELITE, None, "c", sc=dk)
    needle(c, x0 + 330, 782, 30 * math.sin(2.1 * t) + 13 * math.sin(5.3 * t + 1))                                                    # the needle from chapter 4: it does not settle
    c.restore()

# ================================================================== 1. the copier: one week becomes a year
W1X, W1Y, W1S = 250, 885, 0.8; MX1 = 560; OUT1 = (MX1 + MW + 34, 688); G1 = (1012, 206, 56, 92, 10, 14)
SLIPX = Track(478.0).to(0.05, 545.0, 0.4, "out").to(0.85, 720.0, 0.45, "io")
TGRID = WT("c1", "whole") - 0.12; TTHIS = WT("c1", "payroll") - 0.05; TPB = [WT("c1", "paycheck") - 0.03, WT("c1", "paycheck", 1) - 0.03]
TFLASH = WT("c2", "pretends") - 0.05; TC0, TC1, CFL = WT("c2", "every"), CE("c2") + 0.2, 0.32
def tcopy(i): return TC0 + (i - 1) / 50 * (TC1 - TC0 - CFL)
T52 = WT("c3", "fifty-two") - 0.05; TCOP = WT("c3", "copies") - 0.03; TPK = WT("c3", "paycheck") - 0.03; TYEAR = WT("c3", "around") - 0.02; T58 = WT("c3", "sixty") - 0.05
def s_copier(c, t):
    ground(c)
    K.wipe(c, "ONE YEAR · 52 WEEKS", G1[0], 164, 32, MONT, 800, lin(t, TGRID - 0.05, TGRID + 0.4)); kg = lin(t, TGRID, TGRID + 0.6)
    for i in range(52):
        cx, cy = gslot(G1, i)
        if kg * 13 > i % 13: c.drawRRect(RR(cx - 28, cy - 46, cx + 28, cy + 46, 6), S(NAVY, 2.5, 110, dash=(7, 6)))
    n = 1 if t >= TTHIS + 0.5 else 0
    for i in range(1, 52):                                                       # the copies
        t0 = tcopy(i)
        if t >= t0:
            u = E("out", (t - t0) / CFL); p = flight(OUT1, gslot(G1, i), u, 90); n += 1 if u >= 1 else 0
            tile(c, G1, p[0], p[1], False, (0.6 + 0.4 * u) * (1 + 0.14 * dmp(t - TYEAR - 0.035 * (i % 13), 3.0, 0.35) + 0.14 * dmp(t - TCOP - 0.035 * (i % 13), 3.0, 0.35)))
    if t >= TTHIS:                                                               # this week's paycheck: the only real one
        u = E("io", (t - TTHIS) / 0.5); p = flight(OUT1, gslot(G1, 0), u, 130)
        tile(c, G1, p[0], p[1], True, (0.6 + 0.4 * u) * (1 + 0.2 * (dmp(t - TPB[0], 3.0, 0.3) + dmp(t - TPB[1], 3.0, 0.3)) + 0.14 * dmp(t - TYEAR, 3.0, 0.35) + 0.3 * dmp(t - TPK, 3.0, 0.3)))
    ka = lin(t, TTHIS + 0.5, TTHIS + 0.9)
    if ka > 0: tile(c, G1, 1030, 662, True, 0.45 * min(1, ka * 2)); K.wipe(c, "this week: about $1,130", 1056, 662, 29, LORA_I, 600, ka)
    kb = lin(t, TC0 + 0.3, TC0 + 0.7)
    if kb > 0: tile(c, G1, 1420, 662, False, 0.45 * min(1, kb * 2)); K.wipe(c, "a copy of it", 1446, 662, 29, LORA_I, 600, kb)
    ks = stamp(t, T58, 0.18)
    if ks > 0: plate(c, "≈ $60K", 1440, 764, 70, NAVY, CREAM, ks, -2); L(c, "a pretend year", 1440, 838, 32, NAVY, LORA_I, 600, a=0.9 * lin(t, T58 + 0.3, T58 + 0.6))
    sx = SLIPX(t)                                                                # the paycheck Walt feeds in
    if sx < MX1 + 90:
        c.drawRect(R(sx - 85 + 5, 617 + 7, sx + 85 + 5, 683 + 7), F(NAVY, 36)); c.drawRect(R(sx - 85, 617, sx + 85, 683), F(GREEN)); c.drawRect(R(sx - 85, 617, sx + 85, 683), S(NAVY, 5)); L(c, "$1,130", sx - 2, 651, 30, NAVY, ELITE)
    fl = t - TFLASH
    machine(c, MX1, t, f"× {n}" if n else "", lin(t, TFLASH, TFLASH + 0.6) if 0 <= fl < 0.6 else None, 5 * dmp(t - 1.25, 4.0, 0.3) + 4 * dmp(fl, 4.0, 0.3), 1 + 0.25 * dmp(t - T52, 3.0, 0.3))
    if 0.02 <= fl < 0.4: c.drawRect(R(-200, -200, W + 200, H + 200), F(WHITE, 70 * (1 - fl / 0.4)))
    walt15(c, W1X, W1Y, W1S, A.params(t, fat=0.8, bills=2))

# ================================================================== 2-3. the tax stairs, to scale
W2X, W2Y, W2S = 205, 885, 0.62; SX0, SW, BASE, HP = 440.0, 1040.0, 812.0, 30.0; SPX = SW / YEARP
XS = [SX0, SX0 + STD * SPX, SX0 + (STD + B10) * SPX, SX0 + SW]; XM = [(XS[i] + XS[i + 1]) / 2 for i in range(3)]; EFFH = EFF * HP; RW = RAISE * SPX; X22 = SX0 + LINE22 * SPX
WBX, WBS = XS[2] + 372, 0.4
TROLL = CS("c4") - 0.1; TOUTL = WT("c4", "tax") - 0.08
TSEG = [WT("c5", "first") - 0.05, WT("c6", "next") - 0.05, WT("c7", "everything") - 0.02]; TNO = WT("c5", "no") - 0.05; T10_ = WT("c6", "ten") - 0.08; T12_ = WT("c7", "twelve") - 0.08
TBR = WT("c8", "twelve") - 0.1; TONLY = WT("c8", "twelve", 1) - 0.15; TTOP = WT("c8", "top") - 0.05
TA0 = WT("c9", "all"); TAM = [WT("c9", "three") - 0.05, WT("c9", "steps") - 0.05, WT("c9", "together") - 0.05]; T4809 = WT("c9", "forty-eight") - 0.05
TLEV = WT("c9", "about", 1) - 0.25; T8 = WT("c9", "cents") - 0.02; TNOT = WT("c9", "not") - 0.03; TUN = CS("c10") - 0.6
TRAISE = WT("c10", "raise") - 0.05; TADD = WT("c10", "adds") - 0.05; T22 = WT("c10", "top") + 0.12; TPIN = [WT("c10", "steps") - 0.05, WT("c10", "below") - 0.05]; TJMP = WT("c10", "don't") - 0.2
SEGTXT = ["first ≈ $17K", "next ≈ $13K", "the rest: ≈ $29K"]; SEGV = [STD, B10, REST]; SEGP = ["first ≈ $", "next ≈ $", "the rest: ≈ $"]; SEGC = [TEAL, CORAL_L, CORAL]
TCNT = [WT("c5", "dollars") + 0.1, WT("c6", "thousand") + 0.35, WT("c7", "that") + 0.25]
def hts(t):
    """heights of the three blocks: steps of 0 / 10 / 12 %, levelled to the average rate in c9, steps again for c10"""
    h = [0.0, 10 * HP * (E("out", (t - T10_) / 0.5) if t >= T10_ else 0.0), 12 * HP * (E("out", (t - T12_) / 0.5) if t >= T12_ else 0.0)]
    lv = (E("io", (t - TLEV) / 0.8) if t >= TLEV else 0.0) * (1 - (E("io", (t - TUN) / 0.5) if t >= TUN else 0.0)); return [x + (EFFH - x) * lv for x in h], lv
HOPS = [(CS("c8") + 0.02, 0.5, 0.0, 64), (WT("c9", "forty-eight") + 0.3, 0.36, -56.0, 36), (WT("c9", "hundred") + 0.15, 0.36, -56.0, 36), (TRAISE + 0.2, 0.36, 56.0, 36), (TADD + 0.5, 0.36, 56.0, 36)]
def jump(t):
    """small Walt on the stairs: (x offset, lift)"""
    u = (t - TJMP - 0.16) / 0.5; x, lift = 0.0, (96 * 4 * u * (1 - u) if 0 < u < 1 else 0.0)
    for t0, d_, dx, hh in HOPS:
        v = (t - t0) / d_
        if v >= 1: x += dx
        elif v > 0: x += dx * v; lift += hh * 4 * v * (1 - v)
    return x, lift
def s_stairs(c, t):
    ground(c); top = t >= CUT[2]; h, lv = hts(t); ku = E("io", (t - TROLL) / 0.7) if t >= TROLL else 0.0; xe = SX0 + SW * ku
    K.wipe(c, "The pretend year: about $60K", SX0, 186, 38, LORA, 600, lin(t, TROLL + 0.25, TROLL + 0.75)); K.wipe(c, "on the tax stairs · 2027 rates, single", SX0, 234, 26, LORA_I, 600, lin(t, TOUTL + 0.2, TOUTL + 0.7))
    kr = E("out", (t - TRAISE) / 0.5) if t >= TRAISE else 0.0; ke = E("out", (t - TADD) / 0.45) if t >= TADD else 0.0
    if kr > 0:                                                                   # a raise: more dollars at the far end
        xr = XS[3] + 560 * (1 - kr); c.drawRect(R(xr, BASE, xr + RW, 860), F(GOLD, 215)); c.drawRect(R(xr + 2, BASE + 2, xr + RW - 2, 858), S(NAVY, 3.5, 255, dash=(8, 6))); L(c, "RAISE", xr + RW / 2, 903, 22, NAVY, MONT, 800, a=kr)
    if ku > 0:                                                                   # the pretend year: 52 copies, end to end
        c.drawRect(R(SX0 + 7, BASE + 8, xe + 7, 868), F(NAVY, 36)); c.drawRect(R(SX0, BASE, xe, 860), F(PALE)); c.drawRect(R(SX0, BASE, min(xe, SX0 + SW / 52), 860), F(GREEN))
        for i in range(1, 52):
            x = SX0 + SW * i / 52
            if x < xe: c.drawLine(x, BASE + 4, x, 856, S(DGREEN, 1.6, 170))
        for j in range(3):
            fr = lin(t, TSEG[j] + 0.15, TCNT[j])
            if fr > 0: b_ = 9 * dmp(t - TCNT[j], 3.0, 0.3); c.drawRect(R(XS[j], BASE - b_, XS[j] + (XS[j + 1] - XS[j]) * fr, 860), F(SEGC[j], 125 + 110 * min(1.0, abs(b_) / 6))); c.drawRect(R(XS[j], BASE - b_, XS[j] + (XS[j + 1] - XS[j]) * fr, 860), S(NAVY, 3, 255 * min(1.0, abs(b_) / 3)))
        c.drawRect(R(SX0, BASE, xe, 860), S(NAVY, 5))
        if ku < 1: c.drawCircle(xe, BASE + 24, 27, F(PALE)); c.drawCircle(xe, BASE + 24, 27, S(NAVY, 5)); c.drawCircle(xe, BASE + 24, 12, S(NAVY, 3, 150))
    ko = lin(t, TOUTL, TOUTL + 0.6)
    if ko > 0:                                                                   # where the stairs will stand
        c.save(); c.clipRect(R(SX0 - 6, 300, SX0 + (SW + 12) * ko, BASE + 2)); p = skia.Path(); p.moveTo(XS[0], BASE - 3); p.lineTo(XS[1], BASE - 3); p.lineTo(XS[1], BASE - 10 * HP); p.lineTo(XS[2], BASE - 10 * HP); p.lineTo(XS[2], BASE - 12 * HP); p.lineTo(XS[3], BASE - 12 * HP); p.lineTo(XS[3], BASE)
        c.drawPath(p, S(NAVY, 3, 150, dash=(10, 8))); c.restore()
    kh = lin(t, TONLY, TONLY + 0.9) * (1 - lin(t, TA0 - 0.15, TA0 + 0.15))      # 12% is only the top step: what the lower steps are spared
    if kh > 0:
        c.save(); c.clipRect(R(XS[2] - (XS[2] - XS[0]) * lin(t, TONLY, TONLY + 0.9), BASE - 12 * HP, XS[2], BASE)); hp_ = skia.Path(); hp_.addRect(R(XS[0], BASE - 12 * HP, XS[1], BASE)); hp_.addRect(R(XS[1], BASE - 12 * HP, XS[2], BASE - 10 * HP)); c.clipPath(hp_)
        c.drawRect(R(XS[0], BASE - 12 * HP, XS[2], BASE), F(WHITE, 120 * kh))
        for hx in range(int(XS[0]) - 400, int(XS[2]), 24): c.drawLine(hx, BASE, hx + 380, BASE - 380, S(NAVY, 5, 90 * kh))
        c.restore(); c.drawLine(XS[2], BASE - 12 * HP, XS[2] - (XS[2] - XS[0]) * lin(t, TONLY, TONLY + 0.9), BASE - 12 * HP, S(NAVY, 3.5, 220 * kh, dash=(10, 8)))
    for j in range(3):                                                           # the blocks: width = dollars, height = rate, area = tax
        if h[j] > 0.5:
            col = mixc(CORAL_L if j == 1 else CORAL, CORAL, lv); c.drawRect(R(XS[j] + 6, BASE - h[j] + 8, XS[j + 1] + 6, BASE), F(NAVY, 30)); c.drawRect(R(XS[j], BASE - h[j], XS[j + 1], BASE), F(col)); c.drawRect(R(XS[j], BASE - h[j], XS[j + 1], BASE), S(NAVY, 5))
    if ke > 0: c.drawRect(R(XS[3], BASE - 12 * HP * ke, XS[3] + RW, BASE), F(CORAL, 200)); c.drawRect(R(XS[3], BASE - 12 * HP * ke, XS[3] + RW, BASE), S(NAVY, 4, 255, dash=(9, 6)))
    kp = lin(t, TTOP, TTOP + 0.15) * (1 - lin(t, TTOP + 0.7, TTOP + 1.1))
    if kp > 0: c.drawRect(R(XS[2], BASE - 12 * HP, XS[3], BASE), S(GOLD, 10, 255 * kp))
    a1 = 1 - lv                                                                  # rates and amounts on the steps
    ks = pop(t, TNO, 0.22)
    if ks > 0 and a1 > 0: plate(c, "0%", XM[0], BASE - 130, 56, TEAL, CREAM, ks, -2, pad=18, a=a1); L(c, "standard deduction", XM[0], BASE - 56, 27, NAVY, LORA_I, 600, a=0.9 * a1 * lin(t, TNO + 0.35, TNO + 0.7))
    L(c, "not taxed at 12%", XM[0], BASE - 312, 27, NAVY, LORA_I, 600, a=lin(t, TONLY + 0.75, TONLY + 1.05) * (1 - lin(t, TA0 - 0.15, TA0 + 0.15)))
    for j, (tr, txt, x, y, sz) in ((1, (T10_ + 0.4, "10%", XM[1], BASE - 205, 66)), (2, (T12_ + 0.4, "12%", XS[2] + 140, BASE - 250, 76))):
        ks = stamp(t, tr, 0.18)
        if ks > 0: L(c, txt, x, y, sz, WHITE, MONT, 900, a=a1, sc=ks * (1 + (0.16 * dmp(t - TTOP, 3.0, 0.3) if j == 2 else 0.0)))
    for j, (txt, x, y, col, sz) in enumerate((("$0", XM[0], BASE - 236, NAVY, 44), ("≈ $1.3K", XM[1], BASE - 96, NAVY, 40), ("≈ $3.5K", XS[2] + 140, BASE - 130, WHITE, 50))):
        ks = stamp(t, TAM[j], 0.18)
        if ks > 0: L(c, txt, x, y, sz, col, ELITE, None, a=a1, sc=ks)
    for j in range(3):                                                           # what each step holds
        kb = lin(t, TSEG[j], TSEG[j] + 0.4)
        if kb > 0:
            xa, xb = XS[j] + 6, XS[j + 1] - 6; c.drawLine(xa, 874, xa + (xb - xa) * kb, 874, S(NAVY, 3.5)); c.drawLine(xa, 874, xa, 866, S(NAVY, 3.5))
            if kb >= 1: c.drawLine(xb, 874, xb, 866, S(NAVY, 3.5))
            w_ = T(SEGTXT[j], 25, NAVY, MONT, 800).width(); fr = lin(t, TSEG[j] + 0.15, TCNT[j]); q_ = 100 if j < 2 else 200
            L(c, SEGTXT[j] if fr >= 1 else f"{SEGP[j]}{int(SEGV[j] * fr / 1000)}K", XM[j] - w_ / 2, 904, 25, NAVY, MONT, 800, "l", a=lin(t, TSEG[j] + 0.05, TSEG[j] + 0.2))
    if not top: walt15(c, W2X, W2Y, W2S, A.params(t, fat=FAT2(t), bills=2)); return
    # --- on the top step
    ks = pop(t, TBR, 0.22) * (1 - lin(t, TA0 - 0.1, TA0 + 0.15))
    if ks > 0: c.drawLine(XS[2] + 128, BASE - 12 * HP - 96, XS[2] + 128, BASE - 12 * HP - 8, S(NAVY, 4, 255 * min(1, ks))); plate(c, "12% BRACKET", XS[2] + 128, BASE - 12 * HP - 122, 32, NAVY, CREAM, ks, -2, pad=17)
    ks = stamp(t, T4809, 0.18)
    if ks > 0: plate(c, "≈ $4.8K", 640, 330, 64, NAVY, CREAM, ks, -2); L(c, "income tax on the pretend year", 640, 406, 27, NAVY, LORA_I, 600, a=0.9 * lin(t, T4809 + 0.3, T4809 + 0.6))
    if lv > 0.02:                                                                # levelled: the same tax, spread evenly over every dollar
        c.drawLine(XS[2], BASE - 12 * HP, XS[3], BASE - 12 * HP, S(NAVY, 3.5, 200 * lv, dash=(10, 8))); L(c, "12%", XS[3] + 46, BASE - 12 * HP, 30, NAVY, MONT, 900, a=0.8 * lv, sc=1 + 0.3 * dmp(t - TNOT, 3.0, 0.3))
        ks = stamp(t, T8, 0.18) * (1 if t < TUN else 0)
        if ks > 0: L(c, "≈ 8¢", SX0 + 250, BASE - EFFH / 2 - 2, 84, WHITE, MONT, 900, sc=ks); L(c, "on each dollar", SX0 + 520, BASE - EFFH / 2, 36, WHITE, LORA_I, 600, a=lin(t, T8 + 0.2, T8 + 0.5))
    k22 = lin(t, T22, T22 + 0.4)
    if k22 > 0: c.drawLine(X22, 860, X22, BASE - 480 * k22, S(CORAL, 4, 255, dash=(10, 8))); L(c, "22%", X22 + 14, BASE - 466, 34, CORAL, MONT, 900, "l", a=k22); L(c, "starts here", X22 + 14, BASE - 430, 25, CORAL, LORA_I, 600, "l", a=k22)
    for j in range(2):
        kq = pop(t, TPIN[j], 0.2)
        if kq > 0: c.save(); c.translate(XS[j] + 44, BASE - (0, 10 * HP)[j] - 1); c.scale(1.7 * kq, 1.7 * kq); pin(c, 0, 0); c.restore()
    hx_, j = jump(t); j /= WBS; walt15(c, WBX + hx_, BASE - h[2], WBS, A.params(t, fat=0.74, bills=2, lift=j, feet_lift=(j, j)))

# ================================================================== 4. back to one week; the form
W3X, W3Y, W3S = 230, 885, 0.8; MX3 = 500; BARX, BARY, BARH, SLW = 455, 236, 96, 15; BARW = 52 * SLW
CX0, CY0, CX1, CY1 = 1150, 140, 1810, 820
TCUTS = WT("c11", "cut"); TDIV = WT("c11", "fifty-two") - 0.05; TSL = WT("c11", "this") - 0.05; T92 = WT("c11", "ninety-two") - 0.05
TSIG = WT("c12", "filled") - 0.05; TFADE = CS("c12") - 0.35; TCARD = WT("c12", "clue") - 0.1; TDAY = WT("c12", "started") - 0.05; TW4 = WT("c12", "w") - 0.05
TP0 = CE("c12") + 0.08; TN0, TN1 = TP0 + 0.3, TP0 + 1.05; TAR0, TAR1 = TP0 + 1.2, TP0 + 1.65
TROW = [WT("c13", "single") - 0.05, WT("c13", "a") - 0.03, WT("c13", "kids") - 0.05]
NOTE, NOTE_XY, NOTE_ROT, NOTE_SZ = "I signed this?!", (800, 286), -4.0, 108; SIGN = (CX0 + 290, CY0 + 606)
_r = random.Random(5)
_a0, _c0, _b0 = (1040, 350), (1110, 640), (SIGN[0] - 16, SIGN[1] - 2)
ARW = wob([((1 - u) ** 2 * _a0[0] + 2 * u * (1 - u) * _c0[0] + u * u * _b0[0], (1 - u) ** 2 * _a0[1] + 2 * u * (1 - u) * _c0[1] + u * u * _b0[1]) for u in [i / 24 for i in range(25)]], 1.5, _r, 9)
ARWB = wob([(x + 1.5, y - 1.2) for x, y in ARW], 1.0, _r, 9)
SIG = wob([(SIGN[0] + 7.5 * i, SIGN[1] - 26 * math.sin(i * 0.95) * math.exp(-i * 0.035) - (10 if i % 7 == 3 else 0)) for i in range(34)], 1.2, random.Random(8), 6)
def note_tip(fr):
    w = T(NOTE, NOTE_SZ, PENCIL, CAVEAT, 700).width(); r = math.radians(NOTE_ROT); lx, ly = -w / 2 + w * fr, 14 + 9 * math.sin(fr * 46)
    return (NOTE_XY[0] + lx * math.cos(r) - ly * math.sin(r), NOTE_XY[1] + lx * math.sin(r) + ly * math.cos(r))
def pencil_pos(t):
    off = (2120.0, 1210.0)
    if t < TN0: return mix(off, note_tip(0.0), E("out", (t - TP0) / (TN0 - TP0)))
    if t < TN1: return note_tip(lin(t, TN0, TN1))
    if t < TAR0: return mix(note_tip(1.0), ARW[0], E("io", (t - TN1) / (TAR0 - TN1)))
    if t < TAR1: return ARW[min(len(ARW) - 1, int(len(ARW) * lin(t, TAR0, TAR1)))]
    return mix(ARW[-1], (ARW[-1][0] + 90, ARW[-1][1] + 60), E("out", (t - TAR1) / 0.4))
def cbx(c, x, y, sz=26): c.drawRRect(RR(x, y - sz / 2, x + sz, y + sz / 2, 4), F(WHITE)); c.drawRRect(RR(x, y - sz / 2, x + sz, y + sz / 2, 4), S(NAVY, 3))
def card(c, t, dx):
    """the form, redrawn in a simplified way (Form W-4, 2027 draft: steps 1-5)"""
    c.save(); c.translate(dx, 0); x0, y0 = CX0, CY0
    c.drawRRect(RR(CX0 + 10, CY0 + 12, CX1 + 10, CY1 + 12, 12), F(NAVY, 34)); c.drawRRect(RR(CX0, CY0, CX1, CY1, 12), F(PAPER2)); c.drawRRect(RR(CX0, CY0, CX1, CY1, 12), S(NAVY, 5))
    hi = [(y0 + 160, y0 + 268), (y0 + 292, y0 + 352), (y0 + 380, y0 + 440)]
    for i, (ya, yb) in enumerate(hi):                                            # the marker follows the voice down the form
        kq = lin(t, TROW[i], TROW[i] + 0.3) * (1 - (lin(t, TROW[i + 1] - 0.1, TROW[i + 1] + 0.15) if i < 2 else 0.0))
        if kq > 0: c.drawRRect(RR(x0 + 22, ya, x0 + 22 + (CX1 - CX0 - 44) * min(1, lin(t, TROW[i], TROW[i] + 0.3)), yb, 8), F(GOLD, 120 * kq))
    L(c, "Form W-4", x0 + 40, y0 + 62, 52, NAVY, LORA, 700, "l", sc=1 + 0.1 * dmp(t - TW4, 3.0, 0.3)); L(c, "Employee's Withholding Certificate", x0 + 40, y0 + 110, 25, NAVY, LORA_I, 600, "l", a=0.85)
    c.drawLine(x0 + 30, y0 + 140, CX1 - 30, y0 + 140, S(NAVY, 3.5)); ku = lin(t, TW4, TW4 + 0.35)
    if ku > 0: c.drawLine(x0 + 40, y0 + 92, x0 + 40 + 238 * ku, y0 + 92, S(CORAL, 5))
    for i, (yy, ttl) in enumerate(((y0 + 190, "Filing status"), (y0 + 322, "More than one job?"), (y0 + 410, "Children and other dependents"), (y0 + 500, "Other income · deductions · extra"), (y0 + 590, "Sign here"))):
        L(c, f"STEP {i + 1}", x0 + 40, yy, 17, NAVY, MONT, 800, "l", a=0.6); L(c, ttl, x0 + 126, yy, 28, NAVY, LORA, 600, "l", a=0.65 if i == 3 else 1.0)
        if i in (1, 2): cbx(c, CX1 - 76, yy)
        if i in (3, 4): c.drawLine(x0 + (566 if i == 3 else 270), yy + 16, CX1 - 46, yy + 16, S(NAVY, 2.5, 150))
    for xo, nm in ((126, "Single"), (252, "Married"), (388, "Head of household")): cbx(c, x0 + xo, y0 + 240); L(c, nm, x0 + xo + 32, y0 + 240, 22, NAVY, LORA, 500, "l")
    kc = lin(t, TROW[0] + 0.05, TROW[0] + 0.3)
    if kc > 0:
        pts = [(x0 + 130, y0 + 240), (x0 + 138, y0 + 250), (x0 + 156, y0 + 224)]; c.drawLine(*pts[0], *mix(pts[0], pts[1], min(1, kc * 2.5)), S(CORAL, 5.5))
        if kc > 0.4: c.drawLine(*pts[1], *mix(pts[1], pts[2], (kc - 0.4) / 0.6), S(CORAL, 5.5))
    c.drawPath(path_of(SIG[:max(2, int(len(SIG) * lin(t, TSIG, TSIG + 0.75)))]), S(NAVY, 4, 255 if t >= TSIG else 0)); L(c, "date: first day on the job", CX1 - 46, y0 + 640, 19, NAVY, LORA_I, 500, "r", a=0.7)
    L(c, "a simplified drawing of the form", CX0 + 40, CY1 - 20, 18, NAVY, LORA_I, 500, "l", a=0.55)
    ks = stamp(t, TDAY, 0.18)
    if ks > 0: plate(c, "DAY ONE", CX1 - 110, y0 + 60, 28, GOLD, NAVY, ks, -7, pad=16)
    c.restore()
def s_form(c, t):
    ground(c); fa = 1 - lin(t, TFADE, TFADE + 0.3)
    if fa > 0:                                                                   # the year's tax, cut back into 52 slices
        nb = int(52 * lin(t, TCUTS, TCUTS + 0.55) + 1e-6); L(c, "the year's tax: about $4.8K", BARX, BARY - 40, 34, NAVY, LORA_I, 600, "l", a=fa)
        c.drawRect(R(BARX + 6, BARY + 8, BARX + BARW + 6, BARY + BARH + 8), F(NAVY, 34 * fa))
        us = E("io", (t - TSL) / 0.5) if t >= TSL else 0.0
        if us > 0: c.drawRect(R(BARX, BARY, BARX + SLW, BARY + BARH), F(PAPER2, 255 * fa))
        c.drawRect(R(BARX + (SLW if us > 0 else 0), BARY, BARX + BARW, BARY + BARH), F(CORAL, 255 * fa))
        for i in range(1, nb + 1):
            if i < 52: c.drawLine(BARX + SLW * i, BARY + 2, BARX + SLW * i, BARY + BARH - 2, S(NAVY, 2, 200 * fa))
        c.drawRect(R(BARX, BARY, BARX + BARW, BARY + BARH), S(NAVY, 5, 255 * fa))
        ks = pop(t, TDIV, 0.22)
        if ks > 0: plate(c, "÷ 52", BARX + BARW + 90, BARY + BARH / 2, 40, NAVY, CREAM, ks, -2, pad=16, a=fa)
        if t >= TSL and us < 1:                                                  # this week's slice goes into the machine
            p = flight((BARX + SLW / 2, BARY + BARH / 2), (MX3 + MW / 2, MTOP - 30), us, 60); c.drawRect(R(p[0] - SLW / 2, p[1] - BARH / 2, p[0] + SLW / 2, p[1] + BARH / 2), F(CORAL)); c.drawRect(R(p[0] - SLW / 2, p[1] - BARH / 2, p[0] + SLW / 2, p[1] + BARH / 2), S(GOLD, 5))
    u92 = E("io", (t - T92) / 0.45) if t >= T92 else 0.0
    if 0 < u92 < 1: p = flight((W3X + 20, 520), (MX3 + 4, 650), u92, 110); c.drawRect(R(p[0] - 34, p[1] - 20, p[0] + 34, p[1] + 20), F(CORAL)); c.drawRect(R(p[0] - 34, p[1] - 20, p[0] + 34, p[1] + 20), S(NAVY, 5))
    machine(c, MX3, t, "≈ $92" if t >= T92 + 0.4 else ("÷ 52" if t >= TSL + 0.5 else ""), None, 5 * dmp(t - TSL - 0.5, 4.0, 0.3) + 5 * dmp(t - T92 - 0.45, 4.0, 0.3), 1 + 0.25 * dmp(t - T92 - 0.4, 3.0, 0.3))
    ks = stamp(t, T92 + 0.4, 0.18)
    if ks > 0: plate(c, "≈ $92", MX3 + MW / 2, 452, 68, CORAL, CREAM, ks, -2); L(c, "federal income tax, this week", MX3 + MW / 2, 524, 26, NAVY, LORA_I, 600, a=0.9 * lin(t, T92 + 0.7, T92 + 1.0))
    if t >= TCARD: card(c, t, 820 * (1 - E("out", (t - TCARD) / 0.55)) - 10 * dmp(t - TCARD - 0.55, 2.6, 0.3))
    walt15(c, W3X, W3Y, W3S, A.params(t, fat=FAT3(t), bills=2))
    if t >= TN0:                                                                 # the owner's pencil
        im = T(NOTE, NOTE_SZ, PENCIL, CAVEAT, 700); w, h_ = im.width(), im.height(); fr = lin(t, TN0, TN1)
        c.save(); c.translate(*NOTE_XY); c.rotate(NOTE_ROT); c.clipRect(R(-w / 2, -h_, -w / 2 + w * fr, h_)); pt = skia.Paint(AntiAlias=True); pt.setAlphaf(0.92)
        c.drawImage(im, -w / 2, -h_ / 2, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), pt); c.restore()
    if t >= TAR0:
        K.pencil_part(c, ARW, ARWB, lin(t, TAR0, TAR1)); kh = lin(t, TAR1 - 0.04, TAR1 + 0.1)
        if kh > 0:
            ux, uy = ARW[-1][0] - ARW[-4][0], ARW[-1][1] - ARW[-4][1]; m = math.hypot(ux, uy) + 1e-6; ux, uy = ux / m, uy / m
            for sg in (-1, 1): r = math.radians(150 * sg); c.drawLine(ARW[-1][0], ARW[-1][1], ARW[-1][0] + (ux * math.cos(r) - uy * math.sin(r)) * 36 * kh, ARW[-1][1] + (ux * math.sin(r) + uy * math.cos(r)) * 36 * kh, S(PENCIL, 7, 225))
    if TP0 <= t < TAR1 + 0.45: the_pencil(c, pencil_pos(t), 34, 640)

# ================================================================== 5. the real year
W4X, W4Y, W4S = 215, 885, 0.72; G4 = (470, 262, 46, 74, 10, 12); GONE = [29, 30, 31, 32]
RX0, RY0, RX1, RY1 = 1340, 150, 1830, 440; DLX, DLY, DLR = 1585, 716, 124; MBX = 1140
TMINI = CUT[4] + 0.12; TBL = [WT("c14", "leaves") - 0.02 + 0.24 * i for i in range(3)]; TNEV = WT("c14", "never") - 0.05
TGONE = WT("c14", "month") - 0.08; TELSE = WT("c14", "money") - 0.05
TRET = CS("c15") - 0.12; TAFTER = WT("c15", "after") - 0.05; TTR = WT("c15", "tax") - 0.03
TDIAL = CE("c15") + 0.12; TLFT = WT("c16", "too") - 0.02; TREF = WT("c16", "comes") - 0.12; TRGT = WT("c16", "too", 1) - 0.04; TBILL = WT("c16", "bill") - 0.4
TMB = WT("c17", "the") - 0.08; TFLAG = WT("c17", "address") - 0.05; FD = 0.5
HANDR = (W4X + W4S * 236, W4Y + W4S * (-300 - LEG1) - 34)                        # where the refund lands: just over Walt's raised right hand
NDL = Track(0.0).to(TLFT, -58.0, 0.45, "back").to(TRGT, 58.0, 0.5, "back").to(CS("c17") - 0.35, 0.0, 0.5, "io")
def s_year(c, t):
    ground(c)
    # the form, small: what it leaves blank
    dy = -420 * (1 - E("out", (t - TMINI) / 0.45)) + 8 * dmp(t - TMINI - 0.45, 2.6, 0.3) if t >= TMINI else -420
    c.save(); c.translate(0, dy); c.translate(60, 150); c.scale(1.25, 1.25); c.translate(-70, -170); c.drawRRect(RR(76, 178, 246, 388, 10), F(NAVY, 34)); c.drawRRect(RR(70, 170, 240, 380, 10), F(PAPER2)); c.drawRRect(RR(70, 170, 240, 380, 10), S(NAVY, 4.5))
    L(c, "Form W-4", 86, 204, 27, NAVY, LORA, 700, "l"); c.drawLine(84, 228, 226, 228, S(NAVY, 3))
    for i in range(3):
        yy = 258 + 36 * i; L(c, f"STEP {i + 2}", 84, yy, 14, NAVY, MONT, 800, "l", a=0.65); kq = lin(t, TBL[i], TBL[i] + 0.2); bump = 1 + 0.25 * dmp(t - TBL[i], 3.0, 0.3)
        c.drawRRect(RR(152, yy - 11 * bump, 226, yy + 11 * bump, 5), S(mixc(NAVY, CORAL, kq), 3 + kq, 255, dash=(6, 5)))
    L(c, "left blank", 155, 363, 18, CORAL, LORA_I, 600, a=lin(t, TBL[2] + 0.1, TBL[2] + 0.4)); c.restore()
    # the pretend year, and what the real one does to it
    L(c, "THE PRETEND YEAR", G4[0], 226, 28, NAVY, MONT, 800, "l")
    for i in range(52):
        cx, cy = gslot(G4, i); rp = 1 + 0.14 * dmp(t - TNEV - 0.035 * (i % 13), 3.0, 0.35)
        if i in GONE:
            t0 = TGONE + 0.09 * GONE.index(i); u = E("in", (t - t0) / 0.5) if t >= t0 else 0.0
            if t >= t0: c.drawRRect(RR(cx - 23, cy - 37, cx + 23, cy + 37, 6), S(CORAL, 3, 255 * lin(t, t0, t0 + 0.2), dash=(7, 5)))
            if u < 1: tile(c, G4, cx + 30 * u, cy + 430 * u, False, rp, 70 * u, None, 255 * (1 - u * u))
        else: tile(c, G4, cx, cy, i == 0, rp)
    cxg = (gslot(G4, GONE[0])[0] + gslot(G4, GONE[-1])[0]) / 2; ks = pop(t, TGONE + 0.75, 0.22)
    if ks > 0: plate(c, "NO PAY", cxg, gslot(G4, GONE[0])[1], 27, CORAL, CREAM, ks, -3, pad=13)
    for i in range(6):                                                           # money earned somewhere else: payroll's copies do not include it
        tile(c, G4, 502 + 58 * i, 690, False, pop(t, TELSE + 0.07 * i, 0.2), 0.0, PLUM)
    L(c, "another job", 838, 690, 30, PLUM, LORA_I, 600, "l", a=lin(t, TELSE + 0.45, TELSE + 0.75))
    # the tax return: the real count
    if t >= TRET:
        dy = -560 * (1 - E("out", (t - TRET) / 0.5)) + 10 * dmp(t - TRET - 0.5, 2.6, 0.3); c.save(); c.translate(0, dy)
        c.drawRRect(RR(RX0 + 10, RY0 + 12, RX1 + 10, RY1 + 12, 12), F(NAVY, 34)); c.drawRRect(RR(RX0, RY0, RX1, RY1, 12), F(PAPER2)); c.drawRRect(RR(RX0, RY0, RX1, RY1, 12), S(NAVY, 5))
        L(c, "TAX RETURN", RX0 + 30, RY0 + 54, 42, NAVY, LORA, 700, "l", sc=1 + 0.1 * dmp(t - TTR, 3.0, 0.3)); L(c, "the real year, counted once", RX0 + 30, RY0 + 98, 24, NAVY, LORA_I, 600, "l", a=0.85); c.drawLine(RX0 + 24, RY0 + 124, RX1 - 24, RY0 + 124, S(NAVY, 3.5))
        for i, s_ in enumerate(("tax on the real year", "already taken from paychecks")): L(c, s_, RX0 + 30, RY0 + 160 + 44 * i, 24, NAVY, LORA, 500, "l"); c.drawLine(RX1 - 120, RY0 + 174 + 44 * i, RX1 - 30, RY0 + 174 + 44 * i, S(NAVY, 2.5, 150))
        c.drawLine(RX0 + 24, RY0 + 230, RX1 - 24, RY0 + 230, S(NAVY, 2.5, 150)); L(c, "the difference", RX0 + 30, RY0 + 260, 25, NAVY, MONT, 800, "l"); c.drawRRect(RR(RX1 - 126, RY0 + 240, RX1 - 28, RY0 + 280, 6), S(NAVY, 3.5))
        sg = "+" if TREF <= t < TRGT else ("−" if t >= TBILL + FD else "?"); L(c, sg, RX1 - 77, RY0 + 259, 34, DGREEN if sg == "+" else (CORAL if sg == "−" else NAVY), MONT, 900, sc=1 + 0.3 * dmp(t - (TREF if sg == "+" else TBILL + FD), 3.0, 0.3))
        ks = stamp(t, TAFTER, 0.18)
        if ks > 0: plate(c, "AFTER DEC 31", RX1 - 118, RY0 + 6, 24, GOLD, NAVY, ks, -5, pad=14)
        c.restore()
    kd = pop(t, TDIAL, 0.25)                                                     # the needle from chapter 4, with its two ends named
    if kd > 0:
        c.save(); c.translate(DLX, DLY); c.scale(kd, kd); ov = R(-DLR, -DLR, DLR, DLR)
        c.drawArc(ov, 180, 180, True, F(PAPER2)); c.drawArc(ov, 180, 78, False, S(DGREEN, 20)); c.drawArc(ov, 282, 78, False, S(CORAL, 20)); c.drawArc(ov, 180, 180, True, S(NAVY, 5))
        a_ = NDL(t) + (7 * math.sin(2.3 * t) + 4 * math.sin(5.9 * t) if (t < TLFT or t > CS("c17") + 0.1) else 0.0)
        c.save(); c.rotate(a_); c.drawLine(0, 0, 0, -(DLR - 30), S(NAVY, 8)); c.restore(); c.drawCircle(0, 0, 13, F(NAVY)); c.restore()
        L(c, "REFUND", DLX - DLR + 6, DLY + 34, 24, DGREEN, MONT, 900, a=min(1, kd), sc=1 + 0.25 * dmp(t - TLFT - 0.4, 3.0, 0.3)); L(c, "BILL", DLX + DLR - 20, DLY + 34, 24, CORAL, MONT, 900, a=min(1, kd), sc=1 + 0.25 * dmp(t - TRGT - 0.45, 3.0, 0.3))
    SRC = (RX0 + 60, RY1 + 10)
    if TREF <= t < TRGT + 0.45:                                                  # too much taken: it comes back ... and if too little, it goes again, with one more
        if t < TREF + FD: p = flight(SRC, HANDR, E("io", (t - TREF) / FD), 170); rot_ = 200 * (1 - E("io", (t - TREF) / FD))
        elif t < TRGT: p, rot_ = (HANDR[0], HANDR[1] - 6 * abs(math.sin((t - TREF - FD) * 6)) * math.exp(-(t - TREF - FD) * 3)), 0.0
        else: u = E("io", (t - TRGT) / 0.45); p = flight(HANDR, SRC, u, 150); rot_ = -200 * u
        bill(c, p[0], p[1], rot_ + 8, 0.8)
    if TBILL <= t < TBILL + FD: u = E("io", (t - TBILL) / FD); p = flight((W4X, 500), SRC, u, 230); bill(c, p[0], p[1], -220 * u, 0.8)
    # next: the address
    if t >= TMB:
        k = E("back", (t - TMB) / 0.45); c.save(); c.translate(MBX, 860); c.scale(1, max(0.001, k)); c.drawOval(R(-70, -9, 70, 9), F(NAVY, 34)); c.drawRect(R(-9, -170, 9, 0), F(LEATH_D)); c.drawRect(R(-9, -170, 9, 0), S(NAVY, 5))
        fl_ = E("back", (t - TFLAG) / 0.35) if t >= TFLAG else 0.0
        bx = skia.Path(); bx.moveTo(-84, -160); bx.lineTo(-84, -214); bx.quadTo(-84, -250, -48, -250); bx.lineTo(48, -250); bx.quadTo(84, -250, 84, -214); bx.lineTo(84, -160); bx.close(); c.drawPath(bx, F(NAVY)); c.drawPath(bx, S(NAVY, 6))
        c.drawRRect(RR(-70, -236, 70, -174, 10), S(CREAM, 2.5, 140)); L(c, "STATE: ?", 0, -204, 25, CREAM, MONT, 900, sc=1 + 0.2 * dmp(t - TFLAG, 3.0, 0.3))
        c.save(); c.translate(92, -176); c.rotate(-90 * fl_); c.drawLine(0, 0, 62, 0, S(NAVY, 10)); c.drawRect(R(40, -34, 76, 0), F(CORAL)); c.drawRect(R(40, -34, 76, 0), S(NAVY, 5)); c.restore(); c.drawCircle(92, -176, 8, F(CREAM)); c.drawCircle(92, -176, 8, S(NAVY, 4)); c.restore()
    held = TREF + FD <= t < TRGT
    walt15(c, W4X, W4Y, W4S, A.params(t, fat=FAT4(t), bills=1 if t >= TBILL + 0.05 else 2))

# ================================================================== Walt's acting
FAT2 = Track(0.80).to(T10_ + 0.2, 0.77, 0.45, "back").to(T12_ + 0.2, 0.74, 0.45, "back")
FAT3 = Track(0.80).to(T92 + 0.1, 0.765, 0.45, "back")
FAT4 = Track(0.80).to(TREF + FD, 0.83, 0.4, "back").to(TRGT + 0.2, 0.80, 0.4, "back").to(TBILL + 0.1, 0.765, 0.45, "back")
REST_L, REST_R = (-196, -76), (196, -76)
def hand1(px): return BC(W1X, W1Y, W1S, px, 650)
A = Actor("neutral", (0.9, -0.1))
A.cut(0.0, "neutral", (0.9, -0.1), 0.45, 0.2, REST_L, hand1(382))
A.arms(0.05, R=hand1(449), dur=0.4, ez="out", arc=0.0); A.kick("sq", 0.08, 0.8); A.face(0.35, "think", 0.25); A.arms(0.85, R=hand1(500), dur=0.36, ez="io", arc=0.0); A.kick("sq", 0.88, 0.9); A.arms(1.3, R=REST_R, dur=0.45)
A.look.to(1.25, (0.95, 0.1), 0.14, "out"); A.kick("tab", 1.25, 3); A.face(1.4, "neutral", 0.3, br=0.5)
A.look.to(TGRID, (0.95, -0.75), 0.16, "out"); A.face(TGRID + 0.3, "surprised", 0.2, br=0.6); A.kick("lift", TGRID + 0.3, -4)
A.look.to(TTHIS - 0.02, (0.95, 0.0), 0.12, "out"); A.look.to(TTHIS + 0.1, (0.95, -0.7), 0.4, "io"); A.face(TTHIS + 0.5, "happy", 0.25); A.kick("sq", TTHIS + 0.5, 0.7)
A.pdirR.to(TPB[0] - 0.4, -28.0, 0.01); A.arms(TPB[0] - 0.3, R=(250, -260), dur=0.4, lead="R"); A.gesture(TPB[0] - 0.1, "pointR", 1.0); A.kick("tab", TPB[0], 2.5); A.kick("tab", TPB[1], 2.5); A.kick("sq", TPB[1], 0.6)
A.gesture(CE("c1") + 0.15, "pointR", 0.0, 0.2); A.arms(CE("c1") + 0.25, R=REST_R, dur=0.45, lead="R"); A.look.to(CE("c1") + 0.3, (0.9, 0.2), 0.3, "io")
A.face(TFLASH - 0.15, "think", 0.2); A.look.to(TFLASH, (0.95, 0.35), 0.12, "out"); A.face(TFLASH + 0.08, "surprised", 0.12); A.kick("sq", TFLASH + 0.05, -1.4).kick("lift", TFLASH + 0.05, -8).kick("sway", TFLASH + 0.05, -4); A.arms(TFLASH + 0.05, L=(-236, -200), R=(236, -210), dur=0.2, ez="out")
A.arms(TFLASH + 0.75, L=REST_L, R=REST_R, dur=0.45); A.look.to(TC0, (0.95, 0.1), 0.12, "out"); A.look.to(TC0 + 0.1, (0.98, -0.85), 0.5, "io")
for _i in range(4): A.look.to(TC0 + 0.6 + 0.62 * _i, (0.99, -0.8 + 0.16 * _i), 0.14, "out"); A.look.to(TC0 + 0.6 + 0.62 * _i + 0.16, (0.82, -0.8 + 0.16 * _i), 0.4, "io"); A.kick("tab", TC0 + 0.6 + 0.62 * _i, 1.8)
A.face(TC0 + 1.2, "aha", 0.3); A.face(TC1 + 0.1, "happy", 0.3)
A.look.to(T52 - 0.05, (0.9, 0.3), 0.14, "out"); A.kick("sq", T52, 0.7); A.look.to(TCOP - 0.05, (0.97, -0.6), 0.14, "out"); A.kick("tab", TCOP, 3); A.arms(TPK - 0.45, R=(250, -260), dur=0.4, lead="R"); A.gesture(TPK - 0.25, "pointR", 1.0); A.kick("sq", TPK, 0.8)
A.gesture(TYEAR - 0.05, "pointR", 0.0, 0.2); A.arms(TYEAR + 0.05, R=REST_R, dur=0.45, lead="R"); A.kick("tab", TYEAR + 0.1, 3)
A.look.to(T58 - 0.05, (0.97, 0.2), 0.14, "out"); A.kick("sq", T58, 1.2).kick("lift", T58, -6); A.face(T58 + 0.08, "surprised", 0.16); A.face(T58 + 0.7, "joy", 0.25); A.arms(T58 + 0.65, L=(-150, -396), R=(150, -396), dur=0.4, ez="out"); A.kick("sq", T58 + 0.75, 1.5)
# the stairs
A.cut(CUT[1], "happy", (0.9, 0.5), 0.45, 0.0)
A.look.to(TROLL + 0.05, (0.8, 0.9), 0.12, "out"); A.look.to(TROLL + 0.15, (0.99, 0.85), 0.6, "io"); A.kick("tab", TROLL + 0.7, 3); A.look.to(TOUTL, (0.95, 0.2), 0.14, "out"); A.face(TOUTL + 0.2, "think", 0.3); A.look.to(TOUTL + 0.15, (0.99, -0.2), 0.5, "io")
A.look.to(TSEG[0] - 0.03, (0.9, 0.9), 0.14, "out"); A.kick("tab", TSEG[0], 2.5); A.pdirR.to(TSEG[0], 38.0, 0.01); A.arms(TSEG[0] + 0.9, R=(250, -110), dur=0.4, lead="R"); A.gesture(TSEG[0] + 1.0, "pointR", 1.0); A.arms(TSEG[0] + 1.45, R=(275, -100), dur=0.35, lead="R"); A.kick("sq", TCNT[0], 0.9); A.gesture(TNO - 0.25, "pointR", 0.0, 0.15); A.look.to(TNO - 0.05, (0.9, 0.55), 0.14, "out"); A.face(TNO + 0.08, "joy", 0.2); A.kick("sq", TNO, 1.2).kick("lift", TNO, -6); A.arms(TNO + 0.05, R=(220, -250), dur=0.35, ez="out", lead="R"); A.gesture(TNO + 0.2, "thumbR", 1.0)
A.gesture(TSEG[1] - 0.3, "thumbR", 0.0, 0.2); A.arms(TSEG[1] - 0.2, R=REST_R, dur=0.45, lead="R"); A.face(TSEG[1] - 0.1, "happy", 0.25)
A.look.to(TSEG[1] - 0.03, (0.95, 0.9), 0.14, "out"); A.kick("tab", TSEG[1], 2.5); A.look.to(T10_, (0.97, 0.6), 0.12, "out"); A.look.to(T10_ + 0.08, (0.97, 0.05), 0.42, "io"); A.face(T10_ + 0.25, "surprised", 0.18, br=0.6); A.kick("sq", T10_ + 0.5, 1.2).kick("lift", T10_ + 0.5, -6); A.face(T10_ + 0.9, "worried", 0.3)
A.look.to(TSEG[2] - 0.03, (0.99, 0.9), 0.14, "out"); A.kick("tab", TSEG[2], 2.5); A.look.to(T12_, (0.99, 0.5), 0.12, "out"); A.look.to(T12_ + 0.08, (0.99, -0.15), 0.42, "io"); A.face(T12_ + 0.25, "surprised", 0.16); A.kick("sq", T12_ + 0.5, 1.5).kick("lift", T12_ + 0.5, -7).kick("sway", T12_ + 0.5, 3)
A.arms(T12_ + 0.55, L=(-140, -166), R=(140, -166), dur=0.4); A.face(T12_ + 0.75, "worried", 0.25, br=0.8)
# on the top step
A.cut(CUT[2], "worried", (-0.3, 0.7), -0.2, 0.3)
for _t0, _d, _dx, _h in HOPS: A.kick("sq", _t0, 1.2); A.kick("sq", _t0 + _d, 1.0).kick("tab", _t0 + _d, 3)
A.pdirL.to(TONLY, 100.0, 0.01); A.arms(TONLY + 0.75, L=(-150, -60), dur=0.35); A.gesture(TONLY + 0.85, "pointL", 1.0); A.gesture(TTOP + 0.5, "pointL", 0.0, 0.2)
A.look.to(CS("c8") + 0.05, (-0.6, 0.95), 0.14, "out"); A.kick("tab", CS("c8") + 0.1, 3); A.tremble.to(CS("c8"), 1.0, 0.2); A.tremble.to(TBR, 0.0, 0.3)
A.look.to(TBR - 0.02, (-0.95, -0.35), 0.14, "out"); A.turn.to(TBR, -0.5, 0.35); A.face(TBR + 0.15, "surprised", 0.18); A.kick("sq", TBR + 0.2, 1.2).kick("lift", TBR + 0.2, -6); A.arms(TBR + 0.3, L=(-140, -166), R=(140, -166), dur=0.4); A.face(TBR + 0.9, "worried", 0.3, br=0.8)
A.arms(TONLY - 0.2, L=REST_L, R=REST_R, dur=0.4); A.look.to(TONLY, (-0.95, 0.5), 0.14, "out"); A.look.to(TONLY + 0.1, (-0.99, 0.75), 0.4, "io"); A.face(TONLY + 0.4, "think", 0.3); A.look.to(TTOP - 0.03, (0.0, 0.95), 0.14, "out"); A.turn.to(TTOP, 0.0, 0.3); A.kick("sq", TTOP, 1.0); A.face(TTOP + 0.2, "aha", 0.22)
for _i in range(3): A.look.to(TAM[_i] - 0.03, (-0.99 + 0.3 * _i, 0.8), 0.12, "out"); A.kick("tab", TAM[_i], 2.5)
A.face(TAM[0], "neutral", 0.25, br=0.5); A.turn.to(TAM[0], -0.45, 0.3); A.look.to(T4809 - 0.03, (-0.97, -0.45), 0.14, "out"); A.kick("sq", T4809, 1.2).kick("lift", T4809, -6); A.face(T4809 + 0.08, "surprised", 0.16); A.face(T4809 + 0.9, "worried", 0.3)
A.look.to(TLEV, (0.0, 0.95), 0.12, "out"); A.turn.to(TLEV, 0.0, 0.3); A.arms(TLEV + 0.02, L=(-236, -150), R=(236, -150), dur=0.3, ez="out"); A.tremble.to(TLEV, 1.0, 0.15); A.tremble.to(TLEV + 0.8, 0.0, 0.2); A.face(TLEV + 0.1, "surprised", 0.16)
A.kick("sq", TLEV + 0.8, 1.2).kick("tab", TLEV + 0.8, 4); A.arms(TLEV + 0.9, L=REST_L, R=REST_R, dur=0.45); A.face(T8 + 0.15, "happy", 0.25); A.look.to(T8, (-0.9, 0.9), 0.14, "out"); A.turn.to(T8, -0.4, 0.3)
A.look.to(TNOT - 0.05, (0.75, -0.9), 0.14, "out"); A.turn.to(TNOT, 0.35, 0.3); A.face(TNOT + 0.1, "joy", 0.2); A.kick("sq", TNOT + 0.1, 0.9); A.arms(TNOT + 0.05, R=(230, -250), dur=0.35, ez="out", lead="R"); A.gesture(TNOT + 0.2, "thumbR", 1.0)
A.gesture(TUN - 0.25, "thumbR", 0.0, 0.2); A.arms(TUN - 0.1, L=(-236, -150), R=(236, -150), dur=0.3); A.face(TUN, "surprised", 0.16); A.tremble.to(TUN, 1.0, 0.15); A.tremble.to(TUN + 0.5, 0.0, 0.2); A.kick("sq", TUN + 0.5, 1.0); A.arms(TUN + 0.55, L=REST_L, R=REST_R, dur=0.4); A.face(TUN + 0.6, "worried", 0.25)
A.look.to(TRAISE, (0.99, 0.6), 0.14, "out"); A.turn.to(TRAISE, 0.5, 0.3); A.face(TRAISE + 0.3, "think", 0.25); A.look.to(TADD, (0.99, 0.35), 0.14, "out"); A.kick("tab", TADD + 0.45, 3); A.face(TADD + 0.4, "surprised", 0.18, br=0.5)
A.look.to(T22, (0.99, -0.2), 0.14, "out"); A.look.to(TPIN[0] - 0.03, (-0.99, 0.8), 0.14, "out"); A.turn.to(TPIN[0], -0.5, 0.3); A.face(TPIN[0] + 0.1, "think", 0.25); A.look.to(TPIN[1], (-0.9, 0.85), 0.12, "out")
A.look.to(TJMP, (0.0, 0.9), 0.12, "out"); A.turn.to(TJMP, 0.0, 0.25); A.kick("sq", TJMP + 0.02, 1.8); A.arms(TJMP + 0.12, L=(-150, -396), R=(150, -396), dur=0.25, ez="out"); A.face(TJMP + 0.1, "neutral", 0.15, br=0.6); A.kick("sq", TJMP + 0.68, 1.6).kick("tab", TJMP + 0.68, 5)
A.arms(TJMP + 0.75, L=(-232, -150), R=(232, -150), dur=0.35); A.face(TJMP + 0.8, "worried", 0.25, br=0.8); A.look.to(TJMP + 0.85, (0.0, 0.05), 0.14, "out")
# the slice and the form
A.cut(CUT[3], "neutral", (0.7, -0.9), 0.4, 0.0)
A.look.to(TCUTS, (0.6, -0.95), 0.12, "out"); A.look.to(TCUTS + 0.08, (0.98, -0.9), 0.5, "io"); A.face(TCUTS + 0.3, "surprised", 0.2, br=0.5); A.look.to(TDIV - 0.03, (0.99, -0.92), 0.12, "out"); A.kick("tab", TDIV, 3)
A.look.to(TSL, (0.7, -0.95), 0.12, "out"); A.look.to(TSL + 0.1, (0.95, -0.3), 0.4, "io"); A.face(TSL + 0.3, "think", 0.25); A.kick("tab", TSL + 0.5, 3)
A.kick("sq", T92, -1.4).kick("lift", T92, -9).kick("sway", T92, 4); A.face(T92 + 0.02, "surprised", 0.12); A.look.to(T92 + 0.02, (0.6, -0.9), 0.1, "out"); A.look.to(T92 + 0.12, (0.9, 0.1), 0.35, "io"); A.arms(T92 + 0.05, L=(-236, -200), R=(236, -210), dur=0.2, ez="out")
A.look.to(T92 + 0.5, (0.95, -0.55), 0.14, "out"); A.face(T92 + 0.55, "worried", 0.25, br=0.8); A.arms(T92 + 0.6, L=(-140, -166), R=(140, -166), dur=0.4); A.kick("sq", T92 + 0.45, 0.9)
A.arms(TFADE, L=REST_L, R=REST_R, dur=0.45); A.look.to(TFADE + 0.1, (0.9, 0.0), 0.3, "io"); A.face(TFADE + 0.2, "neutral", 0.3, br=0.5)
A.look.to(TCARD + 0.05, (0.99, -0.3), 0.14, "out"); A.face(TCARD + 0.3, "surprised", 0.2, br=0.6); A.kick("tab", TCARD + 0.55, 3); A.kick("sq", TCARD + 0.55, 0.7); A.pdirR.to(TSIG - 0.5, -8.0, 0.01); A.look.to(TSIG, (0.99, 0.2), 0.14, "out"); A.arms(TSIG, R=(225, -215), dur=0.4, lead="R"); A.gesture(TSIG + 0.15, "pointR", 1.0); A.arms(TSIG + 0.5, R=(240, -200), dur=0.35, lead="R"); A.kick("sq", TSIG + 0.75, 0.8)
A.gesture(TDAY - 0.2, "pointR", 0.0, 0.15); A.arms(TDAY - 0.1, R=REST_R, dur=0.4, lead="R"); A.look.to(TDAY - 0.03, (0.99, -0.75), 0.14, "out"); A.kick("tab", TDAY, 2.5); A.kick("sq", TDAY, 0.8)
A.look.to(TW4, (0.97, -0.8), 0.12, "out"); A.face(TW4 + 0.1, "think", 0.3); A.kick("sq", TW4, 0.6)
A.look.to(TN0 - 0.05, (0.9, -0.6), 0.14, "out"); A.look.to(TN0 + 0.1, (0.97, -0.5), TN1 - TN0, "io"); A.face(TN1 - 0.1, "surprised", 0.2, br=0.5); A.look.to(TAR0 + 0.05, (0.98, -0.3), 0.14, "out"); A.look.to(TAR0 + 0.15, (0.99, 0.2), 0.4, "io")
A.look.to(TAR1 + 0.3, (0.0, 0.05), 0.14, "out"); A.turn.to(TAR1 + 0.32, 0.0, 0.4); A.arms(TAR1 + 0.3, L=(-232, -150), R=(232, -150), dur=0.4); A.face(TAR1 + 0.35, "worried", 0.25, br=0.8); A.kick("sq", TAR1 + 0.4, 0.9)
A.arms(TROW[0] - 0.3, L=REST_L, R=REST_R, dur=0.4); A.turn.to(TROW[0] - 0.25, 0.45, 0.3)
for _i in range(3): A.look.to(TROW[_i] - 0.03, (0.99, -0.55 + 0.25 * _i), 0.12, "out"); A.kick("tab", TROW[_i], 2.5)
A.face(TROW[0] + 0.1, "neutral", 0.25, br=0.5); A.face(TROW[2] + 0.2, "think", 0.3); A.kick("sq", TROW[2] + 0.1, 0.7)
# the real year
A.cut(CUT[4], "neutral", (0.3, -0.3), 0.2, 0.0)
A.look.to(TMINI + 0.05, (-0.5, -0.95), 0.14, "out"); A.turn.to(TMINI + 0.05, -0.3, 0.3); A.face(TMINI + 0.3, "surprised", 0.2, br=0.5); A.kick("sq", TMINI + 0.45, 0.8).kick("lift", TMINI + 0.45, -5)
for _i in range(3): A.kick("tab", TBL[_i], 2.2)
A.face(TBL[1], "think", 0.3); A.look.to(TNEV - 0.25, (0.9, -0.5), 0.14, "out"); A.turn.to(TNEV - 0.25, 0.45, 0.3); A.kick("sq", TNEV + 0.1, 0.6)
A.look.to(TGONE, (0.95, -0.35), 0.12, "out"); A.face(TGONE + 0.1, "surprised", 0.14); A.look.to(TGONE + 0.12, (0.95, 0.75), 0.5, "io"); A.kick("sq", TGONE + 0.1, -1.0).kick("lift", TGONE + 0.1, -7); A.arms(TGONE + 0.1, L=(-236, -200), R=(236, -210), dur=0.2, ez="out")
A.arms(TGONE + 0.75, L=REST_L, R=REST_R, dur=0.4); A.look.to(TGONE + 0.75, (0.95, -0.25), 0.14, "out"); A.face(TGONE + 0.8, "worried", 0.25)
A.look.to(TELSE, (0.99, -0.3), 0.12, "out"); A.face(TELSE + 0.2, "surprised", 0.18, br=0.5); A.kick("tab", TELSE + 0.2, 3); A.kick("sq", TELSE + 0.45, 0.7); A.face(TELSE + 0.9, "think", 0.3)
A.look.to(TRET, (0.99, -0.85), 0.12, "out"); A.look.to(TRET + 0.1, (0.99, -0.55), 0.4, "io"); A.face(TRET + 0.3, "surprised", 0.18); A.kick("sq", TRET + 0.5, 0.9).kick("lift", TRET + 0.5, -5); A.look.to(TAFTER - 0.03, (0.99, -0.7), 0.12, "out"); A.kick("tab", TAFTER, 3); A.face(TAFTER + 0.2, "think", 0.3); A.kick("sq", TTR, 0.6)
A.look.to(TDIAL, (0.99, -0.1), 0.14, "out"); A.kick("tab", TDIAL + 0.25, 3); A.look.to(TLFT, (0.99, -0.15), 0.12, "out"); A.face(TLFT + 0.3, "aha", 0.22)
A.look.to(TREF, (0.99, -0.5), 0.12, "out"); A.look.to(TREF + 0.1, (0.7, -0.6), 0.4, "io"); A.arms(TREF + 0.1, R=(236, -300), dur=0.38, ez="out", lead="R"); A.kick("sq", TREF + FD, 1.3).kick("lift", TREF + FD, -6); A.face(TREF + FD, "joy", 0.2)
A.face(TRGT + 0.1, "surprised", 0.14); A.look.to(TRGT + 0.05, (0.8, -0.6), 0.1, "out"); A.look.to(TRGT + 0.15, (0.99, -0.55), 0.35, "io"); A.kick("sq", TRGT + 0.1, -0.9); A.arms(TRGT + 0.5, R=REST_R, dur=0.4, lead="R"); A.face(TRGT + 0.5, "worried", 0.25)
A.kick("sq", TBILL, -1.2).kick("lift", TBILL, -8).kick("sway", TBILL, 4); A.look.to(TBILL, (0.3, -0.95), 0.1, "out"); A.look.to(TBILL + 0.1, (0.99, -0.55), 0.4, "io"); A.arms(TBILL + 0.1, L=(-140, -166), R=(140, -166), dur=0.4); A.face(TBILL + 0.3, "worried", 0.25, br=0.9)
A.arms(TMB - 0.3, L=REST_L, R=REST_R, dur=0.4); A.look.to(TMB, (0.97, 0.6), 0.12, "out"); A.look.to(TMB + 0.1, (0.97, 0.25), 0.35, "io"); A.face(TMB + 0.25, "surprised", 0.18); A.kick("sq", TMB + 0.45, 0.9).kick("lift", TMB + 0.45, -5)
A.look.to(TFLAG, (0.97, 0.15), 0.12, "out"); A.kick("tab", TFLAG, 3); A.face(TFLAG + 0.2, "think", 0.3); A.look.to(TFLAG + 0.8, (0.0, 0.05), 0.14, "out"); A.turn.to(TFLAG + 0.85, 0.0, 0.4); A.arms(TFLAG + 0.85, L=(-232, -150), R=(232, -150), dur=0.4); A.face(TFLAG + 0.9, "worried", 0.25, br=0.8)
A.blinks = [0.7, 1.9, TGRID + 0.9, TTHIS + 0.9, TPB[1] + 0.5, TFLASH + 0.5, TC0 + 0.4, TC0 + 1.5, TC0 + 2.4, TC1 + 0.4, T52 + 0.5, TYEAR + 0.4, T58 + 0.5, T58 + 1.6,
            CUT[1] + 0.5, TROLL + 1.0, TOUTL + 0.9, TSEG[0] + 0.5, TNO + 0.8, TSEG[1] + 0.4, T10_ + 1.2, TSEG[2] + 0.4, T12_ + 1.3,
            CUT[2] + 0.5, TBR + 0.7, TONLY + 0.9, TTOP + 0.6, TAM[1] + 0.2, T4809 + 0.6, T4809 + 1.7, TLEV + 1.0, T8 + 0.7, TNOT + 0.6, TUN + 0.7, TRAISE + 0.6, TADD + 0.7, T22 + 0.3, TPIN[1] + 0.4, TJMP + 1.0,
            CUT[3] + 0.3, TCUTS + 0.8, TDIV + 0.5, TSL + 0.8, T92 + 0.7, T92 + 1.7, TCARD + 0.9, TDAY + 0.5, TW4 + 0.6, TN0 + 0.4, TN1 + 0.3, TAR1 + 0.7, TROW[0] + 0.4, TROW[1] + 0.3, TROW[2] + 0.5,
            CUT[4] + 0.8, TBL[2] + 0.4, TNEV + 0.6, TGONE + 0.9, TELSE + 0.7, TRET + 0.9, TAFTER + 0.6, TTR + 0.5, TDIAL + 0.6, TLFT + 0.8, TREF + 0.9, TRGT + 0.8, TBILL + 0.9, TMB + 0.8, TFLAG + 0.5, TFLAG + 1.4]

SCENES = [s_copier, s_stairs, s_stairs, s_form, s_year]
ZOOM = [(1.0, W / 2, 560), (1.0, W / 2, 560), (1.05, 1010, 760), (1.0, W / 2, 560), (1.0, W / 2, 560)]
CHIPS = [(0.3, TGRID - 0.1, "$1,130.94 = this week's pay after 401(k) and health insurance (ch. 3)"),
         (TGRID, TFLASH - 0.1, "IRS: federal income tax is pay-as-you-go · employers withhold it from each paycheck"),
         (TFLASH, T52 - 0.1, "IRS Pub. 15-T: one paycheck × pay periods in a year (weekly = 52)"),
         (T52, CUT[1] - 0.05, "exact: $1,130.94 × 52 = $58,808.88"),
         (TOUTL, TSEG[0] - 0.1, "IRS IR-2026-133: tax rates for 2027, single filer"),
         (TSEG[0], TSEG[1] - 0.1, "IRS IR-2026-133: standard deduction for 2027, single = $16,600"),
         (TSEG[1], TSEG[2] - 0.1, "IRS IR-2026-133: 10% on the first $12,800 of taxable income"),
         (TSEG[2], CUT[2] - 0.05, "IRS IR-2026-133: 12% above $12,800, up to $52,025 of taxable income"),
         (TBR, TA0 - 0.1, "IRS: each rate applies only to the income inside its own bracket"),
         (TAM[0], TLEV - 0.1, "exact: $0 + $1,280.00 + $3,529.07 = $4,809.07"),
         (TLEV + 0.3, TUN - 0.1, "exact: $4,809.07 ÷ $58,808.88 = 8.2%"),
         (TRAISE, CUT[3] - 0.05, "Example: +$100 a week · IRS IR-2026-133: 22% starts above $52,025 taxable = $68,625 here"),
         (TCUTS, T92 - 0.1, "IRS Pub. 15-T: the year's tax ÷ pay periods in a year"),
         (T92, TFADE, "exact: $92.48 · 2027 tables are still a draft (IRS, 9 Nov 2026)"),
         (TCARD, TP0, "IRS: withholding depends on the amount earned and on Form W-4"),
         (TROW[0], CUT[4] - 0.05, "IRS Form W-4 (2027 draft): filing status · multiple jobs · dependents · other"),
         (TNEV, TRET - 0.1, "IRS Pub. 15-T method: each paycheck is figured as if the whole year looked like it"),
         (TRET, TDIAL - 0.05, "IRS: the year's income tax is settled on the tax return"),
         (TLFT, CS("c17") - 0.1, "IRS Form W-4: too much withheld = generally a refund · too little = generally tax owed"),
         (CS("c17"), DUR - 0.4, "Sources: IRS IR-2026-133 · Pub. 15-T and Form W-4 (2027 drafts) · opened 3 Dec 2026")]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    P_(0.05, "zip"); P_(0.45, "tick"); P_(0.85, "zip"); P_(1.25, "thud"); P_(1.45, "tick"); P_(TGRID, "zip"); [P_(TGRID + 0.12 + 0.16 * i, "tick") for i in range(3)]
    P_(TTHIS, "whoosh"); P_(TTHIS + 0.5); P_(TPB[0], "step"); P_(TPB[1], "step"); P_(TFLASH, "zip"); P_(TFLASH + 0.3, "sparkle"); P_(TFLASH + 0.6, "thud")
    [P_(tcopy(1 + 5 * i) + CFL, "tick") for i in range(11)]; P_(TC0, "zip"); P_(TC1, "step"); P_(T52, "thud"); P_(TCOP, "zip"); P_(TPK); P_(TYEAR, "zip"); [P_(TYEAR + 0.1 + 0.15 * i, "tick") for i in range(3)]; P_(T58, "thud"); P_(T58 + 0.12, "step"); P_(T58 + 0.75, "whoosh"); P_(T58 + 0.9, "sparkle")
    P_(TROLL, "zip"); [P_(TROLL + 0.15 + 0.14 * i, "tick") for i in range(4)]; P_(TROLL + 0.7, "step"); P_(TOUTL, "zip"); P_(TOUTL + 0.55, "tick")
    for j in range(3): P_(TSEG[j], "zip"); P_(TSEG[j] + 0.15 + (TCNT[j] - TSEG[j] - 0.15) * 0.5, "tick"); P_(TCNT[j], "tick")
    P_(TNO); P_(TNO + 0.3, "sparkle"); P_(T10_, "whoosh"); P_(T10_ + 0.5, "thud"); P_(T10_ + 0.42); P_(T12_, "whoosh"); P_(T12_ + 0.5, "thud"); P_(T12_ + 0.42); P_(T12_ + 0.9, "step")
    [P_(_t0 + _d, "step") for _t0, _d, _dx, _h in HOPS]; P_(TBR); P_(TBR + 0.2, "step"); P_(TONLY, "zip"); P_(TONLY + 0.9, "tick"); P_(TTOP, "thud"); P_(TTOP + 0.2)
    [P_(x, "thud") for x in TAM]; P_(T4809, "thud"); P_(T4809 + 0.12, "step"); P_(TLEV, "zip"); [P_(TLEV + 0.2 + 0.2 * i, "tick") for i in range(3)]; P_(TLEV + 0.8, "thud"); P_(T8); P_(T8 + 0.3, "sparkle"); P_(TNOT, "step")
    P_(TUN, "zip"); P_(TUN + 0.5, "thud"); P_(TRAISE, "whoosh"); P_(TRAISE + 0.5, "step"); P_(TADD, "zip"); P_(TADD + 0.45, "thud"); P_(T22, "zip"); P_(T22 + 0.4, "tick"); [P_(x) for x in TPIN]; P_(TJMP + 0.14, "whoosh"); P_(TJMP + 0.68, "thud"); P_(TJMP + 0.8, "step")
    P_(TCUTS, "zip"); [P_(TCUTS + 0.08 + 0.13 * i, "tick") for i in range(4)]; P_(TDIV); P_(TSL, "whoosh"); P_(TSL + 0.5, "thud"); P_(TSL + 0.7, "tick"); P_(T92, "whoosh"); P_(T92 + 0.45, "thud"); P_(T92 + 0.4)
    P_(TFADE, "whoosh"); P_(TCARD, "whoosh"); P_(TCARD + 0.55, "thud"); P_(TSIG, "zip"); P_(TSIG + 0.4, "tick"); P_(TDAY, "thud"); P_(TW4, "zip")
    P_(TP0, "whoosh"); [P_(TN0 + (TN1 - TN0) * i / 4, "tick") for i in range(4)]; [P_(TAR0 + (TAR1 - TAR0) * i / 3, "tick") for i in range(3)]; P_(TAR1 + 0.05, "step"); P_(TAR1 + 0.4, "step")
    for x in TROW: P_(x, "zip")
    P_(TROW[0] + 0.15)
    P_(TMINI, "whoosh"); P_(TMINI + 0.45, "thud"); [P_(x) for x in TBL]; P_(TNEV, "zip"); [P_(TNEV + 0.1 + 0.15 * i, "tick") for i in range(3)]
    [P_(TGONE + 0.09 * i, "whoosh") for i in (0, 2)]; [P_(TGONE + 0.09 * i + 0.5, "step") for i in (0, 3)]; P_(TGONE + 0.75); [P_(TELSE + 0.07 * i * 3, "pop") for i in range(2)]; P_(TELSE + 0.5, "tick")
    P_(TRET, "whoosh"); P_(TRET + 0.5, "thud"); P_(TAFTER, "thud"); P_(TTR, "step"); P_(TDIAL); P_(TLFT, "zip"); P_(TLFT + 0.45, "tick")
    P_(TREF, "whoosh"); P_(TREF + FD, "sparkle"); P_(TREF + FD + 0.05, "step"); P_(TRGT, "zip"); P_(TRGT + 0.5, "tick"); P_(TRGT + 0.05, "whoosh"); P_(TBILL, "whoosh"); P_(TBILL + FD, "thud"); P_(TBILL + 0.3, "step")
    P_(TMB, "zip"); P_(TMB + 0.45, "thud"); P_(TFLAG); P_(TFLAG + 0.9, "step")
    return E_

if __name__ == "__main__": film.cli(events)
