"""Rebuild every Kaduna AMR Watch output with one command.

    python src/run_all.py --year 2024
"""
import argparse
import hashlib
import json
import logging
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

import annual_report
import dashboard_data
import figures
import hospitals
import model
import trends
from antibiogram import antibiogram, compare
from load import ROOT, engine, load_ast, load_isolates, seed_path, source_name
from stats import BANNER, MIN_N, md_table, pct, rate_text

log = logging.getLogger("run_all")


def check(iso, ast, ab_all, ab_specimen):
    """Stop before writing anything if the data or the antibiogram is wrong."""
    problems = []
    if not ast.isolate_id.isin(iso.isolate_id).all():
        problems.append("a test row has no isolate")
    if not set(ast.result) <= {"S", "I", "R"}:
        problems.append("a result is not S, I or R")
    if (iso.turnaround_days < 0).any():
        problems.append("a report is dated before its sample")
    if not (iso.is_synthetic.all() and ast.is_synthetic.all()):
        problems.append("some rows are not marked synthetic, and this report says all of them are")
    db = engine()
    if db is not None:
        view = pd.read_sql("SELECT * FROM v_antibiogram_all_specimens", db)
        differ = len(compare(ab_all, view, ["organism_clean", "antibiotic", "year"]))
        against, rows = "the database view v_antibiogram_all_specimens", len(view)
    else:
        sheet = pd.read_excel(seed_path(), sheet_name="6_ANTIBIOGRAM_LONG")
        whole = sheet[sheet.specimen_scope == "All specimens"]
        part = sheet[sheet.specimen_scope != "All specimens"].rename(columns={"specimen_scope": "specimen"})
        keys = ["organism_clean", "antibiotic", "year"]
        ours = ab_specimen[ab_specimen.specimen.isin(part.specimen.unique())]
        differ = len(compare(ab_all, whole, keys)) + len(compare(ours, part, keys + ["specimen"]))
        against, rows = "sheet 6 of the workbook", len(sheet)
    if differ:
        problems.append(f"{differ} antibiogram rows differ from {against}")
    if problems:
        raise SystemExit("Nothing was written: " + "; ".join(problems))
    log.info("Checks passed. All %s rows agree with %s", f"{rows:,}", against)
    return f"{rows:,} rows agree with {against}"


def summary(year, ab_all, agreed, stamp, parts) -> str:
    y = ab_all[ab_all.year == year]
    top = y[~y.under_30].sort_values(["organism_clean", "antibiotic"])
    grid = top.assign(cell=[f"{pct(p, 0)} ({pct(a, 0)} to {pct(b, 0)}, n={n})" for p, a, b, n in zip(
        top.pct_susceptible, top.pct_susceptible_low, top.pct_susceptible_high, top.n_tested)])
    table = md_table(pd.DataFrame({"Organism": grid.organism_clean, "Antibiotic": grid.antibiotic,
                                   "Susceptible (95% interval, number tested)": grid.cell}))
    ec = y[(y.organism_clean == "Escherichia coli") & (y.antibiotic == "Ceftriaxone")].iloc[0]
    return f"""# Results

> **{BANNER}** Every figure below describes invented patients in four fictional hospitals.

Made by `python src/run_all.py --year {year}`. {stamp} Check: {agreed}.

**Headline check:** in {year}, {rate_text(int(ec.n_resistant), int(ec.n_tested))} of E. coli resisted ceftriaxone.

![E. coli and ceftriaxone by year](escherichia_coli_ceftriaxone.png)

{parts[0]}

{parts[1]}
![Hospitals, raw and adjusted](hospitals.png)

## The risk model

See [model_card.md](model_card.md).

![Predicted against actual risk](calibration.png)

## Antibiogram {year}, all hospitals and specimens

Percent susceptible. {len(top)} organism and antibiotic pairs with at least {MIN_N} isolates. {int(y.under_30.sum())} pairs with fewer are left out.

<details><summary>Show the table</summary>

{table}
</details>
"""


def main(argv=None):
    p = argparse.ArgumentParser(description="Rebuild every Kaduna AMR Watch output. The data is synthetic.")
    p.add_argument("--year", type=int, default=2024, help="year for the antibiogram and the printed report (default 2024)")
    p.add_argument("--out", type=Path, default=ROOT / "reports", help="folder to write to (default reports/)")
    args = p.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", stream=sys.stderr)

    log.info("Loading from %s", source_name())
    iso, ast = load_isolates(), load_ast()
    log.info("Loaded %s isolates and %s tests", f"{len(iso):,}", f"{len(ast):,}")
    if args.year not in set(iso.year):
        p.error(f"no data for {args.year}. Choose from {iso.year.min()} to {iso.year.max()}")

    ab_all = antibiogram(ast, iso)
    ab_specimen = antibiogram(ast, iso, by=["specimen"])
    agreed = check(iso, ast, ab_all, ab_specimen)

    log.info("Trends, hospitals and model")
    years, tests = trends.yearly(ab_all), trends.trend_tests(ast)
    hosp = hospitals.compare_hospitals(ast)
    fitted = model.fit(model.dataset(iso, ast))
    card = model.model_card(fitted, model.outcomes(iso), model.outcomes(iso, by=["ward"]))

    now = datetime.now().astimezone()
    version = "database" if engine() is not None else hashlib.sha256(seed_path().read_bytes()).hexdigest()[:12]
    stamp = f"Run {now:%Y-%m-%d %H:%M %z}, data {source_name()} ({version})."
    out = args.out
    out.mkdir(parents=True, exist_ok=True)

    log.info("Writing to %s", out)
    flags = {"synthetic": True}
    ab_specimen.assign(**flags).to_csv(out / "antibiogram.csv", index=False)
    ab_all.assign(**flags).to_csv(out / "antibiogram_all_specimens.csv", index=False)
    years.assign(**flags).to_csv(out / "trends_ci.csv", index=False)
    tests.assign(**flags).to_csv(out / "trend_tests.csv", index=False)
    annual_report.flat_export(ast, iso, args.year).to_csv(out / f"antibiogram_export_{args.year}.csv", index=False)
    annual_report.write(ast, iso, args.year, out, f"{now:%Y-%m-%d}")
    for (organism, antibiotic), d in years.groupby(["organism_clean", "antibiotic"]):
        figures.trend(d, out / (f"{organism}_{antibiotic.split(' (')[0]}".lower().replace(" ", "_") + ".png"))
    figures.hospitals(hosp[0], out / "hospitals.png")
    figures.calibration(fitted["calibration"], out / "calibration.png")
    (out / "model_card.md").write_text(card + f"\n---\n{stamp}\n", encoding="utf-8")
    parts = [trends.report(years, tests, ab_all), hospitals.report(*hosp, hospitals.icu_share(iso))]
    (out / "README.md").write_text(summary(args.year, ab_all, agreed, stamp, parts), encoding="utf-8")
    (out / "dashboard_data.json").write_text(
        json.dumps(dashboard_data.build(ast, iso, years, tests), separators=(",", ":")), encoding="utf-8")
    (out / "RUN_INFO.txt").write_text(f"{BANNER}\n{stamp}\nyear: {args.year}\ncheck: {agreed}\n", encoding="utf-8")
    log.info("Done")


if __name__ == "__main__":
    main()
