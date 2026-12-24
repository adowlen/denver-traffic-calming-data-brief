# Charts for the Denver traffic calming brief. Brand palette: dark charcoal #2b2b2b, amber #f59e0b, teal #0f766e.
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(PKG + "/stats.json"))
CHARCOAL, AMBER, TEAL = "#2b2b2b", "#f59e0b", "#0f766e"
plt.rcParams.update({"font.size": 10, "axes.facecolor": "white", "text.color": CHARCOAL,
                     "axes.labelcolor": CHARCOAL, "xtick.color": CHARCOAL, "ytick.color": CHARCOAL})

def save(fig, name):
    fig.tight_layout()
    fig.savefig(f"{PKG}/charts/{name}", dpi=200)
    plt.close(fig)

# 1. Treatment by status (grouped horizontal; both series from the same layer and scope)
order = sorted(S["treatment_by_status"].items(), key=lambda kv: -(kv[1]["built"] + kv[1]["planned"]))
labels = [k for k, _ in order][::-1]
built = [v["built"] for _, v in order][::-1]
planned = [v["planned"] for _, v in order][::-1]
fig, ax = plt.subplots(figsize=(7.5, 4.8))
y = range(len(labels))
ax.barh([i + 0.2 for i in y], built, height=0.38, color=TEAL, label="Built (265)")
ax.barh([i - 0.2 for i in y], planned, height=0.38, color=AMBER, label="Planned (117)")
for i, (b, p) in enumerate(zip(built, planned)):
    ax.text(b + 4, i + 0.2, str(b), va="center", fontsize=9)
    ax.text(p + 4, i - 0.2, str(p), va="center", fontsize=9)
ax.set_yticks(list(y)); ax.set_yticklabels(labels)
ax.set_xlabel("Facility points (all 382 on neighborhood bikeways)")
ax.set_title("Traffic calming treatments, built vs planned\nDenver Open Data Catalog layer 383, pulled 2026-12-24")
ax.legend(loc="lower right"); ax.set_xlim(0, 215)
save(fig, "chart_treatment_status.png")

# 2. Built facilities by Year_Installed
yrs = sorted(S["year_installed_built_only"], key=lambda x: x["group"])
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar([x["group"] for x in yrs], [x["rows"] for x in yrs], color=TEAL)
for x in yrs:
    ax.text(x["group"], x["rows"] + 6, str(x["rows"]), ha="center", fontsize=10)
ax.set_ylabel("Built facility points")
ax.set_title("Built facilities by Year_Installed (as recorded; n=265 built)\n117 planned facilities record no Year_Installed and are excluded")
ax.set_ylim(0, 255)
save(fig, "chart_year.png")

# 3. Top neighborhoods (point-in-polygon assignment, same layer)
top = S["neighborhood_join"]["top_neighborhoods"][:10][::-1]
fig, ax = plt.subplots(figsize=(7.5, 4.8))
ax.barh([x["group"] for x in top], [x["rows"] for x in top], color=CHARCOAL)
for i, x in enumerate(top):
    ax.text(x["rows"] + 1, i, str(x["rows"]), va="center", fontsize=9)
ax.set_xlabel("Facility points (built and planned) assigned by point-in-polygon")
ax.set_title("Facilities by neighborhood, top 10 of 33 with facilities\n78 neighborhoods in the assignment layer; 45 record none")
ax.set_xlim(0, 52)
save(fig, "chart_neighborhoods.png")

# 4. Material (all facilities)
mat = S["material"][::-1]
fig, ax = plt.subplots(figsize=(7.5, 4.6))
ax.barh([x["group"] for x in mat], [x["rows"] for x in mat], color=AMBER)
for i, x in enumerate(mat):
    ax.text(x["rows"] + 5, i, f"{x['rows']} ({x['share_pct_derived']}%)", va="center", fontsize=9)
ax.set_xlabel("Facility points (n=382; shares derived)")
ax.set_title("Facilities by Material, as recorded\nDenver traffic calming layer, pulled 2026-12-24")
ax.set_xlim(0, 290)
save(fig, "chart_material.png")
print("charts done")
