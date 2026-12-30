"""The reference numbers in sheet 11 of the seed workbook, rebuilt in pandas.

Numbers 7 (205 blank ages before duplicates were removed) and 9 (40 duplicate rows
removed) describe the raw file, which the team does not publish. They are not tested.
"""
import pytest

from antibiogram import antibiogram
from model import outcomes

KEY = {
    "Clean isolate rows": (9108, lambda i, a: len(i)),
    "Unique patients": (9108, lambda i, a: i.patient_id.nunique()),
    "AST test rows": (94454, lambda i, a: len(a)),
    "Orphan AST rows": (0, lambda i, a: int((~a.isolate_id.isin(i.isolate_id)).sum())),
    "Organism spellings in raw data": (44, lambda i, a: i.organism_as_recorded.nunique()),
    "Standard organisms": (11, lambda i, a: i.organism_clean.nunique()),
    "Age blank rows, after dedup": (204, lambda i, a: int(i.age_years.isna().sum())),
    "Mean turnaround days": (3.488, lambda i, a: round(i.turnaround_days.mean(), 3)),
    "MDR rate, all isolates": (0.8574, lambda i, a: round(i.mdr_flag.eq("Yes").mean(), 4)),
    "MDR rate, ICU inpatients": (0.9346, lambda i, a: round(
        i[(i.ward == "ICU") & (i.setting == "Inpatient")].mdr_flag.eq("Yes").mean(), 4)),
}

RESISTANT = [
    ("Escherichia coli", "Ceftriaxone", 2020, 134, 234), ("Escherichia coli", "Ceftriaxone", 2021, 150, 292),
    ("Escherichia coli", "Ceftriaxone", 2022, 166, 306), ("Escherichia coli", "Ceftriaxone", 2023, 187, 322),
    ("Escherichia coli", "Ceftriaxone", 2024, 201, 326), ("Escherichia coli", "Ceftriaxone", 2025, 182, 303),
    ("Escherichia coli", "Ceftriaxone", 2026, 138, 220), ("Klebsiella pneumoniae", "Meropenem", 2024, 40, 246),
    ("Staphylococcus aureus", "Cefoxitin (MRSA screen)", 2024, 172, 295), ("Escherichia coli", "Amikacin", 2024, 41, 309),
    ("Salmonella Typhi", "Ciprofloxacin", 2024, 25, 46),
]


@pytest.mark.parametrize("name", KEY)
def test_reference_number(iso, ast, name):
    expected, rebuild = KEY[name]
    assert rebuild(iso, ast) == expected


@pytest.fixture(scope="module")
def ab(iso, ast):
    return antibiogram(ast, iso).set_index(["organism_clean", "antibiotic", "year"])


@pytest.mark.parametrize("organism, antibiotic, year, resistant, tested", RESISTANT)
def test_resistant(ab, organism, antibiotic, year, resistant, tested):
    row = ab.loc[(organism, antibiotic, year)]
    assert (row.n_resistant, row.n_tested) == (resistant, tested)


@pytest.mark.parametrize("empiric_active, died, patients", [("No", 503, 2808), ("Yes", 170, 1587)])
def test_inpatient_deaths(iso, empiric_active, died, patients):
    row = outcomes(iso).set_index("empiric_active").loc[empiric_active]
    assert (row.n_died, row.n) == (died, patients)
