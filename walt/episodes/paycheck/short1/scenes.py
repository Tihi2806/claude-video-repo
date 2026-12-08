"""Round, estimated figures on screen (6.12.2026; made from the approved short1.py v4 by patch_r_short1.py).
Walt Short #1, "Payday weigh-in" (The Anatomy of a Paycheck), 9:16, 60 fps, voice D @ 0.95 (CEO 2.12. 23:21), Shorts tempo (cold open v2: quick moves,
several things at once, 0.25 s sentence gaps), Walt v1.5 (gloves) driven by anim15.Actor.
Own plot: on payday Walt steps on a scale that reads $1,232; three hands get there first and take their cuts (the display rolls down and Walt
slims with each one), he steps off $198.85 lighter; the year is $10,340; the hands turn out to be his employer's, and the money goes to the
IRS in an envelope; the scale prints the weigh-in ticket, which is his pay stub, in very small print (Walt reads it with his magnifying glass).
Figures: the cold open's set (BLS USDL-26-1604, SSA, IRS Topic 751, IRS IR-2026-133), checked 2.12.2026; IRS Pub. 15 / "Depositing and
reporting employment taxes" for "the employer holds it back and sends it on".
v4 (review 3.12.): the title is acted out -- the three hands peek in at the frame edges and duck out just before Walt looks their way
("you never see"), then creep in behind his shut eyes; nothing stands still for more than about 1 s. Sleeves start inside the EMPLOYER box.
v2 (CEO 2.12. 23:21): the Short opens with its title, said by the narrator and on screen ("Where $199 of a Typical Paycheck Goes"),
before the story starts; the camera starts wide (z 0.88) and pushes in when the story begins.
usage: python3 short1.py test T1 T2 ... | full T | chunk I N out.mp4 | events | n | cuts"""
import json, math, os, subprocess, sys
import numpy as np
from waltkit.scene import *
film = Film(__file__, layout="short", tail=None)                                     # 9:16; CUES / SCRIPT from the environment, as before
WT, CS, CE, DUR = film.timing(); FPS = film.FPS
VW, VH = film.VW, film.VH

GROSS = 1232.00; TAX_YR = 0.10 * 12800 + 0.12 * (GROSS * 52 - 16600 - 12800)
FED, SS, MED = round(TAX_YR / 52, 2), round(GROSS * 0.062, 2), round(GROSS * 0.0145, 2); NET = round(GROSS - FED - SS - MED, 2); GAP = round(GROSS - NET, 2)
assert (FED, SS, MED, NET, GAP) == (104.61, 76.38, 17.86, 1033.15, 198.85) and round(GAP * 52) == 10340
# what the screen rounds to; the rounded readings still add up, and the year is "over ten thousand"
assert (round(SS), round(MED), round(FED), round(NET), round(GAP)) == (76, 18, 105, 1033, 199) and (round(GROSS - SS), round(GROSS - SS - MED)) == (1156, 1138) and 1232 - 76 == 1156 and 1156 - 18 == 1138 and 1138 - 105 == 1033
assert round(GAP * 52, -2) == 10300 and GAP * 52 > 10000 and round(GAP, -2) == 200

GYF, PLAT_Y = 1240, 1170
LIT = {TEAL: "#7CCFC9", GOLD: "#F2C55C", CORAL: "#F28B72"}                    # brighter tints for text on the dark display                                                        # floor line; top of the scale's platform
CUT = [0.0, CS("c9") - 0.15, CS("c11") - 0.15, DUR]                             # scale set · employer · scale set (the ticket)
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])

# ------------------------------------------------------------------ beats (all from the voice)
T_LAND = 0.0
G1, G2, G3 = WT("c3", "social") + 0.15, WT("c4", "medicare") + 0.1, WT("c5", "federal") + 0.12          # the three grabs
TBITE = WT("c5", "biggest"); THOP0 = CS("c6") + 0.1; THOP1 = THOP0 + 0.45
TYEAR0, TTEN = CS("c7"), WT("c7", "ten"); TAG = WT("c8", "state") - 0.12
TSTAMP = WT("c9", "it"); TENV = CS("c10") + 0.05; TIN = [WT("c10", "holds") - 0.05 + 0.25 * k for k in range(3)]; TFLAP = TIN[2] + 0.3; TFLY = WT("c10", "sends")
TPRINT0, TPRINT1 = CS("c11") + 0.05, WT("c11", "stub") + 0.1; TGLASS = CS("c12") - 0.05; TEND = CE("c12") + 0.15
VALS = [(T_LAND, GROSS), (G1 + 0.05, GROSS - SS), (G2 + 0.05, GROSS - SS - MED), (G3 + 0.05, NET)]
def money(t):
    v = 0.0
    for i, (t0, val) in enumerate(VALS):
        if t >= t0:
            prev = VALS[i - 1][1] if i else 0.35 * GROSS; d = 1.5 if i == 0 else 0.35; v = prev + (val - prev) * E("out", (t - t0) / d)
    return v
def tq(t): return math.floor(t * 20 + 0.5) / 20                                 # the display refreshes 20x a second, between frames: digits stay sharp under motion blur
def body_money(t): return GROSS if t < G1 else money(t)                        # he arrives full; the cuts slim him
def fat_of(m): return 1.10 - 2.0 * (1 - m / GROSS)                               # body = chart (exaggerated x2 so the change reads)

# ------------------------------------------------------------------ Walt's acting
A = Actor("joy", (0.05, -1.0), (-200, -380), (200, -380))
A.cut(0.0, "joy", (0.05, -1.0), 0.0, 0.0, (-200, -380), (200, -380))
A.arms(0.02, (-196, -76), (196, -76), 0.3, "out", 0.04).kick("sq", 0.0, 1.6).kick("lift", 0.0, -9).kick("tab", 0.0, 5)
A.face(1.25, "happy", 0.25); A.look.to(1.25, (0.1, -1.0), 0.15, "out")
TN, TY, TH = WT("c0", "two"), WT("c0", "your"), WT("c0", "here")              # v4: the title is acted out -- "you never see" it
A.look.to(TN + 0.6, (-0.95, -0.05), 0.12, "out"); A.turn.to(TN + 0.66, -0.45, 0.35); A.face(TN + 0.6, "neutral", 0.2, br=0.55)
A.look.to(TY + 0.3, (0.95, -0.05), 0.12, "out"); A.turn.to(TY + 0.36, 0.45, 0.35); A.face(TY + 0.3, "think", 0.2)
A.look.to(TY + 0.95, (-0.95, 0.0), 0.12, "out"); A.turn.to(TY + 1.0, -0.45, 0.3)
A.look.to(TH + 0.4, (0.0, 0.05), 0.14, "out"); A.turn.to(TH + 0.45, 0.0, 0.35); A.face(TH + 0.45, "happy", 0.25)
A.arms(TH + 0.45, (-218, -128), (218, -128), 0.2, "out"); A.arms(TH + 0.8, (-196, -76), (196, -76), 0.3)                    # a small shrug: nothing there
A.look.to(CS("c1") - 0.05, (0.1, -1.0), 0.15, "out"); A.face(CE("c1") - 1.15, "joy", 0.2)                                   # proud, eyes shut, while they creep in
A.arms(WT("c1", "twelve") + 0.1, R=(236, -300), dur=0.35, lead="R"); A.gesture(WT("c1", "twelve") + 0.25, "thumbR")                 # proud thumb up
A.arms(CS("c2") + 0.05, R=(196, -76), dur=0.25, lead="R"); A.gesture(CS("c2") + 0.02, "thumbR", 0.0, 0.15)
A.face(CS("c2") + 0.06, "surprised", 0.12); A.look.to(CS("c2") + 0.06, (-0.95, 0.0), 0.12, "out"); A.look.to(CS("c2") + 0.3, (0.95, -0.1), 0.12, "out"); A.look.to(CS("c2") + 0.5, (0.85, 0.35), 0.12, "out")
A.face(CS("c2") + 0.75, "worried", 0.3); A.look.to(G1 - 0.3, (-0.95, -0.05), 0.12, "out"); A.tremble.to(CS("c2") + 0.6, 0.3, 0.3)
for g, side, k_ in ((G1, -1, 1.2), (G2, 1, 0.7), (G3, 1, 1.7)):                                      # every grab: flinch, eyes follow the hand, back to the display
    A.kick("sq", g, k_).kick("lift", g, -8 * k_).kick("sway", g, 6 * side * k_).kick("tab", g, 4 * k_)
    A.face(g, "surprised", 0.1); A.face(g + 0.3, "worried", 0.25); A.look.to(g + 0.05, (0.95 * side, 0.05), 0.12, "out"); A.look.to(g + 0.8, (0.05, -1.0), 0.15, "out")
A.look.to(G2 - 0.25, (0.95, -0.05), 0.12, "out"); A.look.to(G3 - 0.25, (0.85, 0.35), 0.12, "out")
A.arms(TBITE, (-140, -166), (140, -166), 0.3, "io", 0.08); A.brow.to(TBITE, 0.8, 0.3)                                     # "the biggest bite": hands to cheeks
A.arms(THOP0 - 0.05, (-210, -200), (210, -200), 0.25, "out"); A.brow.to(THOP0, 0.0, 0.3); A.tremble.to(THOP0, 0.0, 0.2)   # the hop off the scale
A.arms(THOP1, (-196, -76), (196, -76), 0.3, "out"); A.kick("sq", THOP1, 1.5).kick("lift", THOP1, -10).kick("tab", THOP1, 6)
A.face(THOP1 + 0.05, "neutral", 0.25); A.look.to(THOP1 + 0.1, (0.0, 0.9), 0.15, "out"); A.look.to(WT("c6", "lighter") - 0.05, (0.0, 0.08), 0.15, "out")
A.look.to(TYEAR0 + 0.02, (0.55, -0.95), 0.14, "out"); A.face(TYEAR0 + 0.05, "worried", 0.25)
A.face(TTEN, "surprised", 0.12); A.brow.to(TTEN, 1.0, 0.2); A.arms(TTEN, (-250, -460), (250, -460), 0.25, "back", 0.05, 0.03); A.kick("sq", TTEN, -1.3).kick("lift", TTEN, 9)
A.arms(TTEN + 0.95, (-196, -76), (196, -76), 0.4); A.face(TTEN + 0.95, "worried", 0.3); A.brow.to(TTEN + 0.95, 0.4, 0.3); A.tremble.to(TTEN + 0.95, 0.3, 0.3)
A.kick("sq", TAG, 0.8).kick("sway", TAG, -4); A.look.to(TAG + 0.04, (0.75, -0.85), 0.12, "out")
# employer: Walt at the left watches the three hands, the stamp, the envelope; a small sad wave as it leaves
A.cut(CUT[1], "neutral", (0.9, -0.35), 0.45, 0.0); A.face(CS("c9") + 0.05, "think", 0.25)
A.face(TSTAMP, "surprised", 0.1); A.face(TSTAMP + 0.35, "neutral", 0.25); A.look.to(TENV, (0.75, -0.95), 0.14, "out")
A.look.to(TFLY + 0.05, (0.95, -1.0), 0.12, "out"); A.face(TFLY + 0.1, "worried", 0.25); A.arms(TFLY + 0.2, R=(205, -330), dur=0.25, ez="out", lead="R")
A.arms(CE("c10") + 0.1, R=(196, -76), dur=0.3, lead="R")
WAVE = (TFLY + 0.45, CE("c10") + 0.1)
# the ticket: back on the scale, reads the print, magnifying glass in the left hand
A.cut(CUT[2], "neutral", (-0.95, -0.2), -0.45, 0.0)
for k_ in range(5): A.look.to(TPRINT0 + 0.15 + 0.3 * k_, (-0.95, -0.35 + 0.15 * k_), 0.12, "out")
A.face(WT("c11", "printed"), "aha", 0.25); A.face(TPRINT1 + 0.1, "neutral", 0.25)
LENS = (320.0, 760.0, 150.0)                                                    # lens centre and radius (screen), over the federal line
HAND_S = (LENS[0] + (LENS[2] + 60) * 0.7071, LENS[1] + (LENS[2] + 60) * 0.7071)
WALT_F = (700.0, PLAT_Y); HAND_B = (HAND_S[0] - WALT_F[0], HAND_S[1] - (WALT_F[1] - LEG1))
A.arms(TGLASS, L=HAND_B, dur=0.3, ez="out", arc=0.08); A.face(TGLASS + 0.2, "think", 0.25); A.look.to(TGLASS + 0.15, (-0.95, -0.25), 0.12, "out")
A.look.to(TEND + 0.1, (0.0, 0.05), 0.15, "out"); A.turn.to(TEND + 0.15, 0.0, 0.4); A.face(TEND + 0.2, "smug", 0.3)
A.blinks = [TN + 0.52, TY + 0.22, TH + 0.33, G1 + 1.0, G2 + 0.75, THOP1 + 0.5, TTEN + 1.25, CUT[1] + 0.3, TSTAMP + 0.02, TFLY - 0.25, CUT[2] + 0.35, TPRINT1 + 0.2, TEND + 0.6]

def walt_xy(t):
    if t < CUT[1]:
        if t < THOP0: return 540.0, PLAT_Y
        if t < THOP1: u = E("io", (t - THOP0) / (THOP1 - THOP0)); return 540 + (250 - 540) * u, PLAT_Y + (GYF - PLAT_Y) * u - 85 * math.sin(math.pi * u)
        return 250.0, float(GYF)
    if t < CUT[2]: return 212.0, float(GYF)
    return WALT_F

# ------------------------------------------------------------------ drawing kit for this film
def ground9(c, gy=GYF):                                                         # wide margins: the camera also zooms out
    c.drawRect(R(-500, -500, VW + 500, gy), F(CREAM))
    for x in range(-510, VW + 520, 60): c.drawLine(x, -500, x, gy, S(GRID, 2))
    for y in range(-520, gy, 60): c.drawLine(-500, y, VW + 500, y, S(GRID, 2))
    c.drawRect(R(-500, gy, VW + 500, VH + 600), F(FLOOR)); c.drawLine(-500, gy, VW + 500, gy, S(NAVY, 6))

def taker(c, base, tip, col, bend=0.0, w=46, grip=0.0, bill_sc=0.0, band=CORAL):
    """a sleeve from an off-screen base to a gloved hand at tip (as waltlib.arm), holding one bill of size bill_sc (0 = none)"""
    bx, by = base; tx, ty = tip; dx, dy = tx - bx, ty - by; n = math.hypot(dx, dy) + 1e-6
    ctrl = ((bx + tx) / 2 - dy / n * bend, (by + ty) / 2 + dx / n * bend)
    ux, uy = tx - ctrl[0], ty - ctrl[1]; m = math.hypot(ux, uy) + 1e-6; ux, uy = ux / m, uy / m
    p = skia.Path(); p.moveTo(bx, by); p.quadTo(ctrl[0], ctrl[1], tx - ux * 30, ty - uy * 30)
    c.drawPath(p, S(NAVY, w + 14)); c.drawPath(p, S(col, w))
    cx_, cy_ = tx - ux * 40, ty - uy * 40; c.drawLine(cx_ - uy * 34, cy_ + ux * 34, cx_ + uy * 34, cy_ - ux * 34, S(NAVY, 30)); c.drawLine(cx_ - uy * 30, cy_ + ux * 30, cx_ + uy * 30, cy_ - ux * 30, S(CREAM, 16))
    c.save(); c.translate(tx, ty); c.rotate(math.degrees(math.atan2(uy, ux)))
    if bill_sc > 0: bill(c, 40 + 12 * bill_sc, -4, 78, bill_sc, band=band)
    L = 14 + 40 * (1 - grip); fing = [(-20, L), (0, L), (20, L)]
    for off, ln in fing: c.drawLine(16, off, 16 + ln, off * 1.08, S(NAVY, 30))
    c.drawLine(-4, -28, 12, -48, S(NAVY, 30)); c.drawCircle(0, 0, 38, F(WHITE)); c.drawCircle(0, 0, 38, S(NAVY, 7))
    for off, ln in fing: c.drawLine(10, off, 16 + ln, off * 1.08, S(WHITE, 16))
    c.drawLine(-2, -24, 12, -48, S(WHITE, 16)); c.restore()

def fit_text(s, size, maxw, col, wght=900):
    im = text(s, size, col, wght)
    while im.width() > maxw and size > 16: size -= 2; im = text(s, size, col, wght)
    return im

def scale_unit(c, t, header, big, big_col, line, line_col, line_k=1.0):
    """platform + column + head unit with a display; the ticket slot sits under the display on the left"""
    c.drawRRect(RR(296, PLAT_Y + 8, 784, GYF + 2, 16), F("#DCD3C0")); c.drawRRect(RR(296, PLAT_Y + 8, 784, GYF + 2, 16), S(NAVY, 7))
    c.drawRRect(RR(290, PLAT_Y - 8, 790, PLAT_Y + 26, 14), F(WHITE)); c.drawRRect(RR(290, PLAT_Y - 8, 790, PLAT_Y + 26, 14), S(NAVY, 7))
    for x in range(340, 760, 60): c.drawLine(x, PLAT_Y + 2, x + 24, PLAT_Y + 2, S(GRID, 4))
    c.drawRect(R(752, 556, 780, PLAT_Y - 8), F("#DCD3C0")); c.drawLine(752, 556, 752, PLAT_Y - 8, S(NAVY, 6)); c.drawLine(780, 556, 780, PLAT_Y - 8, S(NAVY, 6))
    c.drawRRect(RR(200, 270, 880, 562, 26), F(WHITE)); c.save(); c.clipRRect(RR(200, 270, 880, 562, 26), True); c.drawRect(R(200, 270, 880, 330), F(NAVY)); c.restore()
    c.drawRRect(RR(200, 270, 880, 562, 26), S(NAVY, 7)); put(c, fit_text(header, 44, 620, CREAM, 800), 540, 300)
    c.drawRRect(RR(226, 342, 854, 546, 18), F(NAVY)); c.drawRRect(RR(240, 550, 400, 566, 6), F("#141827"))
    if big: put(c, fit_text(big, 108, 590, big_col), 540, 412)
    if line and line_k > 0: put(c, fit_text(line, 40, 600, line_col, 800), 540, 503, a=line_k)

TK_X0, TK_W, TK_Y0, TK_LEN = 245, 150, 566, 284
TK_ROWS = [("GROSS PAY", f"{GROSS:,.0f}", NAVY, 66), ("SOCIAL SECURITY", f"−{SS:,.0f}", TEAL, 106), ("MEDICARE", f"−{MED:,.0f}", GOLD, 146),
           ("FEDERAL INCOME TAX", f"−{FED:,.0f}", CORAL, 186), ("NET PAY", f"{NET:,.0f}", NAVY, 236)]
def ticket(c, L, rows_k=1.0):
    """the weigh-in ticket = the pay stub, in very small print; L = how much paper is out (0..TK_LEN)"""
    if L <= 0: return
    x0, x1, y0 = TK_X0, TK_X0 + TK_W, TK_Y0; cx = x0 + TK_W / 2
    p = skia.Path(); p.moveTo(x0, y0); p.lineTo(x1, y0); p.lineTo(x1, y0 + L)
    for i in range(8): p.lineTo(x1 - (i + 0.5) * TK_W / 8, y0 + L + (7 if i % 2 == 0 else 0))
    p.lineTo(x0, y0 + L); p.close()
    c.drawPath(_moved(p, 6, 8), F(NAVY, 30)); c.drawPath(p, F(WHITE)); c.drawPath(p, S(NAVY, 4))
    c.save(); c.clipPath(p, doAntiAlias=True)
    label(c, "PAY STUB", cx, y0 + 20, 15, NAVY, 900); label(c, "1 week · single · federal only", cx, y0 + 38, 9, NAVY, 600, a=0.7); label(c, "rounded to $1", cx, y0 + 50, 9, NAVY, 600, a=0.7)
    for i, (nm, v, col, dy) in enumerate(TK_ROWS):
        if rows_k * len(TK_ROWS) <= i: break
        if i == 4: c.drawLine(x0 + 10, y0 + dy - 18, x1 - 10, y0 + dy - 18, S(NAVY, 2))
        label(c, nm, cx, y0 + dy, 10, col, 800); label(c, v, cx, y0 + dy + 15, 12, col, 900)
    c.restore()
from waltkit.rig2 import _moved

LDIR = (0.7071, 0.7071)
def lens_view(c, t, L, wrist):
    r = LENS[2]; k = E("out", (t - TGLASS) / 0.3)
    if t < TGLASS: return
    cx, cy = wrist[0] - (r + 60) * LDIR[0], wrist[1] - (r + 60) * LDIR[1]; mag = 1.0 + 1.1 * k
    o = skia.Path(); o.addCircle(cx, cy, r); c.save(); c.clipPath(o, doAntiAlias=True); c.drawRect(R(cx - r, cy - r, cx + r, cy + r), F(CREAM))
    c.translate(cx, cy); c.scale(mag, mag); c.translate(-cx, -cy - 2); ticket(c, L); c.restore()
    c.drawCircle(cx, cy, r, F("#CFE8E6", 40)); c.drawCircle(cx - r * 0.35, cy - r * 0.4, r * 0.18, F(WHITE, 90)); c.drawCircle(cx, cy, r, S(NAVY, 14))

def handle_fn(c, wr):                                                           # under Walt's left mitt: from the wrist to the lens ring (60 px up-left)
    ex, ey = wr[0] - 62 * LDIR[0], wr[1] - 62 * LDIR[1]; c.drawLine(wr[0], wr[1], ex, ey, S(NAVY, 24)); c.drawLine(wr[0], wr[1], ex, ey, S(LIMB, 13))

# ------------------------------------------------------------------ the takers (teal = Social Security, gold = Medicare, coral = federal income tax)
TK = [dict(base=(-170, 700), lurk=(150, 720), col=TEAL, bend=40, g=G1, bill=0.85, side=-1),
      dict(base=(1250, 600), lurk=(935, 610), col=GOLD, bend=-40, g=G2, bill=0.5, side=1),
      dict(base=(1250, 900), lurk=(900, 830), col=CORAL, bend=50, g=G3, bill=1.15, side=1)]
FAN = [-88, -44, 0, 44, 88]
PK = [Track(d_["base"], "pt") for d_ in TK]                                     # v4: hand tips before the pounce (scene coords; the camera is wide under the title)
_c1e = CE("c1")
PK[0].to(0.75, (-5, 725), 0.35).to(TN + 0.1, (95, 715), 0.3).to(TN + 0.48, TK[0]["base"], 0.14, "in").to(TY + 0.4, (-5, 725), 0.3).to(TY + 0.62, (80, 715), 0.22).to(TY + 0.84, TK[0]["base"], 0.12, "in")
PK[1].to(1.1, (1085, 612), 0.35).to(TN + 0.65, (990, 600), 0.35).to(TY + 0.19, TK[1]["base"], 0.12, "in").to(TH - 0.02, (1060, 610), 0.3).to(TH + 0.3, TK[1]["base"], 0.12, "in")
PK[2].to(1.35, (1090, 888), 0.35).to(TN + 0.8, (995, 862), 0.35).to(TY + 0.21, TK[2]["base"], 0.12, "in").to(TH + 0.05, (1065, 880), 0.25).to(TH + 0.32, TK[2]["base"], 0.12, "in")
PK[0].to(_c1e - 1.2, (55, 722), 0.5).to(_c1e - 0.55, (108, 720), 0.5)          # creeping in behind his shut eyes, before "Three hands get there first."
PK[1].to(_c1e - 0.95, (1025, 612), 0.5).to(_c1e - 0.35, (985, 610), 0.45)
PK[2].to(_c1e - 0.75, (1030, 872), 0.5).to(_c1e - 0.2, (992, 860), 0.4)
def taker_state(k, t):
    d = TK[k]; tin = CS("c2") + 0.05 + 0.12 * k; g = d["g"]; tout = THOP0 + 0.05 + 0.1 * k
    if t < tin: return PK[k](t), 0.0, 0.0
    top = 1170 - LEG1 - BH1                                                    # Walt's body top on the scale (bills sit just above it)
    grab = (540 + FAN[[0, 4, 3][k]] * 0.9, top - 26)
    hov = (d["lurk"][0], d["lurk"][1] + 10 * math.sin(t * 2.6 + k * 2))
    if t < tin + 0.3: return mix(PK[k](tin), hov, E("back", (t - tin) / 0.3)), 0.0, 0.0
    if t < g - 0.25: return hov, 0.0, 0.0
    if t < g: return mix(hov, grab, E("io", (t - (g - 0.25)) / 0.25)), 0.0, 0.0
    if t < g + 0.08: return grab, (t - g) / 0.08, d["bill"]
    if t < tout: return mix(grab, hov, E("out", (t - g - 0.08) / 0.35)), 1.0, d["bill"]
    if t < tout + 0.3: return mix(hov, d["base"], E("in", (t - tout) / 0.3)), 1.0, d["bill"]
    return None

# ------------------------------------------------------------------ scene 1: the weigh-in, the three cuts, the hop, the year
def s_scale(c, t):
    ground9(c)
    m = money(tq(t)); bills_n = 5 - (1 if t >= G1 else 0) - (1 if t >= G3 else 0)
    if t < TYEAR0:
        big = ("≈ " if t >= G1 + 0.05 else "") + f"${m:,.0f}"; header = "PAYDAY WEIGH-IN"; line, lcol, lk = "", CREAM, 1.0
        if WT("c1", "twelve") - 0.1 <= t < G1: line, lcol = "GROSS PAY", CREAM
        for d_, nm in zip(TK, (f"SOCIAL SECURITY 6.2%  ≈ −${SS:.0f}", f"MEDICARE 1.45%  ≈ −${MED:.0f}", f"FEDERAL INCOME TAX  ≈ −${FED:.0f}")):
            if t >= d_["g"] + 0.05: line, lcol, lk = nm, LIT[d_["col"]], E("out", (t - d_["g"] - 0.05) / 0.2)
        if t >= THOP1: line, lcol, lk = f"≈ −${GAP:.0f} THIS WEEK", LIT[CORAL], E("out", (t - THOP1) / 0.2)
        scale_unit(c, t, header, big, GREEN, line, lcol, lk)
    else:
        u = E("io", (tq(t) - TYEAR0 - 0.05) / (TTEN - TYEAR0 - 0.05)); wk = max(1, int(round(1 + 51 * u))); tot = GAP * wk
        big = f"≈ −${round(tot, -2):,.0f}"                                    # the year counts up in hundreds and ends on ≈ −$10,300
        scale_unit(c, t, "52 PAYDAYS", big, LIT[CORAL], f"WEEK {wk}" if t < TTEN + 0.5 else "A YEAR", CREAM if t < TTEN + 0.5 else LIT[CORAL], 1.0)
        if t >= TAG:
            k = stamp(t, TAG, 0.2, 1.6); plate(c, "BEFORE STATE TAX", 745, 594, 34, CORAL, CREAM, k, 5)
    x, y = walt_xy(t)
    if t < THOP0: P = A.params(t, fat=fat_of(body_money(t)), bills=bills_n, shadow=0.0)
    else: P = A.params(t, fat=fat_of(NET), bills=bills_n, shadow=1.0 if t >= THOP1 else 0.0, dangle=0.0)
    if t < THOP0:                                                               # Walt's shadow on the platform
        ks = 1 / (1 + max(0.0, PLAT_Y - y) / 260); rx = 300 * P["fat"] * 0.52 * ks; c.drawOval(R(540 - rx, PLAT_Y - 10 * ks, 540 + rx, PLAT_Y + 10 * ks), F(NAVY, 40 * ks))
    walt15(c, x, y, 1.0, P)
    for k in range(3):
        st = taker_state(k, t)
        if st: tip, grip, bs = st; d = TK[k]; taker(c, d["base"], tip, d["col"], d["bend"], grip=grip, bill_sc=bs, band=d["col"])

# ------------------------------------------------------------------ scene 2: the employer holds it back and sends it to the IRS
HOLDP = [(520, 700), (640, 640), (760, 700)]
ENV = (640.0, 430.0)
def s_employer(c, t):
    ground9(c); t0 = CUT[1]
    for k, (d, hp) in enumerate(zip(TK, HOLDP)):                                # sleeves out of the employer box, holding the bills
        rise = E("back", (t - t0 - 0.02 - 0.06 * k) / 0.3); into = E("in", (t - TIN[k]) / 0.22); tip0 = (hp[0], hp[1] + 8 * math.sin(t * 2.4 + k))
        tip = mix((hp[0], 1000), tip0, rise)
        bx = mix((tip0[0], tip0[1] - 50), (ENV[0] + (k - 1) * 30, ENV[1] + 30), into) if t >= TIN[k] else tip
        if t < TIN[k] + 0.22: taker(c, (hp[0], 1200), tip if t < TIN[k] else mix(tip0, (hp[0], tip0[1] - 60), into), d["col"], 0, grip=1.0, bill_sc=d["bill"] if t < TIN[k] else 0.0, band=d["col"])
        else: taker(c, (hp[0], 1200), (hp[0], tip0[1] - 60 + 40 * E("io", (t - TIN[k] - 0.22) / 0.3)), d["col"], 0, grip=0.3)
        if TIN[k] <= t < TIN[k] + 0.22: bill(c, bx[0], bx[1], 78 - 60 * into, d["bill"] * (1 - 0.5 * into), band=d["col"])
    box(c, RR(405, 930, 875, GYF + 4, 22), NAVY, 7); c.drawRRect(RR(435, 918, 845, 950, 12), F("#141827"))
    label(c, "EMPLOYER", 640, 1035, 70, CREAM, 900); label(c, "PAYROLL", 640, 1110, 38, GOLD, 800)
    if t >= TSTAMP: plate(c, "WITHHELD", 640, 1180, 52, TEAL, CREAM, stamp(t, TSTAMP, 0.2), -6)
    if t >= TENV:                                                               # the envelope: pops in open, takes three bills, closes, flies to the IRS
        fly = E("in", (t - TFLY) / 0.55); ex, ey = ENV[0] + 700 * fly, ENV[1] - 520 * fly; sc = pop(t, TENV, 0.25) * (1 - 0.35 * fly)
        c.save(); c.translate(ex, ey); c.rotate(-8 * fly); c.scale(sc, sc)
        box(c, RR(-150, -90, 150, 90, 10), WHITE, 7); flap = E("io", (t - TFLAP) / 0.18)
        p = skia.Path(); p.moveTo(-150, -90); p.lineTo(0, -90 + 110 * (2 * flap - 1) if flap > 0 else -200); p.lineTo(150, -90); p.close()
        c.drawPath(p, F("#EDE6D6")); c.drawPath(p, S(NAVY, 6)); label(c, "TO: IRS", 0, 30, 46, NAVY, 900); label(c, "U.S. Treasury", 0, 70, 20, NAVY, 600, a=0.7)
        c.restore()
        if fly > 0: [c.drawLine(ex - 200 - 60 * i, ey + 150 + 40 * i, ex - 120 - 60 * i, ey + 95 + 40 * i, S(NAVY, 6, 120 * (1 - fly))) for i in range(3)]
    x, y = walt_xy(t); P = A.params(t, fat=fat_of(NET), bills=3)
    if WAVE[0] <= t < WAVE[1]: e = math.sin(math.pi * (t - WAVE[0]) / (WAVE[1] - WAVE[0])); P["armR"] = (P["armR"][0] + 22 * e * math.sin(2 * math.pi * 2.2 * (t - WAVE[0])), P["armR"][1])
    walt15(c, x, y, 0.85, P)

# ------------------------------------------------------------------ scene 3: the ticket is the pay stub, in very small print
def s_ticket(c, t):
    ground9(c); scale_unit(c, t, "PAYDAY WEIGH-IN", f"≈ ${NET:,.0f}", GREEN, "NET PAY", CREAM, 1.0)
    pk = E("io", (t - TPRINT0) / (TPRINT1 - TPRINT0)); L = TK_LEN * pk; ticket(c, L, pk * 1.15)
    x, y = walt_xy(t); P = A.params(t, fat=fat_of(NET), bills=3, held=(-1, handle_fn) if t >= TGLASS else None)
    walt15(c, x, y, 1.0, P); lens_view(c, t, L, (x + P["armL"][0], y - LEG1 + P["armL"][1]))
TITLE_OUT = CS("c1") - 0.15
TITLES = {"A": ("YOU NEVER SEE $199*", "OF YOUR PAYCHECK"),                # hook variants (CEO 23:29: "your", a stronger hook)
          "B": ("YOUR PAYCHECK −$199*", "BEFORE YOU EVEN GET IT"),
          "C": ("WHERE $199* OF YOUR", "PAYCHECK GOES EVERY WEEK"),
          "T": ("WHERE $199", "OF A TYPICAL PAYCHECK GOES")}
TITLE_V = os.environ.get("TITLE", "A"); HOOK_TAG = os.environ.get("HOOK_TAG", "")
def plate_fit(c, txt, x, y, size, maxw, col, fg, sc, rot, a):
    while text(txt, size, fg, 900).width() > maxw and size > 24: size -= 2
    plate(c, txt, x, y, size, col, fg, sc, rot, a=a)
def title_card(c, t):
    """the clip's name first (CEO 23:21): said by the narrator and shown big, then it flies up as the story starts.
    The number is the US median weekly paycheck, so a small line under the title says so (the claim stays true for "your")."""
    if t >= TITLE_OUT + 0.35: return
    ko = E("in", (t - TITLE_OUT) / 0.35); sc = (1.0 - 0.25 * ko) * (1.0 + 0.05 * (1 - E("out", t / 0.4))); dy = -260 * ko; a = 1 - ko
    big, small = TITLES[TITLE_V]
    plate_fit(c, big, 540, 196 + dy, 86, 850, NAVY, CREAM, sc, -2, a); plate_fit(c, small, 540, 300 + dy, 50, 820, CREAM, NAVY, sc, -2, a)
    if "*" in big: label(c, "*US median full-time pay: $1,232 a week", 540, 364 + dy, 27, NAVY, 700, a=a * 0.85)
def end_plate(c, t):
    if t >= TEND - 0.1:
        k = pop(t, TEND - 0.1, 0.3); plate(c, "THE ANATOMY OF A PAYCHECK", 540, 150, 38, NAVY, CREAM, k, -2); label(c, "full video on the channel", 540, 222, 30, CORAL, 800, a=lin(t, TEND + 0.15, TEND + 0.45))

SCENES = [s_scale, s_employer, s_ticket]
def cam(t):
    k = scene_of(t); t0, t1 = CUT[k], CUT[k + 1]
    if k == 0:
        u0 = E("io", (t - (CS("c1") - 0.25)) / 0.45)                              # wide under the title, then in to the story
        z = 1.0 - 0.18 * (1 - u0) + 0.06 * E("io", (t - CS("c2")) / 0.6) - 0.06 * E("io", (t - THOP0) / 0.5); return z, 540, 980 - 220 * u0
    if k == 1: return 1.0 + 0.03 * lin(t, t0, t1), 540, 900
    return 1.0 + 0.1 * E("io", (t - TGLASS) / 0.45) - 0.1 * E("io", (t - TGLASS - 0.7) / 0.5), LENS[0], LENS[1]

# ------------------------------------------------------------------ chips, subtitles, disclaimer (outside the camera)
CHIPS = [(WT("c1", "twelve") - 0.1, CS("c2") - 0.05, "$1,232 a week = BLS median, full-time, Q3 2026"),
         (CS("c3"), CS("c4") - 0.05, "SSA: Social Security 6.2% · exact: $76.38"),
         (CS("c4"), CS("c5") - 0.05, "IRS Topic 751: Medicare 1.45% · exact: $17.86"),
         (CS("c5"), CS("c6") - 0.05, "IRS IR-2026-133 (2027 brackets) · exact: $104.61 a week"),
         (CS("c6"), CS("c7") - 0.05, "exact: $1,232.00 − $1,033.15 = $198.85"),
         (CS("c7"), CS("c8") - 0.05, "exact: $198.85 × 52 = $10,340 · single · federal only · 2027 rules"),
         (CS("c8"), CUT[1] - 0.02, "Federal only: state income tax is not in this example"),
         (CS("c10"), CUT[2] - 0.02, "IRS Pub. 15: employers withhold these taxes and deposit them with the IRS"),
         (CS("c11"), TEND - 0.2, "Sources: BLS · SSA · IRS (Topic 751, IR-2026-133, Pub. 15)")]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
film.scenes(CUT, SCENES); film.chips(CHIPS); film.short(cam, title_card, end_plate, HOOK_TAG)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = []
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    P_(T_LAND, "thud"); [P_(T_LAND + 0.1 + 0.14 * i, "tick") for i in range(10)]; P_(T_LAND + 1.55); P_(TITLE_OUT, "whoosh")
    [P_(x, "whoosh") for x in (TN + 0.48, TY + 0.2, TY + 0.84, TH + 0.31)]; [P_(_c1e - 1.2 + 0.3 * i, "step") for i in range(4)]
    P_(WT("c1", "twelve") + 0.3, "sparkle")
    for k in range(3): P_(CS("c2") + 0.05 + 0.12 * k, "whoosh")
    for g in (G1, G2, G3): P_(g - 0.2, "whoosh"); P_(g, "pop"); [P_(g + 0.08 + 0.08 * i, "tick") for i in range(3)]; P_(g + 0.3, "whoosh")
    P_(TBITE, "thud"); P_(THOP0, "whoosh"); P_(THOP1, "thud"); [P_(THOP0 + 0.1 + 0.1 * k, "whoosh") for k in range(3)]
    [P_(TYEAR0 + 0.05 + (TTEN - TYEAR0 - 0.1) * i / 10, "tick") for i in range(10)]
    P_(TTEN, "pop"); P_(TTEN + 0.5, "pop"); P_(TAG, "thud")
    P_(CUT[1], "whoosh"); [P_(CUT[1] + 0.02 + 0.06 * k, "tick") for k in range(3)]; P_(TSTAMP, "thud"); P_(TENV, "pop"); [P_(x, "tick") for x in TIN]; P_(TFLAP, "tick"); P_(TFLY, "whoosh"); P_(TFLY + 0.2, "zip")
    P_(CUT[2], "whoosh"); [P_(TPRINT0 + (TPRINT1 - TPRINT0) * i / 7, "tick") for i in range(8)]; P_(TGLASS, "whoosh"); P_(TGLASS + 0.25, "pop"); P_(TEND - 0.1, "pop"); P_(TEND + 0.2, "sparkle")
    return E_

if __name__ == "__main__": film.cli(events)
