"""The yearly cumulative antibiogram: one printed page for each hospital.

It follows the main CLSI M39 conventions: first isolate per patient per year, at
least 30 isolates before a percentage is given, percent susceptible, and the
period stated on the page. While the data is synthetic it only shows the format.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402

from antibiogram import antibiogram, first_isolates  # noqa: E402
from stats import BANNER, MIN_N  # noqa: E402

# Codes checked against the WHONET entries in the AMR package for R (msberends/AMR).
# WHONET has a code for Pantoea as a genus only, so the species is lost there.
ORGANISM_CODES = {
    "Acinetobacter baumannii": "ABA", "Citrobacter freundii": "CFR", "Enterobacter cloacae": "ECL",
    "Enterococcus faecalis": "EFA", "Escherichia coli": "ECO", "Klebsiella pneumoniae": "KPN",
    "Pantoea agglomerans": "PAN", "Proteus mirabilis": "PMI", "Pseudomonas aeruginosa": "PAE",
    "Salmonella Typhi": "SAT", "Staphylococcus aureus": "SAU"}
ANTIBIOTIC_CODES = {
    "Amikacin": "AMK", "Amoxicillin-clavulanate": "AMC", "Ampicillin": "AMP", "Azithromycin": "AZM", "Cefepime": "FEP",
    "Cefoxitin (MRSA screen)": "FOX", "Ceftazidime": "CAZ", "Ceftriaxone": "CRO", "Ciprofloxacin": "CIP",
    "Clindamycin": "CLI", "Erythromycin": "ERY", "Gentamicin": "GEN", "Imipenem": "IPM", "Linezolid": "LNZ",
    "Meropenem": "MEM", "Nitrofurantoin": "NIT", "Penicillin": "PEN", "Piperacillin-tazobactam": "TZP",
    "Tetracycline": "TCY", "Trimethoprim-sulfamethoxazole": "SXT", "Vancomycin": "VAN"}


def flat_export(ast, iso, year) -> pd.DataFrame:
    """Counts only, with standard codes, for handing to a partner laboratory."""
    ab = antibiogram(ast, iso, by=["hospital_code", "specimen"])
    ab = ab[ab.year == year]
    out = pd.DataFrame({
        "YEAR": ab.year, "FACILITY": ab.hospital_code, "SPECIMEN": ab.specimen,
        "ORGANISM": ab.organism_clean.map(ORGANISM_CODES), "ORGANISM_NAME": ab.organism_clean,
        "ANTIBIOTIC": ab.antibiotic.map(ANTIBIOTIC_CODES), "ANTIBIOTIC_NAME": ab.antibiotic,
        "TESTED": ab.n_tested, "SUSCEPTIBLE": ab.n_susceptible, "INTERMEDIATE": ab.n_intermediate,
        "RESISTANT": ab.n_resistant, "SYNTHETIC": True})
    if out.isna().any().any():
        raise ValueError("An organism or antibiotic has no code")
    return out.sort_values(["FACILITY", "SPECIMEN", "ORGANISM", "ANTIBIOTIC"], ignore_index=True)


def cell(n, s) -> str:
    return "\u2014" if n < MIN_N else f"{s / n:.0%}\n({n})"


def page(pdf, ast, iso, hospital, year, run_date):
    mine = iso[(iso.hospital_code == hospital) & (iso.year == year)]
    used = first_isolates(iso)
    used = used[(used.hospital_code == hospital) & (used.year == year)]
    tests = ast[ast.isolate_id.isin(used.isolate_id)]
    ab = antibiogram(ast[ast.hospital_code == hospital], iso)
    ab = ab[ab.year == year]
    drugs = sorted(ab.antibiotic.unique())
    bugs = used.organism_clean.value_counts()
    look = ab.set_index(["organism_clean", "antibiotic"])
    grid = [[f"{b}\n({bugs[b]} isolates)"] + [
        cell(look.n_tested[(b, d)], look.n_susceptible[(b, d)]) if (b, d) in look.index else "" for d in drugs]
        for b in sorted(bugs.index)]

    fig = plt.figure(figsize=(11.69, 8.27))  # A4 on its side
    fig.text(0.5, 0.955, BANNER, ha="center", color="white", fontsize=11, fontweight="bold",
             bbox=dict(facecolor="#9c1c1c", edgecolor="none", pad=6))
    fig.text(0.03, 0.895, f"Cumulative antibiogram {year}", fontsize=16, fontweight="bold")
    last = mine.collection_date.max()
    end = f"31 December {year}" if last.month == 12 else f"{last.day} {last:%B} {year}, part of the year"
    facts = [
        f"Facility: {mine.hospital_label.iloc[0]}, {hospital}",
        f"Period: 1 January to {end}. Specimens: all types together.",
        f"Guideline: {', '.join(sorted(tests.guideline.unique()))}. Method: {', '.join(sorted(tests.method.unique())).lower()}.",
        f"Isolates included: {len(used):,}, the first of each organism per patient per year. "
        f"Left out as repeats: {len(mine) - len(used):,}.",
    ]
    fig.text(0.03, 0.875, "\n".join(facts), fontsize=9, va="top", linespacing=1.5)
    ax = fig.add_axes((0.03, 0.12, 0.94, 0.63))
    ax.axis("off")
    names = [ANTIBIOTIC_CODES[d] for d in drugs]
    widths = [0.16] + [0.84 / len(drugs)] * len(drugs)
    table = ax.table(cellText=grid, colLabels=["Organism"] + names, colWidths=widths, cellLoc="center",
                     bbox=(0, 0, 1, 1))
    table.auto_set_font_size(False)
    table.set_fontsize(7.5)
    for (r, c), box in table.get_celld().items():
        box.set_edgecolor("#c9ced6")
        if r == 0:
            box.set_facecolor("#1f3a5f")
            box.set_text_props(color="white", fontweight="bold")
        elif c == 0:
            box.set_text_props(ha="left")
            box.PAD = 0.03
        elif box.get_text().get_text() == "\u2014":
            box.set_facecolor("#e5e7eb")
    key = "; ".join(f"{ANTIBIOTIC_CODES[d]} {d.lower() if not d.startswith('Cefoxitin') else 'cefoxitin (MRSA screen, not a treatment)'}"
                    for d in drugs)
    import textwrap

    foot = [f"Each cell: percent susceptible, with the number tested. A dash means fewer than {MIN_N} were tested, so no "
            "percentage is given. Blank means not tested. Intermediate results are not counted as susceptible."]
    foot += textwrap.wrap(key, 205)
    foot += [f"Made {run_date} by kaduna-amr-python. This page shows the format only. The patients and hospitals are invented."]
    fig.text(0.03, 0.1, "\n".join(textwrap.fill(f, 205) for f in foot), fontsize=7.2, va="top", linespacing=1.4)
    pdf.savefig(fig)
    plt.close(fig)


def write(ast, iso, year, out_dir, run_date):
    path = out_dir / f"antibiogram_SYNTHETIC_{year}_{run_date}.pdf"
    with PdfPages(path) as pdf:
        for hospital in sorted(iso.hospital_code.unique()):
            page(pdf, ast, iso, hospital, year, run_date)
    return path
