"""repro of review points 1, 2, 4 (and F.say) against the current waltkit.facts"""
import json, os, sys, tempfile, subprocess
from decimal import Decimal, ROUND_HALF_UP
from waltkit.facts import Figures
d = tempfile.mkdtemp()
F = Figures(d)
F.example("med_rate", 0.0145, "%"); F.example("gross", 1250); F.calc("med", "med_rate × gross")
print("1. 1.45% x $1,250 =", F.text("med"), "| calculator: $18.13 | chip:", F.exact("med"))
bad = 0; halves = 0; wrong = []
for r, name in ((0.0145, "1.45%"), (0.0765, "7.65%"), (0.062, "6.2%"), (0.12, "12%"), (0.22, "22%")):
    h = w = 0
    for g in range(1, 3001):
        G = Figures(d); G.example("r", r, "%"); G.example("g", g); G.calc("x", "r × g")
        exact = Decimal(repr(r)) * g
        if exact * 1000 % 10 == 5 and (exact * 100) != int(exact * 100): h += 1
        if Decimal(repr(G["x"])) != exact.quantize(Decimal("0.01"), ROUND_HALF_UP): w += 1; wrong.append((name, g)) if name == "1.45%" and 1000 <= g <= 1500 else None
    print(f"   {name} x $1..$3000: half cents {h}, wrong {w}")
print("   1.45% wrong in 1000-1500:", [g for _, g in wrong])
S = Figures(d); S.example("a", 18.5); print("1b. F.say of $18.50 at 0 decimals:", S.say("a", 0), "| calculator: 19")
S.example("b", 1032.5); print("    F.say of $1,032.50:", S.say("b", 0), "| calculator: 1033")
F2 = Figures(d); F2.example("pay", 63960)
print("2. F.eval('100 ÷ 5%') =", F2.eval("100 ÷ 5%"), "| should be 2000")
F2.calc("w", "pay ÷ 5%"); print("   chip:", F2.exact("w"), "| should be $1,279,200")
print("   F.eval('100 × 5%') =", F2.eval("100 × 5%"), "| F.eval('100 − 5%') =", F2.eval("100 − 5%"))
# 4: a source behind F.src without expires; on: null
json.dump({"sources": [{"id": "a", "org": "SSA", "what": "w", "cite": "c", "opened": "2026-12-03"},
                       {"id": "b", "org": "BLS", "what": "w", "cite": "c", "opened": "2026-12-03", "expires": {"on": None, "when": "Q4", "check": "x"}}]},
          open(os.path.join(d, "sources.json"), "w"))
open(os.path.join(d, "figures.py"), "w").write('from waltkit.facts import Figures\nF = Figures(__file__)\nF.src("ss_rate", 0.062, "a", "%")\nF.src("gross", 1232, "b")\nF.done()\n')
from waltkit.facts import load
G = load(d); print("4. F.done(): passes with source 'a' without expires and 'b' with on: null")
print("   due:", [(r["source"], r["state"]) for r in G.due("2027-01-30")], "(source 'a' is not in the list)")
r = subprocess.run([os.path.expanduser("~/mnt/walt/walt"), "facts", d, "--due", "2027-01-30"], capture_output=True, text=True)
print("   walt facts --due exit", r.returncode, "|", r.stdout.strip().splitlines()[0])
# 1c (found while fixing 1): a figure shown with fewer decimals than it has (show "x:.0", text(name, nd)) is rounded by Python's format
from waltkit.facts import money, pct
H = Figures(d); H.example("tip", 18.5); H.example("rate", 0.0145, "%")
print("1c. pct(0.0125, 1) =", pct(0.0125, 1), "| calculator: 1.3%")
print("    show('tip:.0') =", H.show("tip:.0"), "| calculator: $19 · money(1032.5, 0) =", money(1032.5, 0), "| $1,033 · pct(0.0145, 1) =", pct(0.0145, 1), "| 1.5%")
