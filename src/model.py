"""A first, simple model: how likely is this infection to resist ceftriaxone?

It learns from 2020 to 2024 and is judged on 2025 to 2026. It uses only what a
doctor knows before the laboratory result.
"""
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from stats import BANNER, add_rate, md_table, pct, rate_text, wilson

FEATURES = ["ward", "specimen", "age_years", "sex", "prior_antibiotic_use", "hospital_code"]
FORBIDDEN = {
    "empiric_active": "says whether the first drug worked, which is read from the test result itself",
    "esbl_screen": "a laboratory finding made after the bacterium is grown, and it nearly decides ceftriaxone resistance",
    "carbapenemase_screen": "a laboratory finding from the same work-up, not known at the bedside",
    "mdr_flag": "worked out from the full panel, which includes the ceftriaxone result",
    "n_classes_nonsusceptible": "counted from the full panel, which includes the ceftriaxone result",
    "outcome": "known only after treatment, sometimes weeks later",
    "length_of_stay_days": "known only when the patient leaves",
}


def dataset(iso: pd.DataFrame, ast: pd.DataFrame) -> pd.DataFrame:
    cef = ast[(ast.organism_group == "Enterobacterales") & (ast.antibiotic == "Ceftriaxone")][["isolate_id", "result"]]
    d = iso.merge(cef, on="isolate_id", validate="one_to_one")
    d["target"] = d.result.eq("R").astype(int)
    return d


def fit(d: pd.DataFrame) -> dict:
    train = d.year <= 2024
    age = d.age_years.fillna(d.loc[train, "age_years"].median())  # learned from the training years only
    X = pd.get_dummies(d[FEATURES].assign(age_years=age.astype(float)), drop_first=True).astype(float)
    y = d.target
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X[train], y[train])
    risk = pd.Series(model.predict_proba(X[~train])[:, 1], index=X.index[~train])
    truth = y[~train]
    right = int((risk.ge(0.5).astype(int) == truth).sum())
    always = int(truth.sum())
    bands = pd.cut(risk, [0, 0.4, 0.7, 1], labels=["under 40%", "40 to 70%", "over 70%"], include_lowest=True)
    cal = pd.DataFrame({"band": bands, "risk": risk, "actual": truth}).groupby("band", observed=False).agg(
        predicted=("risk", "mean"), n_resistant=("actual", "sum"), n=("actual", "size")).reset_index()
    # Per unit, not per standard deviation: undo the scaling so the numbers can be explained.
    coef = pd.Series(model[-1].coef_[0] / model[0].scale_, index=X.columns)
    coef = coef.sort_values(key=abs, ascending=False)
    return dict(model=model, X=X, y=y, train=train, risk=risk, truth=truth, n_train=int(train.sum()), n_test=len(truth),
                right=right, always=always, lazy=max(always, len(truth) - always), auc=roc_auc_score(truth, risk),
                brier=brier_score_loss(truth, risk),
                brier_flat=brier_score_loss(truth, [y[train].mean()] * len(truth)), calibration=cal, coef=coef,
                train_rate=y[train].mean())


def outcomes(iso: pd.DataFrame, by=()) -> pd.DataFrame:
    """Inpatient deaths when the first antibiotic did, and did not, work."""
    d = iso[(iso.setting == "Inpatient") & iso.empiric_active.isin(["Yes", "No"])]
    g = d.assign(died=d.outcome.eq("Died")).groupby(list(by) + ["empiric_active"], as_index=False).agg(
        n=("died", "size"), n_died=("died", "sum"))
    return add_rate(g, "n_died", "n", "death_rate")


def _ward_table(w: pd.DataFrame) -> tuple:
    rows, gaps = [], []
    for ward, g in w.groupby("ward"):
        no, yes = g[g.empiric_active == "No"].iloc[0], g[g.empiric_active == "Yes"].iloc[0]
        gaps.append((ward, (no.death_rate - yes.death_rate) * 100))
        cell = lambda r: f"{pct(r.death_rate)} ({pct(r.death_rate_low)} to {pct(r.death_rate_high)}, {r.n_died} of {r.n})"
        rows.append({"Ward": ward, "First drug did not work": cell(no), "First drug worked": cell(yes),
                     "Gap, points": f"{gaps[-1][1]:+.1f}"})
    return md_table(pd.DataFrame(rows)), gaps


NAMES = {"ward": "ward", "specimen": "specimen", "sex": "sex", "prior_antibiotic_use": "antibiotics in the last two weeks",
         "hospital_code": "hospital"}
BASE = {"ward": "ICU", "specimen": "Blood", "sex": "F", "prior_antibiotic_use": "No", "hospital_code": "HOSP-A"}


def _plain(name: str, value: float) -> str:
    way = "raises" if value > 0 else "lowers"
    for k in BASE:
        if name.startswith(k + "_"):
            return f"{NAMES[k]} = {name[len(k) + 1:]} {way} the predicted risk, compared with {NAMES[k]} = {BASE[k]}"
    return f"each extra year of age {way} the predicted risk"


def model_card(m: dict, overall: pd.DataFrame, by_ward: pd.DataFrame) -> str:
    cal = m["calibration"]
    cal_rows = []
    for r in cal.itertuples():
        if r.n == 0:
            cal_rows.append({"Predicted risk": r.band, "Isolates": 0, "Average predicted": "none", "Really resistant": "none"})
        else:
            cal_rows.append({"Predicted risk": r.band, "Isolates": r.n, "Average predicted": pct(r.predicted),
                             "Really resistant": rate_text(int(r.n_resistant), int(r.n))})
    ward_md, gaps = _ward_table(by_ward)
    no, yes = (overall[overall.empiric_active == k].iloc[0] for k in ("No", "Yes"))
    diff = m["right"] - m["lazy"]
    verdict = (f"The model beats the lazy guess by {diff} isolates out of {m['n_test']:,}." if diff > 0 else
               f"The model does not beat the lazy guess (it got {abs(diff)} fewer right). That is a real result: with these six facts, it adds nothing to a yes or no decision.")
    lo, hi = wilson(m["right"], m["n_test"])
    llo, lhi = wilson(m["lazy"], m["n_test"])
    overlap = "The two intervals overlap, so this difference could be chance. " if diff > 0 and lhi >= lo else ""
    auc_word = ("barely better than a coin toss" if m["auc"] < 0.6 else "weak" if m["auc"] < 0.7 else "moderate")
    cal_ok = all(abs(r.predicted - r.n_resistant / r.n) < 0.05 for r in cal.itertuples() if r.n)
    top = m["coef"].drop("age_years").head(3)
    coef = pd.DataFrame({"Feature": m["coef"].index, "Coefficient (log odds)": m["coef"].map("{:+.3f}".format)})
    return f"""# Model card: ceftriaxone resistance risk

> **{BANNER}** We wrote the rules that generated this data. A model that finds those rules has learned nothing about Kaduna.

## What it is for

Practice. It shows the team how to build, test and explain a small model. The question: for an Enterobacterales infection, how likely is it to resist ceftriaxone, using only what a doctor knows before the laboratory result?

## Never use it for

- Choosing or refusing treatment for any patient.
- Any claim about a real hospital, ward or patient group.
- Any organism outside Enterobacterales or any drug except ceftriaxone.

## Data used

{m['n_train'] + m['n_test']:,} synthetic isolates tested against ceftriaxone. Trained on {m['n_train']:,} from 2020 to 2024 and judged on {m['n_test']:,} from 2025 to August 2026, because in real life a model has to predict the future. Facts used: {', '.join(f'`{f}`' for f in FEATURES)}. Missing ages were filled with the middle age of the training years.

These columns were not used, because each one peeks at the answer:

{chr(10).join(f"- `{k}`: {v}." for k, v in FORBIDDEN.items())}

## How well it did

| On the {m['n_test']:,} later isolates | Right |
|---|---|
| Model | {rate_text(m['right'], m['n_test'])} |
| Lazy guess, always the more common answer | {rate_text(m['lazy'], m['n_test'])} |

{verdict} {overlap}The AUC is {m['auc']:.2f}, where 0.5 is a coin toss and 1.0 is perfect, so its ability to sort high risk from low risk is {auc_word}. The Brier score, where lower is better, is {m['brier']:.3f} against {m['brier_flat']:.3f} for giving everyone the same average risk.

**Can its percentages be trusted?** {"In each band, the predicted and actual shares are within 5 points." if cal_ok else "Not fully. In at least one band the predicted and actual shares differ by 5 points or more."}

{md_table(pd.DataFrame(cal_rows))}
**What moves the prediction most**

{chr(10).join(f"- {_plain(k, v)}." for k, v in top.items())}

<details><summary>All coefficients</summary>

{md_table(coef)}
Each is the change in log odds for that group against the reference group: ICU, blood, female, no recent antibiotics, HOSP-A. Age is per year.

</details>

## Where it fails

- It does not know the organism, so it treats very different bacteria alike.
- It has never seen a new hospital, ward or drug, and it will not notice if resistance shifts.
- A missing age is treated as an average age.
- Fewer than 30 isolates in a group means the figure for that group is not reliable.

## Warning: trained on synthetic data

The patients are invented. Nothing here is evidence about Kaduna, and the model must be rebuilt and checked by clinicians before it touches real data.

## Did a wrong first antibiotic go with more deaths?

Among inpatients whose first antibiotic was tested:

- It did not work: {rate_text(int(no.n_died), int(no.n))} died.
- It worked: {rate_text(int(yes.n_died), int(yes.n))} died.

The same comparison inside each ward:

{ward_md}
Overall the gap is {(no.death_rate - yes.death_rate) * 100:.1f} points. Inside the wards it runs from {min(g for _, g in gaps):+.1f} to {max(g for _, g in gaps):+.1f}. It is above 2 points in {sum(g > 2 for _, g in gaps)} of {len(gaps)} wards, so the mix of wards does not explain all of it.

**These two things go together. This does not show that one causes the other.** Sicker patients are more likely to carry resistant bacteria, more likely to get a first drug that fails, and more likely to die whatever the drug. Comparing inside wards removes only part of that.
"""
