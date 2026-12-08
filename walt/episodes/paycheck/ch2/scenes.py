"""The Anatomy of a Paycheck, chapter 2 "One year, cut four ways" (gross pay). 16:9, 60 fps, voice D @ 1.0, long-form tempo v4, Walt v1.5.
Round, estimated figures and speed 1.0 (pass before the join, 6.12.2026; made from the approved ch2.py by patch_r_ch2.py).
Own plot: the offer letter names one number for the year ($64,064 = $1,232 x 52); the year rolls out as one strip and is cut four ways
(52 / 26 / 24 / 12 pieces). Walt swallows one piece of each and swells with its size; the owner pencils "so which is more?"; it is the same
year every time. 26 is not 24: on a calendar, two months get a third paycheck. Hourly pay is built the other way (40 tiles of $30.80 make
the same strip). Back on PLATE I the whole strip is ringed as gross pay, and a dashed line marks the cut that comes before income tax.
Uses chapter 1 as a library (ch1.py + its cues.json: the strip, the pencil, the finished plate). Figures: BLS USDL-26-1604 ($1,232), opened 3.12.2026; the rest is arithmetic.
usage: python3 ch2.py test T1 T2 ... | full T | chunk I N out.mp4 | events | n | cuts"""
import json, math, os, random, subprocess, sys
import numpy as np
from episodes.paycheck.shared import ch1 as K
from waltkit.scene import *
from waltkit.marks import T, L, wob, path_of, the_pencil, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS

WEEK = 1232.00; YEAR = WEEK * 52; NS = [52, 26, 24, 12]; PAY = [round(YEAR / n, 2) for n in NS]; RATE = 30.80
assert YEAR == 64064.0 and PAY == [1232.00, 2464.00, 2669.33, 5338.67] and round(40 * RATE, 2) == WEEK
assert round(YEAR, -3) == 64000 and PAY[0] == 1232 and PAY[1] == 2464 and round(PAY[2]) == 2669 and round(PAY[3]) == 5339   # what the voice and the screen round to
AMT = ["$1,232", "$2,464", "≈ $2,669", "≈ $5,339"]                              # the first two are exact; the other two do not come out even
CUT = [0.0, CS("c4") - 0.4, CS("c9") - 0.4, CS("c10") - 0.4, CS("c12") - 0.4, DUR]   # the offer · four ways · the calendar · the hours · the plate
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
def cuts(c, x0, y0, w, h, n, k, lw=2.5):
    """n-1 dashed cut lines, swept in from the left up to the fraction k"""
    for i in range(1, n):
        if i / n <= k: x = x0 + w * i / n; c.drawLine(x, y0 - 6, x, y0 + h + 6, S(NAVY, lw, dash=(8, 6)))
def band(c, x0, y0, w, h, un=1.0):
    if un <= 0: return
    c.save(); c.clipRect(R(x0 - 10, y0 - 10, x0 + w * un + 8, y0 + h + 20)); c.drawRect(R(x0 + 6, y0 + 8, x0 + w + 6, y0 + h + 8), F(NAVY, 40)); c.drawRect(R(x0, y0, x0 + w, y0 + h), F(GREEN))
    c.drawRect(R(x0 + 9, y0 + 9, x0 + w - 9, y0 + h - 9), S(DGREEN, 2.5)); c.drawRect(R(x0, y0, x0 + w, y0 + h), S(NAVY, 5)); c.restore()

# ================================================================== 1. the offer letter, and the year as one strip
WX, WY, WS = 330, 885, 0.92
LX, LY, LW, LH = 1010, 330, 560, 400                                            # the letter
TLET = 0.0; TWALK = 1.3; LEAN1 = Track(0.0).to(2.7, 6.0, 0.45).to(3.6, 0.0, 0.45); THIN = WT("c2", "owner") - 0.2; TYEAR = WT("c1", "year") - 0.05; TSAL = WT("c2", "sixty-four") - 0.08; TSTR = CS("c3") + 0.02; TCUT1 = WT("c3", "cuts") - 0.05
SX, SY_, SW_, SH_ = 560, 700, 1290, 104
def s_offer(c, t):
    ground(c); un = E("out", (t - TSTR) / 0.65) if t >= TSTR else 0.0
    band(c, SX, SY_, SW_, SH_, un); cuts(c, SX, SY_, SW_, SH_, 52, lin(t, TCUT1, TCUT1 + 0.9))
    if un > 0: L(c, "ONE YEAR OF PAY", SX + 6, SY_ - 30, 28, NAVY, MONT, 800, "l", a=lin(t, TSTR + 0.5, TSTR + 0.8))
    dy = -900 * (1 - E("out", (t - TLET) / 0.5)); c.save(); c.translate(LX, LY + dy); c.rotate(-3 + 3 * (1 - E("out", t / 0.6)) + 2.4 * dmp(t - 0.5, 1.5, 0.2) + 2.6 * dmp(t - TSAL, 2.3, 0.25))
    c.drawRect(R(-LW / 2 + 10, -LH / 2 + 14, LW / 2 + 10, LH / 2 + 14), F(NAVY, 36)); c.drawRect(R(-LW / 2, -LH / 2, LW / 2, LH / 2), F(PAPER2)); c.drawRect(R(-LW / 2, -LH / 2, LW / 2, LH / 2), S(NAVY, 5))
    L(c, "OFFER LETTER", -LW / 2 + 40, -LH / 2 + 56, 36, NAVY, LORA, 600, "l"); c.drawLine(-LW / 2 + 40, -LH / 2 + 88, LW / 2 - 40, -LH / 2 + 88, S(NAVY, 3))
    for i in range(2):
        kl = lin(t, 0.85 + 0.4 * i, 1.35 + 0.4 * i)
        if kl > 0: c.drawLine(-LW / 2 + 40, -LH / 2 + 124 + 26 * i, -LW / 2 + 40 + (LW - 80 - 130 * i) * kl, -LH / 2 + 124 + 26 * i, S(GRID, 8))
    K.wipe(c, "Annual salary", -LW / 2 + 40, 26, 30, LORA_I, 500, lin(t, WT("c1", "number") - 0.05, WT("c1", "number") + 0.4), a=0.8); ks = stamp(t, TSAL, 0.18, 1.7)
    if ks > 0: L(c, "≈ $64K", 0, 100, 92, NAVY, ELITE, None, "c", sc=ks)
    K.wipe(c, "one number, for a whole year", -LW / 2 + 40, 166, 26, LORA_I, 500, lin(t, TYEAR, TYEAR + 0.5), a=0.75)
    c.restore()
    if THIN <= t < TSAL + 0.8:                                                   # the owner: never seen, only a finger on the number
        base = (LX + 330, -520); tip = (LX + 96, LY + 96); u = E("out", (t - THIN) / (TSAL - THIN)) * (1 - (E("in", (t - (TSAL + 0.28)) / 0.5) if t >= TSAL + 0.28 else 0.0))
        arm(c, base, mix(base, tip, u), SHADOW, 20, w=96, point=True, glove=SHADOW, hs=1.7)
    lift = 58 * math.sin(math.pi * lin(t, TSAL + 0.5, TSAL + 0.92)); wk = lin(t, TWALK, TWALK + 1.28); ph = wk * 4 * math.pi; on = 1.0 if 0 < wk < 1 else 0.0
    fl = (lift + on * 30 * max(0.0, math.sin(ph)), lift + on * 30 * max(0.0, -math.sin(ph)))
    walt15(c, WX - 190 * (1 - ease(wk)), WY, WS, A.params(t, fat=0.9, bills=2, lift=lift + on * 7 * abs(math.sin(ph)), feet_lift=fl, lean=LEAN1(t)))

# ================================================================== 2. four ways to cut the same year
W2X, W2Y, W2S = 245, 885, 0.8
RX, RW, RH = 640, 1200, 74
def RY(i): return 228 + i * 150
NAMES = ["EVERY WEEK", "EVERY 2 WEEKS", "TWICE A MONTH", "ONCE A MONTH"]
TR = [CS(f"c{4 + i}") + 0.05 for i in range(4)]; TN = [WT("c4", "fifty-two"), WT("c5", "twenty-six"), WT("c6", "twenty-four"), WT("c7", "twelve")]
TAM = [WT("c4", "twelve") - 0.05, WT("c5", "twice") - 0.05, WT("c6", "each") - 0.05, WT("c7", "big") - 0.05]; TF = [x + 0.45 for x in TAM]
FATS = [0.80, 0.98, 1.03, 1.36]
TQ = WT("c6", "sounds") - 0.1; TQX = WT("c6", "pieces") + 0.1
TP0 = CE("c7") + 0.15; TLOOP0, TLOOP1 = TP0 + 0.35, TP0 + 0.9; TW0, TW1 = TP0 + 1.05, TP0 + 1.8
TSAME = WT("c8", "same") - 0.05; THOP = [WT("c8", "size") - 0.1 + 0.16 * i for i in range(4)]
NOTE2, NOTE2_XY, NOTE2_ROT, NOTE2_SZ = "so which is more?", (1235, 818), -3.0, 100
_r = random.Random(11); _lc = (RX + RW - 172, RY(3) - 27)
LOOP2 = wob([(_lc[0] + 196 * (1 + 0.05 * u) * math.cos(math.radians(200) + u * 1.1 * 2 * math.pi), _lc[1] + 40 * (1 + 0.05 * u) * math.sin(math.radians(200) + u * 1.1 * 2 * math.pi)) for u in [i / 63 for i in range(64)]], 1.5, _r, 9)
LOOP2B = wob([(x + 1.5, y - 1.2) for x, y in LOOP2], 1.0, _r, 9)
def note2_tip(fr):
    w = T(NOTE2, NOTE2_SZ, PENCIL, CAVEAT, 700).width(); r = math.radians(NOTE2_ROT); lx, ly = -w / 2 + w * fr, 14 + 9 * math.sin(fr * 46)
    return (NOTE2_XY[0] + lx * math.cos(r) - ly * math.sin(r), NOTE2_XY[1] + lx * math.sin(r) + ly * math.cos(r))
def pencil2(t):
    off = (2120.0, 1210.0)
    if t < TLOOP0: return mix(off, LOOP2[0], E("out", (t - TP0) / (TLOOP0 - TP0)))
    if t < TLOOP1: return LOOP2[min(len(LOOP2) - 1, int(len(LOOP2) * lin(t, TLOOP0, TLOOP1)))]
    if t < TW0: return mix(LOOP2[-1], note2_tip(0.0), E("io", (t - TLOOP1) / (TW0 - TLOOP1)))
    if t < TW1: return note2_tip(lin(t, TW0, TW1))
    return mix(note2_tip(1.0), (note2_tip(1.0)[0] + 70, note2_tip(1.0)[1] + 46), E("out", (t - TW1) / 0.4))
FAT2 = Track(0.72)
for _i in range(4): FAT2.to(TF[_i] + 0.42, FATS[_i], 0.5, "back")
def s_rows(c, t):
    ground(c)
    for i in range(4):
        y = RY(i); un = E("out", (t - TR[i]) / 0.55) if t >= TR[i] else 0.0
        if un <= 0: continue
        band(c, RX, y, RW, RH, un); cuts(c, RX, y, RW, RH, NS[i], lin(t, TN[i], TN[i] + 0.5)); pw = RW / NS[i]
        hop = -16 * dmp(t - THOP[i], 2.6, 0.3); c.drawRect(R(RX, y + hop, RX + pw, y + RH + hop), F(CORAL, 60 * lin(t, TAM[i], TAM[i] + 0.2))); c.drawRect(R(RX, y + hop, RX + pw, y + RH + hop), S(CORAL, 5, 255 * lin(t, TAM[i], TAM[i] + 0.2)))
        K.wipe(c, NAMES[i], RX + 2, y - 27, 30, MONT, 800, lin(t, TR[i] + 0.15, TR[i] + 0.55)); kc = pop(t, TN[i] + 0.1, 0.2); ka = pop(t, TAM[i], 0.2); amt = AMT[i]
        wa = T(amt, 34, NAVY, ELITE).width()
        if ka > 0: L(c, amt, RX + RW - wa / 2, y - 27, 34, NAVY, ELITE, None, "c", sc=ka)
        if kc > 0: L(c, f"{NS[i]} ×", RX + RW - wa - 44, y - 27, 34, NAVY, ELITE, None, "c", sc=kc)
        u = E("io", (t - TF[i]) / 0.5) if t >= TF[i] else 0.0                     # one piece of each goes into Walt
        if 0 < u < 1:
            sx, sy = RX + pw / 2, y + RH / 2; ex, ey = W2X, W2Y - W2S * (LEG1 + 380) - 6; gx, gy = sx + (ex - sx) * u, sy + (ey - sy) * u - 150 * 4 * u * (1 - u)
            c.save(); c.translate(gx, gy); c.rotate(-160 * u); c.drawRect(R(-pw / 2, -RH / 2, pw / 2, RH / 2), F(GREEN)); c.drawRect(R(-pw / 2, -RH / 2, pw / 2, RH / 2), S(NAVY, 5)); c.restore()
    if TQ <= t < TQX + 0.4:                                                     # a coral copy of the 26 cuts drops onto the third strip
        u = E("io", (t - TQ) / 0.55); a_ = 1 - lin(t, TQX, TQX + 0.4); yq = RY(1) + (RY(2) - RY(1)) * u; xq = 22 * dmp(t - (TQ + 0.8), 3.0, 0.22) - 22 * dmp(t - (TQ + 1.45), 3.0, 0.22)
        c.drawRect(R(RX + xq, yq, RX + RW + xq, yq + RH), F(CORAL, 120 * a_))
        for i in range(1, 26): c.drawLine(RX + xq + RW * i / 26, yq - 8, RX + xq + RW * i / 26, yq + RH + 8, S(CORAL, 5, 255 * a_))
    ks = stamp(t, TSAME, 0.18)
    if ks > 0: plate(c, "THE SAME ≈ $64K A YEAR", RX + 300, 128, 42, GOLD, NAVY, ks, -1.5)
    nb = sum(1 for x in TF if t >= x + 0.45)
    f = FAT2(t); idle = 3 * math.sin(2 * math.pi * 0.42 * t + 1.0); ax = 150 * max(f, 1.0) + 46                # a fat Walt holds his arms wider
    walt15(c, W2X, W2Y, W2S, A.params(t, fat=f, bills=[0, 1, 2, 2, 4][nb], armL=(-ax, -76 + idle), armR=(ax, -76 - idle)))
    if t >= TLOOP0: K.pencil_part(c, LOOP2, LOOP2B, lin(t, TLOOP0, TLOOP1))
    if t >= TW0:
        im = T(NOTE2, NOTE2_SZ, PENCIL, CAVEAT, 700); w, h = im.width(), im.height(); fr = lin(t, TW0, TW1)
        c.save(); c.translate(*NOTE2_XY); c.rotate(NOTE2_ROT); c.clipRect(R(-w / 2, -h, -w / 2 + w * fr, h)); pp = skia.Paint(AntiAlias=True); pp.setAlphaf(0.92)
        c.drawImage(im, -w / 2, -h / 2, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), pp); c.restore()
    if t >= TP0: the_pencil(c, pencil2(t), 34, 640)

# ================================================================== 3. 26 is not 24: the calendar
MX, MW_, MY, MH = 520, 110, 380, 230; MONTHS = "JFMAMJJASOND"; THIRD = [4, 9]
T26 = WT("c9", "twenty-six") - 0.05; T24 = WT("c9", "twenty-four") - 0.05; TPD = WT("c9", "paid") - 0.05; T3 = [WT("c9", "third") - 0.1, WT("c9", "third") + 0.28]; TEQ = WT("c9", "paycheck") + 0.25
def s_cal(c, t):
    ground(c)
    plate(c, "EVERY 2 WEEKS = 26", 860, 232, 44, NAVY, CREAM, pop(t, T26), -2); plate(c, "TWICE A MONTH = 24", 1500, 232, 44, WHITE, NAVY, pop(t, T24), 2)
    for m in range(12):
        x = MX + m * MW_; km = pop(t, CUT[2] + 0.1 + 0.04 * m, 0.2)
        if km <= 0: continue
        c.save(); c.translate(x + MW_ / 2 - 3, MY + MH / 2); c.scale(km, km); c.drawRRect(RR(-MW_ / 2 + 4, -MH / 2, MW_ / 2 - 4, MH / 2, 10), F(PAPER2)); c.drawRRect(RR(-MW_ / 2 + 4, -MH / 2, MW_ / 2 - 4, MH / 2, 10), S(NAVY, 4))
        c.drawRect(R(-MW_ / 2 + 4, -MH / 2 + 44, MW_ / 2 - 4, -MH / 2 + 48), F(NAVY)); label(c, MONTHS[m], 0, -MH / 2 + 23, 28, NAVY, 800); c.restore()
        for j in range(2):
            kd = pop(t, TPD + (m * 2 + j) * 0.035, 0.18)
            if kd > 0: bill(c, x + MW_ / 2 - 3, MY + 86 + 50 * j, 0, 0.56 * kd)
        if m in THIRD:
            kd = pop(t, T3[THIRD.index(m)], 0.22) * (1 + 0.25 * dmp(t - T3[THIRD.index(m)], 3.0, 0.3))
            if kd > 0: bill(c, x + MW_ / 2 - 3, MY + 186, 0, 0.56 * kd, band=CORAL)
    ke = pop(t, TEQ, 0.2)
    if ke > 0: L(c, "12 months × 2 = 24      + 2 = 26", MX + 660, MY + MH + 70, 44, NAVY, ELITE, None, "c", sc=ke)
    L(c, "Which two months depends on the calendar.", MX + 660, MY + MH + 130, 26, NAVY, LORA_I, 500, "c", a=0.75 * lin(t, TEQ + 0.4, TEQ + 0.8))
    lift = sum(64 * math.sin(math.pi * lin(t, x + 0.05, x + 0.45)) for x in T3)
    walt15(c, W2X, W2Y, W2S, A.params(t, fat=0.98 + 0.06 * sum(dmp(t - x, 2.4, 0.25) for x in T3), bills=2, lift=lift, feet_lift=(lift, lift)))

# ================================================================== 4. hourly: 40 tiles make the same strip
GX, GY_, TW_, TH_, TG = 700, 266, 152, 52, 8; DAYS = ["MON", "TUE", "WED", "THU", "FRI"]
TRATE = WT("c10", "rate") - 0.05; THRS = WT("c10", "hours") - 0.1; T40 = WT("c11", "forty") - 0.05; T308 = WT("c11", "thirty") - 0.05; TMERGE = WT("c11", "same") - 0.15; T1232 = WT("c11", "twelve") - 0.05
SB = (GX, 520, 5 * (TW_ + TG) - TG, 150)                                         # the strip they turn into
def s_hours(c, t):
    ground(c); mg = E("io", (t - TMERGE) / 0.6) if t >= TMERGE else 0.0
    cy0, cy1 = GY_ - 66, GY_ + 8 * (TH_ + TG) + 20; dyc = -900 * (1 - E("out", (t - CUT[3]) / 0.5)); c.save(); c.translate(0, dyc); c.rotate(1.2 * dmp(t - CUT[3] - 0.5, 1.6, 0.22))
    c.drawRect(R(GX - 34 + 10, cy0 + 14, GX + SB[2] + 34 + 10, cy1 + 14), F(NAVY, 36)); c.drawRect(R(GX - 34, cy0, GX + SB[2] + 34, cy1), F(PAPER2)); c.drawRect(R(GX - 34, cy0, GX + SB[2] + 34, cy1), S(NAVY, 5)); c.restore()
    for d in range(5):
        L(c, DAYS[d], GX + d * (TW_ + TG) + TW_ / 2, GY_ - 28, 26, NAVY, MONT, 800, a=lin(t, THRS + d * 0.12, THRS + d * 0.12 + 0.2) * (1 - mg))
        for h in range(8):
            first = d == 0 and h == 0; t0 = TRATE if first else THRS + d * 0.12 + h * 0.03; k = pop(t, t0, 0.18)
            if k <= 0: continue
            x0, y0 = GX + d * (TW_ + TG), GY_ + h * (TH_ + TG); x1, y1 = SB[0] + d * SB[2] / 5, SB[1]; w1, h1 = SB[2] / 5, SB[3]
            x, y, w, hh = x0 + (x1 - x0) * mg, y0 + (y1 - y0) * mg, TW_ + (w1 - TW_) * mg, TH_ + (h1 - TH_) * mg
            c.save(); c.translate(x + w / 2, y + hh / 2); c.scale(k, k); c.drawRect(R(-w / 2, -hh / 2, w / 2, hh / 2), F(GREEN)); c.drawRect(R(-w / 2, -hh / 2, w / 2, hh / 2), S(NAVY if not first or mg > 0 else CORAL, 4 if not first else 5, 255 * (1 - mg)))
            if first and mg <= 0: L(c, "1 hour", 0, -1, 24, NAVY, MONT, 800)
            c.restore()
    if mg >= 1: K.strip(c, SB[0], SB[1], SB[2], SB[3], 0.0, 1.0)
    elif mg > 0: c.drawRect(R(SB[0], SB[1], SB[0] + SB[2], SB[1] + SB[3]), S(NAVY, 6, 255 * mg))
    plate(c, "40 HOURS", GX + 190, 150, 46, NAVY, CREAM, pop(t, T40), -2); plate(c, "× $30.80", GX + 540, 150, 46, TEAL, CREAM, pop(t, T308), 2)
    plate(c, "$1,232", SB[0] + SB[2] / 2, SB[1] + SB[3] + 96, 84, NAVY, CREAM, stamp(t, T1232, 0.18), -2)
    walt15(c, 330, 885, 0.92, A.params(t, fat=0.9, bills=2))

# ================================================================== 5. back on PLATE I: gross pay is the whole strip
TRING = WT("c12", "whole") - 0.1; TGL = WT("c12", "gross") - 0.05; TFIRST = WT("c13", "first") - 0.05; TTAG = WT("c13", "before") - 0.05
PT = K.TEND + 1.6                                                              # the plate as chapter 1 left it
TIP2 = Track(K.REST, "pt")
TIP2.to(TRING - 0.45, K.P2S(K.SX0 + K.SW + 3 * K.SGAP + 22, K.SY + K.SH + 20), 0.45, "io", 0.08).to(CE("c12") - 0.35, K.REST, 0.45, "io", 0.08).to(TFIRST - 0.4, K.P2S(K.SX0 + 640, K.SY + K.SH + 26), 0.45, "io", 0.08)
def stick2(t):
    tx, ty = TIP2(t); tb = ((tx - K.WBX) / K.WBS, (ty - K.WBY) / K.WBS + LEG1); sh = (-127.0, -190.0); dx, dy = tb[0] - sh[0], tb[1] - sh[1]; n = math.hypot(dx, dy) + 1e-6; wr = (sh[0] + dx / n * 178, sh[1] + dy / n * 178)
    def fn(c, w_): c.drawLine(w_[0], w_[1], tb[0], tb[1], S(NAVY, 16)); c.drawLine(w_[0], w_[1], tb[0], tb[1], S("#8A6A3E", 8)); c.drawCircle(tb[0], tb[1], 10, F(CORAL)); c.drawCircle(tb[0], tb[1], 10, S(NAVY, 4))
    return wr, fn
def s_plate(c, t):
    ground(c); K.plate_sheet(c, PT)
    c.save(); c.translate(K.PCX, K.PCY); c.rotate(K.PROT); c.translate(-K.PCX, -K.PCY)
    x0, x1, y0, y1 = K.SX0 - 16, K.SX0 + K.SW + 3 * K.SGAP + 16, K.SY - 31, K.SY + K.SH + 14; kr = E("io", (t - TRING) / 0.7) if t >= TRING else 0.0
    if kr > 0: K.leader(c, [(x1, y1), (x0, y1), (x0, y0), (x1, y0), (x1, y1)], kr) if False else None
    if kr > 0:
        pts = [(x1, y1), (x0, y1), (x0, y0), (x1, y0), (x1, y1)]; tot = 2 * (x1 - x0) + 2 * (y1 - y0); left = tot * kr; p = skia.Path(); p.moveTo(*pts[0])
        for a, b in zip(pts, pts[1:]):
            d = math.hypot(b[0] - a[0], b[1] - a[1])
            if d <= left: p.lineTo(*b); left -= d
            else: u = left / d; p.lineTo(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); break
        c.drawPath(p, S(CORAL, 7))
    K.wipe(c, "Gross pay", K.SX0, K.SY - 76, 40, LORA, 600, lin(t, TGL, TGL + 0.4), col=CORAL); kg = pop(t, TGL + 0.45, 0.2)
    if kg > 0: L(c, "$1,232", K.SX0 + 270, K.SY - 74, 40, NAVY, ELITE, None, "c", sc=kg)
    kc = lin(t, TFIRST, TFIRST + 0.35); xc = K.SX0 + 620
    if kc > 0: c.drawLine(xc, K.SY - 14, xc, K.SY - 14 + (K.SH + 28) * kc, S(CORAL, 6, dash=(13, 9)))
    if kc >= 1: L(c, "Fig. 2", xc + 14, K.SY + 36, 27, NAVY, LORA_I, 600, "l", a=lin(t, TFIRST + 0.35, TFIRST + 0.6))
    K.wipe(c, "Fig. 2:", K.SX0, K.SY + K.SH + 196, 24, LORA_I, 600, lin(t, TTAG, TTAG + 0.25), col=CORAL); K.wipe(c, "what leaves", K.SX0, K.SY + K.SH + 224, 23, LORA_I, 600, lin(t, TTAG + 0.2, TTAG + 0.5), col=CORAL); K.wipe(c, "before income tax", K.SX0, K.SY + K.SH + 252, 23, LORA_I, 600, lin(t, TTAG + 0.45, TTAG + 0.8), col=CORAL)
    c.restore(); wr, fn = stick2(t)
    walt15(c, K.WBX, K.WBY, K.WBS, A.params(t, fat=0.9, bills=3, armL=wr, held=(-1, fn), facing=-1))

# ================================================================== Walt's acting
A = Actor("happy", (0.6, -0.9))
A.cut(0.0, "happy", (0.6, -0.9), 0.35, 0.3); A.kick("sq", 0.47, 0.8); A.look.to(0.55, (0.85, -0.5), 0.2, "io"); A.face(TYEAR, "aha", 0.25)
A.look.to(THIN + 0.05, (0.9, -0.95), 0.14, "out"); A.face(THIN + 0.1, "surprised", 0.2); A.face(TSAL + 0.1, "joy", 0.2); A.kick("sq", TSAL + 0.92, 1.4).kick("lift", TSAL + 0.92, -7); A.arms(TSAL + 0.2, R=(205, -212), dur=0.45, lead="R"); A.gesture(TSAL + 0.55, "thumbR", 1.0)
A.gesture(CE("c2") + 0.4, "thumbR", 0.0, 0.2); A.arms(CE("c2") + 0.5, R=(196, -76), dur=0.45, lead="R"); A.face(CE("c2") + 0.5, "happy", 0.25)
A.look.to(TSTR, (0.7, 0.35), 0.14, "out"); A.face(TSTR + 0.2, "neutral", 0.25, br=0.5); A.look.to(TSTR + 0.3, (0.95, 0.3), 0.5, "io"); A.face(TCUT1 + 0.1, "worried", 0.3); A.look.to(TCUT1, (0.6, 0.35), 0.14, "out"); A.look.to(TCUT1 + 0.2, (0.95, 0.3), 0.8, "io")
A.arms(TCUT1 + 0.3, L=(-140, -166), R=(140, -166), dur=0.5)
A.cut(CUT[1], "neutral", (0.8, -0.6), 0.4, 0.0)
for _i in range(4):
    A.look.to(TR[_i], (0.85, -0.75 + 0.42 * _i), 0.14, "out"); A.face(TR[_i] + 0.1, "neutral", 0.25, br=0.4); A.look.to(TF[_i] + 0.1, (0.3, -0.9), 0.3, "io")
    A.face(TF[_i] + 0.4, ["happy", "happy", "aha", "surprised"][_i], 0.2); A.kick("sq", TF[_i] + 0.45, 0.8 + 0.4 * _i).kick("lift", TF[_i] + 0.45, -6).kick("tab", TF[_i] + 0.45, 5)
A.face(TF[3] + 1.0, "joy", 0.3); A.look.to(TP0 + 0.2, (0.95, 0.1), 0.14, "out"); A.face(TLOOP0 + 0.1, "think", 0.3); A.look.to(TW0 + 0.05, (0.9, 0.5), 0.16, "out")
A.look.to(TSAME, (0.75, -0.9), 0.14, "out"); A.face(TSAME + 0.15, "aha", 0.22); A.kick("sq", TSAME, 0.8); A.look.to(THOP[0] - 0.1, (0.85, -0.3), 0.3, "io"); A.face(THOP[3] + 0.3, "happy", 0.3)
A.cut(CUT[2], "neutral", (0.85, -0.35), 0.4, 0.3); A.face(T26, "happy", 0.25); A.look.to(T24, (0.95, -0.6), 0.14, "out"); A.face(T24 + 0.1, "think", 0.25); A.look.to(TPD, (0.6, -0.1), 0.14, "out"); A.look.to(TPD + 0.15, (0.95, -0.1), 0.8, "io")
A.look.to(T3[0] - 0.15, (0.8, 0.05), 0.14, "out"); A.face(T3[0], "joy", 0.2); A.look.to(T3[1] - 0.1, (0.95, 0.05), 0.14, "out"); A.kick("sq", T3[0] + 0.45, 1.0).kick("sq", T3[1] + 0.45, 1.0); A.face(TEQ + 0.2, "happy", 0.3); A.look.to(TEQ, (0.8, 0.45), 0.14, "out")
A.cut(CUT[3], "neutral", (0.8, -0.3), 0.4, 0.0); A.face(TRATE + 0.1, "happy", 0.25, br=0.5); A.look.to(TRATE, (0.75, -0.75), 0.14, "out"); A.look.to(THRS + 0.1, (0.9, -0.3), 0.6, "io"); A.face(THRS + 0.5, "aha", 0.25)
A.look.to(T40, (0.8, -0.95), 0.14, "out"); A.look.to(T308, (0.95, -0.95), 0.14, "out"); A.look.to(TMERGE, (0.9, -0.2), 0.14, "out"); A.face(TMERGE + 0.3, "surprised", 0.2); A.kick("sq", TMERGE + 0.55, 0.7)
A.face(T1232 + 0.1, "joy", 0.22); A.kick("sq", T1232, 1.0).kick("lift", T1232, -6); A.arms(T1232 + 0.15, L=(-205, -212), dur=0.45); A.gesture(T1232 + 0.5, "thumbL", 1.0); A.look.to(T1232, (0.9, 0.15), 0.14, "out")
A.cut(CUT[4], "happy", (-0.85, -0.05), -0.5, 0.0, (-196, -76), (160, -62)); A.look.to(TRING, (-0.9, -0.2), 0.14, "out"); A.face(TGL + 0.4, "aha", 0.25); A.kick("sq", TGL + 0.45, 0.6)
A.face(CE("c12") + 0.4, "neutral", 0.3); A.look.to(TFIRST - 0.3, (-0.95, 0.1), 0.14, "out"); A.face(TFIRST + 0.2, "worried", 0.25, br=0.7); A.kick("sq", TFIRST + 0.3, -0.7)
A.look.to(TTAG + 0.9, (0.0, 0.03), 0.14, "out"); A.turn.to(TTAG + 0.95, 0.0, 0.45); A.face(TTAG + 1.0, "think", 0.3)
A.blinks = [0.9, TSAL + 1.0, TSTR + 1.2, TCUT1 + 1.3] + [x + 0.9 for x in TF] + [TW1 + 0.2, TSAME + 0.9, THOP[3] + 0.8, CUT[2] + 0.6, TPD + 1.0, T3[1] + 0.9, min(TEQ + 0.9, CUT[3] - 0.25), CUT[3] + 0.5, THRS + 1.1, T308 + 0.7, T1232 + 0.9, CUT[4] + 0.6, TGL + 1.2, TFIRST + 0.9, TTAG + 1.6]

SCENES = [s_offer, s_rows, s_cal, s_hours, s_plate]
CHIPS = [(TSAL, CS("c3") - 0.1, "exact: $1,232 a week × 52 = $64,064 · BLS median, full-time, Q3 2026"),
         (TAM[0], CS("c5") - 0.1, "exact: $64,064 ÷ 52 = $1,232.00"), (TAM[1], CS("c6") - 0.1, "exact: $64,064 ÷ 26 = $2,464.00"), (TAM[2], CS("c7") - 0.1, "exact: $64,064 ÷ 24 = $2,669.33"), (TAM[3], TP0, "exact: $64,064 ÷ 12 = $5,338.67"),
         (TSAME, CUT[2] - 0.05, "exact: $64,064 a year, however it is cut"),
         (TPD, CUT[3] - 0.05, "26 paydays − 24 = 2 extra · a year with 27 paydays has three"),
         (T40, CUT[4] - 0.05, "exact: 40 × $30.80 = $1,232.00 · overtime not shown"),
         (TGL, CS("c13") - 0.1, "Fig. 1 again: $1,232 a week, before any cut"), (TTAG, DUR - 0.4, "Next: pre-tax deductions (retirement plan, health insurance)")]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
film.scenes(CUT, SCENES); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    P_(0.02, "whoosh"); P_(0.47, "thud"); P_(TYEAR, "tick"); P_(THIN, "whoosh"); P_(0.9, "tick"); [P_(TWALK + 0.16 + 0.32 * i, "step") for i in range(4)]; P_(2.7, "whoosh"); P_(TSAL, "thud"); P_(TSAL + 0.5, "whoosh"); P_(TSAL + 0.92, "thud"); P_(TSAL + 0.6, "sparkle"); P_(TSTR, "zip"); [P_(TCUT1 + 0.15 * i, "tick") for i in range(7)]; P_(TCUT1 + 0.35, "step")
    for i in range(4): P_(TR[i], "zip"); [P_(TN[i] + 0.1 * j, "tick") for j in range(5)]; P_(TN[i] + 0.1); P_(TAM[i]); P_(TF[i], "whoosh"); P_(TF[i] + 0.47, "thud")
    P_(TQ, "whoosh"); P_(TQ + 0.55, "step"); P_(TQ + 0.8, "tick"); P_(TQ + 1.45, "tick"); P_(TQX, "tick"); P_(TP0, "whoosh"); [P_(TLOOP0 + 0.02 + (TLOOP1 - TLOOP0) * i / 6, "tick") for i in range(6)]; [P_(TW0 + (TW1 - TW0) * i / 9, "tick") for i in range(9)]; P_(TSAME, "thud"); [P_(x, "step") for x in THOP]
    [P_(CUT[2] + 0.1 + 0.08 * m, "tick") for m in range(6)]; P_(T26); P_(T24); [P_(TPD + 0.105 * i, "tick") for i in range(8)]; [P_(x) for x in T3]; [P_(x + 0.45, "thud") for x in T3]; P_(T3[1] + 0.1, "sparkle"); P_(TEQ)
    P_(CUT[3] + 0.47, "thud"); P_(TRATE); [P_(THRS + 0.12 * d, "tick") for d in range(5)]; [P_(THRS + 0.06 + 0.12 * d, "tick") for d in range(5)]; P_(T40); P_(T308); P_(TMERGE, "whoosh"); P_(TMERGE + 0.58, "step"); P_(T1232, "thud"); P_(T1232 + 0.55, "sparkle")
    P_(TRING - 0.45, "whoosh"); P_(TRING, "zip"); P_(TGL, "tick"); P_(TGL + 0.45); P_(TFIRST - 0.4, "whoosh"); P_(TFIRST, "zip"); P_(TTAG, "tick"); P_(TTAG + 0.95, "step")
    return E_

if __name__ == "__main__": film.cli(events)
