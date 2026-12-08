"""[waltkit.anim = anim15.py, moved as it is (Phase 1).]
Walt v1.5 animation engine, shared by the Walt films (taken from rig-v15/motion15.py and coldopen-v2/coldopen15.py).
E() easings · Track (numbers, points with arcs) · Step · dmp() spring kick · Actor = one Walt: expression blend, eyes that lead the head,
soft blinks, breathing, idle arms, gestures that grow, spring kicks on body / bills / tab (reset at every cut). Actor.params(t) -> P for walt15()."""
import math
from .rig import *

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

class Actor:
    """one Walt. Times are absolute; cut() sets a pose at once and resets the spring kicks."""
    def __init__(self, face0="happy", look0=(0.0, 0.0), armL=(-196, -76), armR=(196, -76)):
        self.look, self.turn, self.brow, self.tremble = Track(look0, "pt"), Track(0.0), Track(0.0), Track(0.0)
        self.AL, self.AR = Track(armL, "pt", -1), Track(armR, "pt", 1)
        self.G = {k: Track(0.0) for k in ("pointL", "pointR", "thumbL", "thumbR")}; self.pdirL, self.pdirR = Track(180.0), Track(0.0)
        self.FT = {k: (Track(0.0), Track(0.0)) for k in FACE_KEYS}; self.MOUTH = Step(FACES[face0]["mouth"]); self.MT = [0.0]
        for k in FACE_KEYS:
            v = FACES[face0][k]; self.FT[k][0].init, self.FT[k][1].init = (v if isinstance(v, tuple) else (v, v))
        self.blinks, self.cuts = [], [0.0]; self.K = dict(sq=[], lift=[], sway=[], tab=[])
    def face(self, t0, name, dur=0.25, **over):
        fp = dict(FACES[name]); fp.update(over)
        for k in FACE_KEYS:
            v = fp[k]; L_, R_ = (v if isinstance(v, tuple) else (v, v)); self.FT[k][0].to(t0, L_, dur, "io"); self.FT[k][1].to(t0, R_, dur, "io")
        self.MOUTH.at(t0 + dur * 0.3, fp["mouth"]); self.MT.append(t0 + dur * 0.3); return self
    def cut(self, t0, face, look, turn=0.0, brow=0.0, armL=(-196, -76), armR=(196, -76)):
        self.face(t0, face, 0.001); self.look.to(t0, look, 0.001); self.turn.to(t0, turn, 0.001); self.brow.to(t0, brow, 0.001); self.tremble.to(t0, 0.0, 0.001)
        self.AL.to(t0, armL, 0.001); self.AR.to(t0, armR, 0.001)
        for g in self.G.values(): g.to(t0, 0.0, 0.001)
        self.cuts.append(t0); self.cuts.sort(); return self
    def arms(self, t0, L=None, R=None, dur=0.45, ez="io", arc=0.06, stagger=0.04, lead="L"):
        if L: self.AL.to(t0 + (0.0 if lead == "L" else stagger), L, dur, ez, arc)
        if R: self.AR.to(t0 + (0.0 if lead == "R" else stagger), R, dur, ez, arc)
        return self
    def gesture(self, t0, name, v=1.0, dur=0.3):                                 # pointL/pointR/thumbL/thumbR grow out, never pop
        self.G[name].to(t0, v, dur, "out" if v > 0 else "io"); return self
    def kick(self, kind, t0, size): self.K[kind].append((t0, size)); return self
    def kicks(self, t, kind, f, z):
        a = max(c for c in self.cuts if c <= t); return sum(s * dmp(t - t0, f, z) for t0, s in self.K[kind] if a <= t0 <= t)
    def params(self, t, **over):
        lk = self.look(t); sc_ = int(t / 0.62); jit = ((math.sin(sc_ * 12.9898) * 43758.5453) % 1 - 0.5, (math.sin(sc_ * 78.233) * 12345.678) % 1 - 0.5)
        lk = (clamp(lk[0] + 0.09 * jit[0], -1, 1), clamp(lk[1] + 0.07 * jit[1], -1, 1))
        sq0 = over.pop("sq", 1.0) * (1 + 0.008 * math.sin(2 * math.pi * 0.42 * t)) * (1 - 0.03 * self.kicks(t, "sq", 2.6, 0.3))
        fp = {k: (self.FT[k][0](t), self.FT[k][1](t)) for k in FACE_KEYS}
        ms = max([m for m in self.MT if m <= t] + [0.0]); fp["mw"] = tuple(v * (0.86 + 0.14 * E("back", (t - ms) / 0.16)) for v in fp["mw"])
        P = dict(t=t, face="neutral", fp=fp, mouth=self.MOUTH(t), look=lk, blink=blink_at(t, self.blinks), turn=self.turn(t), brow=self.brow(t),
                 tremble=self.tremble(t), sq=sq0, bill_lift=self.kicks(t, "lift", 2.8, 0.25), bill_sway=self.kicks(t, "sway", 2.3, 0.18), tab_rot=self.kicks(t, "tab", 3.1, 0.2),
                 pdirL=self.pdirL(t), pdirR=self.pdirR(t))
        for k, g in self.G.items(): P[k] = g(t)
        aL, aR = self.AL(t), self.AR(t); idle = 3 * math.sin(2 * math.pi * 0.42 * t + 1.0)
        P["armL"], P["armR"] = (aL[0], aL[1] + idle), (aR[0], aR[1] - idle)
        P.update(over); return P
