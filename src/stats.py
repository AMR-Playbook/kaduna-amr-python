"""Small shared helpers, so every percentage is made the same way."""
import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportion_confint

MIN_N = 30          # below this a percentage is not reliable enough to guide treatment
WIDE = 0.20         # an interval wider than this gets a warning in words
BANNER = "SYNTHETIC PRACTICE DATA. NOT REAL PATIENTS. NOT FOR CLINICAL USE."


def wilson(count, n):
    """95% Wilson interval. It behaves well for small counts and stays between 0 and 1."""
    count, n = np.asarray(count, float), np.asarray(n, float)
    low, high = proportion_confint(count, n, alpha=0.05, method="wilson")
    return np.clip(low, 0, 1), np.clip(high, 0, 1)


def add_rate(df: pd.DataFrame, count: str, n: str, name: str) -> pd.DataFrame:
    """Add the rate, its interval and a plain warning beside the count it came from."""
    df[name] = df[count] / df[n]
    df[f"{name}_low"], df[f"{name}_high"] = wilson(df[count], df[n])
    return df


def note(n, low, high) -> str:
    if n < MIN_N:
        return "fewer than 30 isolates, do not use to guide treatment"
    if high - low > WIDE:
        return "wide interval, treat with caution"
    return ""


def pct(x, d=1) -> str:
    return f"{x:.{d}%}"


def rate_text(count, n) -> str:
    low, high = wilson(count, n)
    return f"{pct(count / n)} (95% CI {pct(low)} to {pct(high)}, {count:,} of {n:,})"


def md_table(df: pd.DataFrame) -> str:
    """A Markdown table without needing an extra package."""
    head = "| " + " | ".join(map(str, df.columns)) + " |\n|" + "---|" * len(df.columns) + "\n"
    return head + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in df.itertuples(index=False)) + "\n"
