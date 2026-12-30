"""Load the two tables, from the database or from the seed workbook.

SYNTHETIC PRACTICE DATA. Both sources give the same 34 and 15 columns.

If AMR_DATABASE_URL is set, the database is read with the read-only role.
Otherwise the workbook is read from AMR_SEED, data/, or a kaduna-amr-sql clone
beside this one.

The two tables stay separate on purpose. One isolate has about ten test rows, so
counting isolates from a join of the two gives an answer ten times too high.
"""
import logging
import os
from pathlib import Path

import pandas as pd

log = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = "Kaduna_AMR_Clean_Handoff_v2.xlsx"
RELEASE = f"https://github.com/AMR-Playbook/.github/releases/download/excel-handoff-v2/{WORKBOOK}"
EXPECTED = {"isolates": 9108, "ast_results": 94454}

# The views carry one extra column, is_first_isolate. It is left out here so that
# both sources match, and because antibiogram.py works the rule out for itself.
ISOLATES_SQL = "SELECT * FROM v_isolates"
AST_SQL = "SELECT * FROM v_ast_results"


def engine():
    """A database connection if AMR_DATABASE_URL is set, otherwise None."""
    url = os.getenv("AMR_DATABASE_URL")
    if not url:
        return None
    from sqlalchemy import create_engine

    return create_engine(url)


def seed_path() -> Path:
    places = [Path(os.environ["AMR_SEED"])] if os.getenv("AMR_SEED") else []
    places += [ROOT / "data" / WORKBOOK, ROOT.parent / "kaduna-amr-sql" / "seed" / WORKBOOK]
    for p in places:
        if p.exists():
            return p
    raise FileNotFoundError("Seed workbook not found. Run: python src/get_data.py")


def source_name() -> str:
    return "PostgreSQL database" if engine() is not None else WORKBOOK


def _check(df: pd.DataFrame, name: str, dates: list) -> pd.DataFrame:
    if len(df) != EXPECTED[name]:
        raise ValueError(f"Expected {EXPECTED[name]:,} rows in {name}, got {len(df):,}")
    for c in dates:
        df[c] = pd.to_datetime(df[c]).astype("datetime64[ns]")
    df["is_synthetic"] = df["is_synthetic"].astype(bool)
    return df


def _read(sheet: str, sql: str) -> pd.DataFrame:
    db = engine()
    if db is not None:
        return pd.read_sql(sql, db).drop(columns="is_first_isolate")
    return pd.read_excel(seed_path(), sheet_name=sheet)


def load_isolates() -> pd.DataFrame:
    """One row per isolate."""
    df = _check(_read("4_ISOLATES", ISOLATES_SQL), "isolates", ["collection_date", "report_date"])
    return df.sort_values("isolate_id", ignore_index=True)


def load_ast() -> pd.DataFrame:
    """One row per isolate per antibiotic."""
    df = _check(_read("5_AST_RESULTS", AST_SQL), "ast_results", ["collection_date"])
    return df.sort_values(["isolate_id", "antibiotic"], ignore_index=True)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    iso, ast = load_isolates(), load_ast()
    log.info("Source: %s\nIsolates %s\n%s\n\nTests %s\n%s", source_name(), iso.shape, iso.dtypes, ast.shape, ast.dtypes)
