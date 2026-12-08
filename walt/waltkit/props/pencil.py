"""waltkit.props.pencil: the owner's pencil and the note it writes (paycheck ch1, ch3-ch8).
  n = Note("still mine?", (1290, 792), -4.0, 108)          n.tip(fr) where the pencil is while writing; n.draw(c, fr) the note up to fr
  P = Pencil(TP0).trace(LOOP, TL0, TL1).write(n, TW0, TW1)  P.pos(t) the tip; P.draw(c, t) the pencil (from t0 on)
  stroke(c, pts, pts2, frac)   a pencil line up to frac (two wobbled passes);  loop(cx, cy, rx, ry, rnd)  a pencilled ring (pts, pts2)
Moves between steps: from the rest point "out", between steps "io", away at the end "out" over 0.4 s by `away` (paycheck: (70, 46) in ch1,
ch3, ch4; (90, 60) in ch5, ch6; (120, 80) from the arc's end in ch7)."""
import math
import skia
from ..draw import *
from ..anim import E
from ..marks import T, wob, path_of, the_pencil, PENCIL, CAVEAT

class Note:
    def __init__(self, txt, xy, rot=-4.0, size=108): self.txt, self.xy, self.rot, self.size = txt, xy, rot, size
    def tip(self, fr):
        w = T(self.txt, self.size, PENCIL, CAVEAT, 700).width(); r = math.radians(self.rot); lx, ly = -w / 2 + w * fr, 14 + 9 * math.sin(fr * 46)
        return (self.xy[0] + lx * math.cos(r) - ly * math.sin(r), self.xy[1] + lx * math.sin(r) + ly * math.cos(r))
    def draw(self, c, fr):
        if fr <= 0: return
        im = T(self.txt, self.size, PENCIL, CAVEAT, 700); w, h_ = im.width(), im.height(); c.save(); c.translate(*self.xy); c.rotate(self.rot); c.clipRect(R(-w / 2, -h_, -w / 2 + w * fr, h_)); pt = skia.Paint(AntiAlias=True); pt.setAlphaf(0.92)
        c.drawImage(im, -w / 2, -h_ / 2, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), pt); c.restore()

def stroke(c, pts, pts2, frac, w=7):
    m = max(2, int(len(pts) * clamp(frac))); c.drawPath(path_of(pts[:m]), S(PENCIL, w, 225)); m2 = max(2, int(len(pts2) * clamp(frac))); c.drawPath(path_of(pts2[:m2]), S(PENCIL, w * 0.45, 125))
def loop(cx, cy, rx, ry, rnd, rot=-4, turns=1.1):
    a0 = math.radians(205); pts = []
    for i in range(64):
        u = i / 63; a = a0 + u * turns * 2 * math.pi; g = 1 + 0.06 * u; x, y = rx * g * math.cos(a), ry * g * math.sin(a); r = math.radians(rot); pts.append((cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)))
    p1 = wob(pts, 1.6, rnd, 9); return p1, wob([(x + 1.5, y - 1.2) for x, y in p1], 1.0, rnd, 9)

class Pencil:
    def __init__(self, t0, start=(2120.0, 1210.0), away=(70, 46), away_s=0.4, away_from=None):
        self.t0, self.start, self.away, self.away_s, self.away_from, self.steps = t0, start, away, away_s, away_from, []
    def trace(self, pts, t0, t1=None, dur=None):
        """along pts from t0 to t1; or a tap of dur seconds (ch7: the arrowhead), after which the lift-off counts from t0 + dur as written"""
        self.steps.append(("trace", pts, t0, t0 + dur if dur is not None else t1, dur)); return self
    def write(self, note, t0, t1): self.steps.append(("write", note, t0, t1, None)); return self
    @staticmethod
    def _at(st, u): return st[1][min(len(st[1]) - 1, int(len(st[1]) * u))] if st[0] == "trace" else st[1].tip(u)
    @staticmethod
    def _first(st): return st[1][0] if st[0] == "trace" else st[1].tip(0.0)
    @staticmethod
    def _last(st): return st[1][-1] if st[0] == "trace" else st[1].tip(1.0)
    def pos(self, t):
        end, tt, last = self.start, self.t0, None
        for i, st in enumerate(self.steps):
            if t < st[2]: return mix(end, self._first(st), E("out" if i == 0 else "io", (t - tt) / (st[2] - tt)))
            if t < st[3]: return self._at(st, lin(t, st[2], st[3]))
            end, tt, last = self._last(st), st[3], st
        u = (t - last[2] - last[4]) if last is not None and last[4] is not None else (t - tt)
        end = self.away_from or end; return mix(end, (end[0] + self.away[0], end[1] + self.away[1]), E("out", u / self.away_s))
    def draw(self, c, t, ang=34, length=640):
        if t >= self.t0: the_pencil(c, self.pos(t), ang, length)
