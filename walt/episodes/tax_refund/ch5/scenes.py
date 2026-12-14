"""The Anatomy of a Tax Refund (Walt #2), chapter 5 "Three stamps". 16:9, 60 fps, voice D @ 1.0, long-form tempo, Walt v1.5.
Own plot: the film rewinds to the end of January: the day dial spins back, the calendar flips to JAN, the brick leaves Walt the way it came
and he is thin again. The owner's pencil presses SEND and the return shoots up a tube. What comes back first is not money but a tag on a
string, with three empty rings. Walt hops over to it and waits. A day later the first stamp lands (return received). The tag changes once a
day, overnight, and checking more often changes nothing; Walt checks anyway: he jumps to see it, tugs its cord, the owner pencils
"any day now...", he tries not looking, he sleeps under it. One morning: refund approved, and the tag shows a date. Then: refund sent, and Walt is not calm.
For most refunds all three land in less than 21 days (a row of 21 boxes fills and stops one short). It rarely travels as paper (a check
flutters down and fades); it comes straight in, along a dotted line. Two bricks arrive on it. One is hooked back out: not all of them.
Made under "fewer numbers" (growth-plan-decisions.md, 10 Dec 2026) and "fill with action, not data" (owner, 11 Dec 2026 12:12): the voice
says one figure (less than 21 days) and one anchor (three stamps); the rest is Walt waiting.
Figures: episodes/tax_refund/figures.py and sources.json (opened 11 Dec 2026): IRS, Where's My Refund? (about 24 hours after e-filing;
updated once a day, overnight; Return Received, Refund Approved, Refund Sent); IR-2025-94 (less than 21 days when e-filed, direct deposit,
no issues; paper refund checks phased out); IR-2026-43 (2026 season: over 98% of refunds by direct deposit).
usage: walt build tax_refund/ch5 · walt sheet tax_refund/ch5 T ... · walt check tax_refund/ch5"""
import math, random
import skia
from waltkit.scene import *
from waltkit.marks import T, L, pin, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I
from waltkit.props.pencil import Note, Pencil
from waltkit.props.plate import wipe
from episodes.tax_refund.figures import F as FG   # FG: the figures (F is the fill paint of waltkit.draw)
from episodes.tax_refund.props import brick, walt, calendar, BRW, BRH
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS
NDAYS = int(FG["refund_days"]); assert NDAYS == 21
DGOLD, WOOD, WOODD = "#B98A26", "#B88A55", "#8A6236"

CUT = [0.0, CS("c3") - 0.4, CS("c7") - 0.4, CS("c12") - 0.4, CS("c15") - 0.4, DUR]   # rewind and send · the tag, day one · checking · stamps two and three · 21 days, the way in
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
def flight(a, b, u, arc): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - arc * 4 * u * (1 - u))

# ================================================================== the set: one wall
WY, WS, BSP, DEPTH = 885, 0.88, 1.15, 30.0
POS_A, POS_C = 300.0, 860.0; HOPD, NHOP = 0.36, 4; HDX = (POS_C - POS_A) / NHOP       # Walt by the calendar; Walt under the tag (four hops apart)
CALX, CALY = 190, 70                                                             # the wall calendar
BOX = (520.0, 486.0, 720.0, 604.0); TUBX = 585.0; BTN = (668.0, 545.0)            # the terminal on the wall, its tube, its SEND button
CLK, CLR = (880.0, 240.0), 86.0                                                   # the day dial: one turn of the hand is one day
TAG = (1130.0, 300.0, 1730.0, 520.0); NAIL = (1430.0, 118.0); RX, RY, RR_ = [1250.0, 1430.0, 1610.0], 382.0, 52.0
STAMPS = [("RETURN", "RECEIVED", -10.0), ("REFUND", "APPROVED", 7.0), ("REFUND", "SENT", -5.0)]
CORD0, HANDLE = (1146.0, 520.0), (1100.0, 640.0)                                  # the pull cord at the tag's corner
SX0, SPITCH, SBW, SY = 1152.0, 578.0 / 21, 21.0, 600.0                            # the row of 21 days
LANE = 440.0                                                                      # the way in: a dotted line at the height of Walt's top
def s2b(x, y, wx_): return ((x - wx_) / WS, (y - WY) / WS + LEG1)                  # screen -> Walt's body units

# ------------------------------------------------------------------ beats
TREW = WT("c1", "rewind"); TOUT = TREW + 0.12; TJAN = WT("c1", "january"); TFLIP = TJAN - 0.2
TRET = WT("c2", "return"); TFILE = WT("c2", "files"); TSEND = WT("c2", "gone")
THOPE = WT("c3", "back") - 0.1; TTAGD = WT("c3", "tag") - 0.3; TTAGL = TTAGD + 0.4
TR3 = WT("c4", "three"); TTEASE = WT("c4", "stamps") - 0.1; TTRIP = CE("c4") + 0.12; TARRC = TTRIP + NHOP * (HOPD + 0.04)
TNOTH = WT("c5", "nothing"); TD1 = CE("c5") + 0.15; TT2 = TD1 + 2.15                # the stamp looks in a second time, and leaves again
TS1 = WT("c6", "lands"); TL1 = WT("c6", "return")
TD2 = WT("c7", "once") - 0.1; TTAGW = WT("c7", "tag"); TCHG = WT("c8", "nothing")
TPK1 = CE("c9") + 0.1; TTUG1 = TPK1 + 0.62
TPK2 = CE("c10") + 0.12; TTUG2 = TPK2 + 0.5; TP0 = TTUG2 + 0.42; TW0, TW1 = TP0 + 0.5, TP0 + 1.05
TNL = WT("c10b", "not") - 0.1; TPEEKB = CE("c10b") + 0.45; TSNAP = TPEEKB + 0.55; TGIVE = TSNAP + 0.5   # he tries not looking: back turned, a peek, caught, gives up
TSL0 = WT("c11", "sleeps"); TD3 = CE("c11") + 0.1; TWAKE = WT("c12", "morning")
TS2 = WT("c12", "approved") - 0.05; TDATE = WT("c12", "date"); TD4 = CE("c12") + 0.12
TS3 = WT("c13", "sent") - 0.05; TJOY = WT("c14", "calm") - 0.35
T21A = WT("c15", "most"); T3L = WT("c15", "all"); T21B = WT("c15", "less"); T21 = WT("c15", "twenty-one"); T21E = T21 + 0.5
TPAP = WT("c16", "paper") - 0.75; TANY = WT("c16", "anymore"); TSWP = WT("c16", "nearly") + 0.05; TSTR = WT("c16", "straight")
TARR = WT("c17", "arrive") - 0.25; TGHO = TARR + 0.45; TNOT = WT("c18", "not") - 0.05; TALL = max(WT("c18", "them"), TNOT + 0.5)
TS = [TS1, TS2, TS3]; TLAB = [TL1, TS2 + 0.3, TS3 + 0.3]
assert TARRC < CS("c5") and TD1 + 1.9 < TT2 and TT2 + 0.7 < CS("c6") + 0.25 and CS("c6") + 0.25 + 0.36 < TS1 - 0.3 and TD3 + 2.1 < CUT[3] and TD4 + 1.1 < TS3 - 0.3 and TW1 + 1.0 < CS("c10b") and TGIVE + 0.4 < CS("c11"), "a beat does not fit its gap"

# ------------------------------------------------------------------ Walt on the floor: hops (start, dx px, height px)
HOPS = [(TTRIP + i * (HOPD + 0.04), HDX, 66.0) for i in range(NHOP)] + [(TPK1, 0.0, 84.0), (TPK2, 0.0, 84.0), (TSNAP, 0.0, 42.0), (TJAN + 0.55, 0.0, 40.0), (CS("c6") + 0.25, 0.0, 50.0), (CE("c16") + 0.1, 0.0, 46.0)] + [(TJOY + 0.44 * i, 0.0, 74.0) for i in range(3)]
def wx(t): return POS_A + sum(dx * E("io", (t - t0) / HOPD) for t0, dx, _ in HOPS if t >= t0)
def lift(t): return sum(h * math.sin(math.pi * (t - t0) / HOPD) for t0, _, h in HOPS if t0 <= t < t0 + HOPD) / WS
FAT = Track(1.12).to(TOUT, 0.82, 0.3, "out")
def asleep(t): return TSL0 + 0.35 <= t < TWAKE

# ------------------------------------------------------------------ the day dial
ANG = Track(720.0).to(0.0, 0.0, max(0.6, TFLIP + 0.25), "io").to(TD1, 360.0, 1.9, "io").to(TD2, 720.0, 1.1, "io").to(TD3, 900.0, 0.9, "io").to(TD3 + 1.3, 1080.0, 0.8, "io").to(TD4, 1440.0, 1.1, "io")
def night(t): return clamp(-math.cos(math.radians(ANG(t))) * 1.5) * (0.15 if t < TJAN + 0.3 else 1.0)
def dial(c, t):
    x, y = CLK; c.drawCircle(x + 7, y + 9, CLR, F(NAVY, 34)); c.drawCircle(x, y, CLR, F(WHITE)); c.save(); c.clipRect(R(x - CLR, y, x + CLR, y + CLR)); c.drawCircle(x, y, CLR, F(NAVY, 215)); c.restore()
    c.drawCircle(x, y - 50, 15, F(GOLD)); c.drawCircle(x, y - 50, 15, S(NAVY, 3))
    for q in range(8): a = math.radians(45 * q); c.drawLine(x + 21 * math.cos(a), y - 50 + 21 * math.sin(a), x + 27 * math.cos(a), y - 50 + 27 * math.sin(a), S(DGOLD, 3))
    c.drawCircle(x, y + 50, 15, F(CREAM)); c.drawCircle(x + 9, y + 45, 13, F("#39415C"))                    # a moon
    for dx, dy in ((-42, 30), (40, 26), (-24, 62), (30, 64)): c.drawCircle(x + dx, y + dy, 2.5, F(CREAM))
    c.drawLine(x - CLR, y, x + CLR, y, S(NAVY, 3)); c.drawCircle(x, y, CLR, S(NAVY, 7))
    a = math.radians(ANG(t) - 90); c.drawLine(x, y, x + (CLR - 20) * math.cos(a), y + (CLR - 20) * math.sin(a), S(CORAL, 9)); c.drawCircle(x, y, 9, F(NAVY))

# ------------------------------------------------------------------ the calendar, the terminal, the capsule
def cal(c, t):
    if TFLIP <= t < TFLIP + 0.3:                                                  # the page flips back
        u = (t - TFLIP) / 0.3; k = abs(1 - 2 * u); c.save(); c.translate(0, CALY + 125); c.scale(1, max(0.04, k)); c.translate(0, -(CALY + 125)); calendar(c, CALX, CALY, "FEB" if u < 0.5 else "JAN"); c.restore()
    else: calendar(c, CALX, CALY, "FEB" if t < TFLIP else "JAN")
def card_y(t): return 466.0 if t < TSEND else 466.0 - 700.0 * E("in", (t - TSEND) / 0.3)
def terminal(c, t):
    x0, y0, x1, y1 = BOX; c.drawRect(R(TUBX - 26, -30, TUBX + 26, y0 + 4), F(WHITE, 110))   # the tube, behind what is in it
    kc = pop(t, TRET - 0.25, 0.25); cy = card_y(t)
    if kc > 0 and cy > -80:                                                       # the return: a small Form 1040 standing in the tube
        c.save(); c.translate(TUBX, cy); c.scale(kc, kc); box(c, RR(-21, -36, 21, 36, 3), PAPER2, 3.5); L(c, "1040", 0, -14, 15, NAVY, LORA, 700)
        for i in range(3): c.drawLine(-13, 4 + 10 * i, 13, 4 + 10 * i, S(NAVY, 2, 110))
        c.restore()
    g = max(0.0, dmp(t - TSEND, 3.0, 0.3)); c.drawRect(R(TUBX - 26, -30, TUBX + 26, y0 + 4), S(NAVY, 5)); c.drawLine(TUBX - 16, 40, TUBX - 16, 300, S(WHITE, 5, 200))
    if TSEND <= t < TSEND + 0.45: yg = y0 - (y0 + 60) * E("out", (t - TSEND) / 0.45); c.drawRect(R(TUBX - 23, yg - 40, TUBX + 23, yg), F(GOLD, 150))
    c.drawRRect(RR(x0 + 8, y0 + 10, x1 + 8, y1 + 10, 12), F(NAVY, 30)); box(c, RR(x0, y0, x1, y1, 12), PAPER2, 6); c.drawRect(R(TUBX - 30, y0 - 6, TUBX + 30, y0 + 10), F(NAVY))
    L(c, "RETURN", TUBX, y0 + 52, 16, NAVY, MONT, 800, a=0.8); c.drawLine(TUBX - 34, y0 + 70, TUBX + 34, y0 + 70, S(NAVY, 2.5, 120))
    kb = 1 - 0.22 * (lin(t, TFILE, TFILE + 0.06) - lin(t, TFILE + 0.2, TFILE + 0.32)) + 0.12 * g
    c.save(); c.translate(*BTN); c.scale(kb, kb); c.drawCircle(3, 5, 27, F(NAVY, 60)); c.drawCircle(0, 0, 27, F(CORAL)); c.drawCircle(0, 0, 27, S(NAVY, 5)); L(c, "SEND", 0, 1, 14, CREAM, MONT, 900); c.restore()
PENB = Pencil(TFILE - 0.6).trace([BTN, BTN], TFILE - 0.02, dur=0.24)                 # the owner files it: the pencil presses SEND

# ------------------------------------------------------------------ the tag
def tag_rot(t):
    r = 6.0 * dmp(t - TTAGL, 1.4, 0.16) + sum(1.5 * dmp(t - x, 2.2, 0.2) for x in TS) + 2.4 * dmp(t - TTAGW, 1.8, 0.2) + 3.6 * dmp(t - TTUG1 - 0.22, 1.5, 0.17) + 3.6 * dmp(t - TTUG2 - 0.2, 1.5, 0.17)
    return r + 2.2 * (lin(t, TTUG1, TTUG1 + 0.14) - lin(t, TTUG1 + 0.2, TTUG1 + 0.26)) + 2.2 * (lin(t, TTUG2, TTUG2 + 0.12) - lin(t, TTUG2 + 0.17, TTUG2 + 0.23))
def handle_at(t):
    """the cord's handle on screen (it swings with the tag)"""
    r = math.radians(tag_rot(t)); dx, dy = HANDLE[0] - NAIL[0], HANDLE[1] - NAIL[1]; return (NAIL[0] + dx * math.cos(r) - dy * math.sin(r), NAIL[1] + dx * math.sin(r) + dy * math.cos(r))
def check_mark(c, x, y, s, col):
    p = skia.Path(); p.moveTo(x - 20 * s, y + 2 * s); p.lineTo(x - 6 * s, y + 17 * s); p.lineTo(x + 23 * s, y - 19 * s); c.drawPath(p, S(col, 10 * s))
def tag(c, t):
    if t < TTAGD: return
    x0, y0, x1, y1 = TAG; dy = -640.0 * (1 - E("out", (t - TTAGD) / 0.4)); c.save(); c.translate(0, dy); pin(c, *NAIL)
    c.translate(*NAIL); c.rotate(tag_rot(t)); c.translate(-NAIL[0], -NAIL[1])
    c.drawLine(NAIL[0], NAIL[1], NAIL[0], y0 + 18, S(NAVY, 4)); c.drawLine(CORD0[0], CORD0[1], HANDLE[0], HANDLE[1] - 14, S(NAVY, 3.5)); c.drawCircle(HANDLE[0], HANDLE[1], 14, S(DGOLD, 7)); c.drawCircle(HANDLE[0], HANDLE[1], 14, S(NAVY, 2.5))
    c.drawRRect(RR(x0 + 9, y0 + 12, x1 + 9, y1 + 12, 16), F(NAVY, 32)); box(c, RR(x0, y0, x1, y1, 16), PAPER2, 6); c.drawCircle(NAIL[0], y0 + 18, 8, F(CREAM)); c.drawCircle(NAIL[0], y0 + 18, 8, S(NAVY, 3.5))
    for i, (l1, l2, rot) in enumerate(STAMPS):
        kr = 1 + 0.16 * max(0.0, dmp(t - TR3 - 0.18 * i, 3.0, 0.3)); c.drawCircle(RX[i], RY, RR_ * kr, F(CREAM)); c.drawCircle(RX[i], RY, RR_ * kr, S(NAVY, 3.5, 170, dash=(9, 7)))
        if t >= TS[i]:                                                            # the stamp's mark, and what it says
            ks = stamp(t, TS[i], 0.16, 1.9) * (1 + 0.28 * max(0.0, dmp(t - T3L - 0.22 * i, 3.0, 0.3))); c.save(); c.translate(RX[i], RY); c.rotate(rot); c.scale(ks, ks); c.drawCircle(0, 0, 47, F(CORAL, 36)); c.drawCircle(0, 0, 47, S(CORAL, 8)); c.drawCircle(0, 0, 36, S(CORAL, 3)); check_mark(c, 0, 0, 1.0, CORAL); c.restore()
            for j, txt in enumerate((l1, l2)): wipe(c, txt, RX[i] - T(txt, 22, NAVY, MONT, 800).width() / 2 + 4, 456 + 25 * j, 22, MONT, 800, lin(t, TLAB[i] + 0.1 * j, TLAB[i] + 0.3 + 0.1 * j))
    if t >= TDATE:                                                                # approved: the tag shows a date
        k = pop(t, TDATE, 0.25); c.save(); c.translate(1690, 282); c.rotate(6); c.scale(k, k); c.drawRect(R(-40, -44, 46, 56), F(NAVY, 32)); box(c, RR(-45, -50, 45, 50, 6), WHITE, 4)
        c.save(); c.clipRRect(RR(-45, -50, 45, 50, 6), True); c.drawRect(R(-45, -50, 45, -26), F(CORAL)); c.restore(); c.drawRRect(RR(-45, -50, 45, 50, 6), S(NAVY, 4))
        for r_ in range(3):
            for q in range(4): c.drawRect(R(-34 + q * 18, -16 + r_ * 20, -34 + q * 18 + 13, -16 + r_ * 20 + 14), F(GOLD if (r_, q) == (1, 2) else GRID))
        c.drawCircle(-34 + 2 * 18 + 6.5, -16 + 20 + 7, 15, S(NAVY, 3.5)); pin(c, 0, -44); c.restore()
    c.restore()
def stamper(c, t):
    """the stamp that comes down on a ring and leaves; before the first one it only looks in"""
    pos = None
    for t0 in (TTEASE, TT2):
        if t0 <= t < t0 + 0.7: u = (t - t0) / 0.7; pos = (RX[0], -90 + 250 * math.sin(math.pi * u) ** 0.8)
    for i, ts in enumerate(TS):
        if ts - 0.25 <= t < ts: pos = (RX[i], -160 + (RY + 160) * E("in", (t - ts + 0.25) / 0.25))
        elif ts <= t < ts + 0.12: pos = (RX[i], RY)
        elif ts + 0.12 <= t < ts + 0.5: pos = (RX[i], RY - (RY + 160) * E("io", (t - ts - 0.12) / 0.38))
    if pos is None: return
    x, y = pos; c.drawRect(R(x - 15, y - 132, x + 15, y - 28), F(WOOD)); c.drawRect(R(x - 15, y - 132, x + 15, y - 28), S(NAVY, 5)); c.drawCircle(x, y - 140, 24, F(WOODD)); c.drawCircle(x, y - 140, 24, S(NAVY, 5))
    c.drawRRect(RR(x - 54, y - 30, x + 54, y - 4, 6), F(NAVY)); c.drawRect(R(x - 48, y - 6, x + 48, y + 2), F(CORAL))

# ------------------------------------------------------------------ 21 days; paper; the way in
def days(c, t):
    if t < T21A: return
    nfill = (NDAYS - 1) * lin(t, T21B, T21E)                                       # it fills while the number is said, and stops one short of 21
    for i in range(NDAYS):
        k = pop(t, T21A + 0.02 * i, 0.2)
        if k <= 0: continue
        x = SX0 + SPITCH * i + SPITCH / 2; last = i == NDAYS - 1; on = i < int(nfill + 1e-6) and not last; kb = k * (1 + 0.3 * max(0.0, dmp(t - T21E, 3.0, 0.3)) if last else 1.0)
        c.save(); c.translate(x, SY + 13); c.scale(kb, kb); c.drawRect(R(-SBW / 2, -13, SBW / 2, 13), F(GOLD if on else WHITE)); c.drawRect(R(-SBW / 2, -13, SBW / 2, 13), S(CORAL if last else NAVY, 3.5 if last else 2.5, dash=(5, 4) if last else None)); c.restore()
    plate(c, f"LESS THAN {NDAYS} DAYS", (TAG[0] + TAG[2]) / 2, 690, 34, NAVY, CREAM, stamp(t, T21, 0.2, 1.8), -2, pad=18)
def paper(c, t):
    """a paper check comes down the old way, and fades"""
    if t < TPAP: return
    u = clamp((t - TPAP) / 1.5); x = 560 + 80 * math.sin(u * 3.2 * math.pi) * (1 - u) - (760 * E("in", (t - TSWP) / 0.7) if t >= TSWP else 0.0); y = -70 + 880 * E("io", u); rot = 20 * math.sin(u * 3.2 * math.pi + 0.8) * (1 - u) - 6 * u; g = lin(t, TANY, TANY + 0.35); a = 1 - 0.72 * g
    c.save(); c.translate(x, y); c.rotate(rot); r = R(-105, -48, 105, 48)
    if g < 1: c.drawRect(R(-99, -40, 111, 56), F(NAVY, 30 * (1 - g))); c.drawRect(r, F(WHITE, 255 * (1 - g)))
    c.drawRect(r, S(NAVY, 4, 255 * a, dash=(10, 7) if g > 0.5 else None)); L(c, "PAY TO", -92, -26, 15, NAVY, MONT, 800, "l", a=0.8 * a)
    for yy, x1 in ((-6, 60), (14, 20)): c.drawLine(-92, yy, x1, yy, S(NAVY, 2.5, 130 * a))
    c.drawRect(R(40, 8, 94, 34), S(NAVY, 2.5, 160 * a)); c.restore()
def way_in(c, t, top):
    if t < TSTR: return
    k = E("out", (t - TSTR) / 0.5); x1 = POS_C - 150; c.drawLine(-10, LANE, -10 + (x1 + 10) * k, LANE, S(NAVY, 5, 200, dash=(4, 16)))
    if t >= TARR:                                                                 # Walt's: in fast, then slowly closer
        u = E("out", (t - TARR) / 0.4); bx = -150 + 490 * u + 22 * max(0.0, t - TARR - 0.4); brick(c, bx, LANE + 5 * math.sin(t * 3.1), 0.8, -3 * (1 - u))
    if t >= TGHO:                                                                 # another one, behind it: hooked back out
        u = E("out", (t - TGHO) / 0.4); v = E("in", (t - TALL) / 0.3) if t >= TALL else 0.0; gx = -150 + 290 * u - 480 * v; gy = LANE + 5 * math.sin(t * 3.1 + 1.4)
        brick(c, gx, gy, 0.8, 0.0, ghost=1.0)
        if t >= TNOT:
            h = -330 * (1 - E("out", (t - TNOT) / 0.3)); p = skia.Path(); p.moveTo(gx - 420 + h, gy - 92); p.lineTo(gx + 44 + h, gy - 92); p.cubicTo(gx + 118 + h, gy - 92, gx + 118 + h, gy - 10, gx + 92 + h, gy + 16)
            c.drawPath(p, S(NAVY, 17)); c.drawPath(p, S(WOOD, 9))

# ================================================================== the scene
NOTE = Note("any day now...", (1430, 648), -3.0, 84); PEN = Pencil(TP0).write(NOTE, TW0, TW1)
assert T("any day now...", 84, PENCIL, CAVEAT, 700).width() < 620
def s_wall(c, t):
    ground(c); cal(c, t); terminal(c, t); dial(c, t); tag(c, t); stamper(c, t); days(c, t)
    x = wx(t); P = A.params(t, fat=FAT(t), bills=0 if t < TOUT + 0.5 else 1, lift=lift(t), sq=1 + (0.035 * math.sin(2 * math.pi * 0.5 * (t - TSL0)) if asleep(t) else 0.0)); top = WY - WS * (LEG1 + 380 * P["sq"])
    if asleep(t): P["blink"] = 1.0
    if t < TOUT + 0.55:                                                           # the brick leaves the way it came
        home = (POS_A, top - WS * BSP * (BRH / 2 - DEPTH))
        if t < TOUT: brick(c, home[0], home[1] - WS * P["bill_lift"], BSP * WS)
        else: u = (t - TOUT) / 0.55; p = flight(home, (-180.0, 300.0), E("in", u), 120); brick(c, p[0], p[1], BSP * WS * (1 - 0.2 * u), -30 * u)
    way_in(c, t, top); paper(c, t)
    if TTUG1 - 0.3 <= t < TTUG1 + 0.5 or TTUG2 - 0.3 <= t < TTUG2 + 0.45: P["armR"] = arm_tug(t, x)
    walt(c, x, WY, WS, P)
    if asleep(t):
        for i in range(3): tz = (t - TSL0) % 1.3; label(c, "Z", x + 118 + 40 * i + 26 * tz, top - 4 - 52 * i - 56 * tz, 38 + 15 * i, NAVY, 800, a=(0.7 - 0.14 * i) * lin(t, TSL0 + 0.35, TSL0 + 0.7), rot=-12)
    if TFILE - 0.6 <= t < TFILE + 1.0: PENB.draw(c, t)
    if t < CUT[3]: NOTE.draw(c, lin(t, TW0, TW1)); PEN.draw(c, t) if TP0 <= t < TW1 + 0.6 else None
    n = night(t)
    if n > 0.01: c.drawRect(R(-300, -300, W + 300, H + 300), F("#141A33", 100 * n))
def arm_tug(t, x):
    """his right hand goes to the cord's handle, pulls, lets go"""
    t0 = TTUG1 if t < TTUG1 + 0.6 else TTUG2; h = handle_at(t); hb = s2b(h[0], h[1], x); rest = (196.0, -76.0); k = lin(t, t0 - 0.3, t0 - 0.04) - lin(t, t0 + 0.24, t0 + 0.45)
    return (rest[0] + (hb[0] - rest[0]) * k, rest[1] + (hb[1] - rest[1]) * k)

# ================================================================== Walt's acting (one Actor; a cut() at every scene change)
REST_L, REST_R = (-196, -76), (196, -76); UP_L, UP_R = (-205, -318), (205, -318)
A = Actor("happy", (0.0, -0.3), REST_L, REST_R)
A.look.to(0.15, (0.5, -0.9), 0.3, "io"); A.face(TOUT, "surprised", 0.12); A.kick("sq", TOUT, 1.2).kick("tab", TOUT, 5); A.look.to(TOUT + 0.05, (-0.95, -0.6), 0.4, "io")
A.arms(TOUT + 0.1, L=(-215, -300), dur=0.35); A.arms(TOUT + 0.75, L=REST_L, dur=0.45); A.face(TOUT + 0.6, "worried", 0.25, br=0.6); A.look.to(TFLIP, (-0.4, -0.95), 0.14, "out"); A.kick("sq", TJAN + 0.1, 0.5)
A.look.to(TJAN + 0.45, (0.0, -0.98), 0.14, "out"); A.kick("sq", TJAN + 0.55 + HOPD, 0.8); A.arms(TJAN + 0.95, L=(-232, -150), R=(232, -150), dur=0.4); A.face(TJAN + 0.95, "worried", 0.25, br=0.8); A.arms(CS("c2") - 0.15, L=REST_L, R=REST_R, dur=0.4)   # he feels for it: gone
A.look.to(TRET - 0.25, (0.95, -0.25), 0.14, "out"); A.face(TRET, "think", 0.3); A.look.to(TFILE - 0.3, (0.98, 0.15), 0.3, "io"); A.face(TFILE, "surprised", 0.16); A.kick("sq", TFILE + 0.02, 0.6)
A.look.to(TSEND, (0.9, -0.3), 0.12, "out"); A.look.to(TSEND + 0.05, (0.75, -0.98), 0.3, "io"); A.face(TSEND + 0.15, "aha", 0.22); A.kick("sq", TSEND + 0.1, 0.7)
# the tag, day one
A.cut(CUT[1], "happy", (0.7, -0.9), 0.25, 0.0, REST_L, REST_R)
A.arms(THOPE, L=UP_L, R=UP_R, dur=0.42); A.kick("sq", THOPE + 0.3, -0.6); A.look.to(TTAGD, (0.98, -0.75), 0.14, "out"); A.look.to(TTAGD + 0.1, (0.98, -0.45), 0.35, "io")
A.face(TTAGL + 0.1, "worried", 0.25, br=0.7); A.arms(TTAGL + 0.25, L=REST_L, R=REST_R, dur=0.5); A.kick("sq", TTAGL + 0.45, 0.6)
A.look.to(TR3, (0.98, -0.4), 0.14, "out"); A.face(TR3 + 0.1, "think", 0.3); A.look.to(TTEASE, (0.9, -0.9), 0.14, "out"); A.face(TTEASE + 0.2, "surprised", 0.16); A.look.to(TTEASE + 0.5, (0.98, -0.4), 0.3, "io")
A.face(TTRIP - 0.05, "neutral", 0.2, br=0.4); A.look.to(TTRIP, (0.95, -0.1), 0.14, "out")
for _i in range(NHOP): A.kick("sq", HOPS[_i][0] + HOPD, 0.9).kick("tab", HOPS[_i][0] + HOPD, 3)
A.look.to(TARRC, (0.9, -0.7), 0.3, "io"); A.face(TARRC + 0.1, "happy", 0.25)
A.face(TNOTH, "neutral", 0.3); A.look.to(TNOTH + 0.3, (0.9, -0.65), 0.2, "io"); A.look.to(TD1, (-0.1, -0.98), 0.3, "io"); A.kick("tab", TD1 + 0.5, 3).kick("tab", TD1 + 0.95, 3).kick("tab", TD1 + 1.4, 3)
A.face(TD1 + 0.9, "worried", 0.3, br=0.4); A.look.to(TD1 + 1.75, (0.9, -0.7), 0.25, "io")
A.look.to(TT2, (0.75, -0.95), 0.14, "out"); A.arms(TT2 + 0.12, L=UP_L, R=UP_R, dur=0.35); A.face(TT2 + 0.15, "joy", 0.18); A.arms(TT2 + 0.72, L=REST_L, R=REST_R, dur=0.4); A.face(TT2 + 0.75, "worried", 0.25, br=0.7); A.look.to(TT2 + 0.7, (0.85, -0.6), 0.25, "io")
A.look.to(CS("c6") + 0.15, (0.05, -0.98), 0.14, "out"); A.kick("sq", CS("c6") + 0.25 + HOPD, 0.8)
A.look.to(TS1 - 0.25, (0.75, -0.95), 0.14, "out"); A.kick("sq", TS1, 1.1).kick("tab", TS1, 5); A.face(TS1 + 0.03, "surprised", 0.14); A.face(TS1 + 0.5, "joy", 0.22); A.look.to(TS1 + 0.1, (0.8, -0.6), 0.25, "io"); A.arms(TS1 + 0.5, L=UP_L, R=UP_R, dur=0.4); A.arms(CE("c6") - 0.3, L=REST_L, R=REST_R, dur=0.45)
# checking
A.cut(CUT[2], "happy", (0.85, -0.6), 0.25, 0.0, REST_L, REST_R)
A.arms(CS("c7") + 0.1, R=(215, -236), dur=0.45, lead="R"); A.pdirR.to(CS("c7") + 0.1, -25.0, 0.01); A.gesture(CS("c7") + 0.4, "pointR", 1.0); A.gesture(TD2 + 0.9, "pointR", 0.0, 0.25); A.arms(TD2 + 1.0, R=REST_R, dur=0.45)
A.look.to(TD2, (-0.1, -0.98), 0.14, "out"); A.face(TD2 + 0.2, "think", 0.3); A.look.to(TD2 + 1.0, (0.85, -0.6), 0.25, "io")
A.turn.to(CS("c8") + 0.1, 0.0, 0.4); A.look.to(CS("c8") + 0.1, (-0.2, 0.1), 0.3, "io"); A.face(CS("c8") + 0.3, "smug", 0.3); A.arms(CS("c8") + 0.15, L=(-150, -40), R=(150, -40), dur=0.4); A.kick("sq", TCHG, 0.5); A.arms(TPK1 - 0.15, L=REST_L, R=REST_R, dur=0.3)
A.look.to(CS("c9") + 0.15, (0.6, -0.2), 0.14, "out"); A.look.to(CS("c9") + 0.45, (-0.2, 0.1), 0.14, "out"); A.tremble.to(CS("c9") + 0.3, 0.3, 0.3)
A.turn.to(TPK1 - 0.15, 0.3, 0.2); A.tremble.to(TPK1 - 0.1, 0.0, 0.1); A.face(TPK1 - 0.1, "worried", 0.16, br=0.6); A.look.to(TPK1 - 0.1, (0.85, -0.85), 0.12, "out"); A.kick("sq", TPK1 + HOPD, 0.9).kick("tab", TPK1 + HOPD, 4)
A.look.to(TTUG1 - 0.25, (0.98, 0.3), 0.14, "out"); A.look.to(TTUG1 + 0.25, (0.9, -0.7), 0.2, "io"); A.face(TTUG1 + 0.5, "worried", 0.25, br=0.3); A.kick("sq", TTUG1 + 0.2, 0.6)
A.turn.to(CS("c10") - 0.1, 0.0, 0.35); A.look.to(CS("c10") - 0.1, (-0.2, 0.1), 0.3, "io"); A.face(CS("c10"), "neutral", 0.25)
A.turn.to(TPK2 - 0.12, 0.3, 0.16); A.look.to(TPK2 - 0.1, (0.85, -0.85), 0.12, "out"); A.face(TPK2 - 0.05, "worried", 0.16, br=0.8); A.kick("sq", TPK2 + HOPD, 0.9).kick("tab", TPK2 + HOPD, 4)
A.look.to(TTUG2 - 0.2, (0.98, 0.3), 0.12, "out"); A.look.to(TTUG2 + 0.2, (0.9, -0.7), 0.2, "io"); A.kick("sq", TTUG2 + 0.18, 0.6)
A.look.to(TP0 + 0.3, (0.98, 0.25), 0.2, "io"); A.face(TW0 + 0.2, "think", 0.3); A.look.to(TW1 + 0.2, (0.0, 0.05), 0.14, "out"); A.turn.to(TW1 + 0.25, 0.0, 0.4); A.face(TW1 + 0.3, "worried", 0.25, br=0.8); A.arms(TW1 + 0.25, L=(-232, -150), R=(232, -150), dur=0.4); A.arms(TW1 + 1.0, L=REST_L, R=REST_R, dur=0.45)
A.turn.to(TNL - 0.25, -0.5, 0.35); A.look.to(TNL - 0.2, (-0.9, -0.05), 0.2, "io"); A.face(TNL, "smug", 0.25); A.arms(TNL, L=(-150, -40), R=(150, -40), dur=0.4); A.kick("tab", TNL + 0.5, 3)
A.look.to(TPEEKB, (0.9, -0.55), 0.25, "io"); A.brow.to(TPEEKB, 0.8, 0.2); A.kick("sq", TPEEKB + 0.1, 0.4); A.look.to(TSNAP, (-0.9, -0.05), 0.1, "out"); A.brow.to(TSNAP, 0.0, 0.15); A.kick("sq", TSNAP + HOPD, 0.7)
A.turn.to(TGIVE, 0.3, 0.35); A.look.to(TGIVE, (0.9, -0.7), 0.25, "io"); A.face(TGIVE + 0.1, "worried", 0.25, br=0.5); A.arms(TGIVE, L=REST_L, R=REST_R, dur=0.45)
A.look.to(TSL0 - 0.2, (0.5, -0.6), 0.3, "io"); A.face(TSL0, "neutral", 0.3); A.look.to(TSL0 + 0.2, (0.0, 0.7), 0.3, "io"); A.kick("sq", TSL0 + 0.35, -0.8)
# stamps two and three
A.cut(CUT[3], "neutral", (0.0, 0.7), 0.0, 0.0, REST_L, REST_R)
A.face(TWAKE, "surprised", 0.14); A.kick("sq", TWAKE, 0.8); A.turn.to(TWAKE, 0.3, 0.3); A.look.to(TWAKE + 0.05, (0.85, -0.8), 0.14, "out")
A.kick("sq", TS2, 1.1).kick("tab", TS2, 5); A.face(TS2 + 0.05, "joy", 0.2); A.arms(TS2 + 0.15, L=UP_L, R=UP_R, dur=0.4); A.arms(TDATE - 0.3, L=REST_L, R=REST_R, dur=0.45)
A.look.to(TDATE, (0.98, -0.85), 0.14, "out"); A.face(TDATE + 0.1, "aha", 0.22); A.kick("sq", TDATE + 0.1, 0.6)
A.look.to(TD4, (-0.1, -0.98), 0.14, "out"); A.face(TD4 + 0.1, "think", 0.3); A.kick("tab", TD4 + 0.4, 3).kick("tab", TD4 + 0.8, 3); A.look.to(TD4 + 1.0, (0.9, -0.75), 0.2, "io")
A.kick("sq", TS3, 1.2).kick("tab", TS3, 5); A.face(TS3 + 0.03, "surprised", 0.14, br=0.9); A.look.to(TS3 + 0.1, (0.98, -0.7), 0.2, "io")
A.face(TJOY - 0.1, "joy", 0.2); A.arms(TJOY - 0.1, L=UP_L, R=UP_R, dur=0.35); A.tremble.to(TJOY, 0.35, 0.2); A.tremble.to(TJOY + 1.5, 0.0, 0.3)
for _i in range(3): A.kick("sq", TJOY + 0.44 * _i + HOPD, 0.9).kick("tab", TJOY + 0.44 * _i + HOPD, 4)
A.arms(TJOY + 1.5, L=REST_L, R=REST_R, dur=0.45); A.look.to(TJOY + 1.6, (0.0, 0.05), 0.14, "out"); A.turn.to(TJOY + 1.6, 0.0, 0.35); A.face(TJOY + 1.7, "neutral", 0.3, br=0.3); A.kick("sq", TJOY + 1.85, 0.5)   # he pulls himself together
# 21 days, the way in
A.cut(CUT[4], "happy", (0.98, 0.3), 0.3, 0.0, REST_L, REST_R)
A.look.to(T21A, (0.98, 0.35), 0.14, "out"); A.arms(T3L - 0.15, R=(215, -236), dur=0.4, lead="R"); A.pdirR.to(T3L - 0.15, -25.0, 0.01); A.gesture(T3L + 0.15, "pointR", 1.0); A.look.to(T3L, (0.98, -0.5), 0.14, "out"); A.gesture(T21B - 0.1, "pointR", 0.0, 0.2); A.arms(T21B, R=REST_R, dur=0.4); A.look.to(T21B, (0.7, 0.35), 0.14, "out"); A.look.to(T21B + 0.1, (0.98, 0.35), max(0.3, T21E - T21B - 0.1), "io"); A.kick("sq", T21, 0.8).kick("tab", T21, 4); A.face(T21 + 0.05, "aha", 0.22); A.face(T21E + 0.6, "happy", 0.3)
A.turn.to(TPAP + 0.1, -0.3, 0.4); A.look.to(TPAP + 0.1, (-0.6, -0.9), 0.3, "io"); A.look.to(TPAP + 0.5, (-0.75, 0.55), 1.0, "io"); A.face(TPAP + 0.5, "think", 0.3); A.face(TANY + 0.1, "neutral", 0.3, br=0.5); A.kick("sq", TANY + 0.2, 0.5)
A.turn.to(TSTR - 0.1, -0.5, 0.35); A.look.to(TSTR, (-0.98, -0.3), 0.14, "out"); A.face(TSTR + 0.2, "happy", 0.3); A.arms(TSTR + 0.3, L=(-232, -150), R=(232, -150), dur=0.45); A.kick("sq", CE("c16") + 0.1 + HOPD, 0.8)
A.face(TARR + 0.05, "joy", 0.18); A.kick("sq", TARR + 0.1, 1.0).kick("tab", TARR + 0.1, 4); A.arms(TARR + 0.1, L=UP_L, R=UP_R, dur=0.4); A.kick("sq", TGHO + 0.3, 0.5)
A.look.to(TNOT, (-0.98, -0.45), 0.14, "out"); A.face(TNOT + 0.15, "surprised", 0.16, br=0.7); A.kick("sq", TALL + 0.05, -0.8); A.face(TALL + 0.3, "worried", 0.25, br=0.8); A.tremble.to(TALL + 0.2, 0.3, 0.3)
A.arms(TALL + 0.5, L=(-215, -250), R=(215, -250), dur=0.5); A.look.to(TALL + 0.9, (-0.9, -0.2), 0.3, "io"); A.tremble.to(TALL + 1.4, 0.0, 0.4); A.kick("sq", TALL + 1.5, 0.5)
A.blinks = [TOUT + 0.9, TJAN + 0.6, TFILE + 0.5, TSEND + 0.8, CUT[1] + 0.4, TTAGL + 0.8, TR3 + 0.7, TARRC + 0.5, TNOTH + 0.7, TD1 + 0.6, TD1 + 1.2, TS1 + 0.9, CUT[2] + 0.35, TD2 + 0.7, TCHG + 0.4, TTUG1 + 0.8, TTUG2 + 0.7, TW1 + 0.6, TNL + 0.8, TGIVE + 0.5,
            TWAKE + 0.5, TS2 + 0.8, TDATE + 0.7, TD4 + 0.6, TS3 + 0.8, TJOY + 1.7, CUT[4] + 0.35, T21E + 0.4, TPAP + 0.9, TANY + 0.7, TSTR + 0.7, TARR + 0.8, TALL + 0.8, TALL + 1.8]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
SCENES = [s_wall, s_wall, s_wall, s_wall, s_wall]
ZOOM = [(1.05, 480, 540), (1.0, W / 2, 560), (1.04, 1150, 520), (1.06, 1300, 470), (1.0, W / 2, 560)]
CHIPS = [(CS("c2"), CUT[1] - 0.05, "Walt's example: the return is e-filed at the end of January"),
         (CS("c3") + 0.3, CS("c5") - 0.1, "IRS, Where's My Refund?: three statuses · Return Received, Refund Approved, Refund Sent"),
         (CS("c5"), CUT[2] - 0.05, "IRS, Where's My Refund?: the status appears about a day after an e-filed return"),
         (CS("c7"), CS("c9") - 0.1, "IRS, Where's My Refund?: “Information is updated once a day, overnight.”"),
         (CS("c9"), CUT[3] - 0.05, "Walt's example: the days shown here are an illustration, not a schedule"),
         (CS("c12"), CS("c13") - 0.1, "IRS, Where's My Refund?: once approved, the tool shows the date the refund is due out"),
         (CS("c13"), CUT[4] - 0.05, "IRS, Where's My Refund?: Refund Sent · a deposit can take a few days to show up"),
         (CS("c15"), CS("c16") - 0.1, f"IRS IR-2025-94: under {NDAYS} days when e-filed, with direct deposit and no issues"),
         (CS("c16"), CS("c17") - 0.1, "IRS IR-2026-43: paper checks are being phased out · nearly all refunds go by direct deposit"),
         (CS("c17"), DUR - 0.4, "Sources: IRS, Where's My Refund? · IRS IR-2025-94 · IRS IR-2026-43 · opened 11 Dec 2026")]
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    def day(t0, d, n=6): [P_(t0 + d * (i + 0.5) / n, "tick") for i in range(n)]
    P_(0.03, "whoosh"); [P_(0.12 + 0.16 * i, "tick") for i in range(5)]; P_(TOUT, "pop"); P_(TOUT + 0.05, "whoosh"); P_(TOUT + 0.3, "step"); P_(TFLIP, "zip"); P_(TFLIP + 0.3, "thud"); P_(TJAN + 0.35, "tick")
    P_(TRET - 0.25); P_(TRET, "tick"); P_(TFILE - 0.6, "whoosh"); P_(TFILE, "thud"); P_(TFILE + 0.2, "tick"); P_(TSEND, "zip"); P_(TSEND + 0.05, "whoosh"); P_(TSEND + 0.4, "sparkle")
    P_(THOPE, "whoosh"); P_(TTAGD, "zip"); P_(TTAGL, "thud"); P_(TTAGL + 0.25, "tick"); P_(TTAGL + 0.6, "tick"); [P_(TR3 + 0.18 * i) for i in range(3)]; P_(TTEASE, "whoosh"); P_(TTEASE + 0.35, "tick")
    for t0, dx, h in HOPS: P_(t0, "step"); P_(t0 + HOPD, "thud")
    P_(TNOTH + 0.3, "tick"); day(TD1, 1.9, 7); P_(TT2, "whoosh"); P_(TT2 + 0.35, "tick"); P_(TT2 + 0.75, "step"); P_(TD1 + 0.5, "step"); P_(TD1 + 1.4, "step")
    for i, ts in enumerate(TS): P_(ts - 0.25, "whoosh"); P_(ts, "thud"); P_(ts + 0.14, "sparkle"); P_(TLAB[i] + 0.1, "tick"); P_(TLAB[i] + 0.3, "tick")
    P_(TTAGW, "tick"); day(TD2, 1.1, 5); P_(TCHG - 0.6, "step"); P_(TCHG, "tick"); P_(CS("c9") + 0.15, "tick"); P_(CS("c9") + 0.45, "tick")
    P_(TTUG1 - 0.3, "whoosh"); P_(TTUG1 + 0.1, "zip"); P_(TTUG1 + 0.24, "tick"); P_(TTUG1 + 0.6, "tick"); P_(TTUG2 - 0.3, "whoosh"); P_(TTUG2 + 0.08, "zip"); P_(TTUG2 + 0.2, "tick"); P_(TTUG2 + 0.55, "tick")
    P_(TP0, "whoosh"); [P_(TW0 + (TW1 - TW0) * i / 8, "tick") for i in range(8)]; P_(TW1 + 0.3, "step"); P_(TW1 + 1.0, "tick")
    P_(TNL - 0.25, "step"); P_(TNL + 0.5, "tick"); P_(TPEEKB, "zip"); P_(TSNAP, "pop"); P_(TSNAP + HOPD, "thud"); P_(TGIVE, "step"); P_(TSL0 + 0.35, "step"); day(TD3, 0.9, 4); P_(TD3 + 1.1, "tick"); day(TD3 + 1.3, 0.8, 4); P_(TWAKE, "pop"); P_(TWAKE + 0.2, "step")
    P_(TDATE); P_(TDATE + 0.25, "tick"); day(TD4, 1.1, 5); P_(TJOY - 0.1, "whoosh")
    [P_(T21A + 0.06 * i, "tick") for i in range(0, NDAYS, 3)]; [P_(T21B + (T21E - T21B) * i / 8, "tick") for i in range(8)]; [P_(T3L + 0.22 * i) for i in range(3)]; P_(T21, "thud"); P_(T21E, "pop"); P_(T21E + 0.5, "sparkle")
    P_(TPAP, "whoosh"); P_(TPAP + 0.5, "tick"); P_(TPAP + 1.0, "tick"); P_(TPAP + 1.5, "step"); P_(TANY, "zip"); P_(TSWP, "whoosh"); P_(TSTR, "zip"); P_(TSTR + 0.3, "whoosh"); P_(TSTR + 0.5, "tick")
    P_(TARR, "whoosh"); P_(TARR + 0.4, "tick"); P_(TARR + 0.5, "step"); P_(TGHO, "whoosh"); P_(TGHO + 0.4, "tick"); P_(TNOT, "zip"); P_(TNOT + 0.3, "tick"); P_(TALL, "whoosh"); P_(TALL + 0.3, "thud"); P_(TALL + 0.5, "step"); P_(TALL + 1.5, "tick")
    return E_

if __name__ == "__main__": film.cli(events)
