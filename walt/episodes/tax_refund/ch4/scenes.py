"""The Anatomy of a Tax Refund (Walt #2), chapter 4 "Money that was never withheld". 16:9, 60 fps, voice D @ 1.0, long-form tempo, Walt v1.5.
Own plot: a second jar slides onto Walt's lab table: another return, not his. Less was paid in, and its tax line starts low. Credits arrive as
coupons and each one pulls that line down; the second one runs out of tax: the line stops at zero, on the table top, and the coupon rattles.
A gold coupon keeps going: the line sinks through the table, and what lies below zero comes back up as a block that was never in the jar and
drops on top of what was paid in. That refund is bigger than everything payroll ever took (the owner pencils "more than paid in?"). Walt
checks his own jar: no coupon there; his brick is the other kind. Either kind still has a trip to make: a tag with three empty rings lands
on the brick (chapter 5).
Made under the "fewer numbers" rule (growth-plan-decisions.md, 10 Dec 2026): the voice says one amount (about $8,000) and one anchor (zero);
the other jar is an illustration, not to scale, and carries no amounts. Chips name the source, no arithmetic.
Figures: episodes/tax_refund/figures.py and sources.json (opened 11 Dec 2026): IRS, Refundable tax credits (most credits stop at $0, a
refundable credit pays the rest as a refund); IRS EITC tables, tax year 2026 (maximum $8,231 with three or more qualifying children).
usage: walt build tax_refund/ch4 · walt sheet tax_refund/ch4 T ... · walt check tax_refund/ch4"""
import math, random
import skia
from waltkit.scene import *
from waltkit.marks import T, L, pin, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I
from waltkit.props.pencil import Note, Pencil, stroke, loop
from waltkit.props.plate import wipe
from episodes.tax_refund.figures import F as FG   # FG: the figures (F is the fill paint of waltkit.draw)
from episodes.tax_refund.props import brick, walt, BRW, BRH
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS
def said(name): return FG.fig[name].said[0][1]                                    # the round figure of figures.py (asserted there)
S8K = said("eitc_max"); assert S8K == 8000
PAID, TAX, OVER = FG["paid_in"], FG["tax"], FG["refund"]
DGOLD, DTEAL = "#B98A26", "#2C6E75"

CUT = [0.0, CS("c3") - 0.4, CS("c6") - 0.4, CS("c10") - 0.4, DUR]                    # another return · credits, down to zero · below zero · Walt's own jar
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])

# ================================================================== the set: one lab table, two jars
WX, WY, WS, BSP, DEPTH = 270, 885, 0.84, 1.15, 30.0                               # Walt, the brick back in his top (as on chapter 1's plate)
TBY, TX0, TX1 = 620.0, 540.0, 1470.0                                              # the table top
Y0 = TBY - 10.0                                                                   # the jars' floor: zero
JW, HWW = 730.0, 84.0; PXW = 300.0 / PAID; YTW, YPW = Y0 - TAX * PXW, Y0 - PAID * PXW   # Walt's jar, to scale: the tax, and where what was paid in reached
JO, HWO = 1180.0, 96.0; HPO, BLKH = 170.0, 150.0                                  # the other return (an illustration): paid in; what the refundable credit pays out
LINE = [96.0, 48.0, 0.0, -BLKH]                                                  # its tax line, px above zero: at first, after each coupon
JTOP = 250.0
def jar_rr(jx, hw): return RR(jx - hw - 8, JTOP, jx + hw + 8, TBY - 2, 24), RR(jx - hw - 3, JTOP + 4, jx + hw + 3, TBY - 7, 19), RR(jx - hw - 16, JTOP - 14, jx + hw + 16, JTOP + 8, 10)
GW, IW, RW = jar_rr(JW, HWW); GO, IO, RO = jar_rr(JO, HWO)
CPX = JO + HWO + 105.0; SLOT = [(CPX, 428.0), (CPX, 364.0), (CPX, 300.0)]             # where the coupons stick, beside the jar
EX = 1685.0                                                                       # the credit's name and its amount

# ------------------------------------------------------------------ beats
TSTOPJ = 0.55
TNAME = WT("c1", "another") - 0.05; TWN = WT("c1", "walt")
TLESS = WT("c2", "less"); TLOWL = WT("c2", "tax") - 0.1
TCA = WT("c3", "credits") - 0.05; TPULL1 = WT("c3", "pulls")
TZERO = WT("c4", "zero"); TZ0 = TZERO - 0.4; TCB = min(WT("c4", "most") + 0.05, TZ0 - 0.3)
TCANCEL = WT("c5", "cancel"); TCANT = WT("c5", "can't"); TPAST = WT("c5", "past")
TCC = WT("c6", "few"); TKEEP = WT("c6", "keep"); TRFB = WT("c6", "refundable")
TBELOW = WT("c7", "below"); TZB = WT("c7", "zero"); TNOTAX = WT("c7", "tax"); TCANC = WT("c7", "cancel"); TREST = WT("c7", "rest"); TUP2 = TREST + 0.75; TLANDB = TREST + 1.35
TEIC = WT("c8", "earned"); TCRD = WT("c8", "credit"); TREACH = WT("c8", "reach"); T8K = WT("c8", "eight") - 0.05
TREFO = WT("c9", "reefund"); TEVERY = WT("c9", "everything"); TTOOK = WT("c9", "took")
TP0 = CE("c9") + 0.12; TLOOP0, TLOOP1 = TP0 + 0.3, TP0 + 0.75; TW0, TW1 = TP0 + 0.85, TP0 + 1.4; TSHRUG = TW1 + 0.1
TCHK = WT("c10", "checks"); TOWNJ = WT("c10", "own"); TNO = WT("c10", "no")
TOWNR = WT("c11", "refund"); TOTHER = WT("c11", "other"); TOWN = WT("c11", "own"); TBACK = WT("c11", "back")
TTAG = WT("c12", "make") - 0.1
assert TCA < TPULL1 < TCB < TZ0 < TZERO < TCC < TKEEP + 0.6 <= TBELOW + 0.3 and TREST < TUP2 < TLANDB < TEIC + 0.6
LN = Track(LINE[0]).to(TPULL1, LINE[1], 0.45, "io").to(TZ0, LINE[2], 0.4, "in").to(TKEEP, LINE[3], 0.6, "io")   # the other return's tax line
BLK = Track((JO, Y0 + BLKH / 2), "pt").to(TREST, (JO - 236, Y0 + BLKH / 2), 0.35, "io").to(TREST + 0.35, (JO - 236, 172.0), 0.4, "io").to(TUP2, (JO, 172.0), 0.35, "io", 0.12).to(TREST + 1.1, (JO, Y0 - HPO - BLKH / 2), 0.25, "in")   # out from under the table, up between the jars, over the rim, in
def xo(t): return 640.0 * (1 - E("out", t / TSTOPJ)) if t < TSTOPJ else 0.0        # the other jar slides in from the right

# ------------------------------------------------------------------ the owner's pencil: the block that was never paid in
LOOP, LOOPB = loop(JO, Y0 - HPO - BLKH / 2, 122, 98, random.Random(41), rot=-3)
NOTE = Note("more than paid in?", (1685, 556), -4.0, 58); PEN = Pencil(TP0).trace(LOOP, TLOOP0, TLOOP1).write(NOTE, TW0, TW1)
assert 1685 + T("more than paid in?", 58, PENCIL, CAVEAT, 700).width() / 2 < W - 30, "the note leaves the frame"

# ------------------------------------------------------------------ drawing
def table(c, t):
    for x in (TX0 + 40, TX1 - 60): c.drawRect(R(x, TBY + 24, x + 20, GY), F(NAVY))
    c.drawRRect(RR(TX0 + 6, TBY + 8, TX1 + 6, TBY + 34, 8), F(NAVY, 30)); box(c, RR(TX0, TBY, TX1, TBY + 26, 8), WHITE, 7)
    if t >= TZERO:                                                                # zero: the table top under the other jar
        g = max(0.0, dmp(t - TZERO, 2.0, 0.3)) + max(0.0, dmp(t - TZB, 2.0, 0.3)); c.drawRect(R(JO - HWO - 8, TBY + 4, JO + HWO + 8, TBY + 22), F(GOLD, 90 + 150 * g))
        L(c, "ZERO", JO, TBY + 13, 18, NAVY, MONT, 800, sc=pop(t, TZERO, 0.2) * (1 + 0.3 * g))
def fill(c, jx, hw, yt, yb, col, lcol, la=150):
    c.drawRect(R(jx - hw - 4, yt, jx + hw + 4, yb), F(col)); y = Y0 - 7.7
    while y > yt: c.drawLine(jx - hw - 2, y, jx + hw + 2, y, S(lcol, 1.6, la)); y -= 7.7
    c.drawLine(jx - hw - 4, yt, jx + hw + 4, yt, S(NAVY, 4))
def front(c, G, RIM, jx, hw):
    c.drawRRect(G, S(NAVY, 6)); c.drawLine(jx - hw + 8, JTOP + 34, jx - hw + 8, JTOP + 84, S(WHITE, 6, 210)); c.drawRRect(RIM, F(PAPER2)); c.drawRRect(RIM, S(NAVY, 6))
def coupon(c, x, y, k=1.0, gold=False, txt="CREDIT", a=1.0, rot=0.0, ghost=False):
    if k <= 0 or a <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); r = RR(-90, -27, 90, 27, 6)
    if ghost: c.drawRRect(r, F(PAPER2, 120 * a)); c.drawRRect(r, S(NAVY, 4, 210 * a, dash=(10, 7))); L(c, "?", 0, 0, 36, NAVY, LORA, 700, a=0.6 * a); c.restore(); return
    c.drawRRect(RR(-84, -19, 96, 35, 6), F(NAVY, 34 * a)); c.drawRRect(r, F(GOLD if gold else PAPER2, 255 * a)); c.drawRRect(r, S(NAVY, 4.5, 255 * a))
    c.drawLine(-58, -22, -58, 22, S(NAVY, 2.5, 200 * a, dash=(5, 5)))                # the stub, with what a credit does to the tax: down
    for x0, y0, x1, y1 in ((-74, -12, -74, 11), (-74, 12, -81, 3), (-74, 12, -67, 3)): c.drawLine(x0, y0, x1, y1, S(CORAL, 4, 255 * a))
    L(c, txt, 16, 1, 19 if len(txt) > 6 else 22, NAVY, MONT, 800, a=a); c.restore()
def stuck(t, i, tstick):
    """a coupon's (x, y, rotation) as it flies in from the right and sticks in its slot; None before it is on screen"""
    if t < tstick - 0.35: return None
    u = E("out", (t - tstick + 0.35) / 0.35); x, y = SLOT[i]; return (x + 620 * (1 - u), y - 70 * (1 - u), 14 * (1 - u))

def walts_jar(c, t):
    rat = 1.0 * dmp(t - TSTOPJ, 3.0, 0.3)                                         # it rattles when the other jar arrives
    c.drawOval(R(JW - HWW - 26, TBY - 9, JW + HWW + 26, TBY + 9), F(NAVY, 34)); c.save(); c.translate(JW, TBY); c.rotate(rat); c.translate(-JW, -TBY)
    c.drawRRect(GW, F(WHITE, 120)); c.save(); c.clipRRect(IW, True); fill(c, JW, HWW, YTW, Y0 + 6, GREEN, DGREEN); c.restore()
    pu = (0.5 + 0.5 * math.sin((t - TOTHER) * 9)) * (1 - lin(t, TOWN + 0.6, TOWN + 0.9)) if t >= TOTHER else 0.0   # where his refund was: above his line
    if pu > 0: c.drawRect(R(JW - HWW + 3, YPW + 3, JW + HWW - 3, YTW - 5), F(GOLD, 40 + 110 * pu))
    c.drawRect(R(JW - HWW + 3, YPW + 3, JW + HWW - 3, YTW - 5), S(DGOLD, 3.5, 200, dash=(10, 8)))
    front(c, GW, RW, JW, HWW); c.drawLine(JW - HWW - 40, YTW, JW + HWW + 16, YTW, S(CORAL, 7)); L(c, "the tax", JW - HWW - 50, YTW - 1, 22, CORAL, ELITE, None, "r")
    c.restore()
    plate(c, "WALT'S", JW, 196, 30, CREAM, NAVY, pop(t, TWN, 0.22) * (1 + 0.12 * max(0.0, dmp(t - TOWNJ, 3.0, 0.3))), -3, pad=14)
    if TOWNJ - 0.1 <= t < TNO + 0.35:                                             # he looks for a coupon of his own: none
        a = 1 - lin(t, TNO, TNO + 0.3); coupon(c, JW + HWW + 104, 372, pop(t, TOWNJ - 0.1, 0.22) * (1 - 0.3 * lin(t, TNO, TNO + 0.3)), ghost=True, a=a, rot=-4)

def other_jar(c, t):
    dx = xo(t); wob = 2.2 * dmp(t - TSTOPJ, 2.6, 0.25) + 0.9 * dmp(t - TLANDB, 2.6, 0.3); ln = LN(t); yl = Y0 - ln; landed = t >= TLANDB
    plate(c, "ANOTHER RETURN", JO + dx, 190, 30, CREAM, NAVY, pop(t, TNAME, 0.22), 2, pad=14)
    c.save(); c.translate(dx, 0); c.drawOval(R(JO - HWO - 26, TBY - 9, JO + HWO + 26, TBY + 9), F(NAVY, 34))
    c.save(); c.translate(JO, TBY); c.rotate(wob); c.translate(-JO, -TBY); c.drawRRect(GO, F(WHITE, 120)); c.save(); c.clipRRect(IO, True)
    fill(c, JO, HWO, Y0 - HPO, Y0 + 6, GREEN, DGREEN)                              # what payroll took here
    for t0 in (TLESS + 0.1, TEVERY):                                              # a glint runs up it
        if t0 <= t < t0 + 0.55: yg = Y0 - HPO * E("io", (t - t0) / 0.55); c.drawRect(R(JO - HWO - 4, yg - 9, JO + HWO + 4, yg + 9), F(WHITE, 170))
    c.restore()
    kt = 1 + 0.12 * max(0.0, dmp(t - TLESS - 0.1, 3.0, 0.3)) + 0.2 * max(0.0, dmp(t - TEVERY, 3.0, 0.3))
    c.save(); c.translate(JO, Y0 - HPO + 34); c.scale(kt, kt); c.drawRect(R(-72, -27, 72, 27), F(PAPER2)); c.drawRect(R(-72, -27, 72, 27), S(NAVY, 3.5)); label(c, "PAID IN", 0, 0, 27, NAVY, 800); c.restore()
    c.restore()
    if ln < 0:                                                                    # below zero: under the jar, in front of the table
        zb = Y0 - ln; kf = E("out", (t - TBELOW) / 0.4) * (1 - lin(t, TREST, TREST + 0.12)) if t >= TBELOW else 0.0
        if kf > 0: c.drawRect(R(JO - HWO, Y0, JO + HWO, Y0 + (zb - Y0) * min(1.0, E("out", (t - TBELOW) / 0.4))), F(TEAL, 200 * kf))
        c.drawRect(R(JO - HWO, Y0, JO + HWO, zb), S(NAVY, 3.5, 220, dash=(10, 8)))
    if t >= TREST:                                                                # the rest, paid out: a block that was never in the jar
        bx, by = BLK(t); hw = HWO + (4 if landed else 0); sq = 1 - 0.06 * max(0.0, dmp(t - TLANDB, 3.0, 0.3))
        c.save(); c.translate(bx, by + BLKH / 2); c.scale(1, sq); c.translate(-bx, -(by + BLKH / 2))
        c.drawRect(R(bx - hw, by - BLKH / 2, bx + hw, by + BLKH / 2), F(TEAL)); y = by + BLKH / 2 - 7.7
        while y > by - BLKH / 2: c.drawLine(bx - hw + 2, y, bx + hw - 2, y, S(DTEAL, 1.6, 150)); y -= 7.7
        c.drawRect(R(bx - hw, by - BLKH / 2, bx + hw, by + BLKH / 2), S(NAVY, 4)); c.restore()
        if landed: label(c, "PAID OUT", bx, by, 27, CREAM, 800, sc=pop(t, TLANDB + 0.1, 0.22))
    if t >= TREFO:                                                                # this refund: everything in the jar
        ko = lin(t, TREFO, TREFO + 0.3); c.drawRect(R(JO - HWO + 3, Y0 - HPO - BLKH + 3, JO + HWO - 3, Y0 - 3), S(DGOLD, 4.5, 235 * ko, dash=(10, 8)))
    c.save(); c.translate(JO, TBY); c.rotate(wob); c.translate(-JO, -TBY); front(c, GO, RO, JO, HWO); c.restore()
    kln = E("out", (t - TLOWL) / 0.35) if t >= TLOWL else 0.0                      # its tax line
    if kln > 0:
        x0, x1 = JO - HWO - 16, JO + HWO + 54; pulse = max(0.0, dmp(t - TZERO, 3.0, 0.3)) + 0.7 * max(0.0, dmp(t - TCANCEL, 3.0, 0.3)) + 0.5 * max(0.0, dmp(t - TKEEP - 0.3, 3.0, 0.3)) + 0.7 * max(0.0, dmp(t - TNOTAX, 3.0, 0.3))
        c.drawLine(x0, yl, x0 + (x1 - x0) * kln, yl, S(CORAL, 7 + 8 * pulse)); plate(c, "THE TAX", JO + HWO + 112, yl, 24, CORAL, CREAM, pop(t, TLOWL + 0.3, 0.22) * (1 + 0.25 * pulse), 0, pad=16)
    if t >= TREFO:
        kb = E("io", (t - TREFO) / 0.4); x = JO - HWO - 34; c.drawLine(x, Y0, x, Y0 - (HPO + BLKH) * kb, S(DGOLD, 6)); c.drawLine(x, Y0, x + 16, Y0, S(DGOLD, 6))
        if kb >= 1: c.drawLine(x, Y0 - HPO - BLKH, x + 16, Y0 - HPO - BLKH, S(DGOLD, 6))
        plate(c, "THE REFUND", x - 104, Y0 - (HPO + BLKH) / 2, 21, DGOLD, CREAM, pop(t, TREFO + 0.3, 0.22), 0, pad=12)
    c.restore()
    # the credits: coupons that stick beside the jar
    pa = stuck(t, 0, TCA)
    if pa: coupon(c, pa[0] + 10 * dmp(t - TCANC, 7.0, 0.22), pa[1] + 7 * dmp(t - TPULL1, 3.0, 0.3), rot=pa[2] + 3 * dmp(t - TCANC, 7.0, 0.22))   # no tax left to cancel: the plain ones rattle
    pb = stuck(t, 1, TCB)
    if pb: coupon(c, pb[0] + 10 * dmp(t - TCANT, 7.0, 0.22) + 10 * dmp(t - TPAST, 7.0, 0.22) + 10 * dmp(t - TCANC - 0.08, 7.0, 0.22), pb[1] + 7 * dmp(t - TZ0, 3.0, 0.3), rot=pb[2] + 3 * dmp(t - TCANT, 7.0, 0.22) + 3 * dmp(t - TPAST, 7.0, 0.22))
    pc = stuck(t, 2, TCC)
    if pc: coupon(c, pc[0], pc[1] + 7 * dmp(t - TKEEP, 3.0, 0.3) - 9 * max(0.0, dmp(t - TCRD, 3.0, 0.3)), 1 + 0.22 * max(0.0, dmp(t - TRFB, 3.0, 0.3)), gold=True, txt="REFUNDABLE" if t >= TRFB else "CREDIT", rot=pc[2])
    if TEIC <= t < CUT[3]:                                                        # one of them, by name; what it can reach
        kl = lin(t, TEIC, TEIC + 0.2); c.drawLine(CPX + 94, SLOT[2][1], CPX + 94 + (EX - 168 - CPX - 94) * kl, SLOT[2][1], S(NAVY, 3, dash=(8, 6)))
        plate(c, "EARNED INCOME CREDIT", EX, SLOT[2][1], 22, CREAM, NAVY, pop(t, TEIC + 0.1, 0.22), 0, pad=14)
        plate(c, "can reach", EX, 364, 22, PAPER2, NAVY, pop(t, TREACH, 0.22), 0, pad=11); plate(c, f"≈ ${S8K:,}", EX, 446, 64, NAVY, CREAM, stamp(t, T8K, 0.2, 1.8), -3)

def tag(c, t, by):
    """a tag with three empty rings lands on the brick: the trip home is next"""
    if t < TTAG: return
    k = pop(t, TTAG, 0.25); sw = 12 * dmp(t - TTAG - 0.2, 1.3, 0.14); ax, ay, tx, ty = WX + 52, by - 30, WX + 130, by - 96
    c.drawLine(ax, ay, tx, ty, S(NAVY, 3, 255 * min(1.0, k))); c.save(); c.translate(tx, ty); c.rotate(-8 + sw); c.scale(k, k)
    c.drawRRect(RR(-6, -26, 126, 38, 6), F(NAVY, 34)); box(c, RR(-12, -32, 120, 32, 6), PAPER2, 4); c.drawCircle(0, 0, 5, F(CREAM)); c.drawCircle(0, 0, 5, S(NAVY, 2.5))
    for i in range(3):
        kc = pop(t, TTAG + 0.35 + 0.25 * i, 0.2)
        if kc > 0: c.drawCircle(30 + 31 * i, 0, 11 * kc, S(NAVY, 3, dash=(5, 4)))
    c.restore()

def s_lab(c, t):
    ground(c); table(c, t); walts_jar(c, t); other_jar(c, t)
    P = A.params(t, fat=1.12, bills=0)
    by = WY - WS * (LEG1 + 380 * P["sq"] + BSP * (BRH / 2 - DEPTH)) - 14 * max(0.0, dmp(t - TOWN, 3.0, 0.3)) - 10 * max(0.0, dmp(t - TOWNR, 3.0, 0.3)) - 8 * max(0.0, dmp(t - TBACK - 0.4, 3.0, 0.3))
    if TBACK - 0.15 <= t < TBACK + 0.4:                                           # "coming back": the shape above his line, on its way to the brick
        u = E("io", (t - TBACK + 0.15) / 0.55); ym = (YPW + YTW) / 2; gx = JW + (WX - JW) * u; gy = ym + (by - ym) * u - 360 * u * (1 - u)
        gw = (2 * HWW - 8) * (1 - u) + BSP * WS * BRW * u; gh = (YTW - YPW) * (1 - u) + BSP * WS * BRH * u; rg = R(gx - gw / 2, gy - gh / 2, gx + gw / 2, gy + gh / 2)
        c.drawRect(rg, F(GOLD, 120 * (1 - u * u))); c.drawRect(rg, S(DGOLD, 4, 235 * (1 - u * u), dash=(10, 8)))
    brick(c, WX, by - WS * P["bill_lift"], BSP * WS); walt(c, WX, WY, WS, P); tag(c, t, by)
    if TLOOP0 <= t < CUT[3]: stroke(c, LOOP, LOOPB, lin(t, TLOOP0, TLOOP1))
    if t < CUT[3]: NOTE.draw(c, lin(t, TW0, TW1)); PEN.draw(c, t) if TP0 <= t < TW1 + 0.6 else None

# ================================================================== Walt's acting (one Actor; a cut() at every scene change)
REST_L, REST_R = (-196, -76), (196, -76)
A = Actor("happy", (0.85, -0.1), REST_L, REST_R)
A.look.to(0.1, (0.98, -0.15), 0.14, "out"); A.face(0.18, "surprised", 0.16); A.kick("sq", TSTOPJ, 1.1).kick("tab", TSTOPJ, 4); A.face(TSTOPJ + 0.5, "think", 0.3)
A.look.to(TNAME, (0.98, -0.7), 0.14, "out"); A.look.to(TWN - 0.05, (0.85, -0.8), 0.14, "out"); A.face(TWN + 0.1, "happy", 0.25); A.kick("sq", TWN + 0.05, 0.5)
A.look.to(TLESS - 0.05, (0.98, -0.05), 0.14, "out"); A.face(TLESS + 0.1, "neutral", 0.3, br=0.5); A.arms(TLESS + 0.3, R=(215, -196), dur=0.45, lead="R"); A.pdirR.to(TLESS + 0.3, -6.0, 0.01); A.gesture(TLESS + 0.6, "pointR", 1.0)
A.look.to(TLOWL, (0.98, 0.0), 0.14, "out"); A.face(TLOWL + 0.3, "think", 0.3); A.kick("sq", TLOWL + 0.35, 0.5); A.gesture(CUT[1] - 0.45, "pointR", 0.0, 0.25); A.arms(CUT[1] - 0.4, R=REST_R, dur=0.38)
# credits, down to zero
A.cut(CUT[1], "think", (0.98, -0.3), 0.3, 0.0, REST_L, REST_R)
A.look.to(TCA - 0.3, (0.98, -0.75), 0.14, "out"); A.look.to(TCA + 0.05, (0.98, -0.4), 0.3, "io"); A.face(TCA + 0.05, "surprised", 0.16); A.kick("sq", TCA, 0.6)
A.look.to(TPULL1, (0.98, -0.2), 0.14, "out"); A.look.to(TPULL1 + 0.1, (0.98, -0.05), 0.4, "io"); A.face(TPULL1 + 0.3, "aha", 0.22); A.kick("sq", TPULL1 + 0.45, 0.5)
A.look.to(TCB - 0.3, (0.98, -0.75), 0.14, "out"); A.look.to(TCB + 0.05, (0.98, -0.5), 0.25, "io"); A.kick("sq", TCB, 0.5)
A.look.to(TZ0, (0.98, -0.1), 0.14, "out"); A.look.to(TZ0 + 0.1, (0.98, 0.12), 0.3, "io"); A.kick("sq", TZERO, 1.0).kick("tab", TZERO, 4); A.face(TZERO + 0.05, "surprised", 0.16, br=0.6); A.face(TZERO + 0.8, "think", 0.3)
A.kick("sq", TCANCEL, 0.5); A.look.to(TCANT - 0.05, (0.98, -0.5), 0.14, "out"); A.face(TCANT + 0.1, "worried", 0.25, br=0.6); A.kick("sq", TCANT + 0.05, 0.6).kick("sq", TPAST + 0.05, 0.6); A.look.to(TPAST + 0.3, (0.98, 0.1), 0.3, "io")
# below zero
A.cut(CUT[2], "think", (0.98, 0.05), 0.3, 0.0, REST_L, REST_R)
A.look.to(TCC - 0.3, (0.98, -0.8), 0.14, "out"); A.face(TCC + 0.05, "surprised", 0.16); A.kick("sq", TCC, 0.6)
A.look.to(TKEEP, (0.98, -0.1), 0.14, "out"); A.look.to(TKEEP + 0.1, (0.95, 0.5), 0.5, "io"); A.face(TKEEP + 0.3, "surprised", 0.16, br=0.9); A.kick("sq", TKEEP + 0.3, 1.1).kick("tab", TKEEP + 0.3, 5)
A.look.to(TRFB, (0.98, -0.6), 0.14, "out"); A.face(TRFB + 0.1, "think", 0.3); A.kick("sq", TRFB + 0.05, 0.5)
A.look.to(TBELOW, (0.95, 0.5), 0.14, "out"); A.face(TBELOW + 0.1, "worried", 0.25, br=0.5); A.kick("sq", TZB, 0.6)
A.arms(TZB + 0.35, R=(215, -150), dur=0.45, lead="R"); A.pdirR.to(TZB + 0.35, 22.0, 0.01); A.gesture(TZB + 0.65, "pointR", 1.0); A.kick("sq", TNOTAX, 0.6); A.kick("sq", TCANC + 0.05, 0.6)
A.gesture(TREST - 0.32, "pointR", 0.0, 0.25); A.arms(TREST - 0.25, R=REST_R, dur=0.4)
A.look.to(TREST, (0.92, 0.35), 0.12, "out"); A.look.to(TREST + 0.35, (0.9, -0.85), 0.4, "io"); A.look.to(TUP2, (0.98, -0.85), 0.35, "io"); A.look.to(TLANDB - 0.2, (0.98, -0.4), 0.2, "in")
A.kick("sq", TLANDB, 1.0).kick("tab", TLANDB, 4); A.face(TLANDB + 0.05, "surprised", 0.16)
A.face(TEIC - 0.15, "think", 0.3); A.look.to(TEIC, (0.98, -0.65), 0.14, "out"); A.arms(TCRD - 0.1, R=(215, -236), dur=0.45, lead="R"); A.pdirR.to(TCRD - 0.1, -22.0, 0.01); A.gesture(TCRD + 0.2, "pointR", 1.0); A.kick("sq", TREACH, 0.6)
A.gesture(T8K + 0.9, "pointR", 0.0, 0.25); A.arms(T8K + 1.0, R=REST_R, dur=0.45); A.look.to(T8K - 0.1, (0.98, -0.4), 0.14, "out"); A.kick("sq", T8K + 0.05, 0.9).kick("tab", T8K + 0.05, 4); A.face(T8K + 0.05, "surprised", 0.16, br=0.8); A.face(T8K + 0.9, "think", 0.3)
A.look.to(TREFO - 0.05, (0.98, -0.3), 0.14, "out"); A.look.to(TREFO + 0.1, (0.98, -0.6), 0.4, "io"); A.arms(TREFO + 0.05, L=(-205, -318), R=(205, -318), dur=0.42); A.kick("sq", TREFO + 0.3, -0.7)
A.arms(TEVERY + 0.25, L=REST_L, R=REST_R, dur=0.45); A.look.to(TEVERY, (0.98, -0.08), 0.14, "out"); A.face(TEVERY + 0.2, "worried", 0.25, br=0.5); A.kick("sq", TTOOK, 0.5)
A.look.to(TP0 + 0.2, (0.98, -0.3), 0.14, "out"); A.face(TLOOP0 + 0.1, "think", 0.3); A.look.to(TW0 + 0.05, (0.98, 0.3), 0.16, "out")
A.look.to(TSHRUG, (0.8, -0.2), 0.3, "io"); A.face(TSHRUG + 0.05, "worried", 0.25, br=0.7); A.kick("sq", TSHRUG + 0.2, 0.5)    # from the note to his own jar
# Walt's own jar
A.cut(CUT[3], "think", (0.8, -0.15), 0.3, 0.0, REST_L, REST_R)
A.look.to(TCHK, (0.85, -0.4), 0.14, "out"); A.kick("sq", TCHK + 0.05, 0.6); A.look.to(TOWNJ, (0.92, -0.5), 0.14, "out"); A.face(TOWNJ + 0.1, "neutral", 0.3, br=0.5)
A.look.to(TNO - 0.05, (0.9, -0.45), 0.14, "out"); A.face(TNO + 0.1, "worried", 0.25, br=0.4); A.kick("sq", TNO + 0.2, -0.5); A.arms(TNO + 0.1, L=(-232, -150), R=(232, -150), dur=0.4); A.arms(CE("c10") + 0.2, L=REST_L, R=REST_R, dur=0.45)
A.look.to(TOWNR - 0.1, (0.05, -0.98), 0.14, "out"); A.kick("sq", TOWNR, 0.8).kick("tab", TOWNR, 4); A.face(TOWNR + 0.05, "happy", 0.25)
A.look.to(TOTHER, (0.85, -0.3), 0.14, "out"); A.face(TOTHER + 0.1, "think", 0.3); A.look.to(TOWN - 0.1, (0.05, -0.98), 0.14, "out"); A.kick("sq", TOWN, 0.9).kick("tab", TOWN, 4); A.face(TOWN + 0.05, "joy", 0.2)
A.arms(TOWN + 0.2, L=(-205, -212), dur=0.45); A.gesture(TOWN + 0.55, "thumbL", 1.0); A.look.to(TBACK - 0.1, (0.9, -0.5), 0.14, "out"); A.look.to(TBACK, (0.2, -0.95), 0.5, "io"); A.kick("sq", TBACK + 0.4, 0.8).kick("tab", TBACK + 0.4, 3)
A.gesture(CS("c12") - 0.3, "thumbL", 0.0, 0.2); A.arms(CS("c12") - 0.15, L=REST_L, dur=0.45); A.face(CS("c12"), "happy", 0.3); A.look.to(CS("c12"), (0.0, 0.05), 0.14, "out"); A.turn.to(CS("c12"), 0.0, 0.4)
A.look.to(TTAG - 0.05, (0.6, -0.9), 0.14, "out"); A.face(TTAG + 0.1, "surprised", 0.16, br=0.6); A.kick("sq", TTAG + 0.1, 0.7); A.look.to(TTAG + 0.6, (0.75, -0.7), 0.3, "io"); A.face(TTAG + 1.0, "think", 0.3)
A.blinks = [TSTOPJ + 0.6, TWN + 0.6, TLESS + 1.0, TLOWL + 0.9, CUT[1] + 0.35, TPULL1 + 0.8, TZERO + 0.7, TPAST + 0.7, CUT[2] + 0.3, TKEEP + 0.9, TRFB + 0.6, TZB + 0.5, TLANDB + 0.6,
            T8K + 0.9, TEVERY + 0.6, TW1 + 0.3, CUT[3] + 0.35, TNO + 0.6, TOTHER + 0.6, TBACK + 0.9, TTAG + 1.2]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
SCENES = [s_lab, s_lab, s_lab, s_lab]
ZOOM = [(1.0, W / 2, 560), (1.04, 1250, 500), (1.0, W / 2, 560), (1.04, 600, 540)]
CHIPS = [(CS("c1") + 0.3, CS("c3") - 0.1, "Another return: an illustration, not to scale · not Walt's example"),
         (CS("c3"), CS("c4") - 0.1, "IRS, Refundable tax credits: credits are subtracted from the tax due"),
         (CS("c4"), CUT[2] - 0.05, "IRS, Refundable tax credits: most credits can lower the tax only until it reaches zero"),
         (CS("c6"), CS("c8") - 0.1, "IRS, Refundable tax credits: a refundable credit pays the rest as a refund"),
         (CS("c8"), CS("c9") - 0.1, "IRS EITC tables, tax year 2026: the maximum, with three or more qualifying children"),
         (CS("c9"), CUT[3] - 0.05, "The illustration: this refund is what was withheld plus what the credit pays out"),
         (CS("c10"), CS("c12") - 0.1, "Walt's example: single, no children · no credits on this return"),
         (CS("c12"), DUR - 0.4, "Sources: IRS, Refundable tax credits · IRS EITC tables (tax year 2026) · opened 11 Dec 2026")]
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    P_(0.03, "whoosh"); P_(TSTOPJ, "thud"); P_(TSTOPJ + 0.12, "tick"); P_(TSTOPJ + 0.3, "tick"); P_(TNAME); P_(TWN); P_(TWN + 0.2, "tick")
    P_(TLESS + 0.1, "zip"); P_(TLESS + 0.3, "whoosh"); P_(TLESS + 0.65, "tick"); P_(TLOWL, "zip"); P_(TLOWL + 0.3); P_(TLOWL + 0.5, "tick")
    P_(TCA - 0.35, "whoosh"); P_(TCA, "thud"); P_(TPULL1, "zip"); P_(TPULL1 + 0.45, "tick")
    P_(TCB - 0.35, "whoosh"); P_(TCB, "thud"); P_(TZ0, "zip"); P_(TZERO, "thud"); P_(TZERO + 0.12, "step"); P_(TZERO + 0.45, "tick")
    P_(TCANCEL, "tick"); P_(TCANT, "zip"); P_(TCANT + 0.15, "tick"); P_(TPAST, "zip"); P_(TPAST + 0.15, "tick"); P_(TPAST + 0.5, "step")
    P_(TCC - 0.35, "whoosh"); P_(TCC, "thud"); P_(TCC + 0.2, "sparkle"); P_(TKEEP, "zip"); P_(TKEEP + 0.3, "thud"); P_(TKEEP + 0.6, "step"); P_(TRFB); P_(TRFB + 0.2, "tick")
    P_(TBELOW, "zip"); P_(TBELOW + 0.4, "tick"); P_(TZB, "tick"); P_(TZB + 0.35, "whoosh"); P_(TNOTAX); P_(TCANC, "zip"); P_(TCANC + 0.15, "tick"); P_(TREST, "zip"); P_(TREST + 0.35, "whoosh"); P_(TUP2, "whoosh"); P_(TLANDB, "thud"); P_(TLANDB + 0.12, "step"); P_(TLANDB + 0.4, "tick")
    P_(TEIC, "zip"); P_(TEIC + 0.1); P_(TCRD - 0.1, "whoosh"); P_(TCRD + 0.2, "tick"); P_(TREACH); P_(T8K, "thud"); P_(T8K + 0.6, "sparkle")
    P_(TREFO, "zip"); P_(TREFO + 0.3); P_(TREFO + 0.42, "step"); P_(TEVERY, "zip"); P_(TEVERY + 0.3, "tick"); P_(TTOOK, "tick")
    P_(TP0, "whoosh"); [P_(TLOOP0 + 0.02 + (TLOOP1 - TLOOP0) * i / 6, "tick") for i in range(6)]; [P_(TW0 + (TW1 - TW0) * i / 7, "tick") for i in range(7)]; P_(TSHRUG + 0.2, "step")
    P_(TCHK, "step"); P_(TOWNJ - 0.1); P_(TOWNJ + 0.15, "tick"); P_(TNO, "zip"); P_(TNO + 0.3, "step")
    P_(TOWNR, "step"); P_(TOTHER, "zip"); P_(TOTHER + 0.3, "tick"); P_(TOWN, "thud"); P_(TOWN + 0.15, "step"); P_(TOWN + 0.6, "sparkle"); P_(TBACK - 0.15, "whoosh"); P_(TBACK + 0.4, "thud")
    P_(TTAG - 0.1, "whoosh"); P_(TTAG + 0.1); P_(TTAG + 0.35, "tick"); P_(TTAG + 0.6, "tick"); P_(TTAG + 0.85, "tick"); P_(TTAG + 1.3, "step")
    return E_

if __name__ == "__main__": film.cli(events)
