"""The Anatomy of a Tax Refund (Walt #2), chapter 7 "The clock". 16:9, 60 fps, voice D @ 1.0, long-form tempo, Walt v1.5.
Own plot: it starts where chapter 6 ended, at the wall calendar flipped back to January. On the first Friday of 2026 the first piece of this
refund leaves Walt (a bill flies off him to the far end of the room, where a dashed outline of the refund waits); then the next Friday, and
the next; the year is pinned up month by month on a clothesline, a bill leaves Walt with every month (he gets a hair thinner each time) and
the pile in the outline grows; in December the bonus adds one more. The return goes in (a little 1040 flies to the pile and the band wraps
it: the refund) and Walt goes to meet it, hopping the whole length of the line: almost fourteen months (a brace under the line). It comes
back the same size (the outline snaps round it exactly); Walt waits for it to grow, taps it: nothing but a speck of dust. The owner's
pencil: "no interest?!". The IRS pays interest only if it runs late, well past the deadline: a late refund (a ghost brick) slides through
the IRS's time after the deadline (45 days, drawn to scale on the month line), the hourglass runs out, coins stick to it; Walt's came with
time to spare. Then the clock runs the other way: Walt flips the hourglass. A back room: a shelf of refunds nobody asked for. A refund has to
be asked for with a return: a 1040 on a string catches one brick and it flies home; the rest sit and gather dust; Walt blows the dust off
one and coughs in the cloud. After three years (the hourglass runs out) an iron gate slams down: they become the Treasury's. Walt backs
away, pulls out his own 1040 and hugs it: his was asked for, so it came home.
Made under "fewer numbers" (10 Dec 2026) and "fill with action, not data" (11 Dec 2026): the voice says two anchors (almost fourteen
months, three years); the 45 days are a length on the month line and a chip; the chips carry the sources without arithmetic.
Figures: episodes/tax_refund/figures.py (away_days, away_mo, int_days, claim_years; extra_wk, bonus_over, refund for the pile) and
sources.json (opened 13 Dec 2026): IRS Interest; 26 U.S.C. 6611(e); IRS Time you can claim a credit or refund; IRS IR-2026-37.
usage: walt build tax_refund/ch7 · walt sheet tax_refund/ch7 T ... · walt check tax_refund/ch7"""
import math, datetime
import skia
from waltkit.scene import *
from waltkit.marks import T, L, PENCIL, PAPER2, CAVEAT, LORA
from waltkit.props.pencil import Note, Pencil
from episodes.tax_refund.figures import F as FG   # FG: the figures (F is the fill paint of waltkit.draw)
from episodes.tax_refund.props import brick, walt, calendar, BRW, BRH
from waltkit.rig import LEG1, BH1
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS
WOOD, WOODL, SAND, DUST = "#B88A55", "#D2A974", "#E2BE6E", "#A8A192"
D = datetime.date

# ================================================================== the figures behind the pictures
def fridays(y, m):
    d, n = D(y, m, 1), 0
    while d.month == m: n += d.weekday() == 4; d += datetime.timedelta(days=1)
    return n
FRI = [fridays(2026, m) for m in range(1, 13)]
assert sum(FRI) == FG["weeks"] == 52 and FRI[0] == 5 and FRI[11] == 4 and D(2026, 1, 2).weekday() == 4
# the bills that fly: the first three Fridays of January one by one, then one bill per month (February also carries January's last two),
# December, and the bonus. The pile in the outline grows by what each one carries: to scale with the refund brick.
SLIP_FRI = [1, 1, 1, FRI[1] + FRI[0] - 3] + FRI[2:11] + [FRI[11], 0]
assert sum(SLIP_FRI) == 52 and len(SLIP_FRI) == 15
CUM = []; _s = 0.0
for i, n in enumerate(SLIP_FRI):
    _s += n * FG["extra_wk"] + (FG["bonus_over"] if i == len(SLIP_FRI) - 1 else 0.0); CUM.append(_s / FG["refund"])
assert abs(CUM[-1] - 1.0) < 1e-5                                                  # 52 Fridays + the bonus = the refund (a cent of weekly rounding)
M_DAYS = 365.25 / 12
BAND_DAYS = (D(2027, 5, 30) - D(2027, 4, 15)).days; assert BAND_DAYS == FG["int_days"] == 45   # the IRS's 45 days after the deadline end on May 30

CUT = [0.0, CS("c8") - 0.4, CS("c11") - 0.4, CS("c14") - 0.4, DUR]               # the line · the brick, close · the deadline · the back room
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
def flight(a, b, u, arc): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - arc * 4 * u * (1 - u))
WY, WS, HOPD = 885, 0.88, 0.36
def s2b(x, y, wx_, lf=0.0): return ((x - wx_) / WS, (y - WY) / WS + LEG1 + lf)      # screen -> Walt's body units (lf: his lift, body units)
REST_L, REST_R = (-196, -76), (196, -76); UP_L, UP_R = (-205, -318), (205, -318)
BS = 0.8; BW8, BH8 = BRW * BS, BRH * BS

# ================================================================== set 1: the clothesline (scenes 1 and 2)
CALX, CALY = 190, 70                                                              # the wall calendar where chapter 6 left it (JAN)
LINE_Y, LX0 = 120.0, 322.0
TX = [380.0 + 114.0 * i for i in range(11)] + [1650.0, 1764.0]                    # FEB ... DEC 2026, JAN, FEB 2027
TM = ["FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC", "JAN", "FEB"]
TABW, TABH = 96.0, 84.0
PX, PY = 1765.0, GY - BRH / 2                                                      # where the refund waits (the outline), scale 1
FRI_SQ = (CALX - 113 + 5 * 33 + 12.5, CALY + 92 + 13)                             # Friday, Jan 2, 2026: first row, sixth column (weeks start on Sunday)
BRY = 350.0                                                                       # the brace under the year
# ------------------------------------------------------------------ beats: the line
T_CIR = 0.22
FLY = 0.7
T_GH = WT("c2", "reefund")
TSL = [WT("c2", "left") - 0.05, WT("c3", "next") - 0.05, WT("c3", "next", 1) - 0.05]
TTAB = [CS("c4") + 0.12 + 0.38 * i for i in range(10)]                           # FEB ... NOV pinned up
T_DEC = WT("c4b", "december") - 0.05; T_BON = WT("c4b", "bonus")
TTAB += [T_DEC, WT("c5", "then"), WT("c6", "and")]                                # DEC, JAN, FEB
TSL += [x + 0.1 for x in TTAB[:10]] + [T_DEC + 0.12, T_BON]                        # one bill per slip of SLIP_FRI
assert len(TSL) == len(SLIP_FRI)
T_RET = WT("c5", "return"); T_CARD = T_RET + 0.55; T_BAND = T_CARD + 0.05
TH6 = [WT("c6", "goes") - 0.05 + 0.42 * i for i in range(6)]                       # Walt hops the whole line
T_BR0 = WT("c7", "gone") - 0.1; T_BR1 = WT("c7", "almost") + 0.25; T_14 = WT("c7", "fourteen")
T_LB = WT("c7b", "looks")
T_PT = WT("c8", "comes"); T_SAME = WT("c8", "same"); T_SIZE = WT("c8", "size")
T_WAIT = WT("c9", "waits"); T_TAP = CE("c9") + 0.1; TAPS = [T_TAP + 0.42, T_TAP + 0.8]; T_TAPX = T_TAP + 1.2; T_MOTE = T_TAP + 1.65
TP0 = CE("c10") + 0.12; TW0 = TP0 + 0.5; TW1 = TW0 + 1.4
assert TSL[2] + FLY < CS("c4") and TSL[13] + FLY < T_BON + FLY < T_RET and T_BAND + 0.4 < TTAB[12] and TH6[-1] + HOPD < CS("c7") - 0.1, "a beat does not fit (line)"
assert T_BR1 < T_14 and T_LB + 1.6 < CUT[1] and T_MOTE + 0.5 < CS("c10") and TW1 + 0.3 < CUT[2], "a beat does not fit (brick)"

# ================================================================== set 2: the deadline (the same line, close on 2027)
M2, FEB0, LINE2 = 300.0, 160.0, 120.0
DAYS27 = [28, 31, 30, 31, 30, 31]                                                  # FEB ... JUL 2027
TM2 = ["FEB", "MAR", "APR", "MAY", "JUN", "JUL"]
def x27(month, day): return FEB0 + M2 * (month - 2 + (day - 1) / DAYS27[month - 2])   # a day of 2027 on the line (a month is M2 wide)
X_MINE = x27(2, 19)                                                                # Walt's refund, issued by Feb 19
X_DL = x27(4, 15)                                                                  # the deadline
X_BE = x27(5, 30)                                                                  # 45 days later
assert abs((X_BE - X_DL) - M2 * BAND_DAYS / M_DAYS) < 12                          # the band is 45 days long at M2 px a month
HGX, HGY = 850.0, GY - 68.0                                                        # the hourglass on the floor, by the deadline
GHY = GY - BH8 / 2
# ------------------------------------------------------------------ beats: the deadline
T2_IRS = WT("c11", "i") - 0.05; T2_LATE = WT("c11", "late") - 0.1; T2_GO = 1.7; T2_DL = WT("c11", "deadline")
def ghost_x(t): return X_DL + (1600.0 - X_DL) * E("io", lin(t, T2_LATE, T2_LATE + T2_GO))   # the late refund's day on the line (its left edge)
def _cross(x):
    a, b = T2_LATE, T2_LATE + T2_GO
    for _ in range(40):
        m = (a + b) / 2; a, b = (m, b) if ghost_x(m) < x else (a, m)
    return (a + b) / 2
T2_BE = _cross(X_BE); TCOIN = [_cross(X_BE + 40 + 80 * j) for j in range(3)]
T2_FADE = T2_LATE + T2_GO + 0.9
T2_CAME = WT("c12", "came"); T2_TIME = WT("c12", "time"); T2_SPARE = WT("c12", "spare")
T2_GRAB = WT("c13", "clock") - 0.1; T2_LIFT = T2_GRAB + 0.45; T2_FL0 = WT("c13", "other") - 0.1; T2_FL1 = T2_FL0 + 0.45
assert T2_IRS + 0.5 < T2_LATE and TCOIN[-1] + 0.5 < CS("c12") and T2_FADE + 0.4 < CS("c12") and T2_FL1 + 0.5 < CUT[3], "a beat does not fit (deadline)"

# ================================================================== set 3: the back room
SX0, SX1, SY_UP, SY_LO, STOP = 920.0, 1820.0, 430.0, 660.0, 250.0
LOW = [1010.0, 1190.0, 1370.0, 1550.0, 1730.0]; UPP = [1100.0, 1280.0, 1460.0, 1640.0]
STX, STY = 270.0, 748.0                                                            # the stool; the hourglass stands on it
BLOWN = 1190.0
# ------------------------------------------------------------------ beats: the back room
T3_HG0 = CUT[3] + 0.15
T3_REF = WT("c14", "refund"); T3_SENT = WT("c14", "sent"); T3_OWN = WT("c14", "own"); T3_ASK = WT("c14", "asked"); T3_TIE = T3_ASK + 0.5; T3_RET = WT("c14", "return"); T3_UP = T3_RET + 0.3; T3_GONE = T3_UP + 0.8
T3_WO = WT("c14b", "without"); T3_WEB = T3_WO + 0.45
T3_THESE = WT("c15", "these")
T3_BLOW = WT("c16", "blows"); T3_CLOUD = T3_BLOW + 0.55; T3_FACE = T3_CLOUD + 0.75; TCOUGH = [T3_FACE + 0.1, T3_FACE + 0.45, T3_FACE + 0.8]; T3_CLR = T3_FACE + 1.6
T3_THREE = WT("c17", "three"); T3_YRS = WT("c17", "years"); T3_GATE = WT("c17", "treasury") - 0.05
T3_BACK = WT("c17b", "backs") - 0.1
T3_W = WT("c18", "walt"); T3_ASKD = WT("c18", "asked"); T3_HOME = WT("c18", "home")
assert T3_TIE < T3_RET and T3_GONE < CS("c14b") and T3_CLR < CS("c17") - 0.2 and T3_GATE + 0.6 < CS("c17b") and T3_HOME + 0.35 + HOPD + 0.5 < DUR, "a beat does not fit (room)"

# ================================================================== Walt on the floor: hops (start, dx px, height px), per set
SETS = [(CUT[0], CUT[2], 560.0), (CUT[2], CUT[3], 600.0), (CUT[3], CUT[4], 560.0)]
HOPS = [(0.35, -60.0, 46.0), (1.75, -20.0, 40.0), (CS("c2") - 0.1, 0.0, 36.0)] + [(x, 160.0, 58.0) for x in TH6] + [(CE("c7") + 0.05, 0.0, 40.0),
        (T_LB + 1.3, 0.0, 36.0), (CS("c10") - 0.05, 0.0, 30.0),
        (T2_IRS + 0.5, 0.0, 36.0), (T2_IRS + 1.4, 0.0, 40.0), (TCOIN[-1] + 0.45, 0.0, 40.0), (T2_FADE + 0.65, 0.0, 40.0), (T2_FL1 + 0.3, 0.0, 40.0),
        (T3_REF + 0.25, 0.0, 36.0), (T3_UP + 0.95, 0.0, 40.0), (CE("c12") + 0.2, 30.0, 36.0), (CE("c12") + 0.62, 30.0, 36.0),
        (T3_TIE + 0.05, 0.0, 34.0), (CE("c14b") + 0.15, 70.0, 42.0), (CE("c14b") + 0.57, 70.0, 42.0),
        (T3_GATE + 0.15, -60.0, 64.0), (T3_BACK, -50.0, 42.0), (T3_BACK + 0.42, -50.0, 42.0), (T3_HOME + 0.35, 0.0, 40.0)]
def set_of(t): return 0 if t < CUT[2] else (1 if t < CUT[3] else 2)
def wx(t):
    a, b, x0 = SETS[set_of(t)]; return x0 + sum(dx * E("io", (t - t0) / HOPD) for t0, dx, _ in HOPS if a <= t0 <= t)
def lift(t): return sum(h * math.sin(math.pi * (t - t0) / HOPD) for t0, _, h in HOPS if t0 <= t < t0 + HOPD) / WS
FAT = Track(0.82)
for _i, _t in enumerate(TSL): FAT.to(_t, 0.82 - 0.08 * CUM[_i], 0.2, "out")         # Walt's body is the chart: a hair thinner each time
FAT.to(T3_BLOW - 0.15, 0.8, 0.25, "out").to(T3_BLOW + 0.45, 0.74, 0.3, "io")          # he fills his cheeks and blows
def top_y(t): return WY - (LEG1 + lift(t) * 1.0 + BH1) * WS
def mouth(t): return (wx(t) + 62, WY - (LEG1 + lift(t) + BH1 * 0.6) * WS)

# ================================================================== props
def tab(c, x, y0, month, k=1.0, gold=False, w=TABW, h=TABH, hh=30.0, size=20, a=1.0):
    """a month pinned to the line by a peg"""
    if k <= 0: return
    c.save(); c.translate(x, y0); c.scale(k, k)
    c.drawRect(R(-w / 2 + 6, 8, w / 2 + 6, h + 8), F(NAVY, 28 * a)); c.drawRRect(RR(-w / 2, 0, w / 2, h, 7), F(WHITE, 255 * a))
    c.save(); c.clipRRect(RR(-w / 2, 0, w / 2, h, 7), True); c.drawRect(R(-w / 2, 0, w / 2, hh), F(GOLD if gold else CORAL, 255 * a)); c.restore()
    c.drawRRect(RR(-w / 2, 0, w / 2, h, 7), S(NAVY, 4.5, 255 * a)); label(c, month, 0, hh / 2 + 1, size, NAVY if gold else CREAM, 900, a=a)
    cw = (w - 22) / 5; ch = (h - hh - 14) / 3
    for r in range(3):
        for q in range(5): c.drawRRect(RR(-w / 2 + 11 + q * cw + 2, hh + 7 + r * ch + 2, -w / 2 + 11 + (q + 1) * cw - 2, hh + 7 + (r + 1) * ch - 2, 3), F(GRID, 255 * a))
    c.drawRect(R(-6, -14, 6, 9), F(WOOD, 255 * a)); c.drawRect(R(-6, -14, 6, 9), S(NAVY, 3, 255 * a)); c.restore()
def form1040(c, x, y, k=1.0, rot=0.0):
    """the return: a small Form 1040, as chapter 6 draws it"""
    if k <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); c.drawRect(R(-19, -28, 25, 38), F(NAVY, 30))
    box(c, RR(-23, -34, 23, 34, 3), PAPER2, 3.5); L(c, "1040", 0, -14, 15, NAVY, LORA, 700)
    for i in range(3): c.drawLine(-14, 4 + 10 * i, 14, 4 + 10 * i, S(NAVY, 2, 110))
    c.restore()
def tagged(c, t, x, y, sc, t0):
    """a 1040 on a short string at the brick's top right (a refund that was asked for)"""
    k = pop(t, t0, 0.25); ax, ay = x + 52 * sc, y - BRH * sc / 2 + 6; r = 10 + 7 * dmp(t - t0, 2.4, 0.2)
    c.drawLine(ax, ay, ax + 22, ay - 30 * k, S(NAVY, 3)); form1040(c, ax + 22, ay - 30 * k - 30, 0.8 * k, r)
def hourglass(c, x, y, k=1.0, rot=0.0, top=1.0, flow=0.0):
    """an hourglass centred at (x, y); top = the sand in the bulb that is up when rot is 0 (0..1); flow = the falling stream 0..1"""
    if k <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); H2, Wb, nk = 50.0, 34.0, 5.0
    p = skia.Path(); p.moveTo(-Wb, -H2); p.cubicTo(-Wb, -12, -nk, -9, -nk, 0); p.cubicTo(-nk, 9, -Wb, 12, -Wb, H2); p.lineTo(Wb, H2)
    p.cubicTo(Wb, 12, nk, 9, nk, 0); p.cubicTo(nk, -9, Wb, -12, Wb, -H2); p.close()
    c.drawPath(p, F(WHITE, 170)); c.save(); c.clipPath(p, True); top = clamp(top); hs = H2 - 8
    if top > 0.005: c.drawRect(R(-Wb, -hs * math.sqrt(top) - 2, Wb, 0), F(SAND))
    if top < 0.995: hb = hs * math.sqrt(1 - top); c.drawRect(R(-Wb, H2 - hb, Wb, H2), F(SAND))
    if flow > 0 and 0.005 < top < 0.995: c.drawLine(0, 0, 0, H2, S(SAND, 3.5, 255 * flow))
    c.restore(); c.drawPath(p, S(NAVY, 5)); c.drawLine(-Wb + 10, -H2 + 8, -Wb + 16, -20, S(WHITE, 4, 200))
    for xx in (-Wb - 8, Wb + 8): c.drawLine(xx, -H2 - 4, xx, H2 + 4, S(NAVY, 8)); c.drawLine(xx, -H2 - 4, xx, H2 + 4, S(WOOD, 3.5))
    for yy in (-H2 - 8, H2 + 8): box(c, RR(-Wb - 14, yy - 8, Wb + 14, yy + 8, 4), WOOD, 4.5)
    c.restore()
def coin(c, x, y, k=1.0):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k); c.drawCircle(4, 5, 16, F(NAVY, 40)); c.drawCircle(0, 0, 16, F(GOLD)); c.drawCircle(0, 0, 16, S(NAVY, 4))
    c.drawCircle(0, 0, 9, S("#B98A26", 2.5)); c.restore()
def puff(c, x, y, r, a):
    if a <= 0: return
    for dx, dy, f in ((0, 0, 1.0), (-0.7, 0.25, 0.75), (0.75, 0.2, 0.8), (-0.3, -0.55, 0.7), (0.4, -0.5, 0.65), (0.05, 0.55, 0.6)):
        c.drawCircle(x + dx * r, y + dy * r, r * f, F(DUST, 150 * a))
    for dx, dy, f in ((0, 0, 1.0), (-0.7, 0.25, 0.75), (0.75, 0.2, 0.8)): c.drawCircle(x + dx * r, y + dy * r, r * f, S(NAVY, 3, 90 * a))

# ================================================================== scene 1: the line
def line1(c, t):
    xl = LX0 if t < TTAB[0] - 0.1 else min(1905.0, max(TX[i] + 64 for i in range(len(TTAB)) if TTAB[i] - 0.1 <= t) + 40 * min(1.0, (t - TTAB[0] + 0.1) / 0.3))
    if xl > LX0: c.drawLine(LX0 - 4, LINE_Y, xl, LINE_Y, S(NAVY, 3.5)); c.drawCircle(LX0 - 4, LINE_Y, 6, F(NAVY))
    for i, x in enumerate(TX):
        t0 = TTAB[i]
        if t < t0: continue
        dy = -38 * (1 - E("out", lin(t, t0, t0 + 0.22))); sw = 4 * dmp(t - t0 - 0.22, 2.2, 0.15)
        c.save(); c.translate(x, LINE_Y + 2); c.rotate(sw); tab(c, 0, 4 + dy, TM[i], 1.0, i >= 11); c.restore()
def brace(c, t):
    if t < T_BR0: return
    u = E("io", lin(t, T_BR0, T_BR1)); x0, x1, xm = 70.0, 1812.0, 941.0; xe = x0 + (x1 - x0) * u; p = S(NAVY, 5)
    c.drawLine(x0, BRY - 16, x0, BRY, p); c.drawLine(x0, BRY, xe, BRY, p)
    if xe >= xm: c.drawLine(xm, BRY, xm, BRY + 14, p)
    if u >= 1: c.drawLine(x1, BRY, x1, BRY - 16, p)
    if t >= T_14: plate(c, "ALMOST 14 MONTHS", xm, BRY + 46, 26, NAVY, CREAM, pop(t, T_14, 0.22), pad=16)
def pile_h(t):
    n = sum(1 for x in TSL if t >= x + FLY); h = BRH * (CUM[n - 1] if n else 0.0)
    if n: h *= 1 + 0.05 * max(0.0, dmp(t - TSL[n - 1] - FLY, 3.0, 0.3))
    return h
def tapjig(t): return sum(5 * max(0.0, dmp(t - x, 3.0, 0.25)) for x in TAPS)
def refund1(c, t):
    """the outline at the far end, the pile in it, the band, the 1040, the snap of the outline (same size), the speck of dust"""
    if t < T_GH: return
    jx = tapjig(t)
    if t < T_BAND: brick(c, PX, PY, pop(t, T_GH, 0.25), ghost=1.0)
    h = pile_h(t)
    if t < T_BAND:
        if h > 2: brick(c, PX, GY - h / 2, 1.0, w=BRW, h=h, band=False)
    elif t < T_BAND + 0.35:
        brick(c, PX, PY, 1.0, band=False); c.save(); c.clipRect(R(PX - 120, PY - 90, PX + 120, PY - 90 + 180 * E("out", (t - T_BAND) / 0.35))); brick(c, PX, PY, 1.0); c.restore()
    else: brick(c, PX + jx, PY, 1.0)
    if t >= T_CARD: tagged(c, t, PX + jx, PY, 1.0, T_CARD)
    if T_SAME <= t < T_SAME + 1.6:
        k = 1.0 + 0.16 * (1 - E("out", lin(t, T_SAME, T_SAME + 0.3))); a = 1 - lin(t, T_SAME + 0.9, T_SAME + 1.6)
        brick(c, PX + jx, PY, k, ghost=1.0, a=a)
    if t >= T_SIZE: plate(c, "SAME SIZE", PX, PY - BRH / 2 - 140, 22, NAVY, CREAM, pop(t, T_SIZE, 0.22), pad=14)
    if T_MOTE <= t < T_MOTE + 0.9: u = (t - T_MOTE) / 0.9; puff(c, PX + 30 + 24 * u, PY - BRH / 2 - 10 - 34 * u, 11 + 9 * u, 1 - u)
def slips(c, t):
    for i, t0 in enumerate(TSL):
        if not t0 <= t < t0 + FLY: continue
        u = E("io", (t - t0) / FLY); a0 = (wx(t0) + 50, top_y(t0) + 30); b0 = (PX, GY - BRH * (CUM[i - 1] if i else 0.0) - 10)
        p = flight(a0, b0, u, 260 if i < 3 else 200); k = 0.5 if i < len(TSL) - 1 else 0.62
        bill(c, p[0], p[1], 360 * u * (1 if i % 2 else -1) * 0.6, k, band=GOLD if i == len(TSL) - 1 else None)
def card1(c, t):
    if not T_RET <= t < T_CARD: return
    u = E("io", (t - T_RET) / (T_CARD - T_RET)); p = flight((wx(T_RET) + 60, top_y(T_RET) + 80), (PX + 74, PY - BRH / 2 - 54), u, 180); form1040(c, p[0], p[1], 0.8, 10 + 340 * u)
def circle1(c, t):
    if t < T_CIR: return
    k = pop(t, T_CIR, 0.25); r = 21 * k * (1 + 0.12 * max(0.0, dmp(t - WT("c1", "friday"), 2.6, 0.25)))
    c.drawCircle(FRI_SQ[0], FRI_SQ[1], r, S(CORAL, 5))
def tap_hand(t, x, lf):
    """his right hand on screen while he taps the brick's side twice"""
    side = (PX - BRW / 2 - 4, PY + 8); near = (side[0] - 40, side[1] - 10); rest = s2b(*side, x, lf)
    if t < TAPS[0]: v = E("io", lin(t, T_TAP, TAPS[0])); p = mix(near, side, v) if t >= TAPS[0] - 0.12 else near
    elif t < TAPS[1]: p = mix(side, near, E("io", lin(t, TAPS[0], TAPS[0] + 0.18))) if t < TAPS[1] - 0.12 else mix(near, side, E("io", lin(t, TAPS[1] - 0.12, TAPS[1])))
    else: p = mix(side, near, E("io", lin(t, TAPS[1], TAPS[1] + 0.18)))
    return s2b(*p, x, lf)
def arm_tap(t, x, lf):
    k = E("io", lin(t, T_TAP - 0.3, T_TAP + 0.05)) * (1 - E("io", lin(t, T_TAPX, T_TAPX + 0.42))); hb = tap_hand(t, x, lf)
    return (REST_R[0] + (hb[0] - REST_R[0]) * k, REST_R[1] + (hb[1] - REST_R[1]) * k)
NOTE = Note("no interest?!", (1110, 520), -3.0, 76); PEN = Pencil(TP0).write(NOTE, TW0, TW1)
assert T("no interest?!", 76, PENCIL, CAVEAT, 700).width() < 420
def s_line(c, t):
    ground(c); calendar(c, CALX, CALY, "JAN"); circle1(c, t); line1(c, t); brace(c, t); refund1(c, t); card1(c, t)
    x = wx(t); lf = lift(t); P = A.params(t, fat=FAT(t), bills=1, lift=lf)
    if T_TAP - 0.3 <= t < T_TAPX + 0.42: P["armR"] = arm_tap(t, x, lf)
    walt(c, x, WY, WS, P); slips(c, t)
    if t >= CUT[1]: NOTE.draw(c, lin(t, TW0, TW1)); PEN.draw(c, t) if TP0 <= t < TW1 + 0.6 else None

# ================================================================== scene 2: the deadline
def line2(c, t):
    c.drawLine(-20, LINE2, W + 20, LINE2, S(NAVY, 3.5))
    for i, m in enumerate(TM2):
        x = FEB0 + M2 * (i + 0.5); c.save(); c.translate(x, LINE2 + 2); c.rotate(1.5 * math.sin(1.3 * t + i)); tab(c, 0, 4, m, 1.0, True, 200.0, 124.0, 40.0, 30); c.restore()
def deadline(c, t):
    if t < T2_IRS: return
    u = E("out", lin(t, T2_IRS, T2_IRS + 0.4)); y0 = LINE2 + 132; c.drawLine(X_DL, y0, X_DL, y0 + (GY - y0) * u, S(CORAL, 5, dash=(12, 9)))
    if t >= T2_DL: plate(c, "DEADLINE", X_DL, 318, 22, CORAL, CREAM, stamp(t, T2_DL, 0.16, 1.6), pad=14)
def band(c, t):
    if t < T2_LATE: return
    xe = min(X_BE, ghost_x(t)); a = 1.0 if t < T2_FADE else 1 - 0.6 * lin(t, T2_FADE, T2_FADE + 0.4)
    c.drawRect(R(X_DL, GY + 6, xe, GY + 22), F(CORAL, 70 * a)); c.drawLine(X_DL, GY + 14, xe, GY + 14, S(CORAL, 4, 200 * a, dash=(10, 8)))
    if t >= T2_BE: c.drawLine(X_BE, GY + 2, X_BE, GY + 26, S(CORAL, 5, 255 * a))
def hg_state(t):
    """(top, flow) of the hourglass in scene 2: full; runs out while the late refund crosses the IRS's 45 days; flipped full again"""
    if t >= T2_FL1: return 1.0 - 0.04 * lin(t, T2_FL1, CUT[3]), 1.0
    if t < T2_LATE: return 1.0, 0.0
    top = 1 - clamp((ghost_x(t) - X_DL) / (X_BE - X_DL)); return top, (1.0 if 0 < top < 1 else 0.0)
def hg_hand(t):
    """the hourglass's centre on screen in scene 2: on the floor, then in Walt's right hand, lifted"""
    up = (HGX + 70, 560.0)
    if t < T2_GRAB: return (HGX, HGY)
    return mix((HGX, HGY), up, E("io", lin(t, T2_GRAB + 0.12, T2_LIFT)))
def ghost(c, t):
    if not T2_LATE <= t < T2_FADE + 0.4: return
    x = ghost_x(t) + BW8 / 2 + 2; a = 1 - lin(t, T2_FADE, T2_FADE + 0.4); brick(c, x, GHY, BS * pop(t, T2_LATE, 0.22), ghost=1.0, a=a)
    for j, t0 in enumerate(TCOIN):
        if t >= t0: coin(c, x - 40 + 40 * j, GHY - BH8 / 2 - 18 - 4 * max(0.0, dmp(t - t0, 3.0, 0.3)), pop(t, t0, 0.2) * a)
def spare(c, t):
    if t < T2_TIME: return
    u = E("out", lin(t, T2_TIME, T2_TIME + 0.45)); x0, x1, y = X_MINE + 84, X_DL - 16, 836.0; xe = x0 + (x1 - x0) * u; p = S(GOLD, 6)
    c.drawLine(x0, y, xe, y, p); c.drawLine(x0, y, x0 + 16, y - 11, p); c.drawLine(x0, y, x0 + 16, y + 11, p)
    if u >= 1: c.drawLine(x1, y, x1 - 16, y - 11, p); c.drawLine(x1, y, x1 - 16, y + 11, p)
def s_dead(c, t):
    ground(c); line2(c, t); deadline(c, t); band(c, t); spare(c, t)
    jx = 3 * max(0.0, dmp(t - T2_CAME - 0.25, 3.0, 0.25)); brick(c, X_MINE + jx, GHY, BS); tagged(c, t, X_MINE + jx, GHY, BS, -10.0)
    ghost(c, t)
    top, flow = hg_state(t); hx, hy = hg_hand(t); x = wx(t); lf = lift(t)
    rot = 180 * E("io", lin(t, T2_FL0, T2_FL1)) if T2_FL0 <= t < T2_FL1 else 0.0
    if T2_FL0 <= t < T2_FL1: top = 0.0
    if t < T2_IRS: k = 0.0
    else: k = pop(t, T2_IRS, 0.25)
    P = A.params(t, fat=FAT(t), bills=1, lift=lf)
    held = t >= T2_GRAB + 0.12
    if held:
        hb = s2b(hx - 6, hy + 8, x, lf); w_ = E("io", lin(t, T2_GRAB - 0.3, T2_GRAB + 0.12)); P["armR"] = hb
        P["held"] = (1, lambda cc, wr, top=top, flow=flow, rot=rot: _held_hg(cc, wr, top, flow, rot))
    else:
        hourglass(c, hx, hy, k, 0.0, top, flow)
        if T2_GRAB - 0.3 <= t: hb = s2b(hx - 6, hy + 8, x, lf); w_ = E("io", lin(t, T2_GRAB - 0.3, T2_GRAB + 0.12)); P["armR"] = mix(P["armR"], hb, w_)
    if T2_CAME - 0.35 <= t < T2_CAME + 0.9:                                        # he pats his own refund
        hb = s2b(X_MINE + 62, GHY - BH8 / 2 + 6 - 10 * abs(math.sin(math.pi * lin(t, T2_CAME, T2_CAME + 0.5) * 2)), x, lf)
        w_ = E("io", lin(t, T2_CAME - 0.35, T2_CAME)) * (1 - E("io", lin(t, T2_CAME + 0.5, T2_CAME + 0.9))); P["armL"] = mix(P["armL"], hb, w_)
    walt(c, x, WY, WS, P)
def _held_hg(c, wr, top, flow, rot):
    c.save(); c.translate(wr[0] + 6 / WS, wr[1] - 8 / WS); c.scale(1 / WS, 1 / WS); hourglass(c, 0, 0, 1.0, rot, top, flow); c.restore()

# ================================================================== scene 3: the back room
def dustlvl(t): return 0.55 + 0.45 * E("io", lin(t, T3_WO, T3_WO + 1.2))
def dusty(c, x, y, lvl, t, blown=False):
    brick(c, x, y, BS); top = y - BH8 / 2
    if blown: lvl *= 1 - lin(t, T3_CLOUD - 0.1, T3_CLOUD + 0.2)
    if lvl <= 0.01: return
    c.drawRect(R(x - BW8 / 2, y - BH8 / 2, x + BW8 / 2, y + BH8 / 2), F(DUST, 70 * lvl)); c.drawRect(R(x - BW8 / 2 - 2, top - 11 * lvl, x + BW8 / 2 + 2, top + 2), F(DUST, 235 * lvl))
    for i in range(9): px = x - BW8 / 2 + 10 + (i * 37 % 127); py = top + 14 + (i * 23 % 80); c.drawCircle(px, py, 3.5, F("#7F796B", 220 * lvl))
def shelf3(c, t):
    for xx in (SX0, SX1): c.drawRect(R(xx - 12, STOP, xx + 12, GY), F(WOOD)); c.drawRect(R(xx - 12, STOP, xx + 12, GY), S(NAVY, 5))
    box(c, RR(SX0 - 22, STOP - 18, SX1 + 22, STOP + 8, 5), WOOD, 5)
    for y in (SY_UP, SY_LO): box(c, RR(SX0 - 4, y, SX1 + 4, y + 22, 4), WOOD, 5); c.drawLine(SX0 + 4, y + 7, SX1 - 4, y + 7, S(WOODL, 3))
    lvl = dustlvl(t)
    for x in UPP: dusty(c, x, SY_UP - BH8 / 2, lvl, t)
    for x in LOW[1:]:                                                              # one of them tries to go on its own, twice: it can't
        jy = -16 * sum(math.sin(math.pi * lin(t, t0, t0 + 0.3)) for t0 in (T3_SENT, T3_SENT + 0.38)) if x == LOW[2] else 0.0
        dusty(c, x, SY_LO - BH8 / 2 + jy, lvl, t, blown=x == BLOWN)
    if t >= T3_WEB:                                                                # a cobweb in the top corner
        u = E("out", lin(t, T3_WEB, T3_WEB + 0.6)); cx, cy = SX0 + 12, STOP + 8; p = S(DUST, 3, 230)
        for a_ in (0, 25, 50, 75, 90): r_ = 120 * u; q = math.radians(a_); c.drawLine(cx, cy, cx + r_ * math.cos(q), cy + r_ * math.sin(q), p)
        for rr in (40, 80, 116):
            if rr <= 120 * u: c.drawArc(R(cx - rr, cy - rr, cx + rr, cy + rr), 0, 90, False, p)
    if T3_WO <= t < T3_WO + 1.4:                                                   # dust settling
        for i in range(14):
            u = lin(t, T3_WO + 0.06 * i, T3_WO + 0.06 * i + 0.8)
            if 0 < u < 1: c.drawCircle(SX0 + 60 + (i * 61 % 820), STOP + 30 + 380 * u + (i % 3) * 40, 5.0, F("#7F796B", 230 * (1 - u)))
def claimed(c, t):
    """the brick that was asked for: a 1040 on a string catches it and it flies home over Walt"""
    x, y = LOW[0], SY_LO - BH8 / 2; lvl = dustlvl(t)
    if t >= T3_GONE: return
    if t >= T3_ASK and t < T3_TIE: u = E("io", (t - T3_ASK) / (T3_TIE - T3_ASK)); p = flight((-60.0, 300.0), (x + 64, y - BH8 / 2 - 40), u, 120); form1040(c, p[0], p[1], 0.8, 360 * u)
    if t < T3_UP: dusty(c, x + 3 * max(0.0, dmp(t - T3_TIE, 3.0, 0.25)), y, lvl, t)
    else: u = E("in", (t - T3_UP) / (T3_GONE - T3_UP)); p = flight((x, y - 26), (-240.0, 210.0), u, 260); brick(c, p[0], p[1], BS, -20 * u); x, y = p
    if t >= T3_TIE: tagged(c, t, x, y, BS, T3_TIE)
def hg3(c, t):
    box(c, RR(STX - 46, STY, STX + 46, STY + 14, 4), WOOD, 4.5)
    for xx in (STX - 34, STX + 34): c.drawLine(xx, STY + 14, xx, GY, S(NAVY, 8)); c.drawLine(xx, STY + 14, xx, GY, S(WOOD, 3.5))
    top = 1 - lin(t, T3_HG0, T3_YRS); hourglass(c, STX, STY - 68, 1.0, 0.0, top, 1.0 if 0 < top < 1 else 0.0)
    if t >= T3_THREE: plate(c, "3 YEARS", STX, STY - 172, 24, NAVY, CREAM, stamp(t, T3_THREE, 0.16, 1.6), pad=14)
def gate(c, t):
    if t < T3_GATE: return
    u = E("in", lin(t, T3_GATE, T3_GATE + 0.25)); dy = -760 * (1 - u) - 10 * max(0.0, dmp(t - T3_GATE - 0.25, 3.2, 0.25))
    x0, x1, y0, y1 = SX0 - 30, SX1 + 30, STOP + 20 + dy, GY + dy
    for xx in range(int(x0 + 30), int(x1), 64): c.drawLine(xx, y0, xx, y1, S(NAVY, 10)); c.drawLine(xx - 2, y0, xx - 2, y1, S("#59607A", 3))
    box(c, RR(x0, y0, x1, y0 + 34, 6), NAVY, 4); box(c, RR(x0, y1 - 26, x1, y1, 6), NAVY, 4)
    if t >= T3_GATE + 0.3: plate(c, "U.S. TREASURY", (x0 + x1) / 2, y0 + 17, 22, NAVY, CREAM, stamp(t, T3_GATE + 0.3, 0.16, 1.6), pad=14)
    if t >= T3_GATE + 0.6:                                                         # the padlock
        k = pop(t, T3_GATE + 0.6, 0.22); px, py = x0 + 2, 560 + dy; c.save(); c.translate(px, py); c.scale(k, k)
        c.drawArc(R(-17, -40, 17, -6), 180, 180, False, S(NAVY, 7)); box(c, RR(-26, -12, 26, 30, 6), GOLD, 5); c.drawCircle(0, 6, 5, F(NAVY)); c.restore()
def blow(c, t):
    if T3_BLOW <= t < T3_BLOW + 0.6:
        u = lin(t, T3_BLOW, T3_BLOW + 0.45); a = 1 - lin(t, T3_BLOW + 0.4, T3_BLOW + 0.6); m = mouth(t)
        for j in range(3):
            y = m[1] - 14 + 14 * j; p = skia.Path(); x1 = m[0] + 20 + (BLOWN - 80 - m[0] - 20) * u; p.moveTo(m[0] + 20, y); p.quadTo((m[0] + x1) / 2, y - 16, x1, y + 4 * j - 4); c.drawPath(p, S(NAVY, 3.5, 200 * a))
    if T3_CLOUD <= t < T3_CLR:
        u = E("io", lin(t, T3_CLOUD, T3_FACE)); m = mouth(t); top = SY_LO - BH8
        x, y = BLOWN + (m[0] + 10 - BLOWN) * u, top - 10 + (m[1] - top + 10) * u; r = 20 + 34 * u; a = 1 - lin(t, T3_CLR - 0.6, T3_CLR)
        puff(c, x + 8 * math.sin(9 * t), y, r, a)
def s_room(c, t):
    ground(c); shelf3(c, t); hg3(c, t); gate(c, t)
    x = wx(t); lf = lift(t); P = A.params(t, fat=FAT(t), bills=1, lift=lf)
    if t >= T3_W: P["held"] = (1, lambda cc, wr, k=pop(t, T3_W, 0.25): _held_card(cc, wr, k))
    walt(c, x, WY, WS, P); claimed(c, t); blow(c, t)
def _held_card(c, wr, k):
    c.save(); c.translate(wr[0], wr[1] - 20 / WS); c.scale(1 / WS, 1 / WS); form1040(c, 0, 0, 1.45 * k, -8.0); c.restore()

# ================================================================== Walt's acting (one Actor; a cut() at every scene change)
A = Actor("neutral", (-0.95, -0.6), REST_L, REST_R)
A.cut(0.0, "worried", (-0.95, -0.7), -0.5, 0.3, REST_L, REST_R)                   # as chapter 6 left him: turned to the calendar
# the line
A.turn.to(0.3, -0.3, 0.4); A.face(T_CIR, "think", 0.3); A.kick("sq", 0.35 + HOPD, 0.7); A.look.to(T_CIR, (-0.98, -0.85), 0.2, "io")
A.arms(WT("c1", "friday") - 0.35, L=(-215, -236), dur=0.4); A.gesture(WT("c1", "friday") - 0.05, "pointL", 1.0); A.gesture(CE("c1") + 0.2, "pointL", 0.0, 0.25); A.arms(CE("c1") + 0.3, L=REST_L, dur=0.42)
for _i, _t in enumerate(TSL):
    A.kick("sq", _t, 0.9 if _i < 3 else 0.5).kick("tab", _t, 4 if _i < 3 else 2)
A.arms(WT("c2", "first") - 0.1, L=(-150, -330), R=(150, -330), dur=0.35); A.face(WT("c2", "first"), "worried", 0.2, br=0.8); A.arms(TSL[0] + 0.15, L=REST_L, R=REST_R, dur=0.42)
A.kick("sq", 1.75 + HOPD, 0.6); A.kick("sq", CS("c2") - 0.1 + HOPD, 0.6); A.kick("sq", CE("c7") + 0.05 + HOPD, 0.6)
A.face(TSL[0], "surprised", 0.14, br=0.7); A.turn.to(TSL[0] + 0.05, 0.4, 0.35); A.look.to(TSL[0] + 0.1, (0.98, -0.6), 0.3, "io"); A.face(TSL[0] + 0.7, "worried", 0.3, br=0.6)
A.look.to(TSL[0] + 0.9, (0.9, 0.1), 0.3, "io"); A.look.to(TSL[1] - 0.1, (0.3, -0.9), 0.14, "out"); A.look.to(TSL[1] + 0.2, (0.95, -0.2), 0.3, "io")
A.look.to(TSL[2] - 0.1, (0.3, -0.9), 0.14, "out"); A.look.to(TSL[2] + 0.2, (0.95, -0.2), 0.3, "io"); A.face(TSL[2] + 0.1, "worried", 0.2, br=0.8)
A.look.to(TTAB[0], (-0.3, -0.98), 0.2, "io"); A.look.to(TTAB[0] + 0.3, (0.95, -0.95), TTAB[9] - TTAB[0], "io"); A.tremble.to(TTAB[0] + 0.2, 0.2, 0.3); A.tremble.to(TTAB[9] + 0.5, 0.0, 0.3)
A.look.to(T_DEC, (0.95, -0.85), 0.14, "out"); A.face(T_BON, "surprised", 0.14, br=0.8); A.kick("sq", T_BON + 0.02, 0.9); A.face(T_BON + 0.6, "worried", 0.3, br=0.5)
A.look.to(T_RET - 0.1, (0.6, -0.4), 0.2, "io"); A.face(T_RET, "think", 0.3); A.arms(T_RET - 0.25, R=(215, -230), dur=0.3, lead="R"); A.arms(T_RET + 0.25, R=REST_R, dur=0.4, lead="R")
A.look.to(T_CARD - 0.1, (0.98, -0.1), 0.2, "io"); A.face(T_BAND + 0.1, "aha", 0.22); A.kick("sq", T_BAND + 0.1, 0.6)
A.face(TH6[0] - 0.1, "joy", 0.2)
for _t in TH6: A.kick("sq", _t + HOPD, 0.7)
A.face(TH6[-1] + HOPD + 0.1, "happy", 0.25); A.look.to(TH6[-1] + HOPD, (0.98, 0.25), 0.2, "io")
A.look.to(T_BR0, (-0.95, -0.85), 0.25, "io"); A.turn.to(T_BR0, -0.3, 0.4); A.face(T_14, "surprised", 0.14, br=0.9); A.kick("sq", T_14 + 0.02, 0.8).kick("tab", T_14, 4)
A.turn.to(T_LB - 0.1, -0.55, 0.4); A.look.to(T_LB, (-0.98, -0.9), 0.2, "io"); A.look.to(T_LB + 0.3, (0.4, -0.95), 1.1, "io"); A.face(T_LB + 0.2, "worried", 0.3, br=0.7)
A.kick("sq", T_LB + 1.3 + HOPD, 0.7); A.turn.to(T_LB + 1.3, 0.3, 0.4); A.look.to(T_LB + 1.35, (0.95, 0.4), 0.25, "io"); A.face(T_LB + 1.4, "think", 0.3)
# the brick, close
A.cut(CUT[1], "think", (0.95, 0.4), 0.3, 0.0, REST_L, REST_R)
A.arms(T_PT - 0.3, R=(210, -170), dur=0.4, lead="R"); A.pdirR.to(T_PT - 0.3, 20.0, 0.01); A.gesture(T_PT, "pointR", 1.0); A.gesture(T_SIZE + 0.4, "pointR", 0.0, 0.25); A.arms(T_SIZE + 0.5, R=REST_R, dur=0.42, lead="R")
A.face(T_SAME, "surprised", 0.14, br=0.6); A.kick("sq", T_SAME + 0.02, 0.6); A.face(T_SIZE + 0.2, "smug", 0.25)
A.face(T_WAIT, "think", 0.3); A.brow.to(T_WAIT, 0.6, 0.2); A.look.to(T_WAIT, (0.95, 0.5), 0.2, "io"); A.turn.to(T_WAIT, 0.45, 0.35)
for _t in TAPS: A.kick("sq", _t, 0.4)
A.brow.to(T_TAPX, 0.9, 0.2); A.look.to(T_TAPX + 0.1, (0.9, 0.15), 0.3, "io"); A.face(T_MOTE, "neutral", 0.25, br=0.4); A.look.to(T_MOTE, (0.9, -0.2), 0.2, "io"); A.brow.to(T_MOTE + 0.4, 0.2, 0.3)
A.face(WT("c10", "interest"), "worried", 0.25, br=0.7); A.kick("sq", CS("c10") - 0.05 + HOPD, 0.5)
A.arms(TP0, L=(-150, -40), R=(150, -40), dur=0.45); A.look.to(TW0, (-0.45, -0.95), 0.3, "io"); A.kick("sq", TP0 + 0.1, -0.5); A.tremble.to(TP0 + 0.2, 0.2, 0.2); A.tremble.to(TW1 + 0.2, 0.0, 0.2)
# the deadline
A.cut(CUT[2], "neutral", (-0.9, 0.3), -0.3, 0.0, REST_L, REST_R)
A.look.to(T2_IRS - 0.05, (0.95, 0.35), 0.14, "out"); A.turn.to(T2_IRS, 0.4, 0.4); A.face(T2_IRS + 0.1, "think", 0.3); A.kick("sq", T2_IRS + 0.5 + HOPD, 0.6)
A.look.to(T2_LATE, (0.98, 0.45), 0.14, "out"); A.face(T2_LATE + 0.1, "neutral", 0.3); A.look.to(T2_BE, (0.98, 0.3), 0.3, "io")
A.face(TCOIN[0], "surprised", 0.14, br=0.8); A.kick("sq", TCOIN[0] + 0.02, 0.8).kick("tab", TCOIN[0], 4); A.face(TCOIN[-1] + 0.3, "aha", 0.22); A.kick("sq", TCOIN[-1] + 0.45 + HOPD, 0.6)
A.look.to(T2_DL, (0.9, -0.2), 0.2, "io")
A.turn.to(CS("c12") - 0.4, -0.45, 0.4); A.look.to(CS("c12") - 0.35, (-0.95, 0.6), 0.25, "io"); A.face(T2_CAME, "happy", 0.25); A.kick("sq", T2_CAME + 0.25, 0.5)
A.look.to(T2_TIME, (0.4, 0.75), 0.4, "io"); A.face(T2_SPARE, "smug", 0.25)
A.turn.to(CE("c12") + 0.1, 0.45, 0.35); A.look.to(CE("c12") + 0.1, (0.95, 0.4), 0.25, "io"); A.kick("sq", CE("c12") + 0.2 + HOPD, 0.6).kick("sq", CE("c12") + 0.62 + HOPD, 0.6)
A.face(T2_GRAB, "think", 0.25); A.look.to(T2_GRAB, (0.7, 0.85), 0.2, "io"); A.look.to(T2_LIFT, (0.6, -0.6), 0.3, "io"); A.face(T2_FL0, "aha", 0.22); A.kick("sq", T2_FL1, 0.6).kick("tab", T2_FL1, 4); A.kick("sq", T2_IRS + 1.4 + HOPD, 0.6); A.kick("sq", T2_FADE + 0.65 + HOPD, 0.6); A.kick("sq", T2_FL1 + 0.3 + HOPD, 0.6); A.kick("sq", T3_UP + 0.95 + HOPD, 0.6)
# the back room
A.cut(CUT[3], "neutral", (0.95, -0.3), 0.3, 0.0, REST_L, REST_R)
A.look.to(T3_REF, (0.98, -0.1), 0.2, "io"); A.face(T3_REF + 0.1, "think", 0.3); A.kick("sq", T3_REF + 0.25 + HOPD, 0.6); A.look.to(T3_SENT, (0.98, 0.2), 0.14, "out")
A.arms(T3_OWN - 0.1, L=(-232, -150), R=(232, -150), dur=0.35); A.face(T3_OWN, "neutral", 0.25, br=0.6); A.arms(T3_OWN + 0.55, L=REST_L, R=REST_R, dur=0.42)
A.look.to(T3_ASK - 0.05, (-0.85, -0.9), 0.14, "out"); A.look.to(T3_ASK + 0.15, (0.9, -0.5), 0.35, "io"); A.face(T3_TIE, "aha", 0.22); A.kick("sq", T3_TIE + 0.05 + HOPD, 0.6)
A.look.to(T3_UP, (0.8, -0.9), 0.14, "out"); A.look.to(T3_UP + 0.25, (-0.6, -0.98), 0.4, "io"); A.turn.to(T3_UP + 0.2, -0.4, 0.4); A.face(T3_UP + 0.2, "joy", 0.2)
A.turn.to(T3_WO, 0.45, 0.4); A.look.to(T3_WO, (0.95, -0.4), 0.25, "io"); A.face(T3_WO + 0.2, "worried", 0.3, br=0.5); A.kick("sq", CE("c14b") + 0.15 + HOPD, 0.6).kick("sq", CE("c14b") + 0.57 + HOPD, 0.6)
A.arms(T3_THESE - 0.3, R=(215, -230), dur=0.4, lead="R"); A.pdirR.to(T3_THESE - 0.3, -10.0, 0.01); A.gesture(T3_THESE - 0.05, "pointR", 1.0); A.gesture(T3_THESE + 0.6, "pointR", 0.0, 0.25); A.arms(T3_THESE + 0.7, R=REST_R, dur=0.42, lead="R")
A.face(T3_BLOW - 0.2, "smug", 0.2); A.look.to(T3_BLOW - 0.2, (0.98, 0.15), 0.2, "io"); A.kick("sq", T3_BLOW - 0.15, -0.6); A.kick("sq", T3_BLOW + 0.1, 0.8)
A.face(T3_FACE - 0.1, "surprised", 0.12, br=0.9)
for _t in TCOUGH: A.kick("sq", _t, 1.1).kick("tab", _t, 4)
A.face(TCOUGH[0], "worried", 0.12, br=0.6, squint=1); A.arms(TCOUGH[0] - 0.05, L=(-150, -270), R=(150, -270), dur=0.3); A.tremble.to(TCOUGH[0], 0.35, 0.15); A.tremble.to(T3_CLR, 0.0, 0.3)
A.arms(T3_CLR - 0.1, L=REST_L, R=REST_R, dur=0.45); A.face(T3_CLR, "neutral", 0.3, br=0.4)
A.turn.to(T3_THREE - 0.3, -0.4, 0.4); A.look.to(T3_THREE - 0.25, (-0.95, -0.4), 0.25, "io"); A.face(T3_THREE, "think", 0.3)
A.turn.to(T3_GATE, 0.4, 0.3); A.look.to(T3_GATE, (0.98, -0.4), 0.14, "out"); A.face(T3_GATE + 0.05, "surprised", 0.12, br=1.0); A.arms(T3_GATE + 0.05, L=(-150, -330), R=(150, -330), dur=0.3)
A.kick("sq", T3_GATE + 0.06, 1.2).kick("tab", T3_GATE, 5); A.tremble.to(T3_GATE + 0.2, 0.3, 0.2); A.tremble.to(T3_GATE + 1.1, 0.0, 0.3)
A.arms(T3_GATE + 0.9, L=REST_L, R=REST_R, dur=0.45); A.face(T3_GATE + 0.9, "worried", 0.3, br=0.8)
A.arms(T3_BACK - 0.05, L=(-150, -230), R=(150, -230), dur=0.35); A.kick("sq", T3_BACK + HOPD, 0.6).kick("sq", T3_BACK + 0.42 + HOPD, 0.6); A.arms(T3_BACK + 0.9, L=REST_L, R=REST_R, dur=0.42)
A.turn.to(T3_W - 0.2, 0.0, 0.4); A.look.to(T3_W - 0.1, (0.3, -0.2), 0.25, "io"); A.face(T3_W, "think", 0.25)
A.arms(T3_W - 0.05, R=(205, -250), dur=0.35, lead="R"); A.arms(T3_ASKD - 0.1, R=UP_R, dur=0.35, lead="R"); A.look.to(T3_ASKD, (0.75, -0.95), 0.25, "io"); A.face(T3_ASKD, "smug", 0.22)
A.arms(T3_HOME - 0.15, L=(-74, -130), R=(74, -130), dur=0.4); A.face(T3_HOME, "joy", 0.2); A.look.to(T3_HOME, (0.0, 0.1), 0.3, "io"); A.kick("sq", T3_HOME + 0.35 + HOPD, 0.8)
A.blinks = [0.9, TSL[0] + 1.0, TSL[2] + 0.8, TTAB[5], T_BON + 0.9, T_BAND + 0.6, TH6[-1] + 0.8, T_14 + 0.6, T_LB + 1.7,
            CUT[1] + 0.5, T_SIZE + 0.6, T_TAPX + 0.3, T_MOTE + 0.6, TW1 - 0.35,
            CUT[2] + 0.4, T2_IRS + 0.8, TCOIN[-1] + 0.8, T2_CAME + 0.7, T2_LIFT + 0.2,
            CUT[3] + 0.5, T3_TIE + 0.5, T3_GONE + 0.5, T3_THESE + 0.8, T3_CLR + 0.3, T3_THREE + 0.5, T3_GATE + 1.3, T3_BACK + 1.0, T3_HOME + 1.2]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
SCENES = [s_line, s_line, s_dead, s_room]
ZOOM = [(1.02, 960, 520), (1.08, 1640, 370), (1.0, W / 2, 560), (1.03, 900, 520)]
CHIPS = [(CS("c1"), CS("c3") - 0.1, "Walt's example: the checked W-4 box takes a little extra every Friday of 2026, from Jan 2"),
         (CS("c4b"), CS("c5") - 0.1, "Walt's example: the December bonus is withheld at a flat 22% (chapter 3)"),
         (CS("c5"), CS("c7") - 0.1, "Walt's example: e-filed at the end of January 2027 · IRS: most refunds in less than 21 days"),
         (CS("c7"), CUT[1] - 0.05, "Walt's example: from Friday, Jan 2, 2026 to a refund issued by Feb 19, 2027"),
         (CS("c8"), CS("c10") - 0.1, "IRS, Form 1040: the refund is the amount overpaid during the year"),
         (CS("c10"), CUT[2] - 0.05, "IRS: there is typically 45 days to issue a refund without paying interest on it"),
         (CS("c11"), CUT[3] - 0.05, "26 U.S.C. § 6611(e): no interest if refunded within 45 days of the due date (or of a late filing)"),
         (CS("c14"), CS("c15") - 0.1, "IRS: a refund is claimed by filing a return, generally within 3 years"),
         (CS("c15"), CS("c17") - 0.1, "IRS IR-2026-37: unclaimed refunds for tax year 2022 faced an April 15, 2026 deadline"),
         (CS("c17"), CS("c18") - 0.1, "IRS IR-2026-37: after three years, “the money becomes the property of the U.S. Treasury”"),
         (CS("c18"), DUR - 0.4, "Sources: IRS (interest, time to claim a refund, IR-2026-37) · 26 U.S.C. § 6611 · opened 13 Dec 2026")]
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    for t0, dx, h in HOPS: P_(t0, "step"); P_(t0 + HOPD, "thud")
    # the line
    P_(0.03, "tick"); P_(T_CIR); P_(T_CIR + 0.25, "tick"); P_(WT("c1", "friday"), "tick"); P_(WT("c1", "friday") - 0.3, "whoosh")
    P_(T_GH, "pop"); P_(T_GH + 0.2, "tick")
    for i, x in enumerate(TSL): P_(x, "zip" if i < 3 else "whoosh"); P_(x + FLY, "tick" if i < len(TSL) - 1 else "thud")
    for x in TTAB: P_(x + 0.2, "tick")
    P_(T_BON + FLY + 0.05, "sparkle"); P_(T_RET, "whoosh"); P_(T_CARD, "tick"); P_(T_BAND, "zip"); P_(T_BAND + 0.35, "sparkle")
    P_(T_BR0, "zip"); P_(T_14); P_(T_14 + 0.1, "sparkle"); P_(T_LB + 0.3, "whoosh")
    P_(T_PT); P_(T_SAME, "zip"); P_(T_SAME + 0.3, "thud"); P_(T_SIZE); P_(T_SIZE + 0.1, "sparkle")
    P_(T_TAP, "whoosh"); [P_(x, "tick") for x in TAPS]; P_(T_TAPX, "step"); P_(T_MOTE, "pop")
    P_(TP0, "whoosh"); [P_(TW0 + (TW1 - TW0) * i / 8, "tick") for i in range(8)]; P_(TW1 + 0.25, "step")
    # the deadline
    P_(T2_IRS, "pop"); P_(T2_IRS + 0.3, "tick"); P_(T2_LATE, "pop"); P_(T2_LATE + 0.15, "whoosh")
    for i in range(5): P_(T2_LATE + 0.1 + (T2_BE - T2_LATE - 0.1) * i / 4, "tick")
    P_(T2_BE, "thud"); [P_(x, "pop") for x in TCOIN]; P_(TCOIN[-1] + 0.1, "sparkle"); P_(T2_DL, "thud"); P_(T2_DL + 0.1, "sparkle"); P_(T2_FADE, "whoosh")
    P_(T2_CAME, "tick"); P_(T2_CAME + 0.25, "tick"); P_(T2_TIME, "zip"); P_(T2_SPARE, "sparkle")
    P_(T2_GRAB, "tick"); P_(T2_GRAB + 0.2, "whoosh"); P_(T2_FL0, "whoosh"); P_(T2_FL1, "thud"); P_(T2_FL1 + 0.1, "sparkle")
    # the back room
    P_(T3_HG0, "tick"); P_(T3_REF, "tick"); P_(T3_SENT, "pop"); P_(T3_SENT + 0.38, "pop"); P_(T3_OWN, "whoosh"); P_(WT("c2", "first") - 0.1, "whoosh"); P_(T3_ASK, "whoosh"); P_(T3_TIE, "zip"); P_(T3_TIE + 0.1, "tick"); P_(T3_UP, "pop"); P_(T3_UP + 0.1, "whoosh")
    P_(T3_WO, "whoosh"); P_(T3_WEB, "zip"); P_(T3_THESE, "tick")
    P_(T3_BLOW - 0.15, "pop"); P_(T3_BLOW, "whoosh"); P_(T3_CLOUD, "whoosh"); P_(T3_FACE, "pop"); [P_(x, "thud") for x in TCOUGH]
    P_(T3_THREE, "thud"); P_(T3_THREE + 0.1, "sparkle"); P_(T3_YRS, "tick"); P_(T3_GATE, "zip"); P_(T3_GATE + 0.25, "thud"); P_(T3_GATE + 0.3, "thud")
    P_(T3_GATE + 0.6, "tick"); P_(T3_GATE + 0.65, "zip")
    P_(T3_W, "pop"); P_(T3_ASKD, "whoosh"); P_(T3_HOME, "pop"); P_(T3_HOME + 0.1, "sparkle")
    return E_

if __name__ == "__main__": film.cli(events)
