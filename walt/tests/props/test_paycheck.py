"""Phase 3b test: waltkit.props draws what paycheck's own copies draw. Positions: every frame of the part. Pixels: the props drawn on a blank
1920x1080 canvas against paycheck's functions at sample times (MD5 of the pixels). Plate: ch1.plate_sheet and ch8.sheet8 run once as they are
and once with their sheet lines replaced by Plate.begin / Plate.end and numdot / wipe / leader from waltkit.props.plate.
usage: walt py tests.props.test_paycheck"""
import hashlib, importlib, inspect, math, os, random, sys, types
import numpy as np, skia
from waltkit.props.pencil import Note, Pencil, stroke, loop
from waltkit.props import plate as PL
from waltkit.props.counter import count, steps, Counter
from waltkit.props.receipt import Receipt
from waltkit.facts.report import load
M = {p: importlib.import_module(f"episodes.paycheck.{p}.scenes") for p in ("ch1", "ch3", "ch4", "ch5", "ch6", "ch7", "ch8")}
rows = []
def report(what, same, n, note=""): rows.append((what, same, n, note)); print(f"  {'isto' if same else 'NIJE ISTO':<9} {what}: {n}{(' · ' + note) if note else ''}", flush=True)
def frames(m, t0=0.0): return [i / 60 for i in range(int(t0 * 60), int(m.DUR * 60) + 1) if i / 60 >= t0]
def pix(fn, t):
    s = skia.Surface(1920, 1080); c = s.getCanvas(); c.clear(skia.ColorWHITE); fn(c, t); return hashlib.md5(s.toarray().tobytes()).hexdigest()

# ---------------------------------------------------------------- pencil: positions, every frame from the pencil's start
def note(m, p="NOTE"): return Note(getattr(m, p), getattr(m, p + "_XY"), getattr(m, p + "_ROT"), getattr(m, p + "_SZ"))
m = M["ch1"]; P = {"ch1": Pencil(m.TP0).trace(m.LOOP_PTS, m.TLOOP0, m.TLOOP1).write(note(m), m.TW0, m.TW1)}
for k in ("ch3", "ch4"): m = M[k]; P[k] = Pencil(m.TP0).trace(m.LOOP, m.TLOOP0, m.TLOOP1).write(note(m), m.TW0, m.TW1)
m = M["ch5"]; P["ch5"] = Pencil(m.TP0, away=(90, 60)).write(note(m), m.TN0, m.TN1).trace(m.ARW, m.TAR0, m.TAR1)
m = M["ch6"]; P["ch6"] = Pencil(m.TP0, away=(90, 60)).write(note(m), m.TN0, m.TN1).trace(m.LOOPS, m.TL0, m.TL1)
m = M["ch7"]; P["ch7"] = Pencil(m.TP0, away=(120, 80), away_from=m.ARC[-1]).write(note(m), m.TN0, m.TN1).trace(m.ARC, m.TL0, m.TL1).trace(m.HEADS[0][:3], m.TL1, dur=0.12)
m = M["ch8"]; P["ch8 pencil2"] = Pencil(m.TP2, start=(-420.0, -260.0), away=(-130, -150), away_from=m.ARW2[-1]).write(note(m, "NOTE2"), m.TN20, m.TN21).trace(m.ARW2, m.TL20, m.TL21).trace(m.HEAD2[:3], m.TL21, dur=0.12)
P["ch8 pencil5"] = Pencil(m.TP5, start=(2140.0, -160.0), away=(150, -120)).write(note(m, "NOTE5"), m.TN50, m.TN51).trace(m.UL5, m.TL50, m.TL51)
ORIG = {"ch8 pencil2": (M["ch8"], M["ch8"].pencil2, M["ch8"].TP2), "ch8 pencil5": (M["ch8"], M["ch8"].pencil5, M["ch8"].TP5)}
for k, pen in P.items():
    m, pp, tp = ORIG.get(k, (M.get(k), getattr(M.get(k), "pencil_pos", None), getattr(M.get(k), "TP0", None))); ts = frames(m, tp); d = [max(abs(a - b) for a, b in zip(pen.pos(t), pp(t))) for t in ts]; bad = sum(x != 0 for x in d)
    report(f"{k} pencil position", bad == 0, f"{len(ts) - bad}/{len(ts)} frames", "" if not bad else f"largest difference {max(d):.2e} px")
    if bad:                                                                    # where the float differs: the drawn pencil, pixel by pixel
        tb = [t for t, x in zip(ts, d) if x]                                    # every frame where the float differs
        same = sum(pix(lambda c, t: pen.draw(c, t, 34, 640), t) == pix(lambda c, t: m.the_pencil(c, pp(t), 34, 640), t) for t in tb)
        report(f"{k} pencil drawn where the position differs", same == len(tb), f"{same}/{len(tb)} frames, pixels")
# the note and the strokes: pixels
m8 = M["ch8"]
for nm in ("NOTE5",) if hasattr(m8, "NOTE5") else ():
    n = Note(m8.NOTE5, m8.NOTE5_XY, m8.NOTE5_ROT, m8.NOTE5_SZ); fr = [0.0, 0.2, 0.5, 0.83, 1.0]
    s1 = sum(pix(lambda c, f: n.draw(c, f), f) == pix(lambda c, f: m8.note_draw(c, m8.NOTE5, m8.NOTE5_SZ, m8.NOTE5_XY, m8.NOTE5_ROT, f), f) for f in fr)
    s2 = sum(n.tip(f) == m8.note_tip(m8.NOTE5, m8.NOTE5_SZ, m8.NOTE5_XY, m8.NOTE5_ROT, f) for f in fr)
    report("ch8 note drawn (Note.draw vs note_draw)", s1 == len(fr), f"{s1}/{len(fr)} fractions, pixels"); report("ch8 note tip", s2 == len(fr), f"{s2}/{len(fr)}")
m1 = M["ch1"]; fr = [0.05, 0.3, 0.61, 1.0]
s = sum(pix(lambda c, f: stroke(c, m1.LOOP_PTS, m1.LOOP_PTS2, f), f) == pix(lambda c, f: m1.pencil_part(c, m1.LOOP_PTS, m1.LOOP_PTS2, f), f) for f in fr)
report("ch1 pencil stroke (stroke vs pencil_part)", s == len(fr), f"{s}/{len(fr)} fractions, pixels")
s = sum(loop(800, 500, 120, 90, random.Random(k), -4, 1.1) == m8.loop_pts(800, 500, 120, 90, random.Random(k), -4, 1.1) for k in range(5))
report("ch8 pencilled ring (loop vs loop_pts)", s == 5, f"{s}/5 seeds, points")

# ---------------------------------------------------------------- plate: the sheet functions with their sheet lines swapped for Plate
def swapped(m, fn, t_in, caption, t_cap, title, sources, ns_over):
    src = inspect.getsource(getattr(m, fn)).split("\n"); i0 = next(i for i, l in enumerate(src) if l.strip().startswith("dy = -1050"))
    i1 = next(i for i, l in enumerate(src) if "Fig." in l and "LORA_I, 500, a=0.8 * lin(t" in l); assert i1 - i0 == 5, (fn, i0, i1)
    for l, want in zip(src[i0:i1 + 1], ("dy = -1050", "c.save(); c.translate(PCX, PCY + dy)", "c.drawRect(R(", 'L(c, "PLATE I"', 'L(c, "The Anatomy of a Paycheck"', "L(c, ")):
        assert l.strip().startswith(want), (fn, l)
    j = next(i for i in range(len(src) - 1, 0, -1) if src[i].strip() == "c.restore()"); assert src[j - 1].strip().startswith('L(c, "Sources:'), (fn, src[j - 1])
    new = src[:i0] + [f"    _P.begin(c, t, {t_in}, {caption!r}, {t_cap})"] + src[i1 + 1:j - 1] + [f"    _P.end(c, {sources!r})"] + src[j + 1:]
    g = dict(vars(m)); g.update(ns_over); g["_P"] = PL.Plate((g.get("X0", g.get("PX0")), g.get("Y0", g.get("PY0")), g.get("X1", g.get("PX1")), g.get("Y1", g.get("PY1"))), g["PROT"], title)
    exec("\n".join(new), g); return g[fn], len(src) - len(new)
K = types.SimpleNamespace(**vars(M["ch1"])); K.wipe, K.leader, K.numdot = PL.wipe, PL.leader, PL.numdot
m = M["ch1"]; f1, cut1 = swapped(m, "plate_sheet", "TSHEET", "Fig. 1 — one week of US median full-time pay · single · federal taxes only", "TFIG", "The Anatomy of a Paycheck",
                                 "Sources: BLS USDL-26-1604 · SSA · IRS Topic 751 · IRS IR-2026-133 — opened 3 Dec 2026", {"wipe": PL.wipe, "leader": PL.leader, "numdot": PL.numdot})
ts = [m.TSHEET + 0.05, m.TSHEET + 0.3, m.TSHEET + 0.62, m.TSTRIP + 0.3, m.TSEP + 0.3, m.TL["ss"] + 0.6, m.TA["fed"] + 0.3, m.TBR + 0.5, m.TITEM[1], m.TDOT[2], m.DUR - 0.3]
s = sum(pix(f1, t) == pix(m.plate_sheet, t) for t in ts); report(f"ch1 PLATE I (plate_sheet, {cut1} lines fewer)", s == len(ts), f"{s}/{len(ts)} times, pixels")
m = M["ch8"]; f8, cut8 = swapped(m, "sheet8", "TS5", "Fig. 3 — the same week, with every cut from this video · single · Texas · estimates", "TPLATE", "The Anatomy of a Paycheck",
                                 "Sources: BLS · SSA · IRS · U.S. Dept. of Labor · state tax agencies — opened 3–6 Dec 2026", {"K": K})
ts = [m.TS5 + 0.05, m.TS5 + 0.3, m.TS5 + 0.62, m.TPLATE + 0.2, m.TAB15 + 0.5, m.T947A + 0.2, m.T947B + 0.5, m.CUT[4] - 0.1]
s = sum(pix(f8, t) == pix(m.sheet8, t) for t in ts); report(f"ch8 PLATE I, Fig. 3 (sheet8, {cut8} lines fewer)", s == len(ts), f"{s}/{len(ts)} times, pixels")

# ---------------------------------------------------------------- receipt: the same lines (from facts) and the same pixels
F = load(os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), "facts", "paycheck"))
items = [F.item("GROSS PAY, 1 WEEK", "gross", sign=""), F.item("401(K), 5% · EXAMPLE RATE", "k401", src="irs-tc424", note="income tax waits"),
         F.item("HEALTH INSURANCE", "health"), F.item(f"SOCIAL SECURITY {F.text('ss_rate')}", "ss", src="ssa-cbb"),
         F.item(f"MEDICARE {F.text('med_rate')}", "med", src="irs-tc751"), F.item("FEDERAL INCOME TAX", "fed", src="irs-ir-2026-133", note="Pub. 15-T method · 2027"),
         F.item("STATE INCOME TAX, TEXAS", "state", sign=""), F.item("APRIL: STILL OWED", "diff0", sign="", src="irs-ir-2026-133", note=F.show("tax0 − taken0") + " taken")]
r = Receipt(m.RCX0, m.RCX1, m.RY1); T6, TT = m.TS6, m.TTOT
r.c("WALLET ANATOMY", 46, T6 + 0.10, after=47).c("RECEIPT No. 1", 30, T6 + 0.26, after=35).c("THE ANATOMY OF A PAYCHECK", 26, T6 + 0.42, after=25).rule(T6 + 0.56, after=33)
r.items(items, m.TIT).skip(-6).rule(TT - 0.1, after=36).total("NET PAY, TO THE BANK", f"${F['net']:.2f}", TT, after=38).sub("52 PAYDAYS LIKE THIS · TAXES", f"−${m.Y_TAX:,.2f}", TT + 0.22, after=26)
r.rule(TT + 0.36, after=30).c("EVERY NUMBER OPENED AT ITS SOURCE", 23, TT + 0.46, after=29).c("3–6 DEC 2026 · DRAWN IN CODE", 23, TT + 0.58, after=29).c("SIMPLIFIED EXAMPLE · NOT TAX ADVICE", 23, TT + 0.70, 0.75, after=38)
r.bar(m.TBAR).stamp_at(m.TSTAMP6)
report("ch8 receipt lines (builder + facts vs RL)", r.RL == m.RL and r.BARY == m.BARY, f"{sum(a == b for a, b in zip(r.RL, m.RL))}/{len(m.RL)} lines")
ts = [T6 + 0.05, T6 + 0.3, m.TIT[0] + 0.05, m.TIT[2] + 0.1, m.TIT[5] + 0.07, TT + 0.05, TT + 0.15, TT + 0.5, m.TBAR + 0.1, m.TBAR + 0.25, m.TSTAMP6 + 0.05, m.TSTAMP6 + 0.4, m.DUR - 0.1]
s = sum(pix(r.draw, t) == pix(m.receipt, t) for t in ts); report("ch8 receipt drawn", s == len(ts), f"{s}/{len(ts)} times, pixels")
s = sum(r.paper_y(t) == m.paper_y(t) for t in frames(m, T6)); report("ch8 receipt paper", s == len(frames(m, T6)), f"{s}/{len(frames(m, T6))} frames")

# ---------------------------------------------------------------- counter
uses = [("T48A", "TDOL3+0.25", "0.0", "TAX0"), ("T48B", "THUN4+0.45", "0.0", "TAKEN0"), ("T48C", "TPCH7+0.3", "TAKEN0", "TAKEN1"), ("T52C", "TCOM7+0.3", "TAX0", "TAX1"),
        ("T170A", "T170D", "0.0", "BACK"), ("T150A", "T150D", "0.0", "JOB2W"), ("TNEW13", "TFOUR13", "FED", "FED_NEW"), ("TSTAIRS11", "TSTAIRS11+0.75", "TAX0", "TAX2"),
        ("T940A", "T940D", "0.0", "OWED"), ("T285A", "TDOL17-0.1", "0.0", "GAP"), ("T947A", "T947B+0.4", "0.0", "NET"), ("T34A", "T34D", "0.0", "AVG_REFUND")]
ts = frames(m); g = vars(m); ok = 0
for u in uses:
    a, b, v0, v1 = (eval(x, g) for x in u); ok += all(count(t, a, b, v0, v1) == m.cnt(t, a, b, v0, v1) for t in ts)
report("ch8 counting numbers (count vs cnt)", ok == len(uses), f"{ok}/{len(uses)} uses × {len(ts)} frames")
cn = Counter(m.T947A, m.T947B + 0.4, 0.0, m.NET); ok = sum(cn.value(t) == int(round(m.cnt(t, m.T947A, m.T947B + 0.4, 0.0, m.NET))) and
     cn.scale(t) == m.pop(t, m.T947A, 0.2) * (m.stamp(t, m.T947B + 0.4, 0.16, 1.35) if t >= m.T947B + 0.4 else 1.0) for t in ts)
report("ch8 ≈ $947: value and scale", ok == len(ts), f"{ok}/{len(ts)} frames")
cg = Counter(m.T285A, m.TDOL17 - 0.1, 0.0, m.GAP, big=1.4); ok = sum(cg.value(t) == int(round(m.cnt(t, m.T285A, m.TDOL17 - 0.1, 0.0, m.GAP))) and
     cg.scale(t) == m.pop(t, m.T285A, 0.2) * (m.stamp(t, m.TDOL17 - 0.1, 0.16, 1.4) if t >= m.TDOL17 - 0.1 else 1.0) for t in ts)
report("ch8 ≈ $285: value and scale", ok == len(ts), f"{ok}/{len(ts)} frames")
ca = Counter(m.T34A, m.T34D, 0.0, m.AVG_REFUND, nd=-2); ok = sum(ca.value(t) == int(round(m.cnt(t, m.T34A, m.T34D, 0.0, m.AVG_REFUND), -2)) for t in ts)
report("ch8 ≈ $3,400: value (hundreds)", ok == len(ts), f"{ok}/{len(ts)} frames")
tt = [m.T947A + d for d in (0.0, 0.08, 0.2, 0.5)] + [m.T947B + 0.4 + d for d in (0.0, 0.05, 0.2)]
s = sum(pix(lambda c, t: cn.draw(c, t, m.NPX + 36, m.NETY + 48, 42, "≈ ${}"), t) ==
        pix(lambda c, t: m.L(c, f"≈ ${int(round(m.cnt(t, m.T947A, m.T947B + 0.4, 0.0, m.NET)))}", m.NPX + 36, m.NETY + 48, 42, m.NAVY, m.ELITE, None, "l",
                             sc=m.pop(t, m.T947A, 0.2) * (m.stamp(t, m.T947B + 0.4, 0.16, 1.35) if t >= m.T947B + 0.4 else 1.0)), t) for t in tt)
report("ch8 ≈ $947 drawn", s == len(tt), f"{s}/{len(tt)} times, pixels")
m7 = M["ch7"]; ts7 = frames(m7); ok = sum(steps(t, m7.TC0, m7.TC1, 1, 52) == m7.week_of(t) for t in ts7)
report("ch7 week 1 -> 52 (steps vs week_of)", ok == len(ts7), f"{ok}/{len(ts7)} frames")
print(f"{sum(r[1] for r in rows)}/{len(rows)} isto"); sys.exit(0 if all(r[1] for r in rows) else 1)
