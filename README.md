# Prostate-cancer mortality in French Guiana — analysis pipeline

Manuscript 2086329, *Frontiers in Urology*: "Prostate-cancer mortality in French Guiana: comparisons with France
and with countries and Brazilian states of the Amazon region".

This pipeline rebuilds every number, table and figure of the manuscript from the raw downloads. It needs
Python 3.9+ with `pandas`, `numpy`, `scipy`, `statsmodels`, `matplotlib` and `openpyxl`.

```
pip install -r requirements.txt
python run_all.py
```

All outputs are written to `outputs/`. Input paths are set in `config.py`; on another computer, set the
environment variables `PROSTATE_DOWNLOADS` (folder holding the GBD and INSEE files) and `PROSTATE_DATA`
(folder holding the CepiDc exports). The raw downloads are not in this repository; `outputs/` holds the
results of the last run, including the derived GBD table (`gbd_long.csv`).

## Inputs (not redistributed; see Data availability)

| Source | File(s) | Content |
|---|---|---|
| GBD 2023, IHME GBD Compare | `GBD cancer amazon/deathprostate.csv`, `dalysprostate.csv`, `yldprostate.csv`, `yllmaleprostate.csv`; `data/GBD2023_ProstateCancer_*_Male_*` | Age-standardized deaths, DALYs, YLDs, YLLs, incidence and prevalence per 100,000 men, 1990–2023, 17 locations, with 95% UIs |
| CepiDc-Inserm open data | `CepiDc_Deces_CauseInitiale_Effectifs_*` (ages <1 to 65–74) and `CepiDc_Deces_ToutesCauses-66postes-ListeEuropeenne_Classes65plus_*` (65–74 to 95+) | Underlying-cause deaths by year, sex, 10-year age group and European Short List cause, mainland France and the five overseas regions, 2001–2024 |
| CepiDc-Inserm open data | `CepiDc_TauxStdAgeSexe-ESP2013_TumeursMalignes-23localisations_*_Guyane_*` | Published European-standard rates for 23 cancer sites, French Guiana (validation and site ranking) |
| INSEE | `estim-pop-dep-sexe-aq-1975-2026.xlsx` | Population at 1 January by department, sex and 5-year age group |

## Steps

| Script | What it does | Main outputs |
|---|---|---|
| `01_gbd.py` | Reads the GBD exports, checks YLL + YLD = DALY, computes Table 1 (1990, 2023, % change, annual change, ratio to France) and 2019–2023 means (deaths, DALYs, YLL share, incidence, mortality-to-incidence ratio). UIs are not averaged over years. | `gbd_long.csv`, `table1_gbd_change.csv`, `gbd_2019_2023_means.csv` |
| `02_cepidc_french_guiana.py` | Prostate-cancer deaths (C61, European Short List 2.1.14) among men in French Guiana and in France (mainland + 5 overseas departments). Person-years = mean of the 1 January populations of y and y+1. Directly standardized rates (WHO world, European 2013, Segi) in nine age groups (0–24, 25–34 … 85–94, 95+), Fay–Feuer 95% CIs; 5-year periods; age-adjusted Poisson trend 2001–2024 (log person-years offset, Pearson dispersion); validation against CepiDc's published European-standard rates; age distribution of deaths. | `fg_annual_rates.csv`, `period_rates.csv`, `trend_poisson.txt`, `validation_esp2013.csv`, `age_distribution.csv` |
| `03_other_sites.py` | Rates for lung, colorectum, pancreas, stomach and liver (chosen beforehand), and ranking of all 22 specified sites from CepiDc's published rates. | `sites_2019_2023.csv`, `sites_ranking_published_esp.csv` |
| `04_gbd_scale.py` | French Guiana's 2019–2023 ratio to France (both CepiDc, WHO world standard) applied to the GBD France 2019–2023 mean; 95% interval from French Guiana's Fay–Feuer CI; YLLs with the GBD reference life table. Sensitivity analysis: ill-defined deaths (chapter 16) redistributed proportionally to the other causes within each age group in **both** territories, which adjusts for French Guiana's excess only (GBD France already redistributes France's ill-defined deaths). The French-Guiana-only variant is also printed, to show the double counting it would introduce. | `gbd_scale.csv`, `ill_defined_by_age.csv`, `gbd_frame_with_french_guiana.csv` |
| `05_figures.py` | Figures 1–3. | `figure1_gbd_trends.png`, `figure2_french_guiana.png`, `figure3_gbd_frame.png` |
| `99_check_manuscript.py` | Compares the pipeline with the values printed in the manuscript. | `check_against_manuscript.csv` |

The regional maps (Figures 4 and 5) were drawn from `gbd_frame_with_french_guiana.csv` and
`gbd_2019_2023_means.csv` with Natural Earth boundaries and are not part of this script set.

## Notes

- CepiDc files list chapters and sub-chapters together; only the most detailed categories are summed (`lib._leaf_codes`), so no death is counted twice.
- Ages 65–74 are taken from the 65+ files; the under-75 files supply ages <1 to 55–64.
- Person-years for 2024 use the INSEE estimate at 1 January 2025.
- Registry incidence (94.4 per 100,000 men in 2010–2014; 70 cases and 64.4 in 2021) is quoted from the registry reports and not recomputed.

## Agreement with the manuscript

`outputs/check_against_manuscript.csv` compares the pipeline with the printed values. Counts, GBD values, Table 1,
period rates, the trend and the validation match. The French Guiana rate for 2019–2023 is 20.2 per 100,000 men
(20.0 in the manuscript) and its GBD-scale estimate 33.6 (33.3), because person-years here come from INSEE
estimates for every year, whereas part of the manuscript's person-years were back-calculated from CepiDc crude
rates; the YLL rate (296 against 291) also depends on the reference life table in `config.py`.

## Data sources and citation

GBD: Institute for Health Metrics and Evaluation (IHME). GBD Compare. Seattle, WA: IHME, University of Washington,
2025 (GBD 2023). CepiDc-Inserm open data on medical causes of death. INSEE population estimates. Use of GBD data
is subject to IHME's terms (https://www.healthdata.org/about/terms-and-conditions).
