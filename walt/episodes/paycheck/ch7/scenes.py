"""The Anatomy of a Paycheck, chapter 7 "After the taxes" (post-tax deductions and net pay). 16:9, 60 fps, voice D @ 1.0, long-form tempo v4, Walt v1.5.
Own plot: the pay rides a pneumatic tube. Walt taps his foot under it while the TAXES box counts; it rings DONE and a capsule of taxed bills
shoots out and stops over his head: a few lines can still come out, from money that's already taxed. On a tube with an INCOME TAX gate in the
middle, the traditional 401(k) jar from chapter 3 sits before the gate and a Roth 401(k) jar after it (tax first, then savings): the same 5%
as Roth would cost about $7 more tax this week (a bill leaves Walt's top for the gate), and in return the income tax is already paid when it
comes out in retirement (the owner pencils "now or LATER?" between the two tags). A claw marked COURT ORDER drops over the pay left after taxes;
a shield covers three quarters of it (federal law), the claw can only reach the last quarter. In this example both lines stay empty. The capsule
shows the net, about $947 (77 cents of every dollar), and Walt opens his arms for it, but it never lands in Walt: it shoots past him into the
bank by direct deposit, and the bank hands him a card. The stub's year-so-far column runs 52 weeks; at the year's end the totals go on a W-2,
and a tear-off calendar runs down to APRIL (chapter 8).
Uses chapter 1 as a library (ch1.py + its cues.json: wipe, pencil strokes, subtitle tokens). The plate is not shown in this chapter.
Figures opened 4.12.2026: IRS, Retirement plans FAQs on designated Roth accounts (2 Aug 2026: Roth money is includible in gross income the year it
is contributed and subject to wage withholding; a qualified distribution, after a 5-taxable-year period and from age 59 1/2, death or disability,
is not included in gross income) · U.S. DOL WHD Fact Sheet #30 (rev. Dec 2024: disposable earnings = earnings after legally required deductions;
health insurance and voluntary retirement contributions usually may not be subtracted; ordinary garnishments <= the lesser of 25% of disposable
earnings or the amount above 30 x $7.25 a week; child support up to 50-60%, +5% if over 12 weeks behind; tax debts, bankruptcy, federal student
loans under other rules) · Texas Constitution art. XVI sec. 28 (no garnishment of current wages except court-ordered child support or spousal
maintenance) · IRS, Form W-2 (employers furnish each employee the wages paid and taxes withheld for the year) · PayrollOrg 2025 "Getting Paid In
America" survey via Nacha, 22 Sep 2025 (92.7% paid by direct deposit). $1,232, $61.60, $39.46, $73.94, $17.29, $92.48 and Texas $0 from chapters 1-6.
usage: python3 ch7.py test T1 T2 ... | full T | chunk I N out.mp4 | events | n | cuts"""
import json, math, os, random, subprocess, sys
import numpy as np
from episodes.paycheck.shared import ch1 as K
from waltkit.scene import *
from waltkit.marks import T, L, wob, path_of, the_pencil, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS

# ------------------------------------------------------------------ the example, computed
GROSS, K401, HEALTH = 1232.00, 61.60, 39.46                                       # chapters 1 and 3
SS, MED, FED, STATE = 73.94, 17.29, 92.48, 0.00                                   # chapters 4, 5 and 6 (Texas)
assert round(0.05 * GROSS, 2) == K401 and round((GROSS - HEALTH) * 0.062, 2) == SS and round((GROSS - HEALTH) * 0.0145, 2) == MED
FEDW = round(GROSS - HEALTH - K401, 2)
def fed_week(pay):                                                                # chapter 5's method: 52 copies, 2027 single, standard deduction
    ti = max(0.0, pay * 52 - 16600); return (min(ti, 12800) * 0.10 + max(0.0, ti - 12800) * 0.12) / 52
assert round(fed_week(FEDW), 2) == FED
NET = round(GROSS - K401 - HEALTH - SS - MED - FED - STATE, 2)
ROTH_FED = round(fed_week(GROSS - HEALTH), 2); ROTH_UP = round(ROTH_FED - FED, 2); ROTH_NET = round(NET - ROTH_UP, 2)   # the same 5% as Roth: income tax counts it
DISP = round(GROSS - FED - SS - MED - STATE, 2); GARN = round(min(0.25 * DISP, DISP - 30 * 7.25), 2)                  # DOL Fact Sheet #30
CENTS = NET / GROSS; TAXW = round(SS + MED + FED + STATE, 2); PREW = round(K401 + HEALTH, 2)
Y_G, Y_T, Y_P, Y_N = [round(v * 52, 2) for v in (GROSS, TAXW, PREW, NET)]
W2 = [round(FEDW * 52, 2), round(FED * 52, 2), round((GROSS - HEALTH) * 52, 2), round(SS * 52, 2), round((GROSS - HEALTH) * 52, 2), round(MED * 52, 2)]
assert (NET, ROTH_FED, ROTH_UP, ROTH_NET, DISP, GARN) == (947.23, 99.87, 7.39, 939.84, 1048.29, 262.07), (NET, ROTH_FED, ROTH_UP, ROTH_NET, DISP, GARN)
assert ROTH_UP == round(0.12 * K401, 2) and (Y_G, Y_T, Y_P, Y_N) == (64064.0, 9552.92, 5255.12, 49255.96) and abs(Y_G - Y_T - Y_P - Y_N) < 0.01
assert W2 == [58808.88, 4808.96, 62012.08, 3844.88, 62012.08, 899.08]
# round figures for the voice and the screen (owner, 3.12.2026): each is the rounding of the exact value
assert round(NET) == 947 and round(ROTH_UP) == 7 and round(K401) == 62 and round(CENTS * 100) == 77 and round(DISP, -1) == 1050 and round(GARN, -1) == 260
assert (round(SS), round(MED), round(FED)) == (74, 17, 92) and round(TAXW) == 184 and round(PREW) == 101
assert (round(Y_G, -3), round(Y_T, -2), round(Y_P, -2), round(Y_N, -3)) == (64000, 9600, 5300, 49000)
assert (round(W2[0], -4), round(W2[1], -2), round(W2[2], -3), round(W2[3], -2), round(W2[5], -2)) == (60000, 4800, 62000, 3800, 900)

PALE, TEAL_L, CORAL_L, GLASS = "#CFEFD4", "#BFE3DF", "#E0907C", "#D9EEEB"
CUT = [0.0, CS("c3") - 0.4, CS("c8") - 0.4, CS("c11") - 0.4, CS("c14") - 0.4, DUR]   # the tube · Roth · the court order · the bank · the year
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
def flight(a, b, u, arc=150): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - arc * 4 * u * (1 - u))
def BC(wx, wy, ws, px, py): return ((px - wx) / ws, (py - wy) / ws + LEG1)                                      # a scene point in Walt's body coordinates
def SC(wx, wy, ws, bx, by): return (wx + bx * ws, wy + (by - LEG1) * ws)                                         # Walt's body point on the scene

# ------------------------------------------------------------------ props
def tube_fill(c, x0, x1, y, r=30): c.drawRect(R(x0, y - r, x1, y + r), F(GLASS, 190))
def tube_lines(c, x0, x1, y, r=30):
    c.drawLine(x0, y - r, x1, y - r, S(NAVY, 6)); c.drawLine(x0, y + r, x1, y + r, S(NAVY, 6)); c.drawLine(x0 + 10, y - r + 11, x1 - 10, y - r + 11, S(WHITE, 5, 170))
def vpipe(c, x, y0, y1, r=17, a=1.0):
    if y1 <= y0: return
    c.drawRect(R(x - r, y0, x + r, y1), F(GLASS, 190 * a)); c.drawLine(x - r, y0, x - r, y1, S(NAVY, 5, 255 * a)); c.drawLine(x + r, y0, x + r, y1, S(NAVY, 5, 255 * a))
    c.drawLine(x - r + 8, y0 + 6, x - r + 8, max(y0 + 6, y1 - 6), S(WHITE, 4, 150 * a))
def collar(c, x, y, r=30, vert=False):
    rr = RR(x - r - 9, y - 12, x + r + 9, y + 12, 6) if vert else RR(x - 12, y - r - 9, x + 12, y + r + 9, 6); c.drawRRect(rr, F(GOLD)); c.drawRRect(rr, S(NAVY, 5))
def capsule(c, x, y, sc=1.0, rot=0.0, wig=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.drawRRect(RR(-92, -24, 92, 24, 24), F(WHITE)); c.save(); c.clipRRect(RR(-60, -18, 60, 18, 7), True); c.drawRect(R(-60, -18, 60, 18), F("#EAF6F4"))
    for i in range(3): bill(c, -34 + 34 * i, 2 * math.sin(i * 2.1 + wig), -10 + 10 * i, 0.4, band=CORAL)
    c.restore(); c.drawRRect(RR(-60, -18, 60, 18, 7), S(NAVY, 3.5))
    for rr in (RR(-92, -24, -62, 24, 14), RR(62, -24, 92, 24, 14)): c.drawRRect(rr, F(GOLD)); c.drawRRect(rr, S(NAVY, 4.5))
    c.drawRRect(RR(-92, -24, 92, 24, 24), S(NAVY, 5)); c.restore()
def check(c, x, y, s, k, col=WHITE, w=6):
    """a check mark drawn to the fraction k"""
    if k <= 0: return
    a, b, d = (x - 0.5 * s, y), (x - 0.15 * s, y + 0.35 * s), (x + 0.55 * s, y - 0.4 * s); p = skia.Path(); p.moveTo(*a)
    if k < 0.4: p.lineTo(*mix(a, b, k / 0.4))
    else: p.lineTo(*b); p.lineTo(*mix(b, d, (k - 0.4) / 0.6))
    c.drawPath(p, S(col, w))
def tag_w(txt, size=23, chk=False): return T(txt, size, WHITE, MONT, 900).width() + 50 + (34 if chk else 0)
def tag(c, x, y, txt, col, k, swing=0.0, side=1, size=23, chk=None):
    """a tag on a string from the hook (x, y); side +1 hangs to the right of the hook, -1 to the left; chk = check mark 0..1 after the text"""
    if k <= 0: return
    im = T(txt, size, WHITE, MONT, 900); w = tag_w(txt, size, chk is not None); h = 48
    c.save(); c.translate(x, y); c.rotate(swing); c.scale(k, k); c.drawLine(0, 0, side * 26, 30, S(NAVY, 3)); c.translate(side * 26, 30)
    p = skia.Path(); p.moveTo(0, 0); p.lineTo(side * 20, -h / 2); p.lineTo(side * w, -h / 2); p.lineTo(side * w, h / 2); p.lineTo(side * 20, h / 2); p.close()
    c.drawPath(p, F(col)); c.drawPath(p, S(NAVY, 4)); c.drawCircle(side * 11, 0, 5, F(PAPER2))
    tx0 = 26 if side > 0 else -w + 6; put(c, im, tx0 + im.width() / 2, 1)
    if chk is not None: check(c, tx0 + im.width() + 18, 0, 26, chk)
    c.restore()
JS = 1.12; JTOP = GY - 256 * JS
def jar(c, x, base, label1, label2, level, sc=JS, bump=1.0, spout=0.0):
    w, h = 190, 230
    c.save(); c.translate(x, base); c.scale(sc * (2 - bump), sc * bump)
    c.drawOval(R(-w * 0.55, -12, w * 0.55, 12), F(NAVY, 34)); body = RR(-w / 2, -h, w / 2, 0, 30)
    c.drawRRect(body, F(GLASS, 200)); c.save(); c.clipRRect(body, True); ty = -h * level; c.drawRect(R(-w / 2, ty, w / 2, 0), F(GREEN))
    for yy in np.arange(ty + 20, 0, 22): c.drawLine(-w / 2, yy, w / 2, yy, S(DGREEN, 2.5, 150))
    c.drawLine(-w / 2, ty, w / 2, ty, S(DGREEN, 4)); c.restore(); c.drawRRect(body, S(NAVY, 6)); c.drawLine(-w / 2 + 16, -h + 26, -w / 2 + 16, -30, S(WHITE, 6, 160))
    c.drawRRect(RR(-w / 2 + 8, -h - 26, w / 2 - 8, -h + 4, 8), F(GOLD)); c.drawRRect(RR(-w / 2 + 8, -h - 26, w / 2 - 8, -h + 4, 8), S(NAVY, 5))
    c.drawRRect(RR(-w / 2 + 16, -h * 0.66 - 40, w / 2 - 16, -h * 0.66 + 34, 10), F(PAPER2)); c.drawRRect(RR(-w / 2 + 16, -h * 0.66 - 40, w / 2 - 16, -h * 0.66 + 34, 10), S(NAVY, 4))
    L(c, label1, 0, -h * 0.66 - 18, 17, NAVY, MONT, 800); L(c, label2, 0, -h * 0.66 + 12, 30, NAVY, MONT, 900)
    if spout > 0:                                                                  # a tap low on the right side, opening
        c.drawRect(R(w / 2 - 4, -56, w / 2 + 34, -36), F(GOLD)); c.drawRect(R(w / 2 - 4, -56, w / 2 + 34, -36), S(NAVY, 4))
        c.save(); c.translate(w / 2 + 22, -60); c.rotate(-80 * spout); c.drawLine(0, 0, 0, -24, S(NAVY, 6)); c.restore()
    c.restore()
def token(c, x, y, txt="5%", sc=1.0):
    c.save(); c.translate(x, y); c.scale(sc, sc); c.drawCircle(0, 0, 27, F(GOLD)); c.drawCircle(0, 0, 27, S(NAVY, 4.5)); L(c, txt, 0, 0, 21, NAVY, MONT, 900); c.restore()
def card(c, x, y, rot=0.0, sc=1.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.drawRRect(RR(-48, -31, 48, 31, 8), F(TEAL)); c.drawRRect(RR(-48, -31, 48, 31, 8), S(NAVY, 4.5)); c.drawRRect(RR(-36, -14, -14, 4, 4), F(GOLD)); c.drawRRect(RR(-36, -14, -14, 4, 4), S(NAVY, 2.5))
    L(c, "DEBIT", 18, 17, 14, CREAM, MONT, 900); c.drawLine(-36, 17, -4, 17, S(CREAM, 3, 200)); c.restore()

# ================================================================== 1. the tube
TY1, BX1 = 345, 430; W1X, W1Y, W1S = 1180, 885, 0.78; BR1 = (880, 1480)
TDONE = WT("c1", "done") - 0.06; TCAP1 = TDONE + 0.08; TFEW = WT("c1", "few") - 0.05; TLINES = WT("c1", "lines") - 0.05; TOUT1 = WT("c1", "out") - 0.05
TTHESE = WT("c2", "these") - 0.05; TMONEY = WT("c2", "money") - 0.05; TALR = WT("c2", "already") - 0.05; TTAXED = WT("c2", "taxed") - 0.05
BUB = (1575, 600)
def taxbox(c, t):
    sh = 1.1 * math.sin(t * 38) * (1 - lin(t, TDONE, TDONE + 0.1)) if t < TDONE + 0.1 else 0.0; bp = 1 + 0.05 * dmp(t - TDONE, 3.0, 0.3)
    c.save(); c.translate(245, 600); c.rotate(sh); c.scale(bp, bp); c.translate(-245, -600)
    x0, y0, x1, y1 = 60, 170, BX1, 600
    c.drawRRect(RR(x0 + 10, y0 + 12, x1 + 10, y1 + 12, 14), F(NAVY, 30)); c.drawRRect(RR(x0, y0, x1, y1, 14), F(PAPER2)); c.save(); c.clipRRect(RR(x0, y0, x1, y1, 14), True); c.drawRect(R(x0, y0, x1, y0 + 72), F(NAVY)); c.restore()
    c.drawRRect(RR(x0, y0, x1, y1, 14), S(NAVY, 6)); L(c, "TAXES", (x0 + x1) / 2, y0 + 37, 40, CREAM, MONT, 900)
    for i, (lab, v) in enumerate((("Federal", "≈ $92"), ("Social Security", "≈ $74"), ("Medicare", "≈ $17"), ("State (TX)", "$0"))):
        y = y0 + 118 + 62 * i; L(c, lab, x0 + 24, y, 26, NAVY, LORA, 600, "l"); L(c, v, x1 - 24, y, 28, NAVY, ELITE, None, "r")
        c.drawLine(x0 + 20, y + 30, x1 - 20, y + 30, S(NAVY, 1.6, 90))
    if t < TDONE:
        c.drawRRect(RR(x0 + 70, y1 - 74, x1 - 70, y1 - 24, 24), F(GOLD)); c.drawRRect(RR(x0 + 70, y1 - 74, x1 - 70, y1 - 24, 24), S(NAVY, 4))
        L(c, "COUNTING" + "." * (1 + int(t * 5) % 3), x0 + 96, y1 - 49, 22, NAVY, MONT, 900, "l")
    else:
        k = stamp(t, TDONE, 0.16); c.save(); c.translate((x0 + x1) / 2, y1 - 49); c.scale(k, k)
        c.drawRRect(RR(-115, -25, 115, 25, 24), F(TEAL)); c.drawRRect(RR(-115, -25, 115, 25, 24), S(NAVY, 4)); L(c, "DONE", -16, 0, 26, WHITE, MONT, 900); check(c, 62, 0, 30, lin(t, TDONE + 0.1, TDONE + 0.35))
        c.restore()
    c.restore()
def cap1_x(t):
    if t < TCAP1: return None
    return BX1 - 40 + (W1X - BX1 + 40) * E("back", (t - TCAP1) / 0.55)
def s_tube(c, t):
    ground(c)
    for j, bx in enumerate(BR1):                                                    # a few lines branch off the tube
        tj = TFEW + 0.18 * j; k = E("out", (t - tj) / 0.35) if t >= tj else 0.0
        if k > 0:
            top = TY1 - 30 - 125 * k; vpipe(c, bx, top, TY1 - 26); collar(c, bx, top + 4, 17, True)
            sw = 9 * dmp(t - TLINES - 0.1 * j, 1.8, 0.15) + 7 * dmp(t - TOUT1, 1.8, 0.15)
            if k > 0.6:
                kq = pop(t, tj + 0.2, 0.25); c.save(); c.translate(bx, top - 40); c.rotate(sw); c.scale(kq, kq)
                c.drawRRect(RR(-36, -32, 36, 32, 14), F(CORAL)); c.drawRRect(RR(-36, -32, 36, 32, 14), S(NAVY, 4.5)); L(c, "?", 0, 1, 40, WHITE, MONT, 900); c.restore()
    tube_fill(c, BX1, W + 60, TY1); x = cap1_x(t)
    if x is not None: capsule(c, x, TY1, 1.0, 0.0, t * 6 if t > TCAP1 + 0.55 else 0.0)
    tube_lines(c, BX1, W + 60, TY1); taxbox(c, t); collar(c, BX1 + 6, TY1)
    kb = pop(t, TALR, 0.3)
    if kb > 0:                                                                       # a closer look: the bills inside are already taxed
        lk = lin(t, TALR, TALR + 0.3); a0 = (W1X + 60, TY1 + 28); a1 = mix(a0, (BUB[0] - 90, BUB[1] - 80), lk); c.drawLine(*a0, *a1, S(NAVY, 3.5, 220, dash=(10, 8)))
        c.save(); c.translate(*BUB); c.scale(kb, kb); c.drawCircle(0, 0, 124, F(WHITE)); c.drawCircle(0, 0, 124, S(NAVY, 6)); c.save(); c.clipRect(R(-120, -120, 120, 120))
        bill(c, 0, -6, -8 + 4 * dmp(t - TTAXED, 2.4, 0.2), 1.4, band=CORAL); c.restore(); c.restore()
        ks = stamp(t, TTAXED, 0.18)
        if ks > 0: plate(c, "TAXED", BUB[0] + 4, BUB[1] + 64, 30, CORAL, CREAM, ks, -8, pad=14)
        K.wipe(c, "already taxed", BUB[0], BUB[1] + 160, 28, LORA_I, 700, lin(t, TALR + 0.2, TALR + 0.6), anchor="l")
    walt15(c, W1X, W1Y, W1S, A.params(t, fat=0.80, bills=2, feet_lift=(0.0, tap1(t))))
def tap1(t):
    if t > TDONE + 0.1: return 0.0
    return 26 * max(0.0, math.sin(2 * math.pi * 2.6 * t)) ** 2

# ================================================================== 2. Roth: the same savings, after the gate
TY2 = 250; G0, G1, GT, GB = 840, 1080, 150, 350; JT, JR = 420, 1500; W2X, W2Y, W2S = 960, 885, 0.7; HOOK = 410
TROTH3 = WT("c3", "roth") - 0.08; TKAY = WT("c3", "kay") - 0.05; TFOUR4 = WT("c4", "savings") - 0.1; TEARL = WT("c4", "earlier") - 0.05; TTAGL = WT("c4", "four") - 0.05; TOPP = WT("c4", "opposite") - 0.05; TORD = WT("c4", "order") - 0.05
TTAX5 = WT("c5", "tax") - 0.08; TSAV5 = WT("c5", "savings") - 0.05; TROTH6 = WT("c6", "roth") - 0.05; TFIVE6 = WT("c6", "five") - 0.05
TTAX6 = WT("c6", "tax") - 0.08; T7 = WT("c6", "seven") - 0.05; THIGH = WT("c6", "higher") - 0.05
TRETN = WT("c7", "return") - 0.05; TCOMES7 = WT("c7", "comes") - 0.05; TRET7 = WT("c7", "retirement") - 0.05; TINC7 = WT("c7", "income") - 0.05; TALR7 = WT("c7", "already") - 0.05; TPAID = WT("c7", "paid") - 0.05
LATER, PAID = "INCOME TAX: LATER", "INCOME TAX: PAID"
TAG_L = (JT + 17, HOOK); TAG_R = (JR - 17, HOOK); AL = (TAG_L[0] + 26 + tag_w(LATER) + 8, HOOK + 30); AR = (TAG_R[0] - 26 - tag_w(PAID, chk=True) - 8, HOOK + 30)
# the owner's pencil: a question, then a double arrow between the two tags
TP0 = CE("c7") + 0.08; TN0, TN1 = TP0 + 0.3, TP0 + 1.0; TL0, TL1 = TP0 + 1.12, TP0 + 1.55
NOTE, NOTE_XY, NOTE_ROT, NOTE_SZ = "now or LATER?", (345, 172), -4.0, 92
_r = random.Random(7)
_ac = ((AL[0] + AR[0]) / 2, 352)
ARC = wob([(AL[0] * (1 - u) ** 2 + 2 * _ac[0] * u * (1 - u) + AR[0] * u * u, AL[1] * (1 - u) ** 2 + 2 * _ac[1] * u * (1 - u) + AR[1] * u * u) for u in [i / 47 for i in range(48)]], 1.6, _r, 9)
ARC2 = wob([(x + 1.4, y - 1.1) for x, y in ARC], 1.0, _r, 9)
def _head(p, q):
    ang = math.atan2(p[1] - q[1], p[0] - q[0]); return [(p[0] - 30 * math.cos(ang - 0.5), p[1] - 30 * math.sin(ang - 0.5)), p, (p[0] - 30 * math.cos(ang + 0.5), p[1] - 30 * math.sin(ang + 0.5))]
HEADS = [wob(_head(ARC[-1], ARC[-6]), 1.0, _r, 6), wob(_head(ARC[0], ARC[5]), 1.0, _r, 6)]
def note_tip(fr):
    w = T(NOTE, NOTE_SZ, PENCIL, CAVEAT, 700).width(); r = math.radians(NOTE_ROT); lx, ly = -w / 2 + w * fr, 14 + 9 * math.sin(fr * 46)
    return (NOTE_XY[0] + lx * math.cos(r) - ly * math.sin(r), NOTE_XY[1] + lx * math.sin(r) + ly * math.cos(r))
def pencil_pos(t):
    off = (2120.0, 1210.0)
    if t < TN0: return mix(off, note_tip(0.0), E("out", (t - TP0) / (TN0 - TP0)))
    if t < TN1: return note_tip(lin(t, TN0, TN1))
    if t < TL0: return mix(note_tip(1.0), ARC[0], E("io", (t - TN1) / (TL0 - TN1)))
    if t < TL1: return ARC[min(len(ARC) - 1, int(len(ARC) * lin(t, TL0, TL1)))]
    if t < TL1 + 0.12: return HEADS[0][min(2, int(3 * lin(t, TL1, TL1 + 0.12)))]
    return mix(ARC[-1], (ARC[-1][0] + 120, ARC[-1][1] + 80), E("out", (t - TL1 - 0.12) / 0.4))
def gate(c, t):
    bp = 1 + 0.05 * dmp(t - TTAX5, 3.0, 0.3) + 0.05 * dmp(t - TTAX6, 3.0, 0.3); bite = 14 * (dmp(t - TTAX6, 2.6, 0.25) if t >= TTAX6 else 0.0) + 8 * (dmp(t - TTAX5 - 0.3, 2.6, 0.3) if t >= TTAX5 + 0.3 else 0.0)
    cx, cy = (G0 + G1) / 2, (GT + GB) / 2; c.save(); c.translate(cx, cy); c.scale(bp, bp); c.translate(-cx, -cy)
    c.drawRRect(RR(G0 + 10, GT + 12, G1 + 10, GB + 12, 14), F(NAVY, 30)); c.drawRRect(RR(G0, GT, G1, GB, 14), F(NAVY)); c.drawRRect(RR(G0, GT, G1, GB, 14), S(NAVY, 6))
    L(c, "INCOME", cx, GT + 34, 30, CREAM, MONT, 900); L(c, "TAX", cx, GB - 34, 30, CREAM, MONT, 900)
    c.drawRect(R(G0 - 2, TY2 - 34, G1 + 2, TY2 + 34), F(GLASS)); c.drawLine(G0, TY2 - 34, G1, TY2 - 34, S(GOLD, 6)); c.drawLine(G0, TY2 + 34, G1, TY2 + 34, S(GOLD, 6))
    p = skia.Path(); n = 8; p.moveTo(G0 + 10, GB)                                    # teeth along the bottom
    for i in range(n): xa = G0 + 10 + (G1 - G0 - 20) * i / n; p.lineTo(xa + (G1 - G0 - 20) / n / 2, GB + 20 + bite); p.lineTo(xa + (G1 - G0 - 20) / n, GB)
    p.close(); c.drawPath(p, F(CREAM)); c.drawPath(p, S(NAVY, 4)); c.restore()
    if t >= TTAX5:
        k = 1 - lin(t, TTAX5 + 0.1, TTAX5 + 0.5); c.drawRRect(RR(G0 - 10, GT - 10, G1 + 10, GB + 10, 20), S(GOLD, 8, 255 * k)) if k > 0 else None
def token_pos(t):
    """chapter 7's 5%: in from the left, through the gate, down into the Roth jar"""
    if t < TTAX5 or t > TSAV5 + 0.75: return None
    if t < TTAX5 + 0.32: return (mix((150, TY2), (G0 + 10, TY2), E("in", (t - TTAX5) / 0.32)), 1.0)
    if t < TSAV5: return ((G0 + 20, TY2), 0.0)
    if t < TSAV5 + 0.35: return (mix((G1 - 10, TY2), (JR, TY2), E("out", (t - TSAV5) / 0.35)), 1.0)
    return ((JR, TY2 + (HOOK + 180 - TY2) * E("in", (t - TSAV5 - 0.35) / 0.4)), 1.0)
def rjar_level(t): return 0.30 + 0.05 * E("out", (t - TSAV5 - 0.75) / 0.3) * (t >= TSAV5 + 0.75) - 0.06 * lin(t, TRET7, TRET7 + 0.9)
def s_roth(c, t):
    ground(c)
    kb = lin(t, TOPP, TOPP + 0.45)                                                   # which side of the gate
    if kb > 0: K.wipe(c, "before tax", G0 - 18, 186, 30, LORA_I, 700, kb, anchor="r"); K.wipe(c, "after tax", G1 + 18, 186, 30, LORA_I, 700, lin(t, TOPP + 0.3, TOPP + 0.75))
    # the traditional jar from chapter 3 slides in from the left
    xt = -260 + (JT + 260) * E("out", (t - TFOUR4) / 0.5) if t >= TFOUR4 else None
    if xt is not None:
        bt = 1 + 0.06 * dmp(t - TFOUR4 - 0.5, 3.0, 0.3) + 0.07 * dmp(t - TEARL, 3.0, 0.3) + 0.05 * dmp(t - TINC7, 3.0, 0.3); kp = lin(t, TFOUR4 + 0.45, TFOUR4 + 0.7)
        vpipe(c, JT, TY2 + 26, TY2 + 26 + (JTOP - TY2 - 26) * kp); jar(c, xt, GY, "TRADITIONAL", "401(k)", 0.42, JS, bt)
    # the Roth jar comes up out of the floor
    if t >= TROTH3:
        u = E("back", (t - TROTH3) / 0.45); br = 1 + 0.07 * dmp(t - TKAY, 3.0, 0.3) + 0.06 * dmp(t - TRETN, 3.0, 0.3) + 0.06 * dmp(t - TROTH6, 3.0, 0.3) + 0.07 * dmp(t - TSAV5 - 0.75, 3.0, 0.3) + 0.05 * dmp(t - TPAID, 3.0, 0.3)
        kp = lin(t, TROTH3 + 0.35, TROTH3 + 0.6); vpipe(c, JR, TY2 + 26, TY2 + 26 + (JTOP - TY2 - 26) * kp)
        c.save(); c.clipRect(R(-200, -200, W + 200, GY + 4)); c.translate(0, 300 * (1 - u)); jar(c, JR, GY, "ROTH", "401(k)", rjar_level(t), JS, br, lin(t, TCOMES7, TCOMES7 + 0.3)); c.restore()
    if t >= TRET7:                                                                   # retirement: the money comes out, nothing stops it
        ks = pop(t, TRET7, 0.3); c.save(); c.translate(1745, GY); c.scale(ks, ks); c.drawRect(R(-7, -210, 7, 0), F(LEATH_D)); c.drawRect(R(-7, -210, 7, 0), S(NAVY, 4))
        bd = skia.Path(); bd.moveTo(-100, -270); bd.lineTo(80, -270); bd.lineTo(110, -240); bd.lineTo(80, -210); bd.lineTo(-100, -210); bd.close(); c.drawPath(bd, F(TEAL)); c.drawPath(bd, S(NAVY, 4.5))
        L(c, "RETIREMENT", -6, -240, 21, WHITE, MONT, 900); c.restore()
        for i in range(3):
            ti = TRET7 + 0.1 + 0.22 * i; u = (t - ti) / 0.7
            if 0 <= u: p = flight((JR + 135, GY - 52), (1640 + 70 * i, GY - 26), min(1.0, E("out", u)), 60); bill(c, p[0], p[1], 20 * (1 - min(1, u)) + 6 * i, 0.55)
    tube_fill(c, -60, W + 60, TY2)
    tp = token_pos(t)
    if tp and tp[1] > 0: token(c, *tp[0])
    tube_lines(c, -60, W + 60, TY2); gate(c, t)
    for x in (JT, JR): collar(c, x, TY2 + 30, 17, True) if (x == JT and t >= TFOUR4 + 0.45) or (x == JR and t >= TROTH3 + 0.35) else None
    if TTAX6 <= t < TTAX6 + 0.5:                                                      # the $7: one bill leaves Walt's top for the gate
        u = E("io", (t - TTAX6) / 0.45); p = flight((W2X + 16, W2Y - 0.7 * (LEG1 + 380 + 22)), ((G0 + G1) / 2, GB + 8), u, 60); bill(c, p[0], p[1], 140 * u, 0.8 * (1 - 0.5 * u))
    ks = stamp(t, TFIVE6, 0.18)
    if ks > 0: plate(c, "5% · ≈ $62 a week", JR, 516, 27, GOLD, NAVY, ks, -3, pad=14)
    ks = stamp(t, T7, 0.18)
    if ks > 0: plate(c, "≈ $7 more tax / week", 1320, 346, 30, CORAL, CREAM, ks * (1 + 0.1 * dmp(t - THIGH, 3.0, 0.3)), -3, pad=15)
    if t >= TTAGL: tag(c, *TAG_L, LATER, CORAL, pop(t, TTAGL, 0.3), 10 * dmp(t - TTAGL, 1.6, 0.12) + 9 * dmp(t - TEARL, 1.8, 0.15) + 8 * dmp(t - TINC7, 1.8, 0.15), 1)
    if t >= TALR7: tag(c, *TAG_R, PAID, TEAL, pop(t, TALR7, 0.3), -10 * dmp(t - TALR7, 1.6, 0.12), -1, chk=lin(t, TPAID, TPAID + 0.3))
    walt15(c, W2X, W2Y, W2S, A.params(t, fat=FAT2(t), bills=2 if t < TTAX6 else 1))
    if t >= TN0:                                                                     # the owner's pencil
        im = T(NOTE, NOTE_SZ, PENCIL, CAVEAT, 700); w, h_ = im.width(), im.height(); fr = lin(t, TN0, TN1)
        c.save(); c.translate(*NOTE_XY); c.rotate(NOTE_ROT); c.clipRect(R(-w / 2, -h_, -w / 2 + w * fr, h_)); pt = skia.Paint(AntiAlias=True); pt.setAlphaf(0.92)
        c.drawImage(im, -w / 2, -h_ / 2, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), pt); c.restore()
    if t >= TL0:
        K.pencil_part(c, ARC, ARC2, lin(t, TL0, TL1))
        for hd in HEADS:
            if t >= TL1: K.pencil_part(c, hd, hd, lin(t, TL1, TL1 + 0.12))
    if TP0 <= t < TL1 + 0.52: the_pencil(c, pencil_pos(t), 34, 640)

# ================================================================== 3. the court order
W3X, W3Y, W3S = 360, 885, 0.8; BX0, BXW, BY0, BY1 = 640, 1080, 580, 700; QW = BXW / 4
TANOTH = WT("c8", "another") - 0.05; TSIGNS = WT("c8", "signs") - 0.05; TCOURT = WT("c8", "court") - 0.1; TCHILD = WT("c8", "child") - 0.05; TDEBT = WT("c8", "debt") - 0.05
TMOST = WT("c9", "most") - 0.05; TFED9 = WT("c9", "federal") - 0.05; TPROT = WT("c9", "protects") - 0.05; TTHREE = WT("c9", "three") - 0.05; TQUART = WT("c9", "quarters") - 0.05
TLEFT = WT("c9", "left") - 0.05; TEXAM = WT("c10", "example") - 0.05; TBOTH = WT("c10", "both") - 0.05; TEMPTY = WT("c10", "empty") - 0.05
def claw_state(t):
    """(x, head y, open 0..1, lift of the last quarter)"""
    x, y, o, lq = 1180.0, -260.0, 1.0, 0.0
    if t >= TANOTH: y = -260 + (150 + 260) * E("out", (t - TANOTH) / 0.55)
    if t >= TANOTH + 0.55: y += 45 * E("io", (t - TANOTH - 0.55) / max(0.2, TCOURT - TANOTH - 0.55))
    if TANOTH + 0.55 <= t < TCOURT: o = 1 - 0.45 * abs(math.sin(math.pi * lin(t, TSIGNS, TSIGNS + 0.5)))         # the claw clacks once while it waits
    if t >= TCOURT: y = 195 + (300 - 195) * E("back", (t - TCOURT) / 0.35)
    y += 6 * dmp(t - TCHILD, 2.0, 0.2) + 6 * dmp(t - TDEBT, 2.0, 0.2)
    if t >= TQUART:
        u = E("io", (t - TQUART) / 0.45); x = 1180 + (BX0 + 3.5 * QW - 1180) * u; y = 300 + (BY0 - 128 - 300) * u
        o = 1 - 0.75 * lin(t, TQUART + 0.45, TQUART + 0.65); lq = 18 * E("out", (t - TQUART - 0.6) / 0.3) if t >= TQUART + 0.6 else 0.0
        tug = 14 * (dmp(t - TLEFT - 0.7, 2.0, 0.1) if t >= TLEFT + 0.7 else 0.0); lq += tug; y -= tug
    if t >= TEXAM:
        u = E("in", (t - TEXAM - 0.15) / 0.45) if t >= TEXAM + 0.15 else 0.0; o = 0.25 + 0.75 * lin(t, TEXAM, TEXAM + 0.15); lq *= 1 - lin(t, TEXAM, TEXAM + 0.2); y = y + (-300 - y) * u
    return x, y, o, lq
def claw(c, x, yh, o):
    c.drawRect(R(x - 10, -80, x + 10, yh - 34), F("#9AA3B8")); c.drawLine(x - 10, -80, x - 10, yh - 34, S(NAVY, 4)); c.drawLine(x + 10, -80, x + 10, yh - 34, S(NAVY, 4))
    for sx in (-1, 1):                                                               # two hooked fingers
        b = (x + sx * 90, yh + 38); m = (x + sx * (90 + 42 * o), yh + 108); tp = (x + sx * (90 + 42 * o - 58 + 32 * (1 - o)), yh + 140)
        p = skia.Path(); p.moveTo(*b); p.quadTo(m[0] + sx * 12, m[1] - 25, *m); p.quadTo(m[0], m[1] + 32, *tp); c.drawPath(p, S(NAVY, 27)); c.drawPath(p, S("#B9C0CF", 14))
    c.drawRRect(RR(x - 182, yh - 44, x + 182, yh + 44, 14), F(NAVY)); c.drawRRect(RR(x - 182, yh - 44, x + 182, yh + 44, 14), S(NAVY, 6)); L(c, "COURT ORDER", x, yh, 35, CREAM, MONT, 900)
def s_court(c, t):
    ground(c)
    kb = E("out", (t - CUT[2] - 0.1) / 0.45); fade = 1 - 0.6 * lin(t, TBOTH, TBOTH + 0.4); cx_, cy_, o, lq = claw_state(t)
    c.save(); c.translate(260 * (1 - kb), 0)
    if fade < 1: c.saveLayerAlpha(None, int(255 * fade))
    c.drawRect(R(BX0 + 8, BY0 + 10, BX0 + BXW + 8, BY1 + 10), F(NAVY, 32))
    for q in range(4):
        x0 = BX0 + q * QW; dy = -lq if q == 3 else 0.0; kq = lin(t, TTHREE + 0.1 * q, TTHREE + 0.1 * q + 0.15) if q < 3 else lin(t, TQUART + 0.1, TQUART + 0.3)
        col = GREEN if kq < 0.5 else (TEAL_L if q < 3 else CORAL_L); c.drawRect(R(x0, BY0 + dy, x0 + QW, BY1 + dy), F(col))
        c.drawOval(R(x0 + QW / 2 - 28, (BY0 + BY1) / 2 - 30 + dy, x0 + QW / 2 + 28, (BY0 + BY1) / 2 + 30 + dy), F(DGREEN, 120 if kq < 0.5 else 60))
        c.drawRect(R(x0, BY0 + dy, x0 + QW, BY1 + dy), S(NAVY, 5))
    ksh = lin(t, TANOTH, TCOURT + 0.3) * (1 - lin(t, TQUART, TQUART + 0.2))         # the claw's shadow on the pay
    if ksh > 0: c.drawOval(R(cx_ - 60 - 120 * ksh, BY0 - 14, cx_ + 60 + 120 * ksh, BY0 + 14), F(NAVY, 70 * ksh))
    kp = E("back", (t - TPROT) / 0.4) if t >= TPROT else 0.0                       # federal law: a shield over three quarters
    if kp > 0:
        top = BY0 - 132 * kp; p = skia.Path(); p.moveTo(BX0 - 10, BY1 + 8); p.lineTo(BX0 - 10, top + 40); p.quadTo(BX0 - 10, top, BX0 + 30, top); p.lineTo(BX0 + 3 * QW - 30, top); p.quadTo(BX0 + 3 * QW + 10, top, BX0 + 3 * QW + 10, top + 40); p.lineTo(BX0 + 3 * QW + 10, BY1 + 8)
        c.drawPath(p, F(TEAL, 60)); c.drawPath(p, S(TEAL, 7)); L(c, "PROTECTED", BX0 + 1.5 * QW, top + 52, 36, TEAL, MONT, 900, a=lin(t, TPROT + 0.2, TPROT + 0.45))
    if fade < 1: c.restore()
    K.wipe(c, "this week, after taxes", BX0, BY1 + 44, 30, LORA_I, 700, lin(t, CUT[2] + 0.5, CUT[2] + 0.95), a=fade)
    kl = pop(t, TLEFT, 0.3)
    if kl > 0: plate(c, "≈ $1,050", BX0 + 420, BY1 + 44, 28, GOLD, NAVY, kl, -2, pad=10, a=fade)
    kg = lin(t, TQUART + 0.5, TQUART + 0.85)
    if kg > 0: L(c, "up to ≈ $260", BX0 + 3.5 * QW, BY1 + 44, 30, CORAL, LORA_I, 700, a=kg * fade)
    c.restore()
    kt = 1 - lin(t, TQUART - 0.1, TQUART + 0.15)                                       # what the order is for (the tags leave when the claw moves)
    if TCHILD <= t and kt > 0: tag(c, cx_ - 182, cy_ + 10, "child support", CORAL, pop(t, TCHILD, 0.3) * kt, 10 * dmp(t - TCHILD, 1.6, 0.12), -1, 24)
    if TDEBT <= t and kt > 0: tag(c, cx_ + 182, cy_ + 10, "unpaid debt", CORAL, pop(t, TDEBT, 0.3) * kt, -10 * dmp(t - TDEBT, 1.6, 0.12), 1, 24)
    claw(c, cx_, cy_, o)
    for i, (txt, x) in enumerate((("Roth 401(k): $0", 960), ("Court order: $0", 1440))):
        ks = pop(t, TBOTH + 0.15 * i, 0.3)
        if ks > 0: plate(c, txt, x, 400, 36, TEAL, CREAM, ks * (1 + 0.08 * dmp(t - TEMPTY - 0.1 * i, 3.0, 0.3)), -2 + 4 * i, pad=17)
    walt15(c, W3X, W3Y, W3S, A.params(t, fat=0.785, bills=1))

# ================================================================== 4. the net, and the bank
TY4 = 300; BK0, BK1, BKT = 1480, 1880, 150; W4X, W4Y, W4S = 990, 885, 0.85; NX = 400; DOOR = (1680, 610); SLOT = (BK0 - 4, 742)
TNET = WT("c11", "net") - 0.12; TNINE = WT("c11", "nine") - 0.05; TDOLL = WT("c11", "dollars") - 0.03; TFOUR11 = WT("c11", "four") - 0.05; THEAL = WT("c11", "health") - 0.05; TKAY11 = WT("c11", "kay") - 0.05; TALRD11 = WT("c11", "already") - 0.05; TJOB = WT("c12", "job") - 0.05
TABOUT = WT("c12", "about") - 0.05; T77 = WT("c12", "seventy-seven") - 0.05; TCENTS = WT("c12", "cents") - 0.05; TEVERY12 = WT("c12", "every") - 0.05
TNEV = WT("c13", "never") - 0.08; TLANDS = WT("c13", "lands") - 0.05; TGOES = WT("c13", "goes") - 0.12; TBANK = WT("c13", "bank") - 0.05; TDEP = WT("c13", "deposit") - 0.05
TCARD = TDEP + 0.45; CARD_IN = TCARD + 0.42; HAND_R = (250, -170); CARD_OFF = (10, -50)
def cap4_x(t):
    if t < TNET: return -140.0
    if t < TGOES: return -140 + (W4X + 140) * E("back", (t - TNET) / 0.55)
    return W4X + (BK0 + 120 - W4X) * E("in", (t - TGOES) / 0.5)
def bank(c, t):
    bp = 1 + 0.03 * dmp(t - TGOES - 0.5, 3.0, 0.3) + 0.03 * dmp(t - TDEP, 3.0, 0.3); cx = (BK0 + BK1) / 2
    c.save(); c.translate(cx, GY); c.scale(bp, bp); c.translate(-cx, -GY)
    c.drawRect(R(BK0 + 12, BKT + 120, BK1 + 12, GY), F(NAVY, 30)); c.drawRect(R(BK0, BKT + 150, BK1, GY), F(PAPER2)); c.drawRect(R(BK0, BKT + 150, BK1, GY), S(NAVY, 6))
    ped = skia.Path(); ped.moveTo(BK0 - 30, BKT + 110); ped.lineTo(cx, BKT); ped.lineTo(BK1 + 30, BKT + 110); ped.close(); c.drawPath(ped, F(PAPER2)); c.drawPath(ped, S(NAVY, 6))
    c.drawRect(R(BK0 - 30, BKT + 110, BK1 + 30, BKT + 150), F(NAVY)); L(c, "BANK", cx, BKT + 72, 38, NAVY, MONT, 900)
    for x in (BK0 + 40, BK1 - 40): c.drawRect(R(x - 22, BKT + 150, x + 22, GY - 30), F(CREAM)); c.drawRect(R(x - 22, BKT + 150, x + 22, GY - 30), S(NAVY, 5))
    c.drawRect(R(BK0 - 20, GY - 30, BK1 + 20, GY), F(CREAM)); c.drawRect(R(BK0 - 20, GY - 30, BK1 + 20, GY), S(NAVY, 5))
    rot = 40 * E("io", (t - TGOES - 0.5) / 0.6) if t >= TGOES + 0.5 else 0.0
    c.drawCircle(*DOOR, 122, F("#C9CED9")); c.drawCircle(*DOOR, 122, S(NAVY, 7)); c.drawCircle(*DOOR, 92, S(NAVY, 3, 140))
    c.save(); c.translate(*DOOR); c.rotate(rot)
    for i in range(3): c.rotate(60); c.drawLine(-62, 0, 62, 0, S(NAVY, 9)); c.drawLine(-62, 0, 62, 0, S("#E8EBF2", 4))
    c.restore(); c.drawCircle(*DOOR, 20, F(GOLD)); c.drawCircle(*DOOR, 20, S(NAVY, 4))
    c.drawRRect(RR(SLOT[0] - 8, SLOT[1] - 9, SLOT[0] + 26, SLOT[1] + 9, 4), F(NAVY))
    c.restore()
    ks = stamp(t, TDEP, 0.18)
    if ks > 0: plate(c, "+ ≈ $947", DOOR[0], 418, 36, TEAL, CREAM, ks, -3, pad=16)
def big_dollar(c, t):
    if t < TABOUT: return
    k = pop(t, TABOUT, 0.3); x, y, s = NX - 40, 748, 2.2; xc = -66 + 132 * 0.77
    c.save(); c.translate(x, y); c.scale(k, k)
    c.save(); c.clipRect(R(-200, -200, xc * s, 200)); bill(c, 0, 0, 0, s); c.restore()
    if t < T77 + 0.15:
        c.save(); c.clipRect(R(xc * s, -200, 200, 200)); bill(c, 0, 0, 0, s); c.restore()
        if t >= T77 - 0.2: c.drawLine(xc * s, -100, xc * s, 100, S(NAVY, 4, 255, dash=(10, 8)))
    else:                                                                            # the part that never arrives drops away
        u = (t - T77 - 0.15) / 0.7
        if u < 1:
            c.save(); c.translate(xc * s, 260 * u * u); c.rotate(28 * u); c.translate(-xc * s, 0); c.saveLayerAlpha(None, int(255 * (1 - u)))
            c.clipRect(R(xc * s, -200, 200, 200)); bill(c, 0, 0, 0, s); c.restore(); c.restore()
    c.restore()
    ks = stamp(t, TCENTS, 0.18)
    if ks > 0: plate(c, "77¢", x - 30, y, 52, NAVY, CREAM, ks, -4, pad=16)
    K.wipe(c, "of every $1", x + 180, y + 10, 32, LORA_I, 700, lin(t, TEVERY12, TEVERY12 + 0.4))
    if ks > 0 and t >= TJOB: plate(c, "77¢", x - 30, y, 52, NAVY, CREAM, 1 + 0.12 * dmp(t - TJOB, 3.0, 0.3), -4, pad=16)
def s_bank(c, t):
    ground(c); bank(c, t)
    tube_fill(c, -60, BK0, TY4); x = cap4_x(t)
    if x < BK0 + 100:
        c.save(); c.clipRect(R(-200, 0, BK0 - 2, H)); capsule(c, x, TY4, 1.0, 0.0, t * 6 if TNET + 0.55 < t < TGOES else 0.0)
        if TLANDS <= t < TGOES: pass
        c.restore()
    tube_lines(c, -60, BK0, TY4); collar(c, BK0 - 6, TY4)
    if t >= TNINE:                                                                   # the net, counted while it is said
        v = int(round(NET * E("out", (t - TNINE) / max(0.2, TDOLL - TNINE)))) if t < TDOLL else int(round(NET)); kd = 1 + 0.12 * dmp(t - TDOLL, 3.0, 0.3) + 0.1 * dmp(t - TKAY11, 3.0, 0.3)
        L(c, "NET PAY", NX, 392, 28, NAVY, MONT, 900, a=lin(t, TNINE - 0.3, TNINE)); plate(c, f"≈ ${v}", NX, 456, 52, GOLD, NAVY, pop(t, TNINE - 0.25, 0.25) * kd, -2, pad=18)
        L(c, "a week", NX + 118, 474, 26, NAVY, LORA_I, 700, "l", a=lin(t, TDOLL, TDOLL + 0.3))
    for i, (txt, t0) in enumerate((("401(k): already out", TFOUR11), ("health insurance: already out", THEAL))):
        if t >= t0: plate(c, txt, NX, 562 + 52 * i, 23, TEAL, CREAM, pop(t, t0, 0.3) * (1 + 0.08 * dmp(t - TALRD11 - 0.1 * i, 3.0, 0.3)), -2 + 3 * i, pad=11)
    big_dollar(c, t)
    if TCARD <= t < CARD_IN:                                                          # the bank hands Walt a card
        u = E("out", (t - TCARD) / (CARD_IN - TCARD)); hx, hy = SC(W4X, W4Y, W4S, HAND_R[0] + CARD_OFF[0], HAND_R[1] + CARD_OFF[1]); p = flight(SLOT, (hx, hy), u, 110); card(c, p[0], p[1], -200 * (1 - u), 0.85)
    held = (1, lambda c_, wr: card(c_, wr[0] + CARD_OFF[0], wr[1] + CARD_OFF[1], -12, 1.0)) if t >= CARD_IN else None
    walt15(c, W4X, W4Y, W4S, A.params(t, fat=0.80, bills=2, held=held))

# ================================================================== 5. the year
W5X, W5Y, W5S = 1730, 885, 0.72; SX0, SY0, SX1, SY1 = 110, 170, 990, 700; F0, FY0, F1, FY1 = 1040, 190, 1560, 690; CAL = (1130, 200, 1400, 560)
TNEXT14 = WT("c14", "next") - 0.05; TEVERY14 = WT("c14", "every") - 0.05; TSTUB14 = WT("c14", "stub") - 0.05; TRUN = WT("c14", "running") - 0.05; TYEAR14 = WT("c14", "year") - 0.05
TENDS = WT("c15", "ends") - 0.05; TTOT = WT("c15", "totals") - 0.05; TGO = WT("c15", "go") - 0.08; TONE15 = WT("c15", "one") - 0.05; TW2 = WT("c15", "w") - 0.05
TNEXT16 = WT("c16", "next") - 0.1; THAPP = WT("c16", "happens") - 0.05; TAPR = WT("c16", "april") - 0.08
TC0, TC1 = TRUN + 0.1, TYEAR14 + 0.45
ROWS = [("Gross pay", GROSS, "$1,232", "≈ $64K"), ("Taxes", TAXW, "≈ $184", "≈ $9.6K"), ("401(k) + health", PREW, "≈ $101", "≈ $5.3K"), ("Net pay", NET, "≈ $947", "≈ $49K")]
W2BOX = [("1 Wages", "≈ $60K"), ("2 Federal tax withheld", "≈ $4.8K"), ("3 Social Security wages", "≈ $62K"), ("4 Social Security tax", "≈ $3.8K"), ("5 Medicare wages", "≈ $62K"), ("6 Medicare tax", "≈ $900")]
W2SRC = [0, 1, 0, 1, 0, 1]                                                              # which stub row each box's copy flies from (gross / taxes)
def week_of(t): return 1 if t < TC0 else min(52, 1 + int(51 * E("io", (t - TC0) / (TC1 - TC0))))
def ystub(c, t, dx=0.0):
    c.save(); c.translate(dx, 0); x0, y0, x1, y1 = SX0, SY0, SX1, SY1
    c.drawRRect(RR(x0 + 10, y0 + 12, x1 + 10, y1 + 12, 14), F(NAVY, 32)); c.drawRRect(RR(x0, y0, x1, y1, 14), F(PAPER2)); c.drawRRect(RR(x0, y0, x1, y1, 14), S(NAVY, 5))
    L(c, "PAY STUB", x0 + 34, y0 + 56, 44, NAVY, LORA, 700, "l"); wk = week_of(t); kw = 1 + 0.1 * dmp(t - TENDS, 3.0, 0.3)
    if t >= TRUN: plate(c, f"week {wk}" + (" of 52" if wk == 52 else ""), x1 - 120, y0 + 56, 24, TEAL if wk == 52 else NAVY, CREAM, kw, 0, pad=12)
    c.drawLine(x0 + 26, y0 + 96, x1 - 26, y0 + 96, S(NAVY, 3.5)); L(c, "THIS WEEK", 640, y0 + 128, 21, NAVY, MONT, 800, "r")
    ky = lin(t, TRUN, TRUN + 0.4)
    if ky > 0: K.wipe(c, "YEAR SO FAR", 944, y0 + 128, 21, MONT, 800, ky, anchor="r")
    for i, (lab, wv, this, yr) in enumerate(ROWS):
        y = y0 + 210 + 88 * i; hk = lin(t, TEVERY14 + 0.12 * i, TEVERY14 + 0.12 * i + 0.25) * (1 - lin(t, TEVERY14 + 0.12 * i + 0.45, TEVERY14 + 0.12 * i + 0.7))
        if hk > 0: c.drawRRect(RR(x0 + 18, y - 34, x1 - 18, y + 34, 10), F(GOLD, 210 * hk))
        if i == 3: c.drawRRect(RR(x0 + 18, y - 34, x1 - 18, y + 34, 10), S(NAVY, 3.5))
        L(c, lab, x0 + 36, y, 32, NAVY, LORA, 700 if i == 3 else 600, "l"); L(c, this, 640, y, 32, NAVY, ELITE, None, "r")
        if t >= TC0:
            n = week_of(t); txt = yr if n == 52 else f"${wv * n:,.0f}"; kg = 1 + 0.08 * dmp(t - TTOT - 0.06 * i, 3.0, 0.3)
            if t >= TTOT: c.drawRRect(RR(700, y - 30, 960, y + 30, 10), F(GOLD, 90 * (1 - lin(t, TTOT + 0.6, TTOT + 1.2))))
            L(c, txt, 944, y, 32, NAVY, ELITE, None, "r", sc=kg)
        if i < 3: c.drawLine(x0 + 26, y + 44, x1 - 26, y + 44, S(NAVY, 1.6, 90))
    c.drawLine(668, y0 + 104, 668, y1 - 24, S(NAVY, 2, 110)); c.restore()
def w2form(c, t, x0, y0, tremble=0.0):
    x1, y1 = x0 + (F1 - F0), y0 + (FY1 - FY0); jx = tremble * 3 * math.sin(t * 57); c.save(); c.translate(jx, 0)
    c.drawRRect(RR(x0 + 10, y0 + 12, x1 + 10, y1 + 12, 10), F(NAVY, 32)); c.drawRRect(RR(x0, y0, x1, y1, 10), F(WHITE)); c.drawRRect(RR(x0, y0, x1, y1, 10), S(NAVY, 5))
    kh = 1 + 0.2 * dmp(t - TW2, 3.0, 0.3); L(c, "W-2", x0 + 30, y0 + 52, 56, CORAL, MONT, 900, "l", sc=kh); L(c, "Wage and Tax Statement", x0 + 172, y0 + 44, 23, NAVY, LORA_I, 700, "l")
    L(c, "a simplified drawing of the form", x0 + 172, y0 + 74, 16, NAVY, LORA_I, 600, "l", a=0.7)
    for i, (lab, v) in enumerate(W2BOX):
        r_, q = i // 2, i % 2; bx0 = x0 + 22 + q * 244; by0 = y0 + 110 + r_ * 124; c.drawRect(R(bx0, by0, bx0 + 232, by0 + 112), S(NAVY, 3))
        L(c, lab, bx0 + 10, by0 + 22, 18, NAVY, MONT, 700, "l"); ta = TONE15 + 0.08 * i + 0.4
        if t >= ta: L(c, v, bx0 + 218, by0 + 72, 34, NAVY, ELITE, None, "r", sc=stamp(t, ta, 0.14, 1.4))
    c.restore()
def w2_slot(i, x0, y0): r_, q = i // 2, i % 2; return (x0 + 22 + q * 244 + 160, y0 + 110 + r_ * 124 + 72)
def calendar(c, t):
    if t < TNEXT16 + 0.15: return
    u = E("back", (t - TNEXT16 - 0.15) / 0.45); x0, y0, x1, y1 = CAL; dy = -700 * (1 - u)
    c.save(); c.translate(0, dy); c.drawRRect(RR(x0 + 10, y0 + 12, x1 + 10, y1 + 12, 12), F(NAVY, 32)); c.drawRRect(RR(x0, y0, x1, y1, 12), F(NAVY)); c.drawRRect(RR(x0, y0, x1, y1, 12), S(NAVY, 5))
    months = ["DEC", "JAN", "FEB", "MAR", "APRIL"]; tears = [THAPP, THAPP + 0.22, THAPP + 0.44, TAPR]; n = sum(1 for x in tears if t >= x)
    def page(m, a=1.0):
        c.drawRRect(RR(x0 + 14, y0 + 44, x1 - 14, y1 - 14, 8), F(WHITE, 255 * a)); c.drawRRect(RR(x0 + 14, y0 + 44, x1 - 14, y1 - 14, 8), S(NAVY, 4, 255 * a))
        L(c, m, (x0 + x1) / 2, (y0 + y1) / 2 + 14, 62 if len(m) < 5 else 56, CORAL if m == "APRIL" else NAVY, MONT, 900, a=a, sc=1 + (0.15 * dmp(t - TAPR, 3.0, 0.3) if m == "APRIL" else 0.0))
    page(months[n])
    for j in range(n):                                                                # torn pages fall away
        v = (t - tears[j]) / 0.4
        if v < 1: c.save(); c.translate(x0 + 14, y0 + 44); c.rotate(-50 * v); c.translate(-(x0 + 14) - 80 * v, -(y0 + 44) + 520 * v * v); page(months[j], (1 - v) ** 2); c.restore()
    for rx in (x0 + 70, x1 - 70): c.drawCircle(rx, y0 + 34, 13, F(CREAM)); c.drawCircle(rx, y0 + 34, 13, S(NAVY, 4))
    c.restore()
def s_year(c, t):
    ground(c)
    ki = E("out", (t - CUT[4] - 0.05) / 0.45); ko = E("in", (t - TNEXT16) / 0.45) if t >= TNEXT16 else 0.0
    if ko < 1: ystub(c, t, -1000 * (1 - ki) - 1100 * ko)
    if t >= TGO:
        u = E("out", (t - TGO) / 0.45); mv = E("io", (t - TNEXT16 - 0.05) / 0.5) if t >= TNEXT16 + 0.05 else 0.0
        fx = F0 + 900 * (1 - u) + (260 - F0) * mv; w2form(c, t, fx, FY0, lin(t, TAPR + 0.25, TAPR + 0.5))
        for i in range(6):                                                           # copies of the year's totals fly onto the form
            ti = TONE15 + 0.08 * i; v = (t - ti) / 0.4
            if 0 <= v < 1: p = flight((900, SY0 + 210 + 88 * W2SRC[i]), w2_slot(i, F0, FY0), E("io", v), 120); c.drawRRect(RR(p[0] - 40, p[1] - 18, p[0] + 40, p[1] + 18, 9), F(GOLD)); c.drawRRect(RR(p[0] - 40, p[1] - 18, p[0] + 40, p[1] + 18, 9), S(NAVY, 3.5))
    calendar(c, t)
    walt15(c, W5X, W5Y, W5S, A.params(t, fat=0.80, bills=2))

# ================================================================== Walt's acting
REST_L, REST_R = (-196, -76), (196, -76); HIP_L, HIP_R = (-150, -118), (150, -118)
FAT2 = Track(0.80).to(TTAX6 + 0.4, 0.785, 0.45, "back")
A = Actor("neutral", (-0.9, -0.75))
A.cut(0.0, "neutral", (-0.9, -0.75), -0.35, 0.3, HIP_L, HIP_R)
A.face(0.0, "neutral", 0.01, br=0.3); A.look.to(0.6, (-0.95, -0.85), 0.2, "io"); A.kick("tab", 0.2, 2); A.kick("tab", 0.6, 2)
A.look.to(TDONE - 0.02, (-0.99, -0.6), 0.1, "out"); A.face(TDONE + 0.05, "surprised", 0.16, br=0.5); A.kick("sq", TCAP1 + 0.1, -1.0).kick("lift", TCAP1 + 0.1, -6)
A.look.to(TCAP1 + 0.05, (-0.4, -0.95), 0.25, "io"); A.look.to(TCAP1 + 0.3, (0.0, -1.0), 0.25, "out"); A.turn.to(TCAP1 + 0.2, 0.0, 0.35); A.kick("sq", TCAP1 + 0.6, 1.3).kick("lift", TCAP1 + 0.6, -7)
A.face(TCAP1 + 0.6, "happy", 0.25); A.arms(TCAP1 + 0.55, L=(-215, -300), R=(215, -300), dur=0.4, ez="out")
A.look.to(TFEW, (-0.7, -0.95), 0.14, "out"); A.look.to(TFEW + 0.25, (0.85, -0.95), 0.4, "io"); A.face(TFEW + 0.2, "think", 0.3); A.arms(TFEW + 0.1, L=REST_L, R=REST_R, dur=0.45)
A.kick("tab", TLINES, 3); A.kick("sq", TOUT1 + 0.1, 0.8); A.arms(TLINES + 0.35, L=REST_L, R=REST_R, dur=0.45)
A.look.to(TTHESE, (0.0, -1.0), 0.14, "out"); A.look.to(TALR, (0.95, 0.25), 0.14, "out"); A.turn.to(TALR, 0.4, 0.35); A.face(TALR + 0.1, "neutral", 0.3, br=0.5)
A.pdirR.to(TALR - 0.2, -10.0, 0.01); A.arms(TALR, R=(240, -230), dur=0.4, lead="R"); A.gesture(TALR + 0.15, "pointR", 1.0); A.kick("sq", TTAXED + 0.05, 1.0); A.face(TTAXED + 0.1, "think", 0.25)
A.gesture(CUT[1] - 0.3, "pointR", 0.0, 0.2)
# Roth
A.cut(CUT[1], "neutral", (0.5, -0.5), 0.0, 0.0)
A.look.to(TROTH3, (0.95, 0.35), 0.14, "out"); A.turn.to(TROTH3, 0.4, 0.35); A.face(TROTH3 + 0.2, "happy", 0.3); A.kick("sq", TROTH3 + 0.45, 1.0).kick("lift", TROTH3 + 0.45, -5)
A.pdirR.to(TKAY - 0.4, 15.0, 0.01); A.arms(TKAY - 0.3, R=(250, -200), dur=0.4, lead="R"); A.gesture(TKAY - 0.1, "pointR", 1.0); A.kick("sq", TKAY + 0.05, 1.2).kick("lift", TKAY + 0.05, -6); A.gesture(TFOUR4 - 0.3, "pointR", 0.0, 0.2); A.arms(TFOUR4 - 0.2, R=REST_R, dur=0.4, lead="R")
A.look.to(TFOUR4 - 0.05, (-0.95, 0.3), 0.14, "out"); A.turn.to(TFOUR4, -0.4, 0.35); A.face(TFOUR4 + 0.3, "think", 0.3); A.kick("tab", TFOUR4 + 0.5, 3)
A.pdirL.to(TTAGL - 0.3, 195.0, 0.01); A.arms(TTAGL - 0.2, L=(-250, -205), dur=0.4); A.gesture(TTAGL, "pointL", 1.0); A.kick("sq", TEARL, 1.2).kick("lift", TEARL, -6); A.gesture(TOPP - 0.2, "pointL", 0.0, 0.2); A.arms(TOPP - 0.1, L=REST_L, dur=0.4)
A.look.to(TOPP, (-0.8, -0.85), 0.14, "out"); A.look.to(TOPP + 0.35, (0.8, -0.85), 0.35, "io"); A.turn.to(TOPP + 0.35, 0.3, 0.4); A.face(TORD, "aha", 0.25); A.kick("sq", TORD + 0.1, 1.2)
A.look.to(TTAX5 - 0.05, (-0.6, -0.95), 0.14, "out"); A.look.to(TTAX5 + 0.2, (0.0, -1.0), 0.2, "io"); A.look.to(TSAV5, (0.7, -0.95), 0.25, "io"); A.look.to(TSAV5 + 0.4, (0.95, 0.2), 0.35, "io"); A.kick("sq", TSAV5 + 0.75, 0.9)
A.look.to(TROTH6 - 0.05, (0.95, 0.15), 0.14, "out"); A.pdirR.to(TROTH6 - 0.4, 15.0, 0.01); A.arms(TROTH6 - 0.3, R=(250, -200), dur=0.4, lead="R"); A.gesture(TROTH6 - 0.1, "pointR", 1.0); A.face(TROTH6, "happy", 0.3); A.kick("sq", TFIVE6 + 0.1, 0.9)
A.gesture(TTAX6 - 0.3, "pointR", 0.0, 0.2); A.arms(TTAX6 - 0.25, R=REST_R, dur=0.3, lead="R"); A.look.to(TTAX6 - 0.05, (0.0, -1.0), 0.12, "out")
A.face(TTAX6 + 0.05, "surprised", 0.14, br=0.6); A.kick("sq", TTAX6 + 0.05, -1.3).kick("lift", TTAX6 + 0.05, -8).kick("sway", TTAX6 + 0.05, 4)
A.look.to(T7, (0.85, -0.6), 0.14, "out"); A.face(T7 + 0.1, "worried", 0.25, br=0.8); A.arms(T7 + 0.05, L=(-100, -212), R=(100, -212), dur=0.4, ez="out"); A.arms(THIGH + 0.45, L=REST_L, R=REST_R, dur=0.45)
A.look.to(TRETN, (0.95, 0.3), 0.14, "out"); A.kick("sq", TRETN + 0.1, 1.1).kick("lift", TRETN + 0.1, -6); A.look.to(TCOMES7, (0.95, 0.45), 0.14, "out"); A.turn.to(TCOMES7, 0.45, 0.35); A.face(TRET7, "happy", 0.3); A.kick("sq", TRET7 + 0.3, 1.2).kick("lift", TRET7 + 0.3, -5)
A.look.to(TINC7, (-0.95, -0.1), 0.14, "out"); A.turn.to(TINC7, -0.35, 0.35); A.face(TINC7 + 0.1, "think", 0.25); A.look.to(TALR7, (0.95, -0.1), 0.14, "out"); A.turn.to(TALR7, 0.35, 0.35)
A.face(TPAID, "joy", 0.22); A.kick("sq", TPAID + 0.05, 1.2).kick("lift", TPAID + 0.05, -6)
A.look.to(TN0 - 0.05, (-0.9, -0.95), 0.14, "out"); A.turn.to(TN0, -0.3, 0.4); A.face(TN0 + 0.2, "surprised", 0.2, br=0.5); A.look.to(TL0, (-0.6, -0.9), 0.14, "out"); A.look.to(TL0 + 0.05, (0.6, -0.9), TL1 - TL0, "io")
A.look.to(TL1 + 0.25, (0.0, 0.05), 0.14, "out"); A.turn.to(TL1 + 0.25, 0.0, 0.35); A.face(TL1 + 0.3, "think", 0.3, br=0.6); A.arms(TL1 + 0.2, L=(-232, -150), R=(232, -150), dur=0.4); A.kick("sq", TL1 + 0.4, 0.9)
# the court order
A.cut(CUT[2], "neutral", (0.9, -0.2), 0.3, 0.0)
A.look.to(TANOTH, (0.6, -0.9), 0.14, "out"); A.face(TANOTH + 0.1, "think", 0.3); A.kick("tab", TANOTH + 0.2, 3); A.look.to(TANOTH + 0.45, (0.95, -0.85), 0.14, "out"); A.face(TANOTH + 0.5, "worried", 0.25, br=0.6); A.kick("sq", TANOTH + 0.55, -1.0).kick("lift", TANOTH + 0.55, -5).kick("sway", TANOTH + 0.55, -3)
A.look.to(TCOURT + 0.2, (0.95, -0.7), 0.12, "out"); A.face(TCOURT + 0.25, "surprised", 0.14, br=0.6); A.kick("sq", TCOURT + 0.4, -1.3).kick("lift", TCOURT + 0.4, -8).kick("sway", TCOURT + 0.4, -4)
A.arms(TCOURT + 0.4, L=(-236, -200), R=(236, -210), dur=0.2, ez="out"); A.arms(TCOURT + 1.0, L=(-140, -166), R=(140, -166), dur=0.4); A.face(TCOURT + 0.9, "worried", 0.3, br=0.8)
A.look.to(TCHILD, (0.9, -0.55), 0.14, "out"); A.look.to(TDEBT, (0.99, -0.55), 0.14, "out"); A.tremble.to(TANOTH + 0.6, 0.6, 0.2); A.tremble.to(TCOURT, 0.0, 0.1); A.tremble.to(TCHILD, 0.7, 0.2); A.tremble.to(TFED9, 0.0, 0.2); A.kick("sq", TSIGNS + 0.25, -0.9).kick("sway", TSIGNS + 0.25, -3)
A.look.to(TFED9, (0.95, 0.25), 0.14, "out"); A.face(TFED9 + 0.1, "think", 0.3); A.arms(TFED9, L=REST_L, R=REST_R, dur=0.45)
A.face(TPROT + 0.1, "joy", 0.22); A.kick("sq", TPROT + 0.2, 1.3).kick("lift", TPROT + 0.2, -7); A.arms(TPROT + 0.15, L=(-150, -396), R=(150, -396), dur=0.4, ez="out")
A.look.to(TTHREE, (0.95, 0.3), 0.14, "out"); A.arms(TTHREE + 0.2, L=REST_L, R=REST_R, dur=0.45); A.look.to(TQUART + 0.2, (0.99, 0.1), 0.4, "io")
A.face(TQUART + 0.6, "worried", 0.25, br=0.6); A.kick("sq", TQUART + 0.65, -1.0).kick("lift", TQUART + 0.65, -5); A.look.to(TLEFT, (0.95, 0.4), 0.14, "out"); A.face(TLEFT + 0.3, "neutral", 0.3, br=0.4); A.kick("sq", TLEFT + 0.75, -0.9).kick("sway", TLEFT + 0.75, 3); A.face(TLEFT + 0.8, "worried", 0.25, br=0.7)
A.look.to(TEXAM, (0.95, -0.8), 0.14, "out"); A.face(TEXAM + 0.2, "happy", 0.3); A.look.to(TBOTH, (0.95, -0.35), 0.14, "out")
A.face(TEMPTY, "joy", 0.22); A.kick("sq", TEMPTY + 0.05, 1.4).kick("lift", TEMPTY + 0.05, -8); A.arms(TEMPTY + 0.05, L=(-150, -396), R=(150, -396), dur=0.4, ez="out")
# the bank
A.cut(CUT[3], "neutral", (-0.9, -0.6), -0.3, 0.0)
A.look.to(TNET + 0.1, (-0.6, -0.95), 0.2, "out"); A.look.to(TNET + 0.35, (0.0, -1.0), 0.3, "io"); A.turn.to(TNET + 0.35, 0.0, 0.35); A.face(TNET + 0.4, "happy", 0.3); A.kick("sq", TNET + 0.55, 1.0).kick("lift", TNET + 0.55, -6)
A.look.to(TNINE - 0.1, (-0.95, -0.35), 0.14, "out"); A.turn.to(TNINE, -0.4, 0.35)
for _i in range(3): A.kick("tab", TNINE + 0.45 * _i, 2.2)
A.face(TDOLL, "joy", 0.22); A.kick("sq", TDOLL + 0.05, 1.3).kick("lift", TDOLL + 0.05, -7); A.look.to(TFOUR11, (-0.95, 0.05), 0.14, "out"); A.face(TFOUR11 + 0.1, "happy", 0.3); A.kick("tab", THEAL + 0.1, 3)
A.pdirL.to(TFOUR11 - 0.4, 200.0, 0.01); A.arms(TFOUR11 - 0.3, L=(-255, -215), dur=0.4); A.gesture(TFOUR11 - 0.1, "pointL", 1.0); A.kick("sq", THEAL, 0.9).kick("lift", THEAL, -5); A.kick("sq", TKAY11, 1.2).kick("lift", TKAY11, -7); A.look.to(TKAY11, (-0.95, -0.3), 0.14, "out")
A.gesture(TALRD11, "pointL", 0.0, 0.2); A.arms(TALRD11 + 0.1, L=(-232, -150), R=(232, -150), dur=0.4); A.face(TALRD11 + 0.1, "neutral", 0.3, br=0.5); A.kick("sq", TALRD11 + 0.3, 1.0)
A.arms(TABOUT - 0.3, L=REST_L, R=REST_R, dur=0.45)
A.look.to(TABOUT, (-0.95, 0.5), 0.14, "out"); A.face(TABOUT + 0.1, "think", 0.3); A.face(T77 + 0.2, "surprised", 0.16, br=0.5); A.kick("sq", T77 + 0.2, -1.0).kick("lift", T77 + 0.2, -5); A.look.to(T77 + 0.25, (-0.7, 0.9), 0.3, "io")
A.look.to(TCENTS, (-0.95, 0.45), 0.14, "out"); A.face(TEVERY12, "neutral", 0.3, br=0.5); A.kick("sq", TEVERY12 + 0.2, 0.8); A.look.to(TJOB, (0.0, 0.05), 0.14, "out"); A.turn.to(TJOB, 0.0, 0.35); A.arms(TJOB, L=(-232, -150), R=(232, -150), dur=0.4); A.face(TJOB + 0.1, "think", 0.3, br=0.7); A.kick("sq", TJOB + 0.3, 1.1).kick("lift", TJOB + 0.3, -5); A.arms(TNEV - 0.45, L=REST_L, R=REST_R, dur=0.35)
A.look.to(TNEV - 0.1, (0.0, -1.0), 0.14, "out"); A.turn.to(TNEV - 0.1, 0.0, 0.35); A.face(TNEV, "joy", 0.25); A.arms(TNEV, L=(-236, -330), R=(236, -330), dur=0.4, ez="out"); A.kick("sq", TLANDS, 1.2).kick("lift", TLANDS, -6)
A.look.to(TGOES + 0.05, (0.6, -0.95), 0.12, "out"); A.look.to(TGOES + 0.25, (0.99, -0.6), 0.3, "out"); A.turn.to(TGOES + 0.1, 0.45, 0.35); A.face(TGOES + 0.15, "surprised", 0.14, br=0.6)
A.kick("sq", TGOES + 0.15, -1.2).kick("sway", TGOES + 0.15, 5); A.arms(TGOES + 0.45, L=(-140, -166), R=(140, -166), dur=0.4); A.face(TBANK + 0.2, "worried", 0.3, br=0.8)
A.look.to(TDEP, (0.99, -0.35), 0.14, "out"); A.kick("tab", TDEP + 0.1, 3)
A.arms(TCARD - 0.1, R=HAND_R, dur=0.4, lead="R"); A.look.to(TCARD, (0.95, 0.2), 0.14, "out"); A.look.to(TCARD + 0.1, (0.5, 0.3), CARD_IN - TCARD - 0.1, "io")
A.arms(CARD_IN + 0.1, R=(170, -290), dur=0.4, lead="R", arc=0.0); A.look.to(CARD_IN + 0.15, (0.55, -0.35), 0.3, "io"); A.face(CARD_IN + 0.15, "neutral", 0.3, br=0.9); A.kick("sq", CARD_IN + 0.1, 0.8)
# the year
A.cut(CUT[4], "neutral", (-0.95, -0.3), -0.35, 0.0)
A.look.to(TEVERY14, (-0.95, -0.6), 0.14, "out"); A.look.to(TEVERY14 + 0.1, (-0.95, 0.1), 0.5, "io"); A.face(TSTUB14, "think", 0.3); A.kick("tab", TSTUB14 + 0.1, 3)
A.pdirL.to(TNEXT14 - 0.2, 185.0, 0.01); A.arms(TNEXT14 - 0.1, L=(-255, -225), dur=0.4); A.gesture(TNEXT14 + 0.1, "pointL", 1.0); A.kick("sq", TSTUB14, 1.1).kick("lift", TSTUB14, -6); A.gesture(TRUN - 0.1, "pointL", 0.0, 0.2); A.arms(TRUN, L=REST_L, dur=0.4)
A.look.to(TRUN, (-0.95, -0.2), 0.14, "out"); A.face(TRUN + 0.1, "surprised", 0.16, br=0.5)
for _i in range(4): A.kick("sq", TC0 + 0.3 * _i, 0.9).kick("tab", TC0 + 0.3 * _i, 2)
A.face(TC1, "joy", 0.22); A.kick("sq", TC1, 1.3).kick("lift", TC1, -7); A.arms(TC1, L=(-150, -396), R=(150, -396), dur=0.4, ez="out"); A.arms(TENDS + 0.3, L=REST_L, R=REST_R, dur=0.45)
A.look.to(TTOT, (-0.95, -0.1), 0.14, "out"); A.face(TTOT + 0.2, "happy", 0.3); A.look.to(TGO + 0.1, (-0.95, -0.35), 0.14, "out"); A.look.to(TONE15 + 0.2, (-0.7, -0.2), 0.4, "io"); A.face(TONE15 + 0.3, "think", 0.3)
A.face(TW2, "aha", 0.25); A.kick("sq", TW2 + 0.05, 1.0)
A.look.to(TNEXT16 + 0.3, (-0.95, -0.55), 0.14, "out"); A.face(TNEXT16 + 0.4, "neutral", 0.3, br=0.4)
for _i, _x in enumerate((THAPP, THAPP + 0.22, THAPP + 0.44)): A.kick("tab", _x + 0.05, 2.5); A.kick("sq", _x + 0.05, 0.6)
A.face(TAPR + 0.05, "worried", 0.22, br=0.9); A.kick("sq", TAPR + 0.1, -1.2).kick("lift", TAPR + 0.1, -6); A.tremble.to(TAPR + 0.3, 0.7, 0.3)
A.look.to(TAPR + 0.9, (0.0, 0.05), 0.14, "out"); A.turn.to(TAPR + 0.9, 0.0, 0.4); A.kick("sq", TAPR + 1.3, 0.8)
A.blinks = [1.6, TCAP1 + 0.9, TOUT1 + 0.5, TTAXED + 0.6, CUT[1] + 0.4, TROTH3 + 0.8, TFOUR4 + 0.9, TORD + 0.6, TSAV5 + 0.9, TFIVE6 + 0.5, T7 + 0.9, TRET7 + 0.7, TINC7 + 0.5, TPAID + 0.5, TL1 + 0.6,
            CUT[2] + 0.4, TCOURT + 1.2, TDEBT + 0.6, TPROT + 0.9, TQUART + 1.0, TLEFT + 0.6, TBOTH + 0.4, TEMPTY + 0.7,
            CUT[3] + 0.4, TNET + 1.0, TDOLL + 0.7, THEAL + 0.6, T77 + 0.9, TEVERY12 + 0.6, TLANDS + 0.6, TBANK + 0.5, TDEP + 0.6, CARD_IN + 0.5,
            CUT[4] + 0.4, TSTUB14 + 0.5, TC1 + 0.7, TTOT + 0.5, TW2 + 0.5, THAPP + 0.8, TAPR + 1.1, TAPR + 2.3]

SCENES = [s_tube, s_roth, s_court, s_bank, s_year]
ZOOM = [(1.0, W / 2, 560)] * 5
CHIPS = [(0.3, CS("c2") - 0.1, f"Taxes this week (ch. 4–6): federal ${FED:.2f} · Social Security ${SS:.2f} · Medicare ${MED:.2f} · Texas $0"),
         (CS("c2"), CUT[1] - 0.05, "After-tax deductions come out of pay that income tax has already counted"),
         (CS("c3"), CS("c4") - 0.1, "IRS, Designated Roth accounts FAQ (2 Aug 2026): Roth 401(k) money is taxed the year it's saved"),
         (CS("c4"), CS("c6") - 0.1, "Traditional 401(k) (ch. 3): income tax waits until the money comes out · Roth: tax first"),
         (CS("c6"), T7 - 0.1, f"exact: 5% × $1,232 = ${K401:.2f} a week · Social Security and Medicare count it either way"),
         (T7, CS("c7") - 0.1, f"exact: 12% × ${K401:.2f} = ${ROTH_UP:.2f} · federal ${FED:.2f} → ${ROTH_FED:.2f} · take-home ${NET:.2f} → ${ROTH_NET:.2f}"),
         (CS("c7"), CUT[2] - 0.05, "IRS (same FAQ): a qualified Roth withdrawal isn't taxed: after 5 years, and from age 59½"),
         (CS("c8"), CS("c9") - 0.1, "U.S. Dept. of Labor: a court order (garnishment) is taken from pay after the taxes the law requires"),
         (CS("c9"), TLEFT - 0.1, "DOL Fact Sheet #30: most debts can take ≤ 25% of it · child support: up to 50–65% · taxes: other rules"),
         (TLEFT, CS("c10") - 0.1, f"exact: ${DISP:,.2f} after taxes · 25% = ${GARN:.2f} · the 401(k) and health insurance still count"),
         (CS("c10"), CUT[3] - 0.05, "Texas Const. art. XVI §28: under state law, only child or spousal support can garnish wages"),
         (CS("c11"), CS("c12") - 0.1, f"exact: $1,232 − ${K401:.2f} − ${HEALTH:.2f} − ${SS:.2f} − ${MED:.2f} − ${FED:.2f} − $0 = ${NET:.2f}"),
         (CS("c12"), CS("c13") - 0.1, f"exact: ${NET:.2f} ÷ $1,232 = {CENTS * 100:.1f}%"),
         (CS("c13"), CUT[4] - 0.05, "PayrollOrg, Getting Paid In America 2025: 92.7% of workers surveyed are paid by direct deposit"),
         (CS("c14"), CS("c15") - 0.1, f"exact, 52 weeks: gross ${Y_G:,.0f} · taxes ${Y_T:,.2f} · 401(k) + health ${Y_P:,.2f} · net ${Y_N:,.2f}"),
         (CS("c15"), TONE15, "IRS: every employer files a W-2 for each worker: the year's pay and the taxes withheld"),
         (TONE15, CS("c16") - 0.1, f"W-2 box 1 ≈ $60K, not $64K: the 401(k) and health insurance are left out (ch. 3) · exact ${W2[0]:,.2f}"),
         (CS("c16"), DUR - 0.4, "Sources: IRS · U.S. Dept. of Labor · Texas Constitution · PayrollOrg via Nacha · opened 4 Dec 2026")]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    [P_(x, "step") for x in np.arange(0.18, TDONE, 0.385)]; [P_(x, "tick") for x in np.arange(0.1, TDONE, 0.4)]; P_(TDONE, "sparkle"); P_(TCAP1, "zip"); P_(TCAP1 + 0.55, "thud"); P_(TCAP1 + 0.65, "step")
    P_(TFEW); P_(TFEW + 0.18); P_(TLINES + 0.1, "tick"); P_(TALR, "pop"); P_(TALR + 0.05, "zip"); P_(TTAXED, "thud")
    P_(CUT[1] + 0.1, "tick"); P_(TKAY, "thud"); P_(TKAY + 0.05, "step"); P_(TRETN, "pop"); P_(TRETN + 0.1, "step"); P_(TROTH3, "whoosh"); P_(TROTH3 + 0.45, "thud"); P_(TROTH3 + 0.4, "tick"); P_(TFOUR4, "zip"); P_(TFOUR4 + 0.5, "thud"); P_(TTAGL, "pop"); P_(TEARL, "step"); P_(TOPP, "tick"); P_(TORD + 0.1, "step")
    P_(TTAX5, "zip"); P_(TTAX5 + 0.32, "thud"); P_(TSAV5, "zip"); P_(TSAV5 + 0.75, "pop"); P_(TROTH6, "tick"); P_(TFIVE6, "thud"); P_(TTAX6, "whoosh"); P_(TTAX6 + 0.45, "thud"); P_(T7, "thud"); P_(T7 + 0.05, "step")
    P_(TCOMES7, "tick"); P_(TRET7); [P_(TRET7 + 0.1 + 0.22 * i + 0.6, "step") for i in range(3)]; P_(TINC7, "tick"); P_(TALR7, "pop"); P_(TPAID, "sparkle")
    P_(TP0, "whoosh"); [P_(TN0 + (TN1 - TN0) * i / 4, "tick") for i in range(4)]; [P_(TL0 + (TL1 - TL0) * i / 3, "tick") for i in range(3)]; P_(TL1 + 0.35, "step")
    P_(TANOTH, "zip"); P_(TANOTH + 0.55, "step"); P_(TSIGNS + 0.1, "tick"); P_(TSIGNS + 0.35, "tick"); P_(TCOURT, "whoosh"); P_(TCOURT + 0.45, "thud"); P_(TCOURT + 0.4, "step"); P_(TCHILD); P_(TDEBT); P_(TFED9, "tick"); P_(TPROT, "zip"); P_(TPROT + 0.4, "thud")
    [P_(TTHREE + 0.1 * q, "tick") for q in range(3)]; P_(TQUART, "zip"); P_(TQUART + 0.6, "thud"); P_(TLEFT, "pop"); P_(TLEFT + 0.75, "thud"); P_(TEXAM, "whoosh"); P_(TBOTH); P_(TBOTH + 0.15); P_(TEMPTY, "sparkle"); P_(TEMPTY + 0.05, "step")
    P_(TNET, "zip"); P_(TNET + 0.55, "thud"); P_(TNINE - 0.25); [P_(TNINE + 0.3 * i, "tick") for i in range(5)]; P_(TDOLL, "thud"); P_(TDOLL + 0.05, "step"); P_(TFOUR11, "pop"); P_(TKAY11, "step"); P_(THEAL, "pop"); P_(THEAL + 0.05, "step"); P_(TALRD11 + 0.3, "step")
    P_(TABOUT); P_(T77 - 0.2, "tick"); P_(T77 + 0.15, "whoosh"); P_(TCENTS, "thud"); P_(TEVERY12, "tick"); P_(TJOB, "pop"); P_(TJOB + 0.3, "step")
    P_(TNEV, "pop"); P_(TLANDS, "step"); P_(TGOES, "zip"); P_(TGOES + 0.5, "thud"); P_(TGOES + 0.6, "tick"); P_(TDEP, "thud"); P_(TDEP + 0.05, "sparkle"); P_(TCARD, "zip"); P_(CARD_IN, "pop"); P_(CARD_IN + 0.1, "step")
    P_(CUT[4] + 0.05, "zip"); P_(TEVERY14, "tick"); P_(TEVERY14 + 0.36, "tick"); P_(TSTUB14, "step"); P_(TRUN, "zip"); [P_(TC0 + 0.12 * i, "tick") for i in range(0, 11, 2)]; P_(TC1, "thud"); P_(TC1 + 0.05, "sparkle")
    P_(TENDS, "pop"); P_(TTOT, "tick"); P_(TGO, "whoosh"); P_(TGO + 0.45, "step"); [P_(TONE15 + 0.08 * i + 0.4, "tick") for i in range(0, 6, 2)]; P_(TW2, "thud")
    P_(TNEXT16, "whoosh"); P_(TNEXT16 + 0.6, "thud"); [P_(x, "zip") for x in (THAPP, THAPP + 0.22, THAPP + 0.44)]; P_(TAPR, "zip"); P_(TAPR + 0.08, "thud"); P_(TAPR + 0.1, "step")
    return E_

if __name__ == "__main__": film.cli(events)
