"""Compare hospitals fairly: the raw rate first, then like with like."""
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats as sps

from stats import MIN_N, add_rate, md_table, pct
from trends import pair_rows

PAIR = ("Escherichia coli", "Ceftriaxone")
FULL = ["hospital_code", "ward", "specimen"]


def _design(d, columns):
    """One 0/1 column for each group except the first, which is the reference."""
    parts = [pd.Series(1.0, index=d.index, name="const")]
    parts += [pd.get_dummies(d[c], prefix=c, drop_first=True, dtype=float) for c in columns]
    return pd.concat(parts, axis=1)


def _fit(d, columns):
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # a fit that did not settle must not pass quietly
        return sm.Logit(d.resistant, _design(d, columns)).fit(disp=0, maxiter=200)


def compare_hospitals(ast: pd.DataFrame, draws=4000, seed=1):
    d = pair_rows(ast, *PAIR)
    t = d.groupby("hospital_code", as_index=False).agg(n_tested=("resistant", "size"), n_resistant=("resistant", "sum"))
    add_rate(t, "n_resistant", "n_tested", "crude")

    m = _fit(d, FULL)
    # Adjusted rate: what each hospital's rate would be if all four had the same
    # mix of wards and specimens (the mix of all the isolates together).
    beta = np.random.default_rng(seed).multivariate_normal(m.params, m.cov_params(), size=draws)
    base = _design(d, FULL)
    hospital_columns = [c for c in base if c.startswith("hospital_code_")]
    for h in t.hospital_code:
        # Everyone keeps their own ward and specimen, but is treated at hospital h.
        x = base.assign(**{c: float(c == f"hospital_code_{h}") for c in hospital_columns}).to_numpy()
        t.loc[t.hospital_code == h, "adjusted"] = (1 / (1 + np.exp(-x @ m.params.values))).mean()
        sims = (1 / (1 + np.exp(-x @ beta.T))).mean(axis=0)
        t.loc[t.hospital_code == h, ["adjusted_low", "adjusted_high"]] = np.quantile(sims, [0.025, 0.975])
    t["crude_rank"] = t.crude.rank(ascending=False).astype(int)
    t["adjusted_rank"] = t.adjusted.rank(ascending=False).astype(int)

    def differ(full, reduced):
        lr = 2 * (full.llf - reduced.llf)
        return float(sps.chi2.sf(lr, full.df_model - reduced.df_model))

    p_crude = differ(_fit(d, ["hospital_code"]), _fit(d, []))
    p_adj = differ(m, _fit(d, ["ward", "specimen"]))

    w = d.groupby(["ward", "hospital_code"], as_index=False).agg(n_tested=("resistant", "size"),
                                                                 n_resistant=("resistant", "sum"))
    add_rate(w, "n_resistant", "n_tested", "pct_resistant")
    w["under_30"] = w.n_tested < MIN_N
    return t, w, p_crude, p_adj


def icu_share(iso: pd.DataFrame) -> pd.DataFrame:
    g = iso.assign(icu=iso.ward.eq("ICU")).groupby("hospital_code", as_index=False).agg(
        n_isolates=("icu", "size"), n_icu=("icu", "sum"))
    return add_rate(g, "n_icu", "n_isolates", "icu_share")


def p_text(p) -> str:
    return "p below 0.01" if p < 0.01 else f"p = {p:.2f}"


def report(t, w, p_crude, p_adj, icu) -> str:
    side = pd.DataFrame({
        "Hospital": t.hospital_code, "Resistant": [f"{r} of {n}" for r, n in zip(t.n_resistant, t.n_tested)],
        "Raw rate": [f"{pct(a)} ({pct(b)} to {pct(c)})" for a, b, c in zip(t.crude, t.crude_low, t.crude_high)],
        "Raw order": t.crude_rank,
        "Adjusted rate": [f"{pct(a)} ({pct(b)} to {pct(c)})" for a, b, c in zip(t.adjusted, t.adjusted_low, t.adjusted_high)],
        "Adjusted order": t.adjusted_rank})
    icu_t = pd.DataFrame({"Hospital": icu.hospital_code, "All isolates": icu.n_isolates, "From an ICU": icu.n_icu,
                          "Share": [f"{pct(a)} ({pct(b)} to {pct(c)})" for a, b, c in
                                    zip(icu.icu_share, icu.icu_share_low, icu.icu_share_high)]})
    ward = w.assign(cell=[f"too few (n={n})" if u else f"{pct(p, 0)} ({pct(lo, 0)} to {pct(hi, 0)}, n={n})" for p, lo, hi, n, u in
                          zip(w.pct_resistant, w.pct_resistant_low, w.pct_resistant_high, w.n_tested, w.under_30)])
    ward = ward.pivot(index="ward", columns="hospital_code", values="cell").fillna("none").reset_index()
    ward = ward.rename(columns={"ward": "Ward"})
    gap, gap_adj = t.crude.max() - t.crude.min(), t.adjusted.max() - t.adjusted.min()
    moved = (t.crude_rank != t.adjusted_rank).any()
    none = [h for h, n in zip(icu.hospital_code, icu.n_icu) if n == 0]
    return f"""## Comparing hospitals fairly

E. coli against ceftriaxone, all years. Adjusted means: what the rate would be if every hospital had the same mix of wards and specimens.

{md_table(side)}
**Reading it.** The gap between the highest and lowest hospital is {gap * 100:.1f} percentage points raw and {gap_adj * 100:.1f} adjusted, so {"part of" if gap_adj < gap else "none of"} the raw gap comes from who each hospital treats. {"The order changes after adjusting." if moved else "The order stays the same."} A test of whether the hospitals differ at all gives {p_text(p_crude)} raw and {p_text(p_adj)} adjusted. {"A gap this large is hard to explain by chance, even after adjusting." if p_adj < 0.05 else "After adjusting, chance is enough to explain what is left."} That still does not make one hospital better or worse: how sick the patients were is not recorded, and only ward and specimen could be adjusted for. Do not publish these figures as a ranking.

**Why a raw comparison can mislead.** Intensive care patients carry more resistant bacteria, and hospitals treat different numbers of them.

{md_table(icu_t)}
The task for this analysis said only one hospital has an ICU. The data shows ICU isolates at every hospital except {" and ".join(none) or "none"}, so that was not assumed.

**Hospital against hospital, inside each ward.**

{md_table(ward)}
**What was left out of the adjustment, and why.** ESBL result, multidrug flag and the first antibiotic given are not used. They come after the bacterium is already resistant, so adjusting for them would hide the very thing being compared. Ward and specimen describe who was sampled.

**Who is missing.** The data only holds patients who were sick enough, and able to pay, for a culture. People treated without a test, or never seen, are absent. Those tested have often failed a first treatment, so resistance here probably looks higher than in the whole community.
"""
