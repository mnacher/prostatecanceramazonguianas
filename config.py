"""Configuration for the prostate-cancer pipeline (MS 2086329, Frontiers in Urology).

Edit the paths below if the input files are moved. Every other script reads them from here.
"""
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- input folders
# Set the environment variables PROSTATE_DOWNLOADS and PROSTATE_DATA to run elsewhere.
DOWNLOADS = Path(os.environ.get("PROSTATE_DOWNLOADS", r"C:\Users\InsermLAP001\Downloads"))
DATA = Path(os.environ.get("PROSTATE_DATA", r"C:\Users\InsermLAP001\data"))          # CepiDc open-data exports (read only)

# GBD 2023 (IHME GBD Compare), prostate cancer, male, age-standardized rates per 100,000
GBD_MALE_14 = {   # 14 locations (13 Amazonian/Guianese + France)
    "Deaths": DOWNLOADS / "GBD cancer amazon" / "deathprostate.csv",
    "DALYs": DOWNLOADS / "GBD cancer amazon" / "dalysprostate.csv",
    "YLDs": DOWNLOADS / "GBD cancer amazon" / "yldprostate.csv",
    "YLLs": DOWNLOADS / "GBD cancer amazon" / "yllmaleprostate.csv",
}
GBD_MALE_4 = {    # France, Maranhão, Mato Grosso, Peru
    "Deaths": DOWNLOADS / "data" / "GBD2023_ProstateCancer_Deaths-Rate_Male_Agestd_France-Maranhao-MatoGrosso-Peru_1990-2023.csv",
    "DALYs": DOWNLOADS / "data" / "GBD2023_ProstateCancer_Dalys-Rate_Male_Agestd_France-Maranhao-MatoGrosso-Peru_1990-2023.csv",
    "YLDs": DOWNLOADS / "data" / "GBD2023_ProstateCancer_Ylds-Rate_Male_Agestd_France-Maranhao-MatoGrosso-Peru_1990-2023.csv",
    "YLLs": DOWNLOADS / "data" / "GBD2023_ProstateCancer_Ylls-Rate_Male_Agestd_Maranhao-MatoGrosso-Peru_1990-2023.csv",
}
GBD_INCIDENCE = DOWNLOADS / "data" / "GBD2023_ProstateCancer_Incidence-Rate_Male_Agestd_Amazonia17locations_1990-2023.csv"
GBD_PREVALENCE = DOWNLOADS / "data" / "GBD2023_ProstateCancer_Prevalence-Rate_Male_Agestd_Amazonia17locations_1990-2023.csv"

# CepiDc-Inserm, underlying cause of death, counts by 10-year age group, sex and cause (European Short List)
CEPIDC_UNDER75 = {   # ages <1 to 65-74
    "metro": DATA / "CepiDc_Deces_CauseInitiale_Effectifs_FranceMetro_2001-2024.xlsx",
    "antilles_guyane": DATA / "CepiDc_Deces_CauseInitiale_Effectifs_RegGuadeloupe-Martinique-Guyane_2001-2024.xlsx",
    "reunion_mayotte": DATA / "CepiDc_Deces_CauseInitiale_Effectifs_RegLaReunion-Mayotte_2001-2024.xlsx",
}
CEPIDC_65PLUS = {    # ages 65-74 to 95+
    "metro": DATA / "CepiDc_Deces_ToutesCauses-66postes-ListeEuropeenne_Classes65plus_H-F_FranceMetro_2001-2024.xlsx",
    "drom": DATA / "CepiDc_Deces_ToutesCauses-66postes-ListeEuropeenne_Classes65plus_H-F_DROM5-Guad-Mart-Guya-Reun-Mayo_2001-2024.xlsx",
}
# CepiDc published age-standardized rates (European 2013 standard), 23 cancer sites, French Guiana
CEPIDC_PUBLISHED_ESP = DATA / "CepiDc_TauxStdAgeSexe-ESP2013_TumeursMalignes-23localisations_TousAges_H-F-DeuxSexes_Guyane_2001-2024.xlsx"

# INSEE population estimates at 1 January, by department, sex and 5-year age group
INSEE_POP = DOWNLOADS / "estim-pop-dep-sexe-aq-1975-2026.xlsx"

# ---------------------------------------------------------------- analysis settings
PROSTATE = "2.1.14"
OTHER_SITES = {"Lung": "2.1.8", "Colorectal": "2.1.4", "Pancreas": "2.1.6", "Stomach": "2.1.3", "Liver": "2.1.5"}
ILL_DEFINED = "16."          # chapter 16, symptoms and ill-defined conditions (16.2 and 16.3 among adults)
YEARS = range(2001, 2025)
PERIODS = {"2001–2005": (2001, 2005), "2006–2010": (2006, 2010), "2011–2015": (2011, 2015),
           "2016–2020": (2016, 2020), "2019–2023": (2019, 2023), "2021–2024": (2021, 2024)}
MAIN = (2019, 2023)

AGES = ["0-24", "25-34", "35-44", "45-54", "55-64", "65-74", "75-84", "85-94", "95+"]
CEPIDC_AGE = {"< 1": "0-24", "1-24": "0-24", "25-34": "25-34", "35-44": "35-44", "45-54": "45-54", "55-64": "55-64",
              "65-74": "65-74", "75-84": "75-84", "85-94": "85-94", "95p": "95+"}
# 5-year INSEE groups (index 0 = 0-4 ... 19 = 95+) -> 9 analysis groups
INSEE_TO_AGE = ["0-24"] * 5 + ["25-34"] * 2 + ["35-44"] * 2 + ["45-54"] * 2 + ["55-64"] * 2 + ["65-74"] * 2 + \
               ["75-84"] * 2 + ["85-94"] * 2 + ["95+"]

# Standard populations aggregated to the 9 groups
WHO_WORLD = [42840, 15540, 13740, 11410, 8270, 5170, 2430, 590, 45]          # WHO world standard 2000-2025
ESP2013 = [27500, 12500, 14000, 14000, 12500, 10500, 6500, 2300, 200]       # European standard population 2013
SEGI = [48000, 14000, 12000, 11000, 8000, 5000, 1500, 500, 0]              # Segi world (85+ put in 85-94)
STANDARDS = {"WHO world": WHO_WORLD, "European 2013": ESP2013, "Segi": SEGI}

# GBD reference life table (GBD 2019), remaining life expectancy at exact age; used for YLLs
GBD_REF_LE = {0: 88.87, 1: 88.00, 5: 84.03, 10: 79.05, 15: 74.07, 20: 69.11, 25: 64.15, 30: 59.20, 35: 54.25,
              40: 49.32, 45: 44.43, 50: 39.63, 55: 34.91, 60: 30.25, 65: 25.68, 70: 21.29, 75: 17.10,
              80: 13.24, 85: 9.99, 90: 7.53, 95: 5.74}
AGE_MID = {"0-24": 12.5, "25-34": 30, "35-44": 40, "45-54": 50, "55-64": 60, "65-74": 70, "75-84": 80,
           "85-94": 90, "95+": 97.5}

# Published French Guiana registry figures used in the text (not recomputed)
REGISTRY = {"2010-2014 incidence (world std)": 94.4, "2010-2014 mortality (world std)": 16.9,
            "2021 cases": 70, "2021 incidence (world std)": 64.4, "2021 incidence 95% CI": (49.1, 79.8)}

LOCATION_ORDER_NAMES = {"Venezuela (Bolivarian Republic of)": "Venezuela", "Bolivia (Plurinational State of)": "Bolivia"}
BRAZIL_STATES = ["Acre", "Amapá", "Amazonas", "Maranhão", "Mato Grosso", "Pará", "Rondônia", "Roraima", "Tocantins"]
