"""waltkit.props.receipt: the receipt that prints line by line (paycheck ch8, RECEIPT No. 1), its lines from waltkit.facts (F.item).
  r = Receipt(x0=900, x1=1690, y1=918)                                    paper from x0 to x1, at most down to y1, tilted 1.3 deg
  r.c("WALLET ANATOMY", 46, t, after=47) · r.rule(t, after=33) · r.items(rows, times) · r.total(label, amount, t, after) · r.sub(...)
  r.skip(dy) · r.bar(t) (the barcode, where the paper ends) · r.stamp_at(t, "CHECKED")
  r.draw(c, t)       paper comes down a little past the last printed line; each line wipes in; total stamps; then barcode and stamp
A line is (y, time, kind, payload) as in paycheck's RL; r.RL is that list."""
import skia
from ..draw import *
from ..anim import E
from ..marks import T, L, zig, ELITE
from .plate import wipe

class Receipt:
    def __init__(self, x0=900.0, x1=1690.0, y1=918.0, rot=1.3, pivot_y=500, top=40):
        self.RCX0, self.RCX1, self.RY1, self.RC = x0, x1, y1, (x0 + x1) / 2; self.rot, self.pivot = rot, pivot_y
        self.RL, self.y, self.TBAR, self.BARY, self.TSTAMP, self.STAMP = [], top, None, None, None, "CHECKED"
    def _add(self, kind, payload, t, after): self.RL.append((self.y, t, kind, payload)); self.y += after; return self
    def c(self, txt, size, t, a=1.0, after=0): return self._add("c", (txt, size, a), t, after)
    def rule(self, t, after=0): return self._add("rule", None, t, after)
    def total(self, label, amount, t, after=0): return self._add("tot", (label, amount), t, after)
    def sub(self, label, amount, t, after=0): return self._add("sub", (label, amount), t, after)
    def skip(self, dy): self.y += dy; return self
    def item(self, label, amount, src, t, after=59, src_dy=30, src_dt=0.12):
        self.RL.append((self.y, t, "item", (label, amount))); self.RL.append((self.y + src_dy, t + src_dt, "src", src)); self.y += after; return self
    def items(self, rows, times, **kw):
        for (label, amount, src), t in zip(rows, times): self.item(label, amount, src, t, **kw)
        return self
    def bar(self, t):
        self.BARY, self.TBAR = self.y, t; assert self.BARY + 22 < self.RY1 - 8, ("the receipt is longer than its paper", self.BARY); return self
    def stamp_at(self, t, text="CHECKED"): self.TSTAMP, self.STAMP = t, text; return self
    def paper_y(self, t):
        """how far the paper has come down: a little past the last line printed"""
        y = 0.0
        for ly, lt, kind, pl in self.RL:
            if t >= lt: y = max(y, ly + 26 + 14 * E("out", (t - lt) / 0.12))
        if self.TBAR is not None and t >= self.TBAR: y = max(y, self.RY1 * E("out", (t - self.TBAR) / 0.2) if t < self.TBAR + 0.2 else self.RY1)
        return min(self.RY1, y)
    def draw(self, c, t):
        RCX0, RCX1, RC, TBAR, BARY = self.RCX0, self.RCX1, self.RC, self.TBAR, self.BARY
        yb = self.paper_y(t)
        if yb <= 0: return
        c.save(); c.translate(RC, self.pivot); c.rotate(self.rot); c.translate(-RC, -self.pivot)
        sh = skia.Path(); sh.moveTo(RCX0 + 14, -60); sh.lineTo(RCX1 + 14, -60); sh.lineTo(RCX1 + 14, yb + 16)
        for x, y in reversed(zig(RCX0 + 14, RCX1 + 14, yb + 16)): sh.lineTo(x, y)
        sh.close(); c.drawPath(sh, F(NAVY, 40)); pp = skia.Path(); pp.moveTo(RCX0, -60); pp.lineTo(RCX1, -60); pp.lineTo(RCX1, yb)
        for x, y in reversed(zig(RCX0, RCX1, yb)): pp.lineTo(x, y)
        pp.close(); c.drawPath(pp, F(WHITE)); c.drawPath(pp, S(NAVY, 5)); c.save(); c.clipPath(pp, True)
        for ly, lt, kind, pl in self.RL:
            if t < lt: continue
            k = lin(t, lt, lt + 0.14)
            if kind == "c": wipe(c, pl[0], RC - T(pl[0], pl[1], NAVY, ELITE).width() / 2, ly, pl[1], ELITE, None, k, a=pl[2])
            elif kind == "rule": c.drawLine(RCX0 + 40, ly, RCX0 + 40 + (RCX1 - RCX0 - 80) * k, ly, S(NAVY, 3, dash=(10, 9)))
            elif kind == "item": wipe(c, pl[0], RCX0 + 44, ly, 31, ELITE, None, k); L(c, pl[1], RCX1 - 44, ly, 31, NAVY, ELITE, None, "r", a=lin(t, lt + 0.08, lt + 0.16))
            elif kind == "src": wipe(c, pl, RCX0 + 74, ly, 22, ELITE, None, k, a=0.66)
            elif kind == "tot": wipe(c, pl[0], RCX0 + 44, ly, 37, ELITE, None, k); L(c, pl[1], RCX1 - 44, ly, 37, NAVY, ELITE, None, "r", sc=stamp(t, lt + 0.1, 0.14, 1.3) if t >= lt + 0.1 else 0.0)
            elif kind == "sub": wipe(c, pl[0], RCX0 + 44, ly, 25, ELITE, None, k, a=0.8); L(c, pl[1], RCX1 - 44, ly, 25, NAVY, ELITE, None, "r", a=0.8 * lin(t, lt + 0.08, lt + 0.16))
        if TBAR is not None and t >= TBAR:
            for i in range(26):                                                         # the barcode is the episode number
                if t >= TBAR + 0.012 * i: bw_ = 3 + ((i * 7 + 1) % 4) * 3; c.drawRect(R(RCX0 + 60 + i * 14, BARY - 22, RCX0 + 60 + i * 14 + bw_, BARY + 22), F(NAVY))
        c.restore()
        if self.TSTAMP is not None and t >= self.TSTAMP:
            ks = 0.92 * stamp(t, self.TSTAMP, 0.16, 2.0); c.save(); c.translate(RCX1 - 150, BARY + 6); c.rotate(-7); c.scale(ks, ks); c.drawRRect(RR(-104, -32, 104, 32, 10), F(WHITE, 200)); c.drawRRect(RR(-104, -32, 104, 32, 10), S(CORAL, 7, 235)); label(c, self.STAMP, 0, 0, 36, CORAL, 900, a=0.95); c.restore()
        c.restore()
