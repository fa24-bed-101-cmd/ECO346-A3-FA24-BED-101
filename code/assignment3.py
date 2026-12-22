# ECO346 Assignment 3 | FA24-BED-101 | run from the repository root
import numpy as np, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Circle
from matplotlib.colors import TwoSlopeNorm, Normalize

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
world = gpd.read_file(BASE + "geo/world_ne110.gpkg")
solar = pd.read_csv(BASE + "external/owid_energy_solar.csv")
countries = pd.read_csv(BASE + "countries.csv")
wdi = pd.read_csv(BASE + "wdi_multi.csv")

def clean(year):
    d = solar[(solar.year == year) & solar.solar_share_elec.notna()]
    return d[d.iso_code.notna() & ~d.iso_code.fillna("").str.startswith("OWID_")]

# Q1
d23 = clean(2023)
print("Q1.1 countries:", len(d23))
counts = {k: int(world[k].isin(d23.iso_code).sum()) for k in ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]}
print("Q1.2", counts)
KEY = max(counts, key=counts.get)
noval = world[~world[KEY].isin(d23.iso_code) & (world.ADMIN != "Antarctica")]
nomap = d23[~d23.iso_code.isin(world[KEY])]
print("Q1.3 key:", KEY, "| map units without value:", len(noval), sorted(noval.ADMIN))
print("Q1.3 data rows without map unit:", len(nomap), sorted(nomap.country))
for k in counts:
    print("  no value on", k, sorted(world[~world[k].isin(d23.iso_code)].ADMIN))
N = 101
focus = countries.iloc[(N - 1) % 217]
fv = d23[d23.iso_code == focus.iso3].solar_share_elec
print("Q1.4", focus.country, focus.iso3, fv.tolist(), "map unit:", (world[KEY] == focus.iso3).any())

land = world[world.ADMIN != "Antarctica"]
m = land.merge(d23[["iso_code", "solar_share_elec"]], left_on=KEY, right_on="iso_code", how="left")
NODATA = {"color": "#bdbdbd", "edgecolor": "white", "linewidth": .3}

def draw(ax, data, col, crs, cmap, norm, label, title):
    g = data.to_crs(crs)
    g.plot(column=col, ax=ax, cmap=cmap, norm=norm, edgecolor="white", linewidth=.3, missing_kwds=NODATA)
    sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
    ax.figure.colorbar(sm, ax=ax, orientation="horizontal", shrink=.55, pad=.03, label=label)
    ax.legend(handles=[Patch(color="#bdbdbd", label="No data")], loc="lower left", frameon=False)
    ax.set_title(title, fontsize=11); ax.set_axis_off()

def save(fig, name):
    fig.savefig("figures/" + name, bbox_inches="tight"); plt.close(fig)

norm = Normalize(0, m.solar_share_elec.max())
T = "Solar share of electricity, 2023\nSource: OWID energy data | "
L = "Solar share of electricity (%)"
fig, ax = plt.subplots(figsize=(11, 6.5))
draw(ax, m, "solar_share_elec", "EPSG:8857", "YlOrRd", norm, L, T + "Equal Earth projection")
save(fig, "q1_solar_2023_equalearth.svg")

# Q2
areas = {}
for name, crs in [("Web Mercator %", "EPSG:3857"), ("Equal Earth %", "EPSG:8857")]:
    a = land.to_crs(crs).geometry.area.groupby(land.CONTINENT).sum()
    areas[name] = 100 * a / a.sum()
print("Q2.1\n", pd.DataFrame(areas).round(1).to_string())
fig, axes = plt.subplots(1, 2, figsize=(16, 7))
draw(axes[0], m, "solar_share_elec", "EPSG:3857", "YlOrRd", norm, L, T + "Web Mercator projection")
draw(axes[1], m, "solar_share_elec", "EPSG:8857", "YlOrRd", norm, L, T + "Equal Earth projection")
save(fig, "q2_mercator_vs_equalearth.svg")

# Q3
both = clean(2013)[["iso_code", "country", "solar_share_elec"]].merge(
    d23[["iso_code", "solar_share_elec"]], on="iso_code", suffixes=("_13", "_23"))
both["change"] = both.solar_share_elec_23 - both.solar_share_elec_13
c = land.merge(both[["iso_code", "change"]], left_on=KEY, right_on="iso_code", how="left")
on = c.dropna(subset=["change"])
top = on.loc[on.change.idxmax()]
print("Q3.1 all data countries:", len(both), "| on map:", len(on), "| falls:", int((on.change < 0).sum()),
      "| zero:", int((on.change == 0).sum()), "| rises:", int((on.change > 0).sum()))
print("  largest:", top.ADMIN, round(top.change, 2), "| min:", round(on.change.min(), 2),
      "| median:", round(on.change.median(), 2))
print("  falls:", on[on.change < 0][["ADMIN", "change"]].values.tolist())
print("  focus:", both[both.iso_code == focus.iso3].to_dict("records"))
falls = int((on.change < 0).sum())
# sequential unless falls are a substantial part of the map
diverging = falls > 0.2 * len(on)
cm = "RdBu" if diverging else "YlGnBu"
nm = TwoSlopeNorm(0, on.change.min(), on.change.max()) if diverging else Normalize(min(0, on.change.min()), on.change.max())
fig, ax = plt.subplots(figsize=(11, 6.5))
draw(ax, c, "change", "EPSG:8857", cm, nm, "Change in solar share (percentage points)",
     "Change in solar share of electricity, 2013 to 2023\nSource: OWID energy data | Equal Earth projection")
save(fig, "q3_change_2013_2023.svg")

# Bonus: Dorling cartogram (circles pushed apart until they no longer overlap)
pop = wdi[wdi.year == 2023][["iso3", "pop"]].dropna()
b = m.to_crs("EPSG:8857").merge(pop, left_on=KEY, right_on="iso3").dropna(subset=["solar_share_elec"])
pts = b.geometry.representative_point()
home = np.c_[pts.x, pts.y]; xy = home.copy()
r = np.sqrt(b["pop"].values / b["pop"].sum() * 7e13 / np.pi)
for it in range(1500):
    diff = xy[:, None, :] - xy[None, :, :]
    dist = np.hypot(diff[..., 0], diff[..., 1]); np.fill_diagonal(dist, np.inf)
    over = np.clip(r[:, None] + r[None, :] - dist, 0, None)
    xy += (diff / dist[..., None] * over[..., None]).sum(1) * .3
    if it < 1000:
        xy += (home - xy) * .005
print("Bonus countries:", len(b))
fig, ax = plt.subplots(figsize=(13, 7.5))
cmap = plt.get_cmap("YlOrRd")
for (x, y), rad, val, iso, p in zip(xy, r, b.solar_share_elec, b[KEY], b["pop"]):
    ax.add_patch(Circle((x, y), rad, color=cmap(norm(val)), ec="#555", lw=.4))
    if p > 8e7:
        ax.text(x, y, iso, ha="center", va="center", fontsize=7)
ax.autoscale_view(); ax.set_aspect("equal"); ax.set_axis_off()
fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), ax=ax, orientation="horizontal", shrink=.5, label=L)
ax.set_title("Solar share of electricity, 2023 (circle area = 2023 population)\n"
             "Sources: OWID, WDI | Dorling cartogram from Equal Earth positions; countries without data omitted")
save(fig, "bonus_dorling.svg")
