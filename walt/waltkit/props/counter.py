"""waltkit.props.counter: numbers that count (paycheck ch8: $0 -> $947 as Walt says it, 9 uses; ch7: week 1 -> 52 on the pay stub).
  count(t, a, b, v0, v1)        v0 before a, then to v1 with "out" easing over b - a (at least 0.2 s)
  steps(t, a, b, n0, n1)        whole steps n0 -> n1 (or down) with "io" easing: ch7's week_of
  Counter(a, b, v0, v1, nd=0, settle=None).value(t) / .scale(t) / .draw(c, t, x, y, size, fmt)
    value rounded to nd (nd=-2: hundreds); scale: pops in at a, stamps when it settles (paycheck: pop 0.2 s, stamp 0.16 s x1.35)"""
from ..draw import *
from ..anim import E
from ..marks import L, ELITE

def count(t, a, b, v0, v1, ease="out"): return v0 if t < a else v0 + (v1 - v0) * E(ease, (t - a) / max(0.2, b - a))
def steps(t, a, b, n0=1, n1=52, ease="io"):
    if t < a: return n0
    k = int(abs(n1 - n0) * E(ease, (t - a) / (b - a))); return min(n1, n0 + k) if n1 >= n0 else max(n1, n0 - k)

class Counter:
    def __init__(self, a, b, v0, v1, nd=0, settle=None, pop_s=0.2, stamp_s=0.16, big=1.35):
        self.a, self.b, self.v0, self.v1, self.nd = a, b, v0, v1, nd; self.settle = b if settle is None else settle; self.pop_s, self.stamp_s, self.big = pop_s, stamp_s, big
    def value(self, t):
        v = round(count(t, self.a, self.b, self.v0, self.v1), self.nd); return int(v) if self.nd <= 0 else v
    def scale(self, t): return pop(t, self.a, self.pop_s) * (stamp(t, self.settle, self.stamp_s, self.big) if t >= self.settle else 1.0)
    def draw(self, c, t, x, y, size, fmt="≈ ${:,}", anchor="l", col=NAVY, font=ELITE):
        if t >= self.a: L(c, fmt.format(self.value(t)), x, y, size, col, font, None, anchor, sc=self.scale(t))
