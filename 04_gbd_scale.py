"""Step 4. Placing French Guiana on the GBD scale, YLLs, and the ill-defined-deaths sensitivity analysis.

Main analysis: French Guiana's observed 2019–2023 rate divided by France's (both CepiDc, WHO world standard,
France = mainland + 5 overseas departments) is applied to the GBD France rate (2019–2023 mean).
Sensitivity: ill-defined deaths (chapter 16) redistributed proportionally to the other causes within each age
group, in BOTH territories (= adjustment for French Guiana's excess only; GBD France already redistributes).
Outputs: gbd_scale.csv
"""
import pandas as pd
import config as C
from lib import code_deaths, all_deaths, person_years, dsr, le_at

gbd = pd.read_csv(C.OUT / "gbd_long.csv")
gbd_fr = gbd[(gbd.location == "France") & (gbd.measure == "Deaths") & gbd.year.between(*C.MAIN)].val.mean()

res = {}
pyF, pyG = person_years("France", C.MAIN).sum(), person_years("Guyane", C.MAIN).sum()
dG, dF = code_deaths("Guyane", C.PROSTATE, C.MAIN), code_deaths("France", C.PROSTATE, C.MAIN)
rG = dsr(dG, pyG, C.WHO_WORLD); rF = dsr(dF, pyF, C.WHO_WORLD)
ratio = rG[0] / rF[0]
res.update(FG_rate=rG[0], FG_lo=rG[1], FG_hi=rG[2], France_rate=rF[0], ratio_FG_France=ratio,
           GBD_France_2019_2023=gbd_fr, GBD_over_CepiDc_France=gbd_fr / rF[0],
           FG_GBD_scale=ratio * gbd_fr, FG_GBD_scale_lo=rG[1] / rF[0] * gbd_fr, FG_GBD_scale_hi=rG[2] / rF[0] * gbd_fr)

# YLLs per 100,000 (WHO world standard), French Guiana, GBD reference life table
yll_by_age = dG * pd.Series({a: le_at(C.AGE_MID[a]) for a in C.AGES})
res["FG_YLL_rate"] = dsr(yll_by_age, pyG, C.WHO_WORLD)[0]

# Ill-defined deaths: share of all deaths and redistribution factor by age
def factor(region):
    allc, ill = all_deaths(region, C.MAIN), code_deaths(region, C.ILL_DEFINED, C.MAIN)
    return allc, ill, allc / (allc - ill)
aG, iG, fG = factor("Guyane"); aF, iF, fF = factor("France")
res["FG_ill_defined_share"] = iG.sum() / aG.sum(); res["France_ill_defined_share"] = iF.sum() / aF.sum()
rG_r = dsr(dG * fG.fillna(1), pyG, C.WHO_WORLD)[0]; rF_r = dsr(dF * fF.fillna(1), pyF, C.WHO_WORLD)[0]
res["sens_FG_rate_redistributed"] = rG_r; res["sens_France_rate_redistributed"] = rF_r
res["sens_ratio"] = rG_r / rF_r
res["sens_FG_GBD_scale"] = rG_r / rF_r * gbd_fr
res["sens_FG_only_not_recommended"] = rG_r / rF[0] * gbd_fr   # would count France's ill-defined share twice

out = pd.Series(res).round(3)
out.to_csv(C.OUT / "gbd_scale.csv", header=["value"])
print(out.to_string())
pd.DataFrame({"FG_all": aG, "FG_ill": iG, "FG_factor": fG, "FR_all": aF, "FR_ill": iF, "FR_factor": fF}).round(3)\
  .to_csv(C.OUT / "ill_defined_by_age.csv")

# GBD frame: 2019-2023 means for the 17 locations + French Guiana
m = gbd[(gbd.measure == "Deaths") & gbd.year.between(*C.MAIN)].groupby("location").val.mean()
frame = m.rename("deaths_2019_2023").to_frame()
frame.loc["French Guiana*"] = res["FG_GBD_scale"]
frame["ratio_to_France"] = frame.deaths_2019_2023 / m["France"]
frame.sort_values("deaths_2019_2023").round(2).to_csv(C.OUT / "gbd_frame_with_french_guiana.csv")
print(frame.sort_values("deaths_2019_2023").round(1).to_string())
