"""Rebuild the antibiogram in pandas, independently of SQL and Excel."""
import pandas as pd

from stats import MIN_N, add_rate

DRUG = ["organism_clean", "antibiotic", "year"]


def first_isolates(iso: pd.DataFrame) -> pd.DataFrame:
    """Keep a patient's first isolate of each organism in each year (CLSI M39)."""
    ordered = iso.sort_values(["collection_date", "isolate_id"])
    return ordered.drop_duplicates(["patient_id", "organism_clean", "year"]).sort_index()


def antibiogram(ast: pd.DataFrame, iso: pd.DataFrame, by=()) -> pd.DataFrame:
    """Counts and percentages for each organism, antibiotic and year, split further by `by`."""
    keys = DRUG + list(by)
    d = ast[ast.isolate_id.isin(first_isolates(iso).isolate_id)]
    if d[keys].isna().any().any():  # groupby would drop these rows without saying so
        raise ValueError("A grouping column has blanks")
    d = d.assign(S=d.result.eq("S"), I=d.result.eq("I"), R=d.result.eq("R"))
    ab = d.groupby(keys, as_index=False).agg(
        n_tested=("result", "size"), n_susceptible=("S", "sum"), n_intermediate=("I", "sum"), n_resistant=("R", "sum"))
    if ab.n_tested.sum() != len(d):
        raise ValueError("Rows were lost while grouping")
    add_rate(ab, "n_susceptible", "n_tested", "pct_susceptible")
    add_rate(ab, "n_resistant", "n_tested", "pct_resistant")
    ab["under_30"] = ab.n_tested < MIN_N
    return ab


def compare(ours: pd.DataFrame, theirs: pd.DataFrame, keys) -> pd.DataFrame:
    """Rows that are missing on one side or whose counts differ. Empty means they agree."""
    counts = ["n_tested", "n_susceptible", "n_intermediate", "n_resistant"]
    m = ours.merge(theirs[list(keys) + counts], on=list(keys), how="outer", suffixes=("", "_other"),
                   validate="one_to_one", indicator=True)
    differs = m["_merge"].ne("both")
    for c in counts:
        differs |= m[c].ne(m[f"{c}_other"])
    return m[differs]
