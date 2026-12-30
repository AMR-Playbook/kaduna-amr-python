"""Rules that must hold whatever the data says, and proof that the checks can fail."""
import os

import numpy as np
import pandas as pd
import pytest

import annual_report
import hospitals
import load
import model
import run_all
import trends
from antibiogram import antibiogram, compare, first_isolates
from stats import wilson

KEYS = ["organism_clean", "antibiotic", "year"]


def test_shapes_and_dates(iso, ast):
    assert iso.shape == (9108, 34) and ast.shape == (94454, 15)
    for c in (iso.collection_date, iso.report_date, ast.collection_date):
        assert pd.api.types.is_datetime64_any_dtype(c)


def test_values(iso, ast):
    assert set(ast.result) == {"S", "I", "R"}
    assert (iso.turnaround_days >= 0).all()
    assert (iso.turnaround_days == (iso.report_date - iso.collection_date).dt.days).all()
    assert not ast.duplicated(["isolate_id", "antibiotic"]).any()


def test_copied_columns_match_the_isolate(iso, ast):
    cols = ["ward", "specimen", "hospital_code", "organism_clean", "year"]
    m = ast.merge(iso[["isolate_id"] + cols], on="isolate_id", how="left", validate="many_to_one", suffixes=("", "_iso"))
    assert len(m) == len(ast)
    for c in cols:
        assert (m[c] == m[f"{c}_iso"]).all()


@pytest.mark.parametrize("by", [[], ["specimen"], ["hospital_code", "specimen"]])
def test_percentages(iso, ast, by):
    ab = antibiogram(ast, iso, by=by)
    assert ab.n_tested.sum() == len(ast)
    assert (ab.n_susceptible + ab.n_intermediate + ab.n_resistant == ab.n_tested).all()
    for p in ("pct_susceptible", "pct_resistant"):
        assert ab[p].between(0, 1).all()
        assert (ab[f"{p}_low"] <= ab[p] + 1e-12).all() and (ab[p] <= ab[f"{p}_high"] + 1e-12).all()
    assert (ab.under_30 == (ab.n_tested < 30)).all()


def test_matches_workbook_sheet_6(iso, ast):
    s = pd.read_excel(load.seed_path(), sheet_name="6_ANTIBIOGRAM_LONG")
    assert len(s) == 3634
    assert compare(antibiogram(ast, iso), s[s.specimen_scope == "All specimens"], KEYS).empty


def test_matches_workbook_sheet_9(iso, ast):
    s = pd.read_excel(load.seed_path(), sheet_name="9_PRIORITY_TRENDS")
    ours = trends.yearly(antibiogram(ast, iso))
    assert len(ours) == len(s) == 42
    assert compare(ours, s, KEYS).empty


def test_first_isolate_rule(iso):
    base = iso.head(1)
    rows = pd.concat([base] * 4, ignore_index=True)
    rows["isolate_id"] = ["c", "b", "a", "d"]
    rows["patient_id"] = "TEST"
    rows["collection_date"] = pd.to_datetime(["2024-04-02", "2024-03-01", "2024-03-01", "2025-01-05"])
    rows["year"] = rows.collection_date.dt.year
    assert sorted(first_isolates(rows).isolate_id) == ["a", "d"]
    assert len(first_isolates(iso)) == len(iso)  # each practice patient appears once


def test_wilson():
    low, high = wilson(201, 326)
    assert round(float(low), 3) == 0.563 and round(float(high), 3) == 0.668
    low, high = wilson(0, 3)
    assert low == 0 and 0.5 < high < 0.6


def test_all_six_trends_are_reported(ast):
    t = trends.trend_tests(ast)
    assert len(t) == 6
    assert (t.p_after >= t.p_before).all()
    assert np.allclose(sorted(t.p_before)[0] * 6, t.loc[t.p_before.idxmin(), "p_after"])


def test_hospital_comparison(ast):
    t, wards, p_crude, p_adj = hospitals.compare_hospitals(ast)
    assert list(t.hospital_code) == ["HOSP-A", "HOSP-B", "HOSP-C", "HOSP-D"]
    assert t.n_tested.sum() == 2003 == wards.n_tested.sum()
    assert ((t.adjusted_low < t.adjusted) & (t.adjusted < t.adjusted_high)).all()
    # Adjusting only for the hospital itself must give the raw rates back.
    d = trends.pair_rows(ast, *hospitals.PAIR)
    m = hospitals._fit(d, ["hospital_code"])
    assert np.allclose(m.predict().mean(), d.resistant.mean())
    assert 0 <= p_crude <= 1 and 0 <= p_adj <= 1


def test_one_command_writes_everything(tmp_path):
    run_all.main(["--year", "2025", "--out", str(tmp_path)])
    names = {p.name for p in tmp_path.iterdir()}
    assert {"README.md", "model_card.md", "antibiogram.csv", "trends_ci.csv", "trend_tests.csv", "hospitals.png",
            "calibration.png", "dashboard_data.json", "RUN_INFO.txt", "antibiogram_export_2025.csv"} <= names
    assert len([n for n in names if n.endswith(".png")]) == 8 and any(n.endswith(".pdf") for n in names)
    for n in ("README.md", "model_card.md", "RUN_INFO.txt"):
        assert "SYNTHETIC PRACTICE DATA" in (tmp_path / n).read_text(encoding="utf-8")


def test_model_never_peeks(iso, ast):
    assert not set(model.FEATURES) & set(model.FORBIDDEN)
    d = model.dataset(iso, ast)
    assert d.isolate_id.is_unique
    m = model.fit(d)
    assert d.year[m["train"]].max() == 2024 and d.year[~m["train"]].min() == 2025
    assert not [c for c in m["X"] if any(c.startswith(f) for f in model.FORBIDDEN)]
    assert m["calibration"].n.sum() == m["n_test"]


def test_small_samples_never_show_a_percentage():
    assert annual_report.cell(29, 29) == "\u2014"
    assert annual_report.cell(30, 15) == "50%\n(30)"


def test_export_adds_up(iso, ast):
    e = annual_report.flat_export(ast, iso, 2024)
    assert e.TESTED.sum() == (ast.year == 2024).sum()
    assert (e.SUSCEPTIBLE + e.INTERMEDIATE + e.RESISTANT == e.TESTED).all()


# The checks must fail when something is wrong.

def test_short_table_is_refused(iso):
    with pytest.raises(ValueError, match="Expected 9,108 rows"):
        load._check(iso.head(9000).copy(), "isolates", [])


def test_changed_result_is_noticed(iso, ast):
    broken = ast.copy()
    i = broken.index[(broken.organism_clean == "Escherichia coli") & broken.result.eq("R")][0]
    broken.loc[i, "result"] = "S"
    with pytest.raises(SystemExit, match="differ"):
        run_all.check(iso, broken, antibiogram(broken, iso), antibiogram(broken, iso, by=["specimen"]))


def test_unlabelled_data_is_refused(iso, ast):
    real = iso.assign(is_synthetic=False)
    with pytest.raises(SystemExit, match="not marked synthetic"):
        run_all.check(real, ast, antibiogram(ast, iso), antibiogram(ast, iso, by=["specimen"]))


@pytest.mark.skipif(not os.getenv("AMR_DATABASE_URL"), reason="needs AMR_DATABASE_URL")
def test_database_agrees(iso, ast, monkeypatch):
    db = load.engine()
    by = ["hospital_code", "specimen"]
    view = pd.read_sql("SELECT * FROM v_antibiogram", db)
    assert compare(antibiogram(ast, iso, by=by), view, KEYS + by).empty
    monkeypatch.delenv("AMR_DATABASE_URL")
    pd.testing.assert_frame_equal(iso, load.load_isolates(), check_dtype=False)
    pd.testing.assert_frame_equal(ast, load.load_ast(), check_dtype=False)
