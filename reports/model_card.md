# Model card: ceftriaxone resistance risk

> **SYNTHETIC PRACTICE DATA. NOT REAL PATIENTS. NOT FOR CLINICAL USE.** We wrote the rules that generated this data. A model that finds those rules has learned nothing about Kaduna.

## What it is for

Practice. It shows the team how to build, test and explain a small model. The question: for an Enterobacterales infection, how likely is it to resist ceftriaxone, using only what a doctor knows before the laboratory result?

## Never use it for

- Choosing or refusing treatment for any patient.
- Any claim about a real hospital, ward or patient group.
- Any organism outside Enterobacterales or any drug except ceftriaxone.

## Data used

5,632 synthetic isolates tested against ceftriaxone. Trained on 4,085 from 2020 to 2024 and judged on 1,547 from 2025 to August 2026, because in real life a model has to predict the future. Facts used: `ward`, `specimen`, `age_years`, `sex`, `prior_antibiotic_use`, `hospital_code`. Missing ages were filled with the middle age of the training years.

These columns were not used, because each one peeks at the answer:

- `empiric_active`: says whether the first drug worked, which is read from the test result itself.
- `esbl_screen`: a laboratory finding made after the bacterium is grown, and it nearly decides ceftriaxone resistance.
- `carbapenemase_screen`: a laboratory finding from the same work-up, not known at the bedside.
- `mdr_flag`: worked out from the full panel, which includes the ceftriaxone result.
- `n_classes_nonsusceptible`: counted from the full panel, which includes the ceftriaxone result.
- `outcome`: known only after treatment, sometimes weeks later.
- `length_of_stay_days`: known only when the patient leaves.

## How well it did

| On the 1,547 later isolates | Right |
|---|---|
| Model | 59.7% (95% CI 57.3% to 62.1%, 924 of 1,547) |
| Lazy guess, always the more common answer | 60.0% (95% CI 57.5% to 62.4%, 928 of 1,547) |

The model does not beat the lazy guess (it got 4 fewer right). That is a real result: with these six facts, it adds nothing to a yes or no decision. The AUC is 0.58, where 0.5 is a coin toss and 1.0 is perfect, so its ability to sort high risk from low risk is barely better than a coin toss. The Brier score, where lower is better, is 0.238 against 0.242 for giving everyone the same average risk.

**Can its percentages be trusted?** Not fully. In at least one band the predicted and actual shares differ by 5 points or more.

| Predicted risk | Isolates | Average predicted | Really resistant |
|---|---|---|---|
| under 40% | 109 | 34.2% | 41.3% (95% CI 32.5% to 50.7%, 45 of 109) |
| 40 to 70% | 1398 | 56.8% | 60.9% (95% CI 58.4% to 63.5%, 852 of 1,398) |
| over 70% | 40 | 72.4% | 77.5% (95% CI 62.5% to 87.7%, 31 of 40) |

**What moves the prediction most**

- ward = Outpatient lowers the predicted risk, compared with ward = ICU.
- specimen = Stool lowers the predicted risk, compared with specimen = Blood.
- ward = O&G lowers the predicted risk, compared with ward = ICU.

<details><summary>All coefficients</summary>

| Feature | Coefficient (log odds) |
|---|---|
| ward_Outpatient | -0.935 |
| specimen_Stool | -0.578 |
| ward_O&G | -0.552 |
| ward_Paediatrics | -0.455 |
| ward_Surgical | -0.323 |
| specimen_CSF | +0.310 |
| prior_antibiotic_use_Yes | +0.290 |
| ward_Medical | -0.284 |
| hospital_code_HOSP-D | -0.233 |
| specimen_Urine | +0.148 |
| specimen_Sputum | +0.133 |
| specimen_Ear swab | +0.105 |
| hospital_code_HOSP-B | -0.094 |
| specimen_High vaginal swab | +0.069 |
| hospital_code_HOSP-C | -0.057 |
| specimen_Wound swab | -0.042 |
| prior_antibiotic_use_Unknown | -0.023 |
| sex_M | -0.019 |
| ward_Neonatal | -0.015 |
| age_years | +0.002 |

Each is the change in log odds for that group against the reference group: ICU, blood, female, no recent antibiotics, HOSP-A. Age is per year.

</details>

## Where it fails

- It does not know the organism, so it treats very different bacteria alike.
- It has never seen a new hospital, ward or drug, and it will not notice if resistance shifts.
- A missing age is treated as an average age.
- Fewer than 30 isolates in a group means the figure for that group is not reliable.

## Warning: trained on synthetic data

The patients are invented. Nothing here is evidence about Kaduna, and the model must be rebuilt and checked by clinicians before it touches real data.

## Did a wrong first antibiotic go with more deaths?

Among inpatients whose first antibiotic was tested:

- It did not work: 17.9% (95% CI 16.5% to 19.4%, 503 of 2,808) died.
- It worked: 10.7% (95% CI 9.3% to 12.3%, 170 of 1,587) died.

The same comparison inside each ward:

| Ward | First drug did not work | First drug worked | Gap, points |
|---|---|---|---|
| ICU | 59.1% (50.4% to 67.2%, 75 of 127) | 32.6% (23.6% to 43.0%, 28 of 86) | +26.5 |
| Medical | 18.7% (16.1% to 21.8%, 134 of 715) | 7.4% (5.2% to 10.3%, 31 of 421) | +11.4 |
| Neonatal | 35.4% (31.3% to 39.7%, 175 of 495) | 23.5% (19.2% to 28.6%, 73 of 310) | +11.8 |
| O&G | 2.3% (1.3% to 4.1%, 11 of 480) | 2.4% (0.8% to 6.8%, 3 of 126) | -0.1 |
| Paediatrics | 13.1% (10.6% to 16.1%, 74 of 565) | 6.4% (4.4% to 9.3%, 26 of 404) | +6.7 |
| Surgical | 8.0% (5.8% to 10.9%, 34 of 426) | 3.8% (2.0% to 7.0%, 9 of 240) | +4.2 |

Overall the gap is 7.2 points. Inside the wards it runs from -0.1 to +26.5. It is above 2 points in 5 of 6 wards, so the mix of wards does not explain all of it.

**These two things go together. This does not show that one causes the other.** Sicker patients are more likely to carry resistant bacteria, more likely to get a first drug that fails, and more likely to die whatever the drug. Comparing inside wards removes only part of that.

---
Run 2026-12-30 06:26 +0100, data Kaduna_AMR_Clean_Handoff_v2.xlsx (752df992ee17).
