"""Shared functions: reading CepiDc and INSEE files, standardization, Fay–Feuer intervals."""
import re
import numpy as np
import pandas as pd
from scipy import stats
import config as C


# ---------------------------------------------------------------- CepiDc
def _read_cepidc(path):
    d = pd.read_excel(path, sheet_name="Données")
    d = d.rename(columns={"lieu_de_domicile": "place", "regdom_libelle": "place", "classe_d_age_de_10_ans": "age_cepidc",
                          "annee_de_deces": "year", "cause_initiale_de_deces": "cause", "valeur": "deaths"})
    d["code"] = d["cause"].astype(str).str.split(" ").str[0].str.rstrip(".")
    return d


def _leaf_codes(codes):
    """Codes with no sub-category in the file (avoids double counting chapters and sub-chapters)."""
    codes = set(codes)
    return {c for c in codes if not any(o != c and o.startswith(c + ".") for o in codes)}


_cache = {}


def cepidc_men(region):
    """Deaths among men by year, 9 age groups and cause code, for 'Guyane' or 'France' (mainland + 5 DROM)."""
    if region in _cache:
        return _cache[region]
    parts = []
    if region == "Guyane":
        u = _read_cepidc(C.CEPIDC_UNDER75["antilles_guyane"]); u = u[u.place == "Guyane"]
        o = _read_cepidc(C.CEPIDC_65PLUS["drom"]); o = o[o.place == "Guyane"]
        parts = [(u, False), (o, True)]
    elif region == "France":
        for k in ("metro", "antilles_guyane", "reunion_mayotte"):
            parts.append((_read_cepidc(C.CEPIDC_UNDER75[k]), False))
        for k in ("metro", "drom"):
            parts.append((_read_cepidc(C.CEPIDC_65PLUS[k]), True))
    else:
        raise ValueError(region)
    rows = []
    for d, is65 in parts:
        d = d[d.sexe == "Hommes"].copy()
        if not is65:
            d = d[d.age_cepidc != "65-74"]          # 65-74 taken from the 65+ files
        leaf = _leaf_codes(d.code.unique())
        d = d[d.code.isin(leaf)]
        d["age"] = d.age_cepidc.map(C.CEPIDC_AGE)
        rows.append(d[["year", "age", "code", "cause", "deaths"]])
    out = pd.concat(rows).groupby(["year", "age", "code"], as_index=False).deaths.sum()
    _cache[region] = out
    return out


def deaths_by_year_age(region, code, years):
    """Annual deaths (rows = years) by age group for one cause code."""
    d = cepidc_men(region)
    d = d[d.year.between(*years) & (d.code == code)]
    t = d.groupby(["year", "age"]).deaths.sum().unstack("age").reindex(columns=C.AGES).fillna(0)
    return t.reindex(range(years[0], years[1] + 1)).fillna(0)


def code_deaths(region, code, years):
    """Deaths by age summed over years for a cause code (exact code or a chapter prefix ending with '.')."""
    d = cepidc_men(region)
    d = d[d.year.between(*years)]
    if code.endswith("."):
        d = d[d.code.str.split(".").str[0] == code.rstrip(".")]
    else:
        d = d[d.code == code]
    return d.groupby("age").deaths.sum().reindex(C.AGES).fillna(0)


def all_deaths(region, years):
    d = cepidc_men(region)
    return d[d.year.between(*years)].groupby("age").deaths.sum().reindex(C.AGES).fillna(0)


# ---------------------------------------------------------------- INSEE
def insee_men():
    """Men at 1 January by year (sheet) and 9 age groups, for French Guiana (973) and France (mainland + DOM)."""
    if "insee" in _cache:
        return _cache["insee"]
    xl = pd.ExcelFile(C.INSEE_POP)
    rec = []
    for sh in xl.sheet_names:
        if not re.fullmatch(r"\d{4}", sh) or int(sh) < 2000:
            continue
        s = pd.read_excel(C.INSEE_POP, sheet_name=sh, header=None)
        hdr = s.iloc[3].ffill()
        men_cols = [j for j in range(s.shape[1]) if hdr[j] == "Hommes" and str(s.iloc[4, j]) != "Total"]
        assert len(men_cols) == 20, (sh, len(men_cols))
        for label, region in (("973", "Guyane"), ("France métropolitaine et DOM", "France")):
            r = s[s[0].astype(str).str.strip().str.replace(r"\.0$", "", regex=True) == label]
            assert len(r) == 1, (sh, label)
            vals = r.iloc[0, men_cols].astype(float).values
            for k, v in enumerate(vals):
                rec.append((int(sh), region, C.INSEE_TO_AGE[k], v))
    p = pd.DataFrame(rec, columns=["year", "region", "age", "pop"]).groupby(["region", "year", "age"]).pop.sum()
    _cache["insee"] = p
    return p


def person_years(region, years):
    """Person-years for year y = mean of 1 January populations of y and y+1 (CepiDc definition)."""
    p = insee_men().loc[region].unstack("age").reindex(columns=C.AGES)
    out = {}
    for y in range(years[0], years[1] + 1):
        out[y] = (p.loc[y] + p.loc[y + 1]) / 2
    return pd.DataFrame(out).T


# ---------------------------------------------------------------- standardization
def dsr(deaths, py, std):
    """Directly standardized rate per 100,000 with Fay–Feuer 95% CI. deaths, py: arrays by age group."""
    d = np.asarray(deaths, float); n = np.asarray(py, float); w = np.asarray(std, float) / np.sum(std)
    ok = n > 0
    rate = np.sum(w[ok] * d[ok] / n[ok])
    var = np.sum((w[ok] / n[ok]) ** 2 * d[ok])
    wm = np.max(w[ok] / n[ok])
    if rate == 0:
        lo = 0.0
    else:
        lo = var / (2 * rate) * stats.chi2.ppf(0.025, 2 * rate ** 2 / var)
    hi = (var + wm ** 2) / (2 * (rate + wm)) * stats.chi2.ppf(0.975, 2 * (rate + wm) ** 2 / (var + wm ** 2))
    return rate * 1e5, lo * 1e5, hi * 1e5


def le_at(age):
    ks = sorted(C.GBD_REF_LE)
    return float(np.interp(age, ks, [C.GBD_REF_LE[k] for k in ks]))


def tidy_gbd(path):
    g = pd.read_csv(path).dropna(subset=["Year"])
    g = g.rename(columns={"Location": "location", "Year": "year", "Value": "val", "Lower bound": "lo", "Upper bound": "hi"})
    g["location"] = g.location.replace(C.LOCATION_ORDER_NAMES)
    g["year"] = g.year.astype(int)
    return g[["location", "year", "Sex", "val", "lo", "hi"]]
