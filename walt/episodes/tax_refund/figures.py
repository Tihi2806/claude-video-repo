"""tax_refund: every number of "The Anatomy of a Tax Refund" (Walt #2) and where it comes from (waltkit.facts). Parts read them:
from episodes.tax_refund.figures import F (only F). Opened 9 Dec 2026 (sources.json).
The example is the wallet of episode 1 ($1,232 a week, 5% into a traditional 401(k), health insurance about $39 a week; single, Texas,
standard deduction) in TAX YEAR 2026: the return is filed in the 2027 season. Two things push the year's payments above the year's tax:
  - a Form W-4 with the Step 2(c) box still checked: payroll uses the "Step 2 checkbox" tables of Pub. 15-T (2026), about $70 a week more;
  - a $2,000 bonus withheld at the flat 22% for supplemental wages, in a year where the return taxes it at 12%.
The tax is figured by the rate schedule (10% / 12%), as episode 1 does. A real return uses the Tax Table (the middle of a $50 range) and
whole dollars: tax $5,119, overpaid $3,844; both versions round to the same figures on screen.
Simplifications (they go in a chip where the bonus is shown, chapter 3): no 401(k) from the bonus; Social Security and Medicare on the
bonus are not part of the refund; an employer may use the flat 22% but does not have to."""
from waltkit.facts import Figures, rnd
F = Figures(__file__)
# ------------------------------------------------------------------ what the sources say
F.src("avg_refund", 3366, "irs-season"); F.src("refunds_n", 110802000, "irs-season", "n")
F.src("gross", 1232, "bls-wkyeng"); F.src("health_mo", 170.98, "bls-premiums", why="employee share for single coverage, a month")
F.src("w1g", 8600, "irs-p15t-2026", why="Worksheet 1A line 1g: Step 2 box not checked, not married filing jointly (checked: 0)")
F.src("std_a", 19900, "irs-p15t-2026", why="annual STANDARD schedule, single: the 12% row starts here")
F.src("std_b", 57900, "irs-p15t-2026", why="... and ends here"); F.src("std_c", 1240, "irs-p15t-2026", why="its tentative amount")
F.src("cb_a", 33250, "irs-p15t-2026", why="annual Step 2 CHECKBOX schedule, single: the 22% row starts here")
F.src("cb_b", 60900, "irs-p15t-2026", why="... and ends here"); F.src("cb_c", 2900, "irs-p15t-2026", why="its tentative amount")
F.src("supp_rate", 0.22, "irs-p15-2026", "%", why="supplemental wages (a bonus)")
F.src("eitc_max", 8231, "irs-eitc", why="chapter 4: the largest earned income credit for tax year 2026 (three or more qualifying children)")
F.src("refund_days", 21, "irs-ir-2025-94", "n", why="chapter 5: an electronic refund is issued in less than 21 days (e-filed, direct deposit, no issues with the return)")
F.src("avg_feb6", 2290, "irs-stats-0206", why="chapter 6: the average refund so far in the 2026 season, cumulative to Feb. 6 (refunds held for the EITC / ACTC not yet in it); shown by size only")
F.src("avg_feb20", 3804, "irs-stats-0220", why="chapter 6: the average refund so far, cumulative to Feb. 20, 2026 (after the mid-February hold); shown by size only")
F.src("std_ded", 16100, "irs-ir-2025-103"); F.src("b10", 12400, "irs-ir-2025-103", why="single: 10% up to here")
F.src("b12_top", 50400, "irs-ir-2025-103", why="single: 12% up to here"); F.src("b22_top", 105700, "irs-ir-2025-103", why="single: 22% up to here")
F.src("r10", 0.10, "irs-ir-2025-103", "%", why="the first step"); F.src("r12", 0.12, "irs-ir-2025-103", "%", why="the second step"); F.src("r22", 0.22, "irs-ir-2025-103", "%", why="the third step")
F.src("r24", 0.24, "irs-ir-2025-103", "%", why="the fourth step: chapter 2 (v2) draws every step as tall as its rate")
F.const("weeks", 52, why="2026 has 52 Fridays (2 Jan - 25 Dec)"); F.const("months", 12)
F.example("k401_rate", 0.05, "%", why="5% into a traditional 401(k): the example rate of episode 1")
F.example("bonus", 2000, why="a December bonus: an example amount")
# ------------------------------------------------------------------ the year at payroll (Pub. 15-T 2026, Worksheet 1A, weekly pay on the annual tables)
F.calc("k401", "k401_rate × gross"); F.calc("health", "health_mo × months ÷ weeks"); F.calc("box1", "(gross − k401 − health) × weeks")
assert F["std_a"] <= F.eval("box1 − w1g") < F["std_b"] and F["cb_a"] <= F["box1"] < F["cb_b"]
F.calc("wh_std_yr", "std_c + 12% × (box1 − w1g − std_a)"); F.calc("wh_std", "wh_std_yr ÷ weeks")          # the box not checked
F.calc("wh_cb_yr", "cb_c + 22% × (box1 − cb_a)"); F.calc("wh_cb", "wh_cb_yr ÷ weeks")                      # the box checked: line 1g is 0, half-width brackets
# chapter 2: the checked box halves the tax-free part and every step (IRS FAQs on the Form W-4: "cut in half"); in wages a year:
assert F["w1g"] + F["std_a"] - F["b10"] == F["std_ded"] and F["std_a"] + F["w1g"] == F["std_ded"] + F["b10"]   # standard: tax-free = the standard deduction
assert F["cb_a"] * 2 == F["std_ded"] + F["b12_top"] and F["cb_b"] * 2 == F["std_ded"] + F["b22_top"]         # checkbox: the 22% step starts and ends at half
assert F["w1g"] + F["std_b"] == F["std_ded"] + F["b12_top"]                                                    # (the 12% step of the standard table ends where the return's does)
assert F["box1"] + F["bonus"] - F["std_ded"] < F["b12_top"] and F["cb_a"] <= F["box1"]                          # the return never reaches 22%; the checked box does
F.calc("extra_wk", "wh_cb − wh_std"); F.calc("extra_yr", "extra_wk × weeks")
F.calc("paid_wages", "wh_cb × weeks"); F.calc("bonus_wh", "supp_rate × bonus"); F.calc("paid_in", "paid_wages + bonus_wh")   # W-2 box 2 -> Form 1040 line 25a, 33
# ------------------------------------------------------------------ the return (Form 1040, 2026)
F.calc("taxable", "box1 + bonus − std_ded"); assert F["b10"] < F["taxable"] <= F["b12_top"]
F.calc("tax", "10% × b10 + 12% × (taxable − b10)")                                                          # line 24c (no other taxes, no credits)
F.calc("refund", "paid_in − tax")                                                                          # line 34: "the amount you overpaid"
F.calc("tax_nobonus", "10% × b10 + 12% × (box1 − std_ded − b10)"); F.calc("bonus_tax", "tax − tax_nobonus"); F.calc("bonus_over", "bonus_wh − bonus_tax")
assert (F["k401"], F["health"], F["box1"]) == (61.60, 39.46, 58808.88)
assert (F["wh_std_yr"], F["wh_std"], F["wh_cb_yr"], F["wh_cb"]) == (4877.07, 93.79, 8522.95, 163.90)
assert (F["extra_wk"], F["extra_yr"], F["paid_wages"], F["bonus_wh"], F["paid_in"]) == (70.11, 3645.72, 8522.80, 440.00, 8962.80)
assert (F["taxable"], F["tax"], F["refund"], F["bonus_tax"], F["bonus_over"]) == (44708.88, 5117.07, 3845.73, 240.00, 200.00)
assert F["tax_nobonus"] == F["wh_std_yr"]            # with the box not checked and no bonus, payroll lands exactly on the year's tax: nothing comes back
F.same("refund", "extra_yr + bonus_over", tol=0.011)  # the refund is the checkbox plus the bonus (a cent of weekly rounding)
assert 110e6 < F["refunds_n"] < 111e6                # "more than a hundred and ten million"
# ------------------------------------------------------------------ the round figures the voice and the screen use
def say50(name, value):
    """a yearly amount of the example rounded to the nearest $50, so that what is subtracted and added on screen still adds up"""
    v = int(rnd(F[name] / 50, 0) * 50); assert v == value, f"{name}: {F[name]} rounds to {v} at $50, not {value}"; F.fig[name].said.append((50, v)); return v
F.say("avg_refund", -2, 3400)
say50("refund", 3850); say50("paid_in", 8950); say50("tax", 5100); assert 8950 - 5100 == 3850
say50("extra_yr", 3650); F.say("bonus_over", 0, 200); assert 3650 + 200 == 3850
F.calc("wh_std_52", "wh_std × weeks"); F.same("wh_std_52", "tax_nobonus", tol=0.011)                     # $93.79 a week, 52 times: the tax on the paychecks (a cent)
F.say("wh_cb", 0, 164); F.say("wh_std", 0, 94); F.say("extra_wk", 0, 70); assert 164 - 94 == 70
F.say("eitc_max", -3, 8000)                              # chapter 4: "about eight thousand dollars"
assert 1.65 < F["avg_feb20"] / F["avg_feb6"] < 1.67    # chapter 6: the two averages are drawn as bricks in scale (heights 300 and 180.6 px)
assert F["r10"] < F["r12"] < F["r22"] < F["r24"]         # chapter 2: each step taxed more than the last
# ------------------------------------------------------------------ chapter 7: the clock (opened 13 Dec 2026)
import datetime as _dt
FIRST_FRI, EFILE = _dt.date(2026, 1, 2), _dt.date(2027, 1, 29)          # the first Friday of 2026; the return e-filed at the end of January (chapter 5)
F.src("int_days", 45, "irs-interest", "n", why="chapter 7: a refund issued within 45 days of the due date (or of a late return's filing) gets no interest (26 U.S.C. 6611(e))")
F.src("claim_years", 3, "irs-claim", "n", why="chapter 7: a refund is claimed with a return, generally within 3 years; after that it becomes the Treasury's (IR-2026-37)")
REFUND_BY = EFILE + _dt.timedelta(days=int(F["refund_days"]))           # issued in less than 21 days (chapter 5): by Feb 19, 2027
F.example("away_days", (REFUND_BY - FIRST_FRI).days, "n", why="chapter 7: Walt's example, from the first Friday of 2026 to a refund issued by Feb 19, 2027")
F.const("days_yr", 365.25, why="months = days x 12 / 365.25")
F.calc("away_mo", "away_days × months ÷ days_yr", "n")
assert FIRST_FRI.weekday() == 4 and FIRST_FRI.day <= 7 and EFILE.weekday() == 4 and EFILE.month == 1 and EFILE.day >= 25
assert F["away_days"] == 413 and 13.5 < F["away_mo"] < 14 and (_dt.date(2027, 3, 2) - REFUND_BY).days == 11   # 14 months after Jan 2, 2026 is Mar 2, 2027: 11 days later
F.say("away_mo", 0, 14)                                   # chapter 7: "almost fourteen months"
F.say("int_days", 0, 45); F.say("claim_years", 0, 3)
# ------------------------------------------------------------------ chapter 8: Friday (every source of the chapter and of the receipt opened 14 Dec 2026)
F.calc("cb_over", "paid_wages − tax_nobonus", why="chapter 8: the checkbox's share of the refund from the year's totals (the weekly $70.11 × 52 is a cent less): the receipt's line")
assert F["cb_over"] == 3645.73 and abs(F["cb_over"] + F["bonus_over"] - F["refund"]) < 0.005 and abs(F["cb_over"] - F["extra_yr"]) < 0.011
say50("cb_over", 3650); assert F.fig["cb_over"].said[0][1] == F.fig["extra_yr"].said[0][1]      # the same round figure on the brick, on the plate and in the voice
# the Fridays of 2027: the same pay, the same Form W-4 still in the drawer (Pub. 15-T 2027, Worksheet 1A and the annual tables; the return: IR-2026-133)
F.src("w1g_27", 8600, "irs-p15t-2027", why="Worksheet 1A line 1g for 2027: Step 2 box not checked, not married filing jointly (checked: 0)")
F.src("std27_a", 20800, "irs-p15t-2027", why="2027 annual STANDARD schedule, single: the 12% row starts here")
F.src("std27_b", 60025, "irs-p15t-2027", why="... and ends here"); F.src("std27_c", 1280, "irs-p15t-2027", why="its tentative amount")
F.src("cb27_a", 34313, "irs-p15t-2027", why="2027 annual Step 2 CHECKBOX schedule, single: the 22% row starts here")
F.src("cb27_b", 62863, "irs-p15t-2027", why="... and ends here"); F.src("cb27_c", 2993.50, "irs-p15t-2027", why="its tentative amount")
F.src("std_ded_27", 16600, "irs-ir-2026-133"); F.src("b10_27", 12800, "irs-ir-2026-133", why="single, 2027: 10% up to here"); F.src("b12_top_27", 52025, "irs-ir-2026-133", why="single, 2027: 12% up to here")
assert F["std27_a"] <= F.eval("box1 − w1g_27") < F["std27_b"] and F["cb27_a"] <= F["box1"] < F["cb27_b"]
assert F["w1g_27"] + F["std27_a"] == F["std_ded_27"] + F["b10_27"] and F["w1g_27"] + F["std27_b"] == F["std_ded_27"] + F["b12_top_27"]   # the 2027 standard table is the 2027 return's steps
assert F["b10_27"] < F["box1"] - F["std_ded_27"] <= F["b12_top_27"]                                       # the same pay stays in the 12% step in 2027
F.calc("wh_std_27_yr", "std27_c + 12% × (box1 − w1g_27 − std27_a)"); F.calc("wh_std_27", "wh_std_27_yr ÷ weeks")      # 2027, the box not checked
F.calc("wh_cb_27_yr", "cb27_c + 22% × (box1 − cb27_a)"); F.calc("wh_cb_27", "wh_cb_27_yr ÷ weeks")                    # 2027, the box still checked
F.calc("extra_27", "wh_cb_27 − wh_std_27", why="chapter 8: what a Friday of 2027 puts above the line; shown by size only")
F.calc("tax_27", "10% × b10_27 + 12% × (box1 − std_ded_27 − b10_27)", why="the 2027 tax on the same pay, no bonus: what the box not checked would withhold")
assert (F["wh_std_27_yr"], F["wh_std_27"], F["wh_cb_27_yr"], F["wh_cb_27"], F["extra_27"]) == (4809.07, 92.48, 8382.59, 161.20, 68.72) and F["tax_27"] == F["wh_std_27_yr"]
FRI_27 = [_dt.date(2027, 1, 1) + _dt.timedelta(days=7 * i) for i in range(53)]                             # 2027 starts and ends on a Friday
assert all(d.weekday() == 4 and d.year == 2027 for d in FRI_27) and REFUND_BY in FRI_27
F.example("fridays_27", sum(1 for d in FRI_27 if d <= REFUND_BY), "n", why="chapter 8: Fridays of 2027 up to the Friday the refund is in by (Feb 19): the example pays every Friday")
assert F["fridays_27"] == 8
F.done()
