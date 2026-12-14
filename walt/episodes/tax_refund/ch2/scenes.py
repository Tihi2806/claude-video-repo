"""The Anatomy of a Tax Refund (Walt #2), chapter 2 "One checkbox". 16:9, 60 fps, voice D @ 1.0, long-form tempo, Walt v1.5.
Own plot: Walt yanks a stuck drawer open and finds what payroll actually reads: not the return, an old Form W-4 (2024) with the Step 2(c)
box checked for two jobs. Two job badges hang on the board; the second is stamped ENDED and falls away; the check stays (the owner pencils
"since WHEN?"); the years flip to 2026 and no new form arrives. Payroll lays the year's pay against a ruler: a tax-free part, then 10%, 12%,
22%; with the box empty the pay stops in 12%. The check cuts the ruler in half and the top of the pay lands in 22%, a step the return never
reaches. Then the Fridays: about $164 leaves Walt each week instead of about $94; the $94 drops under the line (the tax on these paychecks),
the $70 settles above it. Fifty-two times, Walt a little thinner each time: about $3,650 above the line, most of chapter 1's refund outline.
The slice left empty came in one day, in December (chapter 3).
v2 (11 Dec 2026, "fewer numbers"): the voice says two figures, about $70 (twice) and 52 Fridays. The ruler's steps are bars as tall as their
rates, with no percentages; the Friday packet is two parts by size and only the part that is too much carries a figure; the gold column
against the refund's outline is "most of the refund". Chips name the source without the arithmetic.
Figures: episodes/tax_refund/figures.py and sources.json (opened 9-10 Dec 2026): Form W-4 Step 2(c) (2024 and 2026), IRS FAQs on the Form
W-4 ("cut in half"), Pub. 15 (2026) section 9, Pub. 15-T (2026) Worksheet 1A and the annual tables; IR-2025-103 (10% / 12% / 22%).
usage: walt build tax_refund/ch2 · walt sheet tax_refund/ch2 T ... · walt check tax_refund/ch2"""
import math, random
import skia
from waltkit.scene import *
from waltkit.marks import T, L, pin, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I
from waltkit.props.pencil import Note, Pencil, stroke, loop
from waltkit.props.plate import wipe
from episodes.tax_refund.figures import F as FG   # FG: the figures (F is the fill paint of waltkit.draw)
from episodes.tax_refund.props import walt
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS
def said(name): return FG.fig[name].said[0][1]                                    # the round figure of figures.py (asserted there)
S164, S94, S70, S3650 = said("wh_cb"), said("wh_std"), said("extra_wk"), said("extra_yr")
assert (S164, S94, S70, S3650) == (164, 94, 70, 3650) and S164 - S94 == S70
NW = int(FG["weeks"]); assert NW == 52
DGOLD, PALE, DUST, WOOD, WOODD, WOODL, CORK = "#B98A26", "#EDDDA9", "#8F877A", "#B88A55", "#8A6236", "#D9B486", "#C9A06A"

CUT = [0.0, CS("c4") - 0.4, CS("c7") - 0.4, CS("c10") - 0.4, CS("c14") - 0.4, DUR]   # the drawer · two jobs, one box · the ruler · cut in half · Fridays
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
def flight(a, b, u, arc): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - arc * 4 * u * (1 - u))
def s2b(x, y, wx, wy, ws): return ((x - wx) / ws, (y - wy) / ws + LEG1)          # screen -> Walt's body units

# ================================================================== scenes 1-2: the drawer (one set; the camera changes)
CX0, CX1, CTOP, CBOT = 640.0, 940.0, 470.0, 852.0                                 # a chest of drawers seen from the side; its fronts face Walt
DRS = [(490.0, 592.0), (604.0, 718.0), (730.0, 842.0)]; DOUT = 170.0; DX = CX0 - DOUT / 2
WXA, WXB, WY, WS1 = 460.0, 290.0, 885, 0.9; assert WXA - WXB == DOUT                   # Walt before and after the yank (his hand stays on the knob)
TYANK = 0.3; TOUTD = TYANK + 0.42
def dout(t): return DOUT * E("out", (t - TYANK) / 0.42) if t >= TYANK else 0.0
def wx1(t): return WXA - dout(t)
def hop(t): return 24 * math.sin(math.pi * clamp((t - TYANK) / 0.42)) if TYANK <= t < TOUTD else 0.0
KNOB = (CX0 - 24, 541.0); HBODY = s2b(KNOB[0], KNOB[1], WXA, WY, WS1)
SX0, SY0, SX1, SY1 = 1050.0, 140.0, 1830.0, 702.0; SCX, SCY, SROT = (SX0 + SX1) / 2, (SY0 + SY1) / 2, 0.8   # the W-4, where it lands
CBX, CBY = SX1 - 76, SY0 + 427                                                    # its Step 2(c) box
CLINE = "(c) If there are only two jobs total,"; UX0 = SX0 + 44 + T("(c) If there are only ", 26, NAVY, LORA, 600).width() - 8; UX1 = UX0 + T("two jobs", 26, NAVY, LORA, 600).width() - 8
# beats
TPEEK = WT("c1", "tax") - 0.2; TSINK = WT("c1", "return") + 0.4
TW4R = WT("c2", "form") - 0.15; TW4F = WT("c2", "the"); TW4L = TW4F + 0.5
TMARK = WT("c3", "box"); TCHK = WT("c3", "checked"); TTWO = WT("c3", "two")
TJ1 = WT("c4", "then"); TJ2 = WT("c4", "two"); TEND = WT("c5", "ended"); TFALL = TEND + 0.45; TSTAY = WT("c5", "stayed")
TP0 = CE("c5") + 0.12; TLOOP0, TLOOP1 = TP0 + 0.3, TP0 + 0.75; TW0, TW1 = TP0 + 0.85, TP0 + 1.4; TSHRUG = TW1 + 0.1
TY1 = WT("c6", "stays"); TY2 = WT("c6", "force"); TNEW = WT("c6", "new") - 0.05; TNOUT = WT("c6", "it")
def s2s(x, y): r = math.radians(SROT); dx, dy = x - SCX, y - SCY; return (SCX + dx * math.cos(r) - dy * math.sin(r), SCY + dx * math.sin(r) + dy * math.cos(r))
_cb = s2s(CBX, CBY); LOOP, LOOPB = loop(_cb[0], _cb[1], 50, 44, random.Random(23), rot=-3)
NOTE = Note("since WHEN?", (1330, 792), -4.0, 100); PEN = Pencil(TP0).trace(LOOP, TLOOP0, TLOOP1).write(NOTE, TW0, TW1)
_r = random.Random(7); SPECK = [(_r.uniform(SX0 + 20, SX1 - 20), _r.uniform(SY0 + 20, SY1 - 20), _r.uniform(1.6, 3.8)) for _ in range(150)]
FALL = [(_r.uniform(-300, 300), _r.uniform(-200, 200), _r.uniform(-60, 60), _r.uniform(2, 4.5)) for _ in range(26)]
PUFF = [(_r.uniform(-1, 1), _r.uniform(-1, 0.4), _r.uniform(14, 30)) for _ in range(16)]

def dust_level(t):
    if t < TW4F: return 1.0
    if t < CS("c6"): return 1.0 - E("io", (t - TW4F) / 0.5)
    return 0.55 * lin(t, CS("c6"), CE("c6") + 0.4)
def step_tag(c, n, title, y, a=1.0):
    c.drawRRect(RR(SX0 + 30, y - 19, SX0 + 124, y + 19, 6), F(NAVY, 255 * a)); L(c, f"Step {n}", SX0 + 77, y, 21, CREAM, MONT, 800, a=a)
    L(c, title, SX0 + 142, y, 26, NAVY, LORA, 700, "l", a=a)
def faint(c, x0, x1, y): c.drawLine(x0, y, x1, y, S(NAVY, 2.5, 90, dash=(4, 8)))
def check_mark(c, x, y, k=1.0, a=1.0):
    p = skia.Path(); p.moveTo(x - 17, y + 1); p.lineTo(x - 5, y + 15); p.lineTo(x + 20, y - 18); c.save(); c.translate(x, y); c.scale(k, k); c.translate(-x, -y)
    c.drawPath(p, S(NAVY, 9, 255 * a)); c.restore()
def w4(c, t, a=1.0):
    """the old form, drawn where it lands (the caller moves it)"""
    c.drawRect(R(SX0 + 10, SY0 + 14, SX1 + 10, SY1 + 14), F(NAVY, 34 * a)); c.drawRect(R(SX0, SY0, SX1, SY1), F(PAPER2, 255 * a)); c.drawRect(R(SX0, SY0, SX1, SY1), S(NAVY, 5, 255 * a))
    L(c, "Form W-4", SX0 + 40, SY0 + 56, 46, NAVY, LORA, 700, "l", a=a); L(c, "2024", SX1 - 40, SY0 + 58, 40, NAVY, ELITE, None, "r", a=a)
    L(c, "Employee's Withholding Certificate", SX0 + 40, SY0 + 100, 22, NAVY, LORA_I, 500, "l", a=0.7 * a); c.drawLine(SX0 + 30, SY0 + 124, SX1 - 30, SY0 + 124, S(NAVY, 3, 255 * a))
    step_tag(c, 1, "Personal information", SY0 + 162, a); faint(c, SX0 + 142, SX1 - 60, SY0 + 200); faint(c, SX0 + 142, SX1 - 200, SY0 + 226)
    c.drawLine(SX0 + 30, SY0 + 250, SX1 - 30, SY0 + 250, S(NAVY, 2.5, 160 * a)); step_tag(c, 2, "Multiple jobs or spouse works", SY0 + 290, a)
    if t >= TMARK: km = E("out", (t - TMARK) / 0.35); c.drawRect(R(SX0 + 28, SY0 + 384, SX0 + 28 + (SX1 - 30 - SX0 - 28) * km, SY0 + 468), F(GOLD, 110 * a))
    for lab, y in (("(a)", SY0 + 332), ("(b)", SY0 + 366)): L(c, lab, SX0 + 44, y, 24, NAVY, LORA, 600, "l", a=0.45 * a); faint(c, SX0 + 96, SX1 - 140, y + 6)
    L(c, CLINE, SX0 + 44, SY0 + 410, 26, NAVY, LORA, 600, "l", a=a); L(c, "you may check this box.", SX0 + 88, SY0 + 444, 26, NAVY, LORA, 600, "l", a=a)
    if t >= TTWO: ku = E("out", (t - TTWO) / 0.3); c.drawLine(UX0, SY0 + 428, UX0 + (UX1 - UX0) * ku, SY0 + 428, S(CORAL, 6, 255 * a))
    c.drawLine(SX0 + 30, SY0 + 484, SX1 - 30, SY0 + 484, S(NAVY, 2.5, 160 * a)); step_tag(c, 3, "Claim dependents", SY0 + 524, 0.45 * a)
    kb = 1 + 0.35 * dmp(t - TCHK, 3.0, 0.3) + 0.3 * dmp(t - TSTAY, 3.0, 0.3)
    c.save(); c.translate(CBX, CBY); c.scale(kb, kb); c.drawRect(R(-25, -25, 25, 25), F(WHITE, 255 * a)); c.drawRect(R(-25, -25, 25, 25), S(NAVY, 4, 255 * a)); c.restore()
    if t >= TSTAY: g = max(0.0, dmp(t - TSTAY, 1.2, 0.25)); c.drawCircle(CBX, CBY, 44, S(GOLD, 8, 200 * g))
    check_mark(c, CBX, CBY, kb, a); dl = dust_level(t)
    if dl > 0:
        for x, y, r in SPECK: c.drawCircle(x, y, r, F(DUST, 150 * dl * a))
def sheet_pose(t):
    """(cx, cy, scale, rotation) of the W-4: in the drawer, rising, flying, landed"""
    sm = 0.2
    if t < TW4F: u = E("out", (t - TW4R) / 0.35); return (DX, 620 - 220 * u, sm, -4 * u)
    if t < TW4L: u = E("io", (t - TW4F) / 0.5); p = flight((DX, 400), (SCX, SCY), u, 40); return (p[0], p[1], sm + (1 - sm) * u, -4 + (4 + SROT) * u)
    return (SCX, SCY, 1.0 + 0.025 * dmp(t - TW4L, 3.0, 0.3), SROT)
def draw_sheet(c, t):
    cx, cy, s, rot = sheet_pose(t); c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(s, s); c.translate(-SCX, -SCY); w4(c, t); c.restore()
def card1040(c, t):
    if not TPEEK <= t < TSINK + 0.35: return
    y = 610 - 190 * E("out", (t - TPEEK) / 0.3) + 190 * E("in", (t - TSINK) / 0.3) if t >= TSINK else 610 - 190 * E("out", (t - TPEEK) / 0.3)
    c.save(); c.translate(DX + 8, y); c.rotate(-3); box(c, RR(-62, -84, 62, 84, 4), PAPER2, 4); L(c, "Form", 0, -56, 18, NAVY, LORA, 600); L(c, "1040", 0, -26, 38, NAVY, LORA, 700)
    for i in range(4): c.drawLine(-44, 8 + 18 * i, 44, 8 + 18 * i, S(NAVY, 2.5, 110))
    c.restore()
def chest(c, t, front=True):
    d = dout(t)
    c.drawRect(R(CX0 + 8, CTOP + 10, CX1 + 8, CBOT + 4), F(NAVY, 30)); c.drawRect(R(CX0, CTOP, CX1, CBOT), F(WOOD)); c.drawRect(R(CX0, CTOP, CX1, CBOT), S(NAVY, 6))
    for x in (CX0 + 90, CX0 + 190): c.drawLine(x, CTOP + 30, x, CBOT - 30, S(WOODD, 2, 90))
    box(c, RR(CX0 - 18, CTOP - 22, CX1 + 18, CTOP + 2, 5), WOODD, 6)
    for x0, x1 in ((CX0 + 14, CX0 + 44), (CX1 - 44, CX1 - 14)): c.drawRect(R(x0, CBOT, x1, GY + 2), F(NAVY))
    if d > 0:                                                                     # the top drawer, pulled out: its side, the papers' edges
        y0, y1 = DRS[0]; c.drawRect(R(CX0 - d, y0 + 10, CX0, y1 - 4), F(WOODL)); c.drawRect(R(CX0 - d, y0 + 10, CX0, y1 - 4), S(NAVY, 4))
        for i in range(3): c.drawRect(R(CX0 - d + 10 + 4 * i, y0 + 1 + 3 * i, CX0 - 2, y0 + 4 + 3 * i), F(PAPER2)); c.drawLine(CX0 - d + 10 + 4 * i, y0 + 1 + 3 * i, CX0 - 2, y0 + 1 + 3 * i, S(NAVY, 1.5, 150))
    for i, (y0, y1) in enumerate(DRS):                                            # the fronts and their knobs
        dx = d if i == 0 else 0.0; c.drawRect(R(CX0 - 14 - dx, y0, CX0 + 4 - dx, y1), F(WOODD)); c.drawRect(R(CX0 - 14 - dx, y0, CX0 + 4 - dx, y1), S(NAVY, 5))
        ym = (y0 + y1) / 2; c.drawLine(CX0 - 14 - dx, ym, CX0 - 24 - dx, ym, S(NAVY, 5)); c.drawCircle(CX0 - 26 - dx, ym, 10, F(GOLD)); c.drawCircle(CX0 - 26 - dx, ym, 10, S(NAVY, 4))
def puff(c, t):
    u = (t - TOUTD) / 0.9
    if not 0 <= u < 1: return
    for dx, dy, r in PUFF: c.drawCircle(CX0 - DOUT - 10 + dx * 110 * E("out", u), 520 + dy * 90 * E("out", u), r * (0.6 + 0.8 * u), F(DUST, 120 * (1 - u)))
def dust_fall(c, t):
    u = (t - TW4F) / 1.1
    if not 0 <= u < 1: return
    cx, cy, s, _ = sheet_pose(min(t, TW4L))
    for dx, dy, vx, r in FALL: c.drawCircle(cx + dx * s + vx * u, cy + dy * s + 380 * u * u, r, F(DUST, 170 * (1 - u)))
# the board with the two badges, the year on the wall, the new form that never comes
BOARD = R(612, 168, 968, 404); PINS = [(700.0, 196.0), (880.0, 196.0)]
def badge(c, t, i):
    t0 = TJ1 if i == 0 else TJ2
    if t < t0: return
    px, py = PINS[i]; k = pop(t, t0, 0.25); rot = 12 * dmp(t - t0, 1.6, 0.16); dy = 0.0
    if i == 1 and t >= TFALL: u = (t - TFALL) / 0.6; dy = 760 * E("in", u); rot += 80 * E("in", u)
    if dy > 700: return
    c.save(); c.translate(px, py + dy); c.rotate(rot); c.scale(k, k)
    c.drawLine(0, 0, 0, 30, S(NAVY, 4)); box(c, RR(-62, 30, 62, 186, 10), WHITE, 5); c.save(); c.clipRRect(RR(-62, 30, 62, 186, 10), True); c.drawRect(R(-62, 30, 62, 76), F(TEAL)); c.restore()
    c.drawRRect(RR(-62, 30, 62, 186, 10), S(NAVY, 5)); L(c, f"JOB {i + 1}", 0, 53, 28, CREAM, MONT, 900)
    for j in range(9): c.drawLine(-40 + 10 * j, 150, -40 + 10 * j, 172, S(NAVY, 3 if j % 3 else 5))
    c.drawLine(-42, 104, 42, 104, S(NAVY, 3, 120)); c.drawLine(-42, 124, 20, 124, S(NAVY, 3, 120))
    if i == 1 and t >= TEND:
        ks = stamp(t, TEND, 0.16, 1.7); c.save(); c.translate(0, 112); c.rotate(-14); c.scale(ks, ks); c.drawRect(R(-58, -20, 58, 20), F(WHITE, 200)); c.drawRect(R(-58, -20, 58, 20), S(CORAL, 5))
        L(c, "ENDED", 0, 1, 26, CORAL, MONT, 900); c.restore()
    c.restore()
def board(c, t):
    c.drawRect(R(BOARD.left() + 8, BOARD.top() + 10, BOARD.right() + 8, BOARD.bottom() + 10), F(NAVY, 30)); c.drawRect(BOARD, F(CORK)); c.drawRect(BOARD, S(WOODD, 12)); c.drawRect(BOARD, S(NAVY, 4))
    _q = random.Random(3)
    for _ in range(40): c.drawCircle(_q.uniform(625, 955), _q.uniform(182, 392), _q.uniform(1.5, 3), F("#A9824E", 150))
    for px, py in PINS: pin(c, px, py)
def year_card(c, t):
    x0, y0, x1, y1 = 140.0, 150.0, 340.0, 336.0; c.drawCircle((x0 + x1) / 2, y0 - 16, 6, F(NAVY)); c.drawLine((x0 + x1) / 2, y0 - 16, x0 + 30, y0, S(NAVY, 3)); c.drawLine((x0 + x1) / 2, y0 - 16, x1 - 30, y0, S(NAVY, 3))
    c.drawRect(R(x0 + 8, y0 + 10, x1 + 8, y1 + 10), F(NAVY, 30)); box(c, RR(x0, y0, x1, y1, 8), WHITE, 6); c.save(); c.clipRRect(RR(x0, y0, x1, y1, 8), True); c.drawRect(R(x0, y0, x1, y0 + 44), F(CORAL)); c.restore()
    c.drawRRect(RR(x0, y0, x1, y1, 8), S(NAVY, 6)); L(c, "TAX YEAR", (x0 + x1) / 2, y0 + 23, 20, CREAM, MONT, 800)
    yrs = [(-9.0, "2024"), (TY1, "2025"), (TY2, "2026")]; cur = [y for t0, y in yrs if t >= t0 + 0.3][-1]; nxt = [(t0, y) for t0, y in yrs if t0 <= t < t0 + 0.3]
    my = (y0 + 44 + y1) / 2
    if nxt:                                                                       # the old page flips up over the next one
        t0, y = nxt[0]; L(c, y, (x0 + x1) / 2, my, 62, NAVY, ELITE); u = E("in", (t - t0) / 0.3); prev = [yy for tt, yy in yrs if tt < t0][-1]
        c.save(); c.translate(0, y0 + 44); c.scale(1, 1 - u); c.translate(0, -(y0 + 44)); c.drawRect(R(x0 + 3, y0 + 44, x1 - 3, y1 - 3), F(WHITE)); L(c, prev, (x0 + x1) / 2, my, 62, NAVY, ELITE); c.restore()
        c.drawLine(x0 + 3, y0 + 44 + (y1 - y0 - 47) * (1 - u), x1 - 3, y0 + 44 + (y1 - y0 - 47) * (1 - u), S(NAVY, 3, 160))
    else: L(c, cur, (x0 + x1) / 2, my, 62, NAVY, ELITE)
def ghost_form(c, t):
    if not TNEW <= t < TNOUT + 0.45: return
    dx = 420 + 520 * (1 - E("out", (t - TNEW) / 0.4)) if t < TNOUT else 420 + 520 * E("in", (t - TNOUT) / 0.4)   # a new form peeks in from the right, and goes
    c.save(); c.translate(dx, -12); c.rotate(-2.0); c.drawRect(R(SX0 + 8, SY0 + 12, SX1 + 8, SY1 + 12), F(NAVY, 24)); c.drawRect(R(SX0, SY0, SX1, SY1), F(PAPER2, 200)); c.drawRect(R(SX0, SY0, SX1, SY1), S(NAVY, 4, 200, dash=(16, 11)))
    L(c, "Form W-4", SX0 + 40, SY0 + 56, 46, NAVY, LORA, 700, "l", a=0.5); L(c, "2026", SX0 + 300, SY0 + 58, 40, NAVY, ELITE, None, "l", a=0.5); L(c, "?", SX0 + 210, SY0 + 320, 170, NAVY, LORA, 700, a=0.35); c.restore()

def s_drawer(c, t):
    ground(c); year_card(c, t); board(c, t); badge(c, t, 1); chest(c, t)
    if t < TW4F: card1040(c, t)
    if TW4R <= t < TW4F: draw_sheet(c, t)                                         # still in the drawer: behind its side
    if t < TW4F and dout(t) > 0:                                                  # the drawer's side again, over what rises in it
        y0, y1 = DRS[0]; d = dout(t); c.drawRect(R(CX0 - d, y0 + 10, CX0, y1 - 4), F(WOODL)); c.drawRect(R(CX0 - d, y0 + 10, CX0, y1 - 4), S(NAVY, 4))
        c.drawRect(R(CX0 - 14 - d, y0, CX0 + 4 - d, y1), F(WOODD)); c.drawRect(R(CX0 - 14 - d, y0, CX0 + 4 - d, y1), S(NAVY, 5))
        ym = (y0 + y1) / 2; c.drawLine(CX0 - 14 - d, ym, CX0 - 24 - d, ym, S(NAVY, 5)); c.drawCircle(CX0 - 26 - d, ym, 10, F(GOLD)); c.drawCircle(CX0 - 26 - d, ym, 10, S(NAVY, 4))
    badge(c, t, 0)
    if t >= TW4F: draw_sheet(c, t)
    ghost_form(c, t); puff(c, t); dust_fall(c, t)
    walt(c, wx1(t), WY, WS1, A.params(t, fat=1.0, bills=3, lift=hop(t)))
    if t >= TLOOP0: stroke(c, LOOP, LOOPB, lin(t, TLOOP0, TLOOP1))
    NOTE.draw(c, lin(t, TW0, TW1)); PEN.draw(c, t) if TP0 <= t < TW1 + 0.6 else None

# ================================================================== scenes 3-4: the ruler
X0, PXD = 170.0, 0.02                                                             # $1 of wages a year = 0.02 px
YP0, YP1, YR0, YR1, YG0, YG1 = 264.0, 354.0, 414.0, 504.0, 640.0, 720.0           # v2: both rulers 20 px taller, so the steps' heights can be told apart           # the pay · payroll's ruler · the return's ruler
XPE = X0 + FG["box1"] * PXD                                                       # where the year's pay ends
STD = [0.0, FG["std_ded"], FG["std_ded"] + FG["b10"], FG["std_ded"] + FG["b12_top"], FG["std_ded"] + FG["b22_top"]]   # wages: tax-free | 10% | 12% | 22% | more
assert STD[3] == FG["w1g"] + FG["std_b"] and STD[3] / 2 == FG["cb_a"] and STD[4] / 2 == FG["cb_b"]
assert X0 + STD[2] * PXD < XPE < X0 + STD[3] * PXD and X0 + STD[3] * PXD / 2 < XPE < X0 + STD[4] * PXD / 2   # 12% on the whole ruler, 22% on the half one
ZC = [PAPER2, PALE, GOLD, CORAL, "#5A6078"]; ZL = ["TAX-FREE", "", "", "", ""]
HK = [1.0, FG["r10"] / FG["r24"], FG["r12"] / FG["r24"], FG["r22"] / FG["r24"], 1.0]   # v2: a step's bar is as tall as its rate (the tax-free part is blank paper)
assert HK[1] < HK[2] < HK[3] < HK[4]
WX2, WS2 = 1730.0, 0.66                                                           # v2: a little smaller, so his bills stay under the taller ruler
TFIG = WT("c7", "figure"); TPAY = WT("c7", "payroll"); TRUL = WT("c7", "ruler") - 0.12
TZ = [WT("c8", "tax-free"), WT("c8", "steps"), WT("c8", "each"), WT("c8", "more")]
TPAYG = WT("c9", "this"); TEMPTY = WT("c9", "box"); TSTOP = WT("c9", "stops"); T12B = WT("c9", "low")
TCHECK = WT("c10", "checked"); TSQ = WT("c10", "cuts"); THALF = WT("c10", "half")
THTF = WT("c11", "tax-free"); THEV = WT("c11", "every")
TTOP = WT("c12", "top"); TLAND = WT("c12", "lands"); T22B = WT("c12", "higher")
TREAL = WT("c13", "real"); TNEVER = WT("c13", "never")
def kfold(t): return 1.0 if t < TSQ else 1.0 - 0.5 * E("out", (t - TSQ) / 0.5) + 0.02 * dmp(t - TSQ - 0.5, 3.0, 0.3)
def zx(i, k): return X0 + STD[i] * PXD * k
def fills(t): f = [E("out", (t - x) / 0.3) if t >= x else 0.0 for x in TZ]; return f + [f[3]]
def ruler(c, t, y0, y1, k, fl, xe=W + 60, a=1.0, dash=False, bump=None):
    xs = [zx(i, k) for i in range(5)] + [xe]
    c.drawRect(R(X0 + 8, y0 + 10, xe + 8, y1 + 10), F(NAVY, 34 * a)); c.drawRect(R(X0, y0, xe, y1), F(WOODL, 255 * a))
    for i in range(5):
        x0_, x1_ = min(xs[i], xe), min(xs[i + 1], xe)
        if fl[i] > 0 and x1_ > x0_:
            yt = y1 - (y1 - y0 - 22) * HK[i]; xf = x0_ + (x1_ - x0_) * fl[i]; c.drawRect(R(x0_, yt, xf, y1), F(ZC[i], 235 * a))
            if i > 0:
                pb = max(0.0, dmp(t - bump[i], 3.0, 0.3)) if bump and bump[i] is not None and t >= bump[i] else 0.0
                c.drawLine(x0_, yt, xf, yt, S(NAVY, 3.5 + 7 * pb, 255 * a))
    n = 0
    while True:
        x = X0 + n * 2000 * PXD * k
        if x > xe: break
        big = n % 5 == 0; c.drawLine(x, y0, x, y0 + (17 if big else 9), S(NAVY, 2.5 if big else 1.6, 210 * a)); n += 1
    for i in range(1, 5):
        if xs[i] < xe and max(fl[i - 1], fl[i]) > 0: c.drawLine(xs[i], y0 + 18, xs[i], y1, S(NAVY, 3.5, 255 * a))
    c.drawRect(R(X0, y0, xe, y1), S(NAVY, 5, 255 * a, dash=(14, 9) if dash else None))
    for i in range(4):
        if fl[i] > 0.4 and ZL[i]:
            cx = (xs[i] + min(xs[i + 1], xe - 6, 1630.0)) / 2; sc = 1 + (0.3 * dmp(t - bump[i], 3.0, 0.3) if bump and bump[i] is not None else 0.0)
            L(c, ZL[i], cx, (y0 + 22 + y1) / 2 + 1, 24 if i == 0 else 27, NAVY if i != 3 else CREAM, MONT, 800, a=a * lin(fl[i], 0.4, 0.8), sc=sc)
def paybar(c, t):
    if t < TPAY: return
    xo = -(XPE + 60) * (1 - E("out", (t - TPAY) / 0.55)); x0, x1 = X0 + xo, XPE + xo
    c.drawRect(R(x0 + 8, YP0 + 10, x1 + 8, YP1 + 10), F(NAVY, 40)); c.drawRect(R(x0, YP0, x1, YP1), F(GREEN))
    for i in range(1, NW): x = x0 + (x1 - x0) * i / NW; c.drawLine(x, YP0 + 5, x, YP1 - 5, S(DGREEN, 1.8, 150))
    k12 = lin(t, T12B, T12B + 0.35) * (1 - lin(t, TSQ, TSQ + 0.3))                # with the box empty: the top of the pay sits in 12%
    if k12 > 0: c.drawRect(R(zx(2, 1.0), YP0 + 3, XPE, YP1 - 3), F(GOLD, 120 * k12))
    if t >= TLAND:                                                                # cut in half: the top of the pay sits in 22%
        kc = E("out", (t - TLAND) / 0.45); xa = zx(3, 0.5); xb = xa + (XPE - xa) * kc; c.drawRect(R(xa, YP0 + 3, xb, YP1 - 3), F(CORAL, 150)); c.save(); c.clipRect(R(xa, YP0 + 3, xb, YP1 - 3))
        for j in range(-6, 40): c.drawLine(xa + 22 * j, YP1, xa + 22 * j + 60, YP0, S(CORAL, 4, 200))
        c.restore()
    if TPAYG <= t < TPAYG + 0.6: xg = X0 + (XPE - X0) * E("io", (t - TPAYG) / 0.6); c.drawRect(R(max(X0, xg - 22), YP0 + 3, min(XPE, xg + 22), YP1 - 3), F(WHITE, 170))
    c.drawRect(R(x0, YP0, x1, YP1), S(NAVY, 5))
    wipe(c, "THE PAY · ONE YEAR", X0, YP0 - 30, 28, LORA, 700, lin(t, TPAY + 0.45, TPAY + 0.85))
def marker(c, t):
    if t < TSTOP: return
    yb = YR1 + 16 + (YG1 + 16 - YR1 - 16) * (E("io", (t - TREAL - 0.25) / 0.35) if t >= TREAL + 0.25 else 0.0); k = E("out", (t - TSTOP) / 0.35); y0 = YP0 - 14
    w = 4 + 5 * max(0.0, dmp(t - TTOP, 3.0, 0.3)); c.drawLine(XPE, y0, XPE, y0 + (yb - y0) * k, S(NAVY, w, dash=(12, 8)))
def checkbox(c, t):
    if t < TEMPTY: return
    k = pop(t, TEMPTY, 0.22); c.save(); c.translate(X0 + 20, 574); c.scale(k, k); c.drawRect(R(-20, -20, 20, 20), F(WHITE)); c.drawRect(R(-20, -20, 20, 20), S(NAVY, 4)); c.restore()
    L(c, "THE BOX", X0 + 56, 574, 24, NAVY, MONT, 800, "l", a=lin(t, TEMPTY + 0.1, TEMPTY + 0.35))
    if t >= TCHECK: check_mark(c, X0 + 20, 574, 0.85 * stamp(t, TCHECK, 0.16, 1.8))
    if t >= THALF: plate(c, "× ½", X0 + 330, 574, 40, NAVY, CREAM, stamp(t, THALF, 0.18, 1.7), -3, pad=14)
def halves(c, t):
    if t < THTF or t > TTOP: return
    a = 1 - lin(t, TTOP - 0.35, TTOP)
    for i, t0 in enumerate([THTF, THEV, THEV + 0.13, THEV + 0.26]):
        if t >= t0: cx = (zx(i, 0.5) + zx(i + 1, 0.5)) / 2; plate(c, "½", cx, 384, 30, NAVY, CREAM, pop(t, t0, 0.22) * (1 + 0.15 * max(0.0, dmp(t - t0 - 0.2, 3.0, 0.3))), 0, pad=9, a=a)
def s_ruler(c, t):
    ground(c); k = kfold(t); fl = fills(t)
    if t >= TREAL:                                                                # the return: the same steps on the whole ruler; the pay never reaches 22%
        dy = 220 * (1 - E("out", (t - TREAL) / 0.45)); c.save(); c.translate(0, dy); ruler(c, t, YG0, YG1, 1.0, [1] * 5, xe=1585.0, a=0.6, dash=True)
        wipe(c, "THE RETURN", X0, YG1 + 34, 26, LORA, 700, lin(t, TREAL + 0.3, TREAL + 0.6)); c.restore()
        if t >= TNEVER:
            kn = E("out", (t - TNEVER) / 0.35); xa, xb, y = XPE + 6, zx(3, 1.0) - 6, YG0 - 18; c.drawLine(xa, y, xa + (xb - xa) * kn, y, S(CORAL, 6))
            c.drawLine(xa, y - 10, xa, y + 10, S(CORAL, 6)); c.drawLine(xb, y - 10, xb, y + 10, S(CORAL, 6, 255 * (kn >= 1)))
    if t >= TRUL:
        dy = 300 * (1 - E("out", (t - TRUL) / 0.45)) - 6 * dmp(t - TRUL - 0.45, 3.0, 0.3); c.save(); c.translate(0, dy)
        ruler(c, t, YR0, YR1, k, fl, bump=[None, None, T12B, T22B, None]); wipe(c, "PAYROLL'S RULER", X0, YR1 + 32, 22, ELITE, None, lin(t, TRUL + 0.4, TRUL + 0.75), a=0.8); c.restore()
    paybar(c, t); marker(c, t); checkbox(c, t); halves(c, t)
    walt(c, WX2, WY, WS2, A.params(t, fat=1.0, bills=3))

# ================================================================== scene 5: the Fridays
WX3, WS3 = 430.0, 0.92
JX, JHW = 1230.0, 140.0; YB = 846.0; SCJ = 300.0 / FG["refund"]                   # the jar of chapter 1, close: $1 = SCJ px
YT = YB - FG["tax"] * SCJ; HREF = FG["refund"] * SCJ; HCB = FG["extra_yr"] * SCJ; DROPH = FG["extra_wk"] * SCJ   # the line; the refund; the checkbox's share; one Friday
assert abs(HREF - 300) < 1e-9 and abs(NW * DROPH - HCB) < 0.01 and YT - HREF > 140
GLASS = RR(JX - JHW - 8, 118, JX + JHW + 8, 858, 26); INNER = RR(JX - JHW - 3, 122, JX + JHW + 3, 852, 21); RIM = RR(JX - JHW - 16, 104, JX + JHW + 16, 126, 10)
TOPW = (WX3, 432.0); PKA = (WX3, 296.0); MOUTH = (JX, 150.0); HOV = (JX, YT - 70)
TPK = WT("c14", "friday"); T70A = WT("c14", "seventy") - 0.05; TMORE = WT("c14", "more"); TNEEDS = WT("c14", "needs")
TFLY = CE("c14") + 0.15; TINJ = TFLY + 0.6; THOV = TINJ + 0.35; TSPLIT = max(WT("c15", "covers"), THOV + 0.1); TTAXB = max(WT("c15", "tax"), TSPLIT + 0.3)
T70 = WT("c16", "seventy"); TGOLD = WT("c16", "goes"); TG1 = TGOLD + 0.3
TM0 = WT("c17", "fifty-two"); TMD = 2.6; FLY2, FALL2 = 0.45, 0.25
TW = {1: TPK}; TW.update({i: TM0 + TMD * ((i - 2) / (NW - 2)) ** 0.6 for i in range(2, NW + 1)})   # when each Friday's money leaves Walt
TLAND_ = {1: TG1}; TLAND_.update({i: TW[i] + FLY2 + FALL2 for i in range(2, NW + 1)})
TBR = CS("c18") - 0.15; TMOST = WT("c18", "most"); TGLINT = TMOST; TREF = WT("c18", "refund"); TREST = WT("c19", "rest"); TDEC = WT("c19", "december")
def left_walt(t): return sum(1 for i in range(1, NW + 1) if t >= TW[i])
def layers(t): return sum(1 for i in range(1, NW + 1) if t >= TLAND_[i])
def fat3(t): return 1.0 - 0.17 * left_walt(t) / NW
def packet(c, cx, cy, w, h, split=0.0, gone=0.0, gold=True, green=True):
    """a Friday's money: about $164, the bottom part about $94 (green), the top about $70 (gold)"""
    hg = h * S94 / S164; ho = h - hg; lw = 4 if h > 30 else 2
    if gold: c.drawRect(R(cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + ho), F(GOLD)); c.drawRect(R(cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + ho), S(NAVY, lw))
    if green and gone < 1:
        y0 = cy - h / 2 + ho + split; c.drawRect(R(cx - w / 2, y0, cx + w / 2, y0 + hg), F(GREEN, 255 * (1 - gone))); c.drawRect(R(cx - w / 2, y0, cx + w / 2, y0 + hg), S(NAVY, lw, 255 * (1 - gone)))
    if h > 30 and gold and green and split == 0: c.drawRect(R(cx - 16, cy - h / 2 - 4, cx + 16, cy + h / 2 + 4), F(PAPER2)); c.drawRect(R(cx - 16, cy - h / 2 - 4, cx + 16, cy + h / 2 + 4), S(NAVY, 3.5))
def friday1(c, t):
    """the first Friday's packet: out of Walt, into the jar; the $94 goes under the line, the $70 settles on it (and flattens to scale)"""
    if t < TPK or t >= TG1: return
    W0, H0 = 120.0, 66.0; W1, H1 = 200.0, 84.0; hg = H1 * S94 / S164; ho = H1 - hg
    if t < TFLY: u = E("out", (t - TPK) / 0.35); s = 0.4 + 0.6 * u; p = (PKA[0], TOPW[1] + (PKA[1] - TOPW[1]) * u + 4 * math.sin((t - TPK) * 3.1) * (t > TPK + 0.35)); packet(c, p[0], p[1], W0 * s, H0 * s); return
    if t < TINJ: u = E("io", (t - TFLY) / 0.6); p = flight(PKA, MOUTH, u, 20); packet(c, p[0], p[1], W0 + (W1 - W0) * u, H0 + (H1 - H0) * u); return
    if t < THOV: u = E("out", (t - TINJ) / 0.35); packet(c, JX, MOUTH[1] + (HOV[1] - MOUTH[1]) * u, W1, H1); return
    if t < TSPLIT: packet(c, JX, HOV[1] + 3 * math.sin((t - THOV) * 4), W1, H1); return
    top = HOV[1] - H1 / 2; sp = 64 * E("io", (t - TSPLIT) / 0.45); gone = lin(t, TSPLIT + 0.25, TSPLIT + 0.55)
    if gone < 1: y0 = top + ho + sp; c.drawRect(R(JX - W1 / 2, y0, JX + W1 / 2, y0 + hg), F(GREEN, 255 * (1 - gone))); c.drawRect(R(JX - W1 / 2, y0, JX + W1 / 2, y0 + hg), S(NAVY, 4, 255 * (1 - gone)))
    if t < TGOLD: y1, h, w = top + ho, ho, W1
    else: u = E("in", (t - TGOLD) / 0.3); y1, h, w = top + ho + (YT - top - ho) * u, ho + (DROPH - ho) * u, W1 + (2 * JHW + 6 - W1) * u
    c.drawRect(R(JX - w / 2, y1 - h, JX + w / 2, y1), F(GOLD)); c.drawRect(R(JX - w / 2, y1 - h, JX + w / 2, y1), S(NAVY, 4 if h > 12 else 2.5))
def bill(c, x, y, rot, s=1.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); c.drawRect(R(-30, -14, 30, 14), F(GOLD)); c.drawRect(R(-30, -14, 30, 14), S(NAVY, 3.5)); c.drawCircle(0, 0, 6, S(DGOLD, 2.5)); c.restore()
def stream(c, t):
    for i in range(2, NW + 1):
        u = (t - TW[i]) / FLY2
        if 0 <= u < 1: p = flight(TOPW, MOUTH, E("io", u), 90); bill(c, p[0], p[1], 200 * u + 17 * i, 0.7 + 0.3 * u)
        elif 1 <= u < 1 + FALL2 / FLY2:
            v = (t - TW[i] - FLY2) / FALL2; yt = YT - (i - 1) * DROPH - DROPH / 2; bill(c, JX, MOUTH[1] + (yt - MOUTH[1]) * E("in", v), 12 * i, 1.0 - 0.5 * v)
def jar(c, t):
    c.drawOval(R(JX - JHW - 30, 850, JX + JHW + 30, 866), F(NAVY, 34)); c.drawRRect(GLASS, F(WHITE, 120)); c.save(); c.clipRRect(INNER, True)
    c.drawRect(R(JX - JHW - 4, YT, JX + JHW + 4, YB + 12), F(GREEN)); y = YT + 7.7                 # the tax, to the line
    while y < YB: c.drawLine(JX - JHW - 2, y, JX + JHW + 2, y, S(DGREEN, 1.6, 140)); y += 7.7
    kt = max(0.0, dmp(t - TSPLIT - 0.25, 2.6, 0.3)) + max(0.0, dmp(t - TTAXB, 3.0, 0.3)); c.drawRect(R(JX - JHW - 4, YT, JX + JHW + 4, YT + 40), F(WHITE, 90 * kt))
    n = layers(t)
    if n > 0:                                                                     # what went above the line, a Friday at a time
        top = YT - n * DROPH; c.drawRect(R(JX - JHW - 4, top, JX + JHW + 4, YT), F(GOLD))
        for j in range(1, n): c.drawLine(JX - JHW - 2, YT - j * DROPH, JX + JHW + 2, YT - j * DROPH, S(DGOLD, 1.4, 170))
        c.drawLine(JX - JHW - 4, top, JX + JHW + 4, top, S(NAVY, 3))
        if TGLINT <= t < TGLINT + 0.6: yg = YT - n * DROPH * E("io", (t - TGLINT) / 0.6); c.drawRect(R(JX - JHW - 4, yg - 8, JX + JHW + 4, yg + 8), F(WHITE, 170))
    c.restore()
    pulse = 0.5 + 0.5 * math.sin((t - TREF) * 9) if TREF <= t < TREF + 2.4 else 0.0; ko = 1 + 0.6 * max(0.0, dmp(t - TMOST, 2.0, 0.3))   # the refund's outline (chapter 1)
    c.drawRect(R(JX - JHW + 3, YT - HREF, JX + JHW - 3, YT - 3), S(DGOLD, 3.5 * ko, 200, dash=(10, 8)))
    if pulse > 0: c.drawRect(R(JX - JHW + 3, YT - HREF, JX + JHW - 3, YT - HCB), F(GOLD, 60 + 120 * pulse))
    c.drawLine(JX - JHW - 16, YT, JX + JHW + 54, YT, S(CORAL, 7)); plate(c, "THE TAX", JX + JHW + 112, YT, 24, CORAL, CREAM, 1 + 0.15 * max(0.0, dmp(t - TTAXB, 3.0, 0.3)), 0, pad=16)
    c.drawRRect(GLASS, S(NAVY, 6)); c.drawLine(JX - JHW + 10, 170, JX - JHW + 10, 240, S(WHITE, 6, 210)); c.drawRRect(RIM, F(PAPER2)); c.drawRRect(RIM, S(NAVY, 6))
def strip(c, t):
    x0, y0, bw, bh, g = 150.0, 112.0, 24.0, 20.0, 6.0; L(c, "FRIDAYS · 2026", x0, y0 - 18, 20, NAVY, ELITE, None, "l", a=0.8)
    for i in range(NW):
        r_, q = divmod(i, 26); x = x0 + q * (bw + g); y = y0 + r_ * (bh + g); on = t >= TW[i + 1]; k = 1 + 0.4 * max(0.0, dmp(t - TW[i + 1], 3.0, 0.3)) if on else 1.0
        c.save(); c.translate(x + bw / 2, y + bh / 2); c.scale(k, k); c.drawRect(R(-bw / 2, -bh / 2, bw / 2, bh / 2), F(GOLD if on else WHITE)); c.drawRect(R(-bw / 2, -bh / 2, bw / 2, bh / 2), S(NAVY, 2.5)); c.restore()
def page(c, t):
    """a tear-off calendar page by the empty slice: '?' until it turns to DEC"""
    if t < TREST: return
    x, y, k = 1765.0, 222.0, pop(t, TREST, 0.25); fl = abs(1 - 2 * E("io", (t - TDEC) / 0.3)) if TDEC <= t < TDEC + 0.3 else 1.0; dec = t >= TDEC + 0.15
    kl = lin(t, TREST + 0.15, TREST + 0.45); xs, ys = x - 86, y + 10; xe_, ye_ = JX + JHW + 8, YT - HREF + 8
    c.drawLine(xs, ys, xs + (xe_ - xs) * kl, ys + (ye_ - ys) * kl, S(NAVY, 3, 200, dash=(9, 7)))
    c.save(); c.translate(x, y); c.scale(k * fl, k); c.rotate(3); c.drawRect(R(-78, -88, 86, 104), F(NAVY, 34)); box(c, RR(-84, -96, 84, 96, 8), WHITE, 5)
    c.save(); c.clipRRect(RR(-84, -96, 84, 96, 8), True); c.drawRect(R(-84, -96, 84, -46), F(CORAL)); c.restore(); c.drawRRect(RR(-84, -96, 84, 96, 8), S(NAVY, 5))
    L(c, "DEC" if dec else "?", 0, -70, 34, CREAM, MONT, 900)
    if dec:
        for r_ in range(4):
            for q in range(6): c.drawRect(R(-66 + q * 22, -32 + r_ * 30, -66 + q * 22 + 16, -32 + r_ * 30 + 20), F(GRID))
        c.drawRect(R(-66 + 3 * 22, -32 + 2 * 30, -66 + 3 * 22 + 16, -32 + 2 * 30 + 20), F(GOLD)); c.drawCircle(-66 + 3 * 22 + 8, -32 + 2 * 30 + 10, 20, S(NAVY, 3.5))
    else: L(c, "?", 0, 18, 96, NAVY, LORA, 700, a=0.6)
    c.restore()
def s_fridays(c, t):
    ground(c); strip(c, t); jar(c, t); friday1(c, t)
    if T70A <= t < TFLY + 0.3:                                                    # v2: the chapter's one amount, on the part that is too much (the packet's gold top)
        a = 1 - lin(t, TFLY, TFLY + 0.3); bob = 4 * math.sin((t - TPK) * 3.1) if t > TPK + 0.35 else 0.0; gy = PKA[1] - 33 + bob; ho = 66 - 66 * S94 / S164
        pm = max(0.0, dmp(t - TMORE, 3.0, 0.3)); c.drawRect(R(WX3 - 62, gy - 2, WX3 + 62, gy + ho + 2), S(CORAL, 4 + 7 * pm, 255 * a * lin(t, T70A, T70A + 0.15)))
        kl = lin(t, T70A, T70A + 0.2); c.drawLine(WX3 + 66, gy + ho / 2, WX3 + 66 + 60 * kl, gy + ho / 2 - 16 * kl, S(CORAL, 5, 255 * a))
        plate(c, f"≈ ${S70}", WX3 + 232, gy - 18 - bob, 56, GOLD, NAVY, stamp(t, T70A + 0.1, 0.18, 1.7), -3, a=a)
    xl = JX - JHW - 118
    if T70 <= t < TM0 + 0.3: a = 1 - lin(t, TM0, TM0 + 0.3); plate(c, f"≈ ${S70}", xl, YT - 94 + (64 * E("io", (t - TGOLD) / 0.35) if t >= TGOLD else 0.0), 30, GOLD, NAVY, pop(t, T70, 0.22), 0, pad=11, a=a)
    stream(c, t)
    if TM0 - 0.1 <= t < TBR + 0.6:                                                # the count
        n = left_walt(t); a = 1 - lin(t, TBR + 0.3, TBR + 0.6); plate(c, f"FRIDAY {n}", WX3, 236, 40, NAVY, CREAM, pop(t, TM0 - 0.1, 0.22) * (1 + 0.08 * max(0.0, dmp(t - TW[n], 4.0, 0.3))), -2, pad=14, a=a)
    if t >= TBR:                                                                  # about $3,650: most of the outline
        kb = E("io", (t - TBR) / 0.4); x = JX - JHW - 36; c.drawLine(x, YT, x, YT - HCB * kb, S(DGOLD, 6)); c.drawLine(x, YT, x + 16, YT, S(DGOLD, 6))
        if kb >= 1: c.drawLine(x, YT - HCB, x + 16, YT - HCB, S(DGOLD, 6))
    if t >= TREF: plate(c, "THE REFUND", JX + JHW + 156, YT - HREF / 2, 24, DGOLD, CREAM, pop(t, TREF, 0.22) * (1 + 0.12 * max(0.0, dmp(t - TREF - 0.22, 3.0, 0.3))), 0, pad=16)   # v2: no amount; the outline gets its name
    page(c, t)
    walt(c, WX3, WY, WS3, A.params(t, fat=fat3(t), bills=3))

# ================================================================== Walt's acting (one Actor; a cut() at every scene change)
REST_L, REST_R = (-196, -76), (196, -76)
A = Actor("think", (0.6, 0.1), REST_L, HBODY)
A.face(TYANK - 0.25, "worried", 0.2, br=0.6); A.kick("sq", TYANK - 0.2, 0.9); A.face(TYANK, "surprised", 0.12); A.look.to(TYANK, (0.7, -0.4), 0.12, "out")
A.kick("sq", TOUTD, 1.3).kick("tab", TOUTD, 5); A.arms(TOUTD + 0.3, R=REST_R, dur=0.45); A.face(TOUTD + 0.35, "think", 0.3)
A.look.to(TOUTD + 0.2, (0.9, 0.2), 0.2, "io"); A.look.to(TPEEK, (0.9, -0.3), 0.14, "out"); A.face(TPEEK + 0.15, "aha", 0.2); A.look.to(TSINK, (0.9, 0.25), 0.3, "io"); A.face(TSINK + 0.1, "neutral", 0.3, br=0.4)
A.look.to(TW4R, (0.9, -0.2), 0.14, "out"); A.face(TW4R + 0.15, "surprised", 0.16); A.kick("sq", TW4R + 0.2, 0.6); A.look.to(TW4F + 0.05, (0.98, -0.45), 0.45, "io"); A.face(TW4L, "think", 0.3); A.kick("sq", TW4L, 0.5)
A.look.to(TMARK, (0.98, -0.12), 0.14, "out"); A.face(TCHK, "surprised", 0.16, br=0.7); A.kick("sq", TCHK, 0.7).kick("tab", TCHK, 3)
A.arms(TTWO - 0.15, R=(215, -196), dur=0.45, lead="R"); A.pdirR.to(TTWO - 0.15, -10.0, 0.01); A.gesture(TTWO + 0.15, "pointR", 1.0); A.face(TTWO + 0.1, "aha", 0.22)
# two jobs, one box
A.cut(CUT[1], "neutral", (0.75, -0.75), 0.25, 0.0, REST_L, REST_R)
A.look.to(TJ1, (0.6, -0.85), 0.14, "out"); A.look.to(TJ2, (0.82, -0.8), 0.14, "out"); A.face(TJ2 + 0.1, "happy", 0.25); A.kick("sq", TJ2 + 0.05, 0.6)
A.face(TEND + 0.02, "surprised", 0.16); A.kick("sq", TEND, 0.7); A.look.to(TFALL + 0.05, (0.85, 0.7), 0.5, "io"); A.face(TFALL + 0.3, "worried", 0.25)
A.look.to(TSTAY - 0.05, (0.98, -0.2), 0.14, "out"); A.face(TSTAY + 0.1, "think", 0.3); A.kick("sq", TSTAY, 0.5)
A.look.to(TLOOP0 + 0.05, (0.98, -0.15), 0.14, "out"); A.look.to(TW0, (0.98, 0.35), 0.16, "out")
A.look.to(TSHRUG, (0.0, 0.05), 0.14, "out"); A.turn.to(TSHRUG + 0.05, 0.0, 0.4); A.arms(TSHRUG, L=(-232, -150), dur=0.4); A.face(TSHRUG + 0.05, "worried", 0.25, br=0.8)
A.arms(CS("c6") - 0.3, L=REST_L, dur=0.45); A.turn.to(CS("c6") - 0.2, -0.3, 0.45); A.look.to(TY1 - 0.1, (-0.6, -0.9), 0.14, "out"); A.face(TY1, "worried", 0.25); A.kick("sq", TY1 + 0.05, 0.5).kick("sq", TY2 + 0.05, 0.6)
A.turn.to(TNEW - 0.1, 0.25, 0.4); A.look.to(TNEW, (0.98, -0.35), 0.14, "out"); A.face(TNEW + 0.1, "happy", 0.25); A.look.to(TNOUT + 0.1, (0.98, -0.1), 0.35, "io"); A.face(TNOUT + 0.15, "worried", 0.25, br=0.7); A.kick("sq", TNOUT + 0.2, -0.6)
# the ruler
A.cut(CUT[2], "neutral", (-0.7, -0.5), -0.4, 0.0, REST_L, REST_R)
A.face(TFIG, "think", 0.3); A.look.to(TFIG + 0.2, (-0.9, -0.3), 0.3, "io"); A.look.to(TPAY + 0.1, (-0.95, -0.85), 0.14, "out"); A.look.to(TPAY + 0.25, (-0.6, -0.85), 0.5, "io")
A.look.to(TRUL + 0.1, (-0.8, -0.6), 0.14, "out"); A.face(TRUL + 0.3, "aha", 0.22); A.kick("sq", TRUL + 0.45, 0.5)
A.look.to(TZ[0], (-0.98, -0.55), 0.14, "out"); A.face(TZ[0] + 0.2, "neutral", 0.3, br=0.5); A.arms(TZ[0] + 0.7, L=(-222, -214), dur=0.45); A.gesture(TZ[0] + 1.0, "pointL", 1.0); A.kick("sq", TZ[0] + 0.75, 0.5)
A.gesture(CE("c8") + 0.1, "pointL", 0.0, 0.25); A.arms(CE("c8") + 0.2, L=REST_L, dur=0.45); A.look.to(TZ[1], (-0.9, -0.55), 0.14, "out"); A.look.to(TZ[2], (-0.75, -0.55), 0.14, "out"); A.look.to(TZ[3], (-0.35, -0.6), 0.14, "out")
A.look.to(TEMPTY, (-0.98, -0.15), 0.14, "out"); A.face(TEMPTY + 0.1, "think", 0.3); A.look.to(TPAYG, (-0.95, -0.85), 0.14, "out"); A.look.to(TPAYG + 0.15, (-0.6, -0.85), 0.5, "io"); A.kick("sq", TPAYG + 0.1, 0.6); A.face(TPAYG + 0.1, "neutral", 0.3, br=0.6); A.look.to(TSTOP, (-0.6, -0.75), 0.14, "out"); A.look.to(T12B, (-0.55, -0.6), 0.14, "out"); A.face(T12B + 0.1, "happy", 0.3); A.kick("sq", T12B, 0.5)
A.cut(CUT[3], "happy", (-0.85, -0.3), -0.4, 0.0, REST_L, REST_R)
A.look.to(TCHECK - 0.05, (-0.98, -0.1), 0.14, "out"); A.face(TCHECK + 0.05, "surprised", 0.16, br=0.6); A.kick("sq", TCHECK, 0.6)
A.look.to(TSQ, (-0.9, -0.6), 0.14, "out"); A.look.to(TSQ + 0.1, (-0.6, -0.6), 0.45, "io"); A.kick("sq", TSQ + 0.1, 1.1).kick("tab", TSQ + 0.1, 4); A.face(TSQ + 0.15, "surprised", 0.16, br=0.9)
A.look.to(THALF, (-0.98, -0.1), 0.14, "out"); A.face(THALF + 0.1, "worried", 0.25, br=0.5)
A.arms(CS("c11") - 0.25, L=(-205, -318), R=(205, -318), dur=0.42); A.kick("sq", CS("c11") - 0.05, -0.7); A.arms(THEV - 0.1, L=REST_L, R=REST_R, dur=0.45)
A.look.to(THTF, (-0.98, -0.6), 0.14, "out"); A.face(THTF + 0.1, "think", 0.3); A.look.to(THEV, (-0.85, -0.6), 0.14, "out"); A.look.to(THEV + 0.3, (-0.55, -0.6), 0.3, "io")
A.look.to(TTOP, (-0.6, -0.8), 0.14, "out"); A.face(TLAND + 0.1, "worried", 0.25, br=0.8); A.kick("sq", T22B, 0.8); A.tremble.to(T22B + 0.1, 0.3, 0.3)
A.look.to(TREAL, (-0.6, 0.15), 0.14, "out"); A.tremble.to(TREAL, 0.0, 0.3); A.face(TREAL + 0.1, "think", 0.3); A.look.to(TNEVER, (-0.5, 0.0), 0.14, "out"); A.face(TNEVER + 0.15, "worried", 0.25, br=0.6); A.kick("sq", TNEVER + 0.1, 0.5)
# the Fridays
A.cut(CUT[4], "neutral", (0.6, -0.3), 0.3, 0.0, REST_L, REST_R)
A.look.to(TPK - 0.1, (0.05, -0.95), 0.14, "out"); A.face(TPK + 0.02, "surprised", 0.16); A.kick("sq", TPK, -0.9).kick("lift", TPK, 5); A.face(TPK + 0.6, "worried", 0.25)
A.look.to(T70A - 0.05, (0.45, -0.95), 0.14, "out"); A.kick("sq", T70A + 0.15, 0.7); A.brow.to(T70A + 0.3, 0.8, 0.3); A.arms(TMORE - 0.25, L=(-205, -318), R=(205, -318), dur=0.42); A.kick("sq", TMORE + 0.05, -0.7)
A.arms(TNEEDS + 0.2, L=REST_L, R=REST_R, dur=0.45); A.brow.to(TNEEDS + 0.3, 0.0, 0.3); A.face(TNEEDS + 0.2, "think", 0.3)
A.look.to(TFLY + 0.05, (0.6, -0.95), 0.14, "out"); A.look.to(TFLY + 0.2, (0.98, -0.6), 0.5, "io"); A.look.to(THOV, (0.98, -0.1), 0.3, "io")
A.face(TSPLIT + 0.1, "neutral", 0.3, br=0.4); A.look.to(TSPLIT + 0.1, (0.98, 0.05), 0.3, "io"); A.face(TTAXB + 0.1, "aha", 0.22); A.arms(TTAXB + 0.45, R=(215, -196), dur=0.45, lead="R"); A.pdirR.to(TTAXB + 0.45, -14.0, 0.01); A.gesture(TTAXB + 0.75, "pointR", 1.0)
A.gesture(TG1 + 0.1, "pointR", 0.0, 0.25); A.arms(TG1 + 0.2, R=REST_R, dur=0.45)        # v2: he points at the part that is left (was a still second)
A.look.to(T70, (0.98, -0.05), 0.14, "out"); A.face(T70 + 0.1, "think", 0.3); A.kick("sq", TG1, 0.5)
A.look.to(TM0 - 0.1, (0.05, -0.95), 0.14, "out"); A.face(TM0, "worried", 0.25, br=0.6); A.look.to(TM0 + 0.5, (0.95, -0.5), 0.5, "io"); A.tremble.to(TM0 + 0.6, 0.3, 0.4); A.kick("sq", TM0, -0.6)
A.tremble.to(TW[NW] + 0.2, 0.0, 0.3); A.look.to(TBR - 0.1, (0.9, -0.3), 0.14, "out"); A.face(TBR + 0.2, "worried", 0.25, br=0.6)
A.look.to(TGLINT, (0.95, -0.25), 0.14, "out"); A.look.to(TGLINT + 0.1, (0.95, -0.6), 0.5, "io")
A.face(TREF + 0.02, "surprised", 0.16); A.kick("sq", TREF, 0.9).kick("tab", TREF, 4); A.face(TREF + 0.7, "think", 0.3)
A.look.to(TREST, (0.98, -0.85), 0.14, "out"); A.face(TREST + 0.2, "surprised", 0.16, br=0.5); A.face(TDEC + 0.1, "aha", 0.22); A.kick("sq", TDEC + 0.05, 0.6)
A.look.to(TDEC + 0.65, (0.0, 0.05), 0.14, "out"); A.turn.to(TDEC + 0.7, 0.0, 0.45); A.face(TDEC + 0.8, "think", 0.3)
A.blinks = [TOUTD + 0.6, TSINK + 0.5, TW4L + 0.6, TCHK + 0.7, CUT[1] + 0.3, TJ2 + 0.7, TFALL + 0.8, TSTAY + 0.6, TW1 + 0.3, TY2 + 0.5, TNOUT + 0.32,
            CUT[2] + 0.4, TRUL + 0.8, TZ[3] + 0.6, TEMPTY + 0.7, T12B + 0.6, CUT[3] + 0.3, TSQ + 0.9, THEV + 0.8, T22B + 0.9, TNEVER + 0.6,
            CUT[4] + 0.4, TPK + 1.0, TNEEDS + 0.5, THOV + 0.4, TTAXB + 0.5, TG1 + 0.4, TW[NW] + 0.4, TBR + 0.55, TREF + 0.9, TDEC + 0.5]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
SCENES = [s_drawer, s_drawer, s_ruler, s_ruler, s_fridays]
ZOOM = [(1.04, 760, 600), (1.0, W / 2, 560), (1.0, W / 2, 560), (1.03, 1400, 460), (1.0, W / 2, 560)]
CHIPS = [(CS("c2"), CUT[1] - 0.05, "IRS Form W-4, Step 2(c): “If there are only two jobs total, you may check this box.”"),
         (CS("c4"), CS("c6") - 0.1, "Walt's example: the second job ended · the W-4 at the job that stayed was never replaced"),
         (CS("c6"), CUT[2] - 0.05, "IRS Pub. 15 (2026), section 9: a W-4 stays in effect until the employee gives a new one"),
         (CS("c7") + 0.3, CS("c8") - 0.1, "IRS Pub. 15-T (2026): how payroll figures the tax to withhold"),
         (CS("c8"), CS("c9") - 0.1, "Tax year 2026, single: the standard deduction, then the tax brackets · IRS IR-2025-103 · steps to scale"),
         (CS("c9"), CUT[3] - 0.05, "IRS Pub. 15-T (2026), the standard table · Walt's example"),
         (CS("c10"), CS("c12") - 0.1, "IRS FAQs on Form W-4: “The standard deduction and tax brackets will be cut in half”"),
         (CS("c12"), CS("c13") - 0.1, "IRS Pub. 15-T (2026), the Step 2 checkbox table · Walt's example"),
         (CS("c13"), CUT[4] - 0.05, "On the return, this year's pay ends on the lower step · IRS IR-2025-103"),
         (CS("c14") + 0.3, CS("c15") - 0.1, f"IRS Pub. 15-T (2026), Worksheet 1A · Walt's example, exact: {FG.text('extra_wk', 2)} a week"),
         (CS("c15"), CS("c16") - 0.1, "Walt's example: with the box empty, payroll would take the year's tax and no more"),
         (CS("c16"), CS("c17") - 0.1, "Above the line: IRS Form 1040 (2026), line 34"),
         (CS("c17"), CS("c18") - 0.1, "Walt's example: paid every Friday of 2026"),
         (CS("c18"), DUR - 0.4, "Sources: IRS Form W-4 · IRS FAQs on Form W-4 · IRS Pub. 15 and 15-T (2026) · opened 10–11 Dec 2026")]
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    P_(0.03, "whoosh"); P_(TYANK - 0.2, "step"); P_(TYANK, "zip"); P_(TOUTD, "thud"); P_(TOUTD + 0.1, "whoosh"); P_(TOUTD + 0.5, "tick"); P_(TPEEK, "zip"); P_(TSINK, "tick")
    P_(TW4R, "zip"); P_(TW4F, "whoosh"); P_(TW4L, "thud"); P_(TMARK, "zip"); P_(TCHK); P_(TCHK + 0.12, "tick"); P_(TTWO, "zip"); P_(TTWO + 0.2, "tick")
    P_(TJ1); P_(TJ1 + 0.2, "tick"); P_(TJ2); P_(TJ2 + 0.2, "tick"); P_(TEND, "thud"); P_(TFALL, "whoosh"); P_(TFALL + 0.6, "thud"); P_(TSTAY); P_(TSTAY + 0.15, "sparkle")
    P_(TP0, "whoosh"); [P_(TLOOP0 + 0.02 + (TLOOP1 - TLOOP0) * i / 6, "tick") for i in range(6)]; [P_(TW0 + (TW1 - TW0) * i / 7, "tick") for i in range(7)]; P_(TSHRUG, "step")
    P_(TY1, "zip"); P_(TY1 + 0.3, "tick"); P_(TY2, "zip"); P_(TY2 + 0.3, "tick"); P_(TNEW, "whoosh"); P_(TNOUT, "whoosh"); P_(TNOUT + 0.2, "step")
    P_(TFIG + 0.2, "tick"); P_(TPAY, "whoosh"); P_(TPAY + 0.55, "thud"); P_(TPAY + 0.6, "tick"); P_(TRUL, "whoosh"); P_(TRUL + 0.45, "thud"); P_(TRUL + 0.5, "tick")
    [P_(x, "pop") for x in TZ]; [P_(x + 0.12, "tick") for x in TZ]
    P_(TEMPTY); P_(TSTOP, "zip"); P_(T12B, "tick"); P_(T12B + 0.1, "pop")
    P_(TCHECK, "thud"); P_(TSQ, "zip"); P_(TSQ + 0.5, "thud"); P_(TSQ + 0.55, "step"); P_(THALF, "thud"); P_(THALF + 0.3, "tick")
    P_(THTF); [P_(THEV + 0.13 * i) for i in range(3)]; P_(TTOP, "tick"); P_(TLAND, "zip"); P_(TLAND + 0.45, "tick"); P_(T22B, "thud"); P_(T22B + 0.3, "step")
    P_(TREAL, "whoosh"); P_(TREAL + 0.45, "thud"); P_(TREAL + 0.3, "tick"); P_(TNEVER, "zip"); P_(TNEVER + 0.35, "tick")
    P_(TPK, "pop"); P_(TPK + 0.1, "step"); P_(T70A, "zip"); P_(T70A + 0.1, "thud"); P_(T70A + 0.6, "sparkle"); P_(TMORE - 0.2, "whoosh"); P_(TMORE + 0.05, "step"); P_(TNEEDS + 0.2, "tick")
    P_(TFLY, "whoosh"); P_(TINJ, "tick"); P_(THOV, "tick"); P_(TSPLIT + 0.25, "tick"); P_(TGOLD + 0.3, "tick"); P_(TSPLIT, "zip"); P_(TSPLIT + 0.45, "step"); P_(TTAXB, "tick"); P_(TTAXB + 0.45, "whoosh"); P_(T70); P_(TGOLD, "zip"); P_(TG1, "thud")
    P_(TM0 - 0.1); P_(TM0, "whoosh"); [P_(TW[i], "tick") for i in (2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 19, 22, 25, 28, 32, 36, 40, 45, 49)]; P_(TW[NW], "step"); P_(TLAND_[NW], "thud"); P_(TLAND_[NW] + 0.1, "sparkle")
    P_(TBR, "zip"); P_(TBR + 0.4, "tick"); P_(TGLINT, "zip")
    P_(TREF, "thud"); P_(TREF + 0.1, "step"); P_(TREF + 0.5, "sparkle"); P_(TREST); P_(TREST + 0.3, "tick"); P_(TDEC, "zip"); P_(TDEC + 0.3, "pop"); P_(TDEC + 0.7, "step")
    return E_

if __name__ == "__main__": film.cli(events)
