"""waltkit.props.plate: PLATE I, the atlas sheet (paycheck ch1 Fig. 1, ch2-ch3 on top of it, ch8 Fig. 3).
  P = Plate((X0, Y0, X1, Y1), rot=-0.7, title="The Anatomy of a Paycheck")
  P.begin(c, t, t_in, caption, t_caption)   drops in from above at t_in (0.5 s), frame, "PLATE I · WALLET ANATOMY", title, Fig. caption
  ... the figure, in sheet coordinates (P.to_screen(x, y) for things drawn outside the sheet) ...
  P.end(c, sources)                          the sources line at the foot, then back to screen coordinates
  numdot(c, x, y, n, k)   a numbered dot (legend);  wipe(c, txt, x, y, size, font, wght, k)  a label wiped in from the left
  leader(c, pts, k)       a leader line drawn to the fraction k of its length"""
import math
import skia
from ..draw import *
from ..anim import E
from ..marks import T, L, PAPER2, LORA, LORA_I

def numdot(c, x, y, n, k=1.0):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(k, k); c.drawCircle(0, 0, 22, F(PAPER2)); c.drawCircle(0, 0, 22, S(NAVY, 3.5)); L(c, str(n), 0, -1, 30, NAVY, LORA, 600); c.restore()
def wipe(c, txt, x, y, size, font, wght, k, anchor="l", a=1.0, col=NAVY):
    if k <= 0: return
    im = T(txt, size, col, font, wght); w, h = im.width(), im.height(); x0 = x if anchor == "l" else x - w
    c.save(); c.clipRect(R(x0 - 4, y - h, x0 + w * k + 4, y + h)); L(c, txt, x, y, size, col, font, wght, anchor, a=a); c.restore()
def leader(c, pts, k):
    """a polyline drawn up to the fraction k of its length"""
    if k <= 0: return
    tot = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])); left = tot * clamp(k); p = skia.Path(); p.moveTo(*pts[0])
    for a, b in zip(pts, pts[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        if d <= left: p.lineTo(*b); left -= d
        else: u = left / d; p.lineTo(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); break
    c.drawPath(p, S(NAVY, 2.6)); c.drawCircle(pts[0][0], pts[0][1], 6, F(NAVY))

class Plate:
    def __init__(self, box=(70, 62, 1390, 928), rot=-0.7, title="", label="PLATE I", brand="WALLET ANATOMY"):
        self.X0, self.Y0, self.X1, self.Y1 = box; self.PCX, self.PCY = (self.X0 + self.X1) / 2, (self.Y0 + self.Y1) / 2; self.PROT = rot
        self.title, self.label, self.brand = title, label, brand
    def to_screen(self, x, y):
        r = math.radians(self.PROT); dx, dy = x - self.PCX, y - self.PCY; return (self.PCX + dx * math.cos(r) - dy * math.sin(r), self.PCY + dx * math.sin(r) + dy * math.cos(r))
    def begin(self, c, t, t_in, caption="", t_caption=0.0):
        X0, Y0, X1, Y1, PCX, PCY = self.X0, self.Y0, self.X1, self.Y1, self.PCX, self.PCY
        dy = -1050 * (1 - E("out", (t - t_in) / 0.5)); rot = self.PROT + 2.2 * (1 - E("out", (t - t_in) / 0.6))
        c.save(); c.translate(PCX, PCY + dy); c.rotate(rot); c.translate(-PCX, -PCY)
        c.drawRect(R(X0 + 12, Y0 + 16, X1 + 12, Y1 + 16), F(NAVY, 36)); c.drawRect(R(X0, Y0, X1, Y1), F(PAPER2)); c.drawRect(R(X0, Y0, X1, Y1), S(NAVY, 4)); c.drawRect(R(X0 + 16, Y0 + 16, X1 - 16, Y1 - 16), S(NAVY, 1.6))
        L(c, self.label, X0 + 54, Y0 + 56, 30, NAVY, LORA, 600, "l"); L(c, "·  " + self.brand, X0 + 54 + T(self.label, 30, NAVY, LORA, 600).width() + 4, Y0 + 57, 21, NAVY, LORA, 600, "l", a=0.65)
        if self.title: L(c, self.title, PCX, Y0 + 120, 62, NAVY, LORA_I, 600)
        if caption: L(c, caption, PCX, Y0 + 178, 25, NAVY, LORA_I, 500, a=0.8 * lin(t, t_caption, t_caption + 0.4))
    def end(self, c, sources=""):
        if sources: L(c, sources, self.PCX, self.Y1 - 40, 22, NAVY, LORA_I, 500, a=0.7)
        c.restore()
