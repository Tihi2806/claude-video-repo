"""Round, estimated figures (pass before the join, 6.12.2026; made from the approved ch3.py v2 by patch_r_ch3.py).
The Anatomy of a Paycheck, chapter 3 "Before the count" (pre-tax deductions). 16:9, 60 fps, voice D @ 1.0 and pauses about 20% shorter (owner, 3.12. 15:32; v1 was 0.90), Walt v1.5.
Own plot: payroll scissors snip the end of the paycheck before any tax is counted: 5% into a traditional 401(k) (the owner signed up for it; the
owner pencils "still mine?"). Then three taxes are counted with three tape measures, and they do not measure the same paycheck: federal income
tax stops short of the 401(k) piece, Social Security and Medicare run on past it. The second snip is health insurance: paid through the
employer's plan it slips past all three tapes. HSA / FSA jars can fill the same way; the 401(k) jar gets a tag (income tax: later).
$101.06 left before tax, the three taxes hand back $15.14, so Walt ends up $85.92 lighter. On PLATE I this becomes Fig. 2.
Uses chapter 1 as a library (ch1.py + its cues.json: wipe, leader, pencil, the finished plate).
Figures opened 3.12.2026: IRS Topic 424 (401(k) deferrals: no income tax withholding, still Social Security / Medicare wages), IRS IR-2026-136
(2027 limit $25,500), IRS FAQs on cafeteria plans (sec. 125: generally no income tax withholding, FICA or Medicare), IRS Rev. Proc. 2026-24
(HSA 2027: $4,500 self-only), IRS IR-2026-133 (health FSA 2027: $3,500; brackets), BLS "Medical care premiums in the United States", March 2026
($170.98 a month, single coverage, plans with an employee contribution), BLS USDL-26-1604 ($1,232). The 5% rate is an example.
usage: python3 ch3.py test T1 T2 ... | full T | chunk I N out.mp4 | events | n | cuts"""
import json, math, os, random, subprocess, sys
import numpy as np
from episodes.paycheck.shared import ch1 as K
from waltkit.scene import *
from waltkit.marks import T, L, wob, path_of, the_pencil, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS

# ------------------------------------------------------------------ the example, computed
GROSS = 1232.00; RATE = 0.05; K401 = round(GROSS * RATE, 2); PREM_MO = 170.98; HEALTH = round(PREM_MO * 12 / 52, 2); OUT = round(K401 + HEALTH, 2)
def fed_week(pretax_week): taxable = (GROSS - pretax_week) * 52 - 16600; assert 12800 < taxable < 52025; return round((0.10 * 12800 + 0.12 * (taxable - 12800)) / 52, 2)
FED0, FED1, FED2 = fed_week(0), fed_week(K401), fed_week(OUT)                      # no deductions · after the 401(k) · after both
SS0, MED0 = round(GROSS * 0.062, 2), round(GROSS * 0.0145, 2); FICAW = round(GROSS - HEALTH, 2); SS2, MED2 = round(FICAW * 0.062, 2), round(FICAW * 0.0145, 2)
FEDW1, FEDW2 = round(GROSS - K401, 2), round(GROSS - OUT, 2); NET0 = round(GROSS - FED0 - SS0 - MED0, 2); NET2 = round(GROSS - OUT - FED2 - SS2 - MED2, 2)
LESS = [round(FED0 - FED2, 2), round(SS0 - SS2, 2), round(MED0 - MED2, 2)]; LESS_SUM = round(sum(LESS), 2); LIGHTER = round(NET0 - NET2, 2)
assert (K401, HEALTH, OUT) == (61.60, 39.46, 101.06) and (FED0, FED1, FED2) == (104.61, 97.22, 92.48) and round(FED0 - FED1, 2) == 7.39
assert (FEDW1, FEDW2, FICAW) == (1170.40, 1130.94, 1192.54) and (SS2, MED2) == (73.94, 17.29) and (NET0, NET2) == (1033.15, 947.23)
assert LESS == [12.13, 2.44, 0.57] and LESS_SUM == 15.14 and LIGHTER == 85.92 and round(OUT - LESS_SUM, 2) == LIGHTER
# what the voice and the screen round to, and the rounded amounts still add up
assert (round(K401), round(HEALTH), round(OUT), round(FED0 - FED1), round(LIGHTER)) == (62, 39, 101, 7, 86) and 62 + 39 == 101
assert (round(FEDW1), round(FEDW2), round(FICAW)) == (1170, 1131, 1193) and 1232 - 62 == 1170 and 1170 - 39 == 1131 and 1232 - 39 == 1193
assert [round(x) for x in LESS] == [12, 2, 1] and round(LESS_SUM) == 15 == 12 + 2 + 1 and 101 - 15 == 86

PLUM, SKYB, STEEL = "#8F6AA8", "#5F8FBF", "#C9CED6"
CUT = [0.0, CS("c4") - 0.4, CS("c7") - 0.4, CS("c11") - 0.4, CS("c12") - 0.35, DUR]   # the snip · the count · the second cut · the weigh-up · the plate
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])

# ------------------------------------------------------------------ props
def gstrip(c, x0, y0, x1, h, sym=True):
    c.drawRect(R(x0 + 8, y0 + 10, x1 + 8, y0 + h + 10), F(NAVY, 40)); c.drawRect(R(x0, y0, x1, y0 + h), F(GREEN)); c.drawRect(R(x0 + 14, y0 + 14, x1 - 14, y0 + h - 14), S(DGREEN, 3))
    if sym: mx = (x0 + x1) / 2; r = h * 0.34; c.drawOval(R(mx - r * 1.05, y0 + h / 2 - r, mx + r * 1.05, y0 + h / 2 + r), F(DGREEN)); L(c, "$", mx, y0 + h / 2 - 2, h * 0.5, GREEN, LORA, 700)
    c.drawRect(R(x0, y0, x1, y0 + h), S(NAVY, 6))
def piece(c, cx, cy, w, h, col, rot=0.0, a=255):
    c.save(); c.translate(cx, cy); c.rotate(rot); c.drawRect(R(-w / 2, -h / 2, w / 2, h / 2), F(col, a)); c.drawRect(R(-w / 2, -h / 2, w / 2, h / 2), S(NAVY, 5, a)); c.restore()
def ghost(c, x0, y0, x1, y1, col, a=1.0):
    if a <= 0: return
    c.drawRect(R(x0, y0, x1, y1), F(col, 46 * a)); c.drawRect(R(x0 + 2, y0 + 2, x1 - 2, y1 - 2), S(col, 4, 255 * a, dash=(9, 6)))
def scissors(c, x, y, ang, blade=190, sc=1.45):
    """payroll's scissors, pivot at (x, y), blades pointing down; ang = half opening in degrees"""
    c.save(); c.translate(x, y); c.scale(sc, sc); blade = blade / sc
    c.drawLine(0, -108, 0, -300, S(NAVY, 5)); plate(c, "PAYROLL", 0, -132, 21, NAVY, CREAM)
    for s in (-1, 1):
        c.save(); c.rotate(s * ang); p = skia.Path(); p.moveTo(-9 * s, -6); p.lineTo(9 * s, 0); p.lineTo(3 * s, blade); p.close(); c.drawPath(p, F(STEEL)); c.drawPath(p, S(NAVY, 4))
        c.drawLine(4 * s, -4, -16 * s, -52, S(NAVY, 13)); c.drawLine(4 * s, -4, -16 * s, -52, S(CORAL, 6)); c.drawCircle(-24 * s, -76, 24, S(NAVY, 15)); c.drawCircle(-24 * s, -76, 24, S(CORAL, 8)); c.restore()
    c.drawCircle(0, 0, 8, F(NAVY)); c.restore()
def jar(c, cx, by, w, h, label, k=1.0, is_ghost=False, sub=None, subk=0.0):
    if k <= 0: return
    c.save(); c.translate(cx, by); c.scale(k, k); body = RR(-w / 2, -h + 10, w / 2, 0, 20)
    if is_ghost: c.drawRRect(body, F(WHITE, 60)); c.drawRRect(body, S(NAVY, 4, 230, dash=(11, 8)))
    else:
        c.drawOval(R(-w / 2 - 6, -8, w / 2 + 6, 10), F(NAVY, 36)); c.drawRRect(body, F(WHITE, 96)); c.drawRRect(body, S(NAVY, 5)); c.drawRRect(RR(-w / 2 - 7, -h, w / 2 + 7, -h + 18, 9), F(PAPER2)); c.drawRRect(RR(-w / 2 - 7, -h, w / 2 + 7, -h + 18, 9), S(NAVY, 5))
        c.drawLine(-w / 2 + 16, -h + 40, -w / 2 + 16, -h + 84, S(WHITE, 6, 200))
    y0 = -74 if sub else -64; c.drawRect(R(-w / 2 + 7, y0, w / 2 - 7, -18), F(PAPER2, 255 if not is_ghost else 215)); c.drawRect(R(-w / 2 + 7, y0, w / 2 - 7, -18), S(NAVY, 3))
    L(c, label, 0, (y0 + 20) if sub else -41, 25 if len(label) < 8 else 21, NAVY, MONT, 800)
    if sub: L(c, sub, 0, -30, 12.5, NAVY, MONT, 800, a=subk)
    c.restore()
def tape(c, x0, y, x1, col):
    """a tape measure pulled out of its reel: one tick per $100"""
    c.drawCircle(x0 - 34, y, 29, F(col)); c.drawCircle(x0 - 34, y, 29, S(NAVY, 5)); c.drawCircle(x0 - 34, y, 7, F(NAVY))
    if x1 <= x0 + 2: return
    c.drawRect(R(x0 - 6, y - 18, x1, y + 18), F(PAPER2)); c.drawRect(R(x0 - 6, y - 18, x1, y + 18), F(col, 120)); c.drawRect(R(x0 - 6, y - 18, x1, y + 18), S(NAVY, 4)); n = 1
    while x0 + n * 100 * PX < x1 - 4: xx = x0 + n * 100 * PX; c.drawLine(xx, y - 18, xx, y - 3, S(NAVY, 2.5)); n += 1
    c.drawRect(R(x1 - 5, y - 24, x1 + 5, y + 24), F(NAVY))
def flight(a, b, u, arc=150): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - arc * 4 * u * (1 - u))

# ================================================================== 1. the snip (the desk)
WX, WY, WS = K.WX, K.WY, K.WS
BX0, BX1, BY, BH = 560, 1560, 560, 150; PXA = (BX1 - BX0) / GROSS; XC1 = BX1 - K401 * PXA                # the cut line of the 401(k) piece, to scale
TS1 = WT("c1", "tax") + 0.02; TFORM = WT("c2", "owner") - 0.25; TSIGN = WT("c2", "signed"); T5 = WT("c2", "five") - 0.05; TJAR = WT("c2", "into") - 0.35
TFL1 = WT("c2", "four") - 0.1; TLAB = WT("c2", "kay"); TAMT1 = WT("c3", "sixty-two") - 0.05
TP0 = CE("c3") + 0.12; TLOOP0, TLOOP1 = TP0 + 0.3, TP0 + 0.75; TW0, TW1 = TP0 + 0.85, TP0 + 1.4; TSHRUG = TW1 + 0.1
SCY = Track(-330.0).to(0.0, 395.0, 0.5, "out").to(0.92, 455.0, 0.28, "io").to(TS1 + 0.3, -330.0, 0.5, "in")
def SCA(t): return 20 - 17 * (math.sin(math.pi * lin(t, 0.66, 0.9)) if t < 0.9 else 0.0) - 18 * lin(t, TS1, TS1 + 0.09)
JAX, JAB, JAW, JAH = 1700, 852, 140, 204
NOTE, NOTE_XY, NOTE_ROT, NOTE_SZ = "still mine?", (1290, 792), -4.0, 108
_r = random.Random(7)
LOOP = wob([(JAX + 118 * (1 + 0.05 * u) * math.cos(math.radians(205) + u * 1.1 * 2 * math.pi), JAB - 104 + 134 * (1 + 0.05 * u) * math.sin(math.radians(205) + u * 1.1 * 2 * math.pi)) for u in [i / 63 for i in range(64)]], 1.6, _r, 9)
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
_rs = random.Random(3); SIGN = wob([(-150 + 300 * u, 20 * math.sin(u * 21) * (1 - 0.5 * u) - 6 * u) for u in [i / 47 for i in range(48)]], 1.2, _rs, 5)
FX, FY, FW, FH = 1120, 262, 470, 216
def form(c, t):
    dy = -700 * (1 - E("out", (t - TFORM) / 0.5))
    if t < TFORM: return
    c.save(); c.translate(FX, FY + dy); c.rotate(-2 + 2.2 * dmp(t - TFORM - 0.5, 1.6, 0.22) + 1.6 * dmp(t - T5, 2.4, 0.25))
    c.drawRect(R(-FW / 2 + 9, -FH / 2 + 12, FW / 2 + 9, FH / 2 + 12), F(NAVY, 36)); c.drawRect(R(-FW / 2, -FH / 2, FW / 2, FH / 2), F(PAPER2)); c.drawRect(R(-FW / 2, -FH / 2, FW / 2, FH / 2), S(NAVY, 5))
    L(c, "PAYROLL  ·  PRE-TAX ELECTION", -FW / 2 + 28, -FH / 2 + 38, 24, NAVY, LORA, 600, "l"); c.drawLine(-FW / 2 + 28, -FH / 2 + 62, FW / 2 - 28, -FH / 2 + 62, S(NAVY, 3))
    L(c, "Traditional 401(k):", -FW / 2 + 28, -6, 28, NAVY, LORA_I, 500, "l"); c.drawLine(64, 12, 132, 12, S(NAVY, 2.5)); L(c, "of pay", 144, -4, 26, NAVY, LORA_I, 500, "l", a=0.8)
    ks = stamp(t, T5, 0.18, 1.8)
    if ks > 0: L(c, "5%", 98, -10, 46, NAVY, ELITE, None, "c", sc=ks)
    L(c, "signed", -FW / 2 + 28, 70, 20, NAVY, LORA_I, 500, "l", a=0.6); c.drawLine(-FW / 2 + 100, 82, FW / 2 - 40, 82, S(GRID, 3)); kg = lin(t, TSIGN, TSIGN + 0.45)
    if kg > 0: c.save(); c.translate(70, 62); m = max(2, int(len(SIGN) * kg)); c.drawPath(path_of(SIGN[:m]), S(NAVY, 3.5)); c.restore()
    c.restore()
def s_snip(c, t):
    ground(c); cut = t >= TS1 + 0.09; tug = 2.0 * dmp(t - 0.78, 2.3, 0.2) + 1.4 * dmp(t - TS1 - 0.1, 2.6, 0.25)
    form(c, t)
    kj = E("out", (t - TJAR) / 0.5) if t >= TJAR else 0.0; jx = JAX + 420 * (1 - kj)
    # the piece that was cut off: hangs beside the strip, then drops into the jar
    pw = BX1 - XC1; u = E("io", (t - TFL1) / 0.55) if t >= TFL1 else 0.0; sep = E("out", (t - TS1 - 0.09) / 0.3) if cut else 0.0
    p0 = (XC1 + pw / 2 + 18 * sep, BY + 14 * sep); p1 = (JAX, JAB - 34 - BH / 2 + 2); pp = flight(p0, p1, u, 170) if u > 0 else p0
    c.save(); c.translate(BX0, BY); c.rotate(tug); c.translate(-BX0, -BY); gstrip(c, BX0, BY - BH / 2, XC1 if cut else BX1, BH)
    if not cut and t >= TS1: c.drawLine(XC1, BY - BH / 2 - 8, XC1, BY - BH / 2 - 8 + (BH + 16) * lin(t, TS1, TS1 + 0.09), S(NAVY, 4))
    c.restore()
    if cut: piece(c, pp[0], pp[1], pw, BH, mixc(GREEN, PLUM, lin(t, TS1 + 0.15, TS1 + 0.5)), 5 * sep * (1 - u))
    if kj > 0: jar(c, jx, JAB, JAW, JAH, "401(k)" if t >= TLAB else "", 1.0);
    if t >= TLAB: kl = pop(t, TLAB, 0.2)
    ks = stamp(t, TAMT1, 0.18)
    if ks > 0: plate(c, f"≈ ${K401:.0f}", JAX - 4, 566, 62, NAVY, CREAM, ks, -2)
    if SCY(t) > -320: scissors(c, XC1, SCY(t), SCA(t))
    walt15(c, WX, WY, WS, A.params(t, fat=FAT(t), bills=3 if t < TS1 else 2))
    if t >= TLOOP0: K.pencil_part(c, LOOP, LOOPB, lin(t, TLOOP0, TLOOP1))
    if t >= TW0:
        im = T(NOTE, NOTE_SZ, PENCIL, CAVEAT, 700); w, h = im.width(), im.height(); fr = lin(t, TW0, TW1)
        c.save(); c.translate(*NOTE_XY); c.rotate(NOTE_ROT); c.clipRect(R(-w / 2, -h, -w / 2 + w * fr, h)); pt = skia.Paint(AntiAlias=True); pt.setAlphaf(0.92)
        c.drawImage(im, -w / 2, -h / 2, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), pt); c.restore()
    if t >= TP0: the_pencil(c, pencil_pos(t), 34, 640)

# ================================================================== 2-4. the bench: three taxes, three tape measures
W3X, W3Y, W3S = 250, 885, 0.8
SX, SXE, SYT, SHH = 520, 1520, 230, 100; PX = (SXE - SX) / GROSS; W401, WHL = K401 * PX, HEALTH * PX
E1 = SXE - W401; E2 = E1 - WHL                                                    # the strip's end after the first cut and after the second
ROW = [425, 512, 599]; RCOL = [CORAL, TEAL, GOLD]; RNAME = ["FEDERAL INCOME TAX", "SOCIAL SECURITY", "MEDICARE"]; RX = 1548
JX = [1180, 1370, 1560, 1740]; JB, JW, JH = 852, 130, 152
TREEL = [WT("c4", "three") + 0.3 * i for i in range(3)]; THEAD = WT("c4", "counted"); TG1 = WT("c4", "don't"); TG2 = TG1 + 0.5
TFT = CS("c5") + 0.2; TFD = 1.1; TFR = TFT + TFD + 0.2; TJB = WT("c5", "one"); T739 = WT("c5", "seven") - 0.05; TPT = TG1 - 0.1
TST = CS("c6"); TMT = WT("c6", "medicare") - 0.05; TPUSH = WT("c6", "skip") - 0.05; TSR = WT("c6", "twelve") - 0.05; TMR = TSR + 0.42
TJ2 = CUT[2] + 0.15; TSC2 = WT("c7", "insurance"); TS2 = WT("c7", "cut") - 0.05; TFL2 = TS2 + 0.5; TAMT2 = WT("c7", "thirty-nine") + 0.15
TPLAN = WT("c8", "employer"); THOP = WT("c8", "slips") - 0.1; TRET = [WT("c8", "all") - 0.05 + 0.27 * i for i in range(3)]
TH1 = WT("c9", "savings") - 0.1; TH2 = WT("c9", "flexible") - 0.1; TGF = [WT("c9", "leave") - 0.05, WT("c9", "leave") + 0.4]
TBUMP = WT("c10", "four") - 0.05; TTAG = WT("c10", "isn't") - 0.05; TPEEK = WT("c10", "comes") - 0.05
TLEFT = WT("c11", "left"); TBRK = WT("c11", "one") - 0.15; T101 = WT("c11", "hundred"); TLESS = [WT("c11", "and") + 0.33 * i for i in range(3)]; T86 = WT("c11", "eighty-six") - 0.05
TEND_F = Track(float(SX)).to(TFT, E1, TFD, "io").to(TRET[0], E2, 0.25, "io")       # where each tape ends
TEND_S = Track(float(SX)).to(TST, E1, 0.6, "io").to(TPUSH, float(SXE), 0.35, "out").to(TRET[1], SXE - WHL, 0.25, "io")
TEND_M = Track(float(SX)).to(TMT, E1, 0.55, "io").to(TPUSH, float(SXE), 0.35, "out").to(TRET[2], SXE - WHL, 0.25, "io")
TENDS = [TEND_F, TEND_S, TEND_M]
SC2Y = Track(-330.0).to(TSC2, 202.0, 0.5, "out").to(TS2 + 0.12, -330.0, 0.42, "in")
def SC2A(t): return 20 - 17 * (math.sin(math.pi * lin(t, TSC2 + 0.62, TSC2 + 0.86))) - 18 * lin(t, TS2, TS2 + 0.09)
def readout(t, i):
    if i == 0:
        if t < TFR: return None, 0
        return (f"≈ ${FEDW1:,.0f}", pop(t, TFR, 0.2)) if t < TRET[0] + 0.25 else (f"≈ ${FEDW2:,.0f}", pop(t, TRET[0] + 0.25, 0.2))
    t0 = (TSR, TMR)[i - 1]
    if t < t0: return None, 0
    return (f"${GROSS:,.0f}", pop(t, t0, 0.2)) if t < TRET[i] + 0.25 else (f"≈ ${FICAW:,.0f}", pop(t, TRET[i] + 0.25, 0.2))
def s_bench(c, t):
    ground(c); k = scene_of(t); sh = E("io", (t - THOP) / 0.5) if t >= THOP else 0.0; cut2 = t >= TS2 + 0.09
    # the strip, the ghosts of what left, the limits each tape stops at
    gstrip(c, SX, SYT, E2 if cut2 else E1, SHH); g1 = E1 - WHL * sh                # left edge of the 401(k) ghost
    gl = -18 * dmp(t - TLEFT, 2.6, 0.3) - 12 * dmp(t - TG1 - 0.3, 2.6, 0.3) - 12 * dmp(t - TJB, 2.6, 0.3)
    ghost(c, g1, SYT + gl, g1 + W401, SYT + SHH + gl, PLUM, 1 + 0.6 * dmp(t - TPUSH, 3.0, 0.3) + 0.8 * dmp(t - TG1 - 0.3, 3.0, 0.3) + 0.8 * dmp(t - TJB, 3.0, 0.3))
    if cut2:
        if t < TFL2 + 0.5:                                                         # the health piece: cut, hangs, drops into its jar
            u = E("io", (t - TFL2) / 0.5) if t >= TFL2 else 0.0; sep = E("out", (t - TS2 - 0.09) / 0.3); p0 = (E2 + WHL / 2, SYT + SHH / 2 + 16 * sep); pp = flight(p0, (JX[1], JB - 30 - SHH / 2), u, 60)
            if u < 1: piece(c, pp[0], pp[1], WHL, SHH, mixc(GREEN, SKYB, lin(t, TS2 + 0.12, TS2 + 0.4)))
        if t >= TFL2:                                                              # its ghost stays, then slips past the 401(k) ghost to the far end
            hx = E2 + (SXE - WHL - E2) * sh; hy = -74 * 4 * sh * (1 - sh) - 18 * dmp(t - TLEFT - 0.12, 2.6, 0.3); ghost(c, hx, SYT + hy, hx + WHL, SYT + SHH + hy, SKYB, lin(t, TFL2, TFL2 + 0.3))
    if not cut2 and t >= TS2: c.drawLine(E2, SYT - 8, E2, SYT - 8 + (SHH + 16) * lin(t, TS2, TS2 + 0.09), S(NAVY, 4))
    for i, (tg, gx) in enumerate(((TG1, g1), (TG2, g1 + W401))):
        kg = lin(t, tg, tg + 0.4)
        if kg > 0: c.drawLine(gx, SYT + SHH + 8, gx, SYT + SHH + 8 + (ROW[2] + 30 - SYT - SHH - 8) * kg, S(NAVY, 2.5, 200, dash=(9, 7)))
    # three tape measures and what each one counts
    K.wipe(c, "EACH TAX COUNTS", RX, ROW[0] - 56, 22, MONT, 800, lin(t, THEAD, THEAD + 0.4), a=0.8)
    for i in range(3):
        kr = pop(t, TREEL[i], 0.2)
        if kr <= 0: continue
        y = ROW[i]; bump = 1 + 0.16 * (dmp(t - (TFT, TST, TMT)[i], 3.0, 0.3) + (dmp(t - TBUMP, 3.0, 0.3) if i == 0 else 0.0))
        c.save(); c.translate(SX - 34, y); c.scale(kr * bump, kr * bump); c.translate(-(SX - 34), -y); tape(c, SX, y, TENDS[i](t), RCOL[i]); c.restore()
        K.wipe(c, RNAME[i], SX, y - 37, 24, MONT, 800, lin(t, TREEL[i] + 0.1, TREEL[i] + 0.45)); txt, kk = readout(t, i)
        if txt and kk > 0: L(c, txt, RX, y, 36, NAVY, ELITE, None, "l", sc=kk)
    if k == 1:
        ks = stamp(t, T739, 0.18)
        if ks > 0: plate(c, f"≈ −${FED0 - FED1:.0f}", 1828, ROW[0] + 1, 26, CORAL, CREAM, ks, -2, pad=16)
    # the jars
    pk = 44 * math.sin(math.pi * lin(t, TPEEK, TPEEK + 0.6)); piece(c, JX[0], JB - 30 - SHH / 2 - pk, W401, SHH, PLUM)
    if cut2 and t >= TFL2 + 0.5: piece(c, JX[1], JB - 30 - SHH / 2, WHL, SHH, SKYB)
    for j, tg in enumerate(TGF):                                                   # ghost pieces for the two accounts that can fill the same way
        u = E("io", (t - tg) / 0.5) if t >= tg else 0.0
        if u > 0:
            pp = flight((E2 + 10, SYT + SHH / 2), (JX[2 + j], JB - 30 - 42), u, 40); a_ = min(1.0, u / 0.2)
            c.drawRect(R(pp[0] - 12, pp[1] - 42, pp[0] + 12, pp[1] + 42), F(CORAL, 30 * a_)); c.drawRect(R(pp[0] - 12, pp[1] - 42, pp[0] + 12, pp[1] + 42), S(CORAL, 3.5, 255 * a_, dash=(7, 5)))
    jar(c, JX[0], JB, JW, JH, "401(k)", 1 + 0.06 * dmp(t - TBUMP, 3.0, 0.3) + 0.05 * dmp(t - TPEEK - 0.55, 3.0, 0.3) + 0.09 * dmp(t - TG2 - 0.3, 3.0, 0.3) + 0.09 * dmp(t - TJB, 3.0, 0.3) + 0.08 * dmp(t - TLEFT - 0.15, 3.0, 0.3))
    if k >= 2:
        jar(c, JX[1], JB, JW, JH, "HEALTH", pop(t, TJ2, 0.22) * (1 + 0.07 * dmp(t - TFL2 - 0.5, 3.0, 0.3) + 0.07 * dmp(t - TPLAN, 3.0, 0.3) + 0.08 * dmp(t - TLEFT - 0.27, 3.0, 0.3)), sub="EMPLOYER PLAN", subk=lin(t, TPLAN, TPLAN + 0.3))
        for j_, (th, nm) in enumerate(((TH1, "HSA"), (TH2, "FSA"))):                 # dashed jars drop in
            if t >= th: jar(c, JX[2 + j_], JB - 330 * (1 - E("out", (t - th) / 0.4)) - 14 * dmp(t - th - 0.4, 2.8, 0.3), JW, JH, nm, 1.0, True)
        ks = stamp(t, TAMT2, 0.18)
        if ks > 0 and k == 2: plate(c, f"≈ ${HEALTH:.0f}", JX[1], 650, 34, NAVY, CREAM, ks, -2, pad=16)
        if t >= TTAG:                                                               # the tag on the 401(k) jar
            kt = pop(t, TTAG, 0.22); sw = 16 * dmp(t - TTAG, 1.7, 0.16) + 9 * dmp(t - TPEEK - 0.1, 1.8, 0.18); ax, ay = JX[0] - JW / 2 - 4, JB - JH + 12
            c.save(); c.translate(ax, ay); c.rotate(sw); c.scale(kt, kt); c.drawLine(0, 0, -46, 44, S(NAVY, 3)); c.translate(-46, 44); c.rotate(-8)
            c.drawRRect(RR(-238, -4, 8, 50, 9), F(GOLD)); c.drawRRect(RR(-238, -4, 8, 50, 9), S(NAVY, 4)); c.drawCircle(-6, 9, 4.5, F(NAVY)); L(c, "INCOME TAX: LATER", -122, 24, 20, NAVY, MONT, 800); c.restore()
    if SC2Y(t) > -320 and k == 2: scissors(c, E2, SC2Y(t), SC2A(t), 140, 1.0)
    # the weigh-up
    if k == 3:
        kb = E("io", (t - TBRK) / 0.4) if t >= TBRK else 0.0
        if kb > 0:
            bx0, bx1, by = E2 - 4, SXE + 4, SYT - 20; xe = bx0 + (bx1 - bx0) * kb; c.drawLine(bx0, by, xe, by, S(NAVY, 3.5)); c.drawLine(bx0, by, bx0, by + 13, S(NAVY, 3.5))
            if kb >= 1: c.drawLine(bx1, by, bx1, by + 13, S(NAVY, 3.5)); c.drawLine((bx0 + bx1) / 2, by, (bx0 + bx1) / 2, by - 16, S(NAVY, 3.5))
        ks = stamp(t, T101, 0.18)
        if ks > 0: plate(c, f"≈ ${OUT:.0f}", (E2 + SXE) / 2, SYT - 74, 42, NAVY, CREAM, ks, -2); L(c, "left before tax", (E2 + SXE) / 2 - 150, SYT - 73, 27, NAVY, LORA_I, 600, "r", a=lin(t, T101 + 0.2, T101 + 0.5))
        for i in range(3):
            if t < TLESS[i]: continue
            L(c, f"≈ −${LESS[i]:.0f}", 1764, ROW[i] + 1, 27, CORAL, ELITE, None, "l", sc=pop(t, TLESS[i], 0.2)); u = E("io", (t - TLESS[i] - 0.05) / 0.45)
            if 0 < u < 1:                                                           # what the tax hands back flies to Walt
                pp = flight((1700, ROW[i]), (W3X, W3Y - W3S * (LEG1 + 380) - 6), u, 120 - 30 * i); wd = (26, 14, 9)[i]
                c.save(); c.translate(*pp); c.rotate(-200 * u); c.drawRect(R(-wd / 2, -30, wd / 2, 30), F(GREEN)); c.drawRect(R(-wd / 2, -30, wd / 2, 30), S(NAVY, 4)); c.restore()
        ks = stamp(t, T86, 0.18)
        if ks > 0: plate(c, f"ONLY ≈ ${LIGHTER:.0f} LIGHTER", 262, 318, 31, GREEN, NAVY, ks, -2)
    f = FAT(t); idle = 3 * math.sin(2 * math.pi * 0.42 * t + 1.0)
    walt15(c, W3X, W3Y, W3S, A.params(t, fat=f, bills=2))

# ================================================================== 5. PLATE I: Fig. 2
PT = K.TEND + 1.6; XC = K.SX0 + 620; PXP = K.SW / GROSS; PW1, PW2 = K401 * PXP, HEALTH * PXP
TF2 = WT("c12", "figure") - 0.05; TLB = [WT("c12", "what"), WT("c12", "what") + 0.45]; TBX = [WT("c12", "income") - 0.05, WT("c12", "income") + 0.35]; TN2 = [WT("c13", "two") - 0.05, WT("c13", "two") + 0.33]
_x = K.X0 + 112 + T("Not in Fig. 1:", 28, NAVY, LORA_I, 600).width() + 14; BOXX = []
for _nm in K.NOT_ITEMS: BOXX.append(_x + 14); _x += 36 + T(_nm, 28, NAVY, LORA_I, 500).width() + 26
TIP3 = Track(K.REST, "pt")
TIP3.to(TF2 - 0.5, K.P2S(XC + 44, K.SY + K.SH + 24), 0.45, "io", 0.08).to(TBX[0] - 0.55, K.P2S(K.PCX + 575, K.Y0 + 205), 0.5, "io", 0.08).to(CE("c12") + 0.2, K.REST, 0.45, "io", 0.08).to(TN2[0] - 0.4, K.tgt("ss"), 0.42, "io", 0.08).to(TN2[1] - 0.05, K.tgt("med"), 0.3, "io", 0.1)
def stick3(t):
    tx, ty = TIP3(t); tb = ((tx - K.WBX) / K.WBS, (ty - K.WBY) / K.WBS + LEG1); shd = (-127.0, -190.0); dx, dy = tb[0] - shd[0], tb[1] - shd[1]; n = math.hypot(dx, dy) + 1e-6; wr = (shd[0] + dx / n * 178, shd[1] + dy / n * 178)
    def fn(c, w_): c.drawLine(w_[0], w_[1], tb[0], tb[1], S(NAVY, 16)); c.drawLine(w_[0], w_[1], tb[0], tb[1], S("#8A6A3E", 8)); c.drawCircle(tb[0], tb[1], 10, F(CORAL)); c.drawCircle(tb[0], tb[1], 10, S(NAVY, 4))
    return wr, fn
def s_plate(c, t):
    ground(c); K.plate_sheet(c, PT)
    c.save(); c.translate(K.PCX, K.PCY); c.rotate(K.PROT); c.translate(-K.PCX, -K.PCY); SY, SH = K.SY, K.SH
    # as chapter 2 left it: gross pay ringed, the dashed cut
    x0, x1, y0, y1 = K.SX0 - 16, K.SX0 + K.SW + 3 * K.SGAP + 16, SY - 31, SY + SH + 14; c.drawRect(R(x0, y0, x1, y1), S(CORAL, 7))
    L(c, "Gross pay", K.SX0, SY - 76, 40, CORAL, LORA, 600, "l"); L(c, "$1,232", K.SX0 + 270, SY - 74, 40, NAVY, ELITE, None, "c")
    for i, s_ in enumerate(("Fig. 2:", "what leaves", "before income tax")): L(c, s_, K.SX0, SY + SH + 196 + 28 * i, 24 if i == 0 else 23, CORAL, LORA_I, 600, "l")
    g = E("io", (t - TF2) / 0.5) if t >= TF2 else 0.0; lift = 70 * g
    if g <= 0: c.drawLine(XC, SY - 14, XC, SY + SH + 14, S(CORAL, 6, dash=(13, 9)))
    else:                                                                           # Fig. 2: the two pre-tax pieces, cut to scale out of the strip
        c.drawRect(R(XC, SY - 3, XC + PW1 + PW2, SY + SH + 3), F(PAPER2)); c.drawRect(R(XC, SY, XC + PW1 + PW2, SY + SH), F(CORAL, 22)); c.drawRect(R(XC, SY, XC + PW1 + PW2, SY + SH), S(NAVY, 3, dash=(9, 7)))
        c.drawLine(XC, SY, XC, SY + SH, S(NAVY, 5)); c.drawLine(XC + PW1 + PW2, SY, XC + PW1 + PW2, SY + SH, S(NAVY, 5))
        for xa, w_, col in ((XC, PW1, PLUM), (XC + PW1, PW2, SKYB)):
            c.drawRect(R(xa + 6, SY - lift + 8, xa + w_ + 6, SY + SH - lift + 8), F(NAVY, 40)); c.drawRect(R(xa, SY - lift, xa + w_, SY + SH - lift), F(mixc(GREEN, col, g))); c.drawRect(R(xa, SY - lift, xa + w_, SY + SH - lift), S(NAVY, 5))
        L(c, "Fig. 2", XC - 14, SY - 58, 27, NAVY, LORA_I, 600, "r", a=lin(t, TF2 + 0.3, TF2 + 0.6))
    for i, (nm, xa, w_, sz) in enumerate(((f"401(k)  ≈ ${K401:.0f}", XC, PW1, 23), (f"health  ≈ ${HEALTH:.0f}", XC + PW1, PW2, 20))):   # each piece carries its own label, read upward
        kl = lin(t, TLB[i], TLB[i] + 0.35)
        if kl > 0: L(c, nm, xa + w_ / 2 + 1, SY + SH / 2 - lift, sz, WHITE, MONT, 800, "c", rot=-90, a=kl)
    for i, (bi, col) in enumerate(((2, PLUM), (1, SKYB))):                          # two of the empty boxes from chapter 1 fill in
        kb = pop(t, TBX[i], 0.22)
        if kb > 0: c.save(); c.translate(BOXX[bi], K.Y0 + 228); c.scale(kb, kb); c.drawRect(R(-13, -18, 13, 18), F(PAPER2)); c.drawRect(R(-12, -17, 12, 17), F(col)); c.drawRect(R(-12, -17, 12, 17), S(NAVY, 3.5)); c.restore()
    tx0 = K.SX0 + 334
    for i, kk in enumerate(("ss", "med")):                                          # next: the two taxes of chapter 4
        kr = pop(t, TN2[i], 0.22)
        if kr > 0: c.save(); c.translate(tx0, K.ROWY[kk]); c.scale(kr, kr); c.drawCircle(0, 0, 31, S(CORAL, 6)); c.restore()
    c.restore(); wr, fn = stick3(t)
    walt15(c, K.WBX, K.WBY, K.WBS, A.params(t, fat=0.86, bills=2, armL=wr, held=(-1, fn), facing=-1))

# ================================================================== Walt's acting
FAT = Track(0.90).to(TS1 + 0.1, 0.84, 0.5, "back").to(TS2 + 0.1, 0.80, 0.5, "back")
for _i in range(3): FAT.to(TLESS[_i] + 0.5, 0.80 + (0.018, 0.024, 0.028)[_i], 0.3, "back")
GRIP = (205, -200)
A = Actor("happy", (0.85, -0.05))
A.cut(0.0, "happy", (0.85, -0.05), 0.4, 0.0, (-196, -76), GRIP)
A.look.to(0.2, (0.9, -0.8), 0.14, "out"); A.face(0.3, "surprised", 0.2); A.kick("sq", 0.78, 0.9).kick("tab", 0.78, 5); A.face(0.95, "worried", 0.25, br=0.8); A.look.to(1.0, (0.95, -0.2), 0.3, "io")
A.kick("sq", TS1 + 0.1, -1.2).kick("lift", TS1 + 0.1, -6); A.face(TS1 + 0.12, "surprised", 0.16); A.look.to(TS1 + 0.45, (0.98, 0.05), 0.2, "io"); A.face(TS1 + 0.9, "worried", 0.3)
A.look.to(TFORM + 0.15, (0.7, -0.85), 0.14, "out"); A.face(TFORM + 0.5, "think", 0.3); A.look.to(TSIGN + 0.1, (0.72, -0.7), 0.3, "io"); A.look.to(T5 - 0.05, (0.78, -0.8), 0.14, "out"); A.kick("sq", T5, 0.6); A.face(T5 + 0.15, "surprised", 0.2, br=0.6)
A.look.to(T5 + 0.9, (0.98, 0.0), 0.3, "io"); A.face(T5 + 1.0, "worried", 0.3); A.look.to(TJAR + 0.1, (0.98, 0.45), 0.14, "out"); A.look.to(TFL1 + 0.05, (0.98, 0.0), 0.14, "out"); A.look.to(TFL1 + 0.2, (0.98, 0.5), 0.4, "io")
A.kick("sq", TFL1 + 0.55, 0.6); A.face(TLAB + 0.1, "think", 0.3); A.look.to(TAMT1 - 0.1, (0.98, 0.05), 0.14, "out"); A.kick("sq", TAMT1, 0.8); A.face(TAMT1 + 0.1, "worried", 0.25)
A.arms(TAMT1 + 0.4, L=(-140, -166), dur=0.5); A.look.to(TP0 + 0.22, (0.98, 0.4), 0.14, "out"); A.face(TLOOP0 + 0.1, "think", 0.3); A.look.to(TW0 + 0.05, (0.85, 0.55), 0.16, "out")
A.look.to(TSHRUG, (0.0, 0.05), 0.14, "out"); A.turn.to(TSHRUG + 0.05, 0.0, 0.4); A.arms(TSHRUG, L=(-232, -150), dur=0.4); A.face(TSHRUG + 0.05, "worried", 0.25, br=0.8)
# the count
A.cut(CUT[1], "neutral", (0.85, -0.75), 0.4, 0.0)
for _i in range(3): A.look.to(TREEL[_i] - 0.05, (0.7, -0.55 + 0.22 * _i), 0.12, "out"); A.kick("tab", TREEL[_i], 2.5)
A.face(THEAD, "think", 0.3); A.look.to(THEAD, (0.98, -0.75), 0.3, "io"); A.look.to(TG1, (0.95, -0.9), 0.14, "out"); A.look.to(TG1 + 0.1, (0.95, -0.2), 0.8, "io")
A.arms(TPT, R=(172, -306), dur=0.45, lead="R"); A.pdirR.to(TPT, -40.0, 0.01); A.gesture(TPT + 0.3, "pointR", 1.0); A.kick("sq", TG1 + 0.3, 0.5); A.gesture(CE("c4") + 0.1, "pointR", 0.0, 0.2); A.arms(CE("c4") + 0.25, R=(196, -76), dur=0.45, lead="R")
A.look.to(TFT - 0.1, (0.6, -0.5), 0.14, "out"); A.look.to(TFT + 0.05, (0.98, -0.5), TFD, "io"); A.face(TFT + TFD + 0.1, "aha", 0.22); A.kick("sq", TFT + TFD, 0.6); A.look.to(TFR, (0.98, -0.45), 0.14, "out"); A.look.to(TJB - 0.1, (0.98, -0.9), 0.14, "out"); A.look.to(TJB + 0.35, (0.9, 0.5), 0.2, "io"); A.kick("tab", TJB, 3)
A.face(T739 + 0.1, "joy", 0.2); A.kick("sq", T739, 1.0).kick("lift", T739, -5); A.arms(T739 + 0.15, L=(-205, -212), dur=0.45); A.gesture(T739 + 0.5, "thumbL", 1.0)
A.gesture(CE("c5") + 0.3, "thumbL", 0.0, 0.2); A.arms(CE("c5") + 0.45, L=(-196, -76), dur=0.45); A.face(CE("c5") + 0.5, "happy", 0.3)
A.look.to(TST - 0.1, (0.6, -0.25), 0.14, "out"); A.look.to(TST + 0.05, (0.98, -0.25), 0.55, "io"); A.face(TST + 0.3, "neutral", 0.3, br=0.5); A.look.to(TMT - 0.05, (0.6, 0.0), 0.14, "out"); A.look.to(TMT + 0.05, (0.98, 0.0), 0.5, "io")
A.arms(TPUSH - 0.25, L=(-222, -214), R=(222, -214), dur=0.35); A.face(TPUSH - 0.1, "surprised", 0.18); A.kick("sq", TPUSH + 0.3, -1.0).kick("tab", TPUSH + 0.3, -4); A.look.to(TPUSH, (0.98, -0.15), 0.14, "out")
A.face(TPUSH + 0.8, "worried", 0.3, br=0.8); A.arms(TPUSH + 0.9, L=(-196, -76), R=(196, -76), dur=0.5); A.look.to(TSR - 0.05, (0.98, -0.3), 0.14, "out"); A.kick("sq", TSR, 0.6); A.look.to(TMR - 0.05, (0.98, -0.05), 0.14, "out"); A.kick("sq", TMR, 0.6)
A.look.to(TMR + 0.8, (0.0, 0.05), 0.14, "out"); A.turn.to(TMR + 0.85, 0.0, 0.4)
# the second cut
A.cut(CUT[2], "neutral", (0.9, 0.5), 0.4, 0.0); A.kick("tab", TJ2, 2.5)
A.look.to(TSC2 + 0.05, (0.95, -0.95), 0.14, "out"); A.face(TSC2 + 0.2, "worried", 0.25, br=0.9); A.arms(TSC2 + 0.3, L=(-140, -166), R=(140, -166), dur=0.45); A.kick("sq", TSC2 + 0.74, 0.7)
A.face(TS2 + 0.1, "surprised", 0.16); A.kick("sq", TS2 + 0.1, -1.2).kick("lift", TS2 + 0.1, -6); A.look.to(TFL2 + 0.05, (0.95, -0.8), 0.14, "out"); A.look.to(TFL2 + 0.15, (0.95, 0.55), 0.4, "io")
A.kick("sq", TAMT2, 0.8); A.face(TAMT2 + 0.1, "worried", 0.25); A.arms(TAMT2 + 0.5, L=(-196, -76), R=(196, -76), dur=0.5)
A.face(TPLAN, "think", 0.3); A.look.to(TPLAN - 0.05, (0.92, 0.55), 0.14, "out"); A.look.to(THOP - 0.1, (0.98, -0.85), 0.14, "out"); A.face(THOP + 0.4, "surprised", 0.2, br=0.6)
for _i in range(3): A.look.to(TRET[_i] - 0.05, (0.98, -0.55 + 0.25 * _i), 0.12, "out"); A.kick("sq", TRET[_i] + 0.25, 0.5)
A.face(TRET[1], "aha", 0.22); A.face(TRET[2] + 0.5, "happy", 0.3)
A.look.to(TH1, (0.98, 0.5), 0.14, "out"); A.face(TH1 + 0.1, "neutral", 0.3, br=0.5); A.kick("sq", TH1 + 0.4, 0.6); A.look.to(TH2, (0.99, 0.48), 0.12, "out"); A.kick("sq", TH2 + 0.4, 0.6)
A.arms(TH1 - 0.1, R=(222, -118), dur=0.45, lead="R"); A.pdirR.to(TH1 - 0.1, 18.0, 0.01); A.gesture(TH1 + 0.2, "pointR", 1.0); A.arms(TH2 - 0.1, R=(228, -100), dur=0.4, lead="R"); A.gesture(TGF[0] - 0.45, "pointR", 0.0, 0.2); A.arms(TGF[0] - 0.3, R=(196, -76), dur=0.45, lead="R")
A.look.to(TGF[0], (0.95, -0.7), 0.14, "out"); A.look.to(TGF[0] + 0.1, (0.98, 0.45), 0.4, "io"); A.look.to(TGF[1], (0.95, -0.7), 0.14, "out"); A.look.to(TGF[1] + 0.1, (0.99, 0.45), 0.4, "io"); A.face(TGF[1] + 0.5, "think", 0.3)
A.look.to(CS("c10") + 0.1, (0.9, -0.55), 0.14, "out"); A.look.to(TBUMP, (0.9, 0.55), 0.14, "out"); A.face(TTAG + 0.15, "surprised", 0.2, br=0.6); A.kick("sq", TTAG + 0.1, 0.6); A.face(TTAG + 1.0, "think", 0.3)
A.kick("sq", TPEEK + 0.3, 0.7); A.face(TPEEK + 0.15, "aha", 0.22); A.look.to(TPEEK + 0.05, (0.9, 0.35), 0.14, "out"); A.look.to(TPEEK + 0.5, (0.9, 0.55), 0.2, "io")
# the weigh-up
A.cut(CUT[3], "neutral", (0.95, -0.9), 0.4, 0.0); A.kick("sq", T101, 0.8); A.face(T101 + 0.1, "worried", 0.25, br=0.8)
A.kick("sq", TLEFT + 0.1, 0.6).kick("tab", TLEFT + 0.1, 3); A.look.to(TLEFT, (0.9, 0.5), 0.14, "out"); A.look.to(TLESS[0] - 0.1, (0.98, -0.5), 0.14, "out")
for _i in range(3): A.look.to(TLESS[_i] + 0.12, (0.5, -0.9), 0.3, "io"); A.kick("sq", TLESS[_i] + 0.5, 0.9).kick("lift", TLESS[_i] + 0.5, -6).kick("tab", TLESS[_i] + 0.5, 4)
A.face(TLESS[0] + 0.5, "happy", 0.2); A.face(TLESS[2] + 0.5, "joy", 0.2); A.look.to(T86 - 0.08, (0.05, -0.95), 0.14, "out"); A.turn.to(T86 - 0.05, 0.0, 0.4); A.kick("sq", T86, 1.0)
A.arms(T86 + 0.2, R=(205, -212), dur=0.45, lead="R"); A.gesture(T86 + 0.55, "thumbR", 1.0); A.look.to(T86 + 0.9, (0.0, 0.02), 0.2, "io")
# the plate
A.cut(CUT[4], "happy", (-0.85, -0.05), -0.5, 0.0, (-196, -76), (160, -62)); A.look.to(TF2 - 0.4, (-0.95, -0.1), 0.14, "out"); A.face(TF2 + 0.3, "aha", 0.25); A.kick("sq", TF2 + 0.45, 0.7)
A.look.to(TLB[0], (-0.9, -0.5), 0.14, "out"); A.face(TLB[1] + 0.4, "neutral", 0.3); A.look.to(TBX[0] - 0.4, (-0.95, -0.75), 0.14, "out"); A.kick("tab", TBX[0], 2.5); A.kick("tab", TBX[1], 2.5); A.face(TBX[1] + 0.2, "happy", 0.3)
A.look.to(CE("c12") + 0.25, (0.0, 0.03), 0.14, "out"); A.turn.to(CE("c12") + 0.3, 0.0, 0.4); A.turn.to(TN2[0] - 0.45, -0.5, 0.4); A.look.to(TN2[0] - 0.4, (-0.9, 0.3), 0.14, "out"); A.face(TN2[0], "think", 0.25); A.kick("sq", TN2[0], 0.5); A.kick("sq", TN2[1], 0.5)
A.look.to(TN2[1] + 0.7, (0.0, 0.03), 0.14, "out"); A.turn.to(TN2[1] + 0.75, 0.0, 0.45); A.face(TN2[1] + 0.85, "worried", 0.3, br=0.8)
A.blinks = [0.55, TS1 + 0.8, TFORM + 1.0, T5 + 0.7, TJAR + 0.8, TLAB + 0.6, TAMT1 + 0.9, TW1 + 0.25, CUT[1] + 0.7, THEAD + 0.6, TG2 + 0.9, TFR + 0.6, T739 + 1.0, TST + 0.9, TPUSH + 1.2, TMR + 0.6,
            CUT[2] + 0.6, TSC2 + 1.0, TFL2 + 0.9, TAMT2 + 1.1, TPLAN + 0.7, TRET[2] + 0.9, TH2 + 0.8, TGF[1] + 0.9, TBUMP + 0.6, TTAG + 0.9, TPEEK + 0.9, CUT[3] + 0.5, T101 + 1.0, TLESS[2] + 0.9, T86 + 1.0,
            CUT[4] + 0.6, TF2 + 1.0, TBX[1] + 0.8, TN2[1] + 0.5, TN2[1] + 1.6]

SCENES = [s_snip, s_bench, s_bench, s_bench, s_plate]
ZOOM = [(1.0, W / 2, 560), (1.0, W / 2, 560), (1.08, 950, 470), (1.0, W / 2, 560), (1.0, W / 2, 560)]
CHIPS = [(T5, CS("c3") - 0.1, "IRS Topic 424 · 401(k) limit for 2027: $25,500 (IR-2026-136)"),
         (TAMT1, TP0, "exact: 5% × $1,232 = $61.60 · the 5% is an example rate"),
         (CS("c5"), T739 - 0.15, "IRS Topic 424: 401(k) deferrals skip income tax withholding"),
         (T739, CS("c6") - 0.1, "exact: 12% bracket × $61.60 = $7.39 a week · annual tax ÷ 52"),
         (TPUSH, CUT[2] - 0.05, "IRS Topic 424: still wages for Social Security and Medicare"),
         (TFL2 + 0.1, CS("c8") - 0.1, "BLS, Mar 2026: avg employee premium, single · exact: $170.98/mo = $39.46/wk"),
         (CS("c8"), CS("c9") - 0.1, "IRS: cafeteria-plan (sec. 125) benefits generally skip all three"),
         (CS("c9"), CS("c10") - 0.1, "2027 limits: HSA $4,500 self-only · health FSA $3,500 (IRS)"),
         (CS("c10"), CUT[3] - 0.05, "IRS: taxed when it is distributed · Roth 401(k) is taxed now instead"),
         (T101, CUT[4] - 0.05, "exact: $101.06 out − $15.14 less tax = take-home down $85.92, to $947.23"),
         (TF2, CS("c13") - 0.1, "Fig. 2, to scale · exact: 401(k) $61.60 + health insurance $39.46"),
         (CS("c13"), DUR - 0.4, "Sources: IRS Topic 424 · IRS cafeteria-plan FAQs · BLS · opened 3 Dec 2026")]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    P_(0.02, "whoosh"); P_(0.7, "tick"); P_(0.86, "tick"); P_(0.78, "step"); P_(0.98, "whoosh"); P_(TS1, "zip"); P_(TS1 + 0.09, "tick"); P_(TS1 + 0.2, "step"); P_(TS1 + 0.35, "whoosh")
    P_(TFORM, "whoosh"); P_(TFORM + 0.47, "thud"); [P_(TSIGN + 0.09 * i, "tick") for i in range(5)]; P_(T5, "thud"); P_(TJAR, "whoosh"); P_(TJAR + 0.48, "step"); P_(TFL1, "whoosh"); P_(TFL1 + 0.55, "thud"); P_(TLAB); P_(TAMT1, "thud")
    P_(TP0, "whoosh"); [P_(TLOOP0 + 0.02 + (TLOOP1 - TLOOP0) * i / 6, "tick") for i in range(6)]; [P_(TW0 + (TW1 - TW0) * i / 7, "tick") for i in range(7)]; P_(TSHRUG, "step")
    [P_(x) for x in TREEL]; P_(THEAD, "tick"); P_(TG1, "zip"); P_(TG2, "zip"); P_(TPT, "whoosh"); P_(TG1 + 0.3, "tick"); P_(TG2 + 0.3, "step"); P_(TFT, "zip"); [P_(TFT + 0.12 + 0.11 * i, "tick") for i in range(9)]; P_(TFT + TFD, "step"); P_(TFR); P_(TJB, "tick"); P_(TJB + 0.05, "step"); P_(T739, "thud"); P_(T739 + 0.55, "sparkle")
    P_(CE("c5") + 0.45, "whoosh"); P_(TST, "zip"); [P_(TST + 0.1 + 0.1 * i, "tick") for i in range(5)]; P_(TST + 0.6, "step"); P_(TMT, "zip"); [P_(TMT + 0.1 + 0.1 * i, "tick") for i in range(4)]; P_(TMT + 0.55, "step")
    P_(TPUSH - 0.25, "whoosh"); P_(TPUSH, "zip"); P_(TPUSH + 0.35, "thud"); P_(TPUSH + 0.9, "whoosh"); P_(TSR); P_(TMR)
    P_(TJ2); P_(TSC2, "whoosh"); P_(TSC2 + 0.66, "tick"); P_(TSC2 + 0.82, "tick"); P_(TSC2 + 0.74, "step"); P_(TS2, "zip"); P_(TS2 + 0.09, "tick"); P_(TS2 + 0.2, "step"); P_(TS2 + 0.14, "whoosh"); P_(TFL2, "whoosh"); P_(TFL2 + 0.5, "thud"); P_(TAMT2, "thud")
    P_(TPLAN, "tick"); P_(TPLAN + 0.1); P_(THOP, "whoosh"); P_(THOP + 0.5, "step"); [P_(x, "zip") for x in TRET]; [P_(x + 0.25) for x in TRET]
    P_(TH1, "whoosh"); P_(TH1 + 0.4, "step"); P_(TH2, "whoosh"); P_(TH2 + 0.4, "step"); [P_(x, "whoosh") for x in TGF]; [P_(x + 0.5, "tick") for x in TGF]; P_(TBUMP, "step"); P_(TTAG); P_(TTAG + 0.3, "tick"); P_(TTAG + 0.6, "tick"); P_(TPEEK, "whoosh"); P_(TPEEK + 0.55, "step")
    P_(TBRK, "zip"); P_(T101, "thud"); P_(TLEFT, "step"); P_(TLEFT + 0.15, "tick"); P_(TLEFT + 0.27, "tick"); [P_(x) for x in TLESS]; [P_(x + 0.05, "whoosh") for x in TLESS]; [P_(x + 0.5, "step") for x in TLESS]; P_(T86, "thud"); P_(T86 + 0.6, "sparkle")
    P_(TF2 - 0.5, "whoosh"); P_(TF2, "zip"); P_(TF2 + 0.48, "step"); [P_(x) for x in TLB]; P_(TBX[0] - 0.55, "whoosh"); [P_(x) for x in TBX]; P_(CE("c12") + 0.2, "whoosh"); P_(TN2[0] - 0.4, "whoosh"); [P_(x) for x in TN2]; P_(TN2[1] + 0.75, "step")
    return E_

if __name__ == "__main__": film.cli(events)
