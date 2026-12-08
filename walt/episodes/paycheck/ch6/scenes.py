"""The Anatomy of a Paycheck, chapter 6 "The address line" (state and local income tax). 16:9, 60 fps, voice D @ 1.0, long-form tempo v4, Walt v1.5.
Own plot: the mailbox that came up out of the floor at the end of chapter 5 has a split-flap address board that will not stop flipping. Federal
income tax is the same in every state; the next line on the stub depends on the wallet's address. On a tile map of the 50 states, nine go teal:
no state tax on wages (Texas among them; it still collects, mostly through sales tax). The rest take a cut, each by its own rules. Laid on the
same pretend year as chapter 5, drawn to the same scale: Illinois is one flat slab (4.95% on nearly every dollar, about $50 a week); California
is a staircase whose top step (12.3%) starts about 7 screens to the right, but this paycheck stops on the 6% step: about $30, less than
Illinois (the Illinois line, laid over California's steps, shows it). Some places add a city: in New York a second mailbox drops in next to the
first and takes about $40 more (the owner pencils "the city TOO?!"). Same job, same paycheck: the board flips TX / CA / IL / NY and Walt's body
(the chart) swells and shrinks with it. The video's example stays in Texas: state line $0. Walt lifts the folded bottom of the stub: what still
comes out after the taxes (chapter 7).
Uses chapter 1 as a library (ch1.py + its cues.json: wipe, pencil strokes, subtitle tokens). The plate is not shown in this chapter.
Figures opened 3.12.2026: Tax Foundation, State Individual Income Tax Rates and Brackets 2026 (state laws as of 1 Jan 2026; no individual income tax:
AK FL NV NH SD TN TX WY; WA taxes capital gains only; 15 flat, 26 graduated + DC) · Texas Comptroller release 1 Oct 2026 (sales tax = 59% of all
state tax collections) · Illinois DOR IL-700-T 2026 (4.95%; exemption $2,925; withholding = 0.0495 x (wages - allowances x $2,925 / pay periods);
2027 booklet "coming soon") · California FTB Tax News Oct 2026 (2026 Schedule X single, standard deduction $5,900, exemption credit $158) ·
California EDD 2026 withholding schedules Method B (weekly single: low-income exemption $363, standard deduction $110, exemption allowance $3.24,
Table 23) · NY Tax Dept NYS-50-T-NYC (1/26) Method II (weekly single: deduction $96.15, exemption $19.25, Table II-A) and IT-2104 (single, one
job, no dependents: 1 allowance). $1,130.94 = $1,232.00 - $39.46 - $61.60 (chapter 3), the pay income tax counts (chapter 5).
usage: python3 ch6.py test T1 T2 ... | full T | chunk I N out.mp4 | events | n | cuts"""
import json, math, os, random, subprocess, sys
import numpy as np
from episodes.paycheck.shared import ch1 as K
from waltkit.scene import *
from waltkit.marks import T, L, wob, path_of, the_pencil, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS

# ------------------------------------------------------------------ the example, computed
GROSS, K401, HEALTH = 1232.00, 61.60, 39.46; FEDW = round(GROSS - HEALTH - K401, 2); NPAY = 52; YEARP = round(FEDW * NPAY, 2)   # chapters 3 and 5
NINE = ["AK", "FL", "NV", "NH", "SD", "TN", "TX", "WY", "WA"]                                                     # Tax Foundation 2026
IL_RATE, IL_EX = 0.0495, 2925                                                                                    # IL-700-T 2026
IL = round(IL_RATE * (FEDW - IL_EX / NPAY), 2)
CA_LOW, CA_SD_W, CA_EX_W = 363, 110, 3.24; CAW_T = round(FEDW - CA_SD_W, 2)                                       # EDD 2026 Method B, weekly single, 1 allowance
assert FEDW > CA_LOW and 797 < CAW_T <= 1107
CAW = round(21.61 + 0.066 * (CAW_T - 797) - CA_EX_W, 2)                                                          # Table 23 line 4
CA_SD = 5900; CA_BR = [(0, 0.01), (11456, 0.02), (27157, 0.04), (42861, 0.06), (59498, 0.08), (75197, 0.093)]; CA_TOP, CA_TOPX = 0.123, 768213   # FTB 2026 Schedule X
CA_TI = round(YEARP - CA_SD, 2)
def ca_tax(ti):
    tx = 0.0
    for i, (a, r) in enumerate(CA_BR):
        b = CA_BR[i + 1][0] if i + 1 < len(CA_BR) else 384109
        if ti > a: tx += (min(ti, b) - a) * r
    return tx
CATX = round((ca_tax(CA_TI) - 158) / NPAY, 2)
NYC_NET = round(FEDW - (96.15 + 19.25), 2); assert 481 < NYC_NET <= 1154                                         # NYS-50-T-NYC Method II, 1 allowance
NYCW = round((NYC_NET - 481) * 0.0415 + 15.06, 2)
assert (FEDW, YEARP, IL, CAW, CATX, NYCW) == (1130.94, 58808.88, 53.20, 33.15, 28.88, 37.24), (FEDW, YEARP, IL, CAW, CATX, NYCW)
assert len(NINE) == 9 and 42861 < CA_TI <= 59498                                                                 # this paycheck's year stops on the 6% step
# round figures for the voice and the screen (owner, 3.12.2026): each must be the rounding of the exact value
assert round(IL, -1) == 50 and round(CAW, -1) == 30 and round(CATX, -1) == 30 and round(NYCW, -1) == 40 and CAW < IL and CATX < IL
assert round(YEARP, -4) == 60000 and round(IL_EX, -3) == 3000 and round(CA_SD, -3) == 6000 and round(92.48) == 92

PALE, PLUM, CORAL_L, TEAL_L = "#CFEFD4", "#8F6AA8", "#E0907C", "#BFE3DF"
CUT = [0.0, CS("c3") - 0.4, CS("c6") - 0.4, CS("c11") - 0.4, CS("c14") - 0.4, DUR]   # the address · the map · two rule books · the city · back home
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
def flight(a, b, u, arc=150): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - arc * 4 * u * (1 - u))
def BC(wx, wy, ws, px, py): return ((px - wx) / ws, (py - wy) / ws + LEG1)                                      # a scene point in Walt's body coordinates

# ------------------------------------------------------------------ the mailbox with a split-flap address board
FL = 0.07
class Board:
    def __init__(self, code): self.keys = [(-1e9, code)]
    def at(self, t0, code): self.keys.append((t0, code)); self.keys.sort(key=lambda k: k[0]); return self
    def __call__(self, t):
        prev, cur, t0 = self.keys[0][1], self.keys[0][1], -1e9
        for tk, code in self.keys:
            if tk > t: break
            prev, cur, t0 = cur, code, tk
        return cur, prev, clamp((t - t0) / FL)
def flapcell(c, x0, y0, w, h, ch, prev, k):
    c.drawRRect(RR(x0, y0, x0 + w, y0 + h, 6), F("#151A28")); c.drawRRect(RR(x0, y0, x0 + w, y0 + h, 6), S(CREAM, 2, 90))
    s_ = abs(1 - 2 * k); txt = prev if k < 0.5 else ch
    if s_ > 0.02:
        c.save(); c.translate(x0 + w / 2, y0 + h / 2); c.scale(1, s_); L(c, txt, 0, 1, int(h * 0.72), CREAM, MONT, 900); c.restore()
    c.drawLine(x0 + 2, y0 + h / 2, x0 + w - 2, y0 + h / 2, S("#0B0E16", 3))
def mbox(c, x, s, title, board, t, flag=0.0, bump=1.0, a=1.0, dy=0.0, sink=0.0):
    """mailbox on the floor at x (scale s); its face is a split-flap board. sink 0..1 lowers it into the floor."""
    code, prev, k = board(t); n = max(len(code), len(prev))
    c.save(); c.translate(x, GY + dy); c.scale(s, s)
    if sink > 0: c.clipRect(R(-400, -600, 400, 0)); c.translate(0, 280 * sink)
    if a < 1: c.saveLayerAlpha(None, int(255 * a))
    c.drawOval(R(-84, -10, 84, 10), F(NAVY, 34)); c.drawRect(R(-11, -170, 11, 0), F(LEATH_D)); c.drawRect(R(-11, -170, 11, 0), S(NAVY, 5))
    c.save(); c.translate(0, -211); c.scale(bump, bump); c.translate(0, 211)
    bx = skia.Path(); bx.moveTo(-104, -160); bx.lineTo(-104, -226); bx.quadTo(-104, -266, -64, -266); bx.lineTo(64, -266); bx.quadTo(104, -266, 104, -226); bx.lineTo(104, -160); bx.close()
    c.drawPath(bx, F(NAVY)); c.drawPath(bx, S(NAVY, 6)); c.drawRRect(RR(-92, -252, 92, -172, 10), S(CREAM, 2.5, 140))
    cw, gap = 36, 4; bw = n * cw + (n - 1) * gap; xc = 84 - bw; L(c, title, (-84 + xc) / 2 - 2, -211, 21 if len(title) > 4 else 23, CREAM, MONT, 900)
    for i in range(n): flapcell(c, xc + i * (cw + gap), -238, cw, 54, code[i] if i < len(code) else " ", prev[i] if i < len(prev) else " ", k)
    c.restore()
    c.save(); c.translate(110, -180); c.rotate(-78 * flag); c.drawLine(0, 0, 86, 0, S(NAVY, 10)); c.drawRect(R(58, 0, 94, 36) if flag > 0.5 else R(58, -36, 94, 0), F(CORAL)); c.drawRect(R(58, 0, 94, 36) if flag > 0.5 else R(58, -36, 94, 0), S(NAVY, 5)); c.restore()
    c.drawCircle(110, -180, 8, F(CREAM)); c.drawCircle(110, -180, 8, S(NAVY, 4))
    if a < 1: c.restore()
    c.restore()
def mtop(x, s): return (x, GY - 266 * s)                                                                         # where a bill drops in

# ------------------------------------------------------------------ the pay stub (scenes 1 and 5)
def stub(c, x0, y0, t, fed_same=0.0, hi=0.0, state=None, sk=0.0, unfold=0.0, w=590):
    x1 = x0 + w; y1 = y0 + 360
    c.drawRRect(RR(x0 + 9, y0 + 11, x1 + 9, y1 + 11, 12), F(NAVY, 34)); c.drawRRect(RR(x0, y0, x1, y1, 12), F(PAPER2)); c.drawRRect(RR(x0, y0, x1, y1, 12), S(NAVY, 5))
    L(c, "PAY STUB", x0 + 34, y0 + 58, 44, NAVY, LORA, 700, "l"); L(c, "this week", x0 + 262, y0 + 62, 26, NAVY, LORA_I, 600, "l", a=0.8); c.drawLine(x0 + 26, y0 + 98, x1 - 26, y0 + 98, S(NAVY, 3.5))
    L(c, "Federal income tax", x0 + 34, y0 + 146, 29, NAVY, LORA, 600, "l"); L(c, "≈ $92", x1 - 34, y0 + 146, 33, NAVY, ELITE, None, "r")
    if hi > 0: c.drawRRect(RR(x0 + 18, y0 + 206, x0 + 18 + (w - 36) * min(1, hi), y0 + 266, 8), F(GOLD, 110))
    L(c, "State income tax", x0 + 34, y0 + 236, 29, NAVY, LORA, 600, "l", sc=1 + 0.08 * dmp(t - TSTUB, 3.0, 0.3) if 0 < t < CUT[1] else 1.0)
    if state is None: L(c, "?", x1 - 44, y0 + 236, 40, CORAL, MONT, 900, "r", sc=1 + 0.3 * dmp(t - TNEXT, 3.0, 0.3) if t < CUT[1] else 1.0)
    else: L(c, state, x1 - 34, y0 + 236, 48, DGREEN, ELITE, None, "r", sc=max(0.001, sk))
    c.drawLine(x0 + 26, y0 + 286, x1 - 26, y0 + 286, S(NAVY, 2.5, 150))
    if fed_same > 0: plate(c, "SAME IN ALL 50 STATES", x1 - 190, y0 + 190, 20, TEAL, CREAM, fed_same, -3, pad=10)
    # the folded bottom of the stub: a crease, and the fold that lifts in chapter 7's tease
    cy = y1 - 40; c.drawLine(x0 + 14, cy, x1 - 14, cy, S(NAVY, 2.5, 120, dash=(9, 7)))
    if unfold <= 0:
        fp = skia.Path(); fp.moveTo(x0, cy); fp.lineTo(x0 + 70, cy); fp.lineTo(x0, cy + 40); fp.close(); c.drawPath(fp, F("#E9E1CE")); c.drawPath(fp, S(NAVY, 3))
        return
    h = 220 * unfold; c.drawRect(R(x0 + 3, cy + 1, x1 - 3, y1 - 3), F(PAPER2))
    c.drawRRect(RR(x0 + 9, cy + 11, x1 + 9, cy + h + 11, 10), F(NAVY, 30)); c.drawRRect(RR(x0, cy, x1, cy + h, 10), F("#F6F1E4")); c.drawRRect(RR(x0, cy, x1, cy + h, 10), S(NAVY, 4))
    if unfold > 0.55:
        k = lin(unfold, 0.55, 1.0); c.save(); c.clipRect(R(x0, cy, x1, cy + h))
        L(c, "AFTER THE TAXES", x0 + 34, cy + 46, 27, NAVY, MONT, 900, "l", a=k)
        for i in range(3): yy = cy + 96 + 44 * i; c.drawLine(x0 + 34, yy, x0 + 270, yy, S(NAVY, 3, 110 * k, dash=(4, 9))); L(c, "$ ?", x1 - 40, yy - 4, 28, CORAL, ELITE, None, "r", a=k)
        c.restore()

# ================================================================== 1. the address
W1X, W1Y, W1S = 600, 885, 0.85; MB1X, MB1S = 950, 1.7; ST1 = (1300, 250)
TSAME = WT("c1", "same") - 0.03; TEVERY = WT("c1", "every") - 0.03; TNEXT = WT("c2", "next") - 0.05; TSTUB = WT("c2", "stub") - 0.03
TADDR = WT("c2", "address") - 0.05; TFLAG1 = TADDR + 0.35
_codes = ["CA", "OH", "TX", "IL", "FL", "NY", "WA", "GA", "AZ", "PA", "NV", "MI", "CO", "NJ", "TN", "OR", "IA", "MA", "UT", "SD", "KY", "NC", "AK", "MO", "VT", "WY", "KS", "ME", "ID", "AL"]
B1 = Board("NY")
for _i, _t in enumerate(np.arange(0.0, TADDR - 0.05, 0.21)): B1.at(float(_t), _codes[_i % len(_codes)])
B1.at(TADDR, "??")
def s_address(c, t):
    ground(c)
    kn = 3.0 * dmp(t - 0.08, 4.0, 0.3) + 3.0 * dmp(t - 0.38, 4.0, 0.3)                                            # Walt's knocks shake the box
    mbox(c, MB1X + kn, MB1S, "STATE", B1, t, E("back", (t - TFLAG1) / 0.35) if t >= TFLAG1 else 0.0, 1 + 0.08 * dmp(t - TADDR, 3.0, 0.3))
    stub(c, ST1[0], ST1[1], t, stamp(t, TEVERY, 0.18), lin(t, TNEXT, TNEXT + 0.35))
    ka = lin(t, TADDR + 0.1, TADDR + 0.45)
    if ka > 0:                                                                   # the stub's state line points at the address
        bx_ = (MB1X + 96 * MB1S, GY - 238 * MB1S); c.drawLine(ST1[0] - 8, ST1[1] + 236, *mix((ST1[0] - 8, ST1[1] + 236), bx_, ka), S(NAVY, 4, 230, dash=(10, 8)))
        if ka >= 1: c.drawCircle(*bx_, 7, F(NAVY))
    walt15(c, W1X, W1Y, W1S, A.params(t, fat=0.80, bills=2))

# ================================================================== 2. the map
PITCH, TS, MX0, MY0 = 84, 76, 900, 166
TILES = {"AK": (0, 0), "ME": (0, 10), "VT": (1, 9), "NH": (1, 10),
         "WA": (2, 0), "ID": (2, 1), "MT": (2, 2), "ND": (2, 3), "MN": (2, 4), "IL": (2, 5), "WI": (2, 6), "MI": (2, 7), "NY": (2, 8), "RI": (2, 9), "MA": (2, 10),
         "OR": (3, 0), "NV": (3, 1), "WY": (3, 2), "SD": (3, 3), "IA": (3, 4), "IN": (3, 5), "OH": (3, 6), "PA": (3, 7), "NJ": (3, 8), "CT": (3, 9),
         "CA": (4, 0), "UT": (4, 1), "CO": (4, 2), "NE": (4, 3), "MO": (4, 4), "KY": (4, 5), "WV": (4, 6), "VA": (4, 7), "MD": (4, 8), "DE": (4, 9),
         "AZ": (5, 1), "NM": (5, 2), "KS": (5, 3), "AR": (5, 4), "TN": (5, 5), "NC": (5, 6), "SC": (5, 7),
         "OK": (6, 3), "LA": (6, 4), "MS": (6, 5), "AL": (6, 6), "GA": (6, 7), "HI": (7, 0), "TX": (7, 3), "FL": (7, 8)}
assert len(TILES) == 50 and all(s in TILES for s in NINE)
def tc(code): r, q = TILES[code]; return (MX0 + q * PITCH + TS / 2, MY0 + r * PITCH + TS / 2)
TMAP0 = CUT[1] + 0.06; TNINE = WT("c3", "nine") - 0.05; TZERO = WT("c3", "zero") - 0.05; TDONT = WT("c3", "don't") - 0.05
TTX = WT("c4", "texas") - 0.03; TCOLL = WT("c4", "collects") - 0.05; TSALES = WT("c4", "sales") - 0.06
TCUTW = WT("c5", "take") - 0.05; TEACH = WT("c5", "each") - 0.05; TRULES = WT("c5", "own") - 0.05
NINE_T = {s: TNINE + 0.075 * i for i, s in enumerate(sorted(NINE, key=lambda s: (TILES[s][1], TILES[s][0])))}
OTHERS = sorted([s for s in TILES if s not in NINE], key=lambda s: (TILES[s][1], TILES[s][0]))
def other_t(s): return TCUTW + 0.55 * (TILES[s][1] / 10.0) + 0.03 * TILES[s][0]
def tile(c, t, s):
    r, q = TILES[s]; x0, y0 = MX0 + q * PITCH, MY0 + r * PITCH; t0 = TMAP0 + 0.035 * (q + r)
    if t < t0: return
    k = E("back", (t - t0) / 0.3); cx, cy = x0 + TS / 2, y0 + TS / 2; big = 1.0; col, fg = PAPER2, NAVY
    if s in NINE and t >= NINE_T[s]:
        u = clamp((t - NINE_T[s]) / 0.16); col, fg = (TEAL, WHITE) if u >= 0.5 else (PAPER2, NAVY); k *= abs(1 - 2 * u) if u < 1 else 1.0
    elif s not in NINE and t >= other_t(s):
        u = clamp((t - other_t(s)) / 0.16); col, fg = (CORAL_L, WHITE) if u >= 0.5 else (PAPER2, NAVY); k *= abs(1 - 2 * u) if u < 1 else 1.0
    if s == "TX" and t >= TTX: big += 0.28 * E("back", (t - TTX) / 0.35) + 0.08 * dmp(t - TSALES, 3.0, 0.3)
    if s in ("IL", "CA"):
        t1 = TRULES + (0.12 if s == "CA" else 0.0)
        if t >= t1: big += 0.22 * E("back", (t - t1) / 0.35)
    c.save(); c.translate(cx, cy); c.scale(k * big, max(0.02, k) * big)
    c.drawRRect(RR(-TS / 2 + 4, -TS / 2 + 5, TS / 2 + 4, TS / 2 + 5, 10), F(NAVY, 30)); c.drawRRect(RR(-TS / 2, -TS / 2, TS / 2, TS / 2, 10), F(col)); c.drawRRect(RR(-TS / 2, -TS / 2, TS / 2, TS / 2, 10), S(NAVY, 3.5))
    if big > 1.01: c.drawRRect(RR(-TS / 2 - 3, -TS / 2 - 3, TS / 2 + 3, TS / 2 + 3, 12), S(GOLD, 6, 255 * min(1, (big - 1) * 6)))
    z = s in NINE and t >= TZERO + 0.04 * NINE.index(s)
    L(c, s, 0, -9 if z else 0, 26, fg, MONT, 800)
    if z: L(c, "$0", 0, 20, 19, fg, MONT, 800, a=lin(t, TZERO + 0.04 * NINE.index(s), TZERO + 0.04 * NINE.index(s) + 0.15))
    c.restore()
def s_map(c, t):
    ground(c)
    for s in TILES:
        if not (s == "TX" or s in ("IL", "CA")): tile(c, t, s)
    for s in ("IL", "CA", "TX"): tile(c, t, s)                                     # the raised tiles on top
    kl = lin(t, TDONT, TDONT + 0.5)                                                # legend, in the empty sea at the top of the map
    if kl > 0: c.drawRRect(RR(1000, 192, 1036, 228, 7), F(TEAL)); c.drawRRect(RR(1000, 192, 1036, 228, 7), S(NAVY, 3)); K.wipe(c, "no state tax on wages", 1052, 210, 29, LORA, 600, kl)
    kc = lin(t, TCUTW + 0.1, TCUTW + 0.6)
    if kc > 0: c.drawRRect(RR(1000, 246, 1036, 282, 7), F(CORAL_L)); c.drawRRect(RR(1000, 246, 1036, 282, 7), S(NAVY, 3)); K.wipe(c, "a state cut, by its own rules", 1052, 264, 29, LORA, 600, kc)
    ks = pop(t, TNINE + 0.75, 0.22)
    if ks > 0: plate(c, "9", 1566, 206, 46, TEAL, CREAM, ks, -4, pad=16)
    if t >= TSALES:                                                                # Texas still collects: a sales-tax tag hangs off the tile
        tx, ty = tc("TX"); ang = 16 * dmp(t - TSALES - 0.3, 1.6, 0.12) * (1 if t >= TSALES + 0.3 else 0); dk = E("out", (t - TSALES) / 0.3)
        hx, hy = tx + TS / 2 + 10, ty - 6; c.save(); c.translate(hx, hy); c.rotate(-ang)
        c.drawLine(0, 0, 70 * dk, 26 * dk, S(NAVY, 3))
        if dk > 0.3:
            c.save(); c.translate(70 * dk, 26 * dk); c.rotate(8); tg = skia.Path(); tg.moveTo(0, 0); tg.lineTo(24, -22); tg.lineTo(170, -22); tg.lineTo(170, 22); tg.lineTo(24, 22); tg.close()
            c.drawPath(tg, F(GOLD)); c.drawPath(tg, S(NAVY, 4)); c.drawCircle(14, 0, 5, F(PAPER2)); L(c, "SALES TAX", 98, 1, 21, NAVY, MONT, 900); c.restore()
        c.restore()
    walt15(c, W2X, W2Y, W2S, A.params(t, fat=0.80, bills=2))
W2X, W2Y, W2S = 470, 885, 0.8

# ================================================================== 3. two rule books, on chapter 5's pretend year, to the same scale
W3X, W3Y, W3S = 205, 885, 0.62; SX0, SW, HP = 440.0, 1040.0, 30.0; SPX = SW / YEARP; BI, BCA, BARH = 470.0, 812.0, 44.0
XEX = SX0 + IL_EX * SPX; ILH = IL_RATE * 100 * HP
XC = [SX0, SX0 + CA_SD * SPX] + [SX0 + (CA_SD + a) * SPX for a, r in CA_BR[1:4]] + [SX0 + SW]; RC = [0, 1, 2, 4, 6]   # California's steps under this year
XC6, XC8 = SX0 + (CA_SD + 59498) * SPX, SX0 + (CA_SD + 75197) * SPX; X123 = SX0 + (CA_SD + CA_TOPX) * SPX; SCREENS = X123 / W
assert round(SCREENS) == 7 and abs(XEX - SX0 - 51.7) < 0.2
TIL0 = CUT[2] + 0.08; TFLAT = WT("c6", "flat") - 0.05; T495 = WT("c6", "five") - 0.08; TNEAR = WT("c6", "nearly") - 0.05; TEVD = WT("c6", "every") - 0.03
T50 = WT("c7", "fifty") - 0.05; TCA0 = WT("c8", "california") - 0.05; TSTAIRS = WT("c8", "stairs") - 0.08; TFEDS = WT("c8", "federal") - 0.05
TTOPC = WT("c8", "top") - 0.05; T12 = WT("c8", "twelve") - 0.05; TSTOPS = WT("c9", "stops") - 0.05; TSIX = WT("c9", "six") - 0.05
T30 = WT("c10", "thirty") - 0.05; TLESS = WT("c10", "less") - 0.05; TTHIS7 = WT("c7", "this") - 0.05; TSTEP9 = WT("c9", "step") - 0.05
def ystrip(c, t, base, t0, lab):
    """chapter 5's pretend year: 52 copies end to end"""
    ku = E("io", (t - t0) / 0.6) if t >= t0 else 0.0
    if ku <= 0: return
    xe = SX0 + SW * ku; c.drawRect(R(SX0 + 7, base + 8, xe + 7, base + BARH + 8), F(NAVY, 36)); c.drawRect(R(SX0, base, xe, base + BARH), F(PALE)); c.drawRect(R(SX0, base, min(xe, SX0 + SW / 52), base + BARH), F(GREEN))
    for i in range(1, 52):
        x = SX0 + SW * i / 52
        if x < xe: c.drawLine(x, base + 4, x, base + BARH - 4, S(DGREEN, 1.6, 170))
    c.drawRect(R(SX0, base, xe, base + BARH), S(NAVY, 5))
    if ku < 1: c.drawCircle(xe, base + 22, 24, F(PALE)); c.drawCircle(xe, base + 22, 24, S(NAVY, 5)); c.drawCircle(xe, base + 22, 10, S(NAVY, 3, 150))
    if lab: L(c, "a year of this paycheck: ≈ $60K", SX0 + SW, base + BARH + 26, 23, NAVY, LORA_I, 600, "r", a=0.85 * lin(t, t0 + 0.4, t0 + 0.8))
def badge(c, t, t0, code, name, x, y):
    k = pop(t, t0, 0.25)
    if k <= 0: return
    c.save(); c.translate(x + 34, y); c.scale(k, k); c.drawRRect(RR(-34, -34, 34, 34, 9), F(CORAL_L)); c.drawRRect(RR(-34, -34, 34, 34, 9), S(NAVY, 3.5)); L(c, code, 0, 0, 25, WHITE, MONT, 800); c.restore()
    K.wipe(c, name, x + 84, y, 32, MONT, 900, lin(t, t0 + 0.1, t0 + 0.45))
def s_rules(c, t):
    ground(c)
    # --- Illinois: one flat slab
    badge(c, t, TIL0, "IL", "ILLINOIS", SX0, 268); ystrip(c, t, BI, TIL0 + 0.1, True)
    ku = E("out", (t - TFLAT) / 0.5) if t >= TFLAT else 0.0
    if ku > 0:
        h = ILH * ku; c.drawRect(R(XEX + 6, BI - h + 8, SX0 + SW + 6, BI), F(NAVY, 30)); c.drawRect(R(XEX, BI - h, SX0 + SW, BI), F(CORAL)); c.drawRect(R(XEX, BI - h, SX0 + SW, BI), S(NAVY, 5))
        ks = stamp(t, T495, 0.18)
        if ks > 0: L(c, "4.95%", (XEX + SX0 + SW) / 2, BI - ILH / 2, 64, WHITE, MONT, 900, sc=ks)
        kv = lin(t, TEVD - 0.1, TEVD + 0.6)                                         # nearly every dollar: a sweep from the first taxed dollar to the last
        if 0 < kv < 1: xs = XEX + (SX0 + SW - XEX) * kv; c.drawLine(xs, BI - ILH - 14, xs, BI + BARH + 6, S(GOLD, 7)); c.drawCircle(xs, BI - ILH - 14, 8, F(GOLD))
        kn = lin(t, TNEAR, TNEAR + 0.35)
        if kn > 0: c.drawRect(R(SX0, BI - 26, XEX, BI), F(TEAL, 200 * kn)); c.drawRect(R(SX0, BI - 26, XEX, BI), S(NAVY, 3, 255 * kn)); L(c, "tax-free ≈ $3K", SX0, BI + BARH + 26, 23, TEAL, LORA_I, 700, "l", a=kn)
    kw = lin(t, TTHIS7, TTHIS7 + 0.3) * (1 - lin(t, T50 + 0.6, T50 + 1.0))
    if kw > 0:                                                                     # this paycheck: one week of the slab
        x0w = SX0 + SW * 44 / 52; hw = ILH * (1 + 0.25 * dmp(t - TTHIS7 - 0.3, 3.0, 0.3)); c.drawRect(R(x0w, BI - hw, x0w + SW / 52, BI + BARH), F(GOLD, 235 * kw)); c.drawRect(R(x0w, BI - hw, x0w + SW / 52, BI + BARH), S(NAVY, 3.5, 255 * kw))
        L(c, "one week", x0w + SW / 104, BI - hw - 22, 24, NAVY, LORA_I, 700, a=kw)
    ks = stamp(t, T50, 0.18)
    if ks > 0: plate(c, "≈ $50 / week", 1700, BI - 70, 40, CORAL, CREAM, ks * (1 + 0.12 * dmp(t - TLESS, 3.0, 0.3)), -3, pad=18)
    # --- California: its own stairs
    if t >= TCA0:
        badge(c, t, TCA0, "CA", "CALIFORNIA", SX0, 588); ystrip(c, t, BCA, TCA0 + 0.1, False)
        for j in range(1, 5):                                                       # the steps rise one after another
            tj = TSTAIRS + 0.13 * (j - 1); u = E("out", (t - tj) / 0.4) if t >= tj else 0.0
            if u <= 0: continue
            h = RC[j] * HP * u * (1 + 0.14 * dmp(t - TFEDS - 0.12 * j, 3.0, 0.3) + 0.12 * dmp(t - TSTEP9, 3.0, 0.3) * (j == 4)); col = GOLD if (j == 4 and t >= TSIX) else CORAL
            c.drawRect(R(XC[j] + 6, BCA - h + 8, XC[j + 1] + 6, BCA), F(NAVY, 30)); c.drawRect(R(XC[j], BCA - h, XC[j + 1], BCA), F(col)); c.drawRect(R(XC[j], BCA - h, XC[j + 1], BCA), S(NAVY, 5))
            L(c, f"{RC[j]}%", (XC[j] + XC[j + 1]) / 2, BCA - h - 20, 26, NAVY, MONT, 900, a=lin(t, tj + 0.25, tj + 0.45), sc=1 + (0.3 * dmp(t - TSIX, 3.0, 0.3) if j == 4 else 0.0))
        k0 = lin(t, TSTAIRS, TSTAIRS + 0.3)
        if k0 > 0: L(c, "tax-free ≈ $6K", SX0, BCA + BARH + 26, 23, TEAL, LORA_I, 700, "l", a=k0)
        kt = lin(t, TTOPC, TTOPC + 0.7)                                             # the steps go on, far to the right
        if kt > 0:
            c.save(); c.clipRect(R(SX0 + SW - 2, 300, SX0 + SW + (W + 40 - SX0 - SW) * kt, BCA + 2)); p = skia.Path(); y6, y8, y9 = BCA - 6 * HP, BCA - 8 * HP, BCA - 9.3 * HP
            p.moveTo(SX0 + SW, y6); p.lineTo(XC6, y6); p.lineTo(XC6, y8); p.lineTo(XC8, y8); p.lineTo(XC8, y9); p.lineTo(W + 40, y9); c.drawPath(p, S(NAVY, 4, 200, dash=(10, 8)))
            c.drawLine(SX0 + SW, BCA, W + 40, BCA, S(NAVY, 3, 120, dash=(10, 8))); c.restore()
            L(c, "8%", (XC6 + XC8) / 2, y8 - 20, 24, NAVY, MONT, 900, a=0.7 * lin(t, TTOPC + 0.4, TTOPC + 0.6)); L(c, "9.3%", W - 30, y9 - 20, 24, NAVY, MONT, 900, "r", a=0.7 * lin(t, TTOPC + 0.6, TTOPC + 0.8))
        ks = stamp(t, T12, 0.18)
        if ks > 0:
            L(c, "12.3% starts", W - 40, BCA - 150, 32, CORAL, MONT, 900, "r", sc=ks); ka_ = lin(t, T12 + 0.25, T12 + 0.55); L(c, "≈ 7 screens that way", W - 92, BCA - 108, 25, CORAL, LORA_I, 700, "r", a=ka_)
            if ka_ > 0: c.drawLine(W - 82, BCA - 106, W - 82 + 44 * ka_, BCA - 106, S(CORAL, 4)); c.drawLine(W - 38, BCA - 106, W - 50, BCA - 116, S(CORAL, 4, 255 * ka_)); c.drawLine(W - 38, BCA - 106, W - 50, BCA - 96, S(CORAL, 4, 255 * ka_))
        kq = E("back", (t - TSTOPS) / 0.4) if t >= TSTOPS else 0.0                  # this paycheck stops here
        if kq > 0:
            xs = SX0 + SW; c.drawLine(xs, BCA + BARH + 4, xs, BCA - 6 * HP - 70 * kq, S(NAVY, 5)); fl_ = skia.Path(); yy = BCA - 6 * HP - 70 * kq
            fl_.moveTo(xs, yy); fl_.lineTo(xs + 104 * kq, yy + 4); fl_.lineTo(xs + 92 * kq, yy + 22); fl_.lineTo(xs + 104 * kq, yy + 40); fl_.lineTo(xs, yy + 40); fl_.close(); c.drawPath(fl_, F(GOLD)); c.drawPath(fl_, S(NAVY, 3.5))
            if kq > 0.8: L(c, "STOP", xs + 44, yy + 21, 19, NAVY, MONT, 900)
        ks = stamp(t, T30, 0.18)
        if ks > 0: plate(c, "≈ $30 / week", 905, 610, 40, CORAL, CREAM, ks * (1 + 0.12 * dmp(t - TLESS - 0.3, 3.0, 0.3)), -3, pad=18)
        kl = E("io", (t - TLESS) / 0.5) if t >= TLESS else 0.0                     # Illinois' slab, laid over California's steps
        if kl > 0:
            yb = BI + (BCA - BI) * kl; c.drawRect(R(XEX, yb - ILH, SX0 + SW, yb), F(CORAL, 40 * kl)); c.drawRect(R(XEX, yb - ILH, SX0 + SW, yb), S(NAVY, 4, 230, dash=(12, 8)))
            L(c, "Illinois", XEX + 14, yb - ILH - 18, 24, NAVY, LORA_I, 700, "l", a=lin(t, TLESS + 0.35, TLESS + 0.6))
    walt15(c, W3X, W3Y, W3S, A.params(t, fat=FAT3(t), bills=2))

# ================================================================== 4. the city
W4X, W4Y, W4S = 470, 885, 0.85; MB4X, MB4S, MC4X, MC4S = 860, 1.45, 1370, 1.25
TNY = CUT[3] + 0.06; TONE = WT("c11", "one") - 0.1; TCITY = WT("c11", "city") - 0.05; TNYC = WT("c12", "new") - 0.05
T40 = WT("c12", "forty") - 0.05; TSTATE = WT("c12", "state") - 0.05; FD = 0.45
TP0 = CE("c12") + 0.08; TN0, TN1 = TP0 + 0.3, TP0 + 1.0; TL0, TL1 = TP0 + 1.15, TP0 + 1.6
TACC = [WT("c13", "same") - 0.04, WT("c13", "same", 1) - 0.04, WT("c13", "only") - 0.04, WT("c13", "changed") - 0.04]; ACC = ["TX", "CA", "IL", "NY"]
B4 = Board("??").at(TNY, "NY")
for _t, _c in zip(TACC, ACC): B4.at(_t, _c)
BC4 = Board("   ").at(TCITY, "NYC")
NOTE, NOTE_XY, NOTE_ROT, NOTE_SZ = "the city TOO?!", (1500, 300), -5.0, 104
_r = random.Random(11)
LOOP_C = (MC4X, GY - 150 * MC4S); LOOPS = wob([(LOOP_C[0] + 168 * (1 + 0.06 * u) * math.cos(math.radians(205) + u * 1.12 * 2 * math.pi) * math.cos(math.radians(-4)) - 236 * (1 + 0.06 * u) * math.sin(math.radians(205) + u * 1.12 * 2 * math.pi) * math.sin(math.radians(-4)),
                LOOP_C[1] + 168 * (1 + 0.06 * u) * math.cos(math.radians(205) + u * 1.12 * 2 * math.pi) * math.sin(math.radians(-4)) + 236 * (1 + 0.06 * u) * math.sin(math.radians(205) + u * 1.12 * 2 * math.pi) * math.cos(math.radians(-4)))
               for u in [i / 63 for i in range(64)]], 1.6, _r, 9)
LOOPS2 = wob([(x + 1.5, y - 1.2) for x, y in LOOPS], 1.0, _r, 9)
def note_tip(fr):
    w = T(NOTE, NOTE_SZ, PENCIL, CAVEAT, 700).width(); r = math.radians(NOTE_ROT); lx, ly = -w / 2 + w * fr, 14 + 9 * math.sin(fr * 46)
    return (NOTE_XY[0] + lx * math.cos(r) - ly * math.sin(r), NOTE_XY[1] + lx * math.sin(r) + ly * math.cos(r))
def pencil_pos(t):
    off = (2120.0, 1210.0)
    if t < TN0: return mix(off, note_tip(0.0), E("out", (t - TP0) / (TN0 - TP0)))
    if t < TN1: return note_tip(lin(t, TN0, TN1))
    if t < TL0: return mix(note_tip(1.0), LOOPS[0], E("io", (t - TN1) / (TL0 - TN1)))
    if t < TL1: return LOOPS[min(len(LOOPS) - 1, int(len(LOOPS) * lin(t, TL0, TL1)))]
    return mix(LOOPS[-1], (LOOPS[-1][0] + 90, LOOPS[-1][1] + 60), E("out", (t - TL1) / 0.4))
def city_on(t):
    """the city mailbox counts only while the address is New York"""
    code, _, _ = B4(t); return 1.0 if code == "NY" else 0.3
def s_city(c, t):
    ground(c)
    mbox(c, MB4X, MB4S, "STATE", B4, t, 0.0, 1 + 0.08 * dmp(t - TNYC, 3.0, 0.3) + 0.06 * sum(dmp(t - x, 3.0, 0.3) for x in TACC))
    if t >= TONE:                                                                  # one more line: a second mailbox drops in
        u = E("in", (t - TONE) / 0.32); dy = -760 * (1 - u)
        sq = 1 - 0.1 * dmp(t - TONE - 0.32, 3.0, 0.35) if t >= TONE + 0.32 else 1.0
        c.save(); c.translate(MC4X, GY); c.scale(1 / sq ** 0.5, sq); c.translate(-MC4X, -GY)
        mbox(c, MC4X, MC4S, "CITY", BC4, t, 0.0, 1 + 0.08 * dmp(t - TNYC - 0.1, 3.0, 0.3) + 0.08 * dmp(t - T40 - 0.3, 3.0, 0.3), a=city_on(t) if t >= TACC[0] - 0.2 else 1.0, dy=dy)
        c.restore()
    ks = stamp(t, T40 + 0.05, 0.18)
    if ks > 0: plate(c, "≈ $40 more / week", 1690, 745, 36, CORAL, CREAM, ks, -3, pad=17, a=city_on(t) if t >= TACC[0] - 0.2 else 1.0)
    src = (W4X + 40, 560)
    if T40 - 0.35 <= t < T40 + 0.15:                                               # one bill for the city ...
        u = E("io", (t - T40 + 0.35) / 0.5); p = flight(src, mtop(MC4X, MC4S), u, 200); bill(c, p[0], p[1], -200 * u, 0.7 * (1 - 0.5 * u))
    if TSTATE - 0.3 <= t < TSTATE + 0.15:                                          # ... on top of one for the state
        u = E("io", (t - TSTATE + 0.3) / 0.45); p = flight(src, mtop(MB4X, MB4S), u, 160); bill(c, p[0], p[1], 180 * u, 0.7 * (1 - 0.5 * u))
    walt15(c, W4X, W4Y, W4S, A.params(t, fat=FAT4(t), bills=2 if t < TSTATE + 0.1 else 1))
    if t >= TN0:                                                                   # the owner's pencil
        im = T(NOTE, NOTE_SZ, PENCIL, CAVEAT, 700); w, h_ = im.width(), im.height(); fr = lin(t, TN0, TN1)
        c.save(); c.translate(*NOTE_XY); c.rotate(NOTE_ROT); c.clipRect(R(-w / 2, -h_, -w / 2 + w * fr, h_)); pt = skia.Paint(AntiAlias=True); pt.setAlphaf(0.92)
        c.drawImage(im, -w / 2, -h_ / 2, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), pt); c.restore()
    if t >= TL0: K.pencil_part(c, LOOPS, LOOPS2, lin(t, TL0, TL1))
    if TP0 <= t < TL1 + 0.45: the_pencil(c, pencil_pos(t), 34, 640)

# ================================================================== 5. back home: Texas
W5X, W5Y, W5S = 650, 885, 0.85; MB5X, MB5S = 220, 1.35; ST5 = (830, 214)
TTXH = CUT[4] + 0.08; TCARD = CUT[4] + 0.12; TTEXAS = WT("c14", "texas") - 0.05; TLINE = WT("c14", "line") - 0.05; TZ2 = WT("c14", "zero") - 0.05
TNX = WT("c15", "next") - 0.15; TUNF = WT("c15", "comes") - 0.05; TDONE = WT("c15", "done") - 0.05
B5 = Board("NY").at(TTXH, "TX")
def s_home(c, t):
    ground(c)
    mbox(c, MB5X, MB5S, "STATE", B5, t, E("back", (t - TTEXAS - 0.1) / 0.35) if t >= TTEXAS + 0.1 else 0.0, 1 + 0.08 * dmp(t - TTEXAS, 3.0, 0.3) + 0.08 * dmp(t - WT("c14", "address") + 0.1, 3.0, 0.3))
    dx = 900 * (1 - E("out", (t - TCARD) / 0.5)) if t >= TCARD else 900
    c.save(); c.translate(dx, 0)
    stub(c, ST5[0], ST5[1], t, 0.0, lin(t, TLINE, TLINE + 0.35), "$0" if t >= TZ2 else None, stamp(t, TZ2, 0.18), E("out", (t - TUNF) / 0.5) if t >= TUNF else 0.0, 600)
    c.restore()
    if t >= TZ2 + 0.2: plate(c, "TX", ST5[0] + 600 - 160, ST5[1] + 236, 22, TEAL, CREAM, pop(t, TZ2 + 0.2, 0.22), -6, pad=11)
    walt15(c, W5X, W5Y, W5S, A.params(t, fat=FAT5(t), bills=2))

# ================================================================== Walt's acting
REST_L, REST_R = (-196, -76), (196, -76)
FAT3 = Track(0.80).to(T50, 0.755, 0.45, "back").to(TCA0 + 0.1, 0.80, 0.45, "back").to(T30, 0.775, 0.45, "back").to(TLESS + 0.1, 0.785, 0.35, "back")
FAT4 = Track(0.78).to(T40 + 0.1, 0.745, 0.45, "back").to(TSTATE + 0.1, 0.72, 0.45, "back")
for _t, _f in zip(TACC, (0.80, 0.775, 0.755, 0.72)): FAT4.to(_t + 0.03, _f, 0.3, "back")
FAT5 = Track(0.80)
KNOCK = BC(W1X, W1Y, W1S, MB1X - 104 * MB1S + 6, GY - 212 * MB1S); KNOCK2 = (KNOCK[0] - 26, KNOCK[1] + 6)
A = Actor("think", (0.95, -0.6))
A.cut(0.0, "think", (0.95, -0.55), 0.3, 0.2, REST_L, KNOCK)
A.arms(0.0, R=KNOCK2, dur=0.12, ez="io", arc=0.0); A.arms(0.12, R=KNOCK, dur=0.08, ez="in", arc=0.0); A.arms(0.24, R=KNOCK2, dur=0.12, ez="io", arc=0.0); A.arms(0.36, R=KNOCK, dur=0.08, ez="in", arc=0.0)
A.kick("tab", 0.08, 2.5); A.kick("tab", 0.38, 2.5); A.arms(0.8, R=REST_R, dur=0.45, lead="R")
for _i in range(5): A.look.to(0.75 + 0.42 * _i, (0.9, -0.7 + 0.05 * (_i % 2)), 0.12, "out"); A.kick("tab", 0.75 + 0.42 * _i, 1.2)
A.face(1.0, "neutral", 0.3, br=0.4); A.look.to(TSAME - 0.1, (0.97, -0.35), 0.14, "out"); A.face(TSAME + 0.1, "think", 0.25); A.look.to(TEVERY + 0.05, (0.99, -0.45), 0.12, "out"); A.kick("sq", TEVERY + 0.1, 0.8)
A.look.to(TNEXT, (0.99, -0.25), 0.12, "out"); A.face(TNEXT + 0.15, "surprised", 0.2, br=0.5); A.kick("tab", TSTUB, 2.5)
A.pdirR.to(TADDR - 0.6, -40.0, 0.01); A.arms(TADDR - 0.5, R=(240, -260), dur=0.4, lead="R"); A.gesture(TADDR - 0.35, "pointR", 1.0); A.look.to(TADDR - 0.05, (0.95, -0.85), 0.14, "out"); A.kick("sq", TADDR + 0.05, 1.0).kick("lift", TADDR + 0.05, -5)
A.face(TADDR + 0.2, "worried", 0.25, br=0.6); A.gesture(TFLAG1 + 0.3, "pointR", 0.0, 0.2); A.arms(TFLAG1 + 0.4, R=REST_R, dur=0.45, lead="R"); A.look.to(TFLAG1 + 0.5, (0.2, 0.05), 0.3, "io")
# the map
A.cut(CUT[1], "neutral", (0.95, -0.3), 0.35, 0.0)
A.look.to(TMAP0 + 0.1, (0.99, -0.75), 0.4, "io"); A.face(TMAP0 + 0.3, "think", 0.3); A.look.to(TNINE, (0.99, -0.35), 0.14, "out"); A.kick("tab", TNINE + 0.3, 3)
A.face(TZERO + 0.05, "joy", 0.22); A.kick("sq", TZERO + 0.05, 1.2).kick("lift", TZERO + 0.05, -6); A.arms(TZERO + 0.05, L=(-150, -396), R=(150, -396), dur=0.4, ez="out")
A.arms(TDONT + 0.6, L=REST_L, R=REST_R, dur=0.45); A.face(TDONT + 0.5, "happy", 0.3)
A.look.to(TTX - 0.03, (0.99, 0.55), 0.14, "out"); A.kick("tab", TTX + 0.1, 3); A.pdirR.to(TTX - 0.3, 10.0, 0.01); A.arms(TTX - 0.2, R=(250, -200), dur=0.4, lead="R"); A.gesture(TTX, "pointR", 1.0)
A.gesture(TCOLL + 0.1, "pointR", 0.0, 0.2); A.arms(TCOLL + 0.2, R=REST_R, dur=0.45, lead="R"); A.face(TCOLL, "think", 0.3); A.look.to(TSALES, (0.99, 0.7), 0.12, "out"); A.kick("sq", TSALES + 0.3, 0.7); A.face(TSALES + 0.3, "neutral", 0.3, br=0.4)
A.look.to(TCUTW, (0.99, -0.3), 0.14, "out"); A.look.to(TCUTW + 0.12, (0.99, -0.55), 0.5, "io"); A.face(TCUTW + 0.15, "surprised", 0.2, br=0.5); A.kick("sq", TCUTW + 0.4, 1.0).kick("lift", TCUTW + 0.4, -5); A.face(TCUTW + 0.8, "worried", 0.3)
A.arms(TCUTW + 0.3, L=(-140, -166), R=(140, -166), dur=0.4); A.arms(TEACH + 0.3, L=REST_L, R=REST_R, dur=0.45); A.look.to(TRULES, (0.99, -0.8), 0.14, "out"); A.face(TRULES + 0.15, "think", 0.3); A.kick("tab", TRULES + 0.2, 3)
# two rule books
A.cut(CUT[2], "think", (0.9, -0.6), 0.35, 0.0)
A.look.to(TIL0 + 0.15, (0.99, -0.35), 0.5, "io"); A.look.to(TFLAT, (0.99, -0.55), 0.14, "out"); A.kick("tab", TFLAT + 0.3, 3); A.face(TFLAT + 0.2, "neutral", 0.3, br=0.5)
A.look.to(TNEAR - 0.03, (0.95, -0.25), 0.14, "out"); A.look.to(TEVD, (0.99, -0.35), 0.6, "io"); A.kick("sq", TNEAR + 0.1, 0.6)
A.look.to(TTHIS7 - 0.1, (0.3, 0.8), 0.14, "out"); A.arms(TTHIS7 - 0.15, L=(-120, -330), R=(120, -330), dur=0.4); A.kick("sq", TTHIS7 + 0.25, 1.0).kick("lift", TTHIS7 + 0.25, -6); A.face(TTHIS7, "happy", 0.25)
A.look.to(T50 - 0.05, (0.99, -0.6), 0.14, "out"); A.face(T50 + 0.05, "surprised", 0.16); A.kick("sq", T50, -1.2).kick("lift", T50, -7).kick("sway", T50, 3); A.arms(T50 + 0.05, L=(-236, -200), R=(236, -210), dur=0.2, ez="out")
A.arms(T50 + 0.6, L=(-140, -166), R=(140, -166), dur=0.4); A.face(T50 + 0.6, "worried", 0.3, br=0.8)
A.arms(TCA0 - 0.2, L=REST_L, R=REST_R, dur=0.45); A.look.to(TCA0, (0.99, 0.25), 0.14, "out"); A.kick("sq", TCA0 + 0.1, 1.0).kick("lift", TCA0 + 0.1, -4); A.face(TCA0 + 0.15, "happy", 0.3)
A.look.to(TSTAIRS, (0.99, 0.45), 0.14, "out"); A.look.to(TSTAIRS + 0.1, (0.99, 0.15), 0.6, "io"); A.face(TFEDS, "aha", 0.25); A.kick("sq", TFEDS, 1.6); A.kick("sq", TFEDS + 0.55, 1.4).kick("tab", TFEDS + 0.55, 4)
A.arms(TFEDS + 0.05, L=(-150, -396), R=(150, -396), dur=0.25, ez="out"); A.arms(TFEDS + 0.6, L=REST_L, R=REST_R, dur=0.45)
A.look.to(TTOPC, (0.99, 0.0), 0.14, "out"); A.turn.to(TTOPC, 0.5, 0.35); A.pdirR.to(TTOPC - 0.2, -15.0, 0.01); A.arms(TTOPC - 0.1, R=(255, -250), dur=0.4, lead="R"); A.gesture(TTOPC + 0.1, "pointR", 1.0); A.kick("sq", TTOPC + 0.3, 1.3).kick("lift", TTOPC + 0.3, -7); A.gesture(T12 - 0.05, "pointR", 0.0, 0.15)
A.face(T12, "surprised", 0.18, br=0.7); A.kick("sq", T12 + 0.05, 1.2).kick("lift", T12 + 0.05, -6); A.arms(T12 + 0.05, L=(-140, -166), R=(140, -166), dur=0.4)
A.face(T12 + 0.7, "worried", 0.3, br=0.8); A.tremble.to(T12 + 0.2, 0.8, 0.2); A.tremble.to(T12 + 0.9, 0.0, 0.2)
A.arms(TSTOPS - 0.2, L=REST_L, R=REST_R, dur=0.4); A.look.to(TSTOPS, (0.99, 0.2), 0.14, "out"); A.turn.to(TSTOPS, 0.35, 0.3); A.face(TSTOPS + 0.1, "think", 0.3); A.kick("tab", TSTOPS + 0.4, 3); A.look.to(TSIX, (0.99, 0.35), 0.12, "out")
A.pdirR.to(TSTEP9 - 0.3, 20.0, 0.01); A.arms(TSTEP9 - 0.2, R=(250, -220), dur=0.4, lead="R"); A.gesture(TSTEP9, "pointR", 1.0); A.kick("sq", TSTEP9 + 0.2, 0.8); A.gesture(T30 - 0.25, "pointR", 0.0, 0.2); A.arms(T30 - 0.15, R=REST_R, dur=0.4, lead="R")
A.look.to(T30 - 0.05, (0.97, -0.1), 0.14, "out"); A.kick("sq", T30, -1.0).kick("lift", T30, -5); A.face(T30 + 0.05, "surprised", 0.16)
A.look.to(TLESS, (0.97, -0.5), 0.14, "out"); A.look.to(TLESS + 0.1, (0.99, 0.3), 0.5, "io"); A.face(TLESS + 0.3, "joy", 0.22); A.kick("sq", TLESS + 0.45, 1.2).kick("lift", TLESS + 0.45, -6)
A.pdirR.to(TLESS, 0.0, 0.01); A.arms(TLESS + 0.35, R=(230, -250), dur=0.35, ez="out", lead="R"); A.gesture(TLESS + 0.5, "thumbR", 1.0)
# the city
A.cut(CUT[3], "neutral", (0.95, -0.4), 0.3, 0.0)
A.look.to(TNY, (0.97, -0.55), 0.14, "out"); A.kick("tab", TNY + 0.1, 3); A.face(TNY + 0.2, "think", 0.3)
A.look.to(TONE - 0.05, (0.99, -0.95), 0.12, "out"); A.look.to(TONE + 0.05, (0.99, -0.1), 0.3, "in"); A.face(TONE + 0.3, "surprised", 0.16); A.kick("sq", TONE + 0.32, -1.3).kick("lift", TONE + 0.32, -8).kick("sway", TONE + 0.32, 4)
A.arms(TONE + 0.33, L=(-236, -200), R=(236, -210), dur=0.2, ez="out"); A.arms(TONE + 0.9, L=REST_L, R=REST_R, dur=0.45); A.face(TCITY + 0.2, "worried", 0.3, br=0.6); A.look.to(TCITY, (0.99, -0.35), 0.12, "out"); A.kick("tab", TCITY + 0.1, 3)
A.look.to(TNYC, (0.6, -0.6), 0.12, "out"); A.look.to(TNYC + 0.2, (0.99, -0.45), 0.35, "io")
A.look.to(T40 - 0.35, (0.7, -0.2), 0.1, "out"); A.look.to(T40 - 0.2, (0.99, -0.4), 0.4, "io"); A.kick("sq", T40 - 0.33, -1.2).kick("lift", T40 - 0.33, -8).kick("sway", T40 - 0.33, 4); A.face(T40 - 0.3, "surprised", 0.12)
A.arms(T40 - 0.3, L=(-236, -200), R=(236, -210), dur=0.2, ez="out"); A.face(T40 + 0.4, "worried", 0.25, br=0.8); A.arms(T40 + 0.4, L=(-140, -166), R=(140, -166), dur=0.4)
A.look.to(TSTATE - 0.3, (0.9, -0.35), 0.12, "out"); A.kick("sq", TSTATE - 0.28, -1.0).kick("lift", TSTATE - 0.28, -6).kick("sway", TSTATE - 0.28, -3); A.face(TSTATE + 0.3, "worried", 0.25, br=1.0)
A.look.to(TN0 - 0.05, (0.97, -0.75), 0.14, "out"); A.look.to(TN0 + 0.1, (0.99, -0.7), TN1 - TN0, "io"); A.face(TN1 - 0.1, "surprised", 0.2, br=0.5); A.look.to(TL0 + 0.05, (0.99, -0.3), 0.14, "out")
A.look.to(TL1 + 0.3, (0.0, 0.05), 0.14, "out"); A.turn.to(TL1 + 0.32, 0.0, 0.4); A.arms(TL1 + 0.3, L=(-232, -150), R=(232, -150), dur=0.4); A.face(TL1 + 0.35, "worried", 0.25, br=0.8); A.kick("sq", TL1 + 0.4, 0.9)
A.arms(TACC[0] - 0.3, L=REST_L, R=REST_R, dur=0.35)
for _i, (_t, _f) in enumerate(zip(TACC, ("joy", "happy", "worried", "worried"))):
    A.look.to(_t - 0.02, (0.95, -0.6), 0.1, "out"); A.kick("sq", _t + 0.03, 1.4 if _i in (0, 1) else -1.4).kick("tab", _t + 0.03, 3); A.face(_t + 0.05, _f, 0.18, br=(0.9 if _i == 3 else 0.0))
A.look.to(TACC[3] + 0.4, (0.0, 0.05), 0.14, "out"); A.turn.to(TACC[3] + 0.4, 0.0, 0.3)
# back home
A.cut(CUT[4], "neutral", (-0.9, -0.5), -0.35, 0.0)
A.look.to(TTXH + 0.05, (-0.95, -0.6), 0.14, "out"); A.face(TTXH + 0.2, "happy", 0.3); A.kick("tab", TTXH + 0.1, 3); A.look.to(TCARD + 0.3, (0.95, -0.3), 0.14, "out"); A.turn.to(TCARD + 0.3, 0.4, 0.35)
TADR5 = WT("c14", "address") - 0.1
A.look.to(TADR5 - 0.05, (-0.95, -0.45), 0.14, "out"); A.turn.to(TADR5, -0.45, 0.3); A.pdirL.to(TADR5 - 0.3, 190.0, 0.01); A.arms(TADR5 - 0.2, L=(-255, -235), dur=0.4); A.gesture(TADR5, "pointL", 1.0); A.kick("sq", TADR5 + 0.2, 0.8)
A.kick("sq", TTEXAS + 0.1, 0.9); A.gesture(TTEXAS + 0.5, "pointL", 0.0, 0.2); A.arms(TTEXAS + 0.6, L=REST_L, dur=0.45)
A.look.to(TLINE - 0.03, (0.97, -0.35), 0.14, "out"); A.turn.to(TLINE, 0.4, 0.3); A.face(TLINE + 0.1, "think", 0.25)
A.look.to(TZ2, (0.99, -0.4), 0.12, "out"); A.face(TZ2 + 0.08, "joy", 0.2); A.kick("sq", TZ2 + 0.05, 1.4).kick("lift", TZ2 + 0.05, -7); A.arms(TZ2 + 0.05, L=(-150, -396), R=(150, -396), dur=0.4, ez="out")
A.arms(TNX - 0.5, L=REST_L, R=REST_R, dur=0.45); A.face(TNX - 0.3, "think", 0.3)
FOLD = BC(W5X, W5Y, W5S, ST5[0] + 30, ST5[1] + 330); FOLD2 = BC(W5X, W5Y, W5S, ST5[0] + 40, ST5[1] + 330 + 210)
A.look.to(TNX, (0.97, 0.3), 0.14, "out"); A.arms(TNX, R=FOLD, dur=0.45, lead="R", arc=0.04); A.kick("tab", TNX + 0.45, 2.5)
A.arms(TUNF, R=FOLD2, dur=0.5, ez="out", arc=0.0, lead="R"); A.look.to(TUNF + 0.1, (0.99, 0.55), 0.4, "io"); A.face(TUNF + 0.3, "surprised", 0.2, br=0.6); A.kick("sq", TUNF + 0.5, 0.8)
A.face(TDONE + 0.1, "worried", 0.3, br=0.7); A.look.to(TDONE + 0.6, (0.0, 0.05), 0.14, "out"); A.turn.to(TDONE + 0.65, 0.0, 0.4); A.kick("sq", TDONE + 0.7, 0.8)
A.blinks = [1.4, TSAME + 0.5, TNEXT + 0.6, TFLAG1 + 0.7, CUT[1] + 0.5, TNINE + 0.9, TDONT + 0.8, TTX + 0.6, TCOLL + 0.7, TSALES + 0.8, TCUTW + 1.1, TRULES + 0.6,
            CUT[2] + 0.4, TFLAT + 0.8, T495 + 0.6, TEVD + 0.8, T50 + 1.0, TCA0 + 0.6, TFEDS + 0.5, T12 + 1.2, TSTOPS + 0.6, T30 + 0.6, TLESS + 0.9,
            CUT[3] + 0.4, TONE + 1.1, TNYC + 0.5, T40 + 0.9, TSTATE + 0.7, TN1 + 0.3, TL1 + 0.7, TACC[1] + 0.2, TACC[3] + 0.6,
            CUT[4] + 0.6, TTEXAS + 0.5, TLINE + 0.5, TZ2 + 0.8, TNX + 0.5, TUNF + 0.9, TDONE + 0.9]

SCENES = [s_address, s_map, s_rules, s_city, s_home]
ZOOM = [(1.0, W / 2, 560), (1.0, W / 2, 560), (1.0, W / 2, 560), (1.0, W / 2, 560), (1.0, W / 2, 560)]
CHIPS = [(0.3, CS("c2") - 0.1, "Federal income tax this week ≈ $92 (ch. 5): one set of IRS rules for every state"),
         (CS("c2"), CUT[1] - 0.05, "State income tax: each state that taxes wages sets its own rates and rules"),
         (CS("c3"), CS("c4") - 0.1, "Tax Foundation (state laws, 1 Jan 2026): no income tax in AK FL NV NH SD TN TX WY · WA: capital gains only"),
         (CS("c4"), CS("c5") - 0.1, "Texas Comptroller (1 Oct 2026): sales tax = 59% of all state tax collections"),
         (CS("c5"), CUT[2] - 0.05, "Tax Foundation 2026: 41 states tax wages · 15 with one flat rate, 26 with stairs"),
         (CS("c6"), T50 - 0.1, "Illinois Dept. of Revenue, IL-700-T 2026: 4.95% · exemption $2,925 a year"),
         (T50, CS("c8") - 0.1, f"exact: 4.95% × (${FEDW:,.2f} − $2,925 ÷ 52) = ${IL:.2f} · 2027 tables not out yet"),
         (CS("c8"), CS("c9") - 0.1, "California FTB (Oct 2026): 2026 rates, single, 1% … 12.3% · standard deduction $5,900"),
         (CS("c9"), T30 - 0.1, f"≈ $60K a year − $5,900 = ${CA_TI:,.0f}: inside the 6% step ($42,861–$59,498)"),
         (T30, CUT[3] - 0.05, f"exact: ${CAW:.2f} withheld (CA EDD 2026, 1 allowance) · income tax only, not CA SDI"),
         (CS("c11"), T40 - 0.1, "NY Tax Dept, NYS-50-T-NYC: New York City tax is withheld from city residents' pay"),
         (T40, CS("c13") - 0.1, f"exact: ${NYCW:.2f} withheld (NYS-50-T-NYC 1/26, 1 allowance) · plus New York State tax"),
         (CS("c13"), CUT[4] - 0.05, f"Same paycheck · TX $0 · CA ${CAW:.2f} · IL ${IL:.2f} · NYC ${NYCW:.2f} + NY state"),
         (CS("c14"), CS("c15") - 0.1, "Texas: no state income tax on wages · this video's example keeps the state line at $0"),
         (CS("c15"), DUR - 0.4, "Sources: IL DOR · CA FTB and EDD · NY Tax Dept · Texas Comptroller · Tax Foundation · opened 3 Dec 2026")]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    P_(0.08, "thud"); P_(0.38, "thud"); [P_(x, "tick") for x in np.arange(0.7, TADDR - 0.1, 0.405)]; P_(TEVERY, "thud"); P_(TNEXT, "zip"); P_(TSTUB, "tick"); P_(TADDR, "step"); P_(TADDR + 0.1, "tick"); P_(TFLAG1, "pop"); P_(TADDR + 0.1, "zip")
    P_(TMAP0, "zip"); [P_(TMAP0 + 0.12 * i, "tick") for i in range(1, 4)]; [P_(NINE_T[s] + 0.08, "tick") for s in sorted(NINE_T)[::2]]; P_(TNINE + 0.75, "thud"); P_(TZERO, "sparkle"); P_(TZERO + 0.05, "step"); P_(TDONT, "zip")
    P_(TTX); P_(TTX + 0.1, "step"); P_(TSALES, "zip"); P_(TSALES + 0.3, "tick"); P_(TCUTW, "whoosh"); [P_(TCUTW + 0.15 * i, "tick") for i in range(1, 4)]; P_(TCUTW + 0.4, "step"); P_(TRULES); P_(TRULES + 0.12)
    P_(TIL0); P_(TIL0 + 0.1, "zip"); [P_(TIL0 + 0.25 + 0.15 * i, "tick") for i in range(3)]; P_(TFLAT, "whoosh"); P_(TFLAT + 0.5, "thud"); P_(T495, "thud"); P_(TNEAR, "pop"); P_(TEVD - 0.1, "zip"); P_(TEVD + 0.6, "tick")
    P_(T50, "thud"); P_(T50 + 0.05, "step"); P_(T50 + 0.6, "tick")
    P_(TCA0); P_(TCA0 + 0.1, "zip"); P_(TCA0 + 0.15, "step"); [P_(TSTAIRS + 0.13 * j, "tick") for j in range(4)]; P_(TSTAIRS + 0.55, "thud"); P_(TFEDS + 0.1, "step"); P_(TTOPC, "zip"); P_(T12, "thud"); P_(T12 + 0.05, "step")
    P_(TSTOPS, "pop"); P_(TSTOPS + 0.4, "tick"); P_(TSIX, "sparkle"); P_(T30, "thud"); P_(T30 + 0.02, "step"); P_(TLESS, "whoosh"); P_(TLESS + 0.5, "thud"); P_(TLESS + 0.45, "sparkle")
    P_(TNY, "tick"); P_(TONE, "whoosh"); P_(TONE + 0.32, "thud"); P_(TCITY, "tick"); P_(TCITY + 0.1, "zip"); P_(TNYC, "step"); P_(T40 - 0.35, "whoosh"); P_(T40 + 0.1, "thud"); P_(T40 + 0.15, "pop"); P_(TSTATE - 0.3, "whoosh"); P_(TSTATE + 0.1, "thud")
    P_(TP0, "whoosh"); [P_(TN0 + (TN1 - TN0) * i / 4, "tick") for i in range(4)]; [P_(TL0 + (TL1 - TL0) * i / 3, "tick") for i in range(3)]; P_(TL1 + 0.4, "step")
    for x in TACC: P_(x, "tick"); P_(x + 0.05, "step")
    P_(TTXH, "tick"); P_(TCARD, "whoosh"); P_(TCARD + 0.5, "step"); P_(TTEXAS + 0.1, "pop"); P_(TLINE, "zip"); P_(TZ2, "thud"); P_(TZ2 + 0.05, "sparkle"); P_(TZ2 + 0.2)
    P_(TNX + 0.45, "step"); P_(TUNF, "zip"); P_(TUNF + 0.5, "thud"); P_(TDONE + 0.1, "tick")
    return E_

if __name__ == "__main__": film.cli(events)
