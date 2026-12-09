"""Phase 3a test: the paycheck figures and sources as data (tests/facts/paycheck) give exactly what paycheck's code and the published
description have: the values of chapters 1 and 8, five chips of chapter 1, the cold open's chip, the 8 receipt lines of chapter 8 and the
Sources block of the description v1. usage: walt py tests.facts.test_paycheck"""
import json, os
from waltkit import paths
from waltkit.facts import MINUS
from waltkit.facts.report import load, description, numbers, due as due_list
F = load(os.path.join(os.path.dirname(os.path.realpath(__file__)), "paycheck")); ok = 0
def same(what, a, b):
    global ok; assert a == b, f"{what}:\n  facts: {a!r}\n  paycheck: {b!r}"; ok += 1
import episodes.paycheck.ch1.scenes as ch1, episodes.paycheck.co.scenes as co, episodes.paycheck.ch8.scenes as ch8, episodes.paycheck.ch8.calc8 as c8
for k, v in (("fed1", ch1.FED), ("ss1", ch1.SS), ("med1", ch1.MED), ("net1", ch1.NET), ("gap1", ch1.GAP), ("k401", c8.K401), ("ss", c8.SS), ("med", c8.MED),
             ("fedw", c8.FEDW), ("fed", c8.FED), ("tax0", c8.TAX0), ("taken0", c8.TAKEN0), ("diff0", c8.DIFF0), ("net", c8.NET), ("avg_refund", c8.AVG_REFUND)):
    same(f"value {k}", F[k], v)
same("tax_yr", F["tax_yr"], round(ch1.TAX_YR, 2))
chips = [c[2] for c in ch1.CHIPS]
same("ch1 chip 1", F.cite("gross", "median weekly pay, full-time, Q3 2026"), chips[0])
same("ch1 chip 3", F.exact("ss1", src="ssa-cbb"), chips[2])
same("ch1 chip 4", F.exact("med1", src="irs-tc751"), chips[3])
same("ch1 chip 5", F.exact("fed1", src="irs-ir-2026-133"), chips[4])
same("ch1 chip 6", F.exact("net1", "gross:.2 − gap1"), chips[5])
same("co chip 1", F.exact("gap1", "gross:.2 − net1", tail=" a week"), co.CHIPS[0][2])
items = [F.item("GROSS PAY, 1 WEEK", "gross", sign=""), F.item("401(K), 5% · EXAMPLE RATE", "k401", src="irs-tc424", note="income tax waits"),
         F.item("HEALTH INSURANCE", "health"), F.item(f"SOCIAL SECURITY {F.text('ss_rate')}", "ss", src="ssa-cbb"),
         F.item(f"MEDICARE {F.text('med_rate')}", "med", src="irs-tc751"), F.item("FEDERAL INCOME TAX", "fed", src="irs-ir-2026-133", note="Pub. 15-T method · 2027"),
         F.item("STATE INCOME TAX, TEXAS", "state", sign=""), F.item("APRIL: STILL OWED", "diff0", sign="", src="irs-ir-2026-133", note=F.show("tax0 − taken0") + " taken")]
for i, (a, b) in enumerate(zip(items, ch8.ITEMS)): same(f"receipt line {i + 1}", a, b)
same("receipt lines", len(items), len(ch8.ITEMS))
DESC = """Sources (each opened Dec 3–6, 2026)
• Median weekly earnings, full-time, Q3 2026: BLS, Usual Weekly Earnings (USDL-26-1604) · https://www.bls.gov/news.release/wkyeng.htm
• Social Security 6.2% and the $192,300 wage base for 2027: SSA · https://www.ssa.gov/oact/cola/cbb.html
• Medicare 1.45% and FICA: IRS Topic 751 · https://www.irs.gov/taxtopics/tc751
• 2027 standard deduction and tax brackets: IRS, IR-2026-133 (Nov 5, 2026) · https://www.irs.gov/newsroom/irs-releases-tax-inflation-adjustments-for-tax-year-2027-taxpayers-continue-to-benefit-from-the-working-families-tax-cuts
• How payroll figures withholding: IRS Pub. 15-T and Form W-4 (2027 drafts); IRS, Tax withholding · https://www.irs.gov/individuals/employees/tax-withholding
• 401(k) and pre-tax pay: IRS Topic 424 · https://www.irs.gov/taxtopics/tc424 · Health coverage through a cafeteria plan: IRS Pub. 15-B
• Employee share of health premiums: BLS, Medical care premiums in the United States (Sep 2026) · https://www.bls.gov/ebs/factsheets/medical-care-premiums-in-the-united-states.htm
• State income tax: Tax Foundation, State Individual Income Tax Rates and Brackets, 2026; withholding tables from the Illinois DOR, California EDD and New York Tax Department (NYC)
• Texas: Texas Comptroller (sales tax share); Texas Constitution, art. XVI §28
• Wage garnishment limits: U.S. Department of Labor, WHD Fact Sheet 30
• Roth 401(k): IRS, Retirement plans FAQs on designated Roth accounts
• Direct deposit, 92.7%: PayrollOrg, Getting Paid In America 2025 (via Nacha)
• Form W-2: IRS, About Form W-2
• Refunds, amounts owed, new W-4: IRS Topics 301, 306 and 753
• Average refund, about $3,400 last filing season: IRS, Filing season statistics for week ending Oct. 16, 2026 · https://www.irs.gov/node/167596"""
same("description Sources block (v1, as published in the notes)", description(F), DESC)
due = due_list(F, "2027-01-30")
same("due list: sources with a date of the next look (fix 4; irs-tc751 is never)", [(r["source"], r["state"]) for r in due], [("bls-wkyeng", "expired"), ("irs-pub15t", "expired"),
     ("state-tax", "due soon"), ("irs-season", "due soon"), ("ssa-cbb", "ok"), ("irs-ir-2026-133", "ok"), ("bls-premiums", "ok")])
same("due list: BLS Q4 changes the chain", set(due[0]["changes"]) >= {"ss1", "fed1", "net1", "k401", "fed", "net", "diff0"}, True)
miss = {p: [(c["id"], numbers(F, c.get("show", c["text"]))) for c in json.load(open(os.path.join(paths.EPISODES, "paycheck", p, "script.json")))["cues"]] for p in ("co", "ch1")}
miss = {p: [(i, m) for i, m in v if m] for p, v in miss.items()}
print(f"{ok} checks the same")
print("numbers on screen (show text) that the test figures do not explain:", json.dumps(miss, ensure_ascii=False))
