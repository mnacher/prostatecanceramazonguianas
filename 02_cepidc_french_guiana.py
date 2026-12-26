"""Step 2. Prostate-cancer mortality among men in French Guiana and France, CepiDc deaths and INSEE person-years.

Outputs: fg_annual_rates.csv, period_rates.csv, trend_poisson.txt, validation_esp2013.csv, age_distribution.csv
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
import config as C
from lib import deaths_by_year_age, person_years, dsr

Y = (C.YEARS.start, C.YEARS.stop - 1)
D = {r: deaths_by_year_age(r, C.PROSTATE, Y) for r in ("Guyane", "France")}
PY = {r: person_years(r, Y) for r in ("Guyane", "France")}
print("French Guiana prostate deaths 2001-2024:", int(D["Guyane"].values.sum()),
      "| 2019-2023:", int(D["Guyane"].loc[2019:2023].values.sum()))

# annual rates
ann = []
for y in range(Y[0], Y[1] + 1):
    for r in ("Guyane", "France"):
        for s, w in C.STANDARDS.items():
            rate, lo, hi = dsr(D[r].loc[y], PY[r].loc[y], w)
            ann.append((r, y, s, D[r].loc[y].sum(), rate, lo, hi))
ann = pd.DataFrame(ann, columns=["region", "year", "standard", "deaths", "rate", "lo", "hi"])
ann.round(3).to_csv(C.OUT / "fg_annual_rates.csv", index=False)

# period rates
per = []
for name, (a, b) in C.PERIODS.items():
    for r in ("Guyane", "France"):
        d = D[r].loc[a:b].sum(); n = PY[r].loc[a:b].sum()
        for s, w in C.STANDARDS.items():
            rate, lo, hi = dsr(d, n, w)
            per.append((r, name, s, d.sum(), rate, lo, hi))
per = pd.DataFrame(per, columns=["region", "period", "standard", "deaths", "rate", "lo", "hi"])
per.round(2).to_csv(C.OUT / "period_rates.csv", index=False)
print(per[per.standard == "WHO world"].round(1).to_string(index=False))

# trend: Poisson, deaths ~ age + year, offset log person-years, 2001-2024
long = D["Guyane"].stack().rename("deaths").reset_index().rename(columns={"level_0": "year"})
long.columns = ["year", "age", "deaths"]
long["py"] = PY["Guyane"].stack().values
long = long[long.py > 0]
m = smf.glm("deaths ~ age + year", data=long, family=sm.families.Poisson(), offset=np.log(long.py)).fit()
disp = m.pearson_chi2 / m.df_resid
scale = max(1.0, disp)
b, se = m.params["year"], m.bse["year"] * np.sqrt(scale)
apc = (np.exp(b) - 1) * 100; lo = (np.exp(b - 1.96 * se) - 1) * 100; hi = (np.exp(b + 1.96 * se) - 1) * 100
from scipy import stats
p = 2 * stats.norm.sf(abs(b / se))
txt = f"Age-adjusted annual change 2001-2024: {apc:.2f}% (95% CI {lo:.2f} to {hi:.2f}); p = {p:.3f}; Pearson dispersion {disp:.2f}"
print(txt); (C.OUT / "trend_poisson.txt").write_text(txt + "\n")
pd.Series({"apc": apc, "lo": lo, "hi": hi, "p": p, "dispersion": disp}).to_csv(C.OUT / "trend_poisson.csv", header=["value"])

# validation against CepiDc published European-standard rates (men)
pub = pd.read_excel(C.CEPIDC_PUBLISHED_ESP, sheet_name="Données")
pub = pub[(pub.sexe == "Hommes") & pub.cause_initiale_de_deces.str.startswith(C.PROSTATE + " ")]
pub = pub.set_index("annee_de_deces").valeur
ours = ann[(ann.region == "Guyane") & (ann.standard == "European 2013")].set_index("year").rate
v = pd.DataFrame({"published": pub, "rebuilt": ours}).dropna()
v.round(2).to_csv(C.OUT / "validation_esp2013.csv")
print(f"Validation (European 2013, men, {len(v)} years): r = {v.corr().iloc[0,1]:.2f}; mean absolute difference "
      f"{(v.rebuilt - v.published).abs().mean():.1f} for a mean published rate of {v.published.mean():.1f}")

# age distribution of deaths
ad = D["Guyane"].loc[2015:2024].sum()
young = ad[["0-24", "25-34", "35-44", "45-54", "55-64"]].sum(); old = ad[["75-84", "85-94", "95+"]].sum()
pd.DataFrame({"deaths_2015_2024": ad}).to_csv(C.OUT / "age_distribution.csv")
print(f"2015-2024: {int(young)} of {int(ad.sum())} deaths before 65 ({young/ad.sum():.0%}); "
      f"{int(old)} at 75 or older ({old/ad.sum():.0%})")
