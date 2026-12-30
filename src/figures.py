"""Charts. Every title says SYNTHETIC and every point shows its count."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import PercentFormatter  # noqa: E402

BLUE, GREY, ORANGE = "#1f5fa8", "#6b7280", "#c2570c"


def _finish(ax, title, note):
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.grid(axis="y", color="#e5e7eb")
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.figure.text(0.01, 0.01, note, fontsize=7.5, color=GREY)


def _bars(ax, x, y, low, high, **kw):
    ax.errorbar(x, y, yerr=[(y - low).clip(lower=0), (high - y).clip(lower=0)], capsize=4, **kw)


def trend(d, path):
    d = d.sort_values("year")
    fig, ax = plt.subplots(figsize=(7, 4.2))
    _bars(ax, d.year, d.pct_resistant, d.pct_resistant_low, d.pct_resistant_high, fmt="o-", color=BLUE)
    ax.set_ylim(0, 1)
    ax.set_ylabel("Resistant")
    ax.set_xticks(d.year, [f"{y}{'*' if y == 2026 else ''}\nn={n}" for y, n in zip(d.year, d.n_tested)])
    r = d.iloc[0]
    _finish(ax, f"{r.organism_clean} + {r.antibiotic} (SYNTHETIC)",
            "Bars show 95% Wilson intervals. * 2026 covers January to August. Invented data, not a finding about Kaduna.")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def hospitals(t, path):
    fig, ax = plt.subplots(figsize=(7, 4.2))
    x = range(len(t))
    _bars(ax, [i - 0.12 for i in x], t.crude, t.crude_low, t.crude_high, fmt="o", color=GREY, label="Raw")
    _bars(ax, [i + 0.12 for i in x], t.adjusted, t.adjusted_low, t.adjusted_high, fmt="s", color=ORANGE,
          label="Adjusted for ward and specimen")
    ax.set_ylim(0, 1)
    ax.set_xticks(list(x), [f"{h}\nn={n}" for h, n in zip(t.hospital_code, t.n_tested)])
    ax.set_ylabel("Resistant")
    ax.legend(frameon=False, loc="upper right")
    _finish(ax, "E. coli + ceftriaxone by hospital (SYNTHETIC)",
            "Bars show 95% intervals. Fictional hospitals. Do not rank them on these figures.")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def calibration(cal, path):
    from stats import wilson

    c = cal[cal.n > 0]
    y = c.n_resistant / c.n
    low, high = wilson(c.n_resistant, c.n)
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    ax.plot([0, 1], [0, 1], color=GREY, lw=1, ls="--", label="Perfect")
    _bars(ax, c.predicted, y, low, high, fmt="o", color=BLUE, label="Model, by risk band")
    for a, b, n in zip(c.predicted, y, c.n):
        ax.annotate(f"n={n}", (a, b), textcoords="offset points", xytext=(9, -12), fontsize=9)
    ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="Predicted risk", ylabel="Really resistant")
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.legend(frameon=False, loc="upper left")
    _finish(ax, "Predicted against real risk (SYNTHETIC)", "Tested on 2025 and 2026. Bars show 95% intervals.")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=130)
    plt.close(fig)
