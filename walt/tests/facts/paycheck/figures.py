"""The Anatomy of a Paycheck as waltkit.facts figures (Phase 3a test: the same numbers as chapters 1 and 3-8, from one place)."""
from waltkit.facts import Figures
F = Figures(__file__)
# what the sources say
F.src("gross", 1232, "bls-wkyeng")
F.src("ss_rate", 0.062, "ssa-cbb", "%"); F.src("med_rate", 0.0145, "irs-tc751", "%")
F.src("std", 16600, "irs-ir-2026-133"); F.src("b10", 12800, "irs-ir-2026-133"); F.src("b12_top", 52025, "irs-ir-2026-133")
F.src("health", 39.46, "bls-premiums", why="employee share for single coverage, a week (chapter 3)")
F.src("state", 0, "state-tax", why="Texas: no individual income tax")
F.src("avg_refund", 3366, "irs-season")
F.const("weeks", 52)
F.example("k401_rate", 0.05, "%", why="5% to a traditional 401(k): an example rate, said on screen")
# chapter 1, Fig. 1: federal taxes only
F.calc("tax_yr", "10% × b10 + 12% × (gross × weeks − std − b10)")
assert F.eval("gross × weeks − std") < F["b12_top"]
F.calc("fed1", "tax_yr ÷ weeks"); F.calc("ss1", "ss_rate × gross"); F.calc("med1", "med_rate × gross")
F.calc("net1", "gross − fed1 − ss1 − med1"); F.calc("gap1", "gross − net1")
for k, v in (("ss1", 76), ("med1", 18), ("fed1", 105), ("net1", 1033), ("gap1", 199)): F.say(k, 0, v)
# chapters 3-8: the whole paycheck
F.calc("k401", "k401_rate × gross"); F.calc("fica_wages", "gross − health"); F.calc("fedw", "gross − health − k401")
F.calc("ss", "ss_rate × fica_wages"); F.calc("med", "med_rate × fica_wages")
F.calc("tax0", "10% × b10 + 12% × (fedw × weeks − std − b10)"); F.calc("fed", "tax0 ÷ weeks")
F.calc("taken0", "fed × weeks"); F.calc("diff0", "tax0 − taken0")
F.calc("net", "gross − k401 − health − ss − med − fed − state")
for k, v in (("net", 947), ("k401", 62), ("health", 39), ("ss", 74), ("med", 17), ("fed", 92)): F.say(k, 0, v)
F.say("avg_refund", -2, 3400)
F.done()
