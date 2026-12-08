"""Chapter 8 figures, computed (asserts). Imported by ch8.py."""
GROSS, K401, HEALTH = 1232.00, 61.60, 39.46                                       # chapters 1 and 3
SS, MED, FED, STATE = 73.94, 17.29, 92.48, 0.00                                   # chapters 4, 5 and 6 (Texas)
STD, B10, B12TOP = 16600.0, 12800.0, 52025.0                                      # IRS IR-2026-133 (2027, single): standard deduction; 10% up to; 12% up to
assert round(0.05 * GROSS, 2) == K401 and round((GROSS - HEALTH) * 0.062, 2) == SS and round((GROSS - HEALTH) * 0.0145, 2) == MED
FEDW = round(GROSS - HEALTH - K401, 2); assert FEDW == 1130.94
def tax_year(wages):
    ti = max(0.0, wages - STD); assert ti <= B12TOP, "the example must stay under the 22% step"
    return round(min(ti, B10) * 0.10 + max(0.0, ti - B10) * 0.12, 2)
def fed_week(pay): return round(tax_year(pay * 52) / 52, 2)                       # chapter 5's method: 52 copies of this paycheck
assert fed_week(FEDW) == FED
NET = round(GROSS - K401 - HEALTH - SS - MED - FED - STATE, 2); assert NET == 947.23
# --- April, the base case: the real year looked exactly like the guess
W2_1 = round(FEDW * 52, 2); TAX0 = tax_year(W2_1); TAKEN0 = round(FED * 52, 2); DIFF0 = round(TAX0 - TAKEN0, 2)
assert (W2_1, TAX0, TAKEN0, DIFF0) == (58808.88, 4809.07, 4808.96, 0.11), (W2_1, TAX0, TAKEN0, DIFF0)
# --- one month without pay: 48 paychecks, each taxed as 1/52 of the pretend year
WK1 = 48; W_1 = round(FEDW * WK1, 2); TAX1 = tax_year(W_1); TAKEN1 = round(FED * WK1, 2); BACK = round(TAKEN1 - TAX1, 2)
assert (W_1, TAX1, TAKEN1, BACK) == (54285.12, 4266.21, 4439.04, 172.83), (W_1, TAX1, TAKEN1, BACK)
# --- a weekend job on top of the full year: its payroll annualises its own pay, alone (IRS W-4 FAQ: only one standard deduction per return)
JOB2W = 150.00; JOB2 = JOB2W * 52; TAKEN_J2 = round(tax_year(JOB2), 2); W_2 = round(W2_1 + JOB2, 2); TAX2 = tax_year(W_2); TAKEN2 = round(TAKEN0 + TAKEN_J2, 2); OWED = round(TAX2 - TAKEN2, 2)
assert (JOB2, TAKEN_J2, W_2, TAX2, TAKEN2, OWED) == (7800.0, 0.0, 66608.88, 5745.07, 4808.96, 936.11), (JOB2, TAKEN_J2, W_2, TAX2, TAKEN2, OWED)
assert JOB2 < STD and abs(OWED - (0.12 * JOB2 + DIFF0)) < 0.005 and OWED < 1000                          # under IRS Topic 306's $1,000 line
EXTRA = round(OWED / 52, 2); FED_NEW = round(FED + EXTRA, 2); assert (EXTRA, FED_NEW) == (18.0, 110.48)   # W-4 Step 4(c): what would close the gap
# --- the plate, final numbers
PRE = round(K401 + HEALTH, 2); TAXES = round(SS + MED + FED + STATE, 2); GAP = round(GROSS - NET, 2)
assert (PRE, TAXES, GAP) == (101.06, 183.71, 284.77) and abs(PRE + TAXES - GAP) < 0.005
NET_SIMPLE = 1033.15; assert round(NET_SIMPLE - NET, 2) == 85.92                                         # chapter 1's Fig. 1 (federal taxes only)
Y_GAP, Y_TAX, Y_PRE, Y_NET, Y_GROSS = [round(v * 52, 2) for v in (GAP, TAXES, PRE, NET, GROSS)]
assert (Y_GAP, Y_TAX, Y_PRE, Y_NET, Y_GROSS) == (14808.04, 9552.92, 5255.12, 49255.96, 64064.0)
AVG_REFUND = 3366                                                                 # IRS filing season statistics, cumulative through 16 Oct 2026
# --- round figures for the voice and the screen: each is the rounding of the exact value
assert round(TAX0, -2) == 4800 and round(TAKEN0, -2) == 4800 and round(TAX0, -1) == 4810 and round(TAKEN0, -1) == 4810 and round(DIFF0) == 0
assert round(TAX1, -1) == 4270 and round(TAKEN1, -1) == 4440 and round(BACK, -1) == 170 and round(TAKEN1, -1) - round(TAX1, -1) == 170
assert round(TAX2, -1) == 5750 and round(OWED, -1) == 940 and round(TAX2, -1) - round(TAKEN2, -1) == 940
assert round(JOB2, -2) == 7800 and round(STD, -3) == 17000 and round(B10, -3) == 13000 and round(W2_1, -4) == 60000 and round(W_1, -3) == 54000 and round(Y_GROSS, -3) == 64000
assert (round(NET), round(K401), round(HEALTH), round(SS), round(MED), round(FED)) == (947, 62, 39, 74, 17, 92)
assert (round(GAP), round(PRE), round(TAXES), round(NET_SIMPLE)) == (285, 101, 184, 1033) and round(PRE) + round(TAXES) == round(GAP)
assert round(AVG_REFUND, -2) == 3400 and round(FED_NEW, -1) == 110 and round(EXTRA) == 18
assert round(Y_TAX, -2) == 9600 and round(Y_GAP, -2) == 14800 and round(Y_PRE, -2) == 5300 and round(Y_NET, -3) == 49000
if __name__ == "__main__":
    for k in "W2_1 TAX0 TAKEN0 DIFF0 W_1 TAX1 TAKEN1 BACK JOB2 TAKEN_J2 W_2 TAX2 OWED EXTRA FED_NEW NET PRE TAXES GAP Y_GAP Y_TAX Y_PRE Y_NET".split(): print(k, globals()[k])
    # a real return works in whole dollars and uses the Tax Table (mid-point of a $50 band)
    ti = round(W2_1) - STD; mid = (ti // 50) * 50 + 25; print("tax table:", round(1280 + 0.12 * (mid - B10)), "withheld", round(TAKEN0), "-> owes about", round(1280 + 0.12 * (mid - B10)) - round(TAKEN0))
