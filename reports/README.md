# Results

> **SYNTHETIC PRACTICE DATA. NOT REAL PATIENTS. NOT FOR CLINICAL USE.** Every figure below describes invented patients in four fictional hospitals.

Made by `python src/run_all.py --year 2024`. Run 2026-12-30 06:26 +0100, data Kaduna_AMR_Clean_Handoff_v2.xlsx (752df992ee17). Check: 3,634 rows agree with sheet 6 of the workbook.

**Headline check:** in 2024, 61.7% (95% CI 56.3% to 66.8%, 201 of 326) of E. coli resisted ceftriaxone.

![E. coli and ceftriaxone by year](escherichia_coli_ceftriaxone.png)

## Is resistance rising?

In this invented data, 4 of the six pairs show a change that holds after correction.

- Each year, the odds of ceftriaxone resistance in Escherichia coli rose by about 7% (95% CI +2% to +12%), and this holds after correcting for six tests.
- Each year, the odds of meropenem resistance in Klebsiella pneumoniae rose by about 4% (95% CI -2% to +11%), which is not clearly different from no change.
- Each year, the odds of cefoxitin resistance in Staphylococcus aureus rose by about 9% (95% CI +3% to +14%), and this holds after correcting for six tests.
- Each year, the odds of ciprofloxacin resistance in Salmonella Typhi rose by about 16% (95% CI +5% to +29%), and this holds after correcting for six tests.
- Each year, the odds of imipenem resistance in Acinetobacter baumannii rose by about 9% (95% CI -2% to +22%), which is not clearly different from no change.
- Each year, the odds of ciprofloxacin resistance in Escherichia coli rose by about 7% (95% CI +2% to +13%), and this holds after correcting for six tests.

| Pair | Tests | Odds ratio per year | p before | p after | Still significant? |
|---|---|---|---|---|---|
| Escherichia coli + Ceftriaxone | 2003 | 1.07 (1.02 to 1.12) | 0.0077 | 0.0274 | Yes |
| Klebsiella pneumoniae + Meropenem | 1551 | 1.04 (0.98 to 1.11) | 0.2335 | 0.2349 | No |
| Staphylococcus aureus + Cefoxitin (MRSA screen) | 1846 | 1.09 (1.03 to 1.14) | 0.0008 | 0.0050 | Yes |
| Salmonella Typhi + Ciprofloxacin | 384 | 1.16 (1.05 to 1.29) | 0.0036 | 0.0178 | Yes |
| Acinetobacter baumannii + Imipenem | 364 | 1.09 (0.98 to 1.22) | 0.1174 | 0.2349 | No |
| Escherichia coli + Ciprofloxacin | 1865 | 1.07 (1.02 to 1.13) | 0.0069 | 0.0274 | Yes |

**How it was tested.** One logistic regression per pair, resistant or not against year, using every test from 2020 to August 2026. We ran 6 tests, so at the 5% level we would expect about 0.3 to look significant by chance. Holm's correction allows for that. Comparing all six pairs in all seven years one by one would be 42 tests, with about two false alarms, so we did not do that. All six are shown, whatever the result.

**What a p-value of 0.03 means.** If resistance were not really changing, a trend at least this strong would still turn up about 3 times in 100. It does not mean there is a 97% chance that resistance is rising, and it says nothing about whether the change is large enough to matter.

**Wilson against the older method.** Smallest cell in the yearly antibiogram: Pantoea agglomerans and Nitrofurantoin, 2020, 3 resistant of 8. Wilson gives 13.7% to 69.4%. The older normal method gives 4.0% to 71.0%. The older method breaks down with small counts: for 0 of 8 it gives 0% to 0%, as if we were certain, where Wilson gives 0.0% to 32.4%.

### Every year, with its interval

The interval is the range of true values that fit the tests we have. A wide one means we know little.

| Pair | Year | Resistant | Percent | 95% interval | Note |
|---|---|---|---|---|---|
| Escherichia coli + Ceftriaxone | 2020 | 134 of 234 | 57.3% | 50.9% to 63.4% |  |
| Escherichia coli + Ceftriaxone | 2021 | 150 of 292 | 51.4% | 45.7% to 57.0% |  |
| Escherichia coli + Ceftriaxone | 2022 | 166 of 306 | 54.2% | 48.6% to 59.7% |  |
| Escherichia coli + Ceftriaxone | 2023 | 187 of 322 | 58.1% | 52.6% to 63.3% |  |
| Escherichia coli + Ceftriaxone | 2024 | 201 of 326 | 61.7% | 56.3% to 66.8% |  |
| Escherichia coli + Ceftriaxone | 2025 | 182 of 303 | 60.1% | 54.5% to 65.4% |  |
| Escherichia coli + Ceftriaxone | 2026 | 138 of 220 | 62.7% | 56.2% to 68.8% | January to August only |
| Klebsiella pneumoniae + Meropenem | 2020 | 32 of 198 | 16.2% | 11.7% to 21.9% |  |
| Klebsiella pneumoniae + Meropenem | 2021 | 49 of 226 | 21.7% | 16.8% to 27.5% |  |
| Klebsiella pneumoniae + Meropenem | 2022 | 34 of 199 | 17.1% | 12.5% to 22.9% |  |
| Klebsiella pneumoniae + Meropenem | 2023 | 58 of 239 | 24.3% | 19.3% to 30.1% |  |
| Klebsiella pneumoniae + Meropenem | 2024 | 40 of 246 | 16.3% | 12.2% to 21.4% |  |
| Klebsiella pneumoniae + Meropenem | 2025 | 60 of 267 | 22.5% | 17.9% to 27.8% |  |
| Klebsiella pneumoniae + Meropenem | 2026 | 39 of 176 | 22.2% | 16.7% to 28.9% | January to August only |
| Staphylococcus aureus + Cefoxitin (MRSA screen) | 2020 | 115 of 223 | 51.6% | 45.0% to 58.0% |  |
| Staphylococcus aureus + Cefoxitin (MRSA screen) | 2021 | 145 of 270 | 53.7% | 47.7% to 59.6% |  |
| Staphylococcus aureus + Cefoxitin (MRSA screen) | 2022 | 135 of 274 | 49.3% | 43.4% to 55.2% |  |
| Staphylococcus aureus + Cefoxitin (MRSA screen) | 2023 | 163 of 273 | 59.7% | 53.8% to 65.4% |  |
| Staphylococcus aureus + Cefoxitin (MRSA screen) | 2024 | 172 of 295 | 58.3% | 52.6% to 63.8% |  |
| Staphylococcus aureus + Cefoxitin (MRSA screen) | 2025 | 187 of 298 | 62.8% | 57.1% to 68.0% |  |
| Staphylococcus aureus + Cefoxitin (MRSA screen) | 2026 | 129 of 213 | 60.6% | 53.9% to 66.9% | January to August only |
| Salmonella Typhi + Ciprofloxacin | 2020 | 22 of 57 | 38.6% | 27.1% to 51.6% | wide interval, treat with caution |
| Salmonella Typhi + Ciprofloxacin | 2021 | 27 of 60 | 45.0% | 33.1% to 57.5% | wide interval, treat with caution |
| Salmonella Typhi + Ciprofloxacin | 2022 | 29 of 50 | 58.0% | 44.2% to 70.6% | wide interval, treat with caution |
| Salmonella Typhi + Ciprofloxacin | 2023 | 31 of 62 | 50.0% | 37.9% to 62.1% | wide interval, treat with caution |
| Salmonella Typhi + Ciprofloxacin | 2024 | 25 of 46 | 54.3% | 40.2% to 67.8% | wide interval, treat with caution |
| Salmonella Typhi + Ciprofloxacin | 2025 | 35 of 61 | 57.4% | 44.9% to 69.0% | wide interval, treat with caution |
| Salmonella Typhi + Ciprofloxacin | 2026 | 32 of 48 | 66.7% | 52.5% to 78.3% | wide interval, treat with caution; January to August only |
| Acinetobacter baumannii + Imipenem | 2020 | 29 of 50 | 58.0% | 44.2% to 70.6% | wide interval, treat with caution |
| Acinetobacter baumannii + Imipenem | 2021 | 39 of 57 | 68.4% | 55.5% to 79.0% | wide interval, treat with caution |
| Acinetobacter baumannii + Imipenem | 2022 | 26 of 43 | 60.5% | 45.6% to 73.6% | wide interval, treat with caution |
| Acinetobacter baumannii + Imipenem | 2023 | 22 of 45 | 48.9% | 35.0% to 63.0% | wide interval, treat with caution |
| Acinetobacter baumannii + Imipenem | 2024 | 43 of 55 | 78.2% | 65.6% to 87.1% | wide interval, treat with caution |
| Acinetobacter baumannii + Imipenem | 2025 | 51 of 75 | 68.0% | 56.8% to 77.5% | wide interval, treat with caution |
| Acinetobacter baumannii + Imipenem | 2026 | 28 of 39 | 71.8% | 56.2% to 83.5% | wide interval, treat with caution; January to August only |
| Escherichia coli + Ciprofloxacin | 2020 | 117 of 211 | 55.5% | 48.7% to 62.0% |  |
| Escherichia coli + Ciprofloxacin | 2021 | 146 of 266 | 54.9% | 48.9% to 60.8% |  |
| Escherichia coli + Ciprofloxacin | 2022 | 179 of 292 | 61.3% | 55.6% to 66.7% |  |
| Escherichia coli + Ciprofloxacin | 2023 | 171 of 300 | 57.0% | 51.3% to 62.5% |  |
| Escherichia coli + Ciprofloxacin | 2024 | 195 of 308 | 63.3% | 57.8% to 68.5% |  |
| Escherichia coli + Ciprofloxacin | 2025 | 180 of 279 | 64.5% | 58.7% to 69.9% |  |
| Escherichia coli + Ciprofloxacin | 2026 | 132 of 209 | 63.2% | 56.4% to 69.4% | January to August only |


## Comparing hospitals fairly

E. coli against ceftriaxone, all years. Adjusted means: what the rate would be if every hospital had the same mix of wards and specimens.

| Hospital | Resistant | Raw rate | Raw order | Adjusted rate | Adjusted order |
|---|---|---|---|---|---|
| HOSP-A | 522 of 836 | 62.4% (59.1% to 65.7%) | 1 | 61.6% (58.1% to 64.7%) | 1 |
| HOSP-B | 269 of 487 | 55.2% (50.8% to 59.6%) | 3 | 55.1% (50.8% to 59.4%) | 3 |
| HOSP-C | 246 of 436 | 56.4% (51.7% to 61.0%) | 2 | 57.3% (52.7% to 61.7%) | 2 |
| HOSP-D | 121 of 244 | 49.6% (43.4% to 55.8%) | 4 | 51.3% (45.1% to 57.3%) | 4 |

**Reading it.** The gap between the highest and lowest hospital is 12.9 percentage points raw and 10.2 adjusted, so part of the raw gap comes from who each hospital treats. The order stays the same. A test of whether the hospitals differ at all gives p below 0.01 raw and p = 0.01 adjusted. A gap this large is hard to explain by chance, even after adjusting. That still does not make one hospital better or worse: how sick the patients were is not recorded, and only ward and specimen could be adjusted for. Do not publish these figures as a ranking.

**Why a raw comparison can mislead.** Intensive care patients carry more resistant bacteria, and hospitals treat different numbers of them.

| Hospital | All isolates | From an ICU | Share |
|---|---|---|---|
| HOSP-A | 4028 | 240 | 6.0% (5.3% to 6.7%) |
| HOSP-B | 2170 | 64 | 2.9% (2.3% to 3.7%) |
| HOSP-C | 1792 | 0 | 0.0% (0.0% to 0.2%) |
| HOSP-D | 1118 | 17 | 1.5% (1.0% to 2.4%) |

The task for this analysis said only one hospital has an ICU. The data shows ICU isolates at every hospital except HOSP-C, so that was not assumed.

**Hospital against hospital, inside each ward.**

| Ward | HOSP-A | HOSP-B | HOSP-C | HOSP-D |
|---|---|---|---|---|
| ICU | 80% (64% to 90%, n=35) | too few (n=9) | none | too few (n=6) |
| Medical | 66% (58% to 72%, n=174) | 57% (46% to 67%, n=81) | 64% (53% to 74%, n=78) | 57% (41% to 72%, n=35) |
| Neonatal | 78% (65% to 86%, n=58) | 58% (41% to 74%, n=31) | too few (n=17) | too few (n=9) |
| O&G | 59% (50% to 68%, n=103) | 62% (51% to 73%, n=72) | 62% (49% to 72%, n=65) | 53% (36% to 69%, n=32) |
| Outpatient | 52% (45% to 58%, n=233) | 48% (40% to 56%, n=153) | 47% (39% to 54%, n=163) | 38% (29% to 47%, n=106) |
| Paediatrics | 65% (57% to 73%, n=139) | 61% (50% to 70%, n=84) | 59% (48% to 70%, n=79) | too few (n=26) |
| Surgical | 67% (57% to 76%, n=94) | 54% (42% to 67%, n=57) | 62% (45% to 76%, n=34) | 57% (39% to 73%, n=30) |

**What was left out of the adjustment, and why.** ESBL result, multidrug flag and the first antibiotic given are not used. They come after the bacterium is already resistant, so adjusting for them would hide the very thing being compared. Ward and specimen describe who was sampled.

**Who is missing.** The data only holds patients who were sick enough, and able to pay, for a culture. People treated without a test, or never seen, are absent. Those tested have often failed a first treatment, so resistance here probably looks higher than in the whole community.

![Hospitals, raw and adjusted](hospitals.png)

## The risk model

See [model_card.md](model_card.md).

![Predicted against actual risk](calibration.png)

## Antibiogram 2024, all hospitals and specimens

Percent susceptible. 119 organism and antibiotic pairs with at least 30 isolates. 3 pairs with fewer are left out.

<details><summary>Show the table</summary>

| Organism | Antibiotic | Susceptible (95% interval, number tested) |
|---|---|---|
| Acinetobacter baumannii | Amikacin | 37% (25% to 50%, n=52) |
| Acinetobacter baumannii | Cefepime | 15% (8% to 27%, n=54) |
| Acinetobacter baumannii | Ceftazidime | 8% (3% to 18%, n=52) |
| Acinetobacter baumannii | Ciprofloxacin | 20% (11% to 32%, n=51) |
| Acinetobacter baumannii | Gentamicin | 22% (13% to 35%, n=54) |
| Acinetobacter baumannii | Imipenem | 22% (13% to 34%, n=55) |
| Acinetobacter baumannii | Meropenem | 44% (32% to 58%, n=52) |
| Acinetobacter baumannii | Piperacillin-tazobactam | 13% (6% to 24%, n=55) |
| Acinetobacter baumannii | Trimethoprim-sulfamethoxazole | 25% (15% to 38%, n=53) |
| Citrobacter freundii | Amikacin | 92% (80% to 97%, n=39) |
| Citrobacter freundii | Amoxicillin-clavulanate | 8% (3% to 20%, n=39) |
| Citrobacter freundii | Ampicillin | 8% (3% to 21%, n=37) |
| Citrobacter freundii | Cefepime | 50% (35% to 65%, n=38) |
| Citrobacter freundii | Ceftazidime | 41% (26% to 57%, n=37) |
| Citrobacter freundii | Ceftriaxone | 46% (32% to 61%, n=41) |
| Citrobacter freundii | Ciprofloxacin | 54% (39% to 68%, n=39) |
| Citrobacter freundii | Gentamicin | 42% (28% to 58%, n=38) |
| Citrobacter freundii | Imipenem | 86% (71% to 94%, n=36) |
| Citrobacter freundii | Meropenem | 82% (67% to 91%, n=38) |
| Citrobacter freundii | Piperacillin-tazobactam | 61% (45% to 75%, n=36) |
| Citrobacter freundii | Trimethoprim-sulfamethoxazole | 32% (20% to 48%, n=40) |
| Enterobacter cloacae | Amikacin | 73% (60% to 83%, n=55) |
| Enterobacter cloacae | Amoxicillin-clavulanate | 5% (2% to 14%, n=60) |
| Enterobacter cloacae | Ampicillin | 5% (2% to 14%, n=58) |
| Enterobacter cloacae | Cefepime | 46% (33% to 58%, n=57) |
| Enterobacter cloacae | Ceftazidime | 36% (25% to 48%, n=59) |
| Enterobacter cloacae | Ceftriaxone | 24% (15% to 36%, n=62) |
| Enterobacter cloacae | Ciprofloxacin | 38% (27% to 51%, n=58) |
| Enterobacter cloacae | Gentamicin | 37% (26% to 49%, n=60) |
| Enterobacter cloacae | Imipenem | 81% (69% to 89%, n=58) |
| Enterobacter cloacae | Meropenem | 71% (59% to 81%, n=59) |
| Enterobacter cloacae | Piperacillin-tazobactam | 55% (42% to 68%, n=56) |
| Enterobacter cloacae | Trimethoprim-sulfamethoxazole | 25% (16% to 38%, n=59) |
| Enterococcus faecalis | Ampicillin | 71% (59% to 81%, n=59) |
| Enterococcus faecalis | Ciprofloxacin | 35% (24% to 47%, n=63) |
| Enterococcus faecalis | Gentamicin | 53% (40% to 65%, n=59) |
| Enterococcus faecalis | Linezolid | 90% (80% to 95%, n=60) |
| Enterococcus faecalis | Nitrofurantoin | 78% (61% to 89%, n=32) |
| Enterococcus faecalis | Vancomycin | 91% (80% to 96%, n=54) |
| Escherichia coli | Amikacin | 81% (76% to 85%, n=309) |
| Escherichia coli | Amoxicillin-clavulanate | 16% (13% to 21%, n=297) |
| Escherichia coli | Ampicillin | 8% (5% to 11%, n=305) |
| Escherichia coli | Cefepime | 42% (37% to 48%, n=309) |
| Escherichia coli | Ceftazidime | 45% (39% to 50%, n=314) |
| Escherichia coli | Ceftriaxone | 36% (31% to 42%, n=326) |
| Escherichia coli | Ciprofloxacin | 34% (29% to 40%, n=308) |
| Escherichia coli | Gentamicin | 49% (44% to 55%, n=300) |
| Escherichia coli | Imipenem | 81% (77% to 85%, n=305) |
| Escherichia coli | Meropenem | 83% (79% to 87%, n=303) |
| Escherichia coli | Nitrofurantoin | 73% (66% to 79%, n=160) |
| Escherichia coli | Piperacillin-tazobactam | 61% (55% to 66%, n=308) |
| Escherichia coli | Trimethoprim-sulfamethoxazole | 24% (20% to 29%, n=310) |
| Klebsiella pneumoniae | Amikacin | 75% (70% to 80%, n=251) |
| Klebsiella pneumoniae | Amoxicillin-clavulanate | 16% (12% to 21%, n=244) |
| Klebsiella pneumoniae | Ampicillin | 2% (1% to 5%, n=245) |
| Klebsiella pneumoniae | Cefepime | 40% (34% to 46%, n=246) |
| Klebsiella pneumoniae | Ceftazidime | 31% (26% to 37%, n=248) |
| Klebsiella pneumoniae | Ceftriaxone | 32% (27% to 38%, n=262) |
| Klebsiella pneumoniae | Ciprofloxacin | 37% (32% to 44%, n=243) |
| Klebsiella pneumoniae | Gentamicin | 41% (35% to 47%, n=244) |
| Klebsiella pneumoniae | Imipenem | 76% (70% to 81%, n=247) |
| Klebsiella pneumoniae | Meropenem | 79% (74% to 84%, n=246) |
| Klebsiella pneumoniae | Nitrofurantoin | 43% (34% to 54%, n=90) |
| Klebsiella pneumoniae | Piperacillin-tazobactam | 55% (48% to 61%, n=240) |
| Klebsiella pneumoniae | Trimethoprim-sulfamethoxazole | 28% (23% to 34%, n=247) |
| Pantoea agglomerans | Amikacin | 89% (76% to 96%, n=38) |
| Pantoea agglomerans | Amoxicillin-clavulanate | 36% (23% to 51%, n=42) |
| Pantoea agglomerans | Ampicillin | 27% (16% to 42%, n=41) |
| Pantoea agglomerans | Cefepime | 54% (39% to 68%, n=41) |
| Pantoea agglomerans | Ceftazidime | 41% (27% to 57%, n=39) |
| Pantoea agglomerans | Ceftriaxone | 35% (22% to 50%, n=43) |
| Pantoea agglomerans | Ciprofloxacin | 45% (31% to 60%, n=42) |
| Pantoea agglomerans | Gentamicin | 46% (32% to 61%, n=39) |
| Pantoea agglomerans | Imipenem | 70% (55% to 82%, n=40) |
| Pantoea agglomerans | Meropenem | 75% (60% to 86%, n=40) |
| Pantoea agglomerans | Piperacillin-tazobactam | 52% (37% to 67%, n=40) |
| Pantoea agglomerans | Trimethoprim-sulfamethoxazole | 50% (35% to 65%, n=40) |
| Proteus mirabilis | Amikacin | 82% (73% to 89%, n=90) |
| Proteus mirabilis | Amoxicillin-clavulanate | 39% (29% to 49%, n=88) |
| Proteus mirabilis | Ampicillin | 33% (24% to 43%, n=92) |
| Proteus mirabilis | Cefepime | 61% (51% to 71%, n=93) |
| Proteus mirabilis | Ceftazidime | 65% (55% to 75%, n=84) |
| Proteus mirabilis | Ceftriaxone | 49% (39% to 59%, n=96) |
| Proteus mirabilis | Ciprofloxacin | 40% (30% to 50%, n=93) |
| Proteus mirabilis | Gentamicin | 47% (37% to 57%, n=91) |
| Proteus mirabilis | Imipenem | 78% (68% to 85%, n=89) |
| Proteus mirabilis | Meropenem | 88% (80% to 93%, n=91) |
| Proteus mirabilis | Nitrofurantoin | 2% (0% to 12%, n=43) |
| Proteus mirabilis | Piperacillin-tazobactam | 75% (65% to 83%, n=89) |
| Proteus mirabilis | Trimethoprim-sulfamethoxazole | 23% (15% to 32%, n=92) |
| Pseudomonas aeruginosa | Amikacin | 70% (62% to 77%, n=137) |
| Pseudomonas aeruginosa | Cefepime | 34% (27% to 43%, n=137) |
| Pseudomonas aeruginosa | Ceftazidime | 22% (16% to 30%, n=136) |
| Pseudomonas aeruginosa | Ciprofloxacin | 41% (33% to 49%, n=138) |
| Pseudomonas aeruginosa | Gentamicin | 36% (28% to 45%, n=130) |
| Pseudomonas aeruginosa | Imipenem | 54% (46% to 63%, n=134) |
| Pseudomonas aeruginosa | Meropenem | 61% (52% to 68%, n=140) |
| Pseudomonas aeruginosa | Piperacillin-tazobactam | 50% (42% to 58%, n=140) |
| Salmonella Typhi | Amoxicillin-clavulanate | 41% (28% to 55%, n=49) |
| Salmonella Typhi | Ampicillin | 12% (6% to 24%, n=50) |
| Salmonella Typhi | Azithromycin | 74% (60% to 84%, n=50) |
| Salmonella Typhi | Cefepime | 83% (70% to 91%, n=48) |
| Salmonella Typhi | Ceftazidime | 82% (69% to 90%, n=49) |
| Salmonella Typhi | Ceftriaxone | 69% (56% to 80%, n=52) |
| Salmonella Typhi | Ciprofloxacin | 41% (28% to 56%, n=46) |
| Salmonella Typhi | Imipenem | 90% (79% to 96%, n=51) |
| Salmonella Typhi | Meropenem | 88% (77% to 94%, n=51) |
| Salmonella Typhi | Trimethoprim-sulfamethoxazole | 17% (9% to 30%, n=48) |
| Staphylococcus aureus | Cefoxitin (MRSA screen) | 39% (33% to 44%, n=295) |
| Staphylococcus aureus | Ciprofloxacin | 43% (37% to 49%, n=278) |
| Staphylococcus aureus | Clindamycin | 54% (48% to 60%, n=280) |
| Staphylococcus aureus | Erythromycin | 36% (30% to 41%, n=283) |
| Staphylococcus aureus | Gentamicin | 52% (46% to 57%, n=285) |
| Staphylococcus aureus | Linezolid | 92% (89% to 95%, n=276) |
| Staphylococcus aureus | Nitrofurantoin | 94% (83% to 98%, n=49) |
| Staphylococcus aureus | Penicillin | 5% (3% to 8%, n=286) |
| Staphylococcus aureus | Tetracycline | 40% (34% to 46%, n=277) |
| Staphylococcus aureus | Trimethoprim-sulfamethoxazole | 32% (27% to 38%, n=279) |
| Staphylococcus aureus | Vancomycin | 89% (85% to 93%, n=276) |

</details>
