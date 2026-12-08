"""The Anatomy of a Paycheck, chapter 8 "April" (the tax return; the plate with the final numbers; RECEIPT No. 1). 16:9, 60 fps, voice D @ 1.0, long-form tempo v4, Walt v1.5.
Own plot: the W-2 drags Walt into April and feeds itself to a cash register marked TAX RETURN. The register lays the real year out as 52 week tiles
under the tax stairs of chapter 5 and rings it up against what payroll already took, one chip per paycheck: 52 weeks all alike, and the guess was
almost perfect (the drawer opens empty). Take one month of pay away: the other 48 paychecks were taxed as if all 52 were coming, so about $170
comes back out of the drawer and into Walt, his own bills (the owner pencils "that was MINE?!"). Or add a weekend job: its payroll guesses too, as
if it were the only job, and takes no income tax; on the return both jobs climb the same stairs and about $940 is still owed (the owner's own hand
takes it out of Walt, for the first time in the video). A refund or a bill, the tax is what the stairs say; and the guess can be changed with a new
W-4. Back on PLATE I: Fig. 3, the whole paycheck with every cut from the video ($1,232 in, about $947 to the bank; the simple version's $1,033
was before the 401(k) and health insurance; of the $285 that never arrive, $101 still work for the owner and $184 are taxes). Nobody stole it:
every line has a name, and the owner pencils "found it." (his question in chapter 1 was "where's the rest?"). Then RECEIPT No. 1 prints.
Uses chapter 1 as a library (ch1.py + its cues.json: wipe, pencil strokes, leader lines, the plate's frame and geometry).
Figures opened 6.12.2026: IRS IR-2026-133 (5 Nov 2026: 2027 single standard deduction $16,600; 10% to $12,800 of taxable income, 12% to $52,025) ·
IRS, FAQs on the 2020 Form W-4 (14 Sep 2026: with Step 1 only, withholding uses the filing status's standard deduction and tax rates; only one
standard deduction can be claimed on each tax return, regardless of the number of jobs) · IRS, Tax withholding (20 Jul 2026: pay-as-you-go; too
little can lead to a tax bill or penalty, too much comes back as a refund; changed with a new Form W-4) · IRS Topic 306 (24 Sep 2026: generally
no underpayment penalty when less than $1,000 is owed) · IRS Topic 753 (24 Sep 2026: an employer puts a revised W-4 into effect within 30 days) ·
IRS Topic 301 (5 Jun 2026: returns are generally due April 15) · IRS filing season statistics, week ending 16 Oct 2026 (average refund $3,366).
$1,232, $61.60, $39.46, $73.94, $17.29, $92.48 and Texas $0 from chapters 1-7. The example's arithmetic is in calc8.py (asserts).
usage: python3 ch8.py test T1 T2 ... | full T | chunk I N out.mp4 | events | n | cuts"""
import json, math, os, random, subprocess, sys
import numpy as np
from episodes.paycheck.shared import ch1 as K
from waltkit.scene import *
from waltkit.marks import T, L, wob, path_of, pin, the_pencil, zig, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I
from episodes.paycheck.ch8.calc8 import *
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS

PALE, PLUM, PLUM_L, SKYB, CORAL_L, GLASS = "#CFEFD4", "#8F6AA8", "#CFBFE0", "#5F8FBF", "#E7A493", "#EAF6F4"
CUT = [0.0, CS("c6") - 0.4, CS("c9") - 0.4, CS("c14") - 0.4, CS("c19") - 0.4, DUR]      # the register · a month off · the weekend job · the plate · the receipt
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
def flight(a, b, u, arc=150): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - arc * 4 * u * (1 - u))
def SC(wx, wy, ws, bx, by): return (wx + bx * ws, wy + (by - LEG1) * ws)                 # Walt's body point on the scene
def fmt10(v): return f"≈ ${int(round(v, -1)):,}"
def cnt(t, a, b, v0, v1): return v0 if t < a else v0 + (v1 - v0) * E("out", (t - a) / max(0.2, b - a))
def check(c, x, y, s, k, col=WHITE, w=6):
    if k <= 0: return
    a, b, d = (x - 0.5 * s, y), (x - 0.15 * s, y + 0.35 * s), (x + 0.55 * s, y - 0.4 * s); p = skia.Path(); p.moveTo(*a)
    if k < 0.4: p.lineTo(*mix(a, b, k / 0.4))
    else: p.lineTo(*b); p.lineTo(*mix(b, d, (k - 0.4) / 0.6))
    c.drawPath(p, S(col, w))

# ================================================================== the set of scenes 1-3: the year, the stairs, the register
CX0, CW, BASE, TILE_H, PCT = 100.0, 770.0, 640.0, 56.0, 10.0                             # the year, to scale: 770 px = the pay income tax counts ($58,808.88)
TITY, CHIPY, CHIPH, CLABY = 440.0, BASE + TILE_H + 10, 24.0, BASE + TILE_H + 68
PXD = CW / W2_1; TWK = CW / 52
def XD(d): return CX0 + d * PXD
XS, X10 = XD(STD), XD(STD + B10)
RX0, RX1, RCX = 1280.0, 1880.0, 1580.0; SLOT = (RX0 + 42.0, 580.0); DRW_Y = 700.0; ROWYS = (266.0, 348.0, 430.0)
WAX, WAY, WAS = 1110.0, 885.0, 0.72
REST_L, REST_R = (-196, -76), (196, -76); HIP_L, HIP_R = (-150, -118), (150, -118)
def chart(c, t, dash=52.0, solid=52.0, steps=(1.0, 1.0, 1.0), wend=W2_1, chips=52.0, chip_k=1.0, gone=None, ghost=0.0, job2=0.0, wave=None, cwave=None, swave=None, glow=0.0, w2=None, note=None, title=1.0, hi=None):
    xe = XD(wend); k0, k1, k2 = steps; sb = [1 + 0.05 * dmp(t - swave - 0.08 * j, 3.0, 0.3) if swave is not None else 1.0 for j in range(3)]
    L(c, "THE YEAR INCOME TAX COUNTS", CX0, TITY, 24, NAVY, MONT, 900, "l", a=title)
    if w2: plate(c, w2[0], 650, TITY - 2, 22, w2[2] if len(w2) > 2 else GOLD, NAVY if len(w2) < 4 else w2[3], w2[1], -2, pad=11)
    if note and note[1] > 0: L(c, note[0], CX0, TITY + 46, 26, NAVY, LORA_I, 600, "l", a=note[1])
    if glow > 0: c.drawRRect(RR(CX0 - 12, BASE - PCT * 12 - 14, xe + 12, BASE + 6, 10), S(GOLD, 8, 255 * glow))
    # the stairs: width = dollars, height = rate
    if k0 > 0:
        r = R(CX0, BASE - 8 * k0 * sb[0], XS, BASE); c.drawRect(r, F(PALE)); c.drawRect(r, S(NAVY, 3)); L(c, "0%", (CX0 + XS) / 2, BASE - 36, 30, NAVY, MONT, 900, a=k0); L(c, "first ≈ $17K", (CX0 + XS) / 2, BASE - 72, 25, NAVY, LORA_I, 600, a=k0)
    if k1 > 0:
        r = R(XS, BASE - PCT * 10 * k1 * sb[1], X10, BASE); c.drawRect(r, F(CORAL_L)); c.drawRect(r, S(NAVY, 4)); L(c, "10%", (XS + X10) / 2, BASE - PCT * 5, 30, WHITE, MONT, 900, a=lin(k1, 0.6, 1.0)); L(c, "next ≈ $13K", (XS + X10) / 2, BASE - PCT * 10 - 24, 25, NAVY, LORA_I, 600, a=lin(k1, 0.6, 1.0))
    if k2 > 0:
        r = R(X10, BASE - PCT * 12 * k2 * sb[2], xe, BASE); c.drawRect(r, F(CORAL)); c.drawRect(r, S(NAVY, 4)); xm = (X10 + min(xe, XD(W2_1))) / 2
        L(c, "12%", xm, BASE - PCT * 6, 30, WHITE, MONT, 900, a=lin(k2, 0.6, 1.0)); L(c, "the rest", xm, BASE - PCT * 12 - 24, 25, NAVY, LORA_I, 600, a=lin(k2, 0.6, 1.0))
        if wend > W2_1 + 1:                                                          # the weekend job's dollars on the top step
            c.save(); c.clipRect(R(XD(W2_1), BASE - PCT * 12 + 2, xe - 2, BASE - 2))
            for q in np.arange(XD(W2_1) - 130, xe + 10, 14): c.drawLine(q, BASE, q + 120, BASE - 120, S(PLUM, 5))
            c.restore(); c.drawLine(XD(W2_1), BASE - PCT * 12, XD(W2_1), BASE, S(NAVY, 3))
    if ghost > 0:                                                                    # the part of the year payroll assumed and that never happened
        c.drawRect(R(XD(W_1), BASE - PCT * 12, XD(W2_1), BASE), F(CORAL, 26 * ghost)); c.drawRect(R(XD(W_1) + 2, BASE - PCT * 12, XD(W2_1), BASE), S(CORAL, 3.5, 255 * ghost, dash=(8, 6)))
        for i in range(WK1, 52): c.drawRect(R(CX0 + i * TWK + 1, BASE, CX0 + (i + 1) * TWK - 1, BASE + TILE_H), S(CORAL, 2.5, 255 * ghost, dash=(4, 3)))
    # 52 weeks, and what payroll took out of each one
    for i in range(52):
        x0 = CX0 + i * TWK; a = 1.0; dy = 0.0; kind = "solid" if i < int(solid) else ("dash" if i < dash else None); out_ = False
        if gone:
            i0, n, mark, out, close = gone
            if i0 <= i < i0 + n:
                out_ = mark > 0.3
                if out >= 1: continue
                dy = 150 * out; a = 1 - out; kind = "gone" if mark > 0.5 else kind
            elif i >= i0 + n: x0 -= n * TWK * close
        if wave is not None: dy -= 12 * dmp(t - wave - 0.014 * i, 3.0, 0.3)
        if kind is None: continue
        hit = hi is not None and int(hi) == i
        if hit: dy -= 16
        r = R(x0 + 1, BASE + dy, x0 + TWK - 1, BASE + TILE_H + dy)
        if kind == "solid": c.drawRect(r, F(GOLD if hit else GREEN, 255 * a)); c.drawRect(r, S(NAVY, 2, 255 * a))
        elif kind == "dash": c.drawRect(r, F(GREEN, 90)); c.drawRect(r, S(NAVY, 2.5, 190, dash=(4, 3)))
        else: c.drawRect(r, F(CORAL, 46 * a)); c.drawRect(r, S(CORAL, 2.5, 255 * a, dash=(4, 3)))
        if i < chips and not out_:
            kc = clamp(chips - i); h = CHIPH * chip_k * kc; y0 = CHIPY - (7 * dmp(t - cwave - 0.012 * i, 3.2, 0.3) if cwave is not None else 0.0)
            cw_ = 7.5 if hit else 4.5; y0 += 8 if hit else 0
            if h > 1: c.drawRect(R(x0 + TWK / 2 - cw_, y0, x0 + TWK / 2 + cw_, y0 + h), F(CORAL)); c.drawRect(R(x0 + TWK / 2 - cw_, y0, x0 + TWK / 2 + cw_, y0 + h), S(NAVY, 1.5 if not hit else 2.5))
    if job2 > 0:
        r = R(XD(W2_1) + 1, BASE, XD(W2_1 + JOB2) - 1, BASE + TILE_H); c.drawRect(r, F(PLUM_L, 255 * job2)); c.drawRect(r, S(NAVY, 2.5, 255 * job2))
def register(c, t, rows, drawer=0.0, inside=None, bump=0.0, sign=0.0, ring=None, on=1.0, busy=None):
    """rows: three (label, value or None, band colour or None, value scale). ring = (row, alpha). busy = (t0, t1, [shake times]): the keys run while it reads"""
    jx = 2.4 * math.sin(t * 75) * sum(max(0.0, 1 - abs(t - tb - 0.14) / 0.18) for tb in busy[2]) if busy else 0.0; lit = int((t - busy[0]) / 0.075) % 12 if busy and busy[0] <= t < busy[1] else -1
    c.save(); c.translate(RCX + jx, GY); c.scale(1 + 0.02 * bump, 1 - 0.02 * bump); c.translate(-RCX, -GY)
    for sx in (-150, 150): c.drawLine(RCX + sx, 168, RCX + sx, 212, S(NAVY, 7))
    plate(c, "TAX RETURN", RCX, 150, 36, TEAL, CREAM, 1 + 0.07 * sign, -2, pad=17)
    c.drawRRect(RR(RX0 + 10, 486, RX1 + 10, GY + 4, 16), F(NAVY, 30)); c.drawRRect(RR(RX0 + 20, 204, RX1 - 20, 496, 18), F(NAVY)); c.drawRRect(RR(RX0, 478, RX1, GY, 16), F(PAPER2)); c.drawRRect(RR(RX0, 478, RX1, GY, 16), S(NAVY, 6))
    win = RR(RX0 + 38, 222, RX1 - 38, 474, 10); c.drawRRect(win, F(GLASS))
    for i, (lab, val, col, ks) in enumerate(rows):
        y = ROWYS[i]
        if col: c.drawRRect(RR(RX0 + 46, y - 35, RX1 - 46, y + 35, 9), F(col, 100))
        if ring and ring[0] == i and ring[1] > 0: c.drawRRect(RR(RX0 + 44, y - 37, RX1 - 44, y + 37, 10), S(GOLD, 8, 255 * ring[1]))
        lw = T(lab, 23, NAVY, MONT, 800).width(); L(c, lab, RX0 + 56, y, 23, NAVY, MONT, 800, "l", a=0.85 * (on[i] if isinstance(on, (list, tuple)) else on))
        if val:
            sz = 52 if i == 2 else 46; vw = T(val, sz, NAVY, ELITE).width(); fit = min(1.0, (RX1 - RX0 - 112 - lw - 16) / vw); L(c, val, RX1 - 56, y + 3, sz, NAVY, ELITE, None, "r", sc=ks * fit)
        if i < 2: c.drawLine(RX0 + 50, y + 41, RX1 - 50, y + 41, S(NAVY, 1.6, 70))
    c.drawRRect(win, S(NAVY, 4))
    c.drawRRect(RR(SLOT[0] - 11, SLOT[1] - 58, SLOT[0] + 11, SLOT[1] + 58, 6), F(NAVY)); L(c, "FORMS", SLOT[0] + 46, SLOT[1] + 78, 15, NAVY, MONT, 800)
    for i in range(3):
        for j in range(4):
            kx, ky = RCX - 20 + 64 * j, 536 + 50 * i; col = GOLD if (i, j) == (2, 3) or i * 4 + j == lit else CREAM; c.drawCircle(kx, ky, 19 + (3 if i * 4 + j == lit else 0), F(col)); c.drawCircle(kx, ky, 19, S(NAVY, 3.5))
    c.drawRect(R(RX0 - 12, 838, RX1 + 12, GY), F(NAVY))
    k = clamp(drawer, 0, 1.3); dy = 44 * k                                            # the drawer, front view: it comes toward the viewer
    if k > 0:
        c.drawRect(R(RX0 + 58, DRW_Y, RX1 - 58, DRW_Y + dy + 4), F(NAVY, 235))
        if inside: inside(c)
    c.drawRRect(RR(RX0 + 48, DRW_Y + dy, RX1 - 48, DRW_Y + 92 + dy, 10), F(CREAM)); c.drawRRect(RR(RX0 + 48, DRW_Y + dy, RX1 - 48, DRW_Y + 92 + dy, 10), S(NAVY, 5))
    c.drawRRect(RR(RCX - 62, DRW_Y + 36 + dy, RCX + 62, DRW_Y + 56 + dy, 10), F(GOLD)); c.drawRRect(RR(RCX - 62, DRW_Y + 36 + dy, RCX + 62, DRW_Y + 56 + dy, 10), S(NAVY, 4))
    c.restore()
CAL8 = (935.0, 122.0, 1165.0, 404.0)
def calendar8(c, t, bump=0.0):
    x0, y0, x1, y1 = CAL8; c.save(); c.translate((x0 + x1) / 2, y0); c.rotate(1.5 * bump); c.scale(1 + 0.04 * bump, 1 + 0.04 * bump); c.translate(-(x0 + x1) / 2, -y0)
    c.drawRRect(RR(x0 + 10, y0 + 12, x1 + 10, y1 + 12, 12), F(NAVY, 32)); c.drawRRect(RR(x0, y0, x1, y1, 12), F(NAVY)); c.drawRRect(RR(x0, y0, x1, y1, 12), S(NAVY, 5))
    c.drawRRect(RR(x0 + 14, y0 + 44, x1 - 14, y1 - 14, 8), F(WHITE)); c.drawRRect(RR(x0 + 14, y0 + 44, x1 - 14, y1 - 14, 8), S(NAVY, 4)); L(c, "APRIL", (x0 + x1) / 2, (y0 + y1) / 2 + 2, 50, CORAL, MONT, 900)
    L(c, "tax return due", (x0 + x1) / 2, (y0 + y1) / 2 + 62, 21, NAVY, LORA_I, 600, a=0.8)
    for rx in (x0 + 60, x1 - 60): c.drawCircle(rx, y0 + 34, 12, F(CREAM)); c.drawCircle(rx, y0 + 34, 12, S(NAVY, 4))
    c.restore()
def w2sheet(c, x, y, rot=0.0, sc=1.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.drawRRect(RR(-74, -52, 74, 52, 6), F(WHITE)); c.drawRRect(RR(-74, -52, 74, 52, 6), S(NAVY, 4.5)); L(c, "W-2", -62, -26, 30, CORAL, MONT, 900, "l")
    for i in range(2):
        for j in range(2): c.drawRect(R(-62 + 64 * j, -2 + 24 * i, -6 + 64 * j, 16 + 24 * i), S(NAVY, 2.5))
    c.restore()

# ------------------------------------------------------------------ the owner's pencil (two notes in this chapter)
def note_tip(txt, sz, xy, rot, fr):
    w = T(txt, sz, PENCIL, CAVEAT, 700).width(); r = math.radians(rot); lx, ly = -w / 2 + w * fr, 14 + 9 * math.sin(fr * 46)
    return (xy[0] + lx * math.cos(r) - ly * math.sin(r), xy[1] + lx * math.sin(r) + ly * math.cos(r))
def note_draw(c, txt, sz, xy, rot, fr):
    if fr <= 0: return
    im = T(txt, sz, PENCIL, CAVEAT, 700); w, h_ = im.width(), im.height(); c.save(); c.translate(*xy); c.rotate(rot); c.clipRect(R(-w / 2, -h_, -w / 2 + w * fr, h_)); pt = skia.Paint(AntiAlias=True); pt.setAlphaf(0.92)
    c.drawImage(im, -w / 2, -h_ / 2, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), pt); c.restore()
def loop_pts(cx, cy, rx, ry, rnd, rot=-4, turns=1.1):
    a0 = math.radians(205); pts = []
    for i in range(64):
        u = i / 63; a = a0 + u * turns * 2 * math.pi; g = 1 + 0.06 * u; x, y = rx * g * math.cos(a), ry * g * math.sin(a); r = math.radians(rot); pts.append((cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)))
    p1 = wob(pts, 1.6, rnd, 9); return p1, wob([(x + 1.5, y - 1.2) for x, y in p1], 1.0, rnd, 9)

# ================================================================== 1. the register: the real year against the guess
TREL, TIN = 0.82, 1.2
TGUESS = WT("c2", "payroll") - 0.03; TCOUNTS = WT("c2", "counts") - 0.05; THAPP = WT("c2", "happened")
TSTAIRS = WT("c3", "stairs") - 0.05; T48A = WT("c3", "forty-eight") - 0.05; TDOL3 = WT("c3", "dollars"); TINC3 = WT("c3", "income") - 0.05; TWHOLE = WT("c3", "whole") - 0.05
TALR4 = WT("c4", "already") - 0.05; T48B = WT("c4", "forty-eight") - 0.05; THUN4 = WT("c4", "hundred"); TONE4 = WT("c4", "one") - 0.05; TTIME = WT("c4", "time") - 0.05
T52 = WT("c5", "fifty-two") - 0.05; TALIKE = WT("c5", "alike") - 0.05; TGUESS5 = WT("c5", "guess") - 0.05; TPERF = WT("c5", "perfect") - 0.05; TNOTH1 = WT("c5", "nothing", 0) - 0.08; TBACK5 = WT("c5", "back") - 0.05; TNOTH2 = WT("c5", "nothing", 1) - 0.05; TOWED5 = WT("c5", "owed") - 0.05
WX1 = Track(330.0).to(0.08, WAX, 0.72, "io"); LEAN1 = Track(-13.0).to(0.7, 7.0, 0.14, "out").to(0.86, 0.0, 0.34, "io")
HOLD1 = (272, -192); W2OFF = (62, -6)
TLAB1 = [TIN + 0.6, TIN + 1.3, TIN + 2.0]; TQ = WT("c2", "guess") - 0.05
def rows1(t):
    on = [lin(t, x, x + 0.2) for x in TLAB1]; v1 = cnt(t, T48A, TDOL3 + 0.25, 0.0, TAX0); v2 = cnt(t, T48B, THUN4 + 0.45, 0.0, TAKEN0)
    k1 = 1 + 0.12 * dmp(t - TDOL3 - 0.25, 3.0, 0.3) + 0.08 * dmp(t - TWHOLE, 3.0, 0.3); k2 = 1 + 0.12 * dmp(t - THUN4 - 0.45, 3.0, 0.3)
    return [("TAX FOR THE YEAR", fmt10(v1) if t >= T48A else ("· · ·" if on[0] > 0.5 else None), None, k1 * (1 + 0.15 * dmp(t - TLAB1[0], 3.0, 0.3))), ("ALREADY TAKEN", fmt10(v2) if t >= T48B else ("· · ·" if on[1] > 0.5 else None), None, k2 * (1 + 0.15 * dmp(t - TLAB1[1], 3.0, 0.3))),
            ("DIFFERENCE", "≈ $0" if t >= TPERF else ("· · ·" if on[2] > 0.5 else None), GOLD if t >= TPERF else None, (stamp(t, TPERF, 0.16, 1.5) if t >= TPERF else 1.0) * (1 + 0.15 * dmp(t - TLAB1[2], 3.0, 0.3)))], on
def s_reg(c, t):
    ground(c)
    dash = 52 * lin(t, TGUESS, TGUESS + 1.1); solid = 52 * E("io", (t - TCOUNTS) / (THAPP + 0.35 - TCOUNTS)) if t >= TCOUNTS else 0.0
    st = tuple((E("out" if j == 0 else "back", (t - TSTAIRS - 0.3 * j) / 0.42) if t >= TSTAIRS + 0.3 * j else 0.0) for j in range(3))
    wk = min(52, int(solid) + 1); tfull = THAPP + 0.35
    w2 = ("W-2 box 1: ≈ $60K", stamp(t, tfull + 0.12, 0.16, 1.5) * (1 + 0.1 * dmp(t - TSTAIRS + 0.3, 3.0, 0.3))) if t >= tfull + 0.12 else ((f"week {wk} of 52", 1.0, NAVY, CREAM) if t >= TCOUNTS else None)
    note = ("payroll's guess: 52 weeks, all like this one", lin(t, TGUESS + 0.25, TGUESS + 0.65) * (1 - lin(t, TSTAIRS - 0.35, TSTAIRS - 0.05)))
    chips = 52 * lin(t, TALR4, THUN4 + 0.3)
    wv = T52 if t >= T52 else (TQ + 0.3 if TQ + 0.3 <= t < TCOUNTS else None); hi = 52 * lin(t, TONE4 + 0.15, TTIME + 0.45) if TONE4 + 0.15 <= t < TTIME + 0.45 else None
    chart(c, t, dash=dash, solid=solid, steps=st, chips=chips, w2=w2, note=note, wave=wv, swave=T48A if t >= T48A else None, title=lin(t, TGUESS - 0.2, TGUESS + 0.1), hi=hi)
    kq = pop(t, TQ, 0.25); aq = 1 - lin(t, TCOUNTS - 0.15, TCOUNTS + 0.1)
    if kq > 0 and aq > 0: plate(c, "?", CX0 + CW / 2, BASE - 78, 58, CORAL, CREAM, kq * (1 + 0.12 * dmp(t - TQ - 0.85, 3.0, 0.3)), 9 * dmp(t - TQ, 1.8, 0.15) + 8 * dmp(t - TQ - 0.85, 1.8, 0.15), pad=20, a=aq)
    K.wipe(c, "≈ $92 from each paycheck", CX0, CLABY, 28, LORA_I, 700, lin(t, TONE4, TONE4 + 0.5), col=CORAL)
    calendar8(c, t, dmp(t - 0.6, 3.0, 0.3)); rows, on = rows1(t); dk = (E("back", (t - TNOTH1) / 0.35) if t >= TNOTH1 else 0.0) * (1 - E("io", (t - TOWED5) / 0.3) if t >= TOWED5 else 1.0)
    bump = dmp(t - TIN, 3.0, 0.3) * 1.6 + dmp(t - TPERF, 3.0, 0.3) + (0.8 * dmp(t - TOWED5 - 0.3, 3.0, 0.3) if t >= TOWED5 + 0.3 else 0.0)
    register(c, t, rows, drawer=dk, bump=bump, sign=dmp(t - WT("c1", "tax") + 0.05, 3.0, 0.3), on=on, busy=(TIN + 0.15, TIN + 2.6, TLAB1))
    x = WX1(t)
    if t < 0.95:                                                                    # skid marks behind his shoes
        a = lin(t, 0.05, 0.3) * (1 - lin(t, 0.7, 0.95))
        for j in range(3): c.drawLine(x - 130 - 46 * j, GY + 30, x - 160 - 46 * j, GY + 30, S(NAVY, 4, 150 * a))
    held = (1, lambda c_, wr: w2sheet(c_, wr[0] + W2OFF[0], wr[1] + W2OFF[1], 4 * math.sin(t * 30), 1.0)) if t < TREL else None
    if TREL <= t < TIN:                                                              # the form lets go of him and feeds itself to the register
        u = E("in", (t - TREL) / (TIN - TREL)); a = SC(WAX, WAY, WAS, HOLD1[0] + W2OFF[0], HOLD1[1] + W2OFF[1]); p = mix(a, (SLOT[0] + 34, SLOT[1]), u)
        c.save(); c.clipRect(R(-100, -100, SLOT[0] - 8, H)); w2sheet(c, p[0], p[1], -90 * u, WAS * (1 - 0.25 * u)); c.restore()
    walt15(c, x, WAY, WAS, A.params(t, fat=0.80, bills=2, lean=LEAN1(t), held=held))

# ================================================================== 2. one month without pay: too much was taken
GI0, GN = 24, 52 - WK1
TAWAY = WT("c6", "away") - 0.05; TMONTH = WT("c6", "month") - 0.05; TPAY6 = WT("c6", "pay")
TPAYR7 = WT("c7", "payroll") - 0.03; TOTHER7 = WT("c7", "other") - 0.05; T48C = WT("c7", "forty-eight") - 0.05; TPCH7 = WT("c7", "paychecks"); TALL7 = WT("c7", "all") - 0.05; T52C = WT("c7", "fifty-two") - 0.05; TCOM7 = WT("c7", "coming")
TTOO = WT("c7", "too") - 0.05; TMUCH = WT("c7", "much") - 0.03; T170A = WT("c7", "one") - 0.05; T170D = WT("c7", "dollars"); TCOMES7 = WT("c7", "comes") - 0.1; TBACK7 = WT("c7", "back") - 0.05
TREF8 = WT("c8", "refund") - 0.03; TNOT8 = WT("c8", "not") - 0.05; TGIFT = WT("c8", "gift") - 0.05; TOWN8 = WT("c8", "own") - 0.05; TMONEY8 = WT("c8", "money") - 0.05; THOME = WT("c8", "home") - 0.05
TOUT6 = TPAY6 + 0.15; TCLOSE6 = TOUT6 + 0.42; TFLY = [TBACK7, TBACK7 + 0.24]; TARR = [x + 0.5 for x in TFLY]
TP2 = CE("c8") + 0.08; TN20, TN21 = TP2 + 0.3, TP2 + 1.0; TL20, TL21 = TP2 + 1.12, TP2 + 1.5
NOTE2, NOTE2_XY, NOTE2_ROT, NOTE2_SZ = "that was MINE?!", (392.0, 250.0), -4.0, 100
_r = random.Random(8); _a0, _a1, _ac = (800.0, 350.0), (1022.0, 486.0), (945.0, 352.0)
ARW2 = wob([(_a0[0] * (1 - u) ** 2 + 2 * _ac[0] * u * (1 - u) + _a1[0] * u * u, _a0[1] * (1 - u) ** 2 + 2 * _ac[1] * u * (1 - u) + _a1[1] * u * u) for u in [i / 31 for i in range(32)]], 1.5, _r, 9); ARW2B = wob([(x + 1.4, y - 1.1) for x, y in ARW2], 1.0, _r, 9)
def _head(p, q):
    ang = math.atan2(p[1] - q[1], p[0] - q[0]); return [(p[0] - 32 * math.cos(ang - 0.5), p[1] - 32 * math.sin(ang - 0.5)), p, (p[0] - 32 * math.cos(ang + 0.5), p[1] - 32 * math.sin(ang + 0.5))]
HEAD2 = wob(_head(ARW2[-1], ARW2[-6]), 1.0, _r, 6)
def pencil2(t):
    off = (-420.0, -260.0); n0 = note_tip(NOTE2, NOTE2_SZ, NOTE2_XY, NOTE2_ROT, 0.0); n1 = note_tip(NOTE2, NOTE2_SZ, NOTE2_XY, NOTE2_ROT, 1.0)
    if t < TN20: return mix(off, n0, E("out", (t - TP2) / (TN20 - TP2)))
    if t < TN21: return note_tip(NOTE2, NOTE2_SZ, NOTE2_XY, NOTE2_ROT, lin(t, TN20, TN21))
    if t < TL20: return mix(n1, ARW2[0], E("io", (t - TN21) / (TL20 - TN21)))
    if t < TL21: return ARW2[min(len(ARW2) - 1, int(len(ARW2) * lin(t, TL20, TL21)))]
    if t < TL21 + 0.12: return HEAD2[min(2, int(3 * lin(t, TL21, TL21 + 0.12)))]
    return mix(ARW2[-1], (ARW2[-1][0] - 130, ARW2[-1][1] - 150), E("out", (t - TL21 - 0.12) / 0.4))
FAT2 = Track(0.80).to(TARR[0], 0.815, 0.3, "back").to(TARR[1], 0.83, 0.3, "back")
def s_month(c, t):
    ground(c)
    mark = lin(t, TAWAY, TAWAY + 0.25); out = E("in", (t - TOUT6) / 0.42) if t >= TOUT6 else 0.0; close = E("io", (t - TCLOSE6) / 0.45) if t >= TCLOSE6 else 0.0
    wend = W2_1 - (W2_1 - W_1) * close; tw2 = TCLOSE6 + 0.5
    w2 = ("W-2 box 1: ≈ $54K", stamp(t, tw2, 0.16, 1.5)) if t >= tw2 else ("W-2 box 1: ≈ $60K", 1.0)
    chart(c, t, wend=wend, gone=(GI0, GN, mark, out, close), ghost=lin(t, TALL7, TALL7 + 0.4), w2=w2, cwave=TOTHER7 if t >= TOTHER7 else None)
    L(c, "≈ $92 from each paycheck", CX0, CLABY, 28, CORAL, LORA_I, 700, "l", sc=1 + 0.06 * dmp(t - TOTHER7, 3.0, 0.3))
    kt = pop(t, TMONTH, 0.25); ka = 1 - lin(t, TPAYR7 - 0.3, TPAYR7)
    if kt > 0 and ka > 0: plate(c, "4 weeks: no pay", CX0 + (GI0 + GN / 2) * TWK + 150, CLABY + 4, 27, CORAL, CREAM, kt, -3, pad=13, a=ka)
    kg = lin(t, TALL7 + 0.25, TALL7 + 0.6)
    if kg > 0: L(c, "guessed,", XD(W2_1) + 14, BASE - PCT * 12 - 54, 25, CORAL, LORA_I, 700, "r", a=kg); L(c, "never paid", XD(W2_1) + 14, BASE - PCT * 12 - 24, 25, CORAL, LORA_I, 700, "r", a=kg)
    calendar8(c, t); v2 = cnt(t, T48C, TPCH7 + 0.3, TAKEN0, TAKEN1); v1 = cnt(t, T52C, TCOM7 + 0.3, TAX0, TAX1); v3 = cnt(t, T170A, T170D, 0.0, BACK)
    big = t >= T170A; lab3 = "REFUND" if t >= TREF8 else ("COMES BACK" if big else ("TOO MUCH TAKEN" if t >= TTOO else "DIFFERENCE"))
    rows = [("TAX FOR THE YEAR", fmt10(v1), None, 1 + 0.12 * dmp(t - TCOM7 - 0.3, 3.0, 0.3)), ("ALREADY TAKEN", fmt10(v2), None, 1 + 0.12 * dmp(t - TPCH7 - 0.3, 3.0, 0.3)),
            (lab3, fmt10(v3) if big else ("≈ $0" if t < TCLOSE6 else (None if t >= TTOO else "· · ·")), TEAL if t >= TTOO else (GOLD if t < TCLOSE6 else None), (stamp(t, T170D, 0.16, 1.5) if t >= T170D else 1.0) * (1 + 0.1 * dmp(t - TMUCH, 3.0, 0.3) + 0.12 * dmp(t - TREF8, 3.0, 0.3) + 0.08 * dmp(t - TOWN8, 3.0, 0.3)))]
    dk = (E("back", (t - TCOMES7) / 0.35) if t >= TCOMES7 else 0.0) * (1 - E("io", (t - TNOT8) / 0.3) if t >= TNOT8 else 1.0)
    src = [(RCX - 70, DRW_Y + 8), (RCX + 46, DRW_Y + 10)]
    def inside(c_):
        for j in range(2):
            if t < TFLY[j]: bill(c_, src[j][0], src[j][1], -8 + 14 * j, 0.9, band=CORAL)
    register(c, t, rows, drawer=dk, inside=inside, bump=dmp(t - T170D, 3.0, 0.3) + 0.8 * dmp(t - TCOMES7 - 0.3, 3.0, 0.3) + dmp(t - TREF8, 3.0, 0.3), ring=(2, lin(t, TREF8, TREF8 + 0.15) * (1 - lin(t, TGIFT, TGIFT + 0.4))))
    nb = 2 + sum(1 for x in TARR if t >= x)
    walt15(c, WAX, WAY, WAS, A.params(t, fat=FAT2(t), bills=nb))
    for j in range(2):                                                                # his own bills, coming home
        if TFLY[j] <= t < TARR[j]:
            u = E("io", (t - TFLY[j]) / 0.5); p = flight(src[j], (WAX - 30 + 60 * j, 506), u, 150); bill(c, p[0], p[1], -8 + 14 * j + 200 * u * (1 - u), 0.9 + 0.1 * u, band=CORAL)
    note_draw(c, NOTE2, NOTE2_SZ, NOTE2_XY, NOTE2_ROT, lin(t, TN20, TN21) if t >= TN20 else 0.0)
    if t >= TL20: K.pencil_part(c, ARW2, ARW2B, lin(t, TL20, TL21))
    if t >= TL21: K.pencil_part(c, HEAD2, HEAD2, lin(t, TL21, TL21 + 0.12))
    if TP2 <= t < TL21 + 0.54: the_pencil(c, pencil2(t), -130, 640)

# ================================================================== 3. the weekend job: too little was taken
MX0, MBASE = 150.0, 262.0; MBX = (250.0, 236.0)
TADD = WT("c9", "add") - 0.05; TWKND = WT("c9", "weekend") - 0.05; T150A = WT("c9", "one") - 0.05; T150D = WT("c9", "dollars"); TWEEK9 = WT("c9", "week") - 0.05
TITS = WT("c10", "its") - 0.03; TGUESSES = WT("c10", "guesses") - 0.08; TASIF = WT("c10", "as") - 0.05; TONLY = WT("c10", "only") - 0.05; TSO10 = WT("c10", "so") - 0.05; TNO10 = WT("c10", "no") - 0.05; TTAX10 = WT("c10", "tax") - 0.05; TALL10 = WT("c10", "all") - 0.05
TRET11 = WT("c11", "return") - 0.05; TBOTH = WT("c11", "both") - 0.06; TCLIMB = WT("c11", "climb") - 0.02; TSTAIRS11 = WT("c11", "stairs") - 0.05; T940A = WT("c11", "nine") - 0.05; T940D = WT("c11", "dollars"); TSTILL = WT("c11", "still") - 0.05; TOWED11 = WT("c11", "owed")
TREF12 = WT("c12", "refund") - 0.05; TBILL12 = WT("c12", "bill") - 0.05; TTAX12 = WT("c12", "tax") - 0.05; TSTAIRS12 = WT("c12", "stairs") - 0.05; TAPR12 = WT("c12", "april") - 0.05; TDIFF12 = WT("c12", "difference") - 0.05
TGUESS13 = WT("c13", "guess") - 0.05; TCHANGED = WT("c13", "changed") - 0.05; TNEW13 = WT("c13", "new") - 0.05; TW13 = WT("c13", "w") - 0.05; TFOUR13 = WT("c13", "four")
TPB = [T150D + 0.2, T150D + 0.7]                                                     # a copy of the weekend bill flies to Walt
TLAND = TBOTH + 0.55; TDRW11 = T940D + 0.25; TGRAB = TOWED11; TDROP = TGRAB + 0.72; TSHUT = TDROP + 0.2
TCARD = TGUESS13 + 0.32; TZERO = TFOUR13 + 0.38
FAT3 = Track(0.80).to(TPB[1], 0.84, 0.35, "back").to(TGRAB + 0.1, 0.79, 0.4, "back")
ARM_BASE = (WAX + 90.0, -520.0); ARM_TOP = (WAX + 14.0, 470.0); ARM_UP = (WAX + 60.0, 330.0); TTOSS = TGRAB + 0.32; BILL_IN = (RCX - 110.0, DRW_Y + 8.0)
def arm_state(t):
    """the owner's hand: (tip, grip, bills held) or None. It takes a bill out of Walt, lifts it and tosses it at the drawer"""
    t0 = TGRAB - 0.5
    if t < t0 or t > TTOSS + 0.7: return None
    if t < TGRAB: return (mix(ARM_BASE, ARM_TOP, E("io", (t - t0) / 0.46)), lin(t, TGRAB - 0.08, TGRAB), 0)
    if t < TTOSS: return (mix(ARM_TOP, ARM_UP, E("out", (t - TGRAB - 0.06) / (TTOSS - TGRAB - 0.06)) if t >= TGRAB + 0.06 else 0.0), 1.0, 1)
    return (mix(ARM_UP, ARM_BASE, E("in", (t - TTOSS - 0.1) / 0.55) if t >= TTOSS + 0.1 else 0.0), 1 - lin(t, TTOSS, TTOSS + 0.08), 0)
def mini(c, t):
    """the weekend job, as its own payroll sees it"""
    go = E("in", (t - TLAND - 0.1) / 0.4) if t >= TLAND + 0.1 else 0.0
    if go >= 1: return
    c.save(); c.translate(0, -460 * go); fa = 1.0
    if t >= TADD:                                                                    # one week of it, not to scale
        mo = E("io", (t - TGUESSES) / 0.4) if t >= TGUESSES else 0.0
        if mo < 1:
            u = E("out", (t - TADD) / 0.45); y = -120 + (MBX[1] + 120) * u - 16 * dmp(t - TADD - 0.45, 3.0, 0.3); p = mix((MBX[0], y), (MX0 + 50, MBASE + TILE_H / 2), mo)
            bill(c, p[0], p[1], -4 * (1 - mo), 1.0 - 0.45 * mo, 1 - mo * 0.9, band=PLUM)
    kw = pop(t, TWKND, 0.25)
    if kw > 0: plate(c, "WEEKEND JOB", MBX[0], 152, 25, PLUM, CREAM, kw, -3, pad=13, a=fa)
    if T150A <= t < TGUESSES + 0.2:
        v = int(round(cnt(t, T150A, T150D, 0.0, JOB2W))); ka = pop(t, T150A - 0.05, 0.22) * (1 - lin(t, TGUESSES - 0.1, TGUESSES + 0.2)) * (1 + 0.1 * dmp(t - T150D, 3.0, 0.3))
        plate(c, f"≈ ${v} a week", MBX[0] + 235, MBX[1], 30, GOLD, NAVY, ka, -2, pad=14)
    if t >= TGUESSES + 0.3: K.wipe(c, "52 copies: ≈ $7.8K a year", MX0 + 236, MBASE + TILE_H / 2, 26, LORA_I, 700, lin(t, TGUESSES + 0.3, TGUESSES + 0.75), a=fa)
    ko = lin(t, TASIF, TASIF + 0.4)
    if ko > 0:                                                                       # its own tax-free first step
        x1 = MX0 + STD * PXD; c.save(); c.clipRect(R(MX0 - 12, MBASE - 20, MX0 - 12 + (x1 - MX0 + 24) * ko, MBASE + TILE_H + 20))
        c.drawRect(R(MX0 - 7, MBASE - 13, x1 + 7, MBASE + TILE_H + 13), F(PALE, 110 * fa)); c.drawRect(R(MX0 - 7, MBASE - 13, x1 + 7, MBASE + TILE_H + 13), S(TEAL, 4, 255 * fa, dash=(10, 7))); c.restore()
    if TGUESSES + 0.15 <= t < TBOTH:                                                 # 52 copies of it: a year, to the same scale as the chart above
        w = JOB2 * PXD * E("back", (t - TGUESSES - 0.15) / 0.4); r = R(MX0, MBASE, MX0 + w, MBASE + TILE_H); c.drawRect(r, F(PLUM_L)); c.drawRect(r, S(NAVY, 2.5))
    K.wipe(c, "its own first ≈ $17K: 0%", MX0 - 6, MBASE - 40, 26, LORA_I, 700, lin(t, TONLY, TONLY + 0.5), a=fa, col=TEAL)
    ks = stamp(t, TNO10, 0.18)
    if ks > 0: plate(c, "income tax taken here: $0", MX0 + 190, MBASE + 108, 27, NAVY, CREAM, ks * (1 + 0.08 * dmp(t - TALL10, 3.0, 0.3)), -2, pad=14, a=fa)
    c.restore()
def w4card(c, t):
    if t < TCARD: return
    u = E("back", (t - TCARD) / 0.45); x0, y0, x1, y1 = 120.0, 124.0, 760.0, 388.0; bp = 1 + 0.03 * dmp(t - TCHANGED, 3.0, 0.3)
    c.save(); c.translate(0, -520 * (1 - u)); c.translate((x0 + x1) / 2, y1); c.scale(bp, bp); c.translate(-(x0 + x1) / 2, -y1)
    c.drawRRect(RR(x0 + 10, y0 + 12, x1 + 10, y1 + 12, 10), F(NAVY, 32)); c.drawRRect(RR(x0, y0, x1, y1, 10), F(WHITE)); c.drawRRect(RR(x0, y0, x1, y1, 10), S(NAVY, 5))
    L(c, "W-4", x0 + 28, y0 + 52, 58, CORAL, MONT, 900, "l"); L(c, "a simplified drawing of the form", x0 + 186, y0 + 54, 19, NAVY, LORA_I, 600, "l", a=0.7)
    L(c, "Step 4(c): extra from each paycheck", x0 + 30, y0 + 118, 29, NAVY, LORA, 600, "l")
    sx0, sx1, sy = x0 + 56, x1 - 190, y0 + 196; k = E("io", (t - TNEW13) / (TFOUR13 - TNEW13)) if t >= TNEW13 else 0.0; kx = sx0 + (sx1 - sx0) * k
    c.drawLine(sx0, sy, sx1, sy, S(NAVY, 10)); c.drawLine(sx0, sy, sx1, sy, S(CREAM, 4)); c.drawLine(sx0, sy, kx, sy, S(CORAL, 4))
    for q in range(5): c.drawLine(sx0 + (sx1 - sx0) * q / 4, sy + 12, sx0 + (sx1 - sx0) * q / 4, sy + 22, S(NAVY, 3))
    c.drawCircle(kx, sy, 19, F(GOLD)); c.drawCircle(kx, sy, 19, S(NAVY, 5))
    plate(c, f"+ ≈ ${int(round(EXTRA * k))}", x1 - 96, sy, 36, GOLD, NAVY, 1 + 0.1 * dmp(t - TFOUR13, 3.0, 0.3), -2, pad=14)
    c.restore()
def s_job(c, t):
    ground(c)
    land = t >= TLAND; ext = E("out", (t - TCLIMB) / 0.45) if t >= TCLIMB else 0.0; wend = W2_1 + JOB2 * ext; kch = 1 + (FED_NEW / FED - 1) * (E("io", (t - TNEW13) / (TFOUR13 - TNEW13)) if t >= TNEW13 else 0.0)
    w2 = ("two W-2s: ≈ $67K", stamp(t, TSTAIRS11, 0.16, 1.5)) if t >= TSTAIRS11 else ("W-2 box 1: ≈ $60K", 1.0)
    chart(c, t, wend=wend, job2=1.0 if land else 0.0, w2=w2, chip_k=kch, swave=TSTAIRS12 if t >= TSTAIRS12 else None, glow=lin(t, TSTAIRS12, TSTAIRS12 + 0.2) * (1 - lin(t, TSTAIRS12 + 0.5, TSTAIRS12 + 1.0)))
    lab = f"≈ ${int(round(cnt(t, TNEW13, TFOUR13, FED, FED_NEW), 0) if t < TFOUR13 else round(FED_NEW, -1))} from each paycheck"
    L(c, lab, CX0, CLABY, 28, CORAL, LORA_I, 700, "l", sc=1 + 0.08 * dmp(t - TFOUR13, 3.0, 0.3))
    if t >= TCLIMB + 0.3: K.wipe(c, "+ weekend job", XD(W2_1 + JOB2), BASE - PCT * 12 - 24, 25, LORA_I, 700, lin(t, TCLIMB + 0.3, TCLIMB + 0.7), anchor="r", col=PLUM)
    if TBOTH <= t < TLAND:                                                           # its year joins the other one, on the same stairs
        u = E("io", (t - TBOTH) / 0.55); p = flight((MX0, MBASE), (XD(W2_1), BASE), u, 120); r = R(p[0] + 1, p[1], p[0] + JOB2 * PXD - 1, p[1] + TILE_H); c.drawRect(r, F(PLUM_L)); c.drawRect(r, S(NAVY, 2.5))
    calendar8(c, t, dmp(t - TAPR12, 3.0, 0.3)); mini(c, t); w4card(c, t)
    v1 = cnt(t, TSTAIRS11, TSTAIRS11 + 0.75, TAX0, TAX2); v3 = cnt(t, T940A, T940D, 0.0, OWED); owed = t >= T940A; zero = t >= TZERO
    val2 = fmt10(TAKEN0) + (" + ≈ $940" if t >= TFOUR13 + 0.1 else (" + $0" if t >= TTAX10 else ""))
    fl = False; go = E("in", (t - TGUESS13) / 0.35) if t >= TGUESS13 else 0.0
    if t >= TREF12 and go < 1:                                                       # "a refund or a bill": the two answers side by side
        c.save(); c.translate(0, -460 * go)
        for (txt, col, t0, y) in (("a month off:  ≈ $170 back", TEAL, TREF12, 196), ("a weekend job:  ≈ $940 owed", CORAL, TBILL12, 296)):
            ks = stamp(t, t0, 0.18, 1.5)
            if ks > 0: plate(c, txt, 470, y, 36, col, CREAM, ks * (1 + 0.06 * dmp(t - TDIFF12, 3.0, 0.3)), -2, pad=18)
        c.restore()
    wait = TLAND <= t < T940A
    lab3 = "DIFFERENCE" if zero else ("COMES BACK" if fl else ("STILL OWED" if owed else "DIFFERENCE")); val3 = "≈ $0" if zero else (fmt10(BACK) if fl else (fmt10(v3) if owed else ("· · ·" if wait else "≈ $0")))
    col3 = GOLD if zero else (TEAL if fl else (CORAL if owed else (None if wait else GOLD))); k3 = (stamp(t, TZERO, 0.16, 1.5) if zero else (stamp(t, T940D, 0.16, 1.5) if t >= T940D else 1.0)) * (1 + 0.1 * dmp(t - TBILL12, 3.0, 0.3))
    rows = [("TAX FOR THE YEAR", fmt10(v1), None, 1 + 0.12 * dmp(t - TSTAIRS11 - 0.75, 3.0, 0.3) + 0.1 * dmp(t - TTAX12, 3.0, 0.3)),
            ("TAKEN" if t >= TTAX10 else "ALREADY TAKEN", val2, None, 1 + 0.1 * dmp(t - TTAX10, 3.0, 0.3) + 0.1 * dmp(t - TFOUR13 - 0.1, 3.0, 0.3)), (lab3, val3, col3, k3)]
    ring = (0, lin(t, TTAX12, TTAX12 + 0.15) * (1 - lin(t, TAPR12 - 0.3, TAPR12))) if t < TAPR12 else (2, lin(t, TDIFF12, TDIFF12 + 0.15) * (1 - lin(t, TDIFF12 + 0.9, TDIFF12 + 1.3)))
    dk = (E("back", (t - TDRW11) / 0.35) if t >= TDRW11 else 0.0) * (1 - E("io", (t - TSHUT) / 0.3) if t >= TSHUT else 1.0)
    def inside(c_):
        if t >= TDROP: bill(c_, BILL_IN[0], BILL_IN[1], -6, 0.9)
    register(c, t, rows, drawer=dk, inside=inside, bump=dmp(t - T940D, 3.0, 0.3) + 0.8 * dmp(t - TSHUT - 0.3, 3.0, 0.3) + 0.8 * dmp(t - TZERO, 3.0, 0.3), ring=ring)
    nb = 2 + (1 if TPB[1] <= t < TGRAB else 0)
    walt15(c, WAX, WAY, WAS, A.params(t, fat=FAT3(t), bills=nb))
    if TPB[0] <= t < TPB[1]: u = E("io", (t - TPB[0]) / 0.5); p = flight((MBX[0], MBX[1]), (WAX + 20, 506), u, 170); bill(c, p[0], p[1], 180 * u * (1 - u), 0.9, band=PLUM)
    if TTOSS <= t < TDROP: u = E("io", (t - TTOSS) / (TDROP - TTOSS)); p = flight((ARM_UP[0] + 40, ARM_UP[1] + 20), BILL_IN, u, 110); bill(c, p[0], p[1], 78 + 220 * u, 0.85 + 0.05 * u)
    am = arm_state(t)
    if am: arm(c, ARM_BASE, am[0], SHADOW, 16, w=96, grip=am[1], held=am[2], glove=SHADOW, hs=1.7, band=None)

# ================================================================== 4. PLATE I, Fig. 3: the whole paycheck, every cut
PX0, PY0, PX1, PY1 = K.X0, K.Y0, K.X1, K.Y1; PCX, PCY, PROT = K.PCX, K.PCY, K.PROT; P2S = K.P2S
SX0, SW8, SY8, SH8, SG = PX0 + 110.0, 1000.0, PY0 + 350.0, 140.0, 16.0
PIECES = [("net", NET, GREEN), ("k401", K401, PLUM), ("health", HEALTH, SKYB), ("ss", SS, TEAL), ("med", MED, GOLD), ("fed", FED, CORAL)]
ROWS8 = [("k401", 2, "401(k), 5%", f"≈ ${K401:.0f}"), ("health", 3, "Health insurance", f"≈ ${HEALTH:.0f}"), ("ss", 4, "Social Security", f"≈ ${SS:.0f}"), ("med", 5, "Medicare", f"≈ ${MED:.0f}"),
         ("fed", 6, "Federal income tax", f"≈ ${FED:.0f}"), ("st", 7, "State income tax, Texas", "$0")]
ROWY8 = {r[0]: SY8 + SH8 + 54 + 48 * i for i, r in enumerate(ROWS8)}; NETY = SY8 + SH8 + 60; BRY = SY8 - 44; LAB1, LAB2 = BRY - 34, BRY - 74
TS5 = CUT[3]; TPLATE = WT("c14", "plate") - 0.05; TONEP = WT("c14", "one") - 0.05; TEVERY14 = WT("c14", "every") - 0.05; TVID14 = WT("c14", "video") - 0.05
T1232 = WT("c15", "twelve") - 0.05; TDOL15 = WT("c15", "dollars"); TGOES = WT("c15", "goes") - 0.05; TAB15 = WT("c15", "about") - 0.05; T947A = WT("c15", "nine") - 0.05; T947B = WT("c15", "forty-seven"); TREACH = WT("c15", "reaches") - 0.05; TBANK = WT("c15", "bank") - 0.05
TTHAT16 = WT("c16", "that") - 0.05; TSIMPLE = WT("c16", "simple") - 0.05; TSAID = WT("c16", "said") - 0.05; T1033A = WT("c16", "one") - 0.05; T1033B = WT("c16", "thirty-three"); TBEF = WT("c16", "before") - 0.05; T401 = WT("c16", "four") - 0.08; TKAY16 = WT("c16", "kay"); THEALTH16 = WT("c16", "health") - 0.08; TINS16 = WT("c16", "insurance")
T285A = WT("c17", "two") - 0.05; T285B = WT("c17", "eighty-five"); TDOL17 = WT("c17", "dollars"); TNEVER = WT("c17", "never") - 0.05; TARRIVE = WT("c17", "arrive") - 0.05; TAB17 = WT("c17", "about") - 0.05
T101A = WT("c17", "one", 0) - 0.05; T101B = WT("c17", "one", 1); TWORK = WT("c17", "work") - 0.05; TOWNER = WT("c17", "owner") - 0.05; TOTHER17 = WT("c17", "other") - 0.05; T184A = WT("c17", "one", 2) - 0.05; T184B = WT("c17", "eighty-four"); TTAXES = WT("c17", "taxes") - 0.03
TNOBODY = WT("c18", "nobody") - 0.05; TSTOLE = WT("c18", "stole") - 0.05; TEVERY18 = WT("c18", "every") - 0.05; TNAME = WT("c18", "name") - 0.03
TCUTS8 = [TEVERY14 + 0.15 * i for i in range(5)]; TSEP = TVID14; TPINS8 = [TSEP + 0.55 + 0.08 * i for i in range(5)]; TROW = {r[0]: TSEP + 0.3 + 0.13 * i for i, r in enumerate(ROWS8)}
TAMT = {"k401": TKAY16, "health": TINS16 + 0.15, "ss": T184A, "med": T184A + 0.22, "fed": T184A + 0.44, "st": T184A + 0.66}
TDOT8 = [TEVERY18 + 0.1 * i for i in range(7)]; TFADE = TNOBODY - 0.45
TP5 = CE("c18") + 0.08; TN50, TN51 = TP5 + 0.3, TP5 + 0.95; TL50, TL51 = TP5 + 1.08, TP5 + 1.45
NOTE5, NOTE5_XY, NOTE5_ROT, NOTE5_SZ = "found it.", (1662.0, 300.0), -5.0, 112
def geo8(t):
    """the pieces on the plate at time t: k -> (x0, x1, top, bot)"""
    g = E("io", (t - TSEP) / 0.5) if t >= TSEP else 0.0; out = {}; x = SX0
    for i, (k, v, col) in enumerate(PIECES):
        w = SW8 * v / GROSS; lift = 0.0
        if k != "net":
            lift = -18 * g - 12 * dmp(t - TAMT[k], 2.6, 0.3) - 12 * dmp(t - TNAME - 0.03 * i, 2.6, 0.3) - (10 * dmp(t - TWORK, 2.6, 0.3) if k in ("k401", "health") else 0.0) - (10 * dmp(t - TTAXES, 2.6, 0.3) if k in ("ss", "med", "fed") else 0.0)
            if k == "k401": lift -= 12 * dmp(t - T401, 2.6, 0.3)
            if k == "health": lift -= 12 * dmp(t - THEALTH16, 2.6, 0.3)
        x0 = x + i * SG * g; out[k] = (x0, x0 + w, SY8 + lift, SY8 + SH8 + lift); x += w
    xs = out["fed"][1] + SG * g; out["st"] = (xs, xs + 10, SY8 - 18 * g, SY8 + SH8 - 18 * g)             # Texas: a piece with no width
    return out, g
G8 = geo8(1e3)[0]; G80 = geo8(-1e3)[0]
def vx(v):
    """x on the resting strip of the v-th dollar, counted from the left"""
    acc = 0.0
    for k, val, col in PIECES:
        if v <= acc + val: return G8[k][0] + (v - acc) / val * (G8[k][1] - G8[k][0])
        acc += val
    return G8["fed"][1]
XGH = vx(NET_SIMPLE); TX0, TX1 = SX0 + 330, G8["net"][1] - 8; NPX = SX0 + 40
REST8 = (1462.0, 452.0); TIP8 = Track(REST8, "pt")
TIP8.to(TCUTS8[0] - 0.42, P2S(G80["k401"][0], SY8 - 20), 0.4, "io", 0.08).to(TCUTS8[0], P2S(G80["fed"][0], SY8 - 20), 0.72, "io").to(TSEP + 0.05, REST8, 0.4, "io", 0.08)
TIP8.to(T1232 + 0.35, P2S(G8["st"][1] + 16, BRY + 2), 0.5, "io", 0.08).to(TAB15 - 0.1, REST8, 0.45, "io", 0.08)
TIP8.to(TSAID - 0.3, P2S(XGH + 6, SY8 - 34), 0.5, "io", 0.08).to(TTHAT16 - 0.1, P2S((G8["k401"][0] + G8["k401"][1]) / 2 + 6, SY8 + SH8 + 2), 0.5, "io", 0.08).to(THEALTH16 - 0.3, P2S((G8["health"][0] + G8["health"][1]) / 2 + 6, SY8 + SH8 + 2), 0.35, "io", 0.1)
TIP8.to(CE("c16") + 0.1, REST8, 0.45, "io", 0.08).to(T285A - 0.2, P2S(G8["st"][1] + 14, BRY + 4), 0.45, "io", 0.08).to(T101A - 0.25, P2S(G8["health"][1] + 8, SY8 + SH8 + 2), 0.4, "io", 0.08).to(TOTHER17 - 0.15, P2S(G8["st"][1] + 14, SY8 + SH8 + 2), 0.4, "io", 0.08)
TIP8.to(TNOBODY - 0.35, REST8, 0.45, "io", 0.08)
def stick8(t):
    tx, ty = TIP8(t); tb = ((tx - K.WBX) / K.WBS, (ty - K.WBY) / K.WBS + LEG1); shd = (-127.0, -190.0); dx, dy = tb[0] - shd[0], tb[1] - shd[1]; n = math.hypot(dx, dy) + 1e-6; wr = (shd[0] + dx / n * 178, shd[1] + dy / n * 178)
    def fn(c, w_): c.drawLine(w_[0], w_[1], tb[0], tb[1], S(NAVY, 16)); c.drawLine(w_[0], w_[1], tb[0], tb[1], S("#8A6A3E", 8)); c.drawCircle(tb[0], tb[1], 10, F(CORAL)); c.drawCircle(tb[0], tb[1], 10, S(NAVY, 4))
    return wr, fn
def bracket(c, x0, x1, y, k, col=NAVY, w=3.5, tick=18):
    if k <= 0: return
    xe = x0 + (x1 - x0) * clamp(k); c.drawLine(x0, y, xe, y, S(col, w)); c.drawLine(x0, y, x0, y + 16, S(col, w))
    if k >= 1: c.drawLine(x1, y, x1, y + 16, S(col, w)); c.drawLine((x0 + x1) / 2, y, (x0 + x1) / 2, y - tick, S(col, w))
_r5 = random.Random(11); _w5 = T(NOTE5, NOTE5_SZ, PENCIL, CAVEAT, 700).width()
UL5 = wob([(NOTE5_XY[0] - _w5 / 2 + 10 + (_w5 - 10) * u, NOTE5_XY[1] + 62 - 22 * u + 5 * math.sin(u * 5)) for u in [i / 23 for i in range(24)]], 1.5, _r5, 9); UL5B = wob([(x + 1.4, y + 9 - 0.03 * (x - NOTE5_XY[0])) for x, y in UL5], 1.0, _r5, 9)
def pencil5(t):
    off = (2140.0, -160.0); n0 = note_tip(NOTE5, NOTE5_SZ, NOTE5_XY, NOTE5_ROT, 0.0); n1 = note_tip(NOTE5, NOTE5_SZ, NOTE5_XY, NOTE5_ROT, 1.0)
    if t < TN50: return mix(off, n0, E("out", (t - TP5) / (TN50 - TP5)))
    if t < TN51: return note_tip(NOTE5, NOTE5_SZ, NOTE5_XY, NOTE5_ROT, lin(t, TN50, TN51))
    if t < TL50: return mix(n1, UL5[0], E("io", (t - TN51) / (TL50 - TN51)))
    if t < TL51: return UL5[min(len(UL5) - 1, int(len(UL5) * lin(t, TL50, TL51)))]
    return mix(UL5[-1], (UL5[-1][0] + 150, UL5[-1][1] - 120), E("out", (t - TL51) / 0.4))
def sheet8(c, t):
    dy = -1050 * (1 - E("out", (t - TS5) / 0.5)); rot = PROT + 2.2 * (1 - E("out", (t - TS5) / 0.6))
    c.save(); c.translate(PCX, PCY + dy); c.rotate(rot); c.translate(-PCX, -PCY)
    c.drawRect(R(PX0 + 12, PY0 + 16, PX1 + 12, PY1 + 16), F(NAVY, 36)); c.drawRect(R(PX0, PY0, PX1, PY1), F(PAPER2)); c.drawRect(R(PX0, PY0, PX1, PY1), S(NAVY, 4)); c.drawRect(R(PX0 + 16, PY0 + 16, PX1 - 16, PY1 - 16), S(NAVY, 1.6))
    L(c, "PLATE I", PX0 + 54, PY0 + 56, 30, NAVY, LORA, 600, "l"); L(c, "·  WALLET ANATOMY", PX0 + 54 + T("PLATE I", 30, NAVY, LORA, 600).width() + 4, PY0 + 57, 21, NAVY, LORA, 600, "l", a=0.65)
    L(c, "The Anatomy of a Paycheck", PCX, PY0 + 120, 62, NAVY, LORA_I, 600)
    L(c, "Fig. 3 — the same week, with every cut from this video · single · Texas · estimates", PCX, PY0 + 178, 25, NAVY, LORA_I, 500, a=0.8 * lin(t, TPLATE, TPLATE + 0.4))
    G, g = geo8(t); kp = 1 + 0.03 * dmp(t - TONEP, 2.6, 0.3)
    if g <= 0:                                                                       # whole, then the cut lines
        xa, xb = G["net"][0], G["fed"][1]; c.save(); c.translate((xa + xb) / 2, SY8 + SH8 / 2); c.scale(kp, kp); c.translate(-(xa + xb) / 2, -(SY8 + SH8 / 2))
        c.drawRect(R(xa + 7, SY8 + 9, xb + 7, SY8 + SH8 + 9), F(NAVY, 40)); c.drawRect(R(xa, SY8, xb, SY8 + SH8), F(GREEN)); c.drawRect(R(xa + 14, SY8 + 14, xb - 14, SY8 + SH8 - 14), S(DGREEN, 3)); mx = (G["net"][0] + G["net"][1]) / 2
        c.drawOval(R(mx - 50, SY8 + 20, mx + 50, SY8 + SH8 - 20), F(DGREEN)); L(c, "$", mx, SY8 + SH8 / 2 - 2, 74, GREEN, LORA, 700); c.drawRect(R(xa, SY8, xb, SY8 + SH8), S(NAVY, 5))
        for i, k in enumerate(("k401", "health", "ss", "med", "fed")):
            u = lin(t, TCUTS8[i], TCUTS8[i] + 0.2)
            if u > 0: c.drawLine(G[k][0], SY8 - 12, G[k][0], SY8 - 12 + (SH8 + 24) * u, S(NAVY, 4, dash=(12, 8)))
        c.restore()
    else:
        for k, v, col in PIECES:
            xa, xb, top, bot = G[k]; fill = GREEN if k == "net" else mixc(GREEN, col, g)
            c.drawRect(R(xa + 7, top + 9, xb + 7, bot + 9), F(NAVY, 40)); c.drawRect(R(xa, top, xb, bot), F(fill)); c.drawRect(R(xa, top, xb, bot), S(NAVY, 5))
            if k == "net":
                kb = 1 + 0.12 * dmp(t - T947B - 0.4, 2.6, 0.3) + 0.14 * dmp(t - TBANK, 2.6, 0.3) + 0.1 * dmp(t - TDOT8[0], 2.6, 0.3); c.drawRect(R(xa + 14, top + 14, xb - 14, bot - 14), S(DGREEN, 3)); mx = (xa + xb) / 2
                c.drawOval(R(mx - 50 * kb, top + 20, mx + 50 * kb, bot - 20), F(DGREEN)); L(c, "$", mx, top + SH8 / 2 - 2, 74, GREEN, LORA, 700, sc=kb)
        xa, xb, top, bot = G["st"]; c.drawRect(R(xa, top, xb, bot), F(CORAL, 24 * g)); c.drawRect(R(xa, top, xb, bot), S(CORAL, 3, 255 * g, dash=(7, 5)))
    for i, tp in enumerate((TS5 + 0.55, TS5 + 0.72)):
        if t >= tp: k = pop(t, tp, 0.18); c.save(); xp, yp = ((G["net"][0] + 26, SY8 + 26), (G["net"][1] - 26, SY8 + SH8 - 26))[i]; c.translate(xp, yp); c.scale(k, k); pin(c, 0, 0); c.restore()
    for i, k in enumerate(("k401", "health", "ss", "med", "fed")):
        if t >= TPINS8[i]: kk = pop(t, TPINS8[i], 0.18); xa, xb, top, bot = G[k]; c.save(); c.translate((xa + xb) / 2, top + 20); c.scale(kk, kk); pin(c, 0, 0); c.restore()
    fade = 1 - lin(t, TFADE, TFADE + 0.3)
    # $1,232 goes in
    ka = 1 - lin(t, TSIMPLE - 0.35, TSIMPLE - 0.05); kg = E("io", (t - T1232) / 0.9) if t >= T1232 else 0.0
    if kg > 0 and ka > 0:
        c.saveLayerAlpha(None, int(255 * ka)); bracket(c, SX0 - 4, G["st"][1] + 4, BRY, kg); ks = stamp(t, TDOL15 - 0.25, 0.16, 1.5)
        if ks > 0: L(c, "$1,232", SX0 + 80, LAB1, 38, NAVY, ELITE, None, "c", sc=ks)
        K.wipe(c, "goes in", SX0 + 170, LAB1 - 1, 32, LORA_I, 600, lin(t, TGOES, TGOES + 0.35)); c.restore()
    # the simple version: Fig. 1's net pay, as a ghost over this strip
    kh = lin(t, TSIMPLE, TSIMPLE + 0.75) if t >= TSIMPLE else 0.0; ko = 1 - lin(t, CE("c16") - 0.05, CE("c16") + 0.3)
    if kh > 0 and ko > 0:
        c.saveLayerAlpha(None, int(255 * ko)); x0g, x1g = SX0 - 9, SX0 - 9 + (XGH + 13 - SX0) * kh; c.save(); c.clipRect(R(x0g - 6, SY8 - 40, x1g, SY8 + SH8 + 24))
        gp = 7 * dmp(t - T1033B - 0.35, 2.4, 0.25) + 6 * dmp(t - TTHAT16, 2.4, 0.25); c.drawRect(R(x0g - gp, SY8 - 27 - gp, XGH + 4 + gp, SY8 + SH8 + 11 + gp), S(CORAL, 6 + 0.5 * gp, dash=(14, 10))); c.restore()
        K.wipe(c, "the simple version, Fig. 1:", XGH - 196, LAB1 - 1, 28, LORA_I, 600, lin(t, TSAID - 0.15, TSAID + 0.35), anchor="r", col=CORAL); ks = stamp(t, T1033B - 0.3, 0.16, 1.5)
        if ks > 0: L(c, "≈ $1,033", XGH - 92, LAB1, 36, NAVY, ELITE, None, "c", sc=ks)
        c.restore()
    # what never arrives, and whose it still is
    xn0, xn1 = G8["k401"][0] - 5, G8["st"][1] + 5; xo1 = G8["health"][1] + 5; xt0 = G8["ss"][0] - 5; kb = E("io", (t - T285A) / (T285B + 0.3 - T285A)) if t >= T285A else 0.0; split = lin(t, TAB17, TAB17 + 0.3)
    if kb > 0 and fade > 0:
        c.saveLayerAlpha(None, int(255 * fade))
        if split < 1: c.saveLayerAlpha(None, int(255 * (1 - split))); bracket(c, xn0, xn1, BRY, kb); c.restore()
        if split < 1:
            v = int(round(cnt(t, T285A, TDOL17 - 0.1, 0.0, GAP))); ks = pop(t, T285A, 0.2) * (stamp(t, TDOL17 - 0.1, 0.16, 1.4) if t >= TDOL17 - 0.1 else 1.0)
            L(c, f"≈ ${v}", (xn0 + xn1) / 2 - 92, LAB1, 36, NAVY, ELITE, None, "c", sc=ks, a=1 - split); K.wipe(c, "never arrive", (xn0 + xn1) / 2 - 8, LAB1 - 1, 30, LORA_I, 600, lin(t, TNEVER, TNEVER + 0.4), a=1 - split)
        k1 = E("io", (t - T101A) / 0.4) if t >= T101A else 0.0; bracket(c, xn0, xo1, BRY, k1, PLUM, 5, tick=LAB1 - LAB2 + 22)
        if t >= T101B - 0.15:
            ks = stamp(t, T101B - 0.15, 0.16, 1.5); L(c, "≈ $101", xo1 - 16 - 54, LAB2, 36, NAVY, ELITE, None, "c", sc=ks)
            K.wipe(c, "still work for the owner:", xo1 - 16 - 126, LAB2 - 1, 29, LORA_I, 600, lin(t, T101B + 0.25, T101B + 0.8), anchor="r", col=PLUM)
        k2 = E("io", (t - TOTHER17) / 0.4) if t >= TOTHER17 else 0.0; bracket(c, xt0, xn1, BRY, k2, CORAL, 5)
        if t >= T184B - 0.2:
            ks = stamp(t, T184B - 0.2, 0.16, 1.5); L(c, "≈ $184", xt0 + 62, LAB1, 36, NAVY, ELITE, None, "c", sc=ks); K.wipe(c, "taxes", xt0 + 134, LAB1 - 1, 30, LORA_I, 600, lin(t, TTAXES, TTAXES + 0.3), col=CORAL)
        c.restore()
    # the legend: one row per cut
    for k, n, nm, amt in ROWS8:
        xa, xb, top, bot = G[k]; cxk = (xa + xb) / 2; y = ROWY8[k]; kl = E("io", (t - TROW[k]) / 0.35) if t >= TROW[k] else 0.0
        K.leader(c, [(cxk, bot - 20), (cxk, y), (TX1 + 12, y)], kl); kd = pop(t, TROW[k] + 0.25, 0.2) * (1 + 0.45 * dmp(t - TDOT8[n - 1], 3.2, 0.3))
        K.numdot(c, TX0, y, n, kd); K.wipe(c, nm, TX0 + 34, y - 2, 28, LORA, 600, lin(t, TROW[k] + 0.3, TROW[k] + 0.6)); ka_ = stamp(t, TAMT[k], 0.16, 1.5)
        if ka_ > 0: L(c, amt, TX1, y, 31, NAVY, ELITE, None, "r", sc=ka_)
    kl = E("io", (t - TAB15) / 0.4) if t >= TAB15 else 0.0
    K.leader(c, [(NPX, SY8 + SH8 - 22), (NPX, NETY - 22)], kl); K.numdot(c, NPX, NETY, 1, pop(t, TAB15 + 0.3, 0.2) * (1 + 0.45 * dmp(t - TDOT8[0], 3.2, 0.3)))
    K.wipe(c, "Net pay", NPX + 36, NETY - 2, 36, LORA, 600, lin(t, TAB15 + 0.35, TAB15 + 0.65))
    if t >= T947A:
        v = int(round(cnt(t, T947A, T947B + 0.4, 0.0, NET))); ks = pop(t, T947A, 0.2) * (stamp(t, T947B + 0.4, 0.16, 1.35) if t >= T947B + 0.4 else 1.0); L(c, f"≈ ${v}", NPX + 36, NETY + 48, 42, NAVY, ELITE, None, "l", sc=ks)
    L(c, "reaches the bank", NPX + 36, NETY + 92, 25, NAVY, LORA_I, 500, "l", a=0.8 * lin(t, TREACH, TREACH + 0.4), sc=1 + 0.1 * dmp(t - TBANK, 3.0, 0.3))
    L(c, "Sources: BLS · SSA · IRS · U.S. Dept. of Labor · state tax agencies — opened 3–6 Dec 2026", PCX, PY1 - 40, 22, NAVY, LORA_I, 500, a=0.7)
    c.restore()
def s_plate(c, t):
    ground(c); sheet8(c, t); wr, fn = stick8(t)
    note_draw(c, NOTE5, NOTE5_SZ, NOTE5_XY, NOTE5_ROT, lin(t, TN50, TN51) if t >= TN50 else 0.0)
    if t >= TL50: K.pencil_part(c, UL5, UL5B, lin(t, TL50, TL51))
    walt15(c, K.WBX, K.WBY, K.WBS, A.params(t, fat=0.80, bills=2, armL=wr, held=(-1, fn), facing=-1))
    if TP5 <= t < TL51 + 0.42: the_pencil(c, pencil5(t), -36, 640)

# ================================================================== 5. RECEIPT No. 1
TS6 = CUT[4]; TREC = WT("c19", "receipt") - 0.05; TEVERY19 = WT("c19", "every") - 0.05; TWHERE = WT("c19", "where") - 0.05; TFROM = WT("c19", "from")
TNEXT = WT("c20", "next") - 0.05; TANAT = WT("c20", "anatomy") - 0.08; TTAXR = WT("c20", "tax") - 0.08; TLAST = WT("c20", "last") - 0.05; TAVG = WT("c20", "average") - 0.05; T34A = WT("c20", "thirty-four") - 0.05; T34D = WT("c20", "dollars")
RCX0, RCX1, RY1 = 900.0, 1690.0, 918.0; RC = (RCX0 + RCX1) / 2; W6X, W6Y, W6S = 480.0, 890.0, 0.9
ITEMS = [("GROSS PAY, 1 WEEK", f"${GROSS:,.2f}", "BLS · USDL-26-1604 · median, full-time, Q3 2026"), ("401(K), 5% · EXAMPLE RATE", f"−${K401:.2f}", "IRS · Topic 424 · income tax waits"),
         ("HEALTH INSURANCE", f"−${HEALTH:.2f}", "BLS · medical care premiums, March 2026"), ("SOCIAL SECURITY 6.2%", f"−${SS:.2f}", "SSA · contribution and benefit base, 2027"),
         ("MEDICARE 1.45%", f"−${MED:.2f}", "IRS · Topic 751"), ("FEDERAL INCOME TAX", f"−${FED:.2f}", "IRS · IR-2026-133 · Pub. 15-T method · 2027"),
         ("STATE INCOME TAX, TEXAS", f"${STATE:.2f}", "Tax Foundation · state income tax rates, 2026"), ("APRIL: STILL OWED", f"${DIFF0:.2f}", f"IRS · IR-2026-133 · ${TAX0:,.2f} − ${TAKEN0:,.2f} taken")]
RL = []                                                                              # the receipt, line by line: (y, time it prints, kind, payload)
_y = 40; RL.append((_y, TS6 + 0.10, "c", ("WALLET ANATOMY", 46, 1.0))); _y += 47; RL.append((_y, TS6 + 0.26, "c", ("RECEIPT No. 1", 30, 1.0))); _y += 35; RL.append((_y, TS6 + 0.42, "c", ("THE ANATOMY OF A PAYCHECK", 26, 1.0))); _y += 25; RL.append((_y, TS6 + 0.56, "rule", None)); _y += 33
TIT = [TEVERY19 - 0.42 + 0.3 * i for i in range(len(ITEMS))]
for _i, (_nm, _amt, _src) in enumerate(ITEMS): RL.append((_y, TIT[_i], "item", (_nm, _amt))); RL.append((_y + 30, TIT[_i] + 0.12, "src", _src)); _y += 59
_y -= 6; TTOT = TIT[-1] + 0.4; RL.append((_y, TTOT - 0.1, "rule", None)); _y += 36; RL.append((_y, TTOT, "tot", ("NET PAY, TO THE BANK", f"${NET:.2f}"))); _y += 38; RL.append((_y, TTOT + 0.22, "sub", ("52 PAYDAYS LIKE THIS · TAXES", f"−${Y_TAX:,.2f}")))
_y += 26; RL.append((_y, TTOT + 0.36, "rule", None)); _y += 30; RL.append((_y, TTOT + 0.46, "c", ("EVERY NUMBER OPENED AT ITS SOURCE", 23, 1.0))); _y += 29; RL.append((_y, TTOT + 0.58, "c", ("3–6 DEC 2026 · DRAWN IN CODE", 23, 1.0)))
_y += 29; RL.append((_y, TTOT + 0.70, "c", ("SIMPLIFIED EXAMPLE · NOT TAX ADVICE", 23, 0.75))); _y += 38; BARY = _y; assert BARY + 22 < RY1 - 8, BARY; TBAR = TTOT + 0.84; TSTAMP6 = CE("c20") + 0.4
def paper_y(t):
    """how far the paper has come down: a little past the last line printed"""
    y = 0.0
    for ly, lt, kind, pl in RL:
        if t >= lt: y = max(y, ly + 26 + 14 * E("out", (t - lt) / 0.12))
    if t >= TBAR: y = max(y, RY1 * E("out", (t - TBAR) / 0.2) if t < TBAR + 0.2 else RY1)
    return min(RY1, y)
def receipt(c, t):
    yb = paper_y(t)
    if yb <= 0: return
    c.save(); c.translate(RC, 500); c.rotate(1.3); c.translate(-RC, -500)
    sh = skia.Path(); sh.moveTo(RCX0 + 14, -60); sh.lineTo(RCX1 + 14, -60); sh.lineTo(RCX1 + 14, yb + 16)
    for x, y in reversed(zig(RCX0 + 14, RCX1 + 14, yb + 16)): sh.lineTo(x, y)
    sh.close(); c.drawPath(sh, F(NAVY, 40)); pp = skia.Path(); pp.moveTo(RCX0, -60); pp.lineTo(RCX1, -60); pp.lineTo(RCX1, yb)
    for x, y in reversed(zig(RCX0, RCX1, yb)): pp.lineTo(x, y)
    pp.close(); c.drawPath(pp, F(WHITE)); c.drawPath(pp, S(NAVY, 5)); c.save(); c.clipPath(pp, True)
    for ly, lt, kind, pl in RL:
        if t < lt: continue
        k = lin(t, lt, lt + 0.14)
        if kind == "c": K.wipe(c, pl[0], RC - T(pl[0], pl[1], NAVY, ELITE).width() / 2, ly, pl[1], ELITE, None, k, a=pl[2])
        elif kind == "rule": c.drawLine(RCX0 + 40, ly, RCX0 + 40 + (RCX1 - RCX0 - 80) * k, ly, S(NAVY, 3, dash=(10, 9)))
        elif kind == "item": K.wipe(c, pl[0], RCX0 + 44, ly, 31, ELITE, None, k); L(c, pl[1], RCX1 - 44, ly, 31, NAVY, ELITE, None, "r", a=lin(t, lt + 0.08, lt + 0.16))
        elif kind == "src": K.wipe(c, pl, RCX0 + 74, ly, 22, ELITE, None, k, a=0.66)
        elif kind == "tot": K.wipe(c, pl[0], RCX0 + 44, ly, 37, ELITE, None, k); L(c, pl[1], RCX1 - 44, ly, 37, NAVY, ELITE, None, "r", sc=stamp(t, lt + 0.1, 0.14, 1.3) if t >= lt + 0.1 else 0.0)
        elif kind == "sub": K.wipe(c, pl[0], RCX0 + 44, ly, 25, ELITE, None, k, a=0.8); L(c, pl[1], RCX1 - 44, ly, 25, NAVY, ELITE, None, "r", a=0.8 * lin(t, lt + 0.08, lt + 0.16))
    if t >= TBAR:
        for i in range(26):                                                         # the barcode is the episode number
            if t >= TBAR + 0.012 * i: bw_ = 3 + ((i * 7 + 1) % 4) * 3; c.drawRect(R(RCX0 + 60 + i * 14, BARY - 22, RCX0 + 60 + i * 14 + bw_, BARY + 22), F(NAVY))
    c.restore()
    if t >= TSTAMP6:
        ks = 0.92 * stamp(t, TSTAMP6, 0.16, 2.0); c.save(); c.translate(RCX1 - 150, BARY + 6); c.rotate(-7); c.scale(ks, ks); c.drawRRect(RR(-104, -32, 104, 32, 10), F(WHITE, 200)); c.drawRRect(RR(-104, -32, 104, 32, 10), S(CORAL, 7, 235)); label(c, "CHECKED", 0, 0, 36, CORAL, 900, a=0.95); c.restore()
    c.restore()
def s_receipt(c, t):
    ground(c); receipt(c, t)
    kn = pop(t, TNEXT, 0.22)
    if kn > 0: plate(c, "NEXT", W6X, 138, 26, TEAL, CREAM, kn, -3, pad=13)
    ks = stamp(t, TANAT, 0.18)
    if ks > 0: plate(c, "THE ANATOMY OF", W6X, 205, 36, NAVY, CREAM, ks, -2, pad=16)
    ks = stamp(t, TTAXR, 0.18)
    if ks > 0: plate(c, "A TAX REFUND", W6X, 288, 54, CORAL, CREAM, ks, -2, pad=20)
    if t >= TAVG:
        v = int(round(cnt(t, T34A, T34D, 0.0, AVG_REFUND), -2)); ka = pop(t, TAVG, 0.22) * (stamp(t, T34D, 0.16, 1.4) if t >= T34D else 1.0)
        plate(c, f"≈ ${v:,}", 196, 520, 44, GOLD, NAVY, ka, -3, pad=17); K.wipe(c, "average refund,", 86, 590, 25, LORA_I, 700, lin(t, TAVG + 0.1, TAVG + 0.5)); K.wipe(c, "last filing season", 86, 622, 25, LORA_I, 700, lin(t, TAVG + 0.4, TAVG + 0.8))
    walt15(c, W6X, W6Y, W6S, A.params(t, fat=0.80, bills=2))

# ================================================================== Walt's acting
CHEEK_L, CHEEK_R = (-100, -212), (100, -212); UP_L, UP_R = (-150, -396), (150, -396); SHR_L, SHR_R = (-232, -150), (232, -150)
A = Actor("surprised", (0.9, -0.1), (-215, -255), HOLD1)
A.cut(0.0, "surprised", (0.9, -0.1), 0.4, 0.4, (-215, -255), HOLD1)
A.kick("sway", 0.1, -5).kick("tab", 0.1, 5); A.arms(0.35, L=(-232, -285), dur=0.25); A.arms(0.6, L=(-205, -230), dur=0.2)
A.kick("sq", TREL, 1.4).kick("sway", TREL, 6).kick("tab", TREL, -6).kick("lift", TREL, -6); A.arms(TREL + 0.02, L=(-236, -200), R=(236, -210), dur=0.22, ez="out"); A.face(TREL + 0.1, "worried", 0.22, br=0.8); A.look.to(TREL + 0.05, (0.95, 0.05), 0.2, "io")
A.arms(TIN + 0.25, L=REST_L, R=REST_R, dur=0.45); A.kick("sq", TIN + 0.05, -0.8); A.look.to(TIN + 0.1, (0.95, -0.7), 0.14, "out"); A.face(TIN + 0.3, "neutral", 0.3, br=0.5); A.turn.to(TIN + 0.3, 0.4, 0.4); A.kick("tab", WT("c1", "tax"), 3)
for _i, _x in enumerate(TLAB1): A.look.to(_x, (0.95, -0.85 + 0.22 * _i), 0.12, "out"); A.kick("sq", _x + 0.12, 0.9 if _i < 2 else 1.2).kick("tab", _x + 0.12, 3).kick("lift", _x + 0.12, -4)
A.arms(TLAB1[1] - 0.1, L=HIP_L, R=HIP_R, dur=0.4); A.face(TLAB1[2] + 0.1, "think", 0.3); A.arms(TGUESS - 0.35, L=REST_L, R=REST_R, dur=0.35)
A.arms(TQ + 0.05, L=SHR_L, R=SHR_R, dur=0.4); A.kick("sq", TQ + 0.2, 1.1).kick("lift", TQ + 0.2, -5); A.face(TQ + 0.1, "think", 0.25, br=0.8); A.kick("sq", TQ + 0.9, 0.9).kick("tab", TQ + 0.9, 3); A.arms(TCOUNTS - 0.3, L=REST_L, R=REST_R, dur=0.4)
A.look.to(TGUESS - 0.1, (-0.98, 0.05), 0.14, "out"); A.turn.to(TGUESS, -0.4, 0.4); A.face(TGUESS + 0.2, "think", 0.3); A.look.to(TGUESS + 0.3, (-0.75, 0.3), 0.9, "io")
A.look.to(TCOUNTS - 0.05, (-0.98, 0.1), 0.14, "out"); A.look.to(TCOUNTS + 0.1, (-0.7, 0.3), THAPP + 0.3 - TCOUNTS, "io"); A.face(TCOUNTS + 0.5, "happy", 0.3)
for _i in range(4): A.kick("tab", TCOUNTS + 0.2 + 0.4 * _i, 2.2)
A.kick("sq", THAPP + 0.5, 1.0).kick("lift", THAPP + 0.5, -5); A.face(THAPP + 0.5, "aha", 0.22); A.look.to(THAPP + 0.4, (-0.85, -0.6), 0.14, "out")
A.pdirL.to(TSTAIRS - 0.5, 186.0, 0.01); A.arms(TSTAIRS - 0.4, L=(-225, -205), dur=0.4); A.gesture(TSTAIRS - 0.2, "pointL", 1.0); A.look.to(TSTAIRS - 0.3, (-0.98, -0.05), 0.14, "out"); A.face(TSTAIRS, "neutral", 0.3, br=0.5)
for _j in range(3): A.kick("sq", TSTAIRS + 0.3 * _j + 0.35, 0.6)
A.gesture(T48A - 0.25, "pointL", 0.0, 0.2); A.arms(T48A - 0.15, L=REST_L, dur=0.4); A.look.to(T48A - 0.05, (0.95, -0.75), 0.14, "out"); A.turn.to(T48A, 0.4, 0.4); A.face(T48A + 0.3, "think", 0.3)
A.kick("sq", TDOL3 + 0.25, -1.0).kick("lift", TDOL3 + 0.25, -5); A.face(TDOL3 + 0.3, "worried", 0.25, br=0.7); A.look.to(TWHOLE, (0.95, -0.8), 0.14, "out"); A.kick("tab", TWHOLE + 0.1, 3)
A.look.to(TALR4 - 0.1, (-0.98, 0.3), 0.14, "out"); A.turn.to(TALR4, -0.35, 0.4); A.look.to(TALR4 + 0.1, (-0.7, 0.5), THUN4 + 0.2 - TALR4, "io"); A.face(TALR4 + 0.2, "worried", 0.25, br=0.5)
for _i in range(5): A.kick("lift", TALR4 + 0.15 + 0.3 * _i, -3.5).kick("tab", TALR4 + 0.15 + 0.3 * _i, 2.5)
for _i in range(4): A.kick("tab", TONE4 + 0.3 + 0.3 * _i, 2.6).kick("sq", TONE4 + 0.3 + 0.3 * _i, -0.5)
A.look.to(TONE4 + 0.2, (-0.98, 0.45), 0.12, "out"); A.look.to(TONE4 + 0.3, (-0.72, 0.5), TTIME + 0.3 - TONE4, "lin")
A.look.to(THUN4 + 0.3, (0.95, -0.6), 0.14, "out"); A.turn.to(THUN4 + 0.3, 0.4, 0.4); A.kick("sq", THUN4 + 0.45, 0.8); A.face(THUN4 + 0.5, "think", 0.3)
A.turn.to(TONE4, -0.3, 0.4); A.arms(TONE4 + 0.1, L=CHEEK_L, R=CHEEK_R, dur=0.4, ez="out"); A.face(TONE4 + 0.2, "worried", 0.25, br=0.8); A.arms(TTIME + 0.5, L=REST_L, R=REST_R, dur=0.45)
A.look.to(T52 - 0.1, (-0.98, 0.1), 0.14, "out"); A.look.to(T52 + 0.05, (-0.7, 0.25), 0.7, "io"); A.face(T52 + 0.2, "neutral", 0.3, br=0.4); A.kick("sq", TALIKE + 0.1, 0.7)
A.look.to(TGUESS5, (0.95, -0.45), 0.14, "out"); A.turn.to(TGUESS5, 0.4, 0.4); A.face(TPERF + 0.05, "aha", 0.22); A.kick("sq", TPERF + 0.05, 1.2).kick("lift", TPERF + 0.05, -6)
A.look.to(TNOTH1 + 0.1, (0.95, 0.35), 0.14, "out"); A.face(TNOTH1 + 0.3, "think", 0.3); A.kick("sq", TNOTH1 + 0.35, -0.7); A.look.to(TBACK5 + 0.2, (0.99, 0.45), 0.3, "io")
A.look.to(TOWED5 + 0.25, (0.0, 0.05), 0.14, "out"); A.turn.to(TOWED5 + 0.25, 0.0, 0.4); A.arms(TOWED5 + 0.25, L=SHR_L, R=SHR_R, dur=0.4); A.face(TOWED5 + 0.3, "neutral", 0.3, br=0.8); A.kick("sq", TOWED5 + 0.4, 0.9)
# a month off
A.cut(CUT[1], "neutral", (-0.9, 0.1), -0.3, 0.2)
A.look.to(TAWAY, (-0.98, 0.2), 0.14, "out"); A.face(TAWAY + 0.15, "surprised", 0.16, br=0.5); A.kick("sq", TAWAY + 0.15, -0.9).kick("lift", TAWAY + 0.15, -5); A.look.to(TOUT6 + 0.1, (-0.9, 0.75), 0.35, "io"); A.face(TOUT6 + 0.3, "worried", 0.3, br=0.8)
A.look.to(TCLOSE6 + 0.1, (-0.9, 0.1), 0.4, "io"); A.kick("sway", TCLOSE6 + 0.45, -3); A.kick("sq", TCLOSE6 + 0.6, 0.7); A.look.to(TCLOSE6 + 0.55, (-0.85, -0.6), 0.14, "out")
A.look.to(TPAYR7, (-0.95, 0.35), 0.14, "out"); A.face(TPAYR7 + 0.2, "think", 0.3); A.look.to(TOTHER7, (-0.98, 0.4), 0.14, "out"); A.look.to(TOTHER7 + 0.1, (-0.7, 0.5), 0.7, "io")
A.look.to(T48C + 0.75, (0.95, -0.65), 0.14, "out"); A.turn.to(T48C + 0.75, 0.4, 0.4); A.kick("sq", TPCH7 + 0.3, 0.7)
A.look.to(TALL7, (-0.9, -0.1), 0.14, "out"); A.turn.to(TALL7, -0.4, 0.4); A.face(TALL7 + 0.2, "surprised", 0.18, br=0.4); A.kick("sq", TALL7 + 0.2, -0.8); A.pdirL.to(TALL7 - 0.2, 190.0, 0.01); A.arms(TALL7 + 0.1, L=(-222, -215), dur=0.4); A.gesture(TALL7 + 0.3, "pointL", 1.0)
A.gesture(TCOM7 + 0.1, "pointL", 0.0, 0.2); A.arms(TCOM7 + 0.2, L=REST_L, dur=0.4); A.look.to(T52C + 0.6, (0.95, -0.8), 0.14, "out"); A.turn.to(T52C + 0.6, 0.4, 0.4); A.kick("sq", TCOM7 + 0.3, 0.7)
A.face(TTOO, "surprised", 0.16, br=0.6); A.kick("sq", TMUCH, -1.1).kick("lift", TMUCH, -6); A.arms(TMUCH, L=SHR_L, R=SHR_R, dur=0.35)
A.look.to(T170A, (0.95, -0.45), 0.14, "out"); A.face(T170A + 0.3, "happy", 0.3)
for _i in range(3): A.kick("tab", T170A + 0.3 * _i, 2.4)
A.kick("sq", T170D, 1.2).kick("lift", T170D, -6); A.face(T170D, "joy", 0.22); A.arms(T170D + 0.3, L=REST_L, R=REST_R, dur=0.4)
A.look.to(TCOMES7 + 0.05, (0.95, 0.4), 0.14, "out"); A.face(TCOMES7 + 0.2, "aha", 0.2); A.arms(TBACK7 - 0.1, L=(-215, -300), R=(215, -300), dur=0.4, ez="out"); A.look.to(TFLY[0] + 0.1, (0.3, -0.98), 0.4, "io")
for _x in TARR: A.kick("sq", _x, 1.3).kick("lift", _x, -7).kick("tab", _x, 4)
A.face(TARR[0], "joy", 0.2); A.arms(TARR[1] + 0.25, L=REST_L, R=REST_R, dur=0.45); A.look.to(TARR[1] + 0.2, (0.0, -0.9), 0.14, "out"); A.turn.to(TARR[1] + 0.2, 0.0, 0.4)
A.look.to(TREF8, (0.95, -0.4), 0.14, "out"); A.turn.to(TREF8, 0.4, 0.4); A.face(TREF8 + 0.1, "happy", 0.25); A.kick("sq", TREF8 + 0.05, 0.9)
A.look.to(TGIFT, (0.0, -0.95), 0.14, "out"); A.turn.to(TGIFT, 0.0, 0.4); A.face(TGIFT + 0.1, "think", 0.3, br=0.5); A.kick("lift", TOWN8, -7).kick("sq", TOWN8, 0.8); A.face(TOWN8 + 0.1, "aha", 0.22)
A.arms(THOME - 0.1, L=CHEEK_L, R=CHEEK_R, dur=0.4, ez="out"); A.face(THOME, "joy", 0.22); A.kick("sq", THOME + 0.1, 1.2).kick("lift", THOME + 0.1, -5); A.look.to(THOME, (0.0, 0.0), 0.14, "out")
A.look.to(TN20 - 0.05, (-0.98, -0.8), 0.14, "out"); A.turn.to(TN20, -0.4, 0.4); A.face(TN20 + 0.2, "surprised", 0.2, br=0.5); A.arms(TN20 + 0.1, L=REST_L, R=REST_R, dur=0.45); A.look.to(TN20 + 0.1, (-0.8, -0.9), TN21 - TN20, "io")
A.look.to(TL20 + 0.05, (-0.5, -0.98), TL21 - TL20, "io"); A.look.to(TL21 + 0.05, (0.0, -1.0), 0.14, "out"); A.turn.to(TL21, 0.0, 0.4); A.face(TL21, "happy", 0.25); A.kick("sq", TL21 + 0.1, 0.9).kick("lift", TL21 + 0.1, -7)
A.look.to(TL21 + 0.4, (0.0, 0.05), 0.14, "out"); A.turn.to(TL21 + 0.4, 0.0, 0.4); A.arms(TL21 + 0.35, L=SHR_L, R=SHR_R, dur=0.4); A.face(TL21 + 0.4, "joy", 0.22)
# the weekend job
A.cut(CUT[2], "neutral", (0.3, -0.3), 0.0, 0.0)
A.look.to(TADD - 0.05, (-0.9, -0.95), 0.14, "out"); A.turn.to(TADD, -0.4, 0.4); A.look.to(TADD + 0.1, (-0.95, -0.85), 0.4, "io"); A.face(TADD + 0.3, "surprised", 0.18, br=0.4); A.kick("sq", TADD + 0.45, 0.8)
A.face(TWKND + 0.2, "happy", 0.3); A.look.to(T150A, (-0.85, -0.85), 0.14, "out")
for _i in range(3): A.kick("tab", T150A + 0.28 * _i, 2.4)
A.kick("sq", T150D, 1.0).kick("lift", T150D, -5); A.face(T150D, "joy", 0.22); A.arms(TPB[0], L=(-215, -300), R=(215, -300), dur=0.4, ez="out"); A.look.to(TPB[0] + 0.1, (-0.2, -0.98), 0.4, "io")
A.kick("sq", TPB[1], 1.3).kick("lift", TPB[1], -7).kick("tab", TPB[1], 4); A.arms(TPB[1] + 0.3, L=REST_L, R=REST_R, dur=0.45)
A.look.to(TITS, (-0.95, -0.8), 0.14, "out"); A.face(TITS + 0.2, "think", 0.3); A.kick("sq", TGUESSES + 0.45, 0.7); A.look.to(TASIF, (-0.98, -0.75), 0.14, "out"); A.kick("tab", TONLY + 0.1, 3)
A.pdirL.to(TONLY - 0.4, 215.0, 0.01); A.arms(TONLY - 0.3, L=(-215, -300), dur=0.4); A.gesture(TONLY - 0.1, "pointL", 1.0); A.gesture(TSO10 - 0.1, "pointL", 0.0, 0.2); A.arms(TSO10, L=REST_L, dur=0.4)
A.face(TNO10 + 0.05, "aha", 0.22); A.kick("sq", TNO10 + 0.05, 1.2).kick("lift", TNO10 + 0.05, -6); A.look.to(TTAX10, (0.95, -0.6), 0.14, "out"); A.turn.to(TTAX10, 0.4, 0.4); A.face(TTAX10 + 0.3, "happy", 0.3); A.kick("sq", TALL10, 0.7)
A.look.to(TRET11, (0.9, -0.8), 0.14, "out"); A.face(TRET11 + 0.2, "neutral", 0.3, br=0.4); A.look.to(TBOTH, (-0.95, -0.8), 0.14, "out"); A.turn.to(TBOTH, -0.4, 0.4); A.look.to(TBOTH + 0.12, (-0.95, 0.1), 0.45, "io")
A.kick("sq", TLAND, -0.9).kick("sway", TLAND, 3); A.face(TLAND + 0.05, "surprised", 0.16, br=0.5); A.look.to(TCLIMB + 0.1, (-0.95, -0.2), 0.14, "out"); A.face(TSTAIRS11, "worried", 0.25, br=0.6)
A.look.to(TSTAIRS11 + 0.2, (0.95, -0.8), 0.14, "out"); A.turn.to(TSTAIRS11 + 0.2, 0.4, 0.4); A.kick("sq", TSTAIRS11 + 0.75, -0.8); A.look.to(T940A, (0.95, -0.45), 0.14, "out")
for _i in range(3): A.kick("tab", T940A + 0.3 * _i, -2.4)
A.kick("sq", T940D, -1.3).kick("lift", T940D, -7); A.face(T940D, "surprised", 0.16, br=0.7); A.arms(T940D + 0.05, L=CHEEK_L, R=CHEEK_R, dur=0.35, ez="out"); A.tremble.to(T940D + 0.3, 0.7, 0.2)
A.look.to(TGRAB - 0.42, (0.15, -0.98), 0.14, "out"); A.turn.to(TGRAB - 0.4, 0.0, 0.35); A.face(TGRAB - 0.3, "worried", 0.22, br=0.9); A.arms(TGRAB - 0.3, L=(-140, -166), R=(140, -166), dur=0.3)
A.kick("sq", TGRAB + 0.1, -1.4).kick("lift", TGRAB + 0.1, 9).kick("sway", TGRAB + 0.1, 5); A.tremble.to(TGRAB + 0.1, 0.0, 0.2)
A.look.to(TTOSS + 0.05, (0.4, -0.95), 0.12, "out"); A.look.to(TTOSS + 0.15, (0.95, 0.3), TDROP - TTOSS, "io"); A.turn.to(TTOSS + 0.2, 0.4, 0.4); A.arms(TSHUT + 0.2, L=REST_L, R=REST_R, dur=0.45); A.kick("sq", TSHUT + 0.3, -0.7)
A.look.to(TREF12 - 0.05, (-0.95, -0.85), 0.14, "out"); A.turn.to(TREF12, -0.4, 0.4); A.face(TREF12 + 0.1, "happy", 0.25); A.kick("sq", TREF12 + 0.05, 0.8); A.look.to(TBILL12, (-0.95, -0.7), 0.12, "out"); A.kick("sq", TBILL12 + 0.05, -0.8); A.face(TBILL12 + 0.1, "worried", 0.22, br=0.5)
A.look.to(TTAX12 + 0.3, (-0.98, -0.05), 0.14, "out"); A.turn.to(TTAX12 + 0.3, -0.4, 0.4); A.pdirL.to(TSTAIRS12 - 0.5, 186.0, 0.01); A.arms(TSTAIRS12 - 0.4, L=(-200, -215), dur=0.4); A.gesture(TSTAIRS12 - 0.2, "pointL", 1.0); A.face(TSTAIRS12, "think", 0.3); A.kick("sq", TSTAIRS12 + 0.1, 0.8)
A.gesture(TAPR12 - 0.2, "pointL", 0.0, 0.2); A.arms(TAPR12 - 0.1, L=REST_L, dur=0.4); A.look.to(TAPR12, (0.95, -0.45), 0.14, "out"); A.turn.to(TAPR12, 0.4, 0.4)
A.look.to(TDIFF12 + 0.3, (0.0, 0.05), 0.14, "out"); A.turn.to(TDIFF12 + 0.3, 0.0, 0.4); A.arms(TDIFF12 + 0.3, L=SHR_L, R=SHR_R, dur=0.4); A.face(TDIFF12 + 0.35, "neutral", 0.3, br=0.8); A.kick("sq", TDIFF12 + 0.45, 0.9)
A.arms(TGUESS13 - 0.1, L=REST_L, R=REST_R, dur=0.4); A.look.to(TGUESS13, (-0.95, -0.8), 0.14, "out"); A.turn.to(TGUESS13, -0.4, 0.4); A.face(TCARD + 0.3, "surprised", 0.18, br=0.4); A.kick("sq", TCARD + 0.45, 0.8)
A.face(TCHANGED + 0.1, "think", 0.3); A.look.to(TNEW13, (-0.95, -0.7), 0.14, "out"); A.look.to(TNEW13 + 0.3, (-0.95, 0.4), 0.4, "io")
for _i in range(3): A.kick("lift", TNEW13 + 0.24 * _i, -3.5).kick("tab", TNEW13 + 0.24 * _i, 2.4)
A.look.to(TFOUR13 + 0.1, (0.95, -0.45), 0.14, "out"); A.turn.to(TFOUR13 + 0.1, 0.4, 0.4); A.face(TZERO, "aha", 0.2); A.kick("sq", TZERO, 1.1).kick("lift", TZERO, -5)
# the plate
A.cut(CUT[3], "happy", (-0.75, -0.75), -0.5, 0.3, REST_L, (160, -62)); A.look.to(CUT[3] + 0.3, (-0.8, -0.1), 0.25, "io"); A.kick("sq", CUT[3] + 0.47, 0.9).kick("lift", CUT[3] + 0.47, -6); A.brow.to(CUT[3] + 0.6, 0.0, 0.3)
A.face(TONEP, "joy", 0.2); A.kick("sq", TONEP, 0.7); A.face(TEVERY14 - 0.2, "think", 0.3); A.look.to(TEVERY14 - 0.1, (-0.9, -0.3), 0.14, "out"); A.face(TSEP + 0.15, "aha", 0.22); A.kick("sq", TSEP + 0.1, -0.7)
for _i in range(6): A.kick("tab", TSEP + 0.3 + 0.13 * _i, 2.0)
A.face(T1232, "neutral", 0.3, br=0.4); A.look.to(T1232, (-0.95, -0.45), 0.14, "out"); A.kick("sq", TDOL15 - 0.25, 0.7); A.look.to(TAB15, (-0.95, 0.25), 0.14, "out")
for _i in range(3): A.kick("tab", T947A + 0.3 * _i, 2.2)
A.face(T947B + 0.4, "happy", 0.25); A.kick("sq", T947B + 0.4, 1.0).kick("lift", T947B + 0.4, -5); A.look.to(TREACH + 0.1, (-0.98, 0.5), 0.14, "out"); A.kick("sq", TBANK, 1.1).kick("lift", TBANK, -6).kick("tab", TBANK, 4); A.face(TBANK, "joy", 0.2); A.look.to(TBANK + 0.5, (-0.6, 0.0), 0.14, "out"); A.face(TBANK + 0.7, "happy", 0.3)
A.look.to(TSIMPLE, (-0.9, -0.3), 0.14, "out"); A.face(TSIMPLE + 0.2, "think", 0.3); A.kick("sq", T1033B - 0.3, 0.8); A.face(T1033B - 0.2, "surprised", 0.18, br=0.4)
A.look.to(T1033B + 0.3, (-0.6, -0.5), 0.14, "out"); A.kick("sq", T1033B + 0.4, -0.8).kick("tab", T1033B + 0.4, 3); A.look.to(TTHAT16 - 0.1, (-0.9, 0.1), 0.14, "out"); A.kick("sq", TTHAT16 + 0.05, 0.8); A.face(TBEF, "neutral", 0.3, br=0.5); A.kick("sq", TKAY16, 0.7); A.kick("sq", TINS16 + 0.15, 0.7); A.look.to(THEALTH16, (-0.88, 0.12), 0.12, "out")
A.look.to(T285A, (-0.9, -0.4), 0.14, "out"); A.face(T285A + 0.2, "worried", 0.25, br=0.6); A.kick("sq", TDOL17 - 0.1, -0.9).kick("lift", TDOL17 - 0.1, -5); A.kick("tab", TNEVER + 0.1, 3)
A.look.to(T101A, (-0.9, 0.05), 0.14, "out"); A.face(T101B, "happy", 0.25); A.kick("sq", T101B - 0.15, 0.9); A.kick("lift", TWORK, -5); A.look.to(TOTHER17, (-0.88, 0.1), 0.14, "out"); A.face(TOTHER17 + 0.2, "neutral", 0.3, br=0.3)
for _i in range(4): A.kick("tab", T184A + 0.22 * _i, 2.0)
A.face(TTAXES, "worried", 0.22, br=0.5); A.kick("sq", TTAXES, -0.8)
A.look.to(TNOBODY, (0.0, 0.02), 0.14, "out"); A.turn.to(TNOBODY + 0.05, 0.0, 0.45); A.face(TNOBODY + 0.1, "neutral", 0.3, br=0.6); A.kick("sq", TSTOLE + 0.1, 0.7)
A.turn.to(TEVERY18 - 0.05, -0.4, 0.4); A.look.to(TEVERY18 - 0.1, (-0.9, 0.3), 0.14, "out"); A.look.to(TEVERY18 + 0.05, (-0.9, 0.6), 0.6, "io"); A.face(TEVERY18 + 0.2, "happy", 0.3)
A.look.to(TNAME + 0.05, (0.0, 0.02), 0.14, "out"); A.turn.to(TNAME + 0.1, 0.0, 0.4); A.arms(TNAME - 0.2, R=(205, -212), dur=0.4, lead="R"); A.gesture(TNAME + 0.1, "thumbR", 1.0); A.face(TNAME + 0.15, "joy", 0.22); A.kick("sq", TNAME + 0.1, 0.9)
A.look.to(TN50 - 0.05, (0.2, -0.98), 0.14, "out"); A.face(TN50 + 0.2, "surprised", 0.2, br=0.5); A.gesture(TN50, "thumbR", 0.0, 0.2); A.arms(TN50 + 0.1, R=(160, -62), dur=0.4, lead="R"); A.look.to(TN50 + 0.1, (0.45, -0.98), TN51 - TN50, "io")
A.face(TN51 + 0.15, "joy", 0.22); A.kick("sq", TN51 + 0.15, 1.2).kick("lift", TN51 + 0.15, -6); A.look.to(TL51 + 0.25, (0.0, 0.02), 0.14, "out"); A.kick("sq", TL51 + 0.3, 0.8)
# the receipt
A.cut(CUT[4], "happy", (0.9, -0.9), 0.5, 0.2, REST_L, REST_R)
A.look.to(TS6 + 0.2, (0.9, -0.85), 0.2, "io"); A.look.to(TEVERY19 - 0.4, (0.9, -0.5), 0.14, "out"); A.look.to(TEVERY19 - 0.3, (0.9, 0.35), TTOT - TEVERY19 + 0.3, "lin"); A.face(TREC, "smug", 0.3)
A.pdirR.to(TREC - 0.4, -18.0, 0.01); A.arms(TREC - 0.3, R=(205, -230), dur=0.45, lead="R"); A.gesture(TREC - 0.05, "pointR", 1.0); A.kick("sq", TREC, 0.8)
for _i in range(len(ITEMS)): A.kick("tab", TIT[_i], 1.8)
A.kick("sq", TTOT + 0.1, 1.0).kick("lift", TTOT + 0.1, -5); A.face(TTOT + 0.1, "joy", 0.22); A.look.to(TTOT + 0.5, (0.9, 0.6), 0.14, "out")
A.gesture(TNEXT - 0.25, "pointR", 0.0, 0.2); A.arms(TNEXT - 0.15, R=REST_R, dur=0.45, lead="R"); A.look.to(TNEXT, (0.0, -0.98), 0.14, "out"); A.turn.to(TNEXT, 0.0, 0.45); A.face(TNEXT + 0.2, "surprised", 0.18, br=0.4)
A.kick("sq", TANAT + 0.05, -0.8); A.kick("sq", TTAXR + 0.05, -1.2).kick("lift", TTAXR + 0.05, -7); A.face(TTAXR + 0.2, "aha", 0.22)
A.look.to(TAVG - 0.05, (-0.95, -0.2), 0.14, "out"); A.turn.to(TAVG, -0.4, 0.4); A.face(TAVG + 0.2, "think", 0.3)
for _i in range(3): A.kick("tab", T34A + 0.35 * _i, 2.4)
A.face(T34D, "surprised", 0.16, br=0.7); A.kick("sq", T34D, 1.2).kick("lift", T34D, -6); A.arms(T34D + 0.05, L=CHEEK_L, R=CHEEK_R, dur=0.4, ez="out")
A.look.to(TSTAMP6 - 0.15, (0.9, 0.6), 0.14, "out"); A.turn.to(TSTAMP6 - 0.1, 0.5, 0.4); A.arms(TSTAMP6 - 0.2, L=REST_L, R=REST_R, dur=0.4); A.kick("sq", TSTAMP6 + 0.05, 1.3).kick("lift", TSTAMP6 + 0.05, -7); A.face(TSTAMP6 + 0.1, "joy", 0.22)
A.look.to(TSTAMP6 + 0.8, (0.0, 0.02), 0.14, "out"); A.turn.to(TSTAMP6 + 0.85, 0.0, 0.45); A.arms(TSTAMP6 + 0.8, R=(205, -212), dur=0.45, lead="R"); A.gesture(TSTAMP6 + 1.05, "thumbR", 1.0); A.face(TSTAMP6 + 0.9, "smug", 0.3); A.kick("sq", TSTAMP6 + 1.2, 0.7)
A.blinks = [1.7, TGUESS + 0.9, THAPP + 1.0, TSTAIRS + 1.3, TDOL3 + 1.0, TALR4 + 1.0, THUN4 + 1.2, TTIME + 0.6, TALIKE + 0.7, TPERF + 0.6, TBACK5 + 0.5, TOWED5 + 0.8,
            CUT[1] + 0.3, TOUT6 + 0.6, TPAYR7 + 0.8, TPCH7 + 0.7, TALL7 + 0.9, TMUCH + 0.6, T170D + 0.6, TARR[1] + 0.5, TGIFT + 0.4, THOME + 0.6, TN21 + 0.2, TL21 + 0.7,
            CUT[2] + 0.3, TWKND + 0.6, T150D + 0.9, TGUESSES + 0.9, TONLY + 0.7, TNO10 + 0.8, TRET11 + 0.5, TLAND + 0.6, TSTAIRS11 + 1.0, T940D + 0.6, TDROP + 0.4, TBILL12 + 0.5, TSTAIRS12 + 0.8, TDIFF12 + 0.9, TCARD + 0.8, TNEW13 + 0.5, TZERO + 0.5,
            CUT[3] + 0.9, TSEP + 1.2, TDOL15 + 0.5, T947B + 1.0, TSAID + 0.6, T1033B + 0.6, TKAY16 + 0.5, TINS16 + 0.8, TDOL17 + 0.6, T101B + 0.7, TOWNER + 0.5, TTAXES + 0.5, TSTOLE + 0.4, TNAME + 0.8, TN51 + 0.5, TL51 + 0.7,
            CUT[4] + 0.6, TEVERY19 + 0.6, TFROM + 0.4, TNEXT + 0.6, TTAXR + 0.9, TAVG + 0.8, T34D + 0.5, TSTAMP6 + 0.6, TSTAMP6 + 1.9]

SCENES = [s_reg, s_month, s_job, s_plate, s_receipt]
ZOOM = [(1.0, W / 2, 560)] * 5
CHIPS = [(0.3, CS("c2") - 0.1, "IRS: the W-2 reports the year's pay and the income tax already withheld · both go on the tax return"),
         (CS("c2"), CS("c3") - 0.1, "IRS Pub. 15-T method (ch. 5): payroll taxes each paycheck as 1/52 of a year made of 52 like it"),
         (CS("c3"), CS("c4") - 0.1, f"exact: W-2 box 1 ${W2_1:,.2f} − ${STD:,.0f}, then 10% and 12% = ${TAX0:,.2f} · IRS IR-2026-133 (2027)"),
         (CS("c4"), CS("c5") - 0.1, f"exact: ${FED:.2f} × 52 paychecks = ${TAKEN0:,.2f} (W-2 box 2)"),
         (CS("c5"), CUT[1] - 0.05, f"exact: ${TAX0:,.2f} − ${TAKEN0:,.2f} = 11¢ still owed · a real return works in whole dollars"),
         (CS("c6"), CS("c7") - 0.1, "Example: 4 unpaid weeks · the other 48 paychecks are unchanged"),
         (CS("c7"), T170A - 0.1, f"exact: 48 × ${FED:.2f} = ${TAKEN1:,.2f} taken · tax on the real year (${W_1:,.2f}) = ${TAX1:,.2f}"),
         (T170A, CS("c8") - 0.1, f"exact: ${TAKEN1:,.2f} − ${TAX1:,.2f} = ${BACK:.2f} back"),
         (CS("c8"), CUT[2] - 0.05, "IRS, Tax withholding (20 Jul 2026): too much withheld is returned as a refund after filing"),
         (CS("c9"), CS("c10") - 0.1, f"Example: a second job at $150 a week = ${JOB2:,.0f} a year · no pre-tax deductions"),
         (CS("c10"), CS("c11") - 0.1, "IRS, FAQs on Form W-4 (14 Sep 2026): with Step 2 left blank, each job's withholding uses a full standard deduction"),
         (CS("c11"), T940A - 0.1, "IRS (same FAQ): only one standard deduction can be claimed on each tax return"),
         (T940A, CS("c12") - 0.1, f"exact: tax on ${W_2:,.2f} = ${TAX2:,.2f} · taken ${TAKEN2:,.2f} · owed ${OWED:.2f} (12% × ${JOB2:,.0f} + 11¢)"),
         (CS("c12"), CS("c13") - 0.1, "IRS Topic 306: owing less than $1,000 at filing generally brings no underpayment penalty"),
         (CS("c13"), CUT[3] - 0.05, f"IRS Form W-4, Step 4(c): extra withholding per paycheck · here ${EXTRA:.0f} more a week closes the gap"),
         (CS("c14"), CS("c15") - 0.1, "PLATE I, Fig. 3: one week of US median full-time pay · single · Texas · chapters 1–7"),
         (CS("c15"), CS("c16") - 0.1, f"exact: $1,232.00 − ${K401:.2f} − ${HEALTH:.2f} − ${SS:.2f} − ${MED:.2f} − ${FED:.2f} − $0 = ${NET:.2f}"),
         (CS("c16"), CS("c17") - 0.1, f"Fig. 1 (ch. 1): ${NET_SIMPLE:,.2f} with federal taxes only · ${NET_SIMPLE - NET:.2f} more than the full stub"),
         (CS("c17"), CS("c18") - 0.1, f"exact: ${GAP:.2f} = ${PRE:.2f} (401(k) + health insurance) + ${TAXES:.2f} (taxes)"),
         (CS("c18"), CUT[4] - 0.05, "Sources: BLS · SSA · IRS · U.S. Dept. of Labor · state tax agencies · opened 3–6 Dec 2026"),
         (TLAST, DUR - 0.4, f"IRS filing season statistics, 16 Oct 2026: average refund ${AVG_REFUND:,}", "l")]      # on the left: the receipt's head is under the usual place

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    def run(a, b, n, k="tick"): [P_(a + (b - a) * i / max(1, n - 1), k) for i in range(n)]
    # 1. the register
    P_(0.08, "whoosh"); run(0.2, 0.7, 3, "step"); P_(TREL, "thud"); P_(TREL + 0.05, "zip"); P_(TIN, "thud"); P_(TIN + 0.08, "sparkle"); [P_(x, "pop") for x in TLAB1]; [P_(x + 0.14, "step") for x in TLAB1]; run(TIN + 0.35, TIN + 2.5, 6); P_(WT("c1", "tax"), "pop")
    P_(TGUESS, "zip"); run(TGUESS + 0.15, TGUESS + 0.9, 4); P_(TQ, "pop"); P_(TQ + 0.3, "zip"); P_(TQ + 0.9, "step"); run(TCOUNTS, THAPP + 0.3, 9); P_(THAPP + 0.47, "thud"); P_(THAPP + 0.55, "step")
    P_(TSTAIRS - 0.4, "whoosh"); [P_(TSTAIRS + 0.3 * j, "pop") for j in range(3)]; [P_(TSTAIRS + 0.3 * j + 0.38, "step") for j in range(3)]; run(T48A, TDOL3 + 0.2, 6); P_(TDOL3 + 0.25, "thud"); P_(TDOL3 + 0.3, "step"); P_(TWHOLE, "pop")
    run(TALR4, THUN4 + 0.3, 11); run(T48B + 0.05, THUN4 + 0.4, 4, "step"); P_(THUN4 + 0.45, "thud"); P_(TONE4, "zip"); run(TONE4 + 0.2, TTIME + 0.4, 6)
    P_(T52, "zip"); run(T52 + 0.1, T52 + 0.8, 5); P_(TALIKE + 0.1, "step"); P_(TPERF, "thud"); P_(TPERF + 0.05, "sparkle"); P_(TPERF + 0.1, "step"); P_(TNOTH1, "zip"); P_(TNOTH1 + 0.35, "pop"); P_(TBACK5 + 0.2, "tick"); P_(TOWED5, "whoosh"); P_(TOWED5 + 0.3, "thud"); P_(TOWED5 + 0.45, "step")
    # 2. a month off
    P_(TAWAY, "pop"); P_(TAWAY + 0.15, "step"); P_(TMONTH, "pop"); P_(TOUT6, "whoosh"); P_(TOUT6 + 0.4, "tick"); P_(TCLOSE6, "zip"); P_(TCLOSE6 + 0.45, "thud"); P_(TCLOSE6 + 0.5, "pop"); P_(TCLOSE6 + 0.62, "step")
    P_(TOTHER7, "zip"); run(TOTHER7 + 0.1, TOTHER7 + 0.8, 5); run(T48C, TPCH7 + 0.25, 5); P_(TPCH7 + 0.3, "thud"); P_(TALL7, "pop"); P_(TALL7 + 0.25, "tick"); P_(TALL7 + 0.4, "step"); run(T52C, TCOM7 + 0.25, 5); P_(TCOM7 + 0.3, "thud")
    P_(TTOO, "pop"); P_(TMUCH, "thud"); P_(TMUCH + 0.05, "step"); run(T170A, T170D - 0.05, 6); P_(T170D, "thud"); P_(T170D + 0.05, "sparkle"); P_(TCOMES7, "zip"); P_(TCOMES7 + 0.35, "pop")
    [P_(x, "whoosh") for x in TFLY]; [P_(x, "thud") for x in TARR]; [P_(x + 0.05, "step") for x in TARR]; P_(TARR[1] + 0.12, "sparkle")
    P_(TREF8, "thud"); P_(TREF8 + 0.08, "step"); P_(TNOT8, "whoosh"); P_(TNOT8 + 0.3, "tick"); P_(TGIFT, "pop"); P_(TOWN8, "step"); P_(THOME, "pop"); P_(THOME + 0.12, "step")
    P_(TP2, "whoosh"); run(TN20, TN21, 7); run(TL20, TL21, 3); P_(TL21 + 0.1, "step"); P_(TL21 + 0.4, "step")
    # 3. the weekend job
    P_(TADD, "zip"); P_(TADD + 0.45, "thud"); P_(TADD + 0.5, "step"); P_(TWKND, "pop"); run(T150A, T150D - 0.05, 5); P_(T150D, "thud"); P_(TPB[0], "whoosh"); P_(TPB[1], "thud"); P_(TPB[1] + 0.05, "step"); P_(TPB[1] + 0.12, "sparkle")
    P_(TITS, "tick"); P_(TGUESSES, "zip"); P_(TGUESSES + 0.5, "pop"); run(TGUESSES + 0.35, TGUESSES + 0.75, 3); P_(TASIF, "zip"); P_(TASIF + 0.4, "tick"); P_(TONLY, "pop"); P_(TONLY + 0.12, "step"); P_(TSO10, "tick")
    P_(TNO10, "thud"); P_(TNO10 + 0.06, "step"); P_(TTAX10, "pop"); P_(TALL10, "step")
    P_(TRET11, "tick"); P_(TBOTH, "whoosh"); P_(TLAND, "thud"); P_(TLAND + 0.03, "step"); P_(TCLIMB, "zip"); P_(TCLIMB + 0.45, "pop"); P_(TSTAIRS11, "thud"); run(TSTAIRS11 + 0.05, TSTAIRS11 + 0.7, 5); P_(TSTAIRS11 + 0.78, "step")
    run(T940A, T940D - 0.05, 6); P_(T940D, "thud"); P_(T940D + 0.05, "step"); P_(TDRW11, "zip"); P_(TDRW11 + 0.35, "pop"); P_(TGRAB - 0.5, "whoosh"); P_(TGRAB, "thud"); P_(TGRAB + 0.1, "step"); P_(TTOSS, "whoosh"); P_(TDROP, "pop"); P_(TDROP + 0.05, "tick"); P_(TSHUT, "whoosh"); P_(TSHUT + 0.3, "thud"); P_(TSHUT + 0.35, "step")
    P_(TREF12, "pop"); P_(TREF12 + 0.1, "step"); P_(TBILL12, "pop"); P_(TBILL12 + 0.1, "step"); P_(TTAX12, "tick"); P_(TSTAIRS12 - 0.4, "whoosh"); P_(TSTAIRS12, "pop"); [P_(TSTAIRS12 + 0.08 * j + 0.1, "step") for j in range(3)]; P_(TAPR12, "tick"); P_(TDIFF12, "pop"); P_(TDIFF12 + 0.3, "whoosh"); P_(TDIFF12 + 0.45, "step")
    P_(TGUESS13, "whoosh"); P_(TCARD, "zip"); P_(TCARD + 0.45, "thud"); P_(TCARD + 0.5, "step"); P_(TCHANGED, "pop"); run(TNEW13, TFOUR13, 6); P_(TFOUR13, "pop"); P_(TFOUR13 + 0.1, "tick"); P_(TZERO, "thud"); P_(TZERO + 0.05, "sparkle"); P_(TZERO + 0.08, "step")
    # 4. the plate
    P_(TS5 + 0.47, "thud"); [P_(x) for x in (TS5 + 0.55, TS5 + 0.72)]; P_(TPLATE, "tick"); P_(TONEP, "pop"); P_(TCUTS8[0] - 0.42, "whoosh"); [P_(x, "zip") for x in TCUTS8]; [P_(x + 0.2, "tick") for x in TCUTS8]
    P_(TSEP, "whoosh"); P_(TSEP + 0.45, "step"); [P_(x) for x in TPINS8]; [P_(TROW[r[0]] + 0.25, "tick") for r in ROWS8]
    P_(T1232, "zip"); run(T1232 + 0.2, T1232 + 0.85, 3); P_(TDOL15 - 0.25, "thud"); P_(TDOL15 - 0.2, "step"); P_(TGOES, "tick"); P_(TAB15 - 0.1, "whoosh"); P_(TAB15, "tick"); P_(TAB15 + 0.3, "pop"); run(T947A, T947B + 0.35, 6); P_(T947B + 0.4, "thud"); P_(T947B + 0.45, "sparkle"); P_(T947B + 0.48, "step"); P_(TREACH, "tick"); P_(TBANK, "pop"); P_(TBANK + 0.06, "step")
    P_(TSIMPLE - 0.3, "whoosh"); P_(TSIMPLE, "zip"); run(TSIMPLE + 0.15, TSIMPLE + 0.7, 4); P_(TSAID, "tick"); P_(T1033B - 0.3, "thud"); P_(T1033B - 0.24, "step"); P_(T1033B + 0.35, "pop"); P_(TTHAT16 - 0.1, "whoosh"); P_(TBEF, "tick"); P_(T401, "pop"); P_(TKAY16, "thud"); P_(TKAY16 + 0.05, "step"); P_(THEALTH16 - 0.3, "whoosh"); P_(THEALTH16, "pop"); P_(TINS16 + 0.15, "thud"); P_(TINS16 + 0.2, "step"); P_(CE("c16") + 0.1, "whoosh")
    P_(T285A - 0.2, "whoosh"); P_(T285A, "zip"); run(T285A + 0.15, TDOL17 - 0.2, 5); P_(TDOL17 - 0.1, "thud"); P_(TDOL17 - 0.05, "step"); P_(TNEVER, "tick"); P_(TARRIVE, "pop"); P_(TAB17, "tick"); P_(T101A, "zip"); P_(T101B - 0.15, "thud"); P_(T101B - 0.1, "step"); P_(T101B + 0.3, "tick"); P_(TWORK, "pop"); P_(TOWNER, "step")
    P_(TOTHER17 - 0.15, "whoosh"); P_(TOTHER17, "zip"); [P_(TAMT[k], "pop") for k in ("ss", "med", "fed", "st")]; [P_(TAMT[k] + 0.06, "tick") for k in ("ss", "med", "fed", "st")]; P_(T184B - 0.2, "thud"); P_(TTAXES, "step"); P_(TTAXES + 0.1, "tick")
    P_(TFADE, "whoosh"); P_(TNOBODY, "pop"); P_(TSTOLE + 0.1, "step"); [P_(x, "tick") for x in TDOT8]; P_(TNAME, "pop"); P_(TNAME + 0.1, "step"); P_(TNAME + 0.4, "sparkle")
    P_(TP5, "whoosh"); run(TN50, TN51, 6); run(TL50, TL51, 3); P_(TN51 + 0.15, "step"); P_(TL51 + 0.3, "step")
    # 5. the receipt
    P_(TS6 + 0.05, "zip"); [P_(lt, "tick") for ly, lt, kind, pl in RL if kind in ("c", "item", "sub")]; [P_(lt + 0.03, "step") for ly, lt, kind, pl in RL if kind == "item"]; P_(TREC - 0.3, "whoosh"); P_(TREC, "pop"); P_(TTOT + 0.1, "thud"); P_(TTOT + 0.14, "sparkle"); P_(TBAR, "zip"); run(TBAR + 0.05, TBAR + 0.3, 4)
    P_(TNEXT, "pop"); P_(TNEXT + 0.1, "step"); P_(TANAT, "thud"); P_(TANAT + 0.06, "step"); P_(TTAXR, "thud"); P_(TTAXR + 0.06, "step"); P_(TTAXR + 0.1, "sparkle"); P_(TLAST, "tick"); P_(TAVG, "pop"); P_(TAVG + 0.3, "tick"); run(T34A, T34D - 0.05, 6); P_(T34D, "thud"); P_(T34D + 0.05, "step")
    P_(TSTAMP6 - 0.2, "whoosh"); P_(TSTAMP6, "thud"); P_(TSTAMP6 + 0.03, "thud"); P_(TSTAMP6 + 0.1, "step"); P_(TSTAMP6 + 0.2, "sparkle"); P_(TSTAMP6 + 1.05, "pop"); P_(TSTAMP6 + 1.2, "step")
    out = []; last = {}
    for t_, k in sorted(E_):                                                        # a tick or a step right after another sound is dropped
        gap = {"tick": 0.3, "step": 0.2}.get(k, 0.07); prev = max([v for kk, v in last.items()] + [-9.0]) if k in ("tick", "step") else last.get(k, -9.0)
        if t_ - prev < gap: continue
        out.append((t_, k)); last[k] = t_
    return out

if __name__ == "__main__": film.cli(events)
