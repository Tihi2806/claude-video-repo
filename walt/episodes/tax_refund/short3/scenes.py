"""Walt Short #3 "The claim counter" (from The Anatomy of a Tax Refund, chapter 7 "The clock"). 9:16, 60 fps, voice D @ 0.95, Shorts tempo,
Walt v1.5 (mitt gloves) driven by Actor; made from the frame of episodes/paycheck/short1 (title card, chips, subtitles, end plate, modes).
Own plot: on the first Friday of January a hook drops from a dry-cleaner's rail, clips one bill off Walt and carries it away in a garment bag;
it comes back to him at the claim counter almost 14 months later, the same size, with no interest in the bag.
Own set (new to the channel): the dry-cleaner's rail with garment bags on trolleys, the claim counter with its bell, the flip board
(date + months away), the roller blind with the IRS's 45 days, the 1040 as a claim ticket. Not used: chapter 7's clothesline, wall calendar,
hourglass, shelf and gate; chapter 3's flat stamp; Short "One checkbox"'s checkbox on a string, PAYROLL drawer and height board.
Title (acted out under it from frame 0): a bag with Walt's bill rides off the left edge, the flip board runs the months, the bag comes back
in from the right and stops over Walt; then the whole thing rewinds to January and the story starts.
Figures: episodes/tax_refund/figures.py (extra_wk, away_mo, away_days, int_days; FIRST_FRI, EFILE, REFUND_BY) and sources.json
(irs-p15t-2026, irs-refunds / IR-2025-94, irs-interest). The voice says three: about seventy dollars, almost fourteen months, 45 days.
usage: walt build tax_refund/short3 · walt sheet tax_refund/short3 T ... · walt check tax_refund/short3"""
import math, os, datetime
import skia
from waltkit.scene import *
from waltkit.marks import PENCIL, CAVEAT
from waltkit.props.pencil import Note, Pencil
from episodes.tax_refund.figures import F as FG   # FG: the figures (F is the fill paint of waltkit.draw)
from episodes.tax_refund.props import walt
from waltkit.rig import LEG1, BH1
film = Film(__file__, layout="short", tail=None)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS
VW, VH = film.VW, film.VH
D = datetime.date
FIRST_FRI, EFILE = D(2026, 1, 2), D(2027, 1, 29)                                  # as figures.py (chapter 7): the first Friday of 2026; e-filed end of January
REFUND_BY = FIRST_FRI + datetime.timedelta(days=int(FG["away_days"]))
assert FIRST_FRI.weekday() == 4 and EFILE.weekday() == 4 and (REFUND_BY - EFILE).days == FG["refund_days"] == 21

# ================================================================== the figures behind the pictures (every rounding asserted)
assert round(FG["extra_wk"]) == 70 and 69.5 <= FG["extra_wk"] < 70.5                 # "about seventy dollars" a Friday (exact $70.11)
assert FG["tax_nobonus"] == FG["wh_std_yr"]                                           # unchecked, payroll lands on the tax: the $70 is "more than his tax needs"
assert FG["away_days"] == (REFUND_BY - FIRST_FRI).days == 413 and 13.5 < FG["away_mo"] < 14   # "almost fourteen months" (13.6)
assert int(FG["int_days"]) == 45 and FG["weeks"] == 52
DEADLINE = D(2027, 4, 15); INT_FROM = DEADLINE + datetime.timedelta(days=45)
assert INT_FROM == D(2027, 5, 30) and (INT_FROM - DEADLINE).days == FG["int_days"] and REFUND_BY == D(2027, 2, 19) < DEADLINE   # Walt's came early
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
def months_away(d): return (d - FIRST_FRI).days * 12 / 365.25                       # the board's "months away" (as figures.away_mo)
assert abs(months_away(REFUND_BY) - FG["away_mo"]) < 0.01

GYF = 1240                                                                         # floor line
WX, WY, WS = 380.0, float(GYF), 0.95                                                # Walt: feet, scale
RAIL_Y = 470.0                                                                      # the dry-cleaner's rail
CNT = (612, 1010, 922, GYF)                                                         # the claim counter (x0, top, x1, floor)
BELL = (842.0, 1010.0)
BOARD = (690, 760, 920, 946)                                                        # the flip board over the counter
LIT = {TEAL: "#7CCFC9", GOLD: "#F2C55C", CORAL: "#F28B72"}                          # text on the dark board

# ------------------------------------------------------------------ beats (all from the voice)
TITLE_OUT = CS("c1") - 0.15
TS_ = 0.0; TP_ = WT("c0", "part"); TF_ = WT("c0", "fourteen"); TH_ = WT("c0", "home")
T_FRI = CS("c1"); T_PAY = WT("c1", "payday")
T_HOOK = WT("c2", "holds") - 0.1; T_GRAB = WT("c2", "seventy") - 0.05; T_UP = T_GRAB + 0.35
T_GO = CS("c3") + 0.05; T_GONE = CE("c3") + 0.1
T_EV0, T_EV1 = CS("c4"), CE("c4") + 0.15
T_RET = WT("c5", "files") - 0.1; T_TICKET = CS("c5b"); T_DING = WT("c5b", "ticket")
T_BACK0 = CS("c6"); T_BACK1 = CE("c6") - 0.05
T_TAKE = CS("c7") - 0.05; T_SAME = WT("c7", "size") - 0.1
T_SHAKE0, T_SHAKE1 = WT("c8", "shakes") - 0.05, CE("c8") + 0.1
T_NOTHING = CS("c9")
CUT = [0.0, CS("c10") - 0.15, CS("c11") - 0.15, DUR]                               # the shop · the blind (close) · the shop
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
T_45 = WT("c10b", "forty-five") if any(w["text"].lower().startswith("forty") for w in film.CUES["c10b"]["words"]) else CS("c10b")
T_EARLY = WT("c11", "early") - 0.05
T_TUCK = CS("c12") + 0.1; T_EXACT = WT("c12", "exactly")
TEND = CE("c12") + 0.15

# the Fridays that follow (c4): one bag per beat, the board runs Feb..Dec 2026
N_EV = 8
EV = [T_EV0 + 0.1 + (T_EV1 - T_EV0 - 0.35) * i / (N_EV - 1) for i in range(N_EV)]

# ------------------------------------------------------------------ Walt's money: the body is the chart (exaggerated, floored)
def fat_of(t):
    f = 1.08
    if t >= TITLE_OUT:
        f -= 0.07 * E("out", (t - T_GRAB) / 0.25) if t >= T_GRAB else 0.0
        for e in EV: f -= 0.022 * E("out", (t - e) / 0.2) if t >= e else 0.0
        if t >= T_TUCK + 0.35: f += 0.07 * E("back", (t - T_TUCK - 0.35) / 0.3)
    return max(0.72, f)
def bills_of(t):
    if t < TITLE_OUT: return 4
    n = 4 - (t >= T_GRAB) - (t >= EV[3])
    return n + (t >= T_TUCK + 0.35)

# ------------------------------------------------------------------ Walt's acting
A = Actor("happy", (0.0, -0.2))
A.cut(0.0, "happy", (0.0, -0.6))
# title: his bill rides away left, the board runs, it comes back from the right: Walt follows it with his eyes, then the rewind
A.look.to(0.35, (-0.95, -0.6), 0.15, "out"); A.turn.to(0.4, -0.45, 0.3); A.face(0.35, "surprised", 0.15); A.face(0.9, "worried", 0.25)
A.arms(0.4, L=(-300, -330), dur=0.25, ez="out", lead="L"); A.arms(1.2, L=(-196, -76), dur=0.3)
A.look.to(1.5, (0.75, -0.95), 0.15, "out"); A.turn.to(1.55, 0.35, 0.3); A.face(1.6, "think", 0.25)
A.look.to(TF_ - 0.1, (0.95, -0.7), 0.12, "out"); A.turn.to(TF_, 0.45, 0.25)
A.look.to(TH_ - 0.25, (0.0, -1.0), 0.15, "out"); A.turn.to(TH_ - 0.2, 0.0, 0.3); A.face(TH_ - 0.2, "aha", 0.2)
A.arms(TH_ - 0.15, (-230, -420), (230, -420), 0.25, "back"); A.kick("sq", TH_ - 0.1, -1.0).kick("lift", TH_ - 0.1, 8)
# story: payday
A.cut(TITLE_OUT + 0.15, "joy", (0.05, -0.4), 0.0, 0.0); A.kick("sq", TITLE_OUT + 0.15, 1.4).kick("lift", TITLE_OUT + 0.15, -9)
A.arms(T_FRI + 0.05, (-210, -300), (210, -300), 0.3, "back"); A.arms(T_PAY + 0.3, (-196, -76), (196, -76), 0.3)
for i, tk in enumerate((T_FRI + 0.5, T_FRI + 0.95, T_FRI + 1.4, T_PAY + 0.55)):                                      # payday hops
    A.kick("sq", tk, 1.3).kick("lift", tk, -10).kick("sway", tk, 5 * (-1) ** i).kick("tab", tk, 5)
A.arms(T_FRI + 0.7, (-235, -330), (180, -260), 0.2, "io"); A.arms(T_FRI + 1.15, (-180, -260), (235, -330), 0.2, "io")
A.face(T_PAY - 0.05, "happy", 0.25); A.gesture(T_PAY, "thumbR"); A.gesture(T_HOOK - 0.2, "thumbR", 0.0, 0.15)
A.look.to(T_HOOK, (0.0, -1.0), 0.12, "out"); A.face(T_HOOK + 0.05, "surprised", 0.12)
A.kick("sq", T_GRAB, 1.5).kick("lift", T_GRAB, -10).kick("tab", T_GRAB, 6); A.face(T_GRAB + 0.2, "worried", 0.25)
A.arms(T_UP, (-230, -450), (230, -450), 0.22, "out"); A.arms(T_UP + 0.45, (-196, -76), (196, -76), 0.3)
for i, tk in enumerate((T_UP + 0.7, T_UP + 1.1, T_UP + 1.5, T_UP + 1.9)):                                                 # hops for it, too short
    A.kick("sq", tk, 1.1).kick("lift", tk, -9).kick("sway", tk, 4 * (-1) ** i); A.look.to(tk, (0.15 * (-1) ** i, -1.0), 0.1, "out")
A.arms(T_UP + 0.75, (-215, -400), (215, -400), 0.18, "out"); A.arms(T_UP + 1.05, (-196, -90), (196, -90), 0.2); A.arms(T_UP + 1.45, (-215, -400), (215, -400), 0.18, "out"); A.arms(T_UP + 1.8, (-196, -76), (196, -76), 0.25)             # reaches after it, too late
A.look.to(T_GO + 0.05, (-0.95, -0.85), 0.12, "out"); A.turn.to(T_GO + 0.1, -0.45, 0.3)
A.arms(T_GO + 0.3, R=(-60, -280), dur=0.3, lead="R"); A.arms(T_GONE, R=(196, -76), dur=0.3, lead="R")                 # a small wave after it
for i, e in enumerate(EV):                                                          # every Friday: a flinch, the eyes follow it left
    A.kick("sq", e, 0.9).kick("lift", e, -6).kick("sway", e, 5 * (-1) ** i); A.look.to(e - 0.12, (0.6, -0.9), 0.08, "out"); A.look.to(e + 0.06, (-0.8, -0.9), 0.1, "out")
A.face(EV[2], "worried", 0.3, br=0.5); A.tremble.to(EV[3], 0.25, 0.3); A.tremble.to(T_EV1, 0.0, 0.3)
A.turn.to(EV[0], 0.0, 0.3)
# the return: the 1040 out of his top, onto the counter; the bell
TICK_HOLD = (215, -330); TICK_DOWN = ((CNT[0] + 30 - WX) / WS, (CNT[1] - 30 - (WY - LEG1 * WS)) / WS)
A.face(T_RET - 0.05, "aha", 0.25); A.look.to(T_RET, (0.85, -0.3), 0.12, "out"); A.turn.to(T_RET, 0.35, 0.3)
A.arms(T_RET, R=TICK_HOLD, dur=0.3, ez="back", lead="R"); A.arms(T_TICKET + 0.05, R=TICK_DOWN, dur=0.25, ez="in", lead="R")
A.arms(T_DING + 0.25, R=(196, -76), dur=0.3, lead="R"); A.face(T_DING, "joy", 0.2); A.kick("sq", T_DING, 1.0)
# it comes back: he waits, takes it, holds it up next to the outline from January
A.look.to(T_BACK0, (0.95, -0.95), 0.15, "out"); A.face(T_BACK0 + 0.3, "happy", 0.25)
HOLD = (205, -360)
A.arms(T_TAKE, R=HOLD, dur=0.3, ez="back", lead="R"); A.look.to(T_TAKE + 0.1, (0.7, -0.95), 0.12, "out"); A.face(T_SAME, "think", 0.25)
A.arms(T_SHAKE0, L=(-120, -300), dur=0.25, lead="L"); A.face(T_SHAKE0 + 0.1, "think", 0.2)
A.face(T_NOTHING, "neutral", 0.2, br=0.6); A.look.to(T_NOTHING + 0.05, (0.0, 0.05), 0.12, "out"); A.turn.to(T_NOTHING, 0.0, 0.25)
A.arms(T_NOTHING + 0.1, L=(-196, -76), dur=0.3, lead="L")
# the blind: he reads it (close); then early: smug, tucks the bill back in
A.cut(CUT[1], "think", (0.3, -1.0), 0.2, 0.0, armR=(200, -110))
for i in range(6):                                                                   # he reads the blind: Jan .. the 45 days .. interest
    A.look.to(CUT[1] + 0.3 + 0.75 * i, (-0.5 + 0.3 * i, -1.0), 0.15, "out"); A.kick("sway", CUT[1] + 0.3 + 0.75 * i, 3 * (-1) ** i)
A.face(T_45 + 0.1, "surprised", 0.15); A.kick("sq", T_45 + 0.1, -1.0).kick("lift", T_45 + 0.1, 7); A.face(T_45 + 0.6, "think", 0.25)
A.arms(CUT[1] + 0.35, L=(-230, -300), dur=0.25, ez="back", lead="L"); A.gesture(CUT[1] + 0.45, "pointL"); A.pdirL.to(CUT[1] + 0.4, 120.0, 0.2)
for i, tk in enumerate((CUT[1] + 0.9, CUT[1] + 1.5, CUT[1] + 2.1, CUT[1] + 2.7)):                                    # his finger walks the months
    A.arms(tk, L=(-230 + 90 * i, -330 - 25 * (i % 2)), dur=0.22, ez="io", lead="L"); A.kick("lift", tk, -5)
A.face(WT("c10", "late") - 0.1, "worried", 0.2); A.tremble.to(WT("c10", "late"), 0.3, 0.2); A.tremble.to(T_45, 0.0, 0.2)
A.arms(T_45 + 0.7, L=(-196, -76), dur=0.3, lead="L"); A.gesture(T_45 + 0.6, "pointL", 0.0, 0.2)
A.cut(CUT[2], "aha", (0.6, -0.9), 0.3, 0.0, armR=(200, -110)); A.face(T_EARLY + 0.1, "smug", 0.25)
A.arms(T_TUCK, R=(40, -470), dur=0.3, ez="io", lead="R"); A.arms(T_TUCK + 0.4, R=(196, -76), dur=0.3, lead="R")
A.kick("sq", T_TUCK + 0.35, 1.2).kick("lift", T_TUCK + 0.35, -8); A.face(T_EXACT, "joy", 0.25); A.look.to(T_EXACT, (0.0, -0.2), 0.15, "out"); A.turn.to(T_EXACT, 0.0, 0.3)
A.blinks = [1.1, TF_ + 0.3, TITLE_OUT + 0.5, T_PAY + 0.6, T_GONE + 0.2, EV[4] + 0.1, T_RET + 0.6, T_BACK0 + 0.6, T_SAME + 0.5, T_NOTHING + 0.4, CUT[1] + 0.5, CUT[2] + 0.4, T_EXACT + 0.5]

def held_bill(t):
    """what Walt's right mitt holds: the returned bill (c7..c12)"""
    if T_TAKE + 0.2 <= t < T_TUCK + 0.35: return (1, lambda c, wr: bill(c, wr[0] - 6, wr[1] - 58, -8 + (14 * math.sin(t * 38) if T_SHAKE0 <= t < T_SHAKE1 else 0), 1.15))
    if T_RET + 0.15 <= t < T_TICKET + 0.3: return (1, lambda c, wr: form1040(c, wr[0], wr[1] - 70, 0.9, 8))
    return None
def ws(t): return WS if t < CUT[1] else 0.82                                          # smaller after the cut, under the blind
def wrist(t, P):                                                                     # Walt's right wrist on screen
    s_ = ws(t); return (WX + s_ * P["armR"][0], WY - s_ * LEG1 + s_ * P["armR"][1])

# ------------------------------------------------------------------ drawing kit for this film
def ground9(c, gy=GYF):                                                             # wide margins: the camera zooms out under the title
    c.drawRect(R(-500, -500, VW + 500, gy), F(CREAM))
    for x in range(-510, VW + 520, 60): c.drawLine(x, -500, x, gy, S(GRID, 2))
    for y in range(-520, gy, 60): c.drawLine(-500, y, VW + 500, y, S(GRID, 2))
    c.drawRect(R(-500, gy, VW + 500, VH + 600), F(FLOOR)); c.drawLine(-500, gy, VW + 500, gy, S(NAVY, 6))

def rail(c, t):
    c.drawRect(R(-500, RAIL_Y - 16, VW + 500, RAIL_Y + 8), F("#B9C3C9")); c.drawLine(-500, RAIL_Y - 16, VW + 500, RAIL_Y - 16, S(NAVY, 6)); c.drawLine(-500, RAIL_Y + 8, VW + 500, RAIL_Y + 8, S(NAVY, 6))
    sh = (t * 90) % 120                                                              # the rail's chain runs
    for x in range(-560, VW + 560, 120): c.drawLine(x + sh, RAIL_Y - 4, x + sh + 40, RAIL_Y - 4, S(NAVY, 3, 120))
    for x in (90, 540, 990): c.drawLine(x, -200, x, RAIL_Y - 16, S(NAVY, 8)); c.drawRect(R(x - 18, RAIL_Y - 30, x + 18, RAIL_Y - 14), F(GOLD)); c.drawRect(R(x - 18, RAIL_Y - 30, x + 18, RAIL_Y - 14), S(NAVY, 4))

def form1040(c, x, y, sc=1.0, rot=0.0, a=1.0):
    """Walt's return: a small Form 1040, used as his claim ticket"""
    if a <= 0 or sc <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    box(c, RR(-62, -80, 62, 80, 6), WHITE, 5, a=255 * a); label(c, "1040", -18, -54, 26, NAVY, 900, a=a); label(c, "U.S. return", 24, -52, 11, NAVY, 700, a=0.7 * a)
    for i in range(6): c.drawLine(-46, -22 + 16 * i, 46 - 20 * (i % 2), -22 + 16 * i, S(NAVY, 3, 110 * a))
    c.drawLine(-62, 52, 62, 52, S(NAVY, 3, 200 * a, dash=(8, 6))); label(c, "CLAIM", 0, 66, 16, CORAL, 900, a=a)
    c.restore()

def bag(c, x, top, drop=0.0, full=1.0, tag="", sway=0.0, sc=1.0, ghost=False, bill_a=1.0):
    """a garment bag on a trolley: hook over the rail at x, a cord of length drop, a clear bag with one bill in it, a paper tag"""
    c.save(); c.translate(x, top); c.rotate(sway); c.scale(sc, sc)
    c.drawCircle(0, -4, 12, F(NAVY)); c.drawCircle(0, -4, 5, F(GOLD))                   # trolley wheel on the rail
    c.drawLine(0, 6, 0, 30 + drop, S(NAVY, 5)); c.translate(0, 30 + drop)
    p = skia.Path(); p.moveTo(0, 0); p.quadTo(-10, 6, -6, 14); c.drawPath(p, S(NAVY, 5))          # the hanger's hook
    c.drawLine(0, 14, -78, 44, S(NAVY, 7)); c.drawLine(0, 14, 78, 44, S(NAVY, 7)); c.drawLine(-78, 44, 78, 44, S(NAVY, 7))
    body = RR(-74, 40, 74, 220, 30)
    if not ghost: c.drawRRect(body, F("#D7ECEA", 150))
    if full > 0: bill(c, 0, 120, -6 + 6 * math.sin(sway * 0.2), 1.0 * full, a=bill_a)
    if not ghost:
        c.drawRRect(body, S(NAVY, 5)); c.drawLine(-50, 60, -50, 200, S(WHITE, 6, 170))
        if tag:
            c.drawLine(54, 52, 70, 96, S(NAVY, 3)); box(c, RR(36, 96, 120, 140, 6), WHITE, 4); label(c, tag, 78, 118, 17, NAVY, 900)
    c.restore()

def board(c, t, date, months, hot=0.0):
    """the flip board: the date on top, the months away below (the digits flip at each change)"""
    x0, y0, x1, y1 = BOARD; c.drawLine(x0 + 40, RAIL_Y + 8, x0 + 40, y0, S(NAVY, 4)); c.drawLine(x1 - 40, RAIL_Y + 8, x1 - 40, y0, S(NAVY, 4))
    box(c, RR(x0, y0, x1, y1, 16), NAVY, 6); cx = (x0 + x1) / 2
    put(c, fit_text(date, 28, x1 - x0 - 30, CREAM, 800), cx, y0 + 30)
    c.drawRRect(RR(x0 + 18, y0 + 52, x1 - 18, y1 - 46, 10), F("#141827")); c.drawLine(x0 + 18, (y0 + 52 + y1 - 46) / 2, x1 - 18, (y0 + 52 + y1 - 46) / 2, S(NAVY, 3))
    col = LIT[CORAL] if hot > 0 else CREAM
    put(c, fit_text(months, 50, x1 - x0 - 50, col), cx, y0 + 92)
    label(c, "MONTHS AWAY", cx, y1 - 26, 19, CREAM, 800, a=0.75)

def counter(c, t, ding=-9.0):
    x0, y0, x1, y1 = CNT
    box(c, RR(x0, y0, x1, y1 + 4, 14), "#E9DCC2", 7); c.drawRect(R(x0 + 4, y0 + 4, x1 - 4, y0 + 30), F(TEAL)); c.drawLine(x0, y0 + 30, x1, y0 + 30, S(NAVY, 5))
    label(c, "CLAIM", (x0 + x1) / 2, y0 + 100, 56, NAVY, 900); label(c, "COUNTER", (x0 + x1) / 2, y0 + 158, 40, NAVY, 800)
    k = clamp(1 - (t - ding) / 0.5) if t >= ding else 0.0; bx, by = BELL                # the bell: rings at ding
    c.save(); c.translate(bx, by); c.rotate(10 * k * math.sin(t * 60))
    p = skia.Path(); p.moveTo(-34, 0); p.quadTo(-34, -44, 0, -46); p.quadTo(34, -44, 34, 0); p.close(); c.drawPath(p, F(GOLD)); c.drawPath(p, S(NAVY, 5))
    c.drawRect(R(-42, -6, 42, 2), F(NAVY)); c.drawCircle(0, -50, 7, F(NAVY)); c.restore()
    if k > 0:
        for i in range(3): a_ = -60 + 60 * i; r = 70 + 30 * (1 - k); c.drawLine(bx + r * math.sin(math.radians(a_)) * 0.8, by - 30 - r * math.cos(math.radians(a_)) * 0.8, bx + (r + 22) * math.sin(math.radians(a_)) * 0.8, by - 30 - (r + 22) * math.cos(math.radians(a_)) * 0.8, S(NAVY, 5, 255 * k))

def fit_text(s, size, maxw, col, wght=900):
    im = text(s, size, col, wght)
    while im.width() > maxw and size > 16: size -= 2; im = text(s, size, col, wght)
    return im
def date_str(d): return f"{MONTHS[d.month - 1]} {d.year}"
def flip_date(t):
    """what the board says, as (date, months away, hot)"""
    if t < TITLE_OUT:                                                                # the title: the months run, then the rewind
        u = lin(t, 0.35, TF_ + 0.1); d = FIRST_FRI + datetime.timedelta(days=int(u * FG["away_days"]))
        if t >= TF_ + 0.1: return date_str(REFUND_BY), "ALMOST 14", 1.0
        return date_str(d), str(int(months_away(d))), 0.0
    if t < T_EV0: return "FRI · JAN 2, 2026", "0", 0.0
    if t < T_RET - 0.3:
        u = lin(t, T_EV0, T_EV1); d = FIRST_FRI + datetime.timedelta(days=int(u * 357))   # to the last Friday of 2026 (Dec 25)
        return date_str(d), str(int(months_away(d))), 0.0
    if t < T_BACK0: return "JAN 2027 · FILED", str(int(months_away(EFILE))), 0.0
    return "FEB 2027 · BACK", "ALMOST 14", 1.0
assert (D(2026, 12, 25) - FIRST_FRI).days == 357 and int(months_away(EFILE)) == 12

# ------------------------------------------------------------------ the hero bag (Walt's first $70) and the Fridays' bags
HERO_X, BAG_SC = 700.0, 0.8
BAG_BOT = RAIL_Y + (30 + 220) * BAG_SC                                            # where a bag ends (670)
def hero(t):
    """(x, drop, full, tag, sway, ghost) of the bag that carries the first Friday's bill"""
    if t < TITLE_OUT:                                                                # title: out to the left, back in from the right, stops over Walt
        if t < TF_ - 0.6: u = E("in", lin(t, 0.3, TF_ - 0.6)); return WX - (WX + 260) * u, 0, 1, "≈ $70", 6 * math.sin(t * 7) * (u > 0), False
        u = E("out", lin(t, TF_ - 0.6, TH_ - 0.1)); return VW + 260 - (VW + 260 - WX) * u, 0, 1, "≈ $70", -8 * (1 - u) * math.sin(t * 9), False
    if t < T_HOOK - 0.6: return None
    if t < T_UP:                                                                     # in from the right empty; a clip drops from it to Walt's top bill
        u = E("out", lin(t, T_HOOK - 0.6, T_HOOK)); x = VW + 260 - (VW + 260 - WX) * u
        return x, 0, 1.0 if t >= T_UP - 0.02 else 0.0, "FRI JAN 2", 0.0, False
    if t < T_GO: return WX, 0, 1, "FRI JAN 2", 4 * math.sin((t - T_UP) * 12) * math.exp(-(t - T_UP) * 3), False
    if t < T_GONE: u = E("in", lin(t, T_GO, T_GONE)); return WX - (WX + 260) * u, 0, 1, "FRI JAN 2", 7 * u, False
    if t < T_BACK0: return None
    if t < T_TAKE:                                                                   # back from the right, stops over the counter
        u = E("out", lin(t, T_BACK0, T_BACK1)); x = VW + 260 - (VW + 260 - HERO_X) * u; return x, 0, 1, "FRI JAN 2", -8 * (1 - u) * math.sin(t * 9), False
    return HERO_X, 0, 0.0 if t >= T_TAKE else 1.0, "FRI JAN 2", 5 * math.sin((t - T_TAKE) * 12) * math.exp(-(t - T_TAKE) * 3), False

def friday_bags(t):
    """c4: each Friday a bag runs in from the right, catches a bill thrown up from Walt over him, runs off left"""
    out = []
    for i, e in enumerate(EV):
        u = (t - (e - 0.45)) / 1.1
        if 0 <= u <= 1:
            x = VW + 260 - (VW + 520) * u; got = t >= e + 0.18
            d = datetime.date(2026, 1, 2) + datetime.timedelta(days=7 * (1 + i * 50 // (N_EV - 1)))
            out.append((x, got, f"{MONTHS[d.month - 1]} {d.day}"))
    return out
assert all(datetime.date(2026, 1, 2) + datetime.timedelta(days=7 * (1 + i * 50 // (N_EV - 1))) <= D(2026, 12, 25) for i in range(N_EV))
def thrown_bills(t):
    """c4: the bill that flies up from Walt's top into each passing bag"""
    out = []
    for i, e in enumerate(EV):
        u = (t - e) / 0.2
        if 0 <= u <= 1: out.append((mix((WX, 720), (WX - 30, BAG_BOT - 70), E("out", u)), 1 - u))
    return out

# ------------------------------------------------------------------ the roller blind: the IRS's 45 days, to scale (scenes 2 and 3)
BL = (70, 1010)                                                                      # blind's x range
DAY0, DAY1 = D(2027, 1, 1), D(2027, 7, 1)
def dx(d): return BL[0] + 40 + (BL[1] - BL[0] - 80) * (d - DAY0).days / (DAY1 - DAY0).days
def blind(c, t, k):
    """unrolls from the rail at CUT[1]; k 0..1 how far"""
    if k <= 0: return
    y0, y1 = RAIL_Y + 10, RAIL_Y + 10 + 290 * k
    c.drawRect(R(BL[0] + 8, y0 + 10, BL[1] + 8, y1 + 10), F(NAVY, 40)); c.drawRect(R(BL[0], y0, BL[1], y1), F(WHITE)); c.drawRect(R(BL[0], y0, BL[1], y1), S(NAVY, 6))
    c.drawRRect(RR(BL[0] - 14, y1 - 10, BL[1] + 14, y1 + 14, 12), F(GOLD)); c.drawRRect(RR(BL[0] - 14, y1 - 10, BL[1] + 14, y1 + 14, 12), S(NAVY, 5))
    c.save(); c.clipRect(R(BL[0], y0, BL[1], y1 - 10))
    label(c, "WHEN THE IRS PAYS INTEREST", (BL[0] + BL[1]) / 2, y0 + 40, 34, NAVY, 900)
    ly = y0 + 218
    xd, xi, xw = dx(DEADLINE), dx(INT_FROM), dx(REFUND_BY)
    kb = E("out", lin(t, T_45 - 0.15, T_45 + 0.35))                                  # the 45 days draw out at "forty-five"
    c.drawRect(R(xd, ly - 56, xd + (xi - xd) * kb, ly), F(GOLD, 170)); c.drawRect(R(xd, ly - 56, xd + (xi - xd) * kb, ly), S(NAVY, 4))
    if kb > 0.6: label(c, "45 DAYS", (xd + xi) / 2, ly - 28, 26, NAVY, 900, a=lin(kb, 0.6, 1.0))
    ki = E("out", lin(t, T_45 + 0.3, T_45 + 0.7))
    if ki > 0:
        c.drawRect(R(xi, ly - 56, xi + (BL[1] - 40 - xi) * ki, ly), F(CORAL, 200)); c.drawRect(R(xi, ly - 56, xi + (BL[1] - 40 - xi) * ki, ly), S(NAVY, 4))
        label(c, "INTEREST", xi + (BL[1] - 40 - xi) / 2, ly - 28, 20, CREAM, 900, a=ki)
        for j in range(4):                                                         # coins drop into the interest zone, on a loop
            f = ((t - T_45 - 0.7) * 1.6 + j / 4) % 1; cxj = xi + 20 + j * (BL[1] - 80 - xi) / 3; cyj = ly - 150 + 90 * E("in", f)
            c.drawCircle(cxj, cyj, 11 * ki, F(GOLD, 255 * (1 - f) * ki)); c.drawCircle(cxj, cyj, 11 * ki, S(NAVY, 3, 255 * (1 - f) * ki))
    c.drawLine(BL[0] + 40, ly, BL[1] - 40, ly, S(NAVY, 6))
    for m in range(7):
        d = D(2027, 1 + m, 1) if m < 6 else DAY1; x = dx(d); c.drawLine(x, ly - 12, x, ly + 12, S(NAVY, 5))
        if m < 6: label(c, MONTHS[m], (x + dx(D(2027, 2 + m, 1) if m < 5 else DAY1)) / 2, ly + 30, 22, NAVY, 800)
    c.drawLine(xd, ly - 96, xd, ly + 14, S(CORAL, 6)); plate(c, "DEADLINE APR 15", xd, ly - 112, 20, CORAL, CREAM, 1.0 + 0.12 * E("out", 1 - lin(t, WT("c10", "late"), WT("c10", "late") + 0.4)) * (t >= WT("c10", "late")), 3 * math.sin(t * 4), pad=12)
    kw = E("back", lin(t, CUT[1] + 0.25, CUT[1] + 0.55))                              # Walt's refund: a pin with his bill on it
    if kw > 0:
        c.drawLine(xw, ly - 70 * kw, xw, ly, S(TEAL, 6)); c.drawCircle(xw, ly, 12, F(TEAL)); c.drawCircle(xw, ly, 12, S(NAVY, 4))
        bill(c, xw, ly - 70 * kw - 26 + 5 * math.sin(t * 5), -6 + 4 * math.sin(t * 3.3), 0.6 * kw); plate(c, "WALT'S · FEB 19", xw - 30, ly - 140, 20, TEAL, CREAM, kw, -2, pad=12)
    if t >= T_EARLY:
        plate(c, "EARLY", xw + 20, ly - 96, 30, TEAL, CREAM, stamp(t, T_EARLY, 0.2), -10)
    c.restore()
assert dx(REFUND_BY) < dx(DEADLINE) < dx(INT_FROM) < BL[1] - 40

# ------------------------------------------------------------------ the owner's pencil: one note (c9)
NOTE = Note("that's it?", (250, 590), -4.0, 84); PEN = Pencil(T_NOTHING - 0.3, start=(1300, 260), away=(90, -60)).write(NOTE, T_NOTHING + 0.05, T_NOTHING + 0.75)

# ------------------------------------------------------------------ the shop (all three scenes)
def shop(c, t):
    ground9(c); rail(c, t)
    k = scene_of(t)
    # the outline from January (c7): drawn on the wall at the first snatch; it flies to the held bill at "same size"
    hb = hero(t)
    d, m, hot = flip_date(t); board(c, t, d, m, hot) if k != 1 else None
    counter(c, t, T_DING if t < T_TAKE else T_EXACT)
    if T_TICKET + 0.3 <= t:                                                          # the 1040 left on the counter
        form1040(c, CNT[0] + 34, CNT[1] - 42, 0.52, -10 + 10 * E("out", lin(t, T_TICKET + 0.3, T_TICKET + 0.5)))
        if t >= T_DING: plate(c, "CLAIMED", CNT[0] + 34, CNT[1] - 46, 16, CORAL, CREAM, stamp(t, T_DING, 0.2), -14, pad=8)
    if k >= 1:
        kb = E("out", lin(t, CUT[1], CUT[1] + 0.45)) if k == 1 else 1.0 - E("io", lin(t, CUT[2] + 0.5, CUT[2] + 0.9)) * 0.0
        blind(c, t, kb)
    if hb and k == 0: x, drop, full, tag, sway, ghost = hb; bag(c, x, RAIL_Y, drop, full, tag, sway, BAG_SC)
    for x, got, tag in (friday_bags(t) if k == 0 else []): bag(c, x, RAIL_Y, 0, 1.0 if got else 0.0, tag, 4 * math.sin(t * 9 + x), BAG_SC)
    P = A.params(t, fat=fat_of(t), bills=bills_of(t), held=held_bill(t))
    walt(c, WX, WY, ws(t), P)
    for (bx, by), a in (thrown_bills(t) if k == 0 else []): bill(c, bx, by, 20 * a, 1.0, a=1.0)     # taken from Walt: drawn in front of him
    if T_HOOK <= t < T_UP and hb:                                                    # the clip on its cord: down to Walt's top bill, up with it (in front of him)
        x = hb[0]; dn = E("io", lin(t, T_HOOK, T_GRAB)) if t < T_GRAB else 1 - E("in", lin(t, T_GRAB + 0.05, T_UP))
        tip = BAG_BOT - 20 + (WY - WS * (LEG1 + BH1) - 40 - BAG_BOT + 20) * dn
        c.drawLine(x, BAG_BOT - 20, x, tip, S(NAVY, 4))
        if t >= T_GRAB: bill(c, x, tip + 24, -4 + 8 * math.sin(t * 30), 1.1 * (1 - 0.15 * (1 - dn)))
        c.drawRRect(RR(x - 16, tip - 10, x + 16, tip + 14, 5), F(GOLD)); c.drawRRect(RR(x - 16, tip - 10, x + 16, tip + 14, 5), S(NAVY, 4))
    if T_SAME - 0.35 <= t < CUT[1]:                                                  # the dashed outline of January's bill snaps onto it
        wr = wrist(t, P); u = E("back", lin(t, T_SAME - 0.35, T_SAME)); bx_, by_ = wr[0] - 6 * WS, wr[1] - 58 * WS
        gx, gy = mix((200, 620), (bx_, by_), u); c.save(); c.translate(gx, gy); c.rotate(-8 * u); s_ = 1.15 * WS
        c.drawRect(R(-66 * s_ - 6, -38 * s_ - 6, 66 * s_ + 6, 38 * s_ + 6), S(CORAL, 5, dash=(12, 8))); c.restore()
        if t >= T_SAME: plate(c, "= JAN 2", gx + 10, gy - 80, 26, CORAL, CREAM, stamp(t, T_SAME, 0.2), -4, pad=12)
    if T_TAKE - 0.05 <= t < T_TAKE + 0.2:                                            # the bill out of the bag into his mitt (in front of him)
        wr = wrist(t, P); u = E("io", lin(t, T_TAKE - 0.05, T_TAKE + 0.2)); bx_, by_ = mix((HERO_X, RAIL_Y + 150), (wr[0] - 6 * WS, wr[1] - 58 * WS), u)
        bill(c, bx_, by_ - 60 * math.sin(math.pi * u), -6, 0.8 + 0.3 * u)
    if T_SHAKE0 <= t < T_SHAKE1:                                                     # shaken: motion lines, nothing falls out
        wr = wrist(t, P)
        for i in range(3): f = ((t - T_SHAKE0) * 4 + i / 3) % 1; c.drawLine(wr[0] - 120 + 120 * i, wr[1] + 30 + 40 * f, wr[0] - 110 + 120 * i, wr[1] + 50 + 40 * f, S(NAVY, 4, 180 * (1 - f)))
    if k == 0 and t >= T_NOTHING - 0.3: NOTE.draw(c, lin(t, T_NOTHING + 0.05, T_NOTHING + 0.75)); PEN.draw(c, t, 34, 520)
    if k == 2 and t >= T_TUCK + 0.05 and t < T_TUCK + 0.4:                            # the bill goes back in at the top
        u = lin(t, T_TUCK + 0.05, T_TUCK + 0.4)

TITLE_A = ("YOUR REFUND LEFT", "ALMOST 14 MONTHS EARLIER*")
def plate_fit(c, txt, x, y, size, maxw, col, fg, sc, rot, a):
    while text(txt, size, fg, 900).width() > maxw and size > 24: size -= 2
    plate(c, txt, x, y, size, col, fg, sc, rot, a=a)
def title_card(c, t):
    """the title first, to the viewer; under it the bag rides off and comes back while the board runs the months; then it flies up"""
    if t >= TITLE_OUT + 0.35: return
    ko = E("in", (t - TITLE_OUT) / 0.35); sc = (1.0 - 0.25 * ko) * (1.0 + 0.05 * (1 - E("out", t / 0.4))); dy = -260 * ko; a = 1 - ko
    big, small = TITLE_A
    plate_fit(c, big, 540, 196 + dy, 86, 850, NAVY, CREAM, sc, -2, a); plate_fit(c, small, 540, 300 + dy, 50, 820, CREAM, NAVY, sc, -2, a)
    label(c, "*Example: first payday Jan 2, 2026 · refund by Feb 19, 2027", 540, 364 + dy, 26, NAVY, 700, a=a * 0.85)
def end_plate(c, t):
    if t >= TEND - 0.1:
        k = pop(t, TEND - 0.1, 0.3); plate(c, "THE ANATOMY OF A TAX REFUND", 540, 150, 38, NAVY, CREAM, k, -2); label(c, "full video on the channel", 540, 222, 30, CORAL, 800, a=lin(t, TEND + 0.15, TEND + 0.45))

SCENES = [shop, shop, shop]
def cam(t):
    k = scene_of(t)
    if k == 0:
        u0 = E("io", (t - (TITLE_OUT - 0.1)) / 0.45)                                  # wide under the title, in to the story
        z = 1.0 - 0.14 * (1 - u0) + 0.05 * E("io", lin(t, T_HOOK - 0.2, T_HOOK + 0.4)) - 0.05 * E("io", lin(t, T_GONE, T_GONE + 0.5))
        z += 0.06 * E("io", lin(t, T_TAKE, T_TAKE + 0.5)) - 0.06 * E("io", lin(t, T_NOTHING + 0.6, T_NOTHING + 1.1))
        return z, 540, 900 - 120 * u0 + 60 * E("io", lin(t, T_TAKE, T_TAKE + 0.5))
    if k == 1: return 1.08 + 0.04 * lin(t, CUT[1], CUT[2]), 540, 760
    return 1.0 + 0.04 * lin(t, CUT[2], DUR), 540, 900

# ------------------------------------------------------------------ chips (outside the camera)
CHIPS = [(CS("c2"), CS("c3") - 0.05, "IRS Pub. 15-T (2026), Form W-4 Step 2 box checked · exact: $70.11 a week"),
         (CS("c4"), CE("c4"), "One bill a Friday: 52 Fridays in 2026"),
         (CS("c5"), CS("c6") - 0.05, "E-filed Jan 29, 2027 · IRS: most refunds in less than 21 days"),
         (CS("c6"), CS("c8") - 0.05, "Jan 2, 2026 to Feb 19, 2027 = 413 days, about 13.6 months"),
         (CS("c10"), CS("c11") - 0.05, "IRS, Interest · 26 U.S.C. 6611(e): 45 days from the due date or the filing date, whichever is later"),
         (CS("c12"), TEND - 0.2, "Sources: IRS Pub. 15-T (2026) · IR-2025-94 · IRS Interest")]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
film.scenes(CUT, SCENES); film.chips(CHIPS); film.short(cam, title_card, end_plate)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = []
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    P_(0.3, "whoosh"); [P_(0.4 + 0.18 * i, "tick") for i in range(int((TF_ - 0.3) / 0.18))]; P_(TF_ - 0.6, "whoosh"); P_(TH_ - 0.1, "thud"); P_(TITLE_OUT - 0.2, "whoosh")
    P_(TITLE_OUT + 0.15, "thud"); P_(T_PAY, "sparkle")
    P_(T_HOOK - 0.6, "whoosh"); P_(T_HOOK, "zip"); P_(T_GRAB, "pop"); P_(T_UP, "zip"); P_(T_GO, "whoosh")
    for e in EV: P_(e - 0.45, "whoosh"); P_(e, "pop"); P_(e + 0.05, "tick")
    P_(T_RET, "pop"); P_(T_TICKET + 0.3, "thud"); P_(T_DING, "sparkle"); P_(T_DING + 0.02, "pop")
    P_(T_BACK0, "whoosh"); P_(T_BACK1, "zip"); P_(T_TAKE + 0.2, "pop"); P_(T_SAME, "thud")
    [P_(T_SHAKE0 + 0.1 * i, "tick") for i in range(int((T_SHAKE1 - T_SHAKE0) / 0.1))]
    P_(T_NOTHING + 0.05, "tick")
    P_(CUT[1], "whoosh"); [P_(CUT[1] + 0.05 * i, "tick") for i in range(8)]; P_(CUT[1] + 0.3, "pop"); P_(T_45, "zip"); P_(T_45 + 0.4, "pop")
    P_(CUT[2], "whoosh"); P_(T_EARLY, "thud"); P_(T_TUCK + 0.35, "pop"); P_(T_EXACT, "sparkle"); P_(TEND - 0.1, "pop"); P_(TEND + 0.2, "sparkle")
    return E_

if __name__ == "__main__": film.cli(events)
