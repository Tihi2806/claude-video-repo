"""Round, estimated figures (pass before the join, 6.12.2026; made from the approved ch4.py by patch_r_ch4.py).
The Anatomy of a Paycheck, chapter 4 "From dollar one" (FICA: Social Security and Medicare). 16:9, 60 fps, voice D @ 1.0, long-form tempo v4, Walt v1.5.
Own plot: Walt pulls a cord and the pay stub rolls down; four letters print on it (F, I, C, A), each tug of the cord spells one out, then the
four tiles close ranks and the two taxes that hid behind them drop out. On payroll's press the paycheck runs under two ink rollers
(Social Security 6.2%, Medicare 1.45%) and both ink it from its very first dollar; the income-tax roller stays lifted over the first $319.23
(the owner pencils "from dollar ONE?!"). Then the ceiling: a year of Walt's paychecks lifts him to $62,012, not even a third of the way to
$192,300, while a pay twice the ceiling breaks through it at the end of June; Medicare has no ceiling; in January the count starts over and
Walt drops back to the floor. Last: the half that never passes through Walt. The employer pays both taxes again from its own drawer:
$91.23 from the paycheck, $182.46 received. A third, bigger box lands with a needle that will not settle (chapter 5).
Uses chapter 1 as a library (ch1.py + its cues.json: wipe, leader, pencil strokes). The plate is not shown in this chapter.
Figures opened 3.12.2026: SSA cbb.html (6.2% each for employees and employers; $192,300 for 2027, $184,500 for 2026; HI 1.45%, no limit
since 1993; self-employed 12.4% + 2.9%), SSA 2027 fact sheet (OASDI maximum taxable earnings $192,300, HI no limit), IRS Topic 751
(updated 9.11.2026: FICA = Federal Insurance Contributions Act = Social Security and Medicare taxes; 6.2% + 1.45% for each of employer and
employee; no wage base limit for Medicare; Additional Medicare Tax 0.9% above $200,000, no employer match), IRS "Understanding employment
taxes" (1.5.2026: employers withhold the employee share and pay the employer share; only Social Security has a wage base limit),
IRS IR-2026-133 (standard deduction 2027, single: $16,600). $1,192.54 = $1,232.00 − $39.46 health insurance (chapter 3).
usage: python3 ch4.py test T1 T2 ... | full T | chunk I N out.mp4 | events | n | cuts"""
import json, math, os, random, subprocess, sys
import numpy as np
from episodes.paycheck.shared import ch1 as K
from waltkit.scene import *
from waltkit.marks import T, L, wob, path_of, the_pencil, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS

# ------------------------------------------------------------------ the example, computed
GROSS, K401, HEALTH = 1232.00, 61.60, 39.46; FICAW = round(GROSS - HEALTH, 2); FEDW = round(GROSS - HEALTH - K401, 2)   # as chapter 3 left the paycheck
SS, MED = round(FICAW * 0.062, 2), round(FICAW * 0.0145, 2); HALF = round(SS + MED, 2); BOTH = round(2 * HALF, 2)
STD_WK = round(16600 / 52, 2); BASE = 192300; YEAR = round(FICAW * 52, 2); MAXSS = round(BASE * 0.062, 2); TWICE = 2 * BASE; TWICE_WK = TWICE / 52
assert (FICAW, FEDW, SS, MED, HALF, BOTH) == (1192.54, 1130.94, 73.94, 17.29, 91.23, 182.46) and (round(2 * SS, 2), round(2 * MED, 2)) == (147.88, 34.58)
assert STD_WK == 319.23 and YEAR == 62012.08 and YEAR / BASE < 1 / 3 and round(YEAR / BASE * 100) == 32 and MAXSS == 11922.60
assert abs(TWICE_WK * 26 - BASE) < 1e-6 and TWICE == 384600 and round(BOTH / FICAW * 100, 1) == 15.3 and math.ceil(BASE / FICAW) == 162
# what the voice and the screen round to
assert (round(SS), round(MED), round(HALF), round(BOTH)) == (74, 17, 91, 182) and 74 + 17 == 91 and 2 * 91 == 182 and (round(2 * SS), round(2 * MED)) == (148, 35)
assert (round(STD_WK), round(FICAW)) == (319, 1193) and round(BASE, -4) == 190000 and round(TWICE, -4) == 380000 and round(YEAR, -3) == 62000 and 62000 / 190000 < 1 / 3

PLUM, GREY = "#8F6AA8", "#B9B6AC"
CUT = [0.0, CS("c4") - 0.4, CS("c7") - 0.4, CS("c9") - 0.4, CS("c12") - 0.4, DUR]   # the stub · the press · the ceiling (close) · the ceiling (wide) · the other half
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
def flight(a, b, u, arc=150): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - arc * 4 * u * (1 - u))
def piece(c, cx, cy, w, h, col, rot=0.0, sc=1.0):
    if sc <= 0: return
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(sc, sc); c.drawRect(R(-w / 2 + 5, -h / 2 + 7, w / 2 + 5, h / 2 + 7), F(NAVY, 40)); c.drawRect(R(-w / 2, -h / 2, w / 2, h / 2), F(col)); c.drawRect(R(-w / 2, -h / 2, w / 2, h / 2), S(NAVY, 5)); c.restore()

# ================================================================== 1. the stub: four letters
WAX, WAY, WAS = 330, 885, 0.92
SHX0, SHX1, SHY0, SHY1 = 720, 1560, 138, 812; CORDX = 604; HX = (CORDX - WAX) / WAS            # the cord hangs where Walt's right hand can hold it
ROWY = [336, 462, 588, 714]; TILEX, TSZ = 812, 104; LET = "FICA"; WORDS = ["ederal", "nsurance", "ontributions", "ct"]
GX = [1140 + (i - 1.5) * 124 for i in range(4)]; TGY = 344
PW_SS = 214.0; PW_MED = PW_SS * MED / SS; PH_ = 104
THEAD = WT("c1", "pay") - 0.02; TU1 = WT("c1", "the") - 0.06; TOUT = [WT("c1", "hide") + 0.27 * i for i in range(4)]
TLET = [WT("c1", "f"), WT("c1", "i"), WT("c1", "c"), WT("c1", "a", 1)]
TW = [WT("c2", w) - 0.08 for w in ("federal", "insurance", "contributions", "act")]; TREL = CE("c2") + 0.2
TF = WT("c3", "fyka") - 0.08; TLAW = WT("c3", "one") - 0.05; TTWO = WT("c3", "two") - 0.05; TNAME = [TTWO + 0.5, TTWO + 0.85]
UNR = Track(0.0).to(0.06, 0.17, 0.5, "out").to(TU1, 1.0, 0.6, "io")
HY_UP, HY_DN = -300.0, -205.0
def cord_fn(c, w_):
    top = (HX, (SHY0 + 4 - WAY) / WAS + LEG1); c.drawLine(top[0], top[1], w_[0], w_[1] - 44, S(NAVY, 5)); c.drawCircle(w_[0], w_[1] - 26, 19, S(NAVY, 13)); c.drawCircle(w_[0], w_[1] - 26, 19, S(CORAL, 6))
def tile(c, x, y, ch, sc=1.0, outline_only=False, rot=0.0):
    if sc <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc); h = TSZ / 2
    if outline_only: c.drawRRect(RR(-h, -h, h, h, 12), S(NAVY, 3.5, 150, dash=(10, 8)))
    else:
        c.drawRRect(RR(-h + 6, -h + 8, h + 6, h + 8, 12), F(NAVY, 40)); c.drawRRect(RR(-h, -h, h, h, 12), F(NAVY)); c.drawRRect(RR(-h + 7, -h + 7, h - 7, h - 7, 8), S(CREAM, 2.5, 150)); L(c, ch, 0, -2, 74, CREAM, MONT, 900)
    c.restore()
def s_stub(c, t):
    ground(c); u = UNR(t); yb = SHY0 + (SHY1 - SHY0) * u
    # the stub: a roll of paper on a bar; the cord unrolls it
    c.drawRect(R(SHX0 + 12, SHY0 + 14, SHX1 + 12, yb + 16), F(NAVY, 34)); c.drawRect(R(SHX0, SHY0, SHX1, yb), F(PAPER2)); c.drawRect(R(SHX0, SHY0, SHX1, yb), S(NAVY, 4))
    c.save(); c.clipRect(R(SHX0, SHY0, SHX1, yb))
    K.wipe(c, "PAY STUB", SHX0 + 50, SHY0 + 62, 38, LORA, 600, lin(t, THEAD, THEAD + 0.4)); L(c, "deductions, continued", SHX1 - 50, SHY0 + 64, 28, NAVY, LORA_I, 500, "r", a=0.7 * lin(t, THEAD + 0.25, THEAD + 0.6))
    c.drawLine(SHX0 + 50, SHY0 + 100, SHX1 - 50, SHY0 + 100, S(NAVY, 3)); g = E("io", (t - TF) / 0.5) if t >= TF else 0.0
    for i in range(4):                                                           # faint ruled rows, as on a printed stub
        c.drawLine(SHX0 + 50, ROWY[i] + 64, SHX1 - 50, ROWY[i] + 64, S(GRID, 2.5, 255 * (1 - g)))
    # the two taxes that hide behind the letters
    for j, (w_, col, x0, x1, nm) in enumerate(((PW_SS, TEAL, (GX[0] + GX[1]) / 2, 1010.0, "Social Security"), (PW_MED, GOLD, GX[3], 1352.0, "Medicare"))):
        if t >= TTWO + 0.3 * j - 0.02:
            v = E("io", (t - TTWO - 0.3 * j) / 0.5); piece(c, x0 + (x1 - x0) * v, TGY + (598 - TGY) * v - 10 * dmp(t - TNAME[j], 2.6, 0.3), w_, PH_, col, 0, 1.0)
            K.wipe(c, nm, x1 - T(nm, 44, NAVY, LORA, 600).width() / 2 + 8, 706, 44, LORA, 600, lin(t, TNAME[j], TNAME[j] + 0.35))
    kl = lin(t, TLAW, TLAW + 0.3)
    if kl > 0: c.drawLine(GX[0] - 58, TGY + 76, GX[0] - 58 + (GX[3] - GX[0] + 116) * kl, TGY + 76, S(NAVY, 5)); K.wipe(c, "one law, two taxes", GX[0] - 58, TGY + 120, 44, LORA_I, 600, lin(t, TLAW + 0.15, TLAW + 0.5))
    for i in range(4):
        gi = E("io", (t - TF - 0.05 * i) / 0.5) if t >= TF + 0.05 * i else 0.0; x, y = TILEX + (GX[i] - TILEX) * gi, ROWY[i] + (TGY - ROWY[i]) * gi
        if t < TLET[i]: tile(c, x, y, "", pop(t, TOUT[i], 0.2), True)
        else: tile(c, x, y, LET[i], stamp(t, TLET[i], 0.16, 1.5) * (1 + 0.12 * gi + 0.07 * dmp(t - TW[i], 3.0, 0.3)), False, -3 * dmp(t - TW[i], 2.6, 0.3))
        kw = lin(t, TW[i], TW[i] + 0.34) * (1 - lin(t, TF - 0.12, TF + 0.1))
        if kw > 0 and t < TF + 0.1: K.wipe(c, WORDS[i], TILEX + 62, ROWY[i] + 6, 80, LORA, 600, lin(t, TW[i], TW[i] + 0.34), a=1 - lin(t, TF - 0.12, TF + 0.1))
    c.restore()
    c.drawRRect(RR(SHX0 - 12, yb - 13, SHX1 + 12, yb + 13, 13), F(PAPER2)); c.drawRRect(RR(SHX0 - 12, yb - 13, SHX1 + 12, yb + 13, 13), S(NAVY, 4))   # the rolled end
    c.drawRRect(RR(SHX0 - 150, SHY0 - 20, SHX1 + 34, SHY0 + 12, 16), F(NAVY)); c.drawCircle(SHX0 - 150, SHY0 - 4, 22, F(NAVY)); c.drawCircle(SHX1 + 34, SHY0 - 4, 22, F(NAVY))
    held = t < TREL
    if not held:                                                                 # the cord, let go: it swings back
        sw = 26 * dmp(t - TREL, 1.3, 0.12); c.drawLine(CORDX, SHY0 + 4, CORDX + sw, 520, S(NAVY, 5)); c.drawCircle(CORDX + sw * 1.08, 538, 19, S(NAVY, 13)); c.drawCircle(CORDX + sw * 1.08, 538, 19, S(CORAL, 6))
    walt15(c, WAX, WAY, WAS, A.params(t, fat=0.8, bills=2, held=(1, cord_fn) if held else None))

# ================================================================== 2. payroll's press: where each tax starts counting
W2X, W2Y, W2S = 250, 885, 0.8
BL = 1000.0; BPX = BL / FICAW; BYT, LANE = 430, 64; BREST = 470.0; S0, E0 = STD_WK * BPX, FEDW * BPX
XH = dict(fed=1600.0, ss=1680.0, med=1760.0); LI = dict(fed=0, ss=1, med=2); LCOL = dict(fed=CORAL, ss=TEAL, med=GOLD); LNAME = dict(fed="FEDERAL INCOME TAX", ss="SOCIAL SECURITY", med="MEDICARE")
RY = [186, 272]
TN = [CS("c4") + 0.02, WT("c4", "medicare") - 0.05]; TR = [WT("c4", "six") - 0.05, WT("c4", "one") - 0.05]
TPASS = CE("c4") + 0.06; PD1 = 1.2; TA_ = [WT("c5", "seventy-four") - 0.05, WT("c5", "seventeen") - 0.05]
TCOR = CS("c6") - 0.05; TRW = WT("c6", "tax") + 0.02; TPASS2 = WT("c6", "the") - 0.12; PD2 = 1.75
TTH = [WT("c6", "these") - 0.03, WT("c6", "two") - 0.02]; TFLAG = WT("c6", "very") - 0.05
BX0 = Track(1990.0).to(TPASS, BREST, PD1, "io").to(TRW, 1650.0, 0.45, "io").to(TPASS2, BREST, PD2, "io")
def _when(v):                                                                    # the moment the strip has run v px past the income-tax roller on the second pass
    t = TPASS2
    while XH["fed"] - BX0(t) < v and t < TPASS2 + PD2: t += 0.005
    return t
TSKIP, TLIFT = _when(S0), _when(E0)
def painted(k, t):
    if k == "fed": return clamp(XH[k] - BX0(t), 0, E0) if t >= TPASS2 else 0.0
    return BL if t >= TPASS + PD1 else clamp(XH[k] - BX0(t), 0, BL)
def fed_down(t):
    if t < TPASS2: return 0.0
    p = XH["fed"] - BX0(t); return lin(p, S0 - 16, S0 + 2) * (1 - lin(p, E0 - 2, E0 + 16))
TP0 = CE("c6") + 0.12; TLOOP0, TLOOP1 = TP0 + 0.3, TP0 + 0.8; TW0, TW1 = TP0 + 0.9, TP0 + 1.6; TSHRUG = TW1 + 0.1
NOTE, NOTE_XY, NOTE_ROT, NOTE_SZ = "from dollar ONE?!", (960, 782), -3.5, 104; FLAG = (486, BYT - 84)
_r = random.Random(11)
LOOP = wob([(FLAG[0] + 2 + 86 * (1 + 0.05 * u) * math.cos(math.radians(200) + u * 1.1 * 2 * math.pi), FLAG[1] + 0 + 56 * (1 + 0.05 * u) * math.sin(math.radians(200) + u * 1.1 * 2 * math.pi)) for u in [i / 63 for i in range(64)]], 1.6, _r, 9)
LOOPB = wob([(x + 1.5, y - 1.2) for x, y in LOOP], 1.0, _r, 9)
def note_tip(fr):
    w = T(NOTE, NOTE_SZ, PENCIL, CAVEAT, 700).width(); r = math.radians(NOTE_ROT); lx, ly = -w / 2 + w * fr, 14 + 9 * math.sin(fr * 46)
    return (NOTE_XY[0] + lx * math.cos(r) - ly * math.sin(r), NOTE_XY[1] + lx * math.sin(r) + ly * math.cos(r))
def pencil_pos(t):
    off = (2120.0, 1210.0)
    if t < TLOOP0: return mix(off, LOOP[0], E("out", (t - TP0) / (TLOOP0 - TP0)))
    if t < TLOOP1: return LOOP[min(len(LOOP) - 1, int(len(LOOP) * lin(t, TLOOP0, TLOOP1)))]
    if t < TW0: return mix(LOOP[-1], note_tip(0.0), E("io", (t - TLOOP1) / (TW0 - TLOOP1)))
    if t < TW1: return note_tip(lin(t, TW0, TW1))
    return mix(note_tip(1.0), (note_tip(1.0)[0] + 70, note_tip(1.0)[1] + 46), E("out", (t - TW1) / 0.4))
def roller(c, k, t):
    x = XH[k]; yc = BYT + LANE * LI[k] + LANE / 2; col = LCOL[k]; kk = 1.0
    if k == "fed":
        kk = pop(t, TCOR, 0.22)
        if kk <= 0: return
        yc -= 72 * (1 - fed_down(t))
    yc -= 5 * dmp(t - TN[0 if k == "ss" else 1], 3.0, 0.3) if k != "fed" else 0.0
    c.save(); c.translate(x, 336); c.scale(kk, kk); c.translate(-x, -336)
    c.drawLine(x, 332, x, yc, S(NAVY, 13)); c.drawLine(x, 332, x, yc, S(col, 6)); c.drawCircle(x, yc, 29, F(col)); c.drawCircle(x, yc, 29, S(NAVY, 5.5))
    a = math.radians(BX0(t) * 2.4 + 40 * LI[k]); c.drawLine(x - 19 * math.cos(a), yc - 19 * math.sin(a), x + 19 * math.cos(a), yc + 19 * math.sin(a), S(NAVY, 4.5)); c.drawCircle(x, yc, 6, F(NAVY)); c.restore()
def s_press(c, t):
    ground(c); x0 = BX0(t)
    # the two taxes, their rates, what they take this week
    for i, (k, nm, rate, amt) in enumerate((("ss", "SOCIAL SECURITY", "6.2%", f"≈ ${SS:.0f}"), ("med", "MEDICARE", "1.45%", f"≈ ${MED:.0f}"))):
        kd = pop(t, TN[i], 0.2)
        if kd > 0: c.drawCircle(486, RY[i], 16 * kd, F(LCOL[k])); c.drawCircle(486, RY[i], 16 * kd, S(NAVY, 4))
        K.wipe(c, nm, 520, RY[i], 40, MONT, 800, lin(t, TN[i] + 0.05, TN[i] + 0.45)); ks = stamp(t, TR[i], 0.18)
        if ks > 0: L(c, rate, 1010, RY[i] + 2, 58, NAVY, ELITE, None, "c", sc=ks)
        ks = stamp(t, TA_[i], 0.18)
        if ks > 0: plate(c, amt, 1300, RY[i], 44, LCOL[k], CREAM if k == "ss" else NAVY, ks, -2, pad=18)
    K.wipe(c, f"together: ≈ ${HALF:.0f} a week", 1196, RY[1] + 68, 30, LORA_I, 600, lin(t, TA_[1] + 0.95, TA_[1] + 1.4))
    # the bench and payroll's gantry
    c.drawRect(R(430, 632, 1960, 650), F(NAVY, 36)); c.drawRect(R(420, 622, 1960, 640), F(LEATH)); c.drawRect(R(420, 622, 1960, 640), S(NAVY, 5))
    for lx in (470, 1500): c.drawRect(R(lx, 640, lx + 22, 860), F(LEATH_D)); c.drawRect(R(lx, 640, lx + 22, 860), S(NAVY, 5))
    for px_ in (1568, 1792): c.drawLine(px_, 336, px_, 622, S(NAVY, 12))
    # the paycheck: three lanes, each inked by its own roller for the dollars that tax counts
    if x0 < 1960:
        yb = BYT + 3 * LANE; c.drawRect(R(x0 + 8, BYT + 10, x0 + BL + 8, yb + 10), F(NAVY, 40)); c.drawRect(R(x0, BYT, x0 + BL, yb), F(GREEN))
        for k in ("fed", "ss", "med"):
            p = painted(k, t); a0 = S0 if k == "fed" else 0.0; y0 = BYT + LANE * LI[k]; bump = -7 * dmp(t - TTH[LI[k] - 1], 2.8, 0.3) if k != "fed" else 0.0
            if p > a0:
                c.save(); c.clipRect(R(x0 + a0, y0 - 12, x0 + p, y0 + LANE + 2)); c.drawRect(R(x0 + a0, y0 + bump, x0 + p, y0 + LANE + bump), F(LCOL[k]))
                L(c, LNAME[k], x0 + a0 + 24, y0 + LANE / 2 - 1 + bump, 29, WHITE if k != "med" else NAVY, MONT, 800, "l"); c.restore()
        for i in (1, 2): c.drawLine(x0, BYT + LANE * i, x0 + BL, BYT + LANE * i, S(NAVY, 2.5, 150))
        c.drawRect(R(x0, BYT, x0 + BL, yb), S(NAVY, 6))
        if t >= TSKIP:                                                           # what the income-tax roller did not ink
            ka = lin(t, TSKIP, TSKIP + 0.3); c.drawRect(R(x0 + 5, BYT + 5, x0 + S0 - 3, BYT + LANE - 4), S(CORAL, 3.5, 255 * ka, dash=(9, 6)))
            K.wipe(c, f"income tax skips about ${STD_WK:.0f}", x0 + 112, BYT - 30, 29, LORA_I, 600, lin(t, TSKIP + 0.05, TSKIP + 0.45), col=CORAL)
        if t >= TLIFT: L(c, "401(k)", x0 + (E0 + BL) / 2, BYT - 24, 22, PLUM, MONT, 800, a=lin(t, TLIFT, TLIFT + 0.3)); c.drawRect(R(x0 + E0 + 3, BYT + 5, x0 + BL - 5, BYT + LANE - 4), S(PLUM, 3, 255 * lin(t, TLIFT, TLIFT + 0.3), dash=(7, 5)))
    c.drawRRect(RR(1552, 300, 1808, 338, 12), F(NAVY)); plate(c, "PAYROLL", 1680, 262, 22, NAVY, CREAM)
    for k in ("fed", "ss", "med"): roller(c, k, t)
    L(c, f"what the two taxes count: about ${FICAW:,.0f}", 980, 680, 30, NAVY, LORA_I, 600, a=0.85 * lin(t, TPASS + PD1, TPASS + PD1 + 0.4))
    if t >= TFLAG:                                                               # the first dollar
        kf = pop(t, TFLAG, 0.22); c.drawLine(BREST, BYT - 60 * kf, BREST, BYT + 3 * LANE + 12, S(NAVY, 4)); plate(c, "$1", FLAG[0], FLAG[1], 40, NAVY, CREAM, kf, -3, pad=18)
    walt15(c, W2X, W2Y, W2S, A.params(t, fat=FAT2(t), bills=2))
    if t >= TLOOP0: K.pencil_part(c, LOOP, LOOPB, lin(t, TLOOP0, TLOOP1))
    if t >= TW0:
        im = T(NOTE, NOTE_SZ, PENCIL, CAVEAT, 700); w, h = im.width(), im.height(); fr = lin(t, TW0, TW1)
        c.save(); c.translate(*NOTE_XY); c.rotate(NOTE_ROT); c.clipRect(R(-w / 2, -h, -w / 2 + w * fr, h)); pt = skia.Paint(AntiAlias=True); pt.setAlphaf(0.92)
        c.drawImage(im, -w / 2, -h / 2, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), pt); c.restore()
    if t >= TP0: the_pencil(c, pencil_pos(t), 34, 640)

# ================================================================== 3-4. the ceiling
W3X, W3S = 560, 0.5; Y0C, YB = 872.0, 182.0; PXY = (Y0C - YB) / BASE; HST = YEAR * PXY; SLAB = FICAW * PXY; POLE = 400
DCX, DCW = 960, 200; MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG"]; MSEG = (Y0C - YB) / 6; MCX = 1075
TCOL = WT("c7", "it") - 0.05; COLD = 1.12; TBEAM = WT("c7", "ceiling") - 0.3; TPOLE = WT("c7", "for") - 0.02; TSTOP = WT("c7", "stops") - 0.05; T192 = WT("c7", "one") - 0.02
TST0 = CS("c8") + 0.1; STD_ = 1.75; T62 = WT("c8", "sixty-two") - 0.05; TJ = WT("c8", "not") - 0.05; T3RD = WT("c8", "third") - 0.05
TG0 = WT("c9", "paid") - 0.02; TJUN = WT("c9", "june") + 0.08; TMO = [TG0 + (TJUN - TG0) * i / 6 for i in range(6)] + [WT("c9", "no") - 0.25, WT("c9", "no") + 0.2]
THAT = WT("c9", "tax") + 0.1; TTW = WT("c9", "twice") - 0.05; TNOSS = WT("c9", "no") - 0.05
TMED_ = CS("c10") + 0.02; TEVERY = WT("c10", "every") - 0.05; TJAN = WT("c11", "january") - 0.05; TRESET = WT("c11", "starts") - 0.05; TLAND = TRESET + 0.5
def stack_h(t):
    n = int(52 * lin(t, TST0, TST0 + STD_) + 1e-6); return n, n * SLAB * (1 - E("in", (t - TRESET) / 0.3))
def col2_h(t):
    h = (Y0C - YB) * lin(t, TG0, TJUN) + MSEG * (lin(t, TMO[6], TMO[6] + 0.4) + lin(t, TMO[7], TMO[7] + 0.4)); return h * (1 - E("in", (t - TRESET) / 0.3))
TJ0 = CS("c7") + 0.12; TJ1 = T192 + 1.4; STR = Track(0.0).to(T192 + 0.7, 46.0, 0.4, "out").to(TJ1 + 0.05, 0.0, 0.12, "io")
def jump(t):
    for t0, hgt in ((TJ0, 96), (TJ1, 74), (TJ, 78)):
        u = (t - t0 - 0.16) / 0.5
        if 0 < u < 1: return hgt * 4 * u * (1 - u)
    return 0.0
def s_ceiling(c, t):
    ground(c); wide = scene_of(t) == 3; n, hs = stack_h(t); shake = 7 * dmp(t - TJUN, 3.2, 0.25) if t >= TJUN else 0.0
    by = YB - 420 * (1 - E("out", (t - TBEAM) / 0.4)) + 12 * dmp(t - TBEAM - 0.4, 2.6, 0.3) - shake - 8 * dmp(t - TCOL - COLD, 3.0, 0.3)
    # the gauge pole, floor to ceiling
    kp = E("io", (t - TPOLE) / 0.6) if t >= TPOLE else 0.0
    if kp > 0:
        c.drawLine(POLE, Y0C, POLE, Y0C - (Y0C - YB) * kp, S(NAVY, 6))
        for v in (50000, 100000, 150000):
            y = Y0C - v * PXY
            if Y0C - (Y0C - YB) * kp <= y: c.drawLine(POLE - 14, y, POLE + 14, y, S(NAVY, 4)); L(c, f"${v // 1000}K", POLE - 24, y - 1, 23, NAVY, LORA_I, 600, "r", a=0.8)
        if hs > 1: c.drawLine(POLE, Y0C, POLE, Y0C - hs, S(TEAL, 12))
    if t >= TCOL:                                                                # the stop: where Social Security's count ends
        yc_ = Y0C - (Y0C - YB - 30) * E("io", (t - TCOL) / COLD); c.drawRRect(RR(POLE - 34, yc_ - 15, POLE + 34, yc_ + 15, 9), F(TEAL)); c.drawRRect(RR(POLE - 34, yc_ - 15, POLE + 34, yc_ + 15, 9), S(NAVY, 4.5))
    k3 = lin(t, T3RD, T3RD + 0.4) * (1 - lin(t, TRESET, TRESET + 0.2))
    if k3 > 0: y = Y0C - (Y0C - YB) / 3; c.drawLine(POLE, y, POLE + 440 * k3, y, S(NAVY, 3.5, 220, dash=(10, 8))); K.wipe(c, "one third", POLE + 300, y - 26, 28, LORA_I, 600, lin(t, T3RD + 0.2, T3RD + 0.55))
    # a pay twice the ceiling (dashed: nobody in this story), month by month
    h2 = col2_h(t)
    if h2 > 0:
        c.save(); c.clipRect(R(DCX - DCW / 2 - 6, Y0C - h2, DCX + DCW / 2 + 6, Y0C + 6))
        for i, m in enumerate(MONTHS):
            ya, yb_ = Y0C - MSEG * i, Y0C - MSEG * (i + 1); over = i >= 6
            c.drawRect(R(DCX - DCW / 2, yb_, DCX + DCW / 2, ya), F(GREY if over else TEAL, 70 if over else 64)); c.drawRect(R(DCX - DCW / 2 + 2, yb_ + 2, DCX + DCW / 2 - 2, ya - 2), S(GREY if over else NAVY, 3.5, 255, dash=(10, 7)))
            L(c, m, DCX, (ya + yb_) / 2, 27, NAVY, MONT, 800, a=(0.45 if over else 0.9) * lin(t, TMO[i] + 0.25, TMO[i] + 0.45), sc=1 + 0.25 * dmp(t - TMO[i] - 0.3, 3.0, 0.3))
        kh = lin(t, THAT, THAT + 0.5)
        if kh > 0:                                                              # not counted: hatched
            c.save(); c.clipRect(R(DCX - DCW / 2 + 2, -40, DCX - DCW / 2 + 2 + (DCW - 4) * kh, YB - 13))
            for hx in range(int(DCX - DCW / 2) - 260, int(DCX + DCW / 2), 22): c.drawLine(hx, YB - 12, hx + 240, YB - 252, S(NAVY, 5, 105))
            c.restore()
        c.restore()
    if wide: K.wipe(c, "paid about $380K a year", MCX + 40, 834, 28, LORA_I, 600, lin(t, TTW, TTW + 0.45), a=1 - lin(t, TRESET, TRESET + 0.25))
    # Medicare: no ceiling
    km = E("out", (t - TMED_) / 0.5) if t >= TMED_ else 0.0
    if km > 0 and t < TRESET + 0.29:
        hm = (Y0C + 40) * km * (1 - E("in", (t - TRESET) / 0.3)); w_ = 15 * (1 + 0.35 * dmp(t - TEVERY, 3.0, 0.3)); c.drawRect(R(MCX - w_, Y0C - hm, MCX + w_, Y0C), F(GOLD)); c.drawRect(R(MCX - w_, Y0C - hm, MCX + w_, Y0C), S(NAVY, 4))
        plate(c, "MEDICARE · NO CEILING", 1385, 470, 30, GOLD, NAVY, pop(t, TMED_ + 0.35, 0.22) * (1 - lin(t, TRESET, TRESET + 0.2)), -2, pad=18)
        ke = E("out", (t - TEVERY) / 0.4) * (1 - E("in", (t - TRESET) / 0.3)) if t >= TEVERY else 0.0
        if ke > 0: c.drawRect(R(W3X - 122, Y0C - HST * ke, W3X - 108, Y0C), F(GOLD)); c.drawRect(R(W3X - 122, Y0C - HST * ke, W3X - 108, Y0C), S(NAVY, 3.5))
    # the beam
    c.drawRect(R(338, by - 9, 1470, by + 15), F(NAVY, 40)); c.drawRect(R(330, by - 12, 1462, by + 12), F(NAVY))
    for hx in range(346, 1462, 30): c.drawLine(hx, by - 12, hx + 14, by - 26, S(NAVY, 4, 150))
    K.wipe(c, "SOCIAL SECURITY STOPS COUNTING", 340, by - 54, 27, MONT, 800, lin(t, TSTOP, TSTOP + 0.5)); ks = stamp(t, T192, 0.18)
    if ks > 0: plate(c, "≈ $190K", 1300, YB + 66, 50, NAVY, CREAM, ks, -2); L(c, "a year · 2027", 1300, YB + 128, 26, NAVY, LORA_I, 600, a=0.85 * lin(t, T192 + 0.25, T192 + 0.55))
    if wide: K.wipe(c, "JUL–DEC: no Social Security tax", 1096, by - 50, 28, MONT, 800, lin(t, TNOSS, TNOSS + 0.5), a=1 - lin(t, TRESET, TRESET + 0.25), col=CORAL)
    ks = stamp(t, TJAN, 0.18)
    if ks > 0: plate(c, "JANUARY 1", 1385, 640, 40, CORAL, CREAM, ks, -2)
    # a year of Walt's paychecks, stacked under him
    if hs > 0.5:
        x0, x1 = W3X - 100, W3X + 100; c.drawRect(R(x0 + 7, Y0C - hs + 8, x1 + 7, Y0C + 6), F(NAVY, 40)); c.drawRect(R(x0, Y0C - hs, x1, Y0C), F(GREEN))
        m = max(1, int(round(hs / SLAB)))
        for i in range(1, m): c.drawLine(x0 + 3, Y0C - i * hs / m, x1 - 3, Y0C - i * hs / m, S(DGREEN, 1.3, 190))
        c.drawRect(R(x0, Y0C - hs, x1, Y0C), S(NAVY, 5))
        if n >= 12 and t < TRESET: L(c, f"{n} PAYCHECKS", W3X, Y0C - 24, 22, NAVY, MONT, 800)
    ks = stamp(t, T62, 0.18)
    if ks > 0:
        zero = t >= TLAND - 0.1; plate(c, "$0" if zero else "≈ $62K", 772, 716, 36, TEAL, CREAM, ks * (1 + 0.3 * dmp(t - TLAND + 0.1, 3.0, 0.3)), -2, pad=18); L(c, "counted this year", 772, 768, 22, NAVY, LORA_I, 600, a=0.85 * lin(t, T62 + 0.25, T62 + 0.55))
    # Walt rides the stack, jumps for the ceiling, and comes down in January
    hang = lin(t, TRESET, TRESET + 0.16); fall = E("in", (t - TRESET - 0.16) / 0.34) if t >= TRESET + 0.16 else 0.0; air = t >= TRESET and t < TLAND
    wy = Y0C - (HST * (1 - fall) if t >= TRESET else hs); j = jump(t)
    if air: c.drawOval(R(W3X - 70, Y0C - 9, W3X + 70, Y0C + 9), F(NAVY, 20 + 20 * fall))
    walt15(c, W3X, wy, W3S, A.params(t, fat=0.8, bills=2, lift=j + STR(t), feet_lift=(j, j), dangle=1.0 if air else 0.0, shadow=0.0 if air else 1.0))

# ================================================================== 5. the other half
W5X, W5Y, W5S = 262, 885, 0.8; FLY0 = (W5X, 430)
BXS, BXM, BXF = 930, 1215, 618; BOXB = 852; EX0, EX1, EY0, EY1 = 1500, 1850, 330, 560
PW5 = (112.0, 112.0 * MED / SS); PH5 = 72
TW1_ = [CUT[4] + 0.14, CUT[4] + 0.52]; TEMP = WT("c12", "half") - 0.12; TARC = WT("c12", "never") - 0.05; TDRAW = WT("c12", "employer") - 0.05
TE = [WT("c12", "pays") - 0.03, WT("c12", "taxes") - 0.05]; TOWN = WT("c12", "out") - 0.03
TGIVE = WT("c13", "gives") - 0.05; T91 = WT("c13", "ninety-one") - 0.05; TTRE = WT("c13", "treasury") - 0.05; T182 = WT("c13", "one") - 0.05
TBOX3 = CS("c14") + 0.02; TNDL = WT("c14", "only") - 0.05; FD = 0.5
def cbox(c, cx, w, h, col, name, disp, k=1.0, dy=0.0, fg=WHITE, bump=0.0):
    c.save(); c.translate(cx, BOXB + dy); c.scale(1 + bump, 1 - bump)
    c.drawOval(R(-w / 2 - 8, -9, w / 2 + 8, 11), F(NAVY, 36)); c.drawRRect(RR(-w / 2, -h, w / 2, 0, 18), F(col)); c.drawRRect(RR(-w / 2, -h, w / 2, 0, 18), S(NAVY, 6))
    c.drawRRect(RR(-w / 2 + 26, -h - 9, w / 2 - 26, -h + 9, 9), F(NAVY)); L(c, name, 0, -h + 50, 21 if len(name) < 16 else 19, fg, MONT, 800)
    c.drawRRect(RR(-w / 2 + 18, -h + 84, w / 2 - 18, -h + 156, 10), F(PAPER2)); c.drawRRect(RR(-w / 2 + 18, -h + 84, w / 2 - 18, -h + 156, 10), S(NAVY, 4))
    if disp: L(c, disp, 0, -h + 121, 36 if len(disp) < 7 else 33, NAVY, ELITE, None, "c", sc=k)
    c.restore()
def s_half(c, t):
    ground(c)
    # the employer: a cash drawer on a shelf (its own money)
    ke = E("out", (t - TEMP) / 0.5) if t >= TEMP else 0.0
    if ke > 0:
        dx = 470 * (1 - ke); dr = 46 * (E("io", (t - TDRAW) / 0.4) if t >= TDRAW else 0.0); c.save(); c.translate(dx, 0)
        c.drawRect(R(EX0 - 30, EY1, 1960, EY1 + 18), F(LEATH)); c.drawRect(R(EX0 - 30, EY1, 1960, EY1 + 18), S(NAVY, 5)); p = skia.Path(); p.moveTo(EX1 - 20, EY1 + 18); p.lineTo(1960, EY1 + 18); p.lineTo(1960, EY1 + 120); p.close(); c.drawPath(p, F(LEATH_D)); c.drawPath(p, S(NAVY, 5))
        c.drawRRect(RR(EX0 - dr, EY0 + 122, EX0 + 40, EY1 - 14, 8), F(PAPER2)); c.drawRRect(RR(EX0 - dr, EY0 + 122, EX0 + 40, EY1 - 14, 8), S(NAVY, 5)); c.drawCircle(EX0 - dr + 16, (EY0 + 122 + EY1 - 14) / 2, 7, F(NAVY))
        c.drawRRect(RR(EX0 + 8, EY0 + 10, EX1 + 8, EY1 + 8, 16), F(NAVY, 36)); c.drawRRect(RR(EX0, EY0, EX1, EY1, 16), F(NAVY)); c.drawRRect(RR(EX0 + 12, EY0 + 12, EX1 - 12, EY1 - 12, 10), S(CREAM, 2.5, 140))
        L(c, "EMPLOYER", (EX0 + EX1) / 2, EY0 + 66, 44, CREAM, MONT, 900); c.drawLine(EX0 + 40, EY0 + 108, EX1 - 40, EY0 + 108, S(CREAM, 3, 150))
        K.wipe(c, "its own money", EX0 + 62, EY0 + 164, 34, LORA_I, 600, lin(t, TOWN, TOWN + 0.45), col=CREAM); c.restore()
        K.wipe(c, "not taken out of the paycheck", EX0 - 40, EY1 + 150, 25, LORA_I, 600, lin(t, TOWN + 0.5, TOWN + 0.95))
    # the path that goes round Walt
    ka = lin(t, TARC, TARC + 0.7)
    if ka > 0 and t < T182 + 0.2:
        pts = [(EX0 - 20 + (BXM + 40 - EX0 + 20) * u, 440 - 150 * 4 * u * (1 - u) * 0.55 + 150 * u) for u in [i / 30 for i in range(31)]]; m = max(2, int(len(pts) * ka))
        c.drawPath(path_of(pts[:m]), S(NAVY, 4, 200 * (1 - lin(t, TE[1] + FD, TE[1] + FD + 0.3)), dash=(12, 9)))
    # the two boxes
    amt = [SS, MED]; got = [(1 if t >= TW1_[i] + FD else 0) + (1 if t >= TE[i] + FD else 0) for i in range(2)]
    for i, (cx, w_, col, nm, fg) in enumerate(((BXS, 252, TEAL, "SOCIAL SECURITY", WHITE), (BXM, 200, GOLD, "MEDICARE", NAVY))):
        tl = TE[i] + FD if got[i] == 2 else TW1_[i] + FD; bump = 0.05 * dmp(t - TW1_[i] - FD, 3.0, 0.3) + 0.05 * dmp(t - TE[i] - FD, 3.0, 0.3) + 0.04 * dmp(t - T182, 3.0, 0.3)
        cbox(c, cx, w_, 252, col, nm, f"≈ ${amt[i] * got[i]:.0f}" if got[i] else "", pop(t, tl, 0.2) if got[i] else 1.0, 0.0, fg, bump)
    for i, cx in enumerate((BXS, BXM)):                                           # Walt's half goes in; then the employer's half, from the drawer
        for src, t0 in ((FLY0, TW1_[i]), ((EX0 - 20, EY0 + 170), TE[i])):
            u = E("io", (t - t0) / FD) if t >= t0 else 0.0
            if 0 < u < 1: pp = flight(src, (cx, BOXB - 262), u, 170 if src is FLY0 else 120); piece(c, pp[0], pp[1], PW5[i], PH5, (TEAL, GOLD)[i], 200 * u * (1 if src is FLY0 else -1))
    # the sums
    K.wipe(c, "from the paycheck", 96, 250, 28, LORA_I, 600, lin(t, TGIVE, TGIVE + 0.4)); ks = stamp(t, T91, 0.18)
    if ks > 0: plate(c, f"≈ ${HALF:.0f}", 222, 322, 46, NAVY, CREAM, ks, -2, pad=18)
    kt = E("io", (t - TTRE) / 0.45) if t >= TTRE else 0.0
    if kt > 0:
        xa, xb, yy = BXS - 126, BXM + 100, 566; xe = xa + (xb - xa) * kt; c.drawLine(xa, yy, xe, yy, S(NAVY, 4)); c.drawLine(xa, yy, xa, yy + 16, S(NAVY, 4))
        if kt >= 1: c.drawLine(xb, yy, xb, yy + 16, S(NAVY, 4)); c.drawLine((xa + xb) / 2, yy, (xa + xb) / 2, yy - 18, S(NAVY, 4))
        K.wipe(c, "the U.S. Treasury receives, every week", 800, 392, 30, LORA_I, 600, lin(t, TTRE + 0.1, TTRE + 0.6))
    ks = stamp(t, T182, 0.18)
    if ks > 0: plate(c, f"≈ ${BOTH:.0f}", (BXS - 126 + BXM + 100) / 2, 474, 58, NAVY, CREAM, ks, -2)
    # next: the biggest box, and its needle will not settle
    if t >= TBOX3:
        dy = -980 * (1 - E("in", (t - TBOX3) / 0.4)); sq_ = 0.07 * dmp(t - TBOX3 - 0.4, 2.8, 0.3); cbox(c, BXF, 250, 330, CORAL, "FEDERAL INCOME TAX", "", 1.0, dy, WHITE, sq_)
        c.save(); c.translate(BXF, BOXB + dy - 330 + 152); sw = 34 * dmp(t - TBOX3 - 0.4, 1.5, 0.1) + 42 * dmp(t - TNDL, 1.7, 0.08)
        c.drawArc(R(-58, -50, 58, 66), 200, 140, False, S(NAVY, 3)); c.save(); c.rotate(sw); c.drawLine(0, 4, 0, -46, S(CORAL, 6)); c.restore(); c.drawCircle(0, 4, 6, F(NAVY)); c.restore()
        L(c, "≈", BXF - 62, BOXB + dy - 330 + 220, 60, WHITE, MONT, 800, a=lin(t, TNDL, TNDL + 0.25)); L(c, "$ ?", BXF + 14, BOXB + dy - 330 + 222, 52, WHITE, ELITE, None, a=lin(t, TNDL, TNDL + 0.25), sc=1 + 0.2 * dmp(t - TNDL, 3.0, 0.3))
    walt15(c, W5X, W5Y, W5S, A.params(t, fat=FAT5(t), bills=2))

# ================================================================== Walt's acting
FAT2 = Track(0.80).to(TA_[0] + 0.05, 0.775, 0.45, "back").to(TA_[1] + 0.05, 0.768, 0.45, "back")
FAT5 = Track(0.80).to(TW1_[0] + 0.1, 0.775, 0.4, "back").to(TW1_[1] + 0.1, 0.768, 0.4, "back")
HU, HD = (HX, HY_UP), (HX, HY_DN); HM = (HX, -262)
A = Actor("neutral", (0.6, -0.85))
A.cut(0.0, "neutral", (0.6, -0.85), 0.4, 0.3, (-196, -76), HU)
A.arms(0.05, R=HD, dur=0.36, ez="out", arc=0.0); A.kick("sq", 0.1, 1.2).kick("tab", 0.1, 4); A.look.to(0.15, (0.85, -0.45), 0.4, "io"); A.face(0.45, "happy", 0.25); A.arms(0.62, R=HM, dur=0.4, arc=0.0)
A.look.to(THEAD + 0.05, (0.75, -0.8), 0.14, "out"); A.face(THEAD + 0.5, "neutral", 0.3, br=0.5)
A.arms(TU1 - 0.02, R=HD, dur=0.3, ez="out", arc=0.0); A.kick("sq", TU1 + 0.05, 1.1).kick("tab", TU1 + 0.05, 4); A.look.to(TU1 + 0.05, (0.85, -0.5), 0.14, "out"); A.look.to(TU1 + 0.15, (0.9, 0.35), 0.5, "io"); A.arms(TU1 + 0.5, R=HM, dur=0.4, arc=0.0)
A.face(TOUT[0] - 0.1, "think", 0.3)
for _i in range(4): A.look.to(TOUT[_i] - 0.03, (0.88, -0.5 + 0.3 * _i), 0.12, "out")
A.look.to(TLET[0] - 0.1, (0.88, -0.5), 0.14, "out")
for _i in range(4): A.look.to(TLET[_i] - 0.03, (0.88, -0.5 + 0.3 * _i), 0.12, "out"); A.kick("tab", TLET[_i], 3); A.kick("sq", TLET[_i], 0.45)
A.face(TLET[3] + 0.12, "surprised", 0.2, br=0.6); A.arms(TLET[3] + 0.2, L=(-140, -166), dur=0.45); A.face(TW[0] - 0.25, "think", 0.2)
for _i in range(4):
    A.arms(TW[_i] - 0.03, R=HD, dur=0.13, ez="out", arc=0.0); A.arms(TW[_i] + 0.13, R=HM, dur=0.2, arc=0.0); A.kick("sq", TW[_i], 0.9).kick("tab", TW[_i], 3); A.look.to(TW[_i] - 0.03, (0.9, -0.5 + 0.3 * _i), 0.1, "out")
A.face(TW[3] + 0.12, "aha", 0.22); A.arms(TW[3] + 0.5, L=(-196, -76), dur=0.45); A.arms(TREL, R=(196, -76), dur=0.45); A.face(TREL + 0.1, "happy", 0.3)
A.look.to(TF - 0.02, (0.85, -0.2), 0.14, "out"); A.look.to(TF + 0.1, (0.92, -0.55), 0.4, "io"); A.kick("sq", TF + 0.5, 0.6); A.face(TLAW, "neutral", 0.25, br=0.6)
A.look.to(TTWO - 0.03, (0.9, -0.5), 0.14, "out"); A.look.to(TTWO + 0.1, (0.92, 0.2), 0.45, "io"); A.face(TTWO + 0.35, "surprised", 0.2); A.kick("sq", TTWO + 0.5, 0.7).kick("lift", TTWO + 0.5, -5); A.kick("sq", TTWO + 0.8, 0.6)
A.look.to(TNAME[1] + 0.2, (0.95, 0.3), 0.14, "out"); A.face(TNAME[1] + 0.3, "worried", 0.3, br=0.8); A.arms(TNAME[1] + 0.3, L=(-140, -166), R=(140, -166), dur=0.45)
# the press
A.cut(CUT[1], "neutral", (0.7, -0.9), 0.4, 0.0)
for _i in range(2): A.look.to(TN[_i] - 0.03, (0.75, -0.95 + 0.15 * _i), 0.14, "out"); A.kick("tab", TN[_i], 2.5); A.look.to(TR[_i] - 0.05, (0.95, -0.9 + 0.15 * _i), 0.14, "out"); A.kick("sq", TR[_i], 0.7)
A.face(TR[0] + 0.1, "think", 0.3); A.face(TR[1] + 0.1, "neutral", 0.3, br=0.5)
A.look.to(TPASS, (0.98, -0.2), 0.14, "out"); A.look.to(TPASS + 0.1, (0.8, -0.1), PD1 - 0.1, "io"); A.face(TPASS + 0.3, "surprised", 0.2, br=0.5); A.arms(TPASS + PD1 - 0.4, R=(262, -300), dur=0.4, lead="R"); A.kick("sq", TPASS + PD1, 0.8); A.face(TPASS + PD1 + 0.1, "happy", 0.25)
for _i in range(2): A.look.to(TA_[_i] - 0.08, (0.9, -0.9 + 0.12 * _i), 0.14, "out"); A.kick("sq", TA_[_i], 0.9).kick("lift", TA_[_i], -5)
A.face(TA_[0] + 0.1, "worried", 0.25); A.look.to(TA_[0] + 0.9, (0.85, -0.1), 0.3, "io"); A.face(TA_[1] + 0.12, "worried", 0.25, br=0.8); A.look.to(TA_[1] + 0.95, (0.0, 0.05), 0.14, "out"); A.turn.to(TA_[1] + 1.0, 0.0, 0.4); A.arms(TA_[1] + 1.0, L=(-232, -150), dur=0.4); A.kick("sq", TA_[1] + 1.05, 1.3).kick("tab", TA_[1] + 1.05, 3); A.arms(TA_[1] + 1.9, L=(-196, -76), dur=0.45); A.turn.to(TCOR - 0.3, 0.4, 0.3)
A.look.to(TCOR - 0.02, (0.98, -0.45), 0.14, "out"); A.kick("tab", TCOR, 3); A.face(TCOR + 0.1, "surprised", 0.2, br=0.6)
A.kick("sway", TRW + 0.05, 5).kick("sq", TRW + 0.05, -1.0); A.arms(TRW + 0.08, R=(300, -250), dur=0.2, ez="out", lead="R"); A.arms(TRW + 0.4, R=(196, -76), dur=0.45, lead="R"); A.look.to(TRW + 0.05, (0.99, -0.3), 0.14, "out")
A.look.to(TPASS2 + 0.1, (0.82, -0.25), PD2 - 0.2, "io"); A.face(TPASS2 + 0.2, "think", 0.3); A.kick("sq", TSKIP, 0.6); A.face(TSKIP + 0.1, "aha", 0.22); A.arms(TPASS2 + PD2 - 0.45, R=(262, -300), dur=0.4, lead="R"); A.kick("sq", TPASS2 + PD2, 0.6)
A.face(TTH[0] - 0.05, "neutral", 0.25, br=0.5); A.look.to(TTH[0] - 0.03, (0.9, -0.05), 0.14, "out"); A.kick("tab", TTH[0], 2.5); A.kick("tab", TTH[1], 2.5); A.look.to(TTH[1], (0.9, 0.1), 0.12, "out")
A.look.to(TFLAG - 0.03, (0.75, -0.6), 0.14, "out"); A.face(TFLAG + 0.1, "surprised", 0.18); A.kick("sq", TFLAG, -0.9).kick("lift", TFLAG, -5); A.face(TFLAG + 0.8, "worried", 0.3)
A.look.to(TP0 + 0.22, (0.8, -0.65), 0.14, "out"); A.face(TLOOP0 + 0.1, "think", 0.3); A.look.to(TW0 + 0.05, (0.95, 0.5), 0.16, "out"); A.arms(TW0, R=(196, -76), dur=0.45, lead="R")
A.look.to(TSHRUG, (0.0, 0.05), 0.14, "out"); A.turn.to(TSHRUG + 0.05, 0.0, 0.4); A.arms(TSHRUG, L=(-232, -150), dur=0.4); A.face(TSHRUG + 0.05, "worried", 0.25, br=0.8)
# the ceiling, close
A.cut(CUT[2], "happy", (0.3, 0.0), 0.2, 0.0)
A.kick("sq", TJ0 + 0.02, 1.8); A.arms(TJ0 + 0.12, L=(-150, -396), R=(150, -396), dur=0.25, ez="out"); A.face(TJ0 + 0.15, "joy", 0.2); A.look.to(TJ0 + 0.1, (0.0, -0.8), 0.14, "out"); A.kick("sq", TJ0 + 0.68, 1.4).kick("tab", TJ0 + 0.68, 4); A.arms(TJ0 + 0.75, L=(-196, -76), R=(196, -76), dur=0.4); A.face(TJ0 + 0.8, "happy", 0.2)
A.look.to(WT("c7", "does") - 0.05, (0.1, -0.95), 0.14, "out"); A.turn.to(WT("c7", "does"), 0.0, 0.4); A.face(TBEAM + 0.1, "surprised", 0.18); A.kick("sq", TBEAM + 0.4, 1.6).kick("tab", TBEAM + 0.4, 5).kick("lift", TBEAM + 0.4, -6)
A.arms(TBEAM + 0.15, L=(-200, -330), R=(200, -330), dur=0.25, ez="out"); A.arms(TBEAM + 1.0, L=(-196, -76), R=(196, -76), dur=0.5); A.face(TBEAM + 1.0, "worried", 0.3, br=0.8)
A.look.to(TPOLE, (-0.8, 0.3), 0.14, "out"); A.turn.to(TPOLE + 0.02, -0.4, 0.4); A.look.to(TPOLE + 0.1, (-0.75, -0.9), 0.6, "io"); A.face(TPOLE + 0.4, "think", 0.3)
A.look.to(TSTOP - 0.03, (0.2, -0.95), 0.14, "out"); A.turn.to(TSTOP, 0.2, 0.4); A.look.to(T192 - 0.05, (0.9, -0.9), 0.14, "out"); A.turn.to(T192 - 0.02, 0.45, 0.4); A.kick("sq", T192, 1.0).kick("lift", T192, -5); A.face(T192 + 0.08, "surprised", 0.18)
A.look.to(T192 + 0.6, (0.3, -0.98), 0.14, "out"); A.turn.to(T192 + 0.62, 0.15, 0.3); A.arms(T192 + 0.68, L=(-150, -396), R=(150, -396), dur=0.38, ez="out"); A.face(T192 + 0.75, "think", 0.25)
A.kick("sq", TJ1 + 0.02, 1.8); A.kick("sq", TJ1 + 0.68, 1.5).kick("tab", TJ1 + 0.68, 4); A.arms(TJ1 + 0.8, L=(-196, -76), R=(196, -76), dur=0.45); A.face(TJ1 + 0.78, "worried", 0.25, br=0.8); A.look.to(TJ1 + 1.25, (0.0, 0.05), 0.14, "out"); A.turn.to(TJ1 + 1.3, 0.0, 0.4)
A.face(TST0 - 0.02, "surprised", 0.18); A.arms(TST0, L=(-236, -150), R=(236, -150), dur=0.3, ez="out"); A.look.to(TST0, (0.0, 0.9), 0.14, "out"); A.tremble.to(TST0, 1.0, 0.2); A.tremble.to(TST0 + STD_, 0.0, 0.3)
A.kick("sq", TST0 + STD_, 0.9).kick("tab", TST0 + STD_, 4); A.face(TST0 + STD_ + 0.1, "happy", 0.25); A.arms(TST0 + STD_ + 0.15, L=(-196, -76), R=(196, -76), dur=0.45); A.look.to(TST0 + STD_ + 0.1, (0.6, 0.6), 0.14, "out")
A.look.to(T62 - 0.05, (0.9, 0.5), 0.14, "out"); A.kick("sq", T62, 0.7); A.face(T62 + 0.1, "joy", 0.2)
A.look.to(TJ - 0.1, (0.1, -0.98), 0.14, "out"); A.face(TJ, "think", 0.2); A.kick("sq", TJ + 0.02, 1.8); A.arms(TJ + 0.12, L=(-150, -396), R=(150, -396), dur=0.25, ez="out"); A.kick("sq", TJ + 0.68, 1.4).kick("tab", TJ + 0.68, 4)
A.arms(TJ + 0.8, L=(-196, -76), R=(196, -76), dur=0.5); A.face(TJ + 0.75, "worried", 0.25, br=0.8); A.look.to(T3RD + 0.1, (-0.8, 0.0), 0.14, "out"); A.look.to(T3RD + 0.9, (0.0, 0.05), 0.14, "out")
# the ceiling, wide
A.cut(CUT[3], "neutral", (0.9, 0.3), 0.45, 0.0)
A.look.to(TG0, (0.95, 0.6), 0.14, "out"); A.look.to(TG0 + 0.1, (0.95, -0.9), TJUN - TG0 - 0.1, "io"); A.face(TG0 + 0.8, "surprised", 0.25, br=0.5); A.kick("sq", TJUN, 1.2).kick("tab", TJUN, 4).kick("sway", TJUN, 3); A.face(TJUN + 0.1, "surprised", 0.16)
A.look.to(TNOSS, (0.98, -0.98), 0.14, "out"); A.face(TNOSS + 0.5, "think", 0.3); A.arms(TNOSS + 0.3, R=(190, -330), dur=0.45, lead="R"); A.pdirR.to(TNOSS, -52.0, 0.01); A.gesture(TNOSS + 0.6, "pointR", 1.0)
A.gesture(THAT + 0.55, "pointR", 0.0, 0.2); A.arms(THAT + 0.7, L=(-236, -150), R=(236, -150), dur=0.4); A.look.to(THAT + 0.7, (0.0, 0.05), 0.14, "out"); A.turn.to(THAT + 0.72, 0.0, 0.4); A.face(THAT + 0.75, "worried", 0.25, br=0.8); A.kick("sq", THAT + 0.8, 1.0)
A.arms(CE("c9") + 0.35, L=(-196, -76), R=(196, -76), dur=0.45); A.turn.to(TMED_ - 0.3, 0.45, 0.3)
A.look.to(TMED_, (0.98, 0.7), 0.12, "out"); A.look.to(TMED_ + 0.08, (0.98, -0.98), 0.4, "io"); A.face(TMED_ + 0.3, "surprised", 0.2); A.kick("sq", TMED_ + 0.35, 0.8); A.face(TEVERY - 0.1, "worried", 0.3)
A.look.to(TEVERY, (0.75, 0.8), 0.14, "out"); A.kick("tab", TEVERY + 0.35, 3); A.look.to(TJAN - 0.03, (0.98, 0.25), 0.14, "out"); A.kick("sq", TJAN, 0.7); A.face(TJAN + 0.1, "think", 0.25)
A.face(TRESET, "surprised", 0.12); A.look.to(TRESET + 0.02, (0.0, 0.95), 0.1, "out"); A.turn.to(TRESET, 0.0, 0.2); A.arms(TRESET + 0.02, L=(-236, -300), R=(236, -300), dur=0.2, ez="out")
A.kick("sq", TLAND, 2.2).kick("tab", TLAND, 6).kick("lift", TLAND, -9).kick("sway", TLAND, 4); A.arms(TLAND + 0.05, L=(-196, -76), R=(196, -76), dur=0.4); A.face(TLAND + 0.15, "worried", 0.25, br=0.9); A.look.to(TLAND + 0.5, (0.0, 0.05), 0.2, "io")
# the other half
A.cut(CUT[4], "neutral", (0.6, -0.7), 0.4, 0.0)
for _i in range(2): A.kick("lift", TW1_[_i], -7).kick("sq", TW1_[_i], -0.7); A.look.to(TW1_[_i] + 0.05, (0.9, -0.4), 0.14, "out"); A.look.to(TW1_[_i] + 0.2, (0.95, 0.3), 0.3, "io")
A.face(TW1_[1] + 0.5, "worried", 0.25); A.look.to(TEMP, (0.99, -0.55), 0.14, "out"); A.face(TEMP + 0.3, "surprised", 0.2, br=0.6); A.kick("tab", TEMP + 0.5, 3)
A.look.to(TARC, (0.99, -0.5), 0.12, "out"); A.look.to(TARC + 0.1, (0.9, -0.2), 0.6, "io"); A.face(TARC + 0.4, "think", 0.3); A.look.to(TDRAW - 0.03, (0.99, -0.4), 0.14, "out"); A.kick("tab", TDRAW + 0.4, 2.5)
for _i in range(2): A.look.to(TE[_i], (0.99, -0.4), 0.12, "out"); A.look.to(TE[_i] + 0.12, (0.95, 0.25), 0.38, "io"); A.kick("sq", TE[_i] + FD, 0.7)
A.face(TE[0] + FD, "surprised", 0.2); A.face(TE[1] + FD + 0.1, "aha", 0.22); A.arms(TE[1] + FD, L=(-236, -150), R=(236, -150), dur=0.4); A.look.to(TOWN, (0.99, -0.45), 0.14, "out"); A.arms(TOWN + 0.9, L=(-196, -76), R=(196, -76), dur=0.45); A.face(TOWN + 0.9, "neutral", 0.3, br=0.5)
A.look.to(TGIVE - 0.05, (-0.3, -0.95), 0.14, "out"); A.turn.to(TGIVE, 0.0, 0.4); A.kick("sq", T91, 0.9).kick("lift", T91, -5); A.face(T91 + 0.08, "worried", 0.25); A.look.to(T91 - 0.05, (-0.2, -0.98), 0.12, "out")
A.look.to(TTRE - 0.05, (0.9, -0.3), 0.14, "out"); A.turn.to(TTRE, 0.4, 0.4); A.look.to(T182 - 0.05, (0.95, -0.55), 0.14, "out"); A.kick("sq", T182, 1.0).kick("tab", T182, 4); A.face(T182 + 0.08, "surprised", 0.18); A.face(T182 + 1.0, "think", 0.3)
A.look.to(TBOX3 + 0.02, (0.7, -0.95), 0.12, "out"); A.face(TBOX3 + 0.15, "surprised", 0.14); A.kick("sq", TBOX3 + 0.4, -1.4).kick("lift", TBOX3 + 0.4, -9).kick("tab", TBOX3 + 0.4, 6).kick("sway", TBOX3 + 0.4, -4); A.arms(TBOX3 + 0.25, L=(-236, -200), R=(236, -210), dur=0.22, ez="out")
A.look.to(TBOX3 + 0.45, (0.95, 0.1), 0.14, "out"); A.arms(TBOX3 + 1.0, L=(-196, -76), R=(170, -110), dur=0.5); A.face(TBOX3 + 0.9, "worried", 0.3)
A.look.to(TNDL, (0.95, -0.05), 0.12, "out"); A.kick("tab", TNDL, 3); A.face(TNDL + 0.15, "worried", 0.25, br=0.9); A.look.to(TNDL + 0.7, (0.0, 0.05), 0.14, "out"); A.turn.to(TNDL + 0.75, 0.0, 0.45)
A.blinks = [0.75, THEAD + 0.9, TU1 + 0.9, TOUT[3] + 0.3, TLET[1] + 0.15, TLET[3] + 0.5, TW[1] + 0.2, TW[3] + 0.5, TREL + 0.5, TF + 0.7, TTWO + 1.0, TNAME[1] + 0.8,
            CUT[1] + 0.6, TR[0] + 0.7, TR[1] + 0.6, TPASS + 0.8, TA_[0] + 0.9, TA_[1] + 0.8, TCOR + 0.5, TPASS2 + 0.9, TSKIP + 0.6, TTH[1] + 0.4, TFLAG + 0.7, TLOOP1 + 0.2, TW1 + 0.3, TSHRUG + 0.9,
            CUT[2] + 0.5, TBEAM + 0.8, TPOLE + 0.9, T192 + 0.7, T192 + 2.2, TST0 + STD_ + 0.5, T62 + 0.8, TJ + 1.0, T3RD + 0.7,
            CUT[3] + 0.5, TG0 + 1.2, TJUN + 0.6, TNOSS + 1.2, CE("c9") + 0.6, TMED_ + 0.9, TEVERY + 0.8, TJAN + 0.6, TLAND + 0.4, TLAND + 1.1,
            CUT[4] + 0.9, TEMP + 0.8, TARC + 0.9, TE[0] + 0.3, TE[1] + 0.8, TOWN + 1.2, T91 + 0.8, TTRE + 0.5, T182 + 0.8, T182 + 1.9, TBOX3 + 0.75, TNDL + 0.5, TNDL + 1.5]

SCENES = [s_stub, s_press, s_ceiling, s_ceiling, s_half]
ZOOM = [(1.0, W / 2, 560), (1.0, W / 2, 560), (1.1, 640, 520), (1.0, W / 2, 560), (1.0, W / 2, 560)]
CHIPS = [(TW[0], CS("c3") - 0.1, "IRS Topic 751: FICA = Federal Insurance Contributions Act"),
         (TF, CUT[1] - 0.05, "IRS Topic 751: FICA taxes = Social Security tax + Medicare tax"),
         (TR[0], TN[1] - 0.1, "SSA: Social Security tax, employee rate 6.2% (2027)"),
         (TR[1], CS("c5") - 0.1, "IRS Topic 751: Medicare tax, employee rate 1.45%"),
         (TA_[0], TA_[1] - 0.1, "exact: 6.2% × $1,192.54 = $73.94 · pay after health insurance (ch. 3)"),
         (TA_[1], CS("c6") - 0.1, "exact: 1.45% × $1,192.54 = $17.29 · together 7.65% = $91.23"),
         (CS("c6"), TTH[0] - 0.1, "IRS IR-2026-133 · exact: standard deduction $16,600 ÷ 52 = $319.23 a week"),
         (TTH[0], TP0, "IRS Topic 751: both taxes use flat rates · no standard deduction"),
         (TPOLE, CS("c8") - 0.1, "SSA: 2027 contribution and benefit base = $192,300 (2026: $184,500)"),
         (TST0 + 0.6, CUT[3] - 0.05, "exact: $1,192.54 × 52 = $62,012.08 · 32% of $192,300"),
         (TTW, TNOSS - 0.1, "Example · exact: $384,600 a year, paid evenly · 26 weekly paychecks = $192,300"),
         (TNOSS, CS("c10") - 0.1, "SSA: 6.2% × $192,300 = $11,922.60 is the most an employee pays in 2027"),
         (CS("c10"), CS("c11") - 0.1, "IRS Topic 751: no wage limit for Medicare · +0.9% on wages over $200,000"),
         (CS("c11"), CUT[4] - 0.05, "SSA: the $192,300 limit is per calendar year"),
         (TEMP, TDRAW - 0.1, "IRS: employers withhold the employee share and pay the employer share"),
         (TDRAW, CS("c13") - 0.1, "IRS Topic 751: employer pays 6.2% + 1.45% too · self-employed pay both halves"),
         (T91, TTRE - 0.1, "exact: employee half $73.94 + $17.29 = $91.23 a week"),
         (T182, CS("c14") - 0.1, "exact: $147.88 + $34.58 = $182.46 a week · 15.3% of $1,192.54"),
         (CS("c14"), DUR - 0.4, "Sources: SSA (cbb.html, 2027 fact sheet) · IRS Topic 751 · opened 3 Dec 2026")]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    P_(0.05, "zip"); [P_(0.15 + 0.14 * i, "tick") for i in range(2)]; P_(0.56, "step"); P_(THEAD, "tick"); P_(THEAD + 0.3, "tick"); P_(TU1, "zip"); [P_(TU1 + 0.14 + 0.18 * i, "tick") for i in range(3)]; P_(TU1 + 0.6, "step")
    [P_(x) for x in TOUT]; [P_(x, "thud") for x in TLET]; P_(TLET[3] + 0.2, "whoosh")
    for x in TW: P_(x, "zip"); P_(x + 0.2, "tick")
    P_(TREL, "whoosh"); P_(TREL + 0.4, "tick"); P_(TF, "whoosh"); P_(TF + 0.5, "step"); P_(TLAW, "zip"); P_(TLAW + 0.3, "tick")
    for j in range(2): P_(TTWO + 0.3 * j, "whoosh"); P_(TTWO + 0.3 * j + 0.5, "step"); P_(TNAME[j])
    P_(TNAME[1] + 0.3, "step")
    for i in range(2): P_(TN[i]); P_(TR[i], "thud"); P_(TA_[i], "thud"); P_(TA_[i] + 0.5, "step")
    P_(TPASS, "zip"); [P_(TPASS + 0.25 + 0.2 * i, "tick") for i in range(4)]; P_(TPASS + PD1, "step")
    P_(TCOR); P_(TRW, "zip"); P_(TRW + 0.1, "step"); P_(TPASS2, "zip"); [P_(TPASS2 + 0.25 + 0.3 * i, "tick") for i in range(5)]; P_(TSKIP, "thud"); P_(TLIFT, "tick"); P_(TPASS2 + PD2, "step")
    [P_(x, "step") for x in TTH]; P_(TFLAG); P_(TFLAG + 0.1, "step"); P_(TA_[1] + 1.05, "step")
    P_(TP0, "whoosh"); [P_(TLOOP0 + 0.02 + (TLOOP1 - TLOOP0) * i / 4, "tick") for i in range(4)]; [P_(TW0 + (TW1 - TW0) * i / 6, "tick") for i in range(6)]; P_(TSHRUG, "step")
    P_(TJ0 + 0.14, "whoosh"); P_(TJ0 + 0.68, "step"); P_(TBEAM, "whoosh"); P_(TBEAM + 0.4, "thud"); P_(TBEAM + 1.0, "whoosh"); P_(TPOLE, "zip"); P_(TPOLE + 0.55, "tick"); P_(TCOL, "zip"); P_(TCOL + COLD, "thud"); P_(T192, "thud"); P_(T192 + 0.7, "whoosh"); P_(TJ1 + 0.14, "whoosh"); P_(TJ1 + 0.68, "step")
    [P_(TST0 + STD_ * (i + 1) / 8, "tick") for i in range(7)]; P_(TST0, "zip"); P_(TST0 + STD_, "step"); P_(T62, "thud"); P_(TJ + 0.14, "whoosh"); P_(TJ + 0.68, "step"); P_(T3RD, "zip")
    P_(TG0, "zip"); [P_(x + 0.3) for x in TMO[:6]]; P_(TJUN, "thud"); P_(TMO[6], "whoosh"); P_(TMO[7] + 0.2, "tick"); P_(TNOSS + 0.3, "whoosh"); P_(THAT, "zip"); P_(THAT + 0.8, "step")
    P_(TMED_, "zip"); P_(TMED_ + 0.35); P_(TEVERY, "zip"); P_(TJAN, "thud"); P_(TRESET, "zip"); P_(TRESET + 0.16, "whoosh"); P_(TLAND, "thud"); P_(TLAND - 0.1)
    for i in range(2): P_(TW1_[i], "whoosh"); P_(TW1_[i] + FD, "thud"); P_(TE[i], "whoosh"); P_(TE[i] + FD, "thud"); P_(TE[i] + FD + 0.05)
    P_(TEMP, "whoosh"); P_(TEMP + 0.48, "step"); P_(TARC, "zip"); P_(TARC + 0.65, "tick"); P_(TDRAW, "zip"); P_(TOWN, "tick"); P_(TOWN + 0.6, "tick")
    P_(TGIVE, "tick"); P_(T91, "thud"); P_(TTRE, "zip"); P_(T182, "thud"); P_(T182 + 0.12, "step"); P_(T182 + 0.5, "sparkle")
    P_(TBOX3, "whoosh"); P_(TBOX3 + 0.4, "thud"); P_(TBOX3 + 0.45, "step"); P_(TBOX3 + 0.8, "tick"); P_(TNDL); P_(TNDL + 0.35, "tick"); P_(TNDL + 0.75, "step")
    return E_

if __name__ == "__main__": film.cli(events)
