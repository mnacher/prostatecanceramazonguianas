"""Step 3. Prostate cancer among cancer deaths in men, French Guiana, 2019–2023.

(a) Five other sites chosen beforehand (lung, colorectum, pancreas, stomach, liver), WHO world standard, Fay–Feuer CI (Figure 2B).
(b) Check: ranking of all 22 specified sites from CepiDc's published European-standard rates.
Outputs: sites_2019_2023.csv, sites_ranking_published_esp.csv
"""
import pandas as pd
import config as C
from lib import code_deaths, person_years, dsr

py = person_years("Guyane", C.MAIN).sum()
rows = []
for name, code in {"Prostate": C.PROSTATE, **C.OTHER_SITES}.items():
    d = code_deaths("Guyane", code, C.MAIN)
    rate, lo, hi = dsr(d, py, C.WHO_WORLD)
    rows.append((name, code, int(d.sum()), rate, lo, hi))
s = pd.DataFrame(rows, columns=["site", "code", "deaths", "rate", "lo", "hi"]).sort_values("rate", ascending=False)
s.round(2).to_csv(C.OUT / "sites_2019_2023.csv", index=False)
print(s.round(1).to_string(index=False))

pub = pd.read_excel(C.CEPIDC_PUBLISHED_ESP, sheet_name="Données")
pub = pub[(pub.sexe == "Hommes") & pub.annee_de_deces.between(*C.MAIN)]
r = pub.groupby("cause_initiale_de_deces").valeur.mean().sort_values(ascending=False)
r = r[~r.index.str.startswith(("2.1 ", "2.1.22"))]         # all cancers, and 'other malignant neoplasms'
r.round(1).to_csv(C.OUT / "sites_ranking_published_esp.csv", header=["mean_ESP2013_rate_2019_2023"])
print(r.round(1).head(10).to_string())
