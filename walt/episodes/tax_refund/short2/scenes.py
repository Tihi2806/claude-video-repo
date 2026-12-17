"""Walt Short #2, "The bonus cake" (The Anatomy of a Tax Refund, chapter 3's mechanism), 9:16, 60 fps, voice D @ 0.95, Shorts tempo, Walt v1.5.
Made from the frame of episodes/paycheck/short1/scenes.py (title card, chips, subtitles, end plate, modes); sets, props and acting are new.
Own plot: Walt's December bonus arrives as a whole cake drawn as a pie chart to scale; payroll's arm cuts a 22% wedge before he can touch it and
boxes it off to the IRS; at tax time the wedge lies on the return, a 12% knife cuts it, the IRS keeps the thinner slice and the rest flies home
and drops back into the cake. The owner's pencil rings the gap that stays: "and that one?".
Title: "YOUR BONUS: −22%*" / "ONLY 12% WAS OWED" -- under it, a marching dotted 22% wedge on the cake and payroll's arm peeking in and
ducking out whenever Walt turns to look.
Figures: episodes/tax_refund/figures.py (bonus $2,000; supp_rate 22% -> $440, Pub. 15 (2026); r12 12% -> $240, IR-2025-103; over $200;
refund ≈ $3,850). Angles of the cake are the rates: 22% = 79.2°, 12% = 43.2°.
usage: walt build tax_refund/short2 · walt sheet tax_refund/short2 T ... · walt check tax_refund/short2"""
import math, os, random
from waltkit.scene import *
from waltkit.props.pencil import Note, Pencil, loop, stroke
from episodes.tax_refund.figures import F as FG          # FG: the figures (F is the fill paint of waltkit.draw)
from episodes.tax_refund.props import walt
film = Film(__file__, layout="short", tail=None)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS
VW, VH = film.VW, film.VH

# ------------------------------------------------------------------ figures (only from figures.py), with an assert for every rounding
BON, BWH, BTX, BOV = FG["bonus"], FG["bonus_wh"], FG["bonus_tax"], FG["bonus_over"]
R22, R12 = FG["supp_rate"], FG["r12"]
assert (BON, BWH, BTX, BOV) == (2000, 440.0, 240.0, 200.0)
assert abs(BWH - R22 * BON) < 1e-9 and abs(BTX - R12 * BON) < 1e-9 and abs(BWH - BTX - BOV) < 1e-9
assert round(R22 * 100) == 22 and round(R12 * 100) == 12                                     # the voice: "twenty-two percent", "twelve percent"
assert round(BOV) == 200 and FG.fig["bonus_over"].said[0][1] == 200                            # the voice: "two hundred dollars"
assert round(BTX, -1) == 240 and round(BWH) == 440                                             # the screen: ≈ $240 (the return uses the Tax Table), $440
REFUND = FG.fig["refund"].said[0][1]; assert REFUND == 3850 and abs(FG["refund"] - REFUND) < 25   # the chip: part of a ≈ $3,850 refund
A22, A12 = 360 * R22, 360 * R12; A10 = A22 - A12
assert abs(A22 - 79.2) < 1e-9 and abs(A12 - 43.2) < 1e-9 and abs(A12 / A22 - BTX / BWH) < 1e-9   # the cake is the pie chart, cut to scale

GYF = 1240
SPONGE, SPONGE_D, FILL_C, ICING, STEEL = "#E9C27A", "#C99A4E", "#F28B72", "#FFF8EC", "#C9D3DC"
CUT = [0.0, CS("c5") - 0.15, CS("c8") + 0.6, DUR]                                  # the table · the return · the table again
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])

# ------------------------------------------------------------------ beats (all from the voice)
TN, TY, TT = WT("c0", "twenty-two"), WT("c0", "your"), WT("c0", "twelve")
TITLE_OUT = CS("c1") - 0.15
TFLAG = WT("c1", "bonus") - 0.05; TWHOLE = WT("c1", "whole")
TREACH = CS("c2") + 0.05; TARM = WT("c2", "payroll") - 0.25; TCUT1 = WT("c2", "cuts"); TCUT2 = TCUT1 + 0.32
TLIFT = CS("c3") + 0.05; T22 = WT("c3", "twenty-two"); TFLAT = WT("c3", "flat")
TBOX = CS("c4") - 0.05; TIN = WT("c4", "off") - 0.1; TLID = TIN + 0.35; TFLY = WT("c4", "irs") - 0.05
TOPEN = CUT[1] + 0.35; TOUT = TOPEN + 0.2; TPLAIN = WT("c5", "plain")
TKNIFE = WT("c6", "twelve") - 0.45; TCUTK = WT("c6", "twelve"); TSTEP = WT("c6", "step")
TKEEP = WT("c7", "keeps") - 0.05; TLID2 = TKEEP + 0.45
THOME = CS("c8") + 0.05
TLAND = WT("c8", "refund") + 0.05; T200 = WT("c8", "two") - 0.05
TNOTH = CS("c9"); TPART = WT("c9", "part")
TLOOP0 = TPART + 0.05; TLOOP1 = TLOOP0 + 0.6; TW0 = TLOOP1 + 0.1; TW1 = TW0 + 0.8
TEND = CE("c9") + 0.15
assert TCUT2 < TLIFT and TLID < TFLY < CUT[1] and TOUT < TPLAIN < TKNIFE and TLID2 < CUT[2] < TLAND < T200 and TW1 < TEND + 0.6

# ------------------------------------------------------------------ the cake: a pie chart in plan, tilted, cut to scale
CX, CY, CR, KY, CH = 655.0, 890.0, 235.0, 0.42, 68.0
A0 = 14.0                                                                         # the 22% wedge: A0 .. A0 + 79.2 (front right); 12% part first
def wpath(cx, cy, r, a0, a1, dy=0.0, ky=KY):
    p = skia.Path()
    if a1 - a0 >= 359.9: p.addOval(R(cx - r, cy + dy - r * ky, cx + r, cy + dy + r * ky)); return p
    p.moveTo(cx, cy + dy); n = max(4, int((a1 - a0) / 3) + 1)
    for i in range(n + 1): a = math.radians(a0 + (a1 - a0) * i / n); p.lineTo(cx + r * math.cos(a), cy + dy + r * ky * math.sin(a))
    p.close(); return p
_rng = random.Random(22)
SPRINK = [(math.sqrt(_rng.uniform(0.04, 0.82)) * CR, _rng.uniform(0, 360), _rng.choice((TEAL, CORAL, GOLD)), _rng.uniform(0, 180)) for _ in range(46)]
def piece(c, cx, cy, a0, a1, sc=1.0, a=1.0, ghost=False):
    """a piece of the cake from a0 to a1 (plan degrees, 90 = towards the viewer), apex at (cx, cy) on screen"""
    if a <= 0 or sc <= 0: return
    c.save(); c.translate(cx, cy); c.scale(sc, sc); A_ = 255 * a; r = CR
    if ghost:
        c.drawPath(wpath(0, 0, r, a0, a1), F(CORAL, 40 * a)); c.drawPath(wpath(0, 0, r, a0, a1), S(CORAL, 5, A_, dash=(14, 10))); c.restore(); return
    steps = list(range(int(CH), -1, -4))
    for d in steps: c.drawPath(wpath(0, 0, r, a0, a1, d), S(NAVY, 13, A_))
    for d in steps: c.drawPath(wpath(0, 0, r, a0, a1, d), F(FILL_C if abs(d - CH * 0.5) < 6 else (SPONGE_D if d > CH - 6 else SPONGE), A_))
    top = wpath(0, 0, r, a0, a1); c.drawPath(top, F(ICING, A_)); c.drawPath(top, S(NAVY, 6, A_))
    for rr, ang, col, rot in SPRINK:
        if (ang - a0) % 360 <= (a1 - a0) and a1 - a0 > 0:
            am = math.radians(ang); x, y = rr * math.cos(am), rr * KY * math.sin(am); rt = math.radians(rot)
            c.drawLine(x - 7 * math.cos(rt), y - 3 * math.sin(rt), x + 7 * math.cos(rt), y + 3 * math.sin(rt), S(col, 6, A_))
    c.restore()

def ants(c, t, a0, a1, col, w=6, a=1.0):
    """a marching dotted wedge outline on the cake top (under the title)"""
    if a <= 0: return
    pt = S(col, w, 255 * a); pt.setPathEffect(skia.DashPathEffect.Make([22, 12], -70 * t)); c.drawPath(wpath(CX, CY, CR - 6, a0, a1), pt)

def ground9(c, gy=GYF):
    c.drawRect(R(-500, -500, VW + 500, gy), F(CREAM))
    for x in range(-510, VW + 520, 60): c.drawLine(x, -500, x, gy, S(GRID, 2))
    for y in range(-520, gy, 60): c.drawLine(-500, y, VW + 500, y, S(GRID, 2))
    c.drawRect(R(-500, gy, VW + 500, VH + 600), F(FLOOR)); c.drawLine(-500, gy, VW + 500, gy, S(NAVY, 6))

def table(c):
    """a round café table with a cake plate (the kitchen set: new for this Short)"""
    c.drawOval(R(CX - 150, GYF - 22, CX + 150, GYF + 16), F(NAVY, 40))
    c.drawRect(R(CX - 26, 1010, CX + 26, GYF - 10), F("#DCD3C0")); c.drawLine(CX - 26, 1010, CX - 26, GYF - 10, S(NAVY, 6)); c.drawLine(CX + 26, 1010, CX + 26, GYF - 10, S(NAVY, 6))
    c.drawOval(R(CX - 120, GYF - 26, CX + 120, GYF + 4), F(WHITE)); c.drawOval(R(CX - 120, GYF - 26, CX + 120, GYF + 4), S(NAVY, 6))
    c.drawOval(R(CX - 340, 968, CX + 340, 1040), F(TEAL)); c.drawOval(R(CX - 340, 968, CX + 340, 1040), S(NAVY, 7))
    c.drawOval(R(CX - 340, 952, CX + 340, 1024), F(WHITE)); c.drawOval(R(CX - 340, 952, CX + 340, 1024), S(NAVY, 7))
    c.drawOval(R(CX - CR - 36, CY + CH - 12, CX + CR + 36, CY + CH + 2 + (CR + 36) * KY * 2 - 30), F("#EDE6D6"))
    c.drawOval(R(CX - CR - 36, CY + CH - 12, CX + CR + 36, CY + CH + 2 + (CR + 36) * KY * 2 - 30), S(NAVY, 6))

def flag(c, x, y, txt1, txt2, k, col=GOLD, fg=NAVY, flip=1.0, rot=0.0):
    """a toothpick flag stuck in the cake; flip 1 -> -1 turns it over (scale y through 0)"""
    if k <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); c.drawLine(0, 0, 0, -170, S(NAVY, 9)); c.drawLine(0, 0, 0, -170, S("#E7D3A8", 4))
    c.save(); c.translate(0, -150); c.scale(1, abs(flip) + 1e-3)
    p = skia.Path(); p.moveTo(0, -46); p.lineTo(230, -46); p.lineTo(205, 0); p.lineTo(230, 46); p.lineTo(0, 46); p.close()
    c.drawPath(p, F(col)); c.drawPath(p, S(NAVY, 6))
    if txt2: label(c, txt1, 104, -15, 34, fg, 900); label(c, txt2, 104, 22, 30, fg, 800)
    else: label(c, txt1, 104, 2, 44, fg, 900)
    c.restore(); c.restore()

def payroll_arm(c, base, hand, blade=None, col=CORAL, w=46, tag=1.0):
    """payroll's sleeve from off screen to a white mitt; blade = the far end of a cake server held in it (or None)"""
    bx, by = base; hx, hy = hand; dx, dy = hx - bx, hy - by; n = math.hypot(dx, dy) + 1e-6
    ctrl = ((bx + hx) / 2 + dy / n * 40, (by + hy) / 2 - dx / n * 40)
    if blade:
        ux, uy = blade[0] - hx, blade[1] - hy; m = math.hypot(ux, uy) + 1e-6; ux, uy = ux / m, uy / m; px, py = -uy, ux
        p = skia.Path(); p.moveTo(hx + px * 10, hy + py * 10); p.lineTo(hx + ux * (m - 70) + px * 30, hy + uy * (m - 70) + py * 30)
        p.lineTo(blade[0] + px * 22, blade[1] + py * 22); p.lineTo(blade[0] - px * 22, blade[1] - py * 22); p.lineTo(hx + ux * (m - 70) - px * 30, hy + uy * (m - 70) - py * 30)
        p.lineTo(hx - px * 10, hy - py * 10); p.close(); c.drawPath(p, F(STEEL)); c.drawPath(p, S(NAVY, 6))
    p = skia.Path(); p.moveTo(bx, by); p.quadTo(ctrl[0], ctrl[1], hx, hy); c.drawPath(p, S(NAVY, w + 14)); c.drawPath(p, S(col, w))
    ux, uy = hx - ctrl[0], hy - ctrl[1]; m = math.hypot(ux, uy) + 1e-6; ux, uy = ux / m, uy / m; cx_, cy_ = hx - ux * 36, hy - uy * 36
    c.drawLine(cx_ - uy * 34, cy_ + ux * 34, cx_ + uy * 34, cy_ - ux * 34, S(NAVY, 30)); c.drawLine(cx_ - uy * 30, cy_ + ux * 30, cx_ + uy * 30, cy_ - ux * 30, S(CREAM, 16))
    c.drawCircle(hx, hy, 40, F(WHITE)); c.drawCircle(hx, hy, 40, S(NAVY, 7)); c.drawLine(hx - 14, hy - 8, hx + 10, hy - 20, S(NAVY, 4))
    if tag > 0: plate(c, "PAYROLL", hx - 40 - ux * 110, hy - 70 - uy * 110, 28, NAVY, CREAM, tag, -4)

def irs_box(c, x, y, sc=1.0, lid=0.0, rot=0.0, a=1.0):
    """a bakery box, TO: IRS; lid 0 = open (flap up), 1 = shut"""
    if sc <= 0 or a <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.drawRect(R(-150 + 8, -40 + 10, 150 + 8, 110 + 10), F(NAVY, 35)); box(c, RR(-150, -40, 150, 110, 8), WHITE, 7)
    c.drawRect(R(-150, 20, 150, 46), F(TEAL)); c.drawRect(R(-150, 20, 150, 46), S(NAVY, 4)); label(c, "TO: IRS", 0, 80, 40, NAVY, 900)
    u = clamp(lid); c.save(); c.translate(0, -40); c.scale(1, 1 - 2 * u)
    p = skia.Path(); p.moveTo(-150, 0); p.lineTo(-130, -70); p.lineTo(130, -70); p.lineTo(150, 0); p.close(); c.drawPath(p, F("#EDE6D6")); c.drawPath(p, S(NAVY, 6)); c.restore()
    c.restore()

# ------------------------------------------------------------------ the 22% wedge: where it is (screen apex, scale) in scenes 1 and 3
W_SRV = (CX + 120, CY + 60)                                                         # where the server's blade sits under the wedge (plan front-right)
BOXP = (790.0, 560.0)
def wedge1(t):
    """apex, scale, alpha of the 22% wedge in scene 1"""
    if t < TLIFT: return (CX, CY), 1.0, 1.0
    hold = (CX + 50, CY - 215 + 6 * math.sin(t * 3))
    if t < TIN: return mix((CX, CY), hold, E("back", (t - TLIFT) / 0.4)), 1.0, 1.0
    if t < TIN + 0.3: u = E("io", (t - TIN) / 0.3); return mix(hold, (BOXP[0] - 80, BOXP[1] - 40 - 60 * math.sin(math.pi * u)), u), 1.0 - 0.4 * u, 1.0
    return None
def box1(t):
    if t < TBOX: return None
    fly = E("in", (t - TFLY) / 0.45); x, y = BOXP[0] + 620 * fly, BOXP[1] - 760 * fly
    return x, y, pop(t, TBOX, 0.3) * (1 - 0.3 * fly), E("io", (t - TLID) / 0.18), -10 * fly

# ------------------------------------------------------------------ payroll's arm (peeks under the title, cuts, carries)
ARM_BASE = (1260.0, 330.0)
PK = Track(ARM_BASE, "pt")
PK.to(0.35, (1010, 470), 0.35).to(TN + 0.35, ARM_BASE, 0.14, "in").to(TN + 0.95, (980, 520), 0.3).to(TY + 0.15, ARM_BASE, 0.14, "in")
TV = WT("c0", "vanish")
PK.to(TY + 0.4, (1000, 455), 0.3).to(TV, ARM_BASE, 0.12, "in").to(TV + 0.55, (960, 540), 0.3).to(TT - 0.35, (1040, 470), 0.3).to(TT - 0.1, ARM_BASE, 0.14, "in")
PK.to(TT + 0.4, (1020, 500), 0.3).to(TT + 0.95, (950, 560), 0.3).to(TT + 1.35, ARM_BASE, 0.14, "in").to(TT + 1.65, (990, 520), 0.25).to(TITLE_OUT - 0.05, ARM_BASE, 0.16, "in")
def arm1(t):
    """(hand, blade tip) of payroll in scene 1, or None"""
    if t < TARM:
        h = PK(t); h = (h[0] + 8 * math.sin(t * 7.0), h[1] + 6 * math.sin(t * 5.3)); return (h, (h[0] - 150, h[1] + 120)) if h[0] < ARM_BASE[0] - 12 else None
    hov = (CX + 220, CY - 300 + 8 * math.sin(t * 2.7))
    c1 = (CX + CR * math.cos(math.radians(A0)), CY + CR * KY * math.sin(math.radians(A0)))
    c2 = (CX + CR * math.cos(math.radians(A0 + A22)), CY + CR * KY * math.sin(math.radians(A0 + A22)))
    def via(tip): return (tip[0] + 110, tip[1] - 150), tip
    if t < TCUT1 - 0.2: u = E("back", (t - TARM) / 0.3); h = mix(ARM_BASE, hov, u); return h, (h[0] - 150, h[1] + 120)
    if t < TCUT1: u = E("io", (t - TCUT1 + 0.2) / 0.2); tip = mix((hov[0] - 150, hov[1] + 120), (CX, CY), u); return via(tip)
    if t < TCUT1 + 0.14: return via(mix((CX, CY), c1, E("io", (t - TCUT1) / 0.14)))
    if t < TCUT2: return via(mix(c1, (CX, CY), E("io", (t - TCUT1 - 0.14) / (TCUT2 - TCUT1 - 0.14))))
    if t < TCUT2 + 0.14: return via(mix((CX, CY), c2, E("io", (t - TCUT2) / 0.14)))
    if t < TLIFT: return via(mix(c2, (CX + 40, CY + 30), E("io", (t - TCUT2 - 0.14) / max(0.05, TLIFT - TCUT2 - 0.14))))
    w = wedge1(t)
    if w: (ax, ay), sc, _ = w; return via((ax + 40 * sc, ay + 30 * sc))
    if t < TIN + 0.65: u = E("in", (t - TIN - 0.3) / 0.35); h = mix((BOXP[0] - 40 + 110, BOXP[1] - 10 - 150), ARM_BASE, u); return h, (h[0] - 110, h[1] + 150)
    return None
def cutlines(c, t, a=1.0):
    for tc, ang in ((TCUT1, A0), (TCUT2, A0 + A22)):
        if t >= tc:
            k = E("io", (t - tc) / 0.14); am = math.radians(ang); c.drawLine(CX, CY, CX + CR * k * math.cos(am), CY + CR * KY * k * math.sin(am), S(NAVY, 5, 255 * a))

# ------------------------------------------------------------------ Walt's acting
WX = 215.0
A = Actor("happy", (0.6, 0.1), (-196, -76), (196, -76))
A.cut(0.0, "happy", (0.6, 0.15), 0.25, 0.0, (-196, -76), (230, -170))                # proud, a hand near his cake
A.kick("sq", 0.0, 1.2).kick("lift", 0.0, -6)
for tl, side in ((0.45, 1), (TN + 0.4, 1), (TY + 0.2, 1), (TV + 0.05, 1), (TT - 0.05, 1), (TT + 1.4, 1)):          # he turns to the arm each time it peeks; it ducks out
    A.look.to(tl, (0.95, -0.7), 0.12, "out"); A.turn.to(tl + 0.05, 0.45, 0.3); A.face(tl, "surprised", 0.12)
for tl in (0.95, TN + 0.75, TY + 0.6, TV + 0.6, TT + 0.25, TT + 0.95):
    A.look.to(tl, (0.55, 0.25), 0.14, "out"); A.turn.to(tl + 0.05, 0.2, 0.3); A.face(tl, "think", 0.2)
A.arms(TT + 0.3, (-230, -150), (250, -210), 0.3, "out")
A.look.to(TITLE_OUT, (0.6, 0.2), 0.15, "out"); A.face(TITLE_OUT, "happy", 0.25)
A.face(TFLAG + 0.1, "joy", 0.2); A.arms(TFLAG + 0.05, (-250, -420), (250, -420), 0.3, "back", 0.05); A.kick("sq", TFLAG, -1.2).kick("lift", TFLAG, 10)
A.arms(TWHOLE + 0.2, (-196, -76), (196, -76), 0.3)
A.arms(TREACH, R=(290, -170), dur=0.35, ez="out", lead="R"); A.face(TREACH, "happy", 0.2); A.look.to(TREACH, (0.7, 0.3), 0.14, "out")       # reaches for it...
A.face(TARM + 0.1, "surprised", 0.1); A.look.to(TARM + 0.1, (0.95, -0.9), 0.12, "out"); A.arms(TARM + 0.15, R=(170, -120), dur=0.25, ez="out", lead="R")
A.kick("sq", TARM + 0.1, 1.0).kick("sway", TARM + 0.1, -5)
for tc in (TCUT1, TCUT2): A.kick("sq", tc, 0.8).kick("tab", tc, 4); A.look.to(tc, (0.7, 0.35), 0.1, "out")
A.face(TCUT1, "worried", 0.2); A.tremble.to(TCUT1, 0.3, 0.3); A.brow.to(TCUT1, 0.6, 0.3)
A.look.to(TLIFT + 0.1, (0.8, -0.5), 0.14, "out"); A.kick("sq", TLIFT + 0.1, 1.6).kick("lift", TLIFT + 0.1, -9).kick("sway", TLIFT + 0.1, 6)
A.arms(T22, (-150, -166), (150, -166), 0.3, "io", 0.08)                                   # hands to cheeks (below the eyes)
A.look.to(TBOX + 0.05, (0.95, -0.9), 0.12, "out"); A.look.to(TFLY + 0.05, (0.95, -1.0), 0.12, "out"); A.arms(TFLY, (-196, -76), (205, -330), 0.25, "out", lead="R")
A.face(TFLY + 0.1, "worried", 0.25); A.tremble.to(TFLY, 0.0, 0.2)
WAVE = (TFLY + 0.25, CUT[1] - 0.05)
# the return: Walt at the left of the counter, smaller
A.cut(CUT[1], "neutral", (0.95, -0.4), 0.45, 0.0)
A.look.to(TOUT, (0.85, 0.1), 0.14, "out"); A.face(TPLAIN, "think", 0.25)
for tk_, lk_ in ((WT("c5", "return"), (0.9, -0.3)), (WT("c5", "sees"), (0.7, 0.2)), (WT("c5", "bonus"), (0.9, -0.5))):
    A.kick("sq", tk_, 0.9).kick("lift", tk_, -7).kick("sway", tk_, 4); A.look.to(tk_, lk_, 0.12, "out")
A.look.to(TKNIFE, (0.85, -0.6), 0.12, "out"); A.face(TCUTK, "surprised", 0.1); A.look.to(TCUTK + 0.05, (0.85, 0.15), 0.12, "out"); A.kick("sq", TCUTK, 0.8)
A.face(TSTEP, "aha", 0.25); A.look.to(TKEEP, (0.95, -0.4), 0.12, "out"); A.face(TKEEP + 0.1, "neutral", 0.25)
A.look.to(THOME, (0.6, 0.0), 0.1, "out"); A.face(THOME, "surprised", 0.12); A.arms(THOME, (-250, -400), (250, -400), 0.25, "back")
# home again: the piece flies in and drops into the gap
A.cut(CUT[2], "surprised", (0.95, -0.6), 0.35, 0.0, (-250, -400), (250, -400))
A.look.to(TLAND - 0.2, (0.7, 0.3), 0.12, "out"); A.kick("sq", TLAND, 1.5).kick("lift", TLAND, -9); A.face(TLAND + 0.05, "joy", 0.2)
A.arms(TLAND + 0.1, (-196, -76), (196, -76), 0.3)
A.face(TNOTH + 0.1, "happy", 0.25); A.arms(TNOTH + 0.15, R=(300, -175), dur=0.35, ez="out", lead="R")                # a pat on the slice that came home
A.look.to(TLOOP0 + 0.1, (0.85, 0.3), 0.14, "out"); A.face(TLOOP0 + 0.2, "think", 0.25); A.arms(TLOOP0 + 0.1, R=(196, -76), dur=0.3, lead="R")
A.look.to(TW0 + 0.2, (0.5, -0.9), 0.14, "out"); A.face(TW1, "worried", 0.25); A.look.to(TEND + 0.1, (0.05, 0.05), 0.15, "out"); A.turn.to(TEND + 0.15, 0.0, 0.4)
A.face(TEND + 0.2, "smug", 0.3)
A.blinks = [TN + 0.62, TY + 0.48, TT + 0.45, TWHOLE + 0.4, TLIFT + 0.7, CUT[1] + 0.3, TSTEP + 0.4, CUT[2] + 0.3, TNOTH + 0.6, TEND + 0.6]

def share(t):                                                                     # the cake on Walt's table, 0..1: his body is the chart
    s = 1.0 - R22 * E("io", (t - TLIFT - 0.1) / 0.35)
    if t >= CUT[2]: s = 1.0 - R22 + (R22 - R12) * E("io", (t - TLAND) / 0.3)
    return s
def fat_of(s): return 0.1 + s                                                     # 1.10 whole, 0.88 cut, 0.98 back (exaggerated x2.5 so it reads)

# ------------------------------------------------------------------ scene 1: the cake, the cut, the box
def s_table(c, t):
    ground9(c); table(c)
    w = wedge1(t)
    cake_a1 = A0 + 360 if t < TLIFT else A0 + 360
    if t < TLIFT: piece(c, CX, CY, 0, 360)
    else: piece(c, CX, CY, A0 + A22, A0 + 360)
    if t < TITLE_OUT + 0.2:
        k = 1 - E("io", (t - TITLE_OUT) / 0.2); kin = E("out", t / 0.3)
        c.drawPath(wpath(CX, CY, CR - 6, A0, A0 + A22), F(CORAL, 60 * k * kin)); ants(c, t, A0, A0 + A22, CORAL, 9, k * kin)
        if t >= TT - 0.05: ants(c, -t, A0, A0 + A12, TEAL, 7, k * E("out", (t - TT + 0.05) / 0.25))
    if TCUT1 <= t < TLIFT + 0.3: cutlines(c, t, 1 - lin(t, TLIFT, TLIFT + 0.3))
    if t >= TFLAG:                                                                   # the bonus flag, stuck in at the back left
        flag(c, CX - 175, CY - 25, "BONUS", "$2,000", pop(t, TFLAG, 0.3))
    if t >= TWHOLE and t < TWHOLE + 0.6:                                             # "whole": a sparkle ring
        u = lin(t, TWHOLE, TWHOLE + 0.6); c.drawOval(R(CX - CR * (1 + 0.3 * u), CY - CR * KY * (1 + 0.3 * u), CX + CR * (1 + 0.3 * u), CY + CR * KY * (1 + 0.3 * u)), S(GOLD, 8, 255 * (1 - u)))
    bx = box1(t)
    if bx and bx[3] < 1: irs_box(c, bx[0], bx[1], bx[2], bx[3], bx[4])                   # open box behind the wedge going in
    P = A.params(t, fat=fat_of(share(t)), bills=3)
    if WAVE[0] <= t < WAVE[1]: e = math.sin(math.pi * (t - WAVE[0]) / (WAVE[1] - WAVE[0])); P["armR"] = (P["armR"][0] + 22 * e * math.sin(2 * math.pi * 2.2 * (t - WAVE[0])), P["armR"][1])
    walt(c, WX, GYF, 1.0, P)
    if w:                                                                            # the wedge taken from Walt is drawn in front of him
        (ax, ay), sc, al = w; dy = -14 * E("out", (t - TLIFT) / 0.2) if t >= TLIFT else 0.0
        piece(c, ax, ay + dy, A0, A0 + A22, sc, al)
        if t >= T22 - 0.05 and t < TIN: plate(c, "22% = $440", 545, 575, 48, CORAL, CREAM, pop(t, T22 - 0.05, 0.25), -3)
        if t >= TFLAT and t < TIN: label(c, "ONE FLAT RATE", 545, 634, 30, CORAL, 800, a=lin(t, TFLAT, TFLAT + 0.2))
    if bx and bx[3] >= 1: irs_box(c, bx[0], bx[1], bx[2], bx[3], bx[4])
    elif bx: pass
    if bx and bx[3] < 1 and t >= TIN + 0.3: irs_box(c, bx[0], bx[1], bx[2], bx[3], bx[4])   # the wedge is inside: the box front covers it
    am = arm1(t)
    if am: payroll_arm(c, ARM_BASE, am[0], am[1], tag=1.0 if t >= TARM else 0.0)

# ------------------------------------------------------------------ scene 2: the return (a counter with FORM 1040 on its front)
RX, RY, RS = 520.0, 770.0, 1.45                                                   # the wedge on the return: apex, scale
BOX2 = (840.0, 440.0)
KN_ANG = A0 + A12
def s_return(c, t):
    ground9(c); t0 = CUT[1]
    c.drawRect(R(330 + 10, 960 + 12, 1000, GYF), F(NAVY, 35)); box(c, RR(330, 960, 1010, GYF + 4, 14), NAVY, 7)
    c.drawRect(R(310, 930, 1030, 972), F("#EDE6D6")); c.drawRect(R(310, 930, 1030, 972), S(NAVY, 6))
    label(c, "FORM 1040", 600, 1050, 76, CREAM, 900); label(c, "TAX RETURN · 2026", 600, 1130, 38, GOLD, 800)
    drop = E("back", (t - t0) / 0.35); bxy = (BOX2[0], -200 + (BOX2[1] + 200) * drop)
    lid = 1 - E("io", (t - TOPEN) / 0.2) if t < TKEEP + 0.2 else E("io", (t - TLID2) / 0.18)
    irs_box(c, bxy[0], bxy[1], 1.0, lid)
    out = E("out", (t - TOUT) / 0.4); ap = mix((BOX2[0] - 60, BOX2[1] - 20), (RX, RY), out); sc = RS * (0.6 + 0.4 * out) if t >= TOUT else 0
    split = E("out", (t - TCUTK) / 0.25) if t >= TCUTK else 0.0
    if sc > 0 and t < TCUTK: piece(c, ap[0], ap[1], A0, A0 + A22, sc)
    elif sc > 0:
        am = math.radians(A0 + A12 / 2); off12 = (38 * split * math.cos(am), 38 * KY * split * math.sin(am) - 20 * split)
        keep = E("io", (t - TKEEP) / 0.4); p12 = mix((ap[0] + off12[0], ap[1] + off12[1]), (BOX2[0] - 70, BOX2[1] - 10), keep); s12 = sc * (1 - 0.35 * keep)
        hop = E("in", (t - THOME) / 0.5); p10 = mix(ap, (-450, 420), hop) if t >= THOME else ap
        if t < TLID2: piece(c, p12[0], p12[1], A0, A0 + A12, s12)
        piece(c, p10[0], p10[1] - 30 * math.sin(math.pi * min(1, hop)) if t >= THOME else p10[1], A0 + A12, A0 + A22, sc, 1.0)
        if TKEEP + 0.2 <= t: irs_box(c, bxy[0], bxy[1], 1.0, lid)
        if TSTEP - 0.1 <= t < TKEEP + 0.1: plate(c, "12% ≈ $240", 790, 700, 44, TEAL, CREAM, pop(t, TSTEP - 0.1, 0.25) * (1 - lin(t, TKEEP, TKEEP + 0.1)), -3)
    if sc > 0 and t < THOME:                                                          # its flag: BONUS -> PAY
        fl = 1 - 2 * E("io", (t - TPLAIN + 0.1) / 0.3); fx, fy = RX + 95, RY - 10
        if t < TCUTK + 0.1 or True:
            wig = 7 * math.sin(2 * math.pi * 1.6 * (t - TOUT)) * (1 - lin(t, TPLAIN + 0.4, TPLAIN + 0.8))
            if fl >= 0: flag(c, fx, fy, "BONUS", None, min(1, out) * 0.9, GOLD, NAVY, fl, wig)
            else: flag(c, fx, fy, "PAY", None, 0.9, CREAM, NAVY, fl, wig)
    if TKNIFE <= t < TCUTK + 0.6:                                                       # the 12% knife comes down along its line
        u = E("io", (t - TKNIFE) / (TCUTK - TKNIFE)); ua = E("in", (t - TCUTK - 0.2) / 0.4); am = math.radians(KN_ANG)
        rim = (RX + CR * RS * math.cos(am), RY + CR * RS * KY * math.sin(am)); lift = 300 * (1 - u) + 500 * ua
        a_ = (RX + 30, RY - 40 - lift); b_ = (rim[0] + 40, rim[1] - 50 - lift)
        p = skia.Path(); p.moveTo(*a_); p.lineTo(*b_); p.lineTo(b_[0], b_[1] - 34); p.lineTo(a_[0], a_[1] - 52); p.close(); c.drawPath(p, F(STEEL)); c.drawPath(p, S(NAVY, 6))
        h0 = (a_[0] - 150, a_[1] - 60); c.drawLine(a_[0] - 6, a_[1] - 26, *h0, S(NAVY, 46)); c.drawLine(a_[0] - 6, a_[1] - 26, *h0, S(TEAL, 32))
        plate(c, "12%", a_[0] - 120, a_[1] - 130, 40, TEAL, CREAM, 1.0, -8)
        if t >= TCUTK: c.drawLine(RX, RY, rim[0], rim[1], S(NAVY, 5, 255 * (1 - lin(t, TCUTK + 0.15, TCUTK + 0.3))))
    P = A.params(t, fat=fat_of(share(t)), bills=3); walt(c, 175.0, GYF, 0.85, P)

# ------------------------------------------------------------------ scene 3: home: the piece flies in and drops into the gap
def s_home(c, t):
    ground9(c); table(c)
    u = E("io", (t - CUT[2]) / (TLAND - CUT[2])); arc = math.sin(math.pi * u)
    if t < TLAND:
        piece(c, CX, CY, A0 + A22, A0 + 360)
        flag(c, CX - 175, CY - 25, "BONUS", "$2,000", 1.0)
    else:
        piece(c, CX, CY, A0 + A12, A0 + 360)
        flag(c, CX - 175, CY - 25, "BONUS", "$2,000", 1.0)
        if t < TLAND + 0.5: k = lin(t, TLAND, TLAND + 0.5); c.drawOval(R(CX - CR * (1 + 0.3 * k), CY - CR * KY * (1 + 0.3 * k), CX + CR * (1 + 0.3 * k), CY + CR * KY * (1 + 0.3 * k)), S(GOLD, 8, 255 * (1 - k)))
    if TLOOP0 > 0 and t >= TPART - 0.3: piece(c, CX, CY, A0, A0 + A12, ghost=True, a=E("out", (t - TPART + 0.3) / 0.3))
    P = A.params(t, fat=fat_of(share(t)), bills=3); walt(c, WX, GYF, 1.0, P)
    if t < TLAND:                                                                     # the piece, in front of Walt, flying home
        st = (1350.0, 520.0); ap = mix(st, (CX, CY), u); piece(c, ap[0], ap[1] - 160 * arc, A0 + A12, A0 + A22, 1.0)
        tag_ = mix((st[0] + 40, st[1] - 120), (CX + 160, CY - 150), u)
        label(c, "REFUND", tag_[0], tag_[1] - 160 * arc, 34, GOLD, 900)
    if t >= T200: plate(c, "+$200", CX + 110, CY + 175, 56, GOLD, NAVY, pop(t, T200, 0.25), -4)
    stroke(c, LOOP, LOOPB, lin(t, TLOOP0, TLOOP1)) if t >= TLOOP0 else None
    NOTE.draw(c, lin(t, TW0, TW1)); PEN.draw(c, t)

_am = math.radians(A0 + A12 / 2)
LOOP, LOOPB = loop(CX + 0.62 * CR * math.cos(_am), CY + 0.62 * CR * KY * math.sin(_am) + 18, 96, 56, random.Random(12), rot=-4)
NOTE = Note("and that one?", (560, 640), -4.0, 88)
PEN = Pencil(TLOOP0 - 0.35, start=(1350.0, 1150.0), away=(120, 80)).trace(LOOP, TLOOP0, TLOOP1).write(NOTE, TW0, TW1)

# ------------------------------------------------------------------ title, end plate, camera
TITLES = {"A": ("YOUR BONUS: −22%*", "ONLY 12% WAS OWED")}
TITLE_V = os.environ.get("TITLE", "A"); HOOK_TAG = os.environ.get("HOOK_TAG", "")
def plate_fit(c, txt, x, y, size, maxw, col, fg, sc, rot, a):
    while text(txt, size, fg, 900).width() > maxw and size > 24: size -= 2
    plate(c, txt, x, y, size, col, fg, sc, rot, a=a)
def title_card(c, t):
    """the title first, to the viewer; it flies up as the story starts. The figures hold for the example, so a footnote says so."""
    if t >= TITLE_OUT + 0.35: return
    ko = E("in", (t - TITLE_OUT) / 0.35); sc = (1.0 - 0.25 * ko) * (1.0 + 0.05 * (1 - E("out", t / 0.4))); dy = -260 * ko; a = 1 - ko
    big, small = TITLES[TITLE_V]
    plate_fit(c, big, 540, 196 + dy, 86, 850, CORAL, CREAM, sc, -2, a); plate_fit(c, small, 540, 300 + dy, 50, 820, CREAM, NAVY, sc, -2, a)
    label(c, "*example: a $2,000 bonus · single · tax year 2026", 540, 364 + dy, 27, NAVY, 700, a=a * 0.85)
def end_plate(c, t):
    if t >= TEND - 0.1:
        k = pop(t, TEND - 0.1, 0.3); plate(c, "THE ANATOMY OF A TAX REFUND", 540, 150, 38, NAVY, CREAM, k, -2); label(c, "full video on the channel", 540, 222, 30, CORAL, 800, a=lin(t, TEND + 0.15, TEND + 0.45))

SCENES = [s_table, s_return, s_home]
def cam(t):
    k = scene_of(t); t0, t1 = CUT[k], CUT[k + 1]
    if k == 0:
        u0 = E("io", (t - (CS("c1") - 0.25)) / 0.45)
        z = 1.0 - 0.16 * (1 - u0) + 0.05 * E("io", (t - TCUT1 + 0.2) / 0.5) - 0.05 * E("io", (t - TBOX) / 0.4); return z, 560, 980 - 160 * u0
    if k == 1: return 1.0 + 0.04 * lin(t, t0, t1), 600, 860
    return 1.0 + 0.05 * E("io", (t - TLOOP0) / 0.6), 600, 860

# ------------------------------------------------------------------ chips (sources and exact figures), outside the camera
CHIPS = [(CS("c1"), CS("c2") - 0.05, "Example: a $2,000 December bonus · single · tax year 2026"),
         (CS("c3"), CS("c4") - 0.05, "IRS Pub. 15 (2026): flat 22% on supplemental wages · $2,000 × 22% = $440"),
         (CS("c4"), CUT[1] - 0.02, "An employer may use the flat 22%, it doesn't have to · income tax only"),
         (CS("c6"), CS("c7") - 0.05, "IRS IR-2025-103: the 12% step, tax year 2026 · 12% of $2,000 = $240"),
         (CS("c8"), CS("c9") - 0.05, "exact: $440 − $240 = $200, part of a ≈ $3,850 refund"),
         (CS("c9"), TEND - 0.2, "Sources: IRS Pub. 15 (2026) · IR-2025-103 · Form 1040 (2026)")]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
film.scenes(CUT, SCENES); film.chips(CHIPS); film.short(cam, title_card, end_plate, HOOK_TAG)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = []
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    [P_(x, "whoosh") for x in (0.35, TN + 0.35, TN + 0.95, TY + 0.15, TY + 0.75, TT - 0.1, TT + 0.55)]; P_(TITLE_OUT, "whoosh")
    P_(TFLAG, "pop"); P_(TWHOLE, "sparkle"); P_(TARM, "whoosh"); P_(TCUT1, "zip"); P_(TCUT2, "zip"); P_(TLIFT, "whoosh"); P_(T22 - 0.05, "pop")
    P_(TBOX, "pop"); P_(TIN + 0.3, "thud"); P_(TLID, "tick"); P_(TFLY, "whoosh")
    P_(CUT[1], "whoosh"); P_(CUT[1] + 0.35, "thud"); P_(TOPEN, "tick"); P_(TOUT, "whoosh"); P_(TPLAIN, "tick")
    P_(TKNIFE, "whoosh"); P_(TCUTK, "zip"); P_(TSTEP - 0.1, "pop"); P_(TKEEP, "whoosh"); P_(TLID2, "tick"); P_(THOME, "whoosh")
    P_(CUT[2], "whoosh"); P_(TLAND, "thud"); P_(TLAND + 0.05, "sparkle"); P_(T200, "pop")
    [P_(TLOOP0 + 0.1 * i, "tick") for i in range(6)]; [P_(TW0 + 0.1 * i, "tick") for i in range(8)]; P_(TEND - 0.1, "pop"); P_(TEND + 0.2, "sparkle")
    return E_

if __name__ == "__main__": film.cli(events)
