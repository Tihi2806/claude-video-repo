"""The Anatomy of a Tax Refund (Walt #2), cold open. 16:9, 60 fps, voice D @ 1.0, long-form tempo, Walt v1.5.
Own plot: for once the tax side pays Walt. A banded brick ("U.S. TREASURY · TAX REFUND") is already in flight in frame 0 and lands in a thin,
sleeping Walt, who wakes up fat. It happened more than 110 million times last year (shelves of wallets, a brick into each); the average was
about $3,400. A "bonus" sticker and a "gift" bow do not stick to it. So Walt pulls it out (and is thin again: his body is the chart),
riffles the slips: what's in it? Title. The band is not broken here: that is chapter 8's.
First frame and hook pattern (reversal + question) are not those of the paycheck cold open (bills from a PAYROLL slot, a claim) or of
Short #1 (Walt lands on a scale, the title said to the viewer).
Figures: episodes/tax_refund/figures.py and sources.json (opened 9 Dec 2026): IRS filing season statistics, week ending Oct. 16, 2026.
The voice says "reefund" in c3 (Kokoro reads "the average refund" as the verb); the subtitle shows "refund" (script `show`).
usage: walt build tax_refund/co · walt sheet tax_refund/co T ... · walt check tax_refund/co"""
import math
import skia
from waltkit.scene import *
from waltkit.props.counter import count
from episodes.tax_refund.figures import F as FG   # FG: the figures (F is the fill paint of waltkit.draw)
from episodes.tax_refund.props import brick, star, bow, calendar, walt, BRW, BRH
film = Film(__file__, tail=None)                                                  # the cold open ends on its title: nothing is cut from the end
WT, CS, CE, DUR = film.timing(); FPS = film.FPS
def said(name): return FG.fig[name].said[0][1]                                    # the round figure of figures.py (asserted there)
AVG = said("avg_refund"); MILLIONS = int(FG["refunds_n"] // 1e6); assert (AVG, MILLIONS) == (3400, 110)

CUT = [0.0, CS("c2") - 0.3, CS("c3") - 0.3, CS("c4") - 0.35, CS("c6") - 0.62, DUR]   # the hit · 110 million · the average · not a bonus, not a gift · what's in it? + the title
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
BS, DEPTH = 1.25, 30.0                                                            # the brick's size against Walt; how much of it sits inside his top (brick units)
def lodged(x, y, s, sq=1.0):
    """centre of the brick when it sits in Walt's top"""
    return (x, y - s * (LEG1 + 380 * sq + BS * (BRH / 2 - DEPTH)))

# ================================================================== 1. the hit: frame 0, the brick is already in flight
W1X, W1Y, W1S = 960, 885, 0.92
TI = 0.45; B0 = (120.0, 350.0); THAPPY = WT("c1", "pays") - 0.08
FAT1 = Track(0.80).to(TI, 1.15, 0.34, "back"); LEAN1 = Track(5.0).to(TI - 0.02, 0.0, 0.18, "out")
def s_hit(c, t):
    ground(c); calendar(c, 1540, 150)
    P = A.params(t, fat=FAT1(t), bills=0, lean=LEAN1(t)); end = lodged(W1X, W1Y, W1S, P["sq"])
    if t < TI:
        P["blink"] = 1.0; u = t / TI; bx = B0[0] + (end[0] - B0[0]) * u; by = B0[1] + (end[1] - 44 - B0[1]) * u - 150 * 4 * u * (1 - u); rot = -26 * (1 - u) ** 2
    else: bx, by, rot = end[0], end[1] - 44 * (1 - E("out", (t - TI) / 0.12)), 2.5 * dmp(t - TI, 2.6, 0.25)
    brick(c, bx, by, BS * W1S, rot); walt(c, W1X, W1Y, W1S, P); top = W1Y - W1S * (LEG1 + 380)
    if t < TI:                                                                    # asleep
        for i in range(3): label(c, "Z", W1X + 156 + 40 * i + 26 * t, top - 6 - 52 * i - 40 * t, 34 + 13 * i, NAVY, 800, a=0.7 - 0.14 * i, rot=-12)
    else:
        k = lin(t, TI, TI + 0.22)
        if k < 1:
            for j in range(7):
                q = math.radians(-150 + 20 * j); r0, r1 = 150 + 70 * k, 190 + 120 * k
                c.drawLine(end[0] + r0 * math.cos(q), end[1] + r0 * math.sin(q) * 0.8, end[0] + r1 * math.cos(q), end[1] + r1 * math.sin(q) * 0.8, S(CORAL, 7, 255 * (1 - k)))

# ================================================================== 2. more than 110 million times: shelves of wallets, a brick into each
W2X, W2Y, W2S = 290, 885, 0.66
SHELF = [880, 706, 532]; NC = 9; MX0, MDX = 610, 138; MCX = MX0 + MDX * (NC - 1) / 2
TWA, TWB = WT("c2", "happened") - 0.05, WT("c2", "times") + 0.12
TC0, TC1 = WT("c2", "more") - 0.05, WT("c2", "million") + 0.3                      # the counter runs while the number is said
def tland(r, q): return TWA + (TWB - TWA) * (q + 0.3 * r) / (NC - 1 + 0.6)
def mini(c, cx, by, k, got):
    """a wallet on the shelf; k 0..1 = it puffs up when its brick lands"""
    w = 60 * (1 + 0.24 * k); h = 74; c.save(); c.translate(cx, by); c.drawOval(R(-w * 0.56, -7, w * 0.56, 7), F(NAVY, 34))
    if got: c.drawRect(R(-w / 2 + 9, -h - 17, w / 2 - 9, -h + 6), F(GREEN)); c.drawRect(R(-w / 2 + 9, -h - 17, w / 2 - 9, -h + 6), S(NAVY, 4)); c.drawRect(R(-7, -h - 19, 7, -h + 6), F(CREAM)); c.drawRect(R(-7, -h - 19, 7, -h + 6), S(NAVY, 3))
    box(c, RR(-w / 2, -h, w / 2, 0, 12), LEATH, 6); c.save(); c.clipRRect(RR(-w / 2, -h, w / 2, 0, 12), True); c.drawRect(R(-w, -h * 0.3, w, 4), F(LEATH_D)); c.restore()
    c.drawRRect(RR(-w / 2, -h, w / 2, 0, 12), S(NAVY, 6)); c.drawLine(-w / 2, -h * 0.3, w / 2, -h * 0.3, S(NAVY, 4)); c.drawCircle(w / 2 - 13, -h * 0.3, 5.5, F(GOLD)); c.drawCircle(w / 2 - 13, -h * 0.3, 5.5, S(NAVY, 3))
    c.restore()
def s_field(c, t):
    ground(c)
    for r, sy in enumerate(SHELF):
        if r: c.drawRRect(RR(MX0 - 90, sy + 2, MX0 + MDX * (NC - 1) + 90, sy + 16, 5), F(WHITE)); c.drawRRect(RR(MX0 - 90, sy + 2, MX0 + MDX * (NC - 1) + 90, sy + 16, 5), S(NAVY, 6))
        for q in range(NC):
            tl = tland(r, q); x = MX0 + MDX * q; k = E("back", (t - tl) / 0.25) if t >= tl else 0.0
            if tl - 0.3 <= t < tl:
                u = (t - (tl - 0.3)) / 0.3; yb = sy - 74 + 6 - 130 * (1 - E("in", u)); a_ = 255 * min(1.0, u / 0.3)
                c.drawRect(R(x - 21, yb - 23, x + 21, yb), F(GREEN, a_)); c.drawRect(R(x - 21, yb - 23, x + 21, yb), S(NAVY, 4, a_)); c.drawRect(R(x - 7, yb - 25, x + 7, yb), F(CREAM, a_)); c.drawRect(R(x - 7, yb - 25, x + 7, yb), S(NAVY, 3, a_))
            mini(c, x, sy, k, t >= tl)
    n = int(count(t, TC0, TC1, 0, MILLIONS)); sc = pop(t, TC0, 0.25) * (stamp(t, TC1, 0.16, 1.3) if t >= TC1 else 1.0)
    plate(c, f"{n} MILLION" + ("+" if t >= TC1 else ""), MCX, 178, 92, NAVY, CREAM, sc, -2)
    label(c, "REFUNDS · 2026 FILING SEASON", MCX, 288, 36, CORAL, 900, a=lin(t, TC1 + 0.3, TC1 + 0.6))
    P = A.params(t, fat=1.15, bills=0); bx, by = lodged(W2X, W2Y, W2S, P["sq"]); brick(c, bx, by - W2S * P["bill_lift"], BS * W2S); walt(c, W2X, W2Y, W2S, P)

# ================================================================== 3. the average
W3X, W3Y, W3S = 540, 885, 1.0
TAVG = WT("c3", "average") - 0.05; TNUM = WT("c3", "thirty-four") - 0.05; TAG_W, TAG_H = 700.0, 236.0
def s_avg(c, t):
    ground(c); P = A.params(t, fat=1.15, bills=0); bx, by = lodged(W3X, W3Y, W3S, P["sq"]); brick(c, bx, by - W3S * P["bill_lift"], BS * W3S, 0.4 * P["bill_sway"])
    walt(c, W3X, W3Y, W3S, P); k = pop(t, TAVG, 0.25)
    if k > 0:                                                                     # the average hangs on it as a tag (not the plate of the paycheck cold open)
        hx, hy = 850.0, 336.0; sw = 7 * dmp(t - TAVG - 0.2, 1.5, 0.2) + 3 * dmp(t - TNUM, 2.2, 0.25); q = skia.Path(); q.moveTo(bx + BS * W3S * BRW / 2 - 6, by - BS * W3S * BRH / 2 + 16); q.quadTo((bx + hx) / 2 + 40, hy + 46, hx, hy); c.drawPath(q, S(NAVY, 4, 255 * min(1.0, k)))
        c.save(); c.translate(hx, hy); c.rotate(-2 + sw); c.scale(k, k); g = skia.Path(); g.moveTo(-26, 0); g.lineTo(44, -TAG_H / 2); g.lineTo(TAG_W, -TAG_H / 2); g.lineTo(TAG_W, TAG_H / 2); g.lineTo(44, TAG_H / 2); g.close()
        c.save(); c.translate(9, 12); c.drawPath(g, F(NAVY, 34)); c.restore(); c.drawPath(g, F(WHITE)); c.drawPath(g, S(NAVY, 7)); c.drawCircle(18, 0, 13, F(CREAM)); c.drawCircle(18, 0, 13, S(CORAL, 6))
        label(c, "AVERAGE REFUND  ·  2026 FILING SEASON", (44 + TAG_W) / 2 + 4, 76, 27, CORAL, 900); label(c, f"≈ ${AVG:,}", (44 + TAG_W) / 2 + 4, -22, 124, NAVY, 900, sc=stamp(t, TNUM, 0.2)); c.restore()

# ================================================================== 4. not a bonus, not a gift (close)
W4X, W4Y, W4S = 960, 885, 1.0
TST0, TST1 = CS("c4") - 0.2, WT("c4", "bonus") + 0.1                              # the sticker pops; it falls off
TBW0, TBW1 = CS("c5") - 0.2, WT("c5", "gift") + 0.1                               # the bow
def falls(t, t1, p0, dx, spin):
    """flicked off: sideways at once, then down"""
    u = (t - t1) / 0.5 if t >= t1 else 0.0; return (p0[0] + dx * E("out", u), p0[1] + (892 - p0[1]) * E("in", u)), spin * E("in", u), 1 - lin(u, 0.85, 1.0)
def s_not(c, t):
    ground(c); P = A.params(t, fat=1.15, bills=0); lx, ly = lodged(W4X, W4Y, W4S, P["sq"]); brick(c, lx, ly - W4S * P["bill_lift"], BS * W4S, 0.4 * P["bill_sway"]); walt(c, W4X, W4Y, W4S, P)
    if TST0 <= t < TST1 + 0.5: p, r, a_ = falls(t, TST1, (lx - 104, ly - 58), -260, -200); star(c, p[0], p[1], 1.5 * pop(t, TST0, 0.2), -12 + r, a_)
    if TBW0 <= t < TBW1 + 0.5: p, r, a_ = falls(t, TBW1, (lx, ly - BS * BRH / 2 - 14), 300, 170); bow(c, p[0], p[1], 1.3 * pop(t, TBW0, 0.2), 6 + r, a_)

# ================================================================== 5. what's in it? Then the title
W5X, W5Y, W5S = 330, 885, 1.0
TREACH, TPULL, TRIF = CUT[4] + 0.08, CS("c6") - 0.2, WT("c6", "in") + 0.05        # he reaches up, pulls the brick out, riffles it
TT = CE("c6") + 0.5; TRIF2 = TT + 1.85                                            # the title; a second riffle
FAT5 = Track(1.15).to(TPULL + 0.08, 0.80, 0.42, "back")
GRAB5, HOLD5 = (115.0, -385.0), (252.0, -150.0)
def brick5(t, sq):
    """centre (screen), tilt and riffle of the brick: in his top until he pulls it out, then carried by the right hand (drawn behind him)"""
    if t < TPULL: return lodged(W5X, W5Y, W5S, sq), 0.0, 0.0
    u = E("io", (t - TPULL) / 0.45); off = mix((-GRAB5[0], -(380 + BS * (BRH / 2 - DEPTH)) - GRAB5[1]), (75.0, -100.0), u); wr = A.AR(t)
    fan = (E("out", (t - TRIF) / 0.35) if t >= TRIF else 0.0) * (1 - 0.55 * math.sin(math.pi * lin(t, TRIF2, TRIF2 + 0.45)))
    return (W5X + W5S * (wr[0] + off[0]), W5Y + W5S * (-LEG1 + wr[1] + off[1])), -9 * math.sin(math.pi * u), fan
def s_what(c, t):
    ground(c); P = A.params(t, fat=FAT5(t), bills=0); (bx, by), rot, fan = brick5(t, P["sq"])
    c.drawRect(R(0, 0, W, H), F(CREAM, 150 * ease(lin(t, TT - 0.2, TT + 0.1))))
    brick(c, bx, by, BS * W5S, rot, fan=fan); walt(c, W5X, W5Y, W5S, P)
    plate(c, "THE ANATOMY OF", 1330, 300, 54, CREAM, NAVY, stamp(t, TT, 0.22), -3); plate(c, "A TAX REFUND", 1330, 458, 116, NAVY, CREAM, stamp(t, TT + 0.2, 0.22), -3)

# ================================================================== Walt's acting (one Actor; a cut() at every scene change)
A = Actor("neutral", (0.0, 0.5), (-140, -12), (140, -12))
A.cut(0.0, "neutral", (0.0, 0.5), 0.0, 0.0, (-140, -12), (140, -12))
A.face(TI, "surprised", 0.1); A.look.to(TI, (0.0, -0.1), 0.08, "out"); A.brow.to(TI, 1.0, 0.12); A.arms(TI, (-240, -250), (240, -250), 0.3, "back", 0.05, 0.03); A.kick("sq", TI, 1.8).kick("tab", TI, 7)
A.look.to(TI + 0.62, (0.0, -1.0), 0.14, "out"); A.arms(TI + 0.8, (-196, -76), (196, -76), 0.45); A.brow.to(TI + 0.8, 0.3, 0.3)
A.face(THAPPY, "joy", 0.22); A.kick("sq", THAPPY + 0.05, 0.8); A.look.to(THAPPY + 0.42, (0.0, 0.0), 0.14, "out"); A.face(THAPPY + 0.5, "happy", 0.25)
# the shelves
A.cut(CUT[1], "surprised", (0.8, -0.3), 0.45, 0.6); A.look.to(TWA, (0.6, -0.5), 0.14, "out"); A.look.to(TWA + 0.12, (0.98, -0.35), TWB - TWA - 0.25, "io")
A.arms(TC0 - 0.3, R=(222, -196), dur=0.45, lead="R"); A.pdirR.to(TC0 - 0.3, -24.0, 0.01); A.gesture(TC0, "pointR", 1.0); A.face(TC0 + 0.2, "aha", 0.25)
A.kick("sq", TC1, 0.9).kick("lift", TC1, 5); A.look.to(TC1 - 0.05, (0.85, -0.85), 0.14, "out"); A.face(TC1 + 0.05, "surprised", 0.16)
# the average
A.cut(CUT[2], "happy", (0.0, -1.0), 0.0, 0.3, (-150, -108), (150, -108))
A.arms(CUT[2] + 0.18, (-160, -122), (160, -122), 0.16, "out", 0.0, 0.0); A.arms(CUT[2] + 0.36, (-150, -106), (150, -106), 0.16, "io", 0.0, 0.0); A.kick("sq", CUT[2] + 0.34, 0.6).kick("lift", CUT[2] + 0.34, 5)
A.look.to(TAVG, (0.85, -0.6), 0.14, "out"); A.turn.to(TAVG + 0.05, 0.4, 0.4); A.kick("tab", TAVG, 3); A.arms(TAVG + 0.3, (-196, -76), (196, -76), 0.45)
A.look.to(TNUM - 0.12, (0.9, -0.3), 0.14, "out"); A.face(TNUM + 0.08, "joy", 0.2); A.kick("sq", TNUM, 1.0).kick("lift", TNUM, 6).kick("tab", TNUM, 4).kick("sway", TNUM, 5)
A.arms(TNUM + 0.3, R=(205, -212), dur=0.45, lead="R"); A.gesture(TNUM + 0.65, "thumbR", 1.0); A.face(TNUM + 1.1, "happy", 0.3)
# not a bonus, not a gift
A.cut(CUT[3], "happy", (0.0, -1.0), 0.0, 0.3)
A.look.to(TST0 + 0.04, (-0.45, -1.0), 0.12, "out"); A.face(TST0 + 0.1, "aha", 0.2); A.kick("lift", TST0, 3)
A.look.to(TST1 + 0.04, (-0.95, 0.3), 0.4, "io"); A.turn.to(TST1 + 0.05, -0.35, 0.4); A.face(TST1 + 0.12, "neutral", 0.25, br=0.5); A.brow.to(TST1, 0.0, 0.3)
A.look.to(TBW0 + 0.04, (0.25, -1.0), 0.12, "out"); A.turn.to(TBW0, 0.0, 0.35); A.face(TBW0 + 0.1, "happy", 0.2); A.kick("lift", TBW0, 3)
A.look.to(TBW1 + 0.04, (0.95, 0.3), 0.4, "io"); A.turn.to(TBW1 + 0.05, 0.35, 0.4); A.face(TBW1 + 0.12, "worried", 0.25)
# what's in it?
A.cut(CUT[4], "think", (0.3, -1.0), 0.15, 0.0)
A.arms(TREACH, R=GRAB5, dur=0.3, lead="R"); A.look.to(TREACH, (0.5, -1.0), 0.14, "out")
A.arms(TPULL, R=HOLD5, dur=0.45, lead="R", arc=0.1); A.kick("sq", TPULL + 0.12, -1.2).kick("tab", TPULL + 0.12, -5); A.look.to(TPULL + 0.08, (0.95, -0.35), 0.4, "io"); A.turn.to(TPULL + 0.1, 0.45, 0.4)
A.face(TRIF + 0.08, "surprised", 0.16, br=0.7); A.face(TRIF + 0.55, "think", 0.3)
A.look.to(TT + 0.3, (0.95, -0.7), 0.14, "out"); A.face(TT + 0.36, "aha", 0.22); A.kick("sq", TT + 0.2, 0.6)
A.look.to(TT + 1.3, (0.95, -0.3), 0.14, "out"); A.face(TT + 1.4, "think", 0.3); A.brow.to(TRIF2, 0.6, 0.3); A.kick("tab", TRIF2 + 0.1, 3)
A.blinks = [TI + 1.02, THAPPY + 0.62, CUT[1] + 0.7, TC1 + 0.42, CUT[2] + 0.75, TNUM + 0.95, CUT[3] + 0.3, TST1 + 0.62, TBW1 + 0.25, TPULL + 0.62, TT + 0.95, TT + 1.6]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
SCENES = [s_hit, s_field, s_avg, s_not, s_what]
ZOOM = [(1.0, W / 2, 560), (1.0, W / 2, 560), (1.0, W / 2, 560), (1.22, 960, 760), (1.0, W / 2, 560)]
CHIPS = [(TC0, CUT[2] - 0.05, f"{FG.sources['irs-season'].chip}: {FG.text('refunds_n')} refunds"),
         (WT("c3", "about") - 0.1, CUT[3] - 0.05, FG.cite("avg_refund", "average refund")),
         (CUT[3] + 0.3, TT - 0.25, "IRS Form 1040 (2026), lines 33–34 · see chapter 1")]
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    P_(0.04, "whoosh"); P_(TI, "thud"); P_(TI + 0.8, "whoosh"); P_(TI + 1.22, "step"); P_(THAPPY + 0.05, "sparkle")
    [P_(tland(1, q), "tick") for q in range(0, NC, 2)]; P_(TC0); P_(TC0 - 0.3, "whoosh"); P_(TC1, "thud")
    P_(CUT[2] + 0.34, "step"); P_(TAVG); P_(TNUM, "thud"); P_(TNUM + 0.3, "whoosh"); P_(TNUM + 0.7, "sparkle")
    P_(TST0); P_(TST1, "whoosh"); P_(TST1 + 0.48, "tick"); P_(TBW0); P_(TBW1, "whoosh"); P_(TBW1 + 0.48, "tick")
    P_(TREACH, "whoosh"); P_(TPULL, "zip"); P_(TPULL + 0.45, "step"); [P_(TRIF + 0.07 * i, "tick") for i in range(4)]
    P_(TT, "thud"); P_(TT + 0.2, "thud"); [P_(TRIF2 + 0.08 * i, "tick") for i in range(3)]
    return E_

if __name__ == "__main__": film.cli(events)
