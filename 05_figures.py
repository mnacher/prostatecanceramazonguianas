"""Step 5. Figures 1–3 (plain matplotlib).

Figure 1: GBD 2023 age-standardized prostate-cancer deaths (A) and DALYs (B) per 100,000 men, 1990–2023.
Figure 2: French Guiana, annual and 5-year pooled mortality 2001–2024 (A); leading cancer sites 2019–2023 (B).
Figure 3: French Guiana placed in the GBD frame, 2019–2023.
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import config as C

plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 400,
                     "savefig.bbox": "tight", "font.family": "DejaVu Sans"})
gbd = pd.read_csv(C.OUT / "gbd_long.csv")
HL = {"France": "#1f4e9a", "Guyana": "#b2182b", "Suriname": "#e08214", "Venezuela": "#7b3294", "Bolivia": "#1b7837"}
lab = lambda l: f"{l} (BR)" if l in C.BRAZIL_STATES else l

# ---------------- Figure 1
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.4))
for ax, meas, title in zip(axs, ("Deaths", "DALYs"), ("A. Deaths per 100,000 men", "B. DALYs per 100,000 men")):
    g = gbd[gbd.measure == meas]
    ends = g[(g.year == 2023) & g.location.isin(HL)].set_index("location").val.sort_values()
    gap = (g.val.max() - g.val.min()) * 0.065
    ypos = {}
    for loc, v in ends.items():                       # push labels apart so they do not overlap
        prev = max(ypos.values()) if ypos else -1e9
        ypos[loc] = max(v, prev + gap)
    for loc, s in g.groupby("location"):
        s = s.sort_values("year")
        if loc in HL:
            ax.fill_between(s.year, s.lo, s.hi, color=HL[loc], alpha=0.15, lw=0)
            ax.plot(s.year, s.val, color=HL[loc], lw=1.6)
            ax.text(2023.6, ypos[loc], loc, color=HL[loc], fontsize=7, va="center")
        else:
            ax.plot(s.year, s.val, color="#9a9a9a", lw=0.7)
    ax.set_title(title, loc="left", fontsize=9); ax.set_xlim(1990, 2030); ax.set_xlabel("Year")
axs[0].set_ylabel("Age-standardized rate (GBD 2023, men)")
fig.text(0, -0.03, "Grey lines: other locations (Brazilian Legal Amazon states, Colombia, Ecuador, Peru). "
         "Shaded bands: 95% UIs for highlighted locations. Source: GBD 2023.", fontsize=6.5)
fig.savefig(C.OUT / "figure1_gbd_trends.png"); plt.close(fig)

# ---------------- Figure 2
ann = pd.read_csv(C.OUT / "fg_annual_rates.csv")
per = pd.read_csv(C.OUT / "period_rates.csv")
sites = pd.read_csv(C.OUT / "sites_2019_2023.csv")
fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.2), gridspec_kw={"width_ratios": [1.5, 1], "wspace": 0.45})
s = ann[(ann.region == "Guyane") & (ann.standard == "WHO world")]
a.fill_between(s.year, s.lo, s.hi, color="#2a7bd6", alpha=0.15, lw=0)
a.plot(s.year, s.rate, "-o", color="#2a7bd6", ms=3, lw=1.3, label="French Guiana, annual (CepiDc)")
for name in ("2001–2005", "2006–2010", "2011–2015", "2016–2020"):
    y0, y1 = C.PERIODS[name]; r = per[(per.region == "Guyane") & (per.period == name) & (per.standard == "WHO world")].rate.iloc[0]
    a.plot([y0, y1], [r, r], color="#333333", lw=2.5, label="5-year pooled rate" if name == "2001–2005" else None)
fr = gbd[(gbd.location == "France") & (gbd.measure == "Deaths") & (gbd.year >= 2001)]
a.plot(fr.year, fr.val, "--", color="#777777", lw=1.2, label="France (GBD 2023)")
a.set_title("A. Prostate-cancer mortality, French Guiana, 2001–2024", loc="left", fontsize=8.5)
a.set_xlabel("Year of death"); a.set_ylabel("Deaths per 100,000 men (WHO world standard)"); a.set_ylim(0, None)
a.legend(frameon=False, fontsize=6.5, loc="upper right")
sites = sites.sort_values("rate")
cols = ["#2a7bd6" if x == "Prostate" else "#b5b3ad" for x in sites.site]
b.barh(sites.site, sites.rate, color=cols, xerr=[sites.rate - sites.lo, sites.hi - sites.rate], capsize=2,
       error_kw={"lw": 0.8})
for i, r in enumerate(sites.itertuples()):
    b.text(r.hi + 0.5, i, f"{r.rate:.1f} (n={r.deaths})", va="center", fontsize=6.5)
b.set_xlim(0, sites.hi.max() * 1.45)
b.set_title("B. Leading cancer sites, 2019–2023", loc="left", fontsize=8.5)
b.set_xlabel("Deaths per 100,000 men (WHO world standard)")
fig.text(0, -0.04, "CepiDc-Inserm open data, underlying cause; person-years from INSEE estimates. "
         "Shading and error bars: Fay–Feuer 95% CI. Men.", fontsize=6.5)
fig.savefig(C.OUT / "figure2_french_guiana.png"); plt.close(fig)

# ---------------- Figure 3
fr3 = pd.read_csv(C.OUT / "gbd_frame_with_french_guiana.csv", index_col=0).sort_values("deaths_2019_2023")
sc = pd.read_csv(C.OUT / "gbd_scale.csv", index_col=0).value
fig, ax = plt.subplots(figsize=(3.6, 4.2))
for i, (loc, r) in enumerate(fr3.iterrows()):
    fg = loc.startswith("French Guiana")
    ax.barh(i, r.deaths_2019_2023, color="#f4a582" if fg else ("#1f4e9a" if loc == "France" else "#9fb3c8"),
            hatch="///" if fg else None, edgecolor="#8c2d04" if fg else "none", lw=0.6)
    if fg:
        ax.errorbar(r.deaths_2019_2023, i, xerr=[[r.deaths_2019_2023 - sc.FG_GBD_scale_lo], [sc.FG_GBD_scale_hi - r.deaths_2019_2023]],
                    color="black", capsize=2, lw=0.8)
    x_lab = (sc.FG_GBD_scale_hi if fg else r.deaths_2019_2023) + 0.8
    ax.text(x_lab, i, f"{r.deaths_2019_2023:.1f} ({r.ratio_to_France:.1f}×)", va="center", fontsize=6)
ax.set_yticks(range(len(fr3))); ax.set_yticklabels([lab(l) for l in fr3.index], fontsize=7)
ax.set_xlim(0, fr3.deaths_2019_2023.max() * 1.35)
ax.set_xlabel("Deaths per 100,000 men, 2019–2023 (GBD 2023 means)")
fig.text(0, -0.05, "*French Guiana: observed CepiDc mortality ratio to France applied to GBD France; not a GBD estimate;\n"
         "bar: 95% CI (excludes GBD uncertainty). (BR) Brazilian state. Ratio to France in brackets.", fontsize=6)
fig.savefig(C.OUT / "figure3_gbd_frame.png"); plt.close(fig)
print("figures written")
