"""Is resistance changing, or is it only noise?

Six organism and antibiotic pairs were chosen before looking (sheet 9). Each gets
one test, all six are reported, and the p-values are corrected with Holm's method.
"""
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import proportion_confint

from stats import add_rate, md_table, note, pct, wilson

PAIRS = [
    ("Escherichia coli", "Ceftriaxone"),
    ("Klebsiella pneumoniae", "Meropenem"),
    ("Staphylococcus aureus", "Cefoxitin (MRSA screen)"),
    ("Salmonella Typhi", "Ciprofloxacin"),
    ("Acinetobacter baumannii", "Imipenem"),
    ("Escherichia coli", "Ciprofloxacin"),
]


def pair_rows(ast, organism, antibiotic):
    d = ast[(ast.organism_clean == organism) & (ast.antibiotic == antibiotic)].copy()
    d["resistant"] = d.result.eq("R").astype(int)
    d["year_c"] = d.year - 2020
    return d


def yearly(ab_all: pd.DataFrame) -> pd.DataFrame:
    """The priority pairs by year, with intervals and a warning in words."""
    pairs = pd.DataFrame(PAIRS, columns=["organism_clean", "antibiotic"])
    t = pairs.merge(ab_all, on=["organism_clean", "antibiotic"], how="left", validate="one_to_many")
    t["note"] = [note(n, lo, hi) for n, lo, hi in zip(t.n_tested, t.pct_resistant_low, t.pct_resistant_high)]
    t.loc[t.year == 2026, "note"] = (t["note"] + "; January to August only").str.lstrip("; ")
    return t


def trend_tests(ast: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for organism, antibiotic in PAIRS:
        d = pair_rows(ast, organism, antibiotic)
        with warnings.catch_warnings():
            warnings.simplefilter("error")  # a fit that did not settle must not pass quietly
            m = smf.logit("resistant ~ year_c", data=d).fit(disp=0)
        low, high = np.exp(m.conf_int().loc["year_c"])
        rows.append(dict(organism=organism, antibiotic=antibiotic, n_tested=len(d), n_resistant=int(d.resistant.sum()),
                         odds_ratio=float(np.exp(m.params["year_c"])), or_low=low, or_high=high,
                         p_before=float(m.pvalues["year_c"])))
    t = pd.DataFrame(rows)
    t["significant"], t["p_after"], _, _ = multipletests(t.p_before, alpha=0.05, method="holm")
    t["sentence"] = [sentence(r) for r in t.itertuples()]
    return t


def sentence(r) -> str:
    change = r.odds_ratio - 1
    way = "rose" if change > 0 else "fell"
    ends = [f"{(x - 1) * 100:+.0f}%" for x in (r.or_low, r.or_high)]
    text = (f"Each year, the odds of {r.antibiotic.split(' (')[0].lower()} resistance in {r.organism} {way} by about "
            f"{abs(change):.0%} (95% CI {ends[0]} to {ends[1]})")
    if r.significant:
        return text + ", and this holds after correcting for six tests."
    if r.p_before < 0.05:
        return text + ", but this does not hold after correcting for six tests."
    return text + ", which is not clearly different from no change."


def wilson_against_normal(ab: pd.DataFrame) -> str:
    """The two methods on the smallest cell where they can be compared."""
    small = ab[ab.n_tested == ab.n_tested.min()].sort_values(["organism_clean", "antibiotic", "year"]).iloc[0]
    k, n = int(small.n_resistant), int(small.n_tested)
    lo, hi = wilson(k, n)
    nlo, nhi = proportion_confint(k, n, method="normal")
    zlo, zhi = wilson(0, n)
    return (f"Smallest cell in the yearly antibiogram: {small.organism_clean} and {small.antibiotic}, {small.year}, "
            f"{k} resistant of {n}. Wilson gives {pct(lo)} to {pct(hi)}. The older normal method gives {pct(nlo)} to "
            f"{pct(nhi)}. The older method breaks down with small counts: for 0 of {n} it gives 0% to 0%, as if we were "
            f"certain, where Wilson gives {pct(zlo)} to {pct(zhi)}.")


def report(years: pd.DataFrame, tests: pd.DataFrame, ab_all: pd.DataFrame) -> str:
    y = pd.DataFrame({
        "Pair": years.organism_clean + " + " + years.antibiotic, "Year": years.year,
        "Resistant": [f"{r} of {n}" for r, n in zip(years.n_resistant, years.n_tested)],
        "Percent": years.pct_resistant.map(pct),
        "95% interval": [f"{pct(a)} to {pct(b)}" for a, b in zip(years.pct_resistant_low, years.pct_resistant_high)],
        "Note": years.note})
    t = pd.DataFrame({
        "Pair": tests.organism + " + " + tests.antibiotic, "Tests": tests.n_tested,
        "Odds ratio per year": [f"{a:.2f} ({b:.2f} to {c:.2f})" for a, b, c in
                                zip(tests.odds_ratio, tests.or_low, tests.or_high)],
        "p before": tests.p_before.map("{:.4f}".format), "p after": tests.p_after.map("{:.4f}".format),
        "Still significant?": tests.significant.map({True: "Yes", False: "No"})})
    k = int(tests.significant.sum())
    return f"""## Is resistance rising?

In this invented data, {k} of the six pairs {"shows" if k == 1 else "show"} a change that holds after correction.

{chr(10).join("- " + s for s in tests.sentence)}

{md_table(t)}
**How it was tested.** One logistic regression per pair, resistant or not against year, using every test from 2020 to August 2026. We ran 6 tests, so at the 5% level we would expect about 0.3 to look significant by chance. Holm's correction allows for that. Comparing all six pairs in all seven years one by one would be 42 tests, with about two false alarms, so we did not do that. All six are shown, whatever the result.

**What a p-value of 0.03 means.** If resistance were not really changing, a trend at least this strong would still turn up about 3 times in 100. It does not mean there is a 97% chance that resistance is rising, and it says nothing about whether the change is large enough to matter.

**Wilson against the older method.** {wilson_against_normal(ab_all)}

### Every year, with its interval

The interval is the range of true values that fit the tests we have. A wide one means we know little.

{md_table(y)}"""
