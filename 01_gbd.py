"""Step 1. GBD 2023 prostate-cancer estimates for the 17 locations (men, age-standardized).

Outputs: gbd_long.csv, table1_gbd_change.csv, gbd_2019_2023_means.csv
"""
import pandas as pd
import config as C
from lib import tidy_gbd

rows = []
for measure in ("Deaths", "DALYs", "YLDs", "YLLs"):
    a = tidy_gbd(C.GBD_MALE_14[measure])
    b = tidy_gbd(C.GBD_MALE_4[measure])
    b = b[~b.location.isin(a.location)]           # France comes from the 14-location file when present
    g = pd.concat([a, b]); g["measure"] = measure
    rows.append(g)
for measure, path in (("Incidence", C.GBD_INCIDENCE), ("Prevalence", C.GBD_PREVALENCE)):
    g = tidy_gbd(path); g["measure"] = measure; rows.append(g)
gbd = pd.concat(rows)
assert set(gbd.Sex.unique()) == {"Male"}, gbd.Sex.unique()
gbd.to_csv(C.OUT / "gbd_long.csv", index=False)

locs = sorted(gbd[gbd.measure == "Deaths"].location.unique())
print(len(locs), "locations with deaths:", locs)

# Checks: YLL + YLD = DALY
w = gbd.pivot_table(index=["location", "year"], columns="measure", values="val")
chk = (w["YLLs"] + w["YLDs"] - w["DALYs"]).abs().dropna()
print("max |YLL+YLD-DALY| =", round(chk.max(), 3), "over", len(chk), "location-years")

# Table 1: deaths 1990 and 2023, change, annual change, ratio to France
d = w["Deaths"].unstack("year")
fr = d.loc["France"]
t1 = pd.DataFrame({"1990": d[1990], "2023": d[2023]})
t1["change_pct"] = (t1["2023"] / t1["1990"] - 1) * 100
t1["annual_change_pct"] = ((t1["2023"] / t1["1990"]) ** (1 / 33) - 1) * 100
t1["ratio_FR_1990"] = t1["1990"] / fr[1990]
t1["ratio_FR_2023"] = t1["2023"] / fr[2023]
t1 = t1.sort_values("2023", ascending=False)
t1.round(1).to_csv(C.OUT / "table1_gbd_change.csv")
print(t1.round(1).to_string())

# 2019–2023 means (UIs are not averaged: see Methods)
m = gbd[gbd.year.between(*C.MAIN)].groupby(["location", "measure"]).val.mean().unstack("measure")
m["YLL_share_of_DALY_pct"] = m["YLLs"] / m["DALYs"] * 100
m["deaths_to_incidence"] = m["Deaths"] / m["Incidence"]
m = m.sort_values("Deaths")
m.round(2).to_csv(C.OUT / "gbd_2019_2023_means.csv")
print(m.round(1).to_string())
inc = gbd[gbd.measure == "Incidence"].pivot_table(index="location", columns="year", values="val")
print("Incidence change 1990-2023 (%):", ((inc[2023] / inc[1990] - 1) * 100).round(0).sort_values().to_dict())
