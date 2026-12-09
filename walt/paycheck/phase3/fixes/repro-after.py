"""the same cases as repro124.py, after the Phase 3a fixes 1, 2, 4 (waltkit.facts core + report)"""
import json, os, subprocess, tempfile
from decimal import Decimal, ROUND_HALF_UP
from waltkit.facts import Figures, money, pct
from waltkit.facts.report import load, due
d = tempfile.mkdtemp()
F = Figures(d); F.example("med_rate", 0.0145, "%"); F.example("gross", 1250); F.calc("med", "med_rate × gross")
print("1. 1.45% x $1,250 =", F.text("med"), "| calculator: $18.13 | chip:", F.exact("med"))
for r, name in ((0.0145, "1.45%"), (0.0765, "7.65%"), (0.062, "6.2%"), (0.12, "12%"), (0.22, "22%")):
    h = w = 0
    for g in range(1, 3001):
        G = Figures(d); G.example("r", r, "%"); G.example("g", g); G.calc("x", "r × g"); exact = Decimal(repr(r)) * g
        if exact * 1000 % 10 == 5 and (exact * 100) != int(exact * 100): h += 1
        if Decimal(repr(G["x"])) != exact.quantize(Decimal("0.01"), ROUND_HALF_UP): w += 1
    print(f"   {name} x $1..$3000: half cents {h}, wrong {w}")
S = Figures(d); S.example("a", 18.5); S.example("b", 1032.5); print("1b. F.say $18.50:", S.say("a", 0), "| $1,032.50:", S.say("b", 0), "| calculator: 19, 1033")
H = Figures(d); H.example("tip", 18.5)
print("1c. pct(0.0125, 1) =", pct(0.0125, 1), "| show('tip:.0') =", H.show("tip:.0"), "| money(1032.5, 0) =", money(1032.5, 0), "| calculator: 1.3%, $19, $1,033")
F2 = Figures(d); F2.example("pay", 63960)
print("2. F.eval('100 ÷ 5%') =", F2.eval("100 ÷ 5%"), "| F.eval('100 × 5%') =", F2.eval("100 × 5%"), "| F.eval('100 − 5%') =", F2.eval("100 − 5%"))
F2.calc("w", "pay ÷ 5%"); print("   chip:", F2.exact("w"))
print("   '(2 + 3) × 10% ÷ 4%' =", F2.eval("(2 + 3) × 10% ÷ 4%"), "| 1 ÷ 3 =", F2.eval("1 ÷ 3"))
def case(title, sources, figs, done=True):
    e = tempfile.mkdtemp(); json.dump({"sources": sources}, open(os.path.join(e, "sources.json"), "w"))
    open(os.path.join(e, "figures.py"), "w").write("from waltkit.facts import Figures\nF = Figures(__file__)\n" + figs + ("F.done()\n" if done else ""))
    try: G = load(e); print(f"4. {title}: loads; due:", [(r["source"], r["state"]) for r in due(G, "2027-01-30")])
    except Exception as x: print(f"4. {title}: STOP {type(x).__name__}: {x}")
    r = subprocess.run([os.path.expanduser("~/mnt/walt/walt"), "facts", e, "--due", "2027-01-30"], capture_output=True, text=True)
    print(f"   walt facts --due: exit {r.returncode}"); return e
base = {"org": "SSA", "what": "w", "cite": "c", "opened": "2026-12-03"}
two = 'F.src("ss_rate", 0.062, "a", "%")\nF.src("gross", 1232, "b")\n'
case("a without expires, b with on: null", [dict(base, id="a"), dict(base, id="b", expires={"on": None, "when": "Q4", "check": "x"})], two)
case("a never without why, b on 'Q4 2026'", [dict(base, id="a", expires={"never": " "}), dict(base, id="b", expires={"on": "Q4 2026"})], two)
case("a never + why, b on 2027-01-15", [dict(base, id="a", expires={"never": "set in the law"}), dict(base, id="b", expires={"on": "2027-01-15", "when": "Q4"})], two)
case("a never + why, b on 2027-06-01", [dict(base, id="a", expires={"never": "set in the law"}), dict(base, id="b", expires={"on": "2027-06-01", "when": "Q4"})], two)
case("no F.done(), b on: null (the list must still speak)", [dict(base, id="a", expires={"never": "law"}), dict(base, id="b", expires={"on": None})], two, done=False)
case("a source only in the description, no expires", [dict(base, id="a", expires={"never": "law"}), dict(base, id="b", expires={"on": "2027-06-01"}), dict(base, id="c")], two)
