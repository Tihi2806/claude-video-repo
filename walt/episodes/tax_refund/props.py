"""tax_refund: props that more than one part draws (the episode's shared code: every part's build takes this file as an input).
  brick()     the refund: a banded stack of bills seen from the side. In chapter 1's jar its height is its amount, so w and h can be given.
              ghost 0..1 = a dashed outline (money that is not there); fan 0..1 = riffled: the top slips lift and spread on both sides of the band
  star(), bow()   what the cold open sticks on the brick ("a bonus", "a gift") before each falls off
  calendar()  the wall calendar of the cold open (February: 4 rows of 7)
  walt()      rig.walt15 with the canvas left as it found it. walt15 restores once more than it saves, so in a scene everything drawn after
              Walt lost the film's zoom (found 9.12.2026 on the pencil loop of chapter 1). The kit is not changed: paycheck's approved frames
              were drawn with it. New parts draw Walt with walt().
Parts import by name: from episodes.tax_refund.props import brick, walt, BRW, BRH."""
import math
import skia
from waltkit.scene import *
from waltkit.marks import T, L, PAPER2

BRW, BRH = 184.0, 142.0

def walt(c, x, y, s=1.0, P=None):
    n = c.getSaveCount(); c.save(); top = walt15(c, x, y, s, P); c.restoreToCount(n); return top

def brick(c, cx, cy, sc=1.0, rot=0.0, w=BRW, h=BRH, a=1.0, band=True, ghost=0.0, fan=0.0):
    if a <= 0 or sc <= 0: return
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(sc, sc); x0, y0, x1, y1 = -w / 2, -h / 2, w / 2, h / 2; g = clamp(ghost); s = 1 - g; bw = w * 0.56
    if g > 0: c.drawRect(R(x0, y0, x1, y1), F(CORAL, 30 * g * a)); c.drawRect(R(x0 + 3, y0 + 3, x1 - 3, y1 - 3), S(CORAL, 5, 255 * g * a, dash=(13, 9)))
    if s > 0:
        A_ = 255 * a * s; c.drawRect(R(x0 + 7, y0 + 9, x1 + 7, y1 + 9), F(NAVY, 40 * a * s)); c.drawRect(R(x0, y0, x1, y1), F(GREEN, A_)); n = max(2, int(round(h / 6.35)))
        for i in range(1, n): y = y0 + h * i / n; c.drawLine(x0 + 4, y, x1 - 4, y, S(DGREEN, 1.6, 0.6 * A_))
        c.drawRect(R(x0, y0, x1, y1), S(NAVY, 6, A_))
        if fan > 0:                                                              # riffled: on both sides of the band the top slips lift and spread
            for sx in (-1, 1):
                for i in range(6, -1, -1):
                    c.save(); c.translate(sx * (bw / 2 - 5), y0 + 5); c.rotate(-sx * (4 + 8.5 * i) * fan); ln = (w - bw) / 2 + 8 - 1.5 * i
                    r_ = R(0, -7, ln, 0) if sx > 0 else R(-ln, -7, 0, 0); c.drawRect(r_, F(GREEN, A_)); c.drawRect(r_, S(NAVY, 3.5, A_)); c.restore()
        if band:
            c.drawRect(R(-bw / 2, y0 - 4, bw / 2, y1 + 4), F(PAPER2, A_)); c.drawRect(R(-bw / 2, y0 + 9, bw / 2, y0 + 16), F(CORAL, A_)); c.drawRect(R(-bw / 2, y1 - 16, bw / 2, y1 - 9), F(CORAL, A_))
            c.drawRect(R(-bw / 2, y0 - 4, bw / 2, y1 + 4), S(NAVY, 4.5, A_)); k = min(1.0, h / BRH)
            L(c, "U.S. TREASURY", 0, -36 * k, 10.5, NAVY, MONT, 800, a=0.85 * a * s); L(c, "TAX", 0, -11 * k, 22, NAVY, MONT, 900, a=a * s); L(c, "REFUND", 0, 16 * k, 22, NAVY, MONT, 900, a=a * s)
    c.restore()

def star(c, x, y, sc=1.0, rot=0.0, a=1.0, txt="BONUS"):
    if a <= 0 or sc <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc); p = skia.Path()
    for i in range(24):
        r = 56 if i % 2 == 0 else 43; q = math.radians(i * 15); pt = (r * math.cos(q), r * math.sin(q)); p.moveTo(*pt) if i == 0 else p.lineTo(*pt)
    p.close(); c.drawPath(p, F(GOLD, 255 * a)); c.drawPath(p, S(NAVY, 5, 255 * a)); label(c, txt, 0, 0, 20, NAVY, 900, a=a); c.restore()

def bow(c, x, y, sc=1.0, rot=0.0, a=1.0):
    if a <= 0 or sc <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc); A_ = 255 * a
    for sx in (-1, 1):
        t = skia.Path(); t.moveTo(0, 0); t.lineTo(sx * 26, 52); t.lineTo(sx * 44, 40); t.lineTo(sx * 12, -2); t.close(); c.drawPath(t, F(CORAL, A_)); c.drawPath(t, S(NAVY, 5, A_))
    for sx in (-1, 1):
        c.save(); c.rotate(sx * 24); c.drawOval(R(sx * 6 if sx > 0 else -66, -24, 66 if sx > 0 else -6, 24), F(CORAL, A_)); c.drawOval(R(sx * 6 if sx > 0 else -66, -24, 66 if sx > 0 else -6, 24), S(NAVY, 5, A_))
        c.drawOval(R(sx * 22 if sx > 0 else -50, -10, 50 if sx > 0 else -22, 10), F(CREAM, 0.5 * A_)); c.restore()
    c.drawCircle(0, 0, 15, F(CORAL, A_)); c.drawCircle(0, 0, 15, S(NAVY, 5, A_)); c.restore()

def calendar(c, x, y, month="FEB"):
    c.drawRRect(RR(x - 122, y + 12, x + 138, y + 262, 12), F(NAVY, 28)); box(c, RR(x - 130, y, x + 130, y + 250, 12), WHITE, 7)
    c.save(); c.clipRRect(RR(x - 130, y, x + 130, y + 250, 12), True); c.drawRect(R(x - 130, y, x + 130, y + 72), F(CORAL)); c.restore(); c.drawRRect(RR(x - 130, y, x + 130, y + 250, 12), S(NAVY, 7))
    label(c, month, x, y + 37, 42, CREAM, 900)
    for r in range(4):
        for q in range(7): c.drawRRect(RR(x - 113 + q * 33, y + 92 + r * 37, x - 113 + q * 33 + 25, y + 92 + r * 37 + 26, 5), F(GRID))
    c.drawCircle(x - 78, y - 2, 10, F(NAVY)); c.drawCircle(x + 78, y - 2, 10, F(NAVY))
