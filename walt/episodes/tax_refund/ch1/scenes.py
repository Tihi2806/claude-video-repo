"""The Anatomy of a Tax Refund (Walt #2), chapter 1 "Overpaid". 16:9, 60 fps, voice D @ 1.0, long-form tempo, Walt v1.5.
Own plot: to find out what the brick is, Walt puts it back where it came from: he tosses it into a jar on a lab table, on top of what is
already there. A tax return (a sheet with three of Form 1040's lines) takes two measurements of that jar: everything paid in during the year
(the whole level, line 33) and what the year's tax came to (a line on the glass, line 24c). What sits above the line comes back: the brick
rises out and flies home to Walt, about $3,850 (line 34, "the amount you overpaid"; the owner pencils "overpaid?!"). What if payroll had
taken exactly the tax: the jar refills and stops on the line, the brick in Walt's hands is a ghost, line 34 reads $0. Not what happened.
Then PLATE II, Fig. 1: two columns from one return, the piece that sticks out cut off and pinned, seven parts with their form lines.
The plate's first use in this episode; later chapters light up their own part.
v2 (11 Dec 2026, "fewer numbers"): the voice is v1's (one figure, about $3,850). On the sheet, lines 33 and 24c are bars to one scale, not
amounts; the large plate shows only that figure; chips name the source without the arithmetic.
Figures: episodes/tax_refund/figures.py and sources.json (opened 9 Dec 2026): Form 1040 (2026) lines 24c, 25a, 33, 34, 35a, 36; Form W-2 (2026)
box 2; the example (tax year 2026): paid in $8,962.80, tax $5,117.07, overpaid $3,845.73; on screen rounded to $50 (8,950 - 5,100 = 3,850).
usage: walt build tax_refund/ch1 · walt sheet tax_refund/ch1 T ... · walt check tax_refund/ch1"""
import math, random
from waltkit.scene import *
from waltkit.marks import T, L, pin, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I
from waltkit.props.pencil import Note, Pencil, stroke, loop
from waltkit.props.plate import Plate, numdot, wipe, leader
from episodes.tax_refund.figures import F as FG   # FG: the figures (F is the fill paint of waltkit.draw)
from episodes.tax_refund.props import brick, walt, BRW, BRH
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS
def said(name): return FG.fig[name].said[0][1]                                    # the round figure of figures.py (asserted there)
PAID, TAX, OVER = FG["paid_in"], FG["tax"], FG["refund"]; SPAID, STAX, SOVER = said("paid_in"), said("tax"), said("refund")
assert (SPAID, STAX, SOVER) == (8950, 5100, 3850) and SPAID - STAX == SOVER and abs(PAID - TAX - OVER) < 0.005
DGOLD = "#B98A26"

CUT = [0.0, CS("c2") - 0.45, CS("c5") - 0.4, CS("c9") - 0.4, CS("c12") - 0.4, DUR]   # the toss · measurement one · two, and what comes back · what if · the plate
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])

# ================================================================== scenes 1-4: the lab table (one set; the camera changes)
WX, WY, WS = 300, 885, 0.9                                                        # Walt
TBY = 700                                                                         # the table top
JX, JHW = 850, 96                                                                 # the jar: centre, inner half width
Y0F, HP = 690.0, 330.0; PXD = HP / PAID                                           # the fill's bottom; the height of everything paid in; px per dollar
YP, YT = Y0F - HP, Y0F - TAX * PXD                                                # the top of what was paid in; the line on the glass: the tax
BW_J, BH_J = 2 * JHW - 8.0, YT - YP; YBJ = (YP + YT) / 2                          # the brick in the jar: its height is the refund, to scale
assert abs(BH_J - OVER * PXD) < 1e-6
LAYER = HP / 52; HOVER = (JX, 196.0); HOLD = (235.0, -150.0); HOFF = (62.0, -96.0)
GLASS = RR(JX - JHW - 8, 266, JX + JHW + 8, TBY - 2, 24); INNER = RR(JX - JHW - 3, 270, JX + JHW + 3, TBY - 7, 19); RIM = RR(JX - JHW - 16, 252, JX + JHW + 16, 274, 10)
def b2s(p, drop=0.0): return (WX + WS * p[0], WY - drop + WS * (-LEG1 + p[1]))    # Walt's body units -> screen
def flight(a, b, u, arc): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - arc * 4 * u * (1 - u))

# ------------------------------------------------------------------ beats
LAND = 0.3; TTOSS = WT("c1", "puts") - 0.3; TIN = TTOSS + 0.6; TLANDJ = TIN + 0.22; TLAB = WT("c1", "came")
TFORM = CS("c2") - 0.15; TBOX = [WT("c2", "two"), WT("c2", "two") + 0.32]
TB1 = CS("c3") + 0.05; TR33 = WT("c3", "paid"); T33 = WT("c3", "year") + 0.12
TPT = CS("c4") + 0.75; TWH = WT("c4", "withheld"); TRIP = WT("c4", "paycheck"); RIPD = 1.1
TLN = WT("c5", "tax") - 0.1; TR24 = TLN + 0.55; T24 = WT("c5", "came")
TB3 = CS("c6") + 0.05; TUP = WT("c6", "above") - 0.1; TBACK = WT("c6", "comes"); TCATCH = TBACK + 0.55
T34 = WT("c7", "thirty-eight") - 0.05; TWORD = WT("c8", "word"); TOVER = WT("c8", "overpaid")
TP0 = CE("c8") + 0.12; TLOOP0, TLOOP1 = TP0 + 0.3, TP0 + 0.75; TW0, TW1 = TP0 + 0.85, TP0 + 1.4; TSHRUG = TW1 + 0.1
TIF = CUT[3] + 0.12; TDRAIN = WT("c9", "payroll"); TFILL0 = WT("c9", "exactly"); TSTOP = WT("c9", "stop"); TLINE2 = WT("c9", "line")
TNOTH = WT("c10", "nothing"); TZERO = WT("c10", "back"); TREAL = WT("c11", "isn't"); TSOLID = WT("c11", "happened"); TR34B = WT("c11", "here")
LEV = Track(TAX * PXD).to(TDRAIN, 0.0, 0.4, "io").to(TFILL0, TAX * PXD, TSTOP - TFILL0, "lin")   # the loose fill: what the tax kept
GHOST = Track(0.0).to(TNOTH, 1.0, 0.3, "io").to(TSOLID, 0.0, 0.22, "io")

def hands_mid(t): aL, aR = A.AL(t), A.AR(t); return ((aL[0] + aR[0]) / 2, (aL[1] + aR[1]) / 2 - 80)
def walt_drop(t): return 60 * (1 - E("io", t / LAND))
def brick_at(t):
    """(where, centre (screen), tilt): "jar" = drawn inside the jar's glass, "air" = behind Walt"""
    if t < TTOSS: return "air", b2s(hands_mid(t), walt_drop(t)), 0.0
    if t < TIN: u = (t - TTOSS) / 0.6; return "jar", flight(b2s(hands_mid(TTOSS)), HOVER, u, 110), 14 * math.sin(math.pi * u)
    if t < TLANDJ: return "jar", (JX, HOVER[1] + (YBJ - HOVER[1]) * E("in", (t - TIN) / 0.22)), 0.0
    if t < TUP: return "jar", (JX, YBJ - 5 * dmp(t - TLANDJ, 3.0, 0.3)), 0.0
    if t < TBACK: return "jar", (JX, YBJ + (HOVER[1] - YBJ) * E("io", (t - TUP) / 0.5) + 5 * math.sin((t - TUP) * 5) * lin(t, TUP + 0.5, TUP + 0.7)), 0.0
    wr = A.AR(max(t, TCATCH)); hold = b2s((wr[0] + HOFF[0], wr[1] + HOFF[1]))
    if t < TCATCH: u = (t - TBACK) / 0.55; return "air", flight(HOVER, hold, E("io", u), 110), -12 * math.sin(math.pi * u)
    wr = A.AR(t); return "air", b2s((wr[0] + HOFF[0], wr[1] + HOFF[1])), 0.0

# ------------------------------------------------------------------ the form: a sheet with three of its lines
FX0, FY0, FX1, FY1 = 1140, 150, 1800, 600; FCX, FCY, FROT = (FX0 + FX1) / 2, (FY0 + FY1) / 2, 0.8
ROW = {"24c": (352, CORAL, "tax"), "33": (440, DGREEN, "total payments"), "34": (528, GOLD, "the amount you")}
DX, AX = FX0 + 116, FX1 - 36; W1 = T("the amount you", 26, NAVY, LORA, 600).width() - 16; XO = DX + W1 + 22; WO = T("overpaid", 26, NAVY, LORA, 700).width() - 16
assert XO + WO + 16 + 14 + 6 < AX - T(f"≈ ${SOVER:,}", 32, NAVY, ELITE).width(), "row 34 does not fit the sheet"
TBOXT = {"33": TBOX[0], "24c": TBOX[1], "34": TB3}; TDESC = {"33": TR33, "24c": TR24, "34": TWORD}; TAMT = {"33": T33, "24c": T24, "34": T34}
BARW = 160.0                                                                      # v2: the bar of line 33 (everything paid in); line 24c's is the tax, to the same scale
def paid_k(t):
    """what if: the bar of line 33 follows the jar's level down to the tax, and back"""
    kz = lin(t, TDRAIN, TDRAIN + 0.3) - lin(t, TSOLID, TSOLID + 0.22); return (1 - kz) + kz * LEV(t) / HP
def f2s(x, y): r = math.radians(FROT); dx, dy = x - FCX, y - FCY; return (FCX + dx * math.cos(r) - dy * math.sin(r), FCY + dx * math.sin(r) + dy * math.cos(r))
def form(c, t):
    if t < TFORM: return
    dy = -820 * (1 - E("out", (t - TFORM) / 0.5)); rot = FROT + 2.0 * (1 - E("out", (t - TFORM) / 0.6)) + 0.9 * dmp(t - TFORM - 0.5, 2.0, 0.25)
    c.save(); c.translate(FCX, FCY + dy); c.rotate(rot); c.translate(-FCX, -FCY)
    c.drawRect(R(FX0 + 10, FY0 + 14, FX1 + 10, FY1 + 14), F(NAVY, 34)); c.drawRect(R(FX0, FY0, FX1, FY1), F(PAPER2)); c.drawRect(R(FX0, FY0, FX1, FY1), S(NAVY, 5))
    pin(c, FX0 + 34, FY0 + 30); pin(c, FX1 - 34, FY0 + 30)
    L(c, "Form 1040", FX0 + 70, FY0 + 64, 46, NAVY, LORA, 700, "l"); L(c, "2026", FX1 - 70, FY0 + 66, 40, NAVY, ELITE, None, "r")
    L(c, "U.S. Individual Income Tax Return  ·  three of its lines", FX0 + 38, FY0 + 118, 21, NAVY, LORA_I, 500, "l", a=0.7); c.drawLine(FX0 + 34, FY0 + 146, FX1 - 34, FY0 + 146, S(NAVY, 3))
    for key, (y, col, desc) in ROW.items():
        kb = pop(t, TBOXT[key], 0.2) * (1 + 0.25 * dmp(t - TAMT[key], 3.0, 0.3))
        if kb > 0:
            c.save(); c.translate(FX0 + 66, y); c.scale(kb, kb); c.drawRRect(RR(-40, -28, 40, 28, 8), F(PAPER2)); c.drawRRect(RR(-40, -28, 40, 28, 8), F(col, 95)); c.drawRRect(RR(-40, -28, 40, 28, 8), S(NAVY, 4)); L(c, key, 0, 1, 29, NAVY, ELITE); c.restore()
        c.drawLine(AX - 168, y + 24, AX, y + 24, S(NAVY, 2.5, 110, dash=(3, 7))); wipe(c, desc, DX, y - 1, 26, LORA, 600, lin(t, TDESC[key], TDESC[key] + 0.4))
    y = ROW["34"][0]; kh = lin(t, TOVER, TOVER + 0.3)                              # the form's own word
    if kh > 0: c.drawRect(R(XO + 3, y - 19, XO + 3 + (WO + 10) * kh, y + 17), F(GOLD, 120)); wipe(c, "overpaid", XO, y - 1, 26, LORA, 700, lin(t, TOVER - 0.02, TOVER + 0.25))
    for key, col, full in (("33", GREEN, PAID), ("24c", CORAL, TAX)):               # v2: the two measurements as bars to one scale, not as amounts
        kg = E("out", (t - TAMT[key]) / 0.35) if t >= TAMT[key] else 0.0
        if kg > 0:
            wb = BARW * full / PAID * (paid_k(t) if key == "33" else 1.0) * kg; yb = ROW[key][0]; rb = R(AX - BARW - 4, yb - 14, AX - BARW - 4 + wb, yb + 10)
            c.drawRect(rb, F(col)); c.drawRect(rb, S(NAVY, 3.5))
    zero = TZERO <= t < TR34B                                                     # what if: nothing above the line
    ks = stamp(t, TZERO, 0.18, 1.6) if zero else stamp(t, TR34B if t >= TR34B else T34, 0.18, 1.6)
    if ks > 0: L(c, "$0" if zero else f"≈ ${SOVER:,}", AX, y - 2, 32, CORAL if zero else NAVY, ELITE, None, "r", sc=ks)
    c.restore()

# ------------------------------------------------------------------ the owner's pencil: the form's word, looped
_ov = f2s(XO + 8 + WO / 2, ROW["34"][0]); LOOP, LOOPB = loop(_ov[0], _ov[1] + 1, WO / 2 + 14, 30, random.Random(11), rot=-3)
NOTE = Note("overpaid?!", (1470, 772), -4.0, 104); PEN = Pencil(TP0).trace(LOOP, TLOOP0, TLOOP1).write(NOTE, TW0, TW1)

# ------------------------------------------------------------------ the table and the jar
def table(c):
    c.drawRect(R(612, TBY + 24, 632, GY), F(NAVY)); c.drawRect(R(1068, TBY + 24, 1088, GY), F(NAVY)); c.drawLine(632, TBY + 104, 1068, TBY + 104, S(NAVY, 6))
    c.drawRRect(RR(590, TBY + 8, 1118, TBY + 34, 8), F(NAVY, 30)); box(c, RR(584, TBY, 1112, TBY + 26, 8), WHITE, 7)
def vbracket(c, x, y0, y1, col, k, side):
    """a measuring bracket from y0 up to y1, drawn to the fraction k; its ticks point at the jar"""
    if k <= 0: return
    c.drawLine(x, y0, x, y0 + (y1 - y0) * k, S(col, 6)); c.drawLine(x, y0, x + 16 * side, y0, S(col, 6))
    if k >= 1: c.drawLine(x, y1, x + 16 * side, y1, S(col, 6))
def jar(c, t, where, bp, brot):
    wobble = 1.2 * dmp(t - TLANDJ, 2.6, 0.25) + 0.5 * dmp(t - TSTOP, 2.6, 0.3); lev = LEV(t) + 4 * dmp(t - TLANDJ, 3.0, 0.3) * (t < TUP)
    c.drawOval(R(JX - JHW - 26, TBY - 9, JX + JHW + 26, TBY + 9), F(NAVY, 34)); c.save(); c.translate(JX, TBY); c.rotate(wobble); c.translate(-JX, -TBY)
    c.drawRRect(GLASS, F(WHITE, 120)); c.save(); c.clipRRect(INNER, True)
    if lev > 0.5:
        yt = Y0F - lev; c.drawRect(R(JX - JHW - 4, yt, JX + JHW + 4, Y0F + 6), F(GREEN)); i = 1
        while i * LAYER < lev: yy = Y0F - i * LAYER; c.drawLine(JX - JHW - 2, yy, JX + JHW + 2, yy, S(DGREEN, 1.6, 150)); i += 1
        c.drawLine(JX - JHW - 4, yt, JX + JHW + 4, yt, S(NAVY, 4))
    c.restore()
    if where == "jar": brick(c, bp[0], bp[1], 1.0, brot, w=BW_J, h=BH_J)
    if TRIP <= t < TRIP + RIPD:                                                   # paycheck by paycheck: a glint runs up the layers
        yh = Y0F - HP * E("io", (t - TRIP) / RIPD); c.save(); c.clipRRect(INNER, True); c.drawRect(R(JX - JHW - 4, yh - 9, JX + JHW + 4, yh + 9), F(WHITE, 170)); c.restore()
    if TUP <= t and where != "jar" or t >= TBACK:                                 # where the brick was: an empty outline above the line
        a_ = lin(t, TBACK, TBACK + 0.3) * (1 - lin(t, TDRAIN, TDRAIN + 0.3)); c.drawRect(R(JX - BW_J / 2 + 3, YP + 3, JX + BW_J / 2 - 3, YT - 5), S(DGOLD, 3.5, 200 * a_, dash=(10, 8)))
    c.drawRRect(GLASS, S(NAVY, 6)); c.drawLine(JX - JHW + 8, 300, JX - JHW + 8, 350, S(WHITE, 6, 210)); c.drawRRect(RIM, F(PAPER2)); c.drawRRect(RIM, S(NAVY, 6))
    kl = lin(t, TLAB, TLAB + 0.35)
    if kl > 0:
        c.save(); c.clipRect(R(JX - 84, 594, JX - 84 + 168 * kl, 674)); c.drawRect(R(JX - 80, 598, JX + 80, 670), F(PAPER2)); c.drawRect(R(JX - 80, 598, JX + 80, 670), S(NAVY, 3.5))
        label(c, "PAID IN", JX, 624, 27, NAVY, 800); label(c, "TAX YEAR 2026", JX, 652, 14, NAVY, 700, a=0.75); c.restore()
    c.restore()
    vbracket(c, JX - JHW - 34, Y0F, YP, DGREEN, E("io", (t - TB1) / 0.9) if t >= TB1 else 0.0, 1)       # measurement one: everything paid in
    kln = E("out", (t - TLN) / 0.35) if t >= TLN else 0.0                          # measurement two: the tax, a line on the glass
    if kln > 0: x0, x1 = JX - JHW - 16, JX + JHW + 54; pulse = max(0.0, dmp(t - TLINE2, 3.0, 0.3)); c.drawLine(x0, YT, x0 + (x1 - x0) * kln, YT, S(CORAL, 7 + 9 * pulse)); plate(c, "THE TAX", JX + JHW + 110, YT, 24, CORAL, CREAM, pop(t, TLN + 0.3, 0.22) * (1 + 0.12 * dmp(t - TSTOP, 3.0, 0.3) + 0.3 * pulse), 0, pad=16)
    vbracket(c, JX + JHW + 34, YT - 6, YP, DGOLD, E("io", (t - TB3) / 0.35) if t >= TB3 else 0.0, -1)   # what sits above the line
    if TIF <= t < TREAL + 0.4: plate(c, "WHAT IF", JX, 196, 44, CREAM, NAVY, pop(t, TIF, 0.22) * (1 - E("in", (t - TREAL) / 0.3) if t >= TREAL else 1.0), -3)

def s_table(c, t):
    ground(c); table(c); form(c, t); where, bp, brot = brick_at(t); jar(c, t, where, bp, brot); drop = walt_drop(t)
    if where == "air": brick(c, bp[0], bp[1], 1.0, brot, w=BW_J, h=BH_J, ghost=GHOST(t))
    ks = 1 / (1 + drop / 260); bw = 300 * WS * 0.8; c.drawOval(R(WX - bw * 0.52 * ks, WY - 13 * ks, WX + bw * 0.52 * ks, WY + 13 * ks), F(NAVY, 40 * ks))
    walt(c, WX, WY - drop, WS, A.params(t, fat=0.80, bills=0, shadow=0.0))
    if t >= TLOOP0: stroke(c, LOOP, LOOPB, lin(t, TLOOP0, TLOOP1))
    zero = TZERO <= t < TR34B                                                     # the number that is said, large: what came back (what if: nothing)
    kpl = stamp(t, TR34B if t >= TR34B else T34, 0.2) * ((1 - lin(t, TNOTH, TNOTH + 0.25)) if t < TR34B else 1.0)   # v2: the chapter's one figure; what if: it goes (no large "$0")
    plate(c, f"≈ ${SOVER:,}", 440, 250, 84, NAVY, CREAM, kpl, -3)
    NOTE.draw(c, lin(t, TW0, TW1)); PEN.draw(c, t) if t < TW1 + 0.6 else None

# ================================================================== scene 5: PLATE II, Fig. 1
PL = Plate((70, 62, 1390, 928), rot=-0.7, title="The Anatomy of a Tax Refund", label="PLATE II")
BASE = 770.0; SCP = 400.0 / PAID; HA, HB, HO = PAID * SCP, TAX * SCP, OVER * SCP    # the columns, to scale: paid in, the tax, what sticks out
CA0, CA1, CB0, CB1, PX0, CW = 610.0, 780.0, 855.0, 1025.0, 1100.0, 170.0          # paid in · the tax · where the cut piece is pinned
LX, LY0, LDY = 132.0, 300.0, 66.0
LEG = [(1, "Withheld from paychecks", "W-2 box 2 · line 25a"), (2, "Credits that pay out", "lines 27a–32c · none here"), (3, "Total payments", "line 33"), (4, "The tax", "line 24c"),
       (5, "“The amount you overpaid”", "line 34"), (6, "Refunded to you", "line 35a"), (7, "Applied to next year's tax", "line 36 · none here")]
WBX, WBY, WBS, BSP, DEPTH = 1665, 905, 0.74, 1.15, 30.0                           # Walt beside the plate, the brick back in his top
TSHEET = CUT[4]; TFIG = CE("c12"); TBASE = WT("c12", "looks"); TPA = WT("c13", "paid") - 0.1; TTX = WT("c13", "tax") - 0.1
TCL = WT("c14", "sticks") - 0.25; TSEP = WT("c14", "out"); TPINP = TSEP + 0.55
TLEG = CS("c15") + 0.05; TTHING = WT("c16", "thing"); TARR = WT("c16", "it") - 0.05; TDIFF = WT("c16", "difference")
TGL = WT("c17", "look"); TPUSH = WT("c17", "pushed"); TUPB = WT("c17", "up")
def tk(n): return TLEG + 0.24 * (n - 1)                                           # when part n gets its number and its line
def dot(c, t, x, y, n): numdot(c, x, y, n, pop(t, tk(n), 0.2) * (1 + 0.45 * dmp(t - TPUSH, 3.2, 0.3) if n == 1 else 1.0))
def column(c, x0, x1, top, col, line, a=255):
    c.drawRect(R(x0 + 7, top + 9, x1 + 7, BASE + 9), F(NAVY, 40 * a / 255)); c.drawRect(R(x0, top, x1, BASE), F(col, a)); i = 1
    while BASE - i * 7.7 > top: yy = BASE - i * 7.7; c.drawLine(x0 + 4, yy, x1 - 4, yy, S(line, 1.6, 150 * a / 255)); i += 1
    c.drawRect(R(x0, top, x1, BASE), S(NAVY, 5, a))
REST = (1462.0, 452.0); TIP = Track(REST, "pt")
TIP.to(TBASE - 0.36, PL.to_screen(CA0 - 30, BASE - 14), 0.34, "io", 0.08).to(TBASE, PL.to_screen(PX0 + CW + 36, BASE - 14), 0.45, "io").to(TBASE + 0.55, REST, 0.4, "io", 0.08)   # he draws the bench line
TIP.to(TPA + 0.1, PL.to_screen(CA1 + 14, BASE - HA + 60), 0.45, "io", 0.08).to(TTX + 0.1, PL.to_screen(CB1 + 14, BASE - HB + 40), 0.4, "io", 0.08)
TIP.to(TCL - 0.42, PL.to_screen(CB0 + 4, BASE - HB - 12), 0.36, "io", 0.08).to(TCL, PL.to_screen(CA0 - 8, BASE - HB - 12), 0.3, "io")                                   # and the cut
TIP.to(TSEP - 0.1, PL.to_screen(PX0 + CW + 16, BASE - HB + 26), 0.5, "io", 0.08).to(CE("c14") + 0.25, REST, 0.45, "io", 0.08)
TIP.to(CS("c17") - 0.05, PL.to_screen(CA1 + 14, BASE - 176), 0.5, "io", 0.08)
def stick(t):
    tx, ty = TIP(t); tb = ((tx - WBX) / WBS, (ty - WBY) / WBS + LEG1); shd = (-127.0, -190.0); dx, dy = tb[0] - shd[0], tb[1] - shd[1]; n = math.hypot(dx, dy) + 1e-6; wr = (shd[0] + dx / n * 178, shd[1] + dy / n * 178)
    def fn(c, w_): c.drawLine(w_[0], w_[1], tb[0], tb[1], S(NAVY, 16)); c.drawLine(w_[0], w_[1], tb[0], tb[1], S("#8A6A3E", 8)); c.drawCircle(tb[0], tb[1], 10, F(CORAL)); c.drawCircle(tb[0], tb[1], 10, S(NAVY, 4))
    return wr, fn
FORMULA = "line 33 − line 24c = line 34"; FMX = (CA0 + PX0 + CW + 28) / 2
def s_plate(c, t):
    ground(c); PL.begin(c, t, TSHEET, "Fig. 1 — one tax return, two measurements · to scale, from Walt's example", TFIG)
    for n, nm, ref in LEG:                                                        # the key: every part and its line on the form
        y = LY0 + LDY * (n - 1); dot(c, t, LX, y, n); wipe(c, nm, LX + 34, y - 5, 28, LORA, 600, lin(t, tk(n) + 0.05, tk(n) + 0.35)); wipe(c, ref, LX + 34, y + 25, 20, ELITE, None, lin(t, tk(n) + 0.12, tk(n) + 0.42), a=0.75)
    kbl = E("io", (t - TBASE) / 0.45) if t >= TBASE else 0.0                      # the bench line everything stands on
    if kbl > 0: c.drawLine(CA0 - 36, BASE + 2, CA0 - 36 + (PX0 + CW + 40 - CA0 + 36) * kbl, BASE + 2, S(NAVY, 3.5))
    ka = E("out", (t - TPA) / 0.5) if t >= TPA else 0.0; kb = E("out", (t - TTX) / 0.45) if t >= TTX else 0.0; g = E("io", (t - TSEP) / 0.5) if t >= TSEP else 0.0
    topA, topB = BASE - HA, BASE - HB; bumpA = 10 * dmp(t - TUPB, 2.6, 0.3)
    if ka > 0:                                                                    # paid in: whole, then cut at the tax's height
        if g <= 0: column(c, CA0, CA1, BASE - HA * ka, GREEN, DGREEN)
        else:
            column(c, CA0, CA1, topB - bumpA, GREEN, DGREEN); c.drawRect(R(CA0 + 3, topA + 3, CA1 - 3, topB - 6), F(CORAL, 18 * g)); c.drawRect(R(CA0 + 3, topA + 3, CA1 - 3, topB - 6), S(DGOLD, 3.5, 210 * g, dash=(10, 8)))
        if TGL <= t < TGL + 0.5: yg = BASE - HB * E("io", (t - TGL) / 0.5); c.drawRect(R(CA0 + 3, max(topB + 3, yg - 12), CA1 - 3, min(BASE - 3, yg + 12)), F(WHITE, 170))   # a glint runs up what was paid in
        wipe(c, "PAID IN", (CA0 + CA1) / 2 - T("PAID IN", 28, NAVY, LORA, 600).width() / 2, BASE + 36, 28, LORA, 600, lin(t, TPA + 0.45, TPA + 0.8))
        if t >= TPA + 0.5 and g <= 0: k_ = pop(t, TPA + 0.5, 0.18); c.save(); c.translate(CA0 + 26, topA + 26); c.scale(k_, k_); pin(c, 0, 0); c.restore()
    if kb > 0:
        column(c, CB0, CB1, BASE - HB * kb, CORAL, "#8E3A2A"); wipe(c, "THE TAX", (CB0 + CB1) / 2 - T("THE TAX", 28, NAVY, LORA, 600).width() / 2, BASE + 36, 28, LORA, 600, lin(t, TTX + 0.4, TTX + 0.75))
        if t >= TTX + 0.45: k_ = pop(t, TTX + 0.45, 0.18); c.save(); c.translate(CB0 + 26, topB + 26); c.scale(k_, k_); pin(c, 0, 0); c.restore()
    kc = lin(t, TCL, TCL + 0.3)                                                   # the cut: the tax's height carried across
    if kc > 0: c.drawLine(CB0, topB, CB0 - (CB0 - CA0 + 12) * kc, topB, S(NAVY, 4, dash=(12, 8)))
    if g > 0:                                                                     # the piece that sticks out, pinned on its own: the refund
        px = CA0 + (PX0 - CA0) * g + CW / 2; py = (topA + topB) / 2 - 3 - 26 * math.sin(math.pi * g) + 5 * dmp(t - TTHING, 3.0, 0.3) * 3
        brick(c, px, py, 1.0, 3 * dmp(t - TTHING, 3.0, 0.3), w=CW, h=HO - 6, band=False); brick(c, px, py, 1.0, 3 * dmp(t - TTHING, 3.0, 0.3), w=CW, h=HO - 6, a=g)
        if t >= TPINP: k_ = pop(t, TPINP, 0.18); c.save(); c.translate(PX0 + 22, topA + 20); c.scale(k_, k_); pin(c, 0, 0); c.restore()
    # the numbers on the specimen (they arrive with their lines in the key)
    if t >= tk(1): dot(c, t, (CA0 + CA1) / 2, BASE - 84, 1)
    if t >= tk(2): k2 = lin(t, tk(2), tk(2) + 0.3); c.drawRect(R(CA0 + 3, topA - 30, CA1 - 3, topA - 8), S(NAVY, 3, 255 * k2, dash=(8, 7))); leader(c, [((CA0 + CA1) / 2, topA - 34), ((CA0 + CA1) / 2, topA - 50)], k2); dot(c, t, (CA0 + CA1) / 2, topA - 74, 2)
    if t >= tk(3): k3 = E("io", (t - tk(3)) / 0.35); x = CA0 - 30; c.drawLine(x, BASE, x, BASE - HA * k3, S(NAVY, 3)); c.drawLine(x, BASE, x + 12, BASE, S(NAVY, 3)); c.drawLine(x, topA, x + 12, topA, S(NAVY, 3, 255 * (k3 >= 1))); dot(c, t, x - 34, BASE - HA + 34, 3)
    if t >= tk(4): dot(c, t, (CB0 + CB1) / 2, BASE - 84, 4)
    if t >= tk(5): k5 = E("io", (t - tk(5)) / 0.35); x0, x1, yb = PX0 - 4, PX0 + CW + 32, topA - 30; c.drawLine(x0, yb, x0 + (x1 - x0) * k5, yb, S(NAVY, 3)); c.drawLine(x0, yb, x0, yb + 12, S(NAVY, 3)); c.drawLine(x1, yb, x1, yb + 12, S(NAVY, 3, 255 * (k5 >= 1))); dot(c, t, (x0 + x1) / 2, yb - 32, 5)
    if t >= tk(6): leader(c, [(PX0 + CW / 2, topB - 2), (PX0 + CW / 2, topB + 22)], lin(t, tk(6), tk(6) + 0.2)); dot(c, t, PX0 + CW / 2, topB + 46, 6)
    if t >= tk(7): k7 = lin(t, tk(7), tk(7) + 0.3); c.drawRect(R(PX0 + CW + 10, topA + 3, PX0 + CW + 30, topB - 9), S(NAVY, 3, 255 * k7, dash=(8, 7))); leader(c, [(PX0 + CW + 20, topB - 2), (PX0 + CW + 20, topB + 22)], k7); dot(c, t, PX0 + CW + 44, topB + 46, 7)
    ka_ = E("io", (t - TARR) / 0.4) if t >= TARR else 0.0                          # a difference: the distance between two heights
    if ka_ > 0:
        x = (CA1 + CB0) / 2; ym = (topA + topB) / 2; hh = (topB - topA) / 2 - 8; c.drawLine(x, ym - hh * ka_, x, ym + hh * ka_, S(CORAL, 6))
        for sgn in (-1, 1):
            if ka_ > 0.55: ye = ym + sgn * hh * ka_; c.drawLine(x, ye, x - 11, ye - sgn * 15, S(CORAL, 6)); c.drawLine(x, ye, x + 11, ye - sgn * 15, S(CORAL, 6))
    wipe(c, FORMULA, FMX - T(FORMULA, 28, NAVY, ELITE).width() / 2, BASE + 84, 28, ELITE, None, lin(t, TDIFF, TDIFF + 0.5))
    if t >= TPUSH: k_ = pop(t, TPUSH, 0.22); c.save(); c.translate((CA0 + CA1) / 2, BASE - 84); c.scale(k_, k_); c.drawCircle(0, 0, 33, S(CORAL, 6)); c.restore()   # next: what pushed the level up
    PL.end(c, "Sources: IRS Form 1040 (2026), lines 24c–36 · IRS Form W-2 (2026), box 2 — opened 9 Dec 2026")
    wr, fn = stick(t); P = A.params(t, fat=1.12, bills=0, armL=wr, held=(-1, fn), facing=-1)
    bx, by = WBX, WBY - WBS * (LEG1 + 380 * P["sq"] + BSP * (BRH / 2 - DEPTH)); brick(c, bx, by - WBS * P["bill_lift"], BSP * WBS); walt(c, WBX, WBY, WBS, P)

# ================================================================== Walt's acting (one Actor; a cut() at every scene change)
UP_L, UP_R = (-100.0, -385.0), (100.0, -385.0); REST_L, REST_R = (-196, -76), (196, -76)
A = Actor("happy", (0.5, -0.4), UP_L, UP_R)
A.cut(0.0, "happy", (0.5, -0.4), 0.3, 0.0, UP_L, UP_R)
A.kick("sq", LAND, 1.4).kick("tab", LAND, 5); A.look.to(LAND + 0.15, (0.95, -0.25), 0.14, "out"); A.face(LAND + 0.25, "think", 0.25)
A.arms(TTOSS - 0.3, (-120, -352), (82, -352), 0.25, "io", 0.0, 0.0); A.kick("sq", TTOSS - 0.18, 0.9)
A.arms(TTOSS, (-178, -300), (176, -350), 0.16, "out", 0.0, 0.0); A.face(TTOSS, "aha", 0.15); A.kick("sq", TTOSS + 0.02, -1.0); A.look.to(TTOSS, (0.8, -0.9), 0.12, "out"); A.look.to(TTOSS + 0.14, (0.98, -0.5), 0.5, "io")
A.arms(TTOSS + 0.32, REST_L, REST_R, 0.45); A.look.to(TIN + 0.02, (0.98, -0.05), 0.2, "io"); A.kick("sq", TLANDJ, 0.7).kick("tab", TLANDJ, 3); A.face(TLANDJ + 0.1, "happy", 0.25); A.look.to(TLAB, (0.98, 0.15), 0.14, "out")
# measurement one
A.cut(CUT[1], "happy", (0.98, 0.1), 0.45, 0.0)
A.look.to(TFORM, (0.9, -0.9), 0.14, "out"); A.look.to(TFORM + 0.12, (0.98, -0.45), 0.4, "io"); A.face(TFORM + 0.42, "surprised", 0.16); A.kick("sq", TFORM + 0.48, 0.7); A.face(TFORM + 1.0, "think", 0.3)
A.kick("tab", TBOX[0], 2.5).kick("tab", TBOX[1], 2.5); A.look.to(TBOX[0], (0.98, -0.3), 0.12, "out"); A.look.to(TBOX[1], (0.98, -0.5), 0.12, "out")
A.look.to(TB1 - 0.05, (0.95, 0.3), 0.14, "out"); A.look.to(TB1 + 0.1, (0.95, -0.45), 0.8, "io"); A.face(TB1 + 0.2, "neutral", 0.3, br=0.5)
A.look.to(T33 - 0.1, (0.98, -0.3), 0.14, "out"); A.kick("sq", T33, 0.7); A.face(T33 + 0.1, "aha", 0.22)
A.arms(TPT, R=(215, -196), dur=0.45, lead="R"); A.pdirR.to(TPT, -12.0, 0.01); A.gesture(TPT + 0.3, "pointR", 1.0); A.look.to(TPT, (0.95, 0.1), 0.14, "out"); A.face(TWH, "think", 0.3)
A.look.to(TRIP - 0.05, (0.95, 0.35), 0.12, "out"); A.look.to(TRIP + 0.1, (0.95, -0.4), RIPD - 0.2, "io")
# measurement two; what sits above the line comes back
A.cut(CUT[2], "neutral", (0.95, -0.2), 0.45, 0.0)
A.look.to(TLN - 0.1, (0.9, 0.0), 0.14, "out"); A.look.to(TLN, (0.98, -0.02), 0.35, "io"); A.face(TLN + 0.3, "surprised", 0.16); A.kick("sq", TLN + 0.32, 0.6); A.look.to(T24 - 0.1, (0.98, -0.5), 0.14, "out"); A.face(T24 + 0.1, "worried", 0.25); A.kick("sq", T24, 0.7)
A.look.to(TB3, (0.95, -0.3), 0.14, "out"); A.face(TB3 + 0.1, "neutral", 0.3, br=0.6); A.look.to(TUP, (0.95, -0.4), 0.12, "out"); A.look.to(TUP + 0.1, (0.9, -0.95), 0.45, "io"); A.face(TUP + 0.3, "aha", 0.22)
A.arms(TBACK + 0.1, R=HOLD, dur=0.42, lead="R"); A.look.to(TBACK + 0.1, (0.75, -0.55), 0.45, "io"); A.kick("sq", TCATCH, 1.1).kick("tab", TCATCH, 5); A.face(TCATCH + 0.04, "joy", 0.2)
A.arms(TCATCH + 0.36, R=(HOLD[0], HOLD[1] - 20), dur=0.2, lead="R"); A.arms(TCATCH + 0.6, R=HOLD, dur=0.22, lead="R"); A.kick("tab", TCATCH + 0.78, 3); A.look.to(TCATCH + 0.36, (0.9, -0.35), 0.14, "out")
A.face(T34 - 0.3, "happy", 0.25); A.look.to(T34 - 0.1, (0.98, -0.05), 0.14, "out"); A.kick("sq", T34, 0.8); A.arms(T34 + 0.2, L=(-205, -212), dur=0.45); A.gesture(T34 + 0.55, "thumbL", 1.0)
A.gesture(CS("c8") - 0.3, "thumbL", 0.0, 0.2); A.arms(CS("c8") - 0.15, L=REST_L, dur=0.45); A.face(TWORD, "think", 0.3); A.look.to(TWORD, (0.98, 0.0), 0.14, "out"); A.face(TOVER + 0.1, "surprised", 0.16, br=0.7); A.kick("sq", TOVER + 0.05, 0.6)
A.look.to(TP0 + 0.2, (0.98, 0.02), 0.14, "out"); A.face(TLOOP0 + 0.1, "think", 0.3); A.look.to(TW0 + 0.05, (0.98, 0.4), 0.16, "out")
A.look.to(TSHRUG, (0.0, 0.05), 0.14, "out"); A.turn.to(TSHRUG + 0.05, 0.0, 0.4); A.arms(TSHRUG, L=(-232, -150), dur=0.4); A.face(TSHRUG + 0.05, "worried", 0.25, br=0.8)
# what if
A.cut(CUT[3], "neutral", (0.95, -0.2), 0.45, 0.0, REST_L, HOLD)
A.look.to(TIF, (0.9, -0.75), 0.14, "out"); A.face(TIF + 0.15, "think", 0.3); A.look.to(TDRAIN, (0.95, 0.3), 0.14, "out"); A.face(TDRAIN + 0.2, "surprised", 0.18); A.kick("sq", TDRAIN + 0.4, 0.5)
A.look.to(TFILL0, (0.95, 0.4), 0.12, "out"); A.look.to(TFILL0 + 0.1, (0.95, 0.02), TSTOP - TFILL0 - 0.15, "io"); A.face(TFILL0 + 0.3, "neutral", 0.3, br=0.5); A.kick("sq", TSTOP, 0.7); A.face(TSTOP + 0.1, "think", 0.3); A.kick("sq", TLINE2 + 0.02, 0.6).kick("tab", TLINE2 + 0.02, 3)
A.look.to(TNOTH, (0.85, -0.3), 0.14, "out"); A.face(TNOTH + 0.12, "worried", 0.22); A.tremble.to(TNOTH + 0.2, 0.35, 0.3); A.brow.to(TNOTH, 0.8, 0.3); A.look.to(TZERO - 0.08, (0.98, -0.05), 0.14, "out"); A.kick("sq", TZERO, -0.9)
A.look.to(TREAL, (0.85, -0.3), 0.14, "out"); A.tremble.to(TSOLID, 0.0, 0.2); A.kick("sq", TSOLID + 0.05, 1.0).kick("tab", TSOLID + 0.05, 4); A.face(TSOLID + 0.06, "joy", 0.2); A.brow.to(TSOLID, 0.0, 0.3)
A.look.to(TR34B - 0.05, (0.98, -0.05), 0.14, "out"); A.face(TR34B + 0.3, "happy", 0.3)
# the plate
A.cut(CUT[4], "happy", (-0.75, -0.75), -0.5, 0.3, REST_L, (160, -62)); A.look.to(CUT[4] + 0.3, (-0.8, -0.1), 0.25, "io"); A.kick("sq", CUT[4] + 0.47, 0.9).kick("lift", CUT[4] + 0.47, 5); A.look.to(TBASE - 0.3, (-0.95, 0.45), 0.14, "out"); A.look.to(TBASE, (-0.6, 0.45), 0.45, "io"); A.brow.to(CUT[4] + 0.6, 0.0, 0.3)
A.look.to(TPA, (-0.9, -0.2), 0.14, "out"); A.face(TPA + 0.4, "aha", 0.22); A.look.to(TTX, (-0.85, 0.05), 0.14, "out"); A.face(TTX + 0.4, "neutral", 0.3, br=0.5)
A.look.to(TCL, (-0.9, -0.05), 0.14, "out"); A.face(TCL + 0.1, "think", 0.3); A.look.to(TSEP + 0.1, (-0.7, -0.15), 0.4, "io"); A.kick("sq", TPINP, 0.7); A.face(TPINP + 0.05, "joy", 0.2); A.face(TPINP + 0.9, "happy", 0.3)
A.look.to(TLEG, (-0.98, -0.55), 0.14, "out"); A.look.to(TLEG + 0.15, (-0.98, 0.25), 1.4, "io"); A.face(TLEG + 0.3, "neutral", 0.3, br=0.6); A.kick("tab", tk(4), 2.5).kick("tab", tk(7), 2.5)
A.look.to(CS("c16") - 0.1, (0.0, 0.03), 0.14, "out"); A.turn.to(CS("c16") - 0.05, 0.0, 0.4); A.kick("sq", TTHING, 0.6); A.turn.to(TARR - 0.15, -0.5, 0.4); A.look.to(TARR - 0.1, (-0.9, -0.1), 0.14, "out"); A.face(TDIFF + 0.1, "aha", 0.22); A.kick("sq", TDIFF, 0.8)
A.face(CS("c17"), "think", 0.3); A.look.to(CS("c17"), (-0.9, 0.2), 0.14, "out"); A.kick("sq", TPUSH, 0.7).kick("lift", TPUSH, 4); A.face(TPUSH + 0.1, "surprised", 0.16, br=0.6)
A.look.to(TUPB + 0.35, (0.0, 0.02), 0.14, "out"); A.turn.to(TUPB + 0.4, 0.0, 0.45); A.face(TUPB + 0.5, "think", 0.3)
A.blinks = [LAND + 0.5, TLANDJ + 0.6, CUT[1] + 1.65, TBOX[1] + 0.6, T33 + 0.8, TWH + 0.5, TRIP + RIPD + 0.3, CUT[2] + 0.5, T24 + 0.8, TUP + 0.75, TCATCH + 0.6, T34 + 1.0, TOVER + 0.6, TW1 + 0.25,
            CUT[3] + 0.7, TDRAIN + 0.9, TSTOP + 0.7, TZERO + 0.7, TSOLID + 0.7, CUT[4] + 0.9, TTX + 0.9, TPINP + 0.6, tk(7) + 0.6, TDIFF + 0.9, TPUSH + 0.8, TUPB + 1.0]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
SCENES = [s_table, s_table, s_table, s_table, s_plate]
ZOOM = [(1.12, 650, 560), (1.0, W / 2, 560), (1.06, 953, 470), (1.0, W / 2, 560), (1.0, W / 2, 560)]
CHIPS = [(CUT[1] + 0.3, CS("c3") - 0.1, "Walt's example: the US median paycheck (BLS, Q3 2026) · single · tax year 2026"),
         (TR33, CUT[2] - 0.05, "IRS Form W-2 (2026), box 2 · IRS Form 1040 (2026), line 33"),
         (TLN, CS("c6") - 0.1, "IRS Form 1040 (2026), line 24c"),
         (T34, CS("c8") - 0.1, f"IRS Form 1040 (2026), line 34 · Walt's example, exact: {FG.text('refund', 2)}"),
         (TWORD, CUT[3] - 0.05, "IRS Form 1040 (2026), line 34: “This is the amount you overpaid”"),
         (CS("c9"), CS("c11") - 0.1, "What if: line 33 equals line 24c · then line 34 is zero"),
         (TSHEET + 0.6, CS("c15") - 0.1, "Fig. 1, to scale, from Walt's example · the exact amounts: on the receipt at the end"),
         (CS("c15"), DUR - 0.4, "Sources: IRS Form 1040 (2026) · IRS Form W-2 (2026) · opened 9 Dec 2026")]
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    P_(0.03, "whoosh"); P_(LAND, "thud"); P_(TTOSS - 0.18, "step"); P_(TTOSS, "whoosh"); P_(TIN, "tick"); P_(TLANDJ, "thud"); P_(TLANDJ + 0.25, "tick"); P_(TLAB, "zip")
    P_(TFORM, "whoosh"); P_(TFORM + 0.48, "thud"); [P_(x) for x in TBOX]
    P_(TB1, "zip"); [P_(TB1 + 0.15 + 0.15 * i, "tick") for i in range(5)]; P_(TR33, "tick"); P_(T33, "thud"); P_(TPT, "whoosh"); P_(TWH, "tick"); [P_(TRIP + RIPD * i / 9, "tick") for i in range(9)]
    P_(TLN, "zip"); P_(TLN + 0.3); P_(TR24, "tick"); P_(T24, "thud"); P_(TB3, "zip"); P_(TB3 + 0.05); P_(TUP, "whoosh"); P_(TUP + 0.5, "tick"); P_(TBACK, "whoosh"); P_(TCATCH, "thud"); P_(TCATCH + 0.1, "step")
    P_(T34, "thud"); P_(T34 + 0.6, "sparkle"); P_(TWORD, "tick"); P_(TWORD + 0.2, "tick"); P_(TOVER, "zip"); P_(TOVER + 0.28)
    P_(TP0, "whoosh"); [P_(TLOOP0 + 0.02 + (TLOOP1 - TLOOP0) * i / 6, "tick") for i in range(6)]; [P_(TW0 + (TW1 - TW0) * i / 7, "tick") for i in range(7)]; P_(TSHRUG, "step")
    P_(TIF); P_(TDRAIN, "zip"); P_(TDRAIN + 0.4, "step"); [P_(TFILL0 + (TSTOP - TFILL0) * i / 10, "tick") for i in range(10)]; P_(TSTOP, "thud"); P_(TLINE2); P_(TNOTH, "whoosh"); P_(TNOTH + 0.3, "tick"); P_(TZERO, "thud")
    P_(TREAL, "whoosh"); P_(TSOLID); P_(TSOLID + 0.1, "step"); P_(TR34B, "thud"); P_(TR34B + 0.4, "sparkle")
    P_(TSHEET + 0.47, "thud"); P_(TBASE, "zip"); P_(TFIG, "tick"); P_(TPA, "zip"); P_(TPA + 0.5); P_(TPA + 0.1, "whoosh"); P_(TTX, "zip"); P_(TTX + 0.45); P_(TTX + 0.1, "whoosh")
    P_(TCL, "zip"); P_(TSEP, "whoosh"); P_(TSEP + 0.48, "step"); P_(TPINP); P_(CE("c14") + 0.25, "whoosh"); [P_(tk(n), "pop" if n % 2 else "tick") for n in range(1, 8)]; [P_(tk(n) + 0.12, "tick") for n in (2, 5)]
    P_(TTHING, "step"); P_(TARR, "zip"); P_(TDIFF, "thud"); P_(TDIFF + 0.25, "tick"); P_(CS("c17") - 0.05, "whoosh"); P_(TGL, "zip"); P_(TPUSH); P_(TUPB, "step"); P_(TUPB + 0.4, "tick")
    return E_

if __name__ == "__main__": film.cli(events)
