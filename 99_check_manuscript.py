"""Step 99. Compare the pipeline's results with the values printed in the manuscript (round 3)."""
import pandas as pd
import config as C

sc = pd.read_csv(C.OUT / "gbd_scale.csv", index_col=0).value
per = pd.read_csv(C.OUT / "period_rates.csv")
t1 = pd.read_csv(C.OUT / "table1_gbd_change.csv", index_col=0)
m = pd.read_csv(C.OUT / "gbd_2019_2023_means.csv", index_col=0)
tr = pd.read_csv(C.OUT / "trend_poisson.csv", index_col=0).value
sites = pd.read_csv(C.OUT / "sites_2019_2023.csv", index_col=0)
P = lambda p, s="WHO world", r="Guyane": per[(per.region == r) & (per.period == p) & (per.standard == s)].iloc[0]

checks = [
    ("FG deaths 2001-2024", 347, per[(per.region == "Guyane") & (per.standard == "WHO world") & per.period.isin(
        ["2001–2005", "2006–2010", "2011–2015", "2016–2020"])].deaths.sum() + P("2021–2024").deaths),
    ("FG rate 2019-2023 (WHO)", 20.0, sc.FG_rate), ("  lower CI", 16.2, sc.FG_lo), ("  upper CI", 24.4, sc.FG_hi),
    ("FG rate 2019-2023 (ESP2013)", 56.3, P("2019–2023", "European 2013").rate),
    ("FG 2001-2005", 25.5, P("2001–2005").rate), ("FG 2006-2010", 26.4, P("2006–2010").rate),
    ("FG 2011-2015", 18.3, P("2011–2015").rate), ("FG 2016-2020", 21.6, P("2016–2020").rate),
    ("France CepiDc 2019-2023 (WHO)", 10.9, sc.France_rate), ("Ratio FG/France", 1.8, sc.ratio_FG_France),
    ("GBD France 2019-2023", 18.1, sc.GBD_France_2019_2023), ("GBD/CepiDc France", 1.7, sc.GBD_over_CepiDc_France),
    ("FG on GBD scale", 33.3, sc.FG_GBD_scale), ("  lower", 27, sc.FG_GBD_scale_lo), ("  upper", 41, sc.FG_GBD_scale_hi),
    ("FG YLL rate", 291, sc.FG_YLL_rate), ("Sensitivity (both redistributed)", 36.1, sc.sens_FG_GBD_scale),
    ("FG ill-defined share (men)", 0.17, sc.FG_ill_defined_share), ("France ill-defined share (men)", 0.11, sc.France_ill_defined_share),
    ("Lung 2019-2023 (WHO)", 12.3, sites.loc["Lung", "rate"]), ("Colorectal 2019-2023", 9.2, sites.loc["Colorectal", "rate"]),
    ("Guyana GBD 2019-2023", 54.7, m.loc["Guyana", "Deaths"]), ("Colombia GBD 2019-2023", 17.2, m.loc["Colombia", "Deaths"]),
    ("Trend, annual % change", -1.5, tr.apc), ("  lower", -3.0, tr.lo), ("  upper", 0.0, tr.hi), ("  p", 0.05, tr.p),
    ("  dispersion", 0.87, tr.dispersion),
    ("France 1990", 35.3, t1.loc["France", "1990"]), ("France 2023", 18.5, t1.loc["France", "2023"]),
    ("France change %", -48, t1.loc["France", "change_pct"]), ("Peru change %", 77, t1.loc["Peru", "change_pct"]),
]
out = pd.DataFrame(checks, columns=["quantity", "manuscript", "pipeline"])
out["pipeline"] = out.pipeline.astype(float).round(2)
out["difference"] = (out.pipeline - out.manuscript).round(2)
out.to_csv(C.OUT / "check_against_manuscript.csv", index=False)
print(out.to_string(index=False))
