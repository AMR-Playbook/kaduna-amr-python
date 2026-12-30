"""The data file behind the web report in kaduna-amr-powerbi.

Counts only, no patient rows. The split by hospital, ward, specimen and year is
fine, so many cells are very small. That is acceptable for invented patients and
must be made coarser before any real data is used.
"""
import numpy as np
import pandas as pd

from antibiogram import first_isolates
from trends import PAIRS

SPLIT = ["year", "hospital_code", "specimen", "ward", "organism_clean", "antibiotic"]


def build(ast, iso, years, tests) -> dict:
    d = ast[ast.isolate_id.isin(first_isolates(iso).isolate_id)]
    lists = {k: sorted(d[k].unique().tolist()) for k in SPLIT}
    cube = d.assign(S=d.result.eq("S"), R=d.result.eq("R")).groupby(SPLIT, as_index=False).agg(
        n=("result", "size"), s=("S", "sum"), r=("R", "sum"))
    # One number per cell for the position, stored as the gap from the cell before.
    pos = np.zeros(len(cube), dtype=int)
    for k in SPLIT:
        pos = pos * len(lists[k]) + cube[k].map({v: i for i, v in enumerate(lists[k])}).to_numpy()
    order = np.argsort(pos)
    gaps = np.diff(pos[order], prepend=0)
    iso_groups = iso.assign(mdr=iso.mdr_flag.eq("Yes"), aged=iso.age_years.notna(), reported=iso.report_date.notna())

    def table(df, cols):
        return {c: df[c].tolist() for c in cols}

    monthly = iso_groups.groupby(["year", "month", "hospital_code"], as_index=False).agg(n=("isolate_id", "size"))
    n_tests = ast.assign(month=ast.collection_date.dt.month).groupby(["year", "month", "hospital_code"]).size()
    monthly["tests"] = [int(n_tests[(a, b, c)]) for a, b, c in zip(monthly.year, monthly.month, monthly.hospital_code)]
    turn = iso_groups.groupby("hospital_code").agg(
        n=("isolate_id", "size"), mean=("turnaround_days", "mean"),
        p90=("turnaround_days", lambda x: x.quantile(0.9)), aged=("aged", "sum"), reported=("reported", "sum")).reset_index()
    turn["mean"] = turn["mean"].round(3)
    mdr = iso_groups.groupby(["hospital_code", "ward"], as_index=False).agg(n=("mdr", "size"), mdr=("mdr", "sum"))
    iso_cube = first_isolates(iso).groupby(["year", "hospital_code", "specimen", "ward", "organism_clean"],
                                           as_index=False).size()
    label = iso.drop_duplicates("hospital_code").set_index("hospital_code").hospital_label
    aware = ast.drop_duplicates("antibiotic").set_index("antibiotic").aware_category
    group = iso.drop_duplicates("organism_clean").set_index("organism_clean").organism_group
    return {
        "synthetic": True, "split": SPLIT, "lists": lists, "gaps": gaps.tolist(),
        "n": cube.n.to_numpy()[order].tolist(), "s": cube.s.to_numpy()[order].tolist(),
        "r": cube.r.to_numpy()[order].tolist(),
        "hospital_label": label.to_dict(), "aware": aware.to_dict(), "organism_group": group.to_dict(),
        "period": [str(iso.collection_date.min().date()), str(iso.collection_date.max().date())],
        "monthly": table(monthly, ["year", "month", "hospital_code", "n", "tests"]),
        "turnaround": table(turn, ["hospital_code", "n", "mean", "p90", "aged", "reported"]),
        "mdr": table(mdr, ["hospital_code", "ward", "n", "mdr"]),
        "isolates": table(iso_cube.rename(columns={"size": "n"}),
                          ["year", "hospital_code", "specimen", "ward", "organism_clean", "n"]),
        "trends": [{"organism": o, "antibiotic": a, "year": g.year.tolist(), "n": g.n_tested.tolist(),
                    "r": g.n_resistant.tolist(), "low": g.pct_resistant_low.round(4).tolist(),
                    "high": g.pct_resistant_high.round(4).tolist(),
                    "sentence": tests[(tests.organism == o) & (tests.antibiotic == a)].sentence.iloc[0]}
                   for o, a in PAIRS for g in [years[(years.organism_clean == o) & (years.antibiotic == a)]]],
    }
