"""Walt long-form, "The Anatomy of a Paycheck", cold open v1.5 with round, estimated figures and voice D @ 1.0 (pass before the join, 6.12.2026;
made from coldopen15.py by patch_r_co.py). Below: the v1.5 notes.
Walt long-form, "The Anatomy of a Paycheck", cold open v4 ported to Walt v1.5 (gloves, CEO 2.12. 22:21) = cold open v1.5.
Same script, voice D @ 0.90, cuts, scene timings, figures and sound events as v4 (approved long-form tempo, CEO 2.12. 11:19:
one new moving thing at a time; moves ~0.45-0.5 s; a still hold after each key beat; sentence gaps 0.4-0.7 s).
What changes is Walt and how he moves (the v1.5 motion system): walt15 with HANDS=mitt; expressions blend (0.12-0.35 s) instead of
switching; eyes lead the head (saccade 0.12-0.16 s, face turn 0.35-0.5 s) and follow what matters (falling pay, the window, the ghosts,
the pile, the stub rows); soft blinks on changes of focus; breathing and idle arms; springs on bills, tab and body at landings and
flinches; 3-sample motion blur (180 deg shutter at 60 fps, never across a cut). Props: the magnifying glass stays in his hand when he
is lifted (v4 dropped it in one frame); a floor shadow shrinks as the owner lifts him.
usage: python3 coldopen15.py test T1 T2 ... | chunk I N out.mp4 | events | n | cuts      (FPS from the environment, default 60)"""
import json, math, os, subprocess, sys
import numpy as np
from waltkit.rig import *
from waltkit.film import Film
film = Film(__file__, tail=None, lead=0.08, strip=".,?!", subs="words", span=True)   # the cold open: no `show`, WT 0.08 s early, scenes get t0, t1
WT, CS, CE, DUR = film.timing(); FPS = film.FPS
CUT = [0.0, CS("c2") - 0.35, CS("c4") - 0.25, CS("c5") - 0.2, CS("c6") - 0.2, DUR]

# the example (checked 2.12.2026: BLS USDL-26-1604; SSA cbb; IRS IR-2026-133) -- single, standard deduction, federal only, 2027 rules
GROSS = 1232.00; TAX_YR = 0.10 * 12800 + 0.12 * (GROSS * 52 - 16600 - 12800)
FED, SS, MED = round(TAX_YR / 52, 2), round(GROSS * 0.062, 2), round(GROSS * 0.0145, 2); NET = round(GROSS - FED - SS - MED, 2); GAP = round(GROSS - NET, 2)
assert (FED, SS, MED, NET, GAP) == (104.61, 76.38, 17.86, 1033.15, 198.85) and round(GAP * 52) == 10340
assert (round(SS), round(MED), round(FED), round(NET), round(GAP)) == (76, 18, 105, 1033, 199) and 76 + 18 + 105 == 199 and 1232 - 199 == 1033   # what the screen rounds to; the rounded rows still add up
assert round(GAP * 52, -3) == 10000 and round(183.71 * 52, -3) == 10000   # "about ten thousand": the simple version ($10,340) and the full stub of chapter 8 (taxes $9,552.92) both round to it

# ------------------------------------------------------------------ easing and tracks (from rig v1.5 motion15.py)
def E(name, u):
    if u >= 1: return 1.0
    u = max(0.0, u)
    if name == "io": return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2
    if name == "out": return 1 - (1 - u) ** 3
    if name == "in": return u ** 3
    if name == "back": c1 = 1.25; c3 = c1 + 1; return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
    if name == "spring": return 1 - math.exp(-6.5 * u) * math.cos(10.5 * u)
    return u
class Track:
    def __init__(self, init, kind="num", side=0): self.init, self.kind, self.keys, self.side = init, kind, [], side
    def to(self, t0, val, dur=0.45, ez="io", arc=0.0): self.keys.append((t0, val, dur, ez, arc)); self.keys.sort(key=lambda k: k[0]); return self
    def mix(self, a, b, u, ez, arc):
        e = E(ez, u)
        if self.kind == "pt":
            x, y = a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e
            if arc:
                dx, dy = b[0] - a[0], b[1] - a[1]; L_ = math.hypot(dx, dy) + 1e-6; nx, ny = dy / L_, -dx / L_
                if self.side and abs(dy) > abs(dx) * 0.6:            # mostly vertical move: bow outward, away from the face
                    if nx * self.side < 0: nx, ny = -nx, -ny
                elif ny > 0: nx, ny = -nx, -ny                          # mostly horizontal move: bow upward
                bl = arc * L_ * 4 * clamp(e) * (1 - clamp(e)); x, y = x + nx * bl, y + ny * bl
            return (x, y)
        return a + (b - a) * e
    def __call__(self, t):
        frm = to = self.init; k0, d, ez, arc = -1e9, 1.0, "lin", 0.0
        for (t0, val, dur, ez2, arc2) in self.keys:
            if t0 > t: break
            frm = self.mix(frm, to, (t0 - k0) / d, ez, arc); to, k0, d, ez, arc = val, t0, dur, ez2, arc2
        return self.mix(frm, to, (t - k0) / d, ez, arc)
class Step:
    def __init__(self, init): self.init, self.keys = init, []
    def at(self, t0, v): self.keys.append((t0, v)); self.keys.sort(key=lambda k: k[0]); return self
    def __call__(self, t):
        v = self.init
        for t0, val in self.keys:
            if t0 > t: break
            v = val
        return v
def dmp(u, f=2.4, z=0.2):
    """damped spring response to a kick at u = 0 (starts at 0, first swing positive)"""
    return math.exp(-z * 2 * math.pi * f * u) * math.sin(2 * math.pi * f * u) if u >= 0 else 0.0
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])

# ------------------------------------------------------------------ Walt's acting: tracks in absolute time; every cut sets the new scene's start pose at once
REST_L, REST_R = (-196, -76), (196, -76)
look, turn, brow, tremble = Track((0.0, -1.0), "pt"), Track(0.0), Track(0.0), Track(0.0)
AL, AR = Track((-150, -450), "pt", -1), Track((150, -450), "pt", 1)
FT = {k: (Track(0.0), Track(0.0)) for k in FACE_KEYS}; MOUTH_ = Step("open"); MOUTH_T = [0.0]
for k_ in FACE_KEYS:
    v_ = FACES["happy"][k_]; FT[k_][0].init, FT[k_][1].init = (v_ if isinstance(v_, tuple) else (v_, v_))
def face(t0, name, dur=0.25, **over):
    fp = dict(FACES[name]); fp.update(over)
    for k in FACE_KEYS:
        v = fp[k]; L_, R_ = (v if isinstance(v, tuple) else (v, v))
        FT[k][0].to(t0, L_, dur, "io"); FT[k][1].to(t0, R_, dur, "io")
    MOUTH_.at(t0 + dur * 0.3, fp["mouth"]); MOUTH_T.append(t0 + dur * 0.3)
def face_at(t): return {k: (FT[k][0](t), FT[k][1](t)) for k in FACE_KEYS}
def cut(t0, face_, look_, turn_=0.0, brow_=0.0, armL=REST_L, armR=REST_R):
    face(t0, face_, 0.001); look.to(t0, look_, 0.001); turn.to(t0, turn_, 0.001); brow.to(t0, brow_, 0.001); tremble.to(t0, 0.0, 0.001)
    AL.to(t0, armL, 0.001); AR.to(t0, armR, 0.001)
def arms(t0, L=None, R=None, dur=0.45, ez="io", arc=0.06, stagger=0.04, lead="L"):
    if L: AL.to(t0 + (0.0 if lead == "L" else stagger), L, dur, ez, arc)
    if R: AR.to(t0 + (0.0 if lead == "R" else stagger), R, dur, ez, arc)
def toward(dx, dy): n = math.hypot(dx, dy) + 1e-6; return (dx / n, dy / n)

# scene 1: catches his pay with both hands up; three hands take three bills; looks for them; hands to his cheeks, worried at the ghosts
TV, T2 = WT("c1", "vanished"), WT("c1", "two")
TS, FALL = [-0.5 + 0.4 * i for i in range(8)], 0.9
GRAB = {1: 0, 3: 1, 5: 2}
TYK = [max(TV + 0.18 * k_, TS[j_] + 0.5 + 0.5) for j_, k_ in GRAB.items()]   # when each hand pulls away
LAND = [TS[i] + FALL for i in range(8) if i not in GRAB and 0 < TS[i] + FALL < CUT[1]]
cut(0.0, "happy", (0.0, -1.0), 0.0, 0.0, (-150, -450), (150, -450))
face(TV + 0.1, "surprised", 0.12); look.to(TV + 0.1, (0.9, -0.5), 0.14, "out"); turn.to(TV + 0.16, 0.35, 0.4)
look.to(TV + 0.7, (-0.9, -0.5), 0.14, "out"); turn.to(TV + 0.76, -0.35, 0.45)
arms(TV + 0.6, (-140, -166), (140, -166), 0.5, "io", 0.08); brow.to(TV + 0.6, 1.0, 0.5)     # cheeks: below the eyes, beside the mouth
face(TV + 1.2, "worried", 0.3); look.to(TV + 1.2, (0.0, -0.8), 0.16, "out"); turn.to(TV + 1.26, 0.0, 0.45); tremble.to(TV + 1.3, 0.3, 0.3)
# scene 2: reaches for the pay, eyes shut with joy while a hand takes one bill behind his back; turns too late; flinches every Friday
TP2 = WT("c2", "saw"); TTURN = TP2 + 0.6; TIN = min(CUT[1] + 0.55, TP2 - 0.45); FLIPS = [CS("c3") + 0.25 + 0.5 * i for i in range(3)]
GH = [(-200, -60, -14), (190, -70, 14), (-80, -150, -6), (90, -150, 8)]
cut(CUT[1], "happy", (1.0, -0.1), 0.4, 0.0)
arms(CUT[1], R=(300, -230), dur=min(0.45, TIN - CUT[1] - 0.05), lead="R"); arms(TIN + 0.1, R=REST_R, dur=0.4, lead="R")
face(TIN + 0.05, "joy", 0.2)                                                   # eyes stay shut until the hand is gone, then snap open
face(TTURN, "surprised", 0.12); look.to(TTURN - 0.04, (-1.0, -0.4), 0.12, "out"); turn.to(TTURN + 0.02, -0.6, 0.35); brow.to(TTURN, 0.6, 0.25)
face(TTURN + 0.7, "worried", 0.3); turn.to(TTURN + 0.76, 0.0, 0.45); tremble.to(TTURN + 0.8, 0.3, 0.3)
for i_, f_ in enumerate(FLIPS):                                                # eyes go to each new ghost bill
    dx_, dy_, _ = GH[i_ + 1]; look.to(f_ + 0.03, toward(dx_, dy_ - 119), 0.12, "out")
# scene 3: the year piles up; he follows it with his eyes; shock at the number
TT3 = WT("c4", "ten")
cut(CUT[2], "neutral", (0.85, -0.02), 0.45, 0.0)
look.to(CUT[2] + 0.1, (0.85, -0.5), TT3 - 0.05 - (CUT[2] + 0.1), "io")
face(TT3 + 0.1, "surprised", 0.12); look.to(TT3 + 0.1, (0.85, -0.9), 0.14, "out"); brow.to(TT3 + 0.1, 1.0, 0.35)
arms(TT3 + 0.1, (-210, -300), (210, -300), 0.35, "back", 0.05, 0.03)
# scene 4: magnifying glass up at the three hands; surprised at "stole"
TS4, TI4 = WT("c5", "stole"), WT("c5", "it") + 0.02
cut(CUT[3], "neutral", (0.8, -0.9), 0.35, 0.0, REST_L, (190, -300))
face(TS4 + 0.1, "surprised", 0.12); brow.to(TS4 + 0.1, 1.0, 0.2)
# scene 5: reads the stub row by row; happy at the title; the owner's hand lifts him
def times5():
    tp, tr = WT("c6", "printed"), WT("c6", "right"); TT = tr + 1.7; return tp, tr, TT, TT + 1.0
TP5, TR5, TT5, TO5 = times5()
cut(CUT[4], "neutral", (0.9, -0.2), 0.4, 0.0, REST_L, (190, -300))
for k_ in range(3): look.to(TR5 + k_ * 0.4 + 0.2, (0.95, -0.25 + 0.15 * k_), 0.14, "out")
face(TT5 + 0.05, "happy", 0.25); look.to(TT5 + 0.05, (0.9, -0.3), 0.14, "out")
face(TO5 + 0.5, "surprised", 0.12); look.to(TO5 + 0.48, (0.0, -1.0), 0.12, "out"); turn.to(TO5 + 0.52, 0.0, 0.3); brow.to(TO5 + 0.5, 1.0, 0.2)
arms(TO5 + 0.5, L=(-200, -330), dur=0.25, ez="back", arc=0.05)
BLINKS = [1.25, TV + 1.17, TTURN + 0.5, min(FLIPS[2] + 0.28, CUT[2] - 0.22), CUT[2] + 0.55, TT3 + 1.3, TI4 + 0.02, CUT[4] + 0.2, TT5 + 0.4, TO5 + 0.42]
# springs: (time, size) kicks; only kicks inside the current scene count
SQ_KICK = [(tl, 1.0) for tl in LAND] + [(TIN, 0.6)] + [(f, 0.7) for f in FLIPS] + [(TT3 + 0.1, -1.2)]
LIFT_KICK = [(tl, -9.0) for tl in LAND] + [(TIN, -6.0), (TT3 + 0.12, 9.0), (TO5 + 0.5, 6.0)]
SWAY_KICK = [(TTURN, -6.0)] + [(f, 6.0 * (-1) ** i) for i, f in enumerate(FLIPS)] + [(TT3 + 0.1, 4.0), (TI4, 3.0)]
TAB_KICK = [(tl, 3.0) for tl in LAND] + [(f, 5.0 * (-1) ** i) for i, f in enumerate(FLIPS)] + [(TT3 + 0.1, -4.0), (TO5 + 0.8, 9.0)]
def kicks(t, K, f, z):
    a = CUT[scene_of(t)]; return sum(s * dmp(t - t0, f, z) for t0, s in K if a <= t0 <= t)

def W15(c, t, x, y, s, **over):
    """Walt v1.5 at (x, y) on the ground line, scale s, driven by the tracks above; over = per-scene values (fat, sq, bills, held, ...)"""
    lk = look(t); sc_ = int(t / 0.62); jit = ((math.sin(sc_ * 12.9898) * 43758.5453) % 1 - 0.5, (math.sin(sc_ * 78.233) * 12345.678) % 1 - 0.5)
    lk = (clamp(lk[0] + 0.09 * jit[0], -1, 1), clamp(lk[1] + 0.07 * jit[1], -1, 1))
    sq0 = over.pop("sq", 1.0) * (1 + 0.008 * math.sin(2 * math.pi * 0.42 * t)) * (1 - 0.03 * kicks(t, SQ_KICK, 2.6, 0.3))
    fp = face_at(t); ms = max([m for m in MOUTH_T if m <= t] + [0.0]); fp["mw"] = tuple(v * (0.86 + 0.14 * E("back", (t - ms) / 0.16)) for v in fp["mw"])
    P = dict(t=t, face="neutral", fp=fp, mouth=MOUTH_(t), look=lk, blink=blink_at(t, BLINKS), turn=turn(t), brow=brow(t), tremble=tremble(t), sq=sq0,
             bill_lift=kicks(t, LIFT_KICK, 2.8, 0.25), bill_sway=kicks(t, SWAY_KICK, 2.3, 0.18), tab_rot=kicks(t, TAB_KICK, 3.1, 0.2))
    aL, aR = AL(t), AR(t); idle = 3 * math.sin(2 * math.pi * 0.42 * t + 1.0)
    P["armL"], P["armR"] = (aL[0], aL[1] + idle), (aR[0], aR[1] - idle)
    P.update(over)
    return walt15(c, x, y, s, P)

def ghost(c, x, y, r, k):
    if k <= 0: return
    c.save(); c.translate(x, y); c.rotate(r); c.scale(k, k)
    c.drawRRect(RR(-62, -36, 62, 36, 8), F(CORAL, 30)); c.drawRRect(RR(-62, -36, 62, 36, 8), S(CORAL, 6, dash=(14, 10))); c.restore()

# ---------------------------------------------------------------- 1. the grab: one hand at a time, slow
ARMS1 = [((-140, 600), TEAL, 140), ((2060, 330), GOLD, -140), ((1560, -180), CORAL, 90)]
HOLD = [(250, 420), (1700, 330), (1380, 120)]
def bpos(i, t):
    u = (t - TS[i]) / FALL; return (960 + 60 * math.sin(i * 2.3) * u, 160 + 240 * u * u, (i * 47 % 60) - 30 + 110 * u)
def s1(c, t, t0, t1):
    ground(c); tv = TV; t2 = T2
    box(c, RR(780, 30, 1140, 150, 14), TEAL, 8); box(c, RR(830, 52, 1090, 112, 10), CREAM, 6); label(c, "PAYROLL", 960, 82, 40, NAVY, 900); c.drawRect(R(850, 132, 1070, 146), F(NAVY))
    landed = sum(1 for tl in LAND if t >= tl); fat = 0.92 + 0.03 * sum(E("back", (t - tl) / 0.28) for tl in LAND if t >= tl)
    top = W15(c, t, 960, 885, 0.92, fat=fat, bills=min(4, 1 + landed // 2))
    for i in range(8):
        if i in GRAB and t >= TS[i] + 0.5: continue
        if TS[i] <= t < TS[i] + FALL: x, y, r = bpos(i, t); bill(c, x, y, r, 0.95)
    for j, k in GRAB.items():
        base, col, bend = ARMS1[k]; tg = TS[j] + 0.5; ts_ = tg - 0.75; P = bpos(j, tg)[:2]; Hk = (HOLD[k][0], HOLD[k][1] + 10 * math.sin(t * 2.5 + k)); ty = TYK[k]
        if t < ts_: continue
        if t < tg: tip, g, h = mix(base, P, ease(lin(t, ts_, tg))), 0.0, 0
        elif t < ty: tip, g, h = mix(P, Hk, ease(lin(t, tg, tg + 0.5))), 1.0, 1
        else:
            u = ein(lin(t, ty, ty + 0.55))
            if u >= 1: continue
            tip, g, h = mix(Hk, base, u), 1.0, 1
        arm(c, base, tip, col, bend, grip=g, held=h)
    for q, (dx, dy, r) in enumerate(((-175, -70, -16), (0, -125, 0), (175, -70, 16))):
        ghost(c, top[0] + dx, top[1] + dy, r + 2 * math.sin(t * 2 + q), pop(t, tv + 1.0 + q * 0.15, 0.3))
    plate(c, "−$199", 300, 200, 110, CORAL, CREAM, pop(t, t2, 0.3), -5)
    label(c, "this week", 300, 318, 36, CORAL, 800, a=lin(t, t2 + 0.35, t2 + 0.7))

# ---------------------------------------------------------------- 2. behind his back, then every Friday (one ghost per week)
def s2(c, t, t0, t1):
    ground(c); tp = TP2; tturn = TTURN; x = 1120; flips = FLIPS
    box(c, RR(1480, 290, 1810, GY + 6, 14), TEAL, 8); box(c, RR(1515, 320, 1775, 392, 10), CREAM, 6); label(c, "PAYROLL", 1645, 356, 40, NAVY, 900)
    box(c, RR(1525, 440, 1765, 610, 10), NAVY, 6); c.drawRect(R(1515, 600, 1775, 626), F("#EDE6D6")); c.drawRect(R(1515, 600, 1775, 626), S(NAVY, 5))
    wk = 1 + sum(1 for f in flips if t >= f); fl = max([lin(t, f - 0.1, f) * (1 - lin(t, f, f + 0.1)) for f in flips] + [0])
    c.drawCircle(250, 150, 12, F(NAVY)); c.drawCircle(390, 150, 12, F(NAVY))
    c.save(); c.translate(320, 150); c.scale(1, 1 - 0.85 * fl); box(c, RR(-150, 0, 150, 320, 14), WHITE, 7); c.save(); c.clipRRect(RR(-150, 0, 150, 320, 14), True); c.drawRect(R(-150, 0, 150, 80), F(CORAL)); c.restore()
    c.drawRRect(RR(-150, 0, 150, 320, 14), S(NAVY, 7)); label(c, "FRIDAY", 0, 42, 40, CREAM, 900); label(c, "WEEK", 0, 128, 30, NAVY, 700, a=0.6); label(c, str(wk), 0, 228, 130, NAVY, 900); c.restore()
    tin = TIN; got = t >= tin; nb = 3 + (1 if got and t < tp else 0)
    flinch = sum(math.sin(math.pi * lin(t, f, f + 0.3)) for f in flips)
    top = W15(c, t, x, 885, 0.92, fat=0.95 - 0.03 * flinch, sq=1 - 0.03 * flinch, bills=nb)
    if t0 + 0.05 <= t < tin: bx, by = mix((1640, 560), (x + 0.92 * 300, top[1] + 0.92 * 150), ease(lin(t, t0 + 0.05, tin))); bill(c, bx, by, -10, 0.95)
    if tp - 0.5 <= t < tp + 0.5:                                                # the sneak, behind his back
        P = (x - 0.92 * 66, top[1] - 30); base = (-140, 300)
        if t < tp: arm(c, base, mix(base, P, ease(lin(t, tp - 0.5, tp))), CORAL, 110)
        else: arm(c, base, mix(P, base, ein(lin(t, tp, tp + 0.5))), CORAL, 110, grip=1, held=1)
    if tturn < t < tturn + 0.8: label(c, "?", x - 280, top[1] - 60, 120, CORAL, 900, pop(t, tturn, 0.3), rot=-8)
    ks = [pop(t, tturn + 0.15, 0.3)] + [pop(t, f, 0.3) for f in flips]
    for (dx, dy, r), k in zip(GH, ks): ghost(c, top[0] + dx, top[1] + dy, r + 2 * math.sin(t * 2 + dx), k)

# ---------------------------------------------------------------- 3. a year of it: the pile rises in one move, then the number sits
ROWS3 = [10, 9, 8, 7, 6, 5, 4, 3]
def s3(c, t, t0, t1):
    ground(c); tt = TT3; u = ease(lin(t, t0 + 0.1, tt - 0.05)); n = max(1, int(round(52 * u))); hpile = 8 * 54 + 40
    c.save(); c.clipRect(R(0, GY - hpile * u - 4, W, GY + 4)); i = 0
    for r, cnt in enumerate(ROWS3):
        for q in range(cnt):
            bill(c, 1240 + (q - (cnt - 1) / 2) * 96 + 6 * math.sin(i * 1.3), GY - 34 - r * 54 + (1 - u) * 60, 3 * math.sin(i * 2.1), 0.7, band=CORAL); i += 1
    c.restore()
    label(c, f"{n} WEEK" + ("S" if n > 1 else ""), 1240, GY - (8 * 54 + 14) * u - 26, 44, NAVY, 900, a=lin(u, 0.05, 0.2))
    plate(c, "≈ $10,000", 1240, 182, 112, NAVY, CREAM, pop(t, tt, 0.3), -3); label(c, "A YEAR", 1240, 294, 52, CORAL, 900, a=lin(t, tt + 0.55, tt + 0.85))
    W15(c, t, 420, 885, 0.72, fat=0.86, bills=3)

# ---------------------------------------------------------------- 4. not stolen: withheld
def s4(c, t, t0, t1):
    ground(c); ts = TS4; ti = TI4
    for k, (x, col) in enumerate(((800, TEAL), (1100, GOLD), (1400, CORAL))): arm(c, (x, -180), (x + 8 * math.sin(t * 2 + k), 240 + 6 * math.sin(t * 2.5 + k * 2)), col, 0, grip=1, held=1)
    w, h = plate(c, "STOLEN?", 1100, 470, 120, CREAM, NAVY, pop(t, t0 + 0.05, 0.3), -2) or (0, 0)
    s = ease(lin(t, ts + 0.1, ts + 0.45))
    if s > 0: c.drawLine(1100 - w - 20, 500, 1100 - w - 20 + (2 * w + 40) * s, 430, S(CORAL, 18))
    plate(c, "WITHHELD", 1100, 680, 104, TEAL, CREAM, stamp(t, ti, 0.22), -6)
    W15(c, t, 400, 885, 0.92, fat=0.9, bills=3, held=(1, glass))

# ---------------------------------------------------------------- 5. on the pay stub; title; the owner picks Walt up
STUB = [("GROSS PAY", GROSS, NAVY), ("SOCIAL SECURITY", -SS, TEAL), ("MEDICARE", -MED, GOLD), ("FEDERAL INCOME TAX", -FED, CORAL), ("NET PAY", NET, NAVY)]
X0, Y0, X1, Y1 = 760, 100, 1560, 800
def rowy(i): return Y0 + 170 + i * 108
def s5(c, t, t0, t1):
    ground(c); tp, tr, TT, TO = TP5, TR5, TT5, TO5
    un = ease(lin(t, t0 + 0.05, t0 + 0.65)); c.save(); c.clipRect(R(X0 - 40, Y0 - 40, X1 + 60, Y0 + (Y1 - Y0 + 60) * un))
    board(c, X0, Y0, X1, Y1, "PAY STUB", 84, 40); label(c, "1 week · single · federal only · 2027 rules · rounded to $1", X0 + 40, Y0 + 116, 24, NAVY, 600, a=0.65, anchor="l")
    for i, (nm, v, col) in enumerate(STUB):
        y = rowy(i); k = lin(t, tp - 0.1 + i * 0.15, tp + 0.15 + i * 0.15)
        if k <= 0: continue
        hl = lin(t, tr + (i - 1) * 0.4 + 0.25, tr + (i - 1) * 0.4 + 0.5) if 1 <= i <= 3 else 0
        if hl > 0: c.drawRRect(RR(X0 + 22, y - 40, X0 + 22 + (X1 - X0 - 44) * hl, y + 40, 10), F(col, 70))
        if i == 4: c.drawLine(X0 + 30, y - 54, X1 - 30, y - 54, S(NAVY, 5))
        c.save(); c.clipRect(R(X0, y - 54, X0 + (X1 - X0) * k, y + 54)); sz = 36 if len(nm) > 14 else 40
        label(c, nm, X0 + 44, y, sz, col, 800, anchor="l"); label(c, ("−" if v < 0 else "") + f"{abs(v):,.0f}", X1 - 44, y, 40, col, 900, anchor="r"); c.restore()
    c.restore()
    for k, col in enumerate((TEAL, GOLD, CORAL)):                                # one taker at a time points at its own line
        y = rowy(k + 1); a0 = tr + k * 0.4; u = back(lin(t, a0, a0 + 0.45)) if t >= a0 else 0
        if u <= 0: continue
        out = ein(lin(t, TT - 0.4, TT)); tipx = 2060 + (1662 + 5 * math.sin(t * 4 + k) - 2060) * u + 500 * out
        arm(c, (2100, y + 70), (tipx, y), col, -30, point=True)
    dim = ease(lin(t, TT - 0.2, TT + 0.1)); c.drawRect(R(0, 0, W, H), F(CREAM, 150 * dim))
    lift = 1000 * ein(lin(t, TO + 0.8, TO + 1.7)); dg = lin(t, TO + 0.7, TO + 0.95)
    ks = 1 / (1 + lift / 260); rx = 0.92 * 300 * 0.9 * 0.52 * ks; c.drawOval(R(380 - rx, 885 - 12.9 * ks, 380 + rx, 885 + 12.9 * ks), F(NAVY, 40 * ks))   # stays on the floor
    top = W15(c, t, 380, 885 - lift, 0.92, fat=0.9, bills=3, held=(1, glass), dangle=dg, shadow=0.0)
    if t >= TO:                                                                  # the owner: never seen, only a hand
        P = (380, top[1] - 105); base = (430, -520); d = ease(lin(t, TO, TO + 0.5))
        arm(c, base, mix(base, P, d) if lift <= 0 else P, SHADOW, 20, w=96, grip=lin(t, TO + 0.5, TO + 0.7), glove=SHADOW, hs=1.7)
    k1, k2 = stamp(t, TT, 0.22), stamp(t, TT + 0.2, 0.22)
    plate(c, "THE ANATOMY OF", 1180, 360, 56, CREAM, NAVY, k1, -3); plate(c, "A PAYCHECK", 1180, 520, 150, NAVY, CREAM, k2, -3)

SCENES = [s1, s2, s3, s4, s5]
assert len(SCENES) == len(CUT) - 1
CHIPS = [(T2, CUT[1], "exact: $1,232.00 − $1,033.15 = $198.85 a week"),
         (CUT[1], CUT[2], "Pay $1,232/week = BLS median, full-time, Q3 2026 · single · federal only · 2027 rules"),
         (CUT[2], CUT[3], "exact: $198.85 × 52 weeks = $10,340 · federal taxes only"),
         (CUT[3], TT5 - 0.2, "Sources: SSA (6.2%) · IRS Topic 751 (1.45%) · IRS IR-2026-133 (2027 brackets)")]

# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)
film.scenes(CUT, SCENES); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame
DIGITS = [("two hundred dollars", "$200"), ("ten thousand dollars", "$10,000")]   # subtitles show figures as digits (CEO 3.12. 08:59)
for _o in CHUNKS:
    for _a, _b in DIGITS: _o[2] = _o[2].replace(_a, _b)
for _i in range(len(CHUNKS) - 1):                                              # a figure split over two subtitle chunks goes whole into the second
    if CHUNKS[_i][2].endswith(" ten") and CHUNKS[_i + 1][2].startswith("thousand dollars"):
        CHUNKS[_i][2] = CHUNKS[_i][2][:-4]; CHUNKS[_i + 1][2] = "$10,000" + CHUNKS[_i + 1][2][len("thousand dollars"):]
    if CHUNKS[_i][2].endswith(" ten thousand") and CHUNKS[_i + 1][2].startswith("dollars"):
        CHUNKS[_i][2] = CHUNKS[_i][2][:-len(" ten thousand")]; CHUNKS[_i + 1][2] = "$10,000" + CHUNKS[_i + 1][2][len("dollars"):]; CHUNKS[_i + 1][0] = CHUNKS[_i][1] = WT("c4", "ten", lead=0.0)
assert sum(o[2].count("$10,000") for o in CHUNKS) == 1 and sum(o[2].count("$200") for o in CHUNKS) == 1 and not any("thousand" in o[2] or "hundred" in o[2] for o in CHUNKS)

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((t_, k))
    tv = TV
    [P_(TS[i] + FALL, "tick") for i in range(8) if i not in GRAB and 0 < TS[i] + FALL < CUT[1]]; P_(T2); [P_(TYK[k], "whoosh") for k in range(3)]; P_(tv + 1.0)
    tp = TP2; P_(TIN + 0.1, "tick"); P_(tp, "whoosh"); P_(tp + 0.6); [P_(f, "tick") for f in FLIPS]
    P_(CUT[2] + 0.1, "whoosh"); P_(TT3)
    P_(CUT[3] + 0.05); P_(TS4 + 0.1, "tick"); P_(TI4, "thud")
    P_(TP5, "tick"); [P_(TR5 + k * 0.4 + 0.2) for k in range(3)]; P_(TT5, "thud"); P_(TT5 + 0.2, "thud"); P_(TO5 + 0.6, "tick"); P_(TO5 + 0.85, "whoosh")
    return E_

if __name__ == "__main__": film.cli(events)
