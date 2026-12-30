# kaduna-amr-python · pipeline

Reproducible analysis for Kaduna AMR Watch. Rebuilds every published number from source with one command, tests whether changes over time are real, and estimates resistance risk before a laboratory result is available.

> **The data here is synthetic.** It describes invented patients in four fictional hospitals. Any model trained on it is a practice artefact, not a clinical tool.

---

## Why this repository exists

If a funder or a clinician asks "how did you get 61.7%?", we must be able to show every step and rerun it in front of them. Analysis that cannot be rebuilt is opinion.

```mermaid
flowchart TD
    DB[("database<br/>read-only role")] --> L["load.py<br/>pull the views"]
    L --> A["antibiogram.py<br/>rebuild counts"]
    L --> S["trends.py<br/>intervals and tests"]
    L --> M["model.py<br/>resistance risk"]
    A --> T{"tests pass against<br/>the answer key?"}
    S --> T
    T -->|No| FAIL["Build fails.<br/>Nothing is published."]
    T -->|Yes| R["reports/<br/>tables and figures"]
    M --> MC["model_card.md"]

    style DB fill:#1f3a5f,stroke:#1f3a5f,color:#ffffff
    style FAIL fill:#9c1c1c,stroke:#9c1c1c,color:#ffffff
    style R fill:#1d6f42,stroke:#1d6f42,color:#ffffff
```

---

## Results from the synthetic data

| Question | Answer |
|---|---|
| Do Python, SQL and Excel agree? | Yes. All 3,634 antibiogram rows match the workbook, and 23 of 25 answer key numbers are rebuilt. The other two describe the raw file, which is not published. |
| E. coli resistant to ceftriaxone, 2024 | 61.7% (95% CI 56.3% to 66.8%, 201 of 326) |
| Is resistance rising? | In 4 of the 6 pairs, after correcting for six tests |
| Does the risk model help? | No. It is right for 59.7% of later isolates. Always guessing "resistant" gets 60.0%. |

Read the full [results](reports/README.md) and the [model card](reports/model_card.md).

![E. coli and ceftriaxone by year, synthetic data](reports/escherichia_coli_ceftriaxone.png)

---

## Repository layout

```
src/
  get_data.py      Download the synthetic workbook
  load.py          Pull data from the database views, or from the workbook
  antibiogram.py   Rebuild the antibiogram in pandas
  trends.py        Confidence intervals and trend tests
  hospitals.py     Compare hospitals, raw and adjusted
  model.py         Resistance risk model and patient outcomes
  annual_report.py Yearly printed antibiogram and coded export
  dashboard_data.py  Figures for the web report
  run_all.py       One command, end to end
tests/             Every reference number from the answer key
notebooks/         Exploration only. Nothing here is a deliverable.
reports/           Generated output. Not edited by hand.
requirements.txt   Pinned versions
```

---

## Running it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python src/get_data.py       # downloads the synthetic workbook into data/
python src/run_all.py
```

If that does not work on a clean machine for someone who did not write it, this repository has not met its goal.

On Windows, activate with `.venv\Scripts\activate`. Python 3.12 is what we test with. `python src/run_all.py --help` lists the options, such as `--year 2025`.

It reads the workbook unless `AMR_DATABASE_URL` is set. To read the database built by [kaduna-amr-sql](https://github.com/AMR-Playbook/kaduna-amr-sql) instead, copy `.env.example` to `.env`, put in the read-only password, then:

```bash
set -a; source .env; set +a
python src/run_all.py
```

Run the checks with `python -m pytest`. GitHub runs them on every push, once from the workbook and once from the database.

### What it writes to `reports/`

| File | What it is |
|---|---|
| [`README.md`](reports/README.md) | The results in plain English, with charts |
| [`model_card.md`](reports/model_card.md) | What the risk model can and cannot do |
| `antibiogram*.csv`, `trends_ci.csv`, `trend_tests.csv` | Every count, percentage and interval |
| `antibiogram_SYNTHETIC_*.pdf` | The yearly printed antibiogram, one page for each hospital |
| `antibiogram_export_*.csv` | Counts with WHONET organism and antibiotic codes. The columns are ours, not an official GLASS upload file. |
| `dashboard_data.json` | The figures behind the web report in [kaduna-amr-powerbi](https://github.com/AMR-Playbook/kaduna-amr-powerbi) |

Only the written results and charts are kept in Git.

---

## Columns that must never become model features

These are known only **after** the laboratory result or **after** treatment. A model that uses them will look accurate and be useless, or worse, confidently wrong at the bedside.

| Column | Why it leaks |
|---|---|
| `empiric_active` | Derived from the susceptibility result itself |
| `esbl_screen`, `carbapenemase_screen` | Laboratory findings from the same test |
| `mdr_flag`, `n_classes_nonsusceptible` | Computed from the full susceptibility panel |
| `outcome`, `length_of_stay_days` | Known only after the patient is treated |

Split by time (train on 2020–2024, test on 2025–2026). A random split leaks the future into the past.

---

## Statistical standards

1. Every reported percentage carries its count and a 95% confidence interval.
2. "Rising" and "falling" are claims that require a test, stated in plain English.
3. Count your comparisons. Six organism and antibiotic pairs across seven years is 42 tests, and at the 5% level roughly two will look significant by chance alone.
4. Hospitals differ in case mix. One treats far more intensive care patients than the others, and one has none. Adjust for ward and specimen before comparing them.
5. The data only includes patients sick enough, and able to pay, for a culture. Say so wherever it matters.
