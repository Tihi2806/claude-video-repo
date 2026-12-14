"""The Anatomy of a Tax Refund (Walt #2), chapter 6 "The shelf and the desk". 16:9, 60 fps, voice D @ 1.0, long-form tempo, Walt v1.5.
Own plot: it starts where chapter 5 ended: the brick that was hooked back out is carried in and set on a shelf. The return behind it claims
the earned income credit or the refundable part of the child tax credit (two gold coupons), and by law such a refund can't go out before
mid-February (a sign drops under the shelf). Walt tries to help: he pulls the gold coupon out of the stack, throws it aside and tugs the
brick: it doesn't move; a strap snaps round the whole brick (the hold is on the whole refund, not only the credit) and the coupon hops back.
The shelf fills (the calendar is crossed off day by day; the shelf sags). The IRS's own weekly numbers of last season show it: the average
refund so far is a short brick in early February; then the shelf opens (mid-February circled, the sign falls, the bricks fly off over Walt,
who ducks), and later in February the average is a tall brick, both drawn to scale. Then the desk: before a refund is paid, the Treasury
checks it against a list of overdue debts (a ledger, a magnifying glass, four trays: child support, a federal agency, state income tax,
state unemployment). Another brick: a match; a slice is cut off into the first tray, the rest moves on and a letter follows. The owner's
pencil: "they can DO that?". Then Walt's brick: he holds his breath (he swells), the glass goes down the whole list and pauses: no match.
Walt breathes again; his brick moves on, whole; he waves it off; it has been gone a long time: the wall calendar flips back to January.
Made under "fewer numbers" (10 Dec 2026) and "fill with action, not data" (11 Dec 2026): the voice says one anchor (mid-February) and no
figure; the two averages are shown by size only; the chips carry the sources without arithmetic.
Figures: episodes/tax_refund/figures.py (avg_feb6, avg_feb20) and sources.json (opened 11 Dec 2026): IRS, When to expect your refund if
you claimed the EITC or ACTC; IRS filing season statistics, weeks ending Feb. 6 and Feb. 20, 2026; IRS Topic 203; Bureau of the Fiscal
Service, Treasury Offset Program.
usage: walt build tax_refund/ch6 · walt sheet tax_refund/ch6 T ... · walt check tax_refund/ch6"""
import math
import skia
from waltkit.scene import *
from waltkit.marks import T, L, PENCIL, PAPER2, CAVEAT, LORA
from waltkit.props.pencil import Note, Pencil
from episodes.tax_refund.figures import F as FG   # FG: the figures (F is the fill paint of waltkit.draw)
from episodes.tax_refund.props import brick, walt, calendar, BRW, BRH
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS
DGOLD, WOOD, WOODL = "#B98A26", "#B88A55", "#D2A974"
HE_RATIO = FG["avg_feb6"] / FG["avg_feb20"]; assert 0.59 < HE_RATIO < 0.61           # the two averages, drawn to scale

CUT = [0.0, CS("c7") - 0.4, CS("c12") - 0.4, CS("c17") - 0.4, DUR]                    # the shelf · the shelf fills and opens · the desk · Walt's brick
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
def flight(a, b, u, arc): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - arc * 4 * u * (1 - u))
WY, WS, HOPD = 885, 0.88, 0.36
def s2b(x, y, wx_, lf=0.0): return ((x - wx_) / WS, (y - WY) / WS + LEG1 + lf)      # screen -> Walt's body units (lf: his lift, body units)
REST_L, REST_R = (-196, -76), (196, -76); UP_L, UP_R = (-205, -318), (205, -318)

def coupon(c, x, y, k=1.0, gold=False, txt="CREDIT", a=1.0, rot=0.0):
    """a credit coupon, as chapter 4 draws it (gold = refundable)"""
    if k <= 0 or a <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); r = RR(-90, -27, 90, 27, 6)
    c.drawRRect(RR(-84, -19, 96, 35, 6), F(NAVY, 34 * a)); c.drawRRect(r, F(GOLD if gold else PAPER2, 255 * a)); c.drawRRect(r, S(NAVY, 4.5, 255 * a))
    c.drawLine(-58, -22, -58, 22, S(NAVY, 2.5, 200 * a, dash=(5, 5)))
    for x0, y0, x1, y1 in ((-74, -12, -74, 11), (-74, 12, -81, 3), (-74, 12, -67, 3)): c.drawLine(x0, y0, x1, y1, S(CORAL, 4, 255 * a))
    L(c, txt, 16, 1, 19 if len(txt) > 6 else 22, NAVY, MONT, 800, a=a); c.restore()

# ================================================================== set 1: the shelf
SHY, SH0, SH1, PLK = 600.0, 300.0, 1120.0, 26.0
BS = 0.8; BH8, BW8 = BRH * BS, BRW * BS
CY1 = SHY - BH8 / 2; CY2 = CY1 - BH8
ROW1 = [1040.0, 880.0, 720.0, 560.0, 400.0]; ROW2 = [960.0, 800.0, 640.0]
CALX, CALY = 190, 70
SGX, SGY, SGW, SGH = 710.0, 704.0, 470.0, 74.0; STRX = (560.0, 860.0)
EX, LX, CW, CH = 1610.0, 1790.0, 170.0, 300.0; HE = CH * HE_RATIO                 # the two averages: early February, later in February
C_EI, C_AC = (700.0, 336.0), (990.0, 336.0)                                      # where the two credits are shown
REST_SPOT = (905.0, SHY - 12.0)                                                   # where the thrown coupon lies on the shelf

# ------------------------------------------------------------------ beats: the shelf
TK0 = 0.05; TKL = WT("c1", "shelf") - 0.06; TKR = TKL + 0.22                       # the hook carries it in; it lands; the hook lets go and pulls out
TRET = WT("c2", "return"); TCRD = WT("c2", "credits")
TEI = WT("c3", "earned") - 0.05; TAC = WT("c3", "refundable") - 0.05; TCH = WT("c3", "child"); TTUCK = CE("c3") + 0.12; TACX = TTUCK + 0.42
TLAW = WT("c4", "law"); TMF = WT("c4", "mid-february")
TH0 = CE("c5") + 0.06; THR = TH0 + HOPD + 0.04; THG = THR + 0.38; THU = THG + 0.32; THT = THU + 0.3; THB = THT + 0.3; THP = THB + 0.3; THE = THP + 0.75
TREL = THT + 0.12                                                                 # the coupon leaves his hand
TCR = WT("c6", "credit"); TWH = WT("c6", "whole"); TBACK = WT("c6", "reefund") + 0.3
assert TKR + 0.6 < TRET and TTUCK + 0.36 < TACX and TACX + 0.45 < TLAW and THE + 0.45 < CS("c6") + 0.35 and TBACK + 0.4 < CUT[1] - 0.2, "a beat does not fit (shelf)"
# ------------------------------------------------------------------ beats: the shelf fills and opens
FALL = 0.28; TF = [CS("c7") + 0.05 + 0.36 * i for i in range(7)]
TXD = [CS("c7") + 0.05 + 0.3 * i for i in range(10)]                               # Feb 1-10 crossed off
TSEA = WT("c8", "season"); TNUM = WT("c8", "numbers")
TEAR = WT("c9", "early"); TEG0 = WT("c9", "average") - 0.05; TEG1 = WT("c9", "tall") + 0.1
TTHEN = CS("c10"); TOPN = WT("c10", "opens"); TXD2 = [TTHEN + 0.07 * j for j in range(4)]; TCIR = TTHEN + 0.36; TSGF = TOPN + 0.05
TLN = [TOPN + 0.3 + 0.17 * j for j in range(8)]                                    # the bricks leave: the top row first, then right to left
TLAT = WT("c11", "later"); TLG0 = WT("c11", "with"); TLG1 = WT("c11", "tall") + 0.1
assert TF[-1] + FALL + 0.4 < CS("c8") and TCIR + 0.12 < TSGF and TLN[-1] + 0.85 < TLAT and TEG1 + 0.6 < CS("c10") and TLG1 + 0.6 < CUT[2], "a beat does not fit (fill)"
# the bricks on the shelf: (x, y at rest, landed, launched, tab text); B0 is the hooked one
SHELF = [(ROW1[0], CY1, TKL, TLN[3], "EITC")] + [(x, CY1, TF[i] + FALL, TLN[4 + i], "ACTC" if i % 2 else "EITC") for i, x in enumerate(ROW1[1:])] + \
        [(x, CY2, TF[4 + i] + FALL, TLN[i], "EITC" if i % 2 else "ACTC") for i, x in enumerate(ROW2)]
FALLS = {k: TF[k - 1] for k in range(1, 8)}

# ================================================================== set 2: the desk
LANE = 320.0; DX0, DX1, DY = 760.0, 1560.0, 640.0
LG = (1030.0, 392.0, 1290.0, 640.0); ROWY = [476.0 + 21.0 * i for i in range(8)]; RLEN = [120, 92, 140, 104, 128, 86, 116, 98]; MROW = 3
TRX = [880.0, 1070.0, 1260.0, 1450.0]; TRY0, TRY1, TRLIP = 742.0, 850.0, 808.0
TRAYS = [("CHILD", "SUPPORT"), ("FEDERAL", "AGENCY"), ("STATE", "INCOME TAX"), ("STATE", "UNEMPLOYMENT")]
DESKX = 1160.0; SLW = 55.0                                                        # where a brick stops over the ledger; the slice that comes off (brick units)
# ------------------------------------------------------------------ beats: the desk
TLANE = CS("c12") + 0.05; TDESK = WT("c12", "desk"); TGH = WT("c13", "refund") - 0.1; TTRS = WT("c13", "treasury"); TGHF = TTRS + 0.25
TLST = WT("c13", "list"); TOVD = WT("c13", "overdue"); TMAG = CE("c13") + 0.1
TTR = [WT("c14", "child"), WT("c14", "agency") - 0.35, WT("c14", "state"), WT("c14", "unemployment")]   # "a federal" is measured too short: from "agency"
TBX = CE("c14") - 0.3; TBXA = TBX + 0.85; TSCAN0 = TBXA - 0.25
TMAT = WT("c15", "match"); TPAID = WT("c15", "paid"); TSL = TPAID - 0.12; TSLL = TSL + 0.12 + 0.55
TP0 = CE("c15") + 0.12; TW0 = TP0 + 0.5; TW1 = TW0 + 1.4
TMOV = WT("c16", "moves"); TLET = WT("c16", "letter"); TTAK = WT("c16", "taken"); TWNT = WT("c16", "went")
assert TGH + 0.65 < TTRS and TGHF + 0.4 < TLST and TBXA < TMAT - 0.2 and TSLL < CE("c15") + 0.3 and TW1 + 0.6 < CS("c16") and TWNT + 0.5 < CUT[3], "a beat does not fit (desk)"
# ------------------------------------------------------------------ beats: Walt's brick
TWB = CUT[3] + 0.1; TWBA = TWB + 0.95; TBR0 = TWBA + 0.55; TSC0 = TBR0 + 0.15; TSC1 = WT("c18", "no") - 0.05
TNOM = WT("c18", "match"); TEXH = WT("c18b", "breathes"); TGO = WT("c19", "moves"); TWHL = WT("c19", "whole")
TWAY = WT("c20", "way"); TGON = WT("c20", "gone"); TLONG = WT("c20", "long")
MONTHS = ["FEB", "JAN", "DEC", "NOV", "OCT", "SEP", "AUG", "JUL", "JUN", "MAY", "APR", "MAR", "FEB", "JAN"]
TFLP = [TLONG + 0.04 + 0.11 * i for i in range(len(MONTHS) - 1)]
assert TWBA < CE("c17") + 0.2 and TSC1 - TSC0 > 2.0 and TFLP[-1] + 0.4 < DUR, "a beat does not fit (Walt's brick)"

# ================================================================== Walt on the floor: hops (start, dx px, height px), per scene
BASE = [1380.0, 1290.0, 420.0, 420.0]
HOPS = [(TKL + 0.55, -40.0, 50.0), (TRET + 1.1, 0.0, 40.0), (TLAW + 1.0, -40.0, 46.0), (TH0, 0.0, 46.0),
        (TF[4] + FALL + 0.05, 40.0, 46.0), (TSEA + 0.05, 0.0, 40.0), (TEAR + 0.1, 0.0, 40.0), (TLG1 - 0.12, 0.0, 40.0),
        (TDESK + 0.1, 0.0, 40.0), (TTR[0] + 0.85, 0.0, 40.0), (TTR[2] + 0.75, 0.0, 40.0),
        (TGO + 0.2, 70.0, 50.0), (TGO + 0.6, 70.0, 50.0)]
def wx(t):
    k = scene_of(t); return BASE[k] + sum(dx * E("io", (t - t0) / HOPD) for t0, dx, _ in HOPS if CUT[k] <= t0 <= t)
def lift(t): return sum(h * math.sin(math.pi * (t - t0) / HOPD) for t0, _, h in HOPS if t0 <= t < t0 + HOPD) / WS
FAT = Track(0.82).to(TBR0, 0.92, 0.45, "io").to(TEXH, 0.82, 0.3, "out")             # he holds his breath, and lets it go

# ================================================================== the shelf
def resting(t, k): x, y, tl, tlaunch, _ = SHELF[k]; return tl <= t < tlaunch
def sagv(t):
    v = sum(2.2 for k in range(len(SHELF)) if resting(t, k))
    return v + sum(3.0 * dmp(t - SHELF[k][2], 3.0, 0.25) for k in range(len(SHELF)) if SHELF[k][2] <= t)
def sag(x, t): return sagv(t) * math.sin(math.pi * clamp((x - SH0) / (SH1 - SH0)))
def tug(t): return abs(math.sin(math.pi * (t - THP) / 0.36)) if THP <= t < THP + 0.72 else 0.0
def jig(t): return 4.0 * tug(t) + 2.5 * dmp(t - TWH, 3.0, 0.25)
def b0_pos(t):
    if t < TKL - 0.16: u = E("out", clamp((t - TK0) / (TKL - 0.16 - TK0))); return (-220 + (ROW1[0] + 220) * u, 330 + (CY1 - 113 - 330) * u)
    if t < TKL: u = E("in", (t - TKL + 0.16) / 0.16); return (ROW1[0], CY1 - 113 * (1 - u))
    return (ROW1[0] + jig(t), CY1 + sag(ROW1[0], t))
def tab_at(x, y, k=0.4): return (x + BW8 / 2 - 14, y - BH8 / 2 + 2, -50.0, k)        # a gold coupon tucked into a brick: out at its top-right corner
def grab_pt(): x, y, r, k = tab_at(ROW1[0], CY1); return (x + 36 * math.cos(math.radians(r)), y + 36 * math.sin(math.radians(r)))
GRAB = grab_pt(); HOLDUP = (1175.0, 440.0); SWING = (1010.0, 500.0); GRIP = (ROW1[0] + BW8 / 2 - 6, CY1 + 17)
def help_hand(t):
    """his left hand on screen while he helps: the coupon's end, out along it, up high, a swing to throw, the brick's side, two tugs"""
    out = (GRAB[0] + 44, GRAB[1] - 52)
    if t < THG: return GRAB
    if t < THU: return mix(GRAB, out, E("io", (t - THG) / (THU - THG)))
    if t < THT: return mix(out, HOLDUP, E("io", lin(t, THU, THU + 0.22)))
    if t < THB: return mix(HOLDUP, SWING, E("io", (t - THT) / (THB - THT)))
    if t < THP: return mix(SWING, GRIP, E("io", (t - THB) / (THP - THB)))
    return (GRIP[0] + 9 * tug(t), GRIP[1])
def arm_help(t, x, lf):
    k = E("io", lin(t, THR, THR + 0.36)) * (1 - E("io", lin(t, THE, THE + 0.42))); hb = s2b(*help_hand(t), x, lf)
    return (REST_L[0] + (hb[0] - REST_L[0]) * k, REST_L[1] + (hb[1] - REST_L[1]) * k)
def eitc(t):
    """the EITC coupon on its own: (x, y, rot, k), or None (not yet shown, or tucked into B0)"""
    if t < TEI: return None
    if t < TTUCK: return (C_EI[0], C_EI[1] + 4 * math.sin(2.2 * t), -4.0, pop(t, TEI, 0.22))
    tb = tab_at(*b0_pos(t))
    if t < TTUCK + 0.35: u = E("io", (t - TTUCK) / 0.35); p = flight(C_EI, tb[:2], u, 60); return (p[0], p[1], -4 + (tb[2] + 4) * u, 1 - 0.6 * u)
    if t < THG: return None
    if t < TREL:                                                                  # in his hand: he grips its outer end
        h = help_hand(t); v = E("io", lin(t, THU, THU + 0.25)); r = -50 + 35 * v; rr = math.radians(r)
        return (h[0] - 36 * math.cos(rr) * (0.4 + 0.15 * v) / 0.4, h[1] - 36 * math.sin(rr) * (0.4 + 0.15 * v) / 0.4, r, 0.4 + 0.15 * v)
    h = help_hand(TREL); rr = math.radians(-15); a0 = (h[0] - 36 * math.cos(rr) * 1.375, h[1] - 36 * math.sin(rr) * 1.375)
    if t < TREL + 0.4: u = E("out", (t - TREL) / 0.4); p = flight(a0, REST_SPOT, u, 50); return (p[0], p[1], -15 + 11 * u + 360 * u, 0.55 - 0.15 * u)
    if t < TBACK: return (REST_SPOT[0], REST_SPOT[1] + sag(REST_SPOT[0], t) - 4 * max(0.0, dmp(t - TREL - 0.4, 3.0, 0.3)), -4.0, 0.4)
    if t < TBACK + 0.35: u = E("io", (t - TBACK) / 0.35); p = flight(REST_SPOT, tb[:2], u, 70); return (p[0], p[1], -4 - 46 * u, 0.4)
    return None
def b0_tab(t): return TTUCK + 0.35 <= t < THG or t >= TBACK + 0.35
def actc(c, t):
    if t < TAC or t >= TACX + 0.45: return
    if t < TACX: coupon(c, C_AC[0], C_AC[1] + 4 * math.sin(2.2 * t + 1), pop(t, TAC, 0.22), True, "ACTC", rot=4); return
    u = E("in", (t - TACX) / 0.45); p = flight(C_AC, (-220.0, 120.0), u, 40); coupon(c, p[0], p[1], 1 - 0.3 * u, True, "ACTC", rot=4 - 30 * u)
def shelf_brick(c, x, y, txt, tab=True, rot=0.0):
    if tab: tx, ty, tr, tk = tab_at(x, y); coupon(c, tx, ty, tk, True, txt, rot=tr)
    brick(c, x, y, BS, rot)
def card(c, t, x, y):
    """the return behind B0: a small Form 1040 on a string"""
    if t < TRET: return
    k = pop(t, TRET, 0.25); cx, cy = x - BW8 / 2 - 40, y + 6; r = 8 + 9 * dmp(t - TCRD, 2.2, 0.2) + 5 * dmp(t - TRET, 2.0, 0.2)
    c.drawLine(x - BW8 / 2 + 4, y - BH8 / 2 + 14, cx, cy - 32 * k, S(NAVY, 3))
    c.save(); c.translate(cx, cy - 32 * k); c.rotate(r); c.scale(k, k); c.translate(0, 32); c.drawRect(R(-19, -28, 25, 38), F(NAVY, 30))
    box(c, RR(-23, -34, 23, 34, 3), PAPER2, 3.5); L(c, "1040", 0, -14, 15, NAVY, LORA, 700)
    for i in range(3): c.drawLine(-14, 4 + 10 * i, 14, 4 + 10 * i, S(NAVY, 2, 110))
    c.restore()
def strap(c, t, x, y):
    if t < TWH or t >= CUT[1]: return
    k = stamp(t, TWH, 0.16, 1.5); c.save(); c.translate(x, y + 30); c.scale(k, 1.0)
    c.drawRect(R(-BW8 / 2 - 6, -10, BW8 / 2 + 6, 10), F(CORAL)); c.drawRect(R(-BW8 / 2 - 6, -10, BW8 / 2 + 6, 10), S(NAVY, 4)); c.drawRect(R(24, -14, 46, 14), F(GOLD)); c.drawRect(R(24, -14, 46, 14), S(NAVY, 4)); c.restore()
    if t >= TWH + 0.12: plate(c, "HELD", x + 64, y + 72, 20, NAVY, CREAM, pop(t, TWH + 0.12, 0.22), 8, pad=10)
def plank(c, t):
    for bx in (420.0, 1000.0):                                                    # two brackets
        y0 = SHY + PLK + sag(bx, t); c.drawLine(bx, y0, bx, y0 + 86, S(NAVY, 12)); c.drawLine(bx, y0 + 86, bx + 76, y0, S(NAVY, 9)); c.drawLine(bx, y0, bx, y0 + 86, S(WOOD, 5))
    p = skia.Path(); xs = [SH0 + (SH1 - SH0) * i / 20 for i in range(21)]
    p.moveTo(xs[0], SHY + sag(xs[0], t))
    for x in xs[1:]: p.lineTo(x, SHY + sag(x, t))
    for x in reversed(xs): p.lineTo(x, SHY + PLK + sag(x, t))
    p.close(); c.drawPath(p, F(WOOD)); c.drawPath(p, S(NAVY, 6)); c.drawLine(SH0 + 8, SHY + 8 + sag(SH0 + 8, t), SH1 - 8, SHY + 8 + sag(SH1 - 8, t), S(WOODL, 3))
def sign(c, t):
    """NOT BEFORE MID-FEB: drops on its strings at 'by law', the words stamp in at 'mid-February', it falls when the shelf opens"""
    if t < TLAW: return
    u = E("out", lin(t, TLAW, TLAW + 0.4)); x, y, rot = SGX, SGY - 70 * (1 - u), 3.0 * dmp(t - TLAW - 0.4, 0.9, 0.08) + 2.0 * dmp(t - TMF, 1.2, 0.12)   # it swings on its strings
    if t >= TSGF: v = E("in", lin(t, TSGF, TSGF + 0.35)); y = SGY + (860 - SGH / 2 - SGY) * v - 6 * max(0.0, dmp(t - TSGF - 0.35, 3.0, 0.3)); rot = 6 * v
    else:
        ys = SHY + PLK + sag(STRX[0], t)
        for sx in STRX: c.drawLine(sx, ys, sx, y - SGH / 2, S(NAVY, 3))
    c.save(); c.translate(x, y); c.rotate(rot); c.drawRRect(RR(-SGW / 2 + 7, -SGH / 2 + 9, SGW / 2 + 7, SGH / 2 + 9, 12), F(NAVY, 34)); box(c, RR(-SGW / 2, -SGH / 2, SGW / 2, SGH / 2, 12), CORAL, 6)
    if t < TSGF:
        for sx in STRX: c.drawCircle(sx - x, -SGH / 2 + 10, 6, F(CREAM)); c.drawCircle(sx - x, -SGH / 2 + 10, 6, S(NAVY, 3))
    if t >= TMF: label(c, "NOT BEFORE MID-FEB", 0, 2, 34, CREAM, 900, sc=stamp(t, TMF, 0.16, 1.6))
    c.restore()
def cal1(c, t):
    calendar(c, CALX, CALY, "FEB")
    if t < CUT[1]: return
    for i in range(14):
        ti = TXD[i] if i < 10 else TXD2[i - 10]
        if t < ti: continue
        r, q = divmod(i, 7); cx, cy = CALX - 113 + q * 33 + 12.5, CALY + 92 + r * 37 + 13; k = min(1.0, (t - ti) / 0.12)
        c.drawLine(cx - 9, cy - 9, cx - 9 + 18 * k, cy - 9 + 18 * k, S(NAVY, 4)); c.drawLine(cx + 9, cy - 9, cx + 9 - 18 * k, cy - 9 + 18 * k, S(NAVY, 4))
    if t >= TCIR: k = pop(t, TCIR, 0.22); r, q = divmod(14, 7); c.drawCircle(CALX - 113 + q * 33 + 12.5, CALY + 92 + r * 37 + 13, 21 * k, S(CORAL, 5))
def averages(c, t):
    if t < CUT[1]: return
    if t >= TNUM: plate(c, "AVERAGE REFUND SO FAR", 1700, 470, 22, NAVY, CREAM, pop(t, TNUM, 0.22), pad=16)
    for x, txt, t0, g0, g1, hh in ((EX, "EARLY FEB", TEAR, TEG0, TEG1, HE), (LX, "LATER IN FEB", TLAT, TLG0, TLG1, CH)):
        if t >= t0: label(c, txt, x, 898, 22, NAVY, 800, sc=pop(t, t0, 0.22))
        if t >= g0:
            h = hh * E("out", lin(t, g0, g1)) * (1 + 0.04 * max(0.0, dmp(t - g1, 2.6, 0.25)))
            if h > 6: brick(c, x, GY - h / 2, 1.0, w=CW, h=h)
def launched(c, t, k):
    x, y0, tl, tlaunch, txt = SHELF[k]; u0 = t - tlaunch; y0 = y0 + sag(x, tlaunch)
    if u0 < 0 or u0 >= 0.74: return
    if u0 < 0.12: p, r = (x, y0 - 26 * math.sin(0.5 * math.pi * u0 / 0.12)), 0.0
    else: u = E("in", (u0 - 0.12) / 0.62); p = flight((x, y0 - 26), (2250.0, -230.0), u, 200); r = -22 * u
    shelf_brick(c, p[0], p[1], txt, rot=r)
    if k == 0: card(c, t, p[0], p[1])                                              # B0 takes its return along
def s_shelf(c, t):
    ground(c); cal1(c, t); plank(c, t); sign(c, t); averages(c, t)
    for k in (4, 3, 2, 1, 7, 6, 5):                                               # the fill bricks: falling in, resting
        x, y, tl, tlaunch, txt = SHELF[k]
        if t < FALLS[k] or t >= tlaunch: continue
        if t < tl: u = E("in", (t - FALLS[k]) / FALL); shelf_brick(c, x, -140 + (y + 140) * u, txt)
        else: shelf_brick(c, x, y + sag(x, t), txt)
    if t < SHELF[0][3]:                                                           # B0: carried in on the hook, tugged, strapped
        x, y = b0_pos(t); shelf_brick(c, x, y, "EITC", tab=b0_tab(t)); card(c, t, x, y); strap(c, t, x, y)
    ec = eitc(t)
    if ec: coupon(c, ec[0], ec[1], ec[3], True, "EITC", rot=ec[2])
    actc(c, t); hook(c, t)
    x = wx(t); lf = lift(t); P = A.params(t, fat=FAT(t), bills=1, lift=lf)
    if THR <= t < THE + 0.42: P["armL"] = arm_help(t, x, lf)
    walt(c, x, WY, WS, P)
    for k in range(len(SHELF)): launched(c, t, k)
def hook(c, t):
    if t >= TKR + 0.5: return
    gx, gy = b0_pos(min(t, TKL)); up = -60 * E("out", lin(t, TKR, TKR + 0.18)); h = -1500 * E("in", lin(t, TKR + 0.12, TKR + 0.5))
    p = skia.Path(); p.moveTo(gx - 640 + h, gy - 92 + up); p.lineTo(gx + 44 + h, gy - 92 + up); p.cubicTo(gx + 118 + h, gy - 92 + up, gx + 118 + h, gy - 10 + up, gx + 92 + h, gy + 16 + up)
    c.drawPath(p, S(NAVY, 17)); c.drawPath(p, S(WOOD, 9))

# ================================================================== the desk
def lane(c, t):
    k = E("out", lin(t, TLANE, TLANE + 0.5)) if t < CUT[3] else 1.0; c.drawLine(-10, LANE, -10 + 1940 * k, LANE, S(NAVY, 5, 200, dash=(4, 16)))
def desk(c, t):
    c.drawRRect(RR(DX0 + 10, DY + 14, DX1 + 10, GY, 8), F(NAVY, 30)); box(c, RR(DX0 + 22, DY + 10, DX1 - 22, GY + 3, 6), WOODL, 6)
    box(c, RR(DX0, DY, DX1, DY + 26, 7), WOOD, 6)
    if t >= TTRS or t >= CUT[3]: plate(c, "U.S. TREASURY", DESKX, 700, 22, NAVY, CREAM, 1.0 if t >= CUT[3] else stamp(t, TTRS, 0.16, 1.6), pad=14)
    for i, cx in enumerate(TRX):
        t0 = TTR[i]
        if t < t0 and t < CUT[3]: continue
        k = 1.0 if t >= CUT[3] else pop(t, t0, 0.24); k *= 1 + (0.08 * max(0.0, dmp(t - TSLL, 2.6, 0.25)) + 0.1 * max(0.0, dmp(t - TTAK, 2.6, 0.25)) if i == 0 else 0.0)
        c.save(); c.translate(cx, TRY1); c.scale(k, k); c.translate(-cx, -TRY1)
        box(c, RR(cx - 84, TRY0, cx + 84, TRY1, 6), PAPER2, 4.5)
        if i == 0 and t >= TSLL: brick(c, cx - 6, 800, BS, -6, w=SLW, band=False)
        box(c, RR(cx - 88, TRLIP, cx + 88, TRY1, 6), WOOD, 4.5)
        for j, w_ in enumerate(TRAYS[i]): label(c, w_, cx, TRLIP + 13 + 17 * j, 15, NAVY, 800)       # the label on the tray's front lip
        if i == 0 and t >= TWNT: c.drawRRect(RR(cx - 92, TRLIP - 4, cx + 92, TRY1 + 4, 8), S(CORAL, 6, 255 * lin(t, TWNT, TWNT + 0.2)))
        c.restore()
def ledger(c, t):
    if t < TLST and t < CUT[3]: return
    k = 1.0 if t >= CUT[3] else pop(t, TLST, 0.25); x0, y0, x1, y1 = LG; c.save(); c.translate((x0 + x1) / 2, y1); c.scale(k, k); c.translate(-(x0 + x1) / 2, -y1)
    c.drawRect(R(x0 + 8, y0 + 10, x1 + 8, y1), F(NAVY, 30)); box(c, RR(x0, y0, x1, y1 + 4, 8), PAPER2, 5); box(c, RR(1118, y0 - 12, 1202, y0 + 12, 5), NAVY, 3)
    if t >= TOVD or t >= CUT[3]: label(c, "OVERDUE DEBTS", (x0 + x1) / 2, 428, 22, NAVY, 900, sc=1.0 if t >= CUT[3] else pop(t, TOVD, 0.22))
    hl = scan_row(t)
    for i, y in enumerate(ROWY):
        if hl is not None and abs(hl - i) < 0.5: c.drawRect(R(x0 + 12, y - 10, x1 - 12, y + 10), F(GOLD, 110))
        hit = i == MROW and TMAT <= t < CUT[3]
        if hit: c.drawRect(R(x0 + 12, y - 10, x1 - 12, y + 10), F(CORAL, 90))
        c.drawLine(x0 + 22, y, x0 + 22 + RLEN[i], y, S(CORAL if hit else NAVY, 5, 230)); c.drawLine(x1 - 68, y, x1 - 20, y, S(CORAL if hit else NAVY, 5, 230))
    c.restore()
def stamps(c, t):
    if TMAT <= t < CUT[3]: stampbox(c, "MATCH", 1220, 612, 30, CORAL, stamp(t, TMAT, 0.16, 1.8), 70)
    if t >= TNOM: stampbox(c, "NO MATCH", 1200, 612, 24, NAVY, stamp(t, TNOM, 0.16, 1.8), 92)
def stampbox(c, txt, x, y, size, col, k, hw):
    c.save(); c.translate(x, y); c.rotate(-9); c.scale(k, k); c.drawRRect(RR(-hw, -26, hw, 26, 7), F(CREAM, 200)); c.drawRRect(RR(-hw, -26, hw, 26, 7), S(col, 5)); label(c, txt, 0, 1, size, col, 900); c.restore()
def scan_row(t):
    """the row under the magnifying glass (float), or None when it isn't out"""
    if t < CUT[3]:
        if t < TMAG: return None
        return 0.0 if t < TSCAN0 else MROW * E("io", lin(t, TSCAN0, TMAT - 0.05))
    if t < TSC0: return 0.0
    d = TSC1 - TSC0; a = TSC0 + 0.5 * d; b = a + 0.55                              # it pauses on row 5 (no match there either)
    if t < a: return 5.0 * E("io", (t - TSC0) / (a - TSC0))
    if t < b: return 5.0
    if t < TNOM + 0.3: return 5.0 + 2.0 * E("io", lin(t, b, TSC1))
    return 7.0 - 7.0 * E("io", lin(t, TNOM + 0.3, TNOM + 0.75))                  # after the stamp the glass goes back to the top
def glass(c, t):
    r = scan_row(t)
    if r is None: return
    k = 1.0 if t >= CUT[3] else pop(t, TMAG, 0.22); y = 476.0 + 21.0 * r; x = 1150.0
    c.save(); c.translate(x, y); c.scale(k, k); c.drawLine(24, 24, 60, 60, S(NAVY, 12)); c.drawCircle(0, 0, 32, F(WHITE, 90)); c.drawCircle(0, 0, 32, S(NAVY, 7)); c.drawLine(-14, -18, -4, -24, S(WHITE, 4, 220)); c.restore()
def other(c, t):
    """another refund at the desk: a match, a slice into the first tray, the rest moves on, a letter follows"""
    if TGH <= t < TGHF + 0.4:                                                     # any refund: a ghost to the desk, then gone
        u = E("out", lin(t, TGH, TGH + 0.6)); brick(c, -150 + (DESKX + 150) * u, LANE, BS, ghost=1.0, a=1 - lin(t, TGHF, TGHF + 0.4))
    if t < TBX or t >= CUT[3]: return
    if t < TBXA: u = E("out", (t - TBX) / (TBXA - TBX)); brick(c, -150 + (DESKX + 150) * u, LANE + 5 * math.sin(3.1 * t), BS); return
    cutx = DESKX + (BRW / 2 - SLW) * BS
    if t < TSL + 0.12:
        brick(c, DESKX, LANE + 2 * dmp(t - TMAT, 3, 0.3), BS)
        if t >= TSL - 0.25: k = E("out", lin(t, TSL - 0.25, TSL + 0.05)); c.drawLine(cutx, LANE - BH8 / 2 - 14, cutx, LANE - BH8 / 2 - 14 + (BH8 + 28) * k, S(CORAL, 5, dash=(10, 7)))
        return
    if t < TSLL: u = (t - TSL - 0.12) / 0.55; p = flight((cutx + SLW * BS / 2, LANE), (TRX[0] - 6, 800.0), E("in", u), 90); brick(c, p[0], p[1], BS, -6 * u, w=SLW, band=False)
    xr = DESKX - SLW * BS / 2
    if t >= TMOV: xr += 1100 * E("in", lin(t, TMOV, TMOV + 0.7))
    if xr < 2100: brick(c, xr, LANE + 4 * math.sin(3.1 * t), BS, w=BRW - SLW)
    if t >= TLET:
        u = E("in", lin(t, TLET + 0.15, TLET + 0.85)); ex_, ey_ = DESKX + 1000 * u, LANE + 22 - 26 * pop(t, TLET, 0.2) * (1 - u)
        if ex_ < 2100: envelope(c, ex_, ey_, pop(t, TLET, 0.22), -6 * u)
def envelope(c, x, y, k, rot):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); c.drawRect(R(-36, -20, 44, 30), F(NAVY, 30)); box(c, RR(-42, -26, 42, 26, 4), WHITE, 4)
    c.drawLine(-40, -24, 0, 4, S(NAVY, 3)); c.drawLine(40, -24, 0, 4, S(NAVY, 3)); c.restore()
def walts(c, t):
    """Walt's own brick: in over Walt, stops at the desk, the whole list, no match, it moves on whole"""
    if t < TWB: return
    if t < TWBA: u = E("out", (t - TWB) / (TWBA - TWB)); x = -150 + (DESKX + 150) * u
    else: x = DESKX + 1100 * E("in", lin(t, TGO, TGO + 0.7))
    if x < 2100: brick(c, x, LANE + 4 * math.sin(3.1 * t) - 6 * max(0.0, dmp(t - TNOM, 2.6, 0.25)), BS)
    if TWHL <= t < TWHL + 0.6 and x < 2000:
        for i in range(4): a_ = math.radians(90 * i + 45); r_ = 30 + 50 * lin(t, TWHL, TWHL + 0.5); c.drawLine(x - 90 + r_ * 0.4 * math.cos(a_), LANE + r_ * math.sin(a_) * 0.6, x - 90 + r_ * math.cos(a_), LANE + r_ * math.sin(a_), S(GOLD, 5, 255 * (1 - lin(t, TWHL + 0.2, TWHL + 0.6))))
def cal2(c, t):
    n = sum(1 for x in TFLP if t >= x); m = MONTHS[n]
    if n and t < TFLP[n - 1] + 0.11:
        u = (t - TFLP[n - 1]) / 0.11; kq = abs(1 - 2 * u); c.save(); c.translate(0, CALY + 125); c.scale(1, max(0.05, kq)); c.translate(0, -(CALY + 125)); calendar(c, CALX, CALY, MONTHS[n - 1] if u < 0.5 else m); c.restore()
    else: calendar(c, CALX, CALY, m)
def puffs(c, t, x):
    if not TEXH <= t < TEXH + 0.8: return
    u = (t - TEXH) / 0.8; a = 255 * (1 - u)
    for i in range(3):
        px, py = x + 120 + 70 * u + 22 * i, 610 - 22 * i + 10 * u; p = skia.Path(); p.moveTo(px, py - 16); p.quadTo(px + 14, py, px, py + 16); c.drawPath(p, S(NAVY, 4, a))
NOTE = Note("they can DO that?", (640, 210), -3.0, 76); PEN = Pencil(TP0).write(NOTE, TW0, TW1)
assert T("they can DO that?", 76, PENCIL, CAVEAT, 700).width() < 600
def s_desk(c, t):
    ground(c); cal2(c, t); lane(c, t); desk(c, t); ledger(c, t); glass(c, t); stamps(c, t); other(c, t); walts(c, t)
    x = wx(t); P = A.params(t, fat=FAT(t), bills=1, lift=lift(t)); walt(c, x, WY, WS, P); puffs(c, t, x)
    if t < CUT[3]: NOTE.draw(c, lin(t, TW0, TW1)); PEN.draw(c, t) if TP0 <= t < TW1 + 0.6 else None

# ================================================================== Walt's acting (one Actor; a cut() at every scene change)
A = Actor("neutral", (-0.95, -0.5), REST_L, REST_R)
A.cut(0.0, "neutral", (-0.95, -0.55), -0.3, 0.0, REST_L, REST_R)
# the shelf
A.look.to(0.35, (-0.85, -0.6), 0.5, "io"); A.look.to(TKL - 0.15, (-0.75, -0.3), 0.2, "io"); A.face(TKL, "surprised", 0.14); A.kick("sq", TKL + 0.02, 0.7).kick("tab", TKL, 4)
A.face(TKL + 0.4, "think", 0.3); A.kick("sq", TKL + 0.55 + HOPD, 0.8)
A.look.to(TRET, (-0.95, -0.35), 0.14, "out"); A.arms(TRET + 0.25, L=(-215, -236), dur=0.4); A.gesture(TRET + 0.55, "pointL", 1.0); A.brow.to(TCRD, 0.6, 0.2); A.brow.to(TCRD + 0.6, 0.0, 0.3)
A.gesture(TCRD + 0.05, "pointL", 0.0, 0.25); A.arms(TCRD + 0.15, L=REST_L, dur=0.42); A.kick("sq", TRET + 1.1 + HOPD, 0.7); A.kick("sq", TLAW + 1.0 + HOPD, 0.8)
A.look.to(TEI, (-0.98, -0.85), 0.14, "out"); A.face(TEI + 0.05, "surprised", 0.14); A.face(TEI + 0.5, "think", 0.3); A.kick("sq", TEI + 0.1, 0.5)
A.look.to(TAC, (-0.8, -0.9), 0.14, "out"); A.kick("tab", TAC + 0.1, 3)
A.arms(TCH, L=(-232, -150), R=(232, -150), dur=0.4); A.face(TCH + 0.1, "worried", 0.25, br=0.5); A.arms(TTUCK - 0.45, L=REST_L, R=REST_R, dur=0.42)
A.look.to(TTUCK, (-0.85, -0.85), 0.14, "out"); A.look.to(TTUCK + 0.12, (-0.55, -0.5), 0.3, "io"); A.look.to(TACX, (-0.85, -0.95), 0.25, "io")
A.look.to(TLAW, (-0.95, 0.35), 0.2, "io"); A.face(TLAW + 0.1, "neutral", 0.3); A.kick("sq", TMF, 0.9).kick("tab", TMF, 4); A.face(TMF + 0.05, "worried", 0.25, br=0.6)
A.look.to(TMF + 0.7, (-0.6, -0.3), 0.3, "io"); A.arms(CE("c4") + 0.1, R=(70, -205), dur=0.42); A.face(CE("c4") + 0.15, "think", 0.3); A.arms(CS("c5") - 0.2, R=REST_R, dur=0.4)
A.face(CS("c5") + 0.1, "aha", 0.22); A.kick("sq", CS("c5") + 0.15, 0.6); A.kick("sq", TH0 + HOPD, 0.8)
A.look.to(THR, (-0.75, -0.85), 0.2, "io"); A.face(THG, "smug", 0.25); A.look.to(THU, (-0.4, -0.98), 0.2, "io"); A.face(THU + 0.05, "joy", 0.2); A.kick("sq", THU + 0.1, -0.6)
A.look.to(THT + 0.1, (-0.98, 0.15), 0.25, "io"); A.look.to(THB + 0.1, (-0.85, -0.2), 0.2, "io"); A.face(THP, "worried", 0.16, br=0.8); A.tremble.to(THP, 0.45, 0.15); A.tremble.to(THE, 0.0, 0.2)
A.kick("sq", THP + 0.18, 0.5).kick("sq", THP + 0.54, 0.5); A.face(THE + 0.1, "neutral", 0.3, br=0.3)
A.look.to(TCR - 0.1, (-0.98, 0.05), 0.25, "io"); A.look.to(TWH - 0.05, (-0.7, -0.25), 0.14, "out"); A.face(TWH, "surprised", 0.14, br=0.8); A.kick("sq", TWH + 0.02, 1.0).kick("tab", TWH, 5)
A.face(TBACK + 0.1, "worried", 0.25, br=0.7); A.kick("sq", TBACK + 0.35, 0.5)
# the shelf fills and opens
A.cut(CUT[1], "worried", (-0.85, -0.5), -0.3, 0.0, REST_L, REST_R)
for _k in range(1, 8):
    _x, _y = SHELF[_k][0], SHELF[_k][1]; A.look.to(FALLS[_k] + 0.05, (-0.55 - 0.45 * clamp((1290 - _x) / 900), -0.75 if _y < CY1 else -0.45), 0.14, "out"); A.kick("sq", SHELF[_k][2], 0.3)
A.face(TF[4] + FALL, "surprised", 0.14, br=0.8); A.kick("sq", TF[4] + FALL + 0.02, 1.0).kick("tab", TF[4] + FALL, 5); A.kick("sq", TF[4] + FALL + 0.05 + HOPD, 0.8)
A.face(TF[-1] + FALL + 0.2, "worried", 0.25, br=0.7)
A.turn.to(TSEA - 0.1, 0.3, 0.35); A.look.to(TSEA, (0.9, -0.1), 0.2, "io"); A.face(TSEA + 0.1, "neutral", 0.3); A.kick("sq", TSEA + 0.05 + HOPD, 0.7)
A.look.to(TNUM, (0.95, -0.35), 0.14, "out"); A.face(TNUM + 0.1, "think", 0.3)
A.look.to(TEAR, (0.85, 0.6), 0.2, "io"); A.kick("sq", TEAR + 0.1 + HOPD, 0.7); A.arms(TEG0 - 0.25, R=(215, -200), dur=0.4, lead="R"); A.pdirR.to(TEG0 - 0.25, 15.0, 0.01); A.gesture(TEG0 + 0.05, "pointR", 1.0)
A.look.to(TEG0, (0.9, 0.55), 0.2, "io"); A.look.to(TEG0 + 0.2, (0.9, 0.3), max(0.3, TEG1 - TEG0 - 0.2), "io"); A.kick("sq", TEG1, 0.6); A.face(TEG1 + 0.05, "aha", 0.22)
A.gesture(TEG1 + 0.35, "pointR", 0.0, 0.25); A.arms(TEG1 + 0.45, R=REST_R, dur=0.42)
A.turn.to(TTHEN - 0.15, -0.3, 0.35); A.look.to(TTHEN - 0.1, (-0.98, -0.9), 0.2, "io"); A.kick("sq", TCIR, 0.6); A.face(TCIR, "surprised", 0.14)
A.look.to(TSGF, (-0.9, 0.35), 0.14, "out")
A.look.to(TLN[0] - 0.1, (-0.5, -0.98), 0.14, "out"); A.face(TLN[0] - 0.05, "surprised", 0.14, br=0.9); A.arms(TLN[0] - 0.05, L=(-150, -330), R=(150, -330), dur=0.3); A.kick("sq", TLN[0], 1.2).kick("tab", TLN[0], 5)
A.tremble.to(TLN[0] + 0.1, 0.3, 0.2); A.look.to(TLN[3], (0.6, -0.98), 0.6, "io"); A.tremble.to(TLN[-1] + 0.5, 0.0, 0.3)
A.arms(TLN[-1] + 0.55, L=REST_L, R=REST_R, dur=0.45); A.face(TLN[-1] + 0.6, "neutral", 0.3, br=0.5); A.look.to(TLN[-1] + 0.6, (0.9, -0.9), 0.3, "io")
A.turn.to(TLAT - 0.15, 0.3, 0.35); A.look.to(TLAT, (0.95, 0.6), 0.2, "io"); A.look.to(TLG0, (0.95, 0.4), max(0.3, TLG1 - TLG0), "io"); A.look.to(TLG1 - 0.15, (0.95, -0.2), 0.3, "io")
A.face(TLG1 - 0.1, "surprised", 0.16, br=0.9); A.kick("sq", TLG1 - 0.12, -0.8); A.kick("sq", TLG1 - 0.12 + HOPD, 0.6)
# the desk
A.cut(CUT[2], "neutral", (-0.85, -0.7), 0.3, 0.0, REST_L, REST_R)
A.look.to(TLANE, (0.9, -0.8), 0.5, "io"); A.look.to(TDESK, (0.95, 0.1), 0.2, "io"); A.face(TDESK + 0.1, "think", 0.3); A.kick("sq", TDESK + 0.1 + HOPD, 0.7)
A.look.to(TGH - 0.05, (-0.6, -0.98), 0.14, "out"); A.look.to(TGH + 0.2, (0.9, -0.7), 0.35, "io"); A.look.to(TTRS, (0.95, 0.25), 0.14, "out"); A.kick("sq", TTRS + 0.05, 0.5)
A.look.to(TLST, (0.95, -0.15), 0.14, "out"); A.face(TLST + 0.1, "think", 0.3); A.brow.to(TMAG, 0.6, 0.2); A.brow.to(TMAG + 0.7, 0.0, 0.3)
for _i, _t in enumerate(TTR): A.look.to(_t, (0.9, 0.45), 0.14, "out"); A.kick("tab", _t + 0.05, 3); A.kick("sq", _t + 0.05, 0.4)
A.face(TTR[1] + 0.2, "worried", 0.3, br=0.4); A.kick("sq", TTR[0] + 0.85 + HOPD, 0.7); A.kick("sq", TTR[2] + 0.75 + HOPD, 0.7); A.brow.to(TTR[3] - 0.4, 0.7, 0.2); A.brow.to(TTR[3] + 0.4, 0.2, 0.3)
A.look.to(TBX, (-0.6, -0.98), 0.14, "out"); A.look.to(TBX + 0.25, (0.9, -0.65), max(0.3, TBXA - TBX - 0.25), "io"); A.face(TBX + 0.1, "neutral", 0.25)
A.look.to(TMAT - 0.1, (0.95, 0.0), 0.14, "out"); A.face(TMAT, "surprised", 0.14, br=0.8); A.kick("sq", TMAT + 0.02, 1.0).kick("tab", TMAT, 5)
A.look.to(TSL + 0.15, (0.9, 0.5), 0.3, "io"); A.face(TSL + 0.25, "worried", 0.25, br=0.9); A.kick("sq", TSLL, 0.6)
A.arms(TP0 + 0.05, L=(-100, -200), R=(100, -200), dur=0.4); A.tremble.to(TP0 + 0.2, 0.25, 0.2); A.look.to(TW0, (0.45, -0.95), 0.3, "io"); A.tremble.to(TW1 + 0.2, 0.0, 0.2)
A.arms(TW1 + 0.25, L=REST_L, R=REST_R, dur=0.45); A.look.to(TW1 + 0.3, (0.95, -0.4), 0.3, "io")
A.look.to(TMOV, (0.98, -0.6), 0.14, "out"); A.face(TMOV + 0.1, "neutral", 0.3, br=0.5); A.look.to(TLET, (0.98, -0.45), 0.14, "out"); A.kick("sq", TLET + 0.05, 0.4)
A.look.to(TTAK, (0.9, 0.5), 0.2, "io"); A.face(TTAK + 0.05, "worried", 0.25, br=0.6); A.kick("tab", TWNT + 0.05, 3); A.kick("sq", TWNT + 0.05, 0.4)
# Walt's brick
A.cut(CUT[3], "neutral", (-0.6, -0.8), 0.3, 0.0, REST_L, REST_R)
A.look.to(TWB, (-0.4, -0.98), 0.14, "out"); A.look.to(TWB + 0.3, (0.9, -0.65), max(0.3, TWBA - TWB - 0.3), "io"); A.face(WT("c17", "walt") - 0.1, "happy", 0.25)
A.face(TBR0, "worried", 0.25, br=0.8); A.arms(TBR0, L=(-150, -150), R=(150, -150), dur=0.4); A.kick("sq", TBR0 + 0.1, 0.6); A.tremble.to(TBR0 + 0.25, 0.25, 0.3); A.look.to(TBR0 + 0.2, (0.95, -0.1), 0.3, "io")
_pa = TSC0 + 0.5 * (TSC1 - TSC0); A.kick("sq", _pa, 0.5); A.brow.to(_pa, 0.9, 0.2); A.look.to(_pa, (0.95, 0.05), 0.2, "io"); A.brow.to(_pa + 0.6, 0.3, 0.2)
A.face(TNOM, "surprised", 0.14, br=0.5); A.kick("sq", TNOM + 0.02, 0.8).kick("tab", TNOM, 4)
A.face(TEXH, "happy", 0.25); A.arms(TEXH, L=REST_L, R=REST_R, dur=0.45); A.tremble.to(TEXH, 0.0, 0.2); A.kick("sq", TEXH + 0.05, 1.3).kick("tab", TEXH, 5); A.look.to(TEXH + 0.1, (0.3, 0.1), 0.3, "io"); A.brow.to(TEXH, 0.0, 0.3)
A.look.to(TGO, (0.98, -0.6), 0.14, "out"); A.face(TGO + 0.1, "joy", 0.2); A.kick("sq", TGO + 0.2 + HOPD, 0.7).kick("sq", TGO + 0.6 + HOPD, 0.7)
A.arms(TWAY - 0.3, R=UP_R, dur=0.35, lead="R"); A.arms(TWAY + 0.1, R=(232, -300), dur=0.2, lead="R"); A.arms(TWAY + 0.3, R=(185, -330), dur=0.2, lead="R"); A.arms(TWAY + 0.5, R=(232, -300), dur=0.2, lead="R"); A.arms(TWAY + 0.72, R=REST_R, dur=0.42, lead="R")
A.turn.to(TGON - 0.1, -0.5, 0.35); A.look.to(TGON - 0.05, (-0.95, -0.85), 0.25, "io"); A.face(TGON, "think", 0.3)
A.face(TLONG + 0.2, "surprised", 0.14, br=0.8); A.kick("sq", TLONG + 0.3, 0.5); A.face(TFLP[-1] + 0.15, "worried", 0.25, br=0.8); A.kick("sq", TFLP[-1] + 0.12, 0.6)
A.blinks = [TKL + 0.8, TRET + 0.6, TEI + 0.9, TCH + 0.6, TLAW + 0.7, CS("c5") - 0.4, THU + 0.6, TCR + 0.3, TWH + 0.7,
            CUT[1] + 0.4, TF[2] + 0.2, TF[-1] + FALL + 0.5, TSEA + 0.7, TNUM + 0.6, TEG1 + 0.5, TCIR + 0.5, TLN[-1] + 0.8, TLAT + 0.6, TLG1 + 0.6,
            CUT[2] + 0.4, TDESK + 0.6, TTRS + 0.5, TLST + 0.6, TTR[0] + 0.5, TTR[2] + 0.5, TBXA + 0.2, TSLL + 0.4, TW1 + 0.5, TLET + 0.6, TTAK + 0.5,
            CUT[3] + 0.4, TWBA + 0.3, TNOM + 0.4, TEXH + 0.6, TGO + 1.1, TWAY + 1.0, TFLP[-1] + 0.4]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
SCENES = [s_shelf, s_shelf, s_desk, s_desk]
ZOOM = [(1.04, 860, 520), (1.0, W / 2, 560), (1.0, W / 2, 560), (1.04, 760, 520)]
CHIPS = [(CS("c2"), CS("c4") - 0.1, "IRS: EITC = earned income tax credit · ACTC = additional child tax credit, the refundable part"),
         (CS("c4"), CS("c6") - 0.1, "IRS: a refund on a return that claims the EITC or ACTC can't be issued before mid-February"),
         (CS("c6"), CUT[1] - 0.05, "IRS: “This applies to the entire refund, even the portion not associated with these credits.”"),
         (CS("c7"), CS("c8") - 0.1, "Walt's example: the shelf is an illustration of the hold"),
         (CS("c8"), CS("c10") - 0.1, "IRS filing season statistics, week ending Feb 6, 2026 · EITC and ACTC refunds not yet in it"),
         (CS("c11"), CUT[2] - 0.05, "IRS filing season statistics, week ending Feb 20, 2026 · both averages drawn to scale"),
         (CS("c13"), CS("c14") - 0.1, "U.S. Treasury, Fiscal Service: the Treasury Offset Program matches payments with overdue debts"),
         (CS("c14"), CS("c16") - 0.1, "IRS Topic 203: child support, federal agency non-tax debts, state income tax, some unemployment debts"),
         (CS("c16"), CUT[3] - 0.05, "IRS Topic 203: the notice shows the original refund, the amount taken and the agency paid"),
         (CS("c17"), CS("c19") - 0.1, "Walt's example: the owner has none of these debts"),
         (CS("c19"), DUR - 0.4, "Sources: IRS (refund timing, filing season statistics, Topic 203) · U.S. Treasury, Fiscal Service · opened 11 Dec 2026")]
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    for t0, dx, h in HOPS: P_(t0, "step"); P_(t0 + HOPD, "thud")
    # the shelf
    P_(0.03, "whoosh"); P_(0.45, "tick"); P_(TKL, "thud"); P_(TKL + 0.12, "tick"); P_(TKR, "zip"); P_(TKR + 0.15, "whoosh")
    P_(TRET); P_(TRET + 0.25, "tick"); P_(TCRD, "tick"); P_(TEI); P_(TEI + 0.2, "sparkle"); P_(TAC); P_(TAC + 0.2, "sparkle"); P_(TCH + 0.05, "whoosh"); P_(TCH + 0.45, "tick")
    P_(TTUCK, "whoosh"); P_(TTUCK + 0.35, "tick"); P_(TACX, "zip"); P_(TLAW, "zip"); P_(TLAW + 0.4, "tick"); P_(TMF, "thud"); P_(TMF + 0.1, "sparkle")
    P_(CE("c4") + 0.1, "tick"); P_(CS("c5") + 0.15, "pop")
    P_(THR, "whoosh"); P_(THG, "zip"); P_(THU + 0.1, "pop"); P_(THU + 0.3, "sparkle"); P_(TREL, "whoosh"); P_(TREL + 0.4, "tick"); P_(THB + 0.2, "whoosh")
    P_(THP + 0.18, "thud"); P_(THP + 0.2, "tick"); P_(THP + 0.54, "thud"); P_(THP + 0.56, "tick"); P_(THE + 0.1, "step")
    P_(TCR, "tick"); P_(TWH, "zip"); P_(TWH + 0.05, "thud"); P_(TWH + 0.15, "pop"); P_(TBACK, "whoosh"); P_(TBACK + 0.35, "tick")
    # the shelf fills and opens
    for k in range(1, 8): P_(FALLS[k], "whoosh"); P_(SHELF[k][2], "thud")
    for i, x in enumerate(TXD): P_(x, "tick") if i % 2 else None
    P_(TSEA, "tick"); P_(TNUM); P_(TNUM + 0.25, "tick"); P_(TEAR, "tick"); P_(TEAR + 0.2)
    for i in range(6): P_(TEG0 + (TEG1 - TEG0) * (i + 0.5) / 6, "tick")
    P_(TEG1, "pop"); P_(TEG1 + 0.1, "sparkle")
    for x in TXD2: P_(x, "tick")
    P_(TCIR); P_(TSGF, "zip"); P_(TSGF + 0.35, "thud")
    for x in TLN: P_(x, "whoosh")
    P_(TLN[0] + 0.05, "pop"); P_(TLN[-1] + 0.55, "step"); P_(TLAT, "tick"); P_(TLAT + 0.2)
    for i in range(6): P_(TLG0 + (TLG1 - TLG0) * (i + 0.5) / 6, "tick")
    P_(TLG1, "pop"); P_(TLG1 + 0.1, "sparkle")
    # the desk
    P_(TLANE, "zip"); P_(TLANE + 0.3, "whoosh"); P_(TDESK, "tick"); P_(TGH, "whoosh"); P_(TGH + 0.6, "tick"); P_(TTRS, "thud"); P_(TTRS + 0.1, "sparkle"); P_(TGHF, "whoosh")
    P_(TLST); P_(TLST + 0.25, "tick"); P_(TOVD, "tick"); P_(TMAG); P_(TMAG + 0.2, "tick")
    for x in TTR: P_(x); P_(x + 0.25, "tick")
    P_(TBX, "whoosh"); P_(TBXA, "tick")
    for i in range(4): P_(TSCAN0 + (TMAT - 0.05 - TSCAN0) * i / 3, "tick")
    P_(TMAT, "thud"); P_(TMAT + 0.1, "sparkle"); P_(TSL - 0.25, "zip"); P_(TSL + 0.12, "whoosh"); P_(TSLL, "thud"); P_(TSLL + 0.12, "tick")
    P_(TP0, "whoosh"); [P_(TW0 + (TW1 - TW0) * i / 8, "tick") for i in range(8)]; P_(TW1 + 0.25, "step")
    P_(TMOV, "whoosh"); P_(TLET); P_(TLET + 0.15, "whoosh"); P_(TTAK, "tick"); P_(TTAK + 0.15); P_(TWNT, "zip"); P_(TWNT + 0.3, "tick")
    # Walt's brick
    P_(TWB, "whoosh"); P_(TWBA, "tick"); P_(TBR0); P_(TBR0 + 0.3, "tick")
    _a = TSC0 + 0.5 * (TSC1 - TSC0)
    for i in range(1, 6): P_(TSC0 + (_a - TSC0) * i / 5, "tick")
    P_(_a + 0.3, "tick"); P_(_a + 0.55, "step"); P_(TSC1 - 0.5, "tick"); P_(TSC1 - 0.1, "tick")
    P_(TNOM, "thud"); P_(TNOM + 0.1, "sparkle"); P_(TEXH, "whoosh"); P_(TEXH + 0.05, "pop"); P_(TEXH + 0.4, "tick")
    P_(TGO, "whoosh"); P_(TWHL, "sparkle"); P_(TWAY - 0.3, "whoosh"); P_(TWAY + 0.1, "tick"); P_(TWAY + 0.3, "tick"); P_(TWAY + 0.5, "tick"); P_(TGON - 0.1, "step")
    P_(TFLP[0], "zip"); [P_(x + 0.05, "tick") for x in TFLP]; P_(TFLP[-1] + 0.12, "thud")
    return E_

if __name__ == "__main__": film.cli(events)
