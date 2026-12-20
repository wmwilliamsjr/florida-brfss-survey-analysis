# Who in Florida Skips the Doctor Because of Cost?
**A design-based analysis of the CDC's 2025 Behavioral Risk Factor Surveillance System (BRFSS), with a hospital patient-experience lens from CMS HCAHPS**

![Dashboard](reports/figures/dashboard.png)

## The question
How many Florida adults could not see a doctor in the past year because of cost, who are they, and which factors still matter once everything else is held equal?

## Headline
**13.7% of Florida adults (95% CI 12.5–14.9), about 2.65 million people, could not see a doctor in the past year because of cost.**

- ✅ **Validated against CDC:** CDC's BRFSS Prevalence & Trends tool reports the same estimate for Florida 2025: **13.7% (12.5–14.9)**, with identical counts (1,465 yes / 11,941 no). A second measure, fair/poor health, also matched (**19.9%**).
- **Not a one-year blip:** Florida's rate has held at 13–14% every year from 2022 to 2025 (CDC), with overlapping confidence intervals.

## Key findings
1. **Uninsured adults are hit hardest.** 45.2% (39.4–51.1) skipped a doctor because of cost, about 791,000 people. After adjustment, the uninsured had **4.0× the odds** (95% CI 2.7–6.0) of employer-insured adults.
2. **Most people who skip care are insured, and income and age explain why.** About 1.6 million of the ~2.4 million affected adults with a known insurance type had coverage. After adjusting for income and age, Medicaid and self-purchased plans were no different from employer plans. Adults earning under $25k had **3.9× the odds** (2.4–6.3) of those earning $100k+, and adults 35–49 had **3.5×** (2.0–6.1) the odds of adults 65+.
3. **The sickest skip care more.** Adults with 2+ chronic conditions had **3.2× the odds** (2.2–4.8) of those with none, even at the same income, age and insurance.
4. **Hospital lens (CMS HCAHPS):** Florida trails the national average on every patient-experience measure studied. Medicines communication is the weakest (58% vs 62% national) and is strongly linked to overall hospital rating across 166 Florida hospitals (Spearman ρ = 0.77).

| Cost barrier by insurance (weighted, 95% CI) | Adjusted odds ratios |
|---|---|
| ![By insurance](reports/figures/cost_by_insurance.png) | ![Odds ratios](reports/figures/odds_ratios.png) |

## Data
| Source | What | Rows used |
|---|---|---|
| [CDC BRFSS 2025](https://www.cdc.gov/brfss/annual_data/annual_2025.html) (SAS transport file) | National phone survey of adults | 13,458 Florida respondents (of 356,158 nationally) |
| [CMS HCAHPS – Hospital, National, State](https://data.cms.gov/provider-data/) | Hospital patient-experience scores | 191 Florida hospitals (175 with scores) |

Raw data files are not committed (see `.gitignore`); the steps below download and rebuild everything.

## Method
BRFSS is not a simple random sample, so every estimate uses the survey design:

- **Weights (`_LLCPWT`):** each respondent represents a number of Florida adults. Florida respondents were 49.8% age 65+, but seniors are only 28.0% of Florida adults, so unweighted results understate the cost barrier (10.9% unweighted vs 13.7% weighted).
- **Strata (`_STSTR`) and PSUs (`_PSU`):** used for design-based standard errors.
- **Taylor linearization:** I wrote the variance estimator myself (`src/survey.py`) and unit-tested it against hand-calculated answers. Its confidence interval matched CDC's to one decimal.
- **Domain estimation:** subgroup estimates keep every row and zero-weight people outside the group, rather than deleting rows, so standard errors stay honest.
- **Design effect:** 4.28, of which 3.87 comes from unequal weights alone (1 + CV²). Effective sample size ≈ 3,100.
- **Recoding:** don't know (7/77), refused (9/99) and not asked (blank) become missing, never numbers. PRIMINS2 = 88 ("no coverage") is kept as a real answer. Missing income (23.0%) is kept as its own group.
- **Regression:** survey-weighted logistic regression with linearized (sandwich) standard errors. The unweighted model overstated the age effects by about 2×.
- **Reliability:** estimates with n < 50 or relative SE ≥ 30% are suppressed (none were in this analysis).

## Limitations
- **Self-reported, cross-sectional phone survey:** results show associations, not causes.
- **Response rate:** Florida's 2025 weighted response rate (AAPOR RR4) was 42.1%, vs a 43.3% median across states (CDC 2025 response-rate table). Weights adjust for known demographics but cannot fully correct nonresponse.
- **Item nonresponse:** 52 of 13,458 respondents (0.4%) answered don't know/refused to the cost question. Treating all of them as "yes" or all as "no" gives 13.60%–14.02%, so the headline is not sensitive to this.
- **Complete-case regression:** 1,642 of 13,406 respondents (12.2%) were dropped for missing covariates, mostly insurance type (5.7%) and race/ethnicity (3.0%).
- **Optional module not fielded:** Florida did not use the Social Determinants of Health module in 2025 (bills, food, transportation are 100% blank), so those are not analyzed.
- **Questionnaire timing:** Florida interviewed in all 12 months with one questionnaire version per phone type. Quarterly estimates ranged 11.9%–16.8% with overlapping CIs, so the 2025 questionnaire transition does not measurably affect the cost question.
- **Rural oversampling:** rural counties are 13.9% of respondents but 1.2% of the weighted population. Rural vs urban rates overlap, so no difference is claimed.
- **Two lenses, not one cause:** BRFSS (people) and HCAHPS (hospitals) are different surveys of different people. HCAHPS scores are already aggregated and case-mix adjusted by CMS, so no respondent weights apply. The medicines–rating link (ρ = 0.77) is an association; well-run hospitals likely do both.

## How to run
```bash
git clone https://github.com/wmwilliamsjr/florida-brfss-survey-analysis.git
cd florida-brfss-survey-analysis
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python -m pytest -q             # 7 tests
```
1. Download the **2025 BRFSS SAS Transport file** from the [CDC 2025 data page](https://www.cdc.gov/brfss/annual_data/annual_2025.html), unzip, and save it as `data/LLCP2025.XPT`.
2. Build the Florida file: `python -m src.load data/LLCP2025.XPT`. This should print `Florida rows: 13,458`.
3. Run the notebooks in order: `01_explore` → `02_headline` → `03_subgroups` → `04_model` → `05_hcahps`. For notebook 05, download `HCAHPS-Hospital.csv`, `HCAHPS-National.csv` and `HCAHPS-State.csv` from the CMS Provider Data Catalog into `data/`.
4. The dashboard is `reports/florida_brfss_dashboard.pbix` (Power BI Desktop).

## Repository
```
src/        load.py (read + keep Florida) · recode.py (survey codes → variables) · survey.py (estimator, domains, logistic) · hcahps.py
tests/      make_fake.py · test_recode.py · test_survey.py
notebooks/  01_explore · 02_headline · 03_subgroups · 04_model · 05_hcahps
reports/    tables/ (CSV results) · figures/ (PNG charts) · florida_brfss_dashboard.pbix
```

## About me
I'm Wendell Williams, a Certified Pharmacy Technician with over a decade in hospital and oncology pharmacy, including drug-shortage forecasting at Tallahassee Memorial HealthCare. I'm finishing a BS in Data Analytics at SNHU and building a healthcare data portfolio. I've seen patients skip care because of cost and leave the hospital unsure about their medications; this project puts numbers on both.

[LinkedIn](https://www.linkedin.com/in/wendell-williams-jr-a530573a7/) · [GitHub](https://github.com/wmwilliamsjr)

---
*Data: CDC Behavioral Risk Factor Surveillance System 2025; CMS Hospital Consumer Assessment of Healthcare Providers and Systems. This is an independent analysis, not an official CDC or CMS product.*