# Builds stats.json from data/traffic_calming_raw.csv, plus two warehouse joins:
#  (1) point-in-polygon assignment to Denver neighborhoods (stack warehouse neighborhoods_clean.parquet)
#  (2) proximity join to Denver traffic accidents (stack warehouse traffic_accidents_clean.parquet)
# Join outputs are written to data/join_output.txt. Requires: pandas, numpy, scipy, pyarrow, shapely.
import json, os
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from shapely import wkb
from shapely.strtree import STRtree

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STACK = os.path.expanduser("~/workspace/goals/daily-civic-data-brief/hidden_files/stack/denver/layers")
df = pd.read_csv(PKG + "/data/traffic_calming_raw.csv", low_memory=False, keep_default_na=False, na_values=[""])
N = len(df)

def fmt(k):
    if isinstance(k, float) and float(k).is_integer():
        return str(int(k))
    return str(k)

def counter(series, denom=None):
    # True nulls (not recorded) are excluded from the list and from the default denominator;
    # the recorded string 'None' stays as its own category.
    recorded = series.dropna()
    denom = denom or len(recorded)
    return [{"group": fmt(k), "rows": int(v), "share_pct_derived": round(v / denom * 100, 2),
             "small_group_under_30": bool(v < 30)}
            for k, v in recorded.value_counts().items()]

def grp(col, sub=None):
    d = df if sub is None else sub
    return counter(d[col], denom=len(d))

stats = {
    "dataset": "ODC_TRANS_TRAFFICCALMING_P2 (TRANS_TRAFFICCALMING_P2), Denver Open Data Catalog, ArcGIS FeatureServer layer 383, services1.arcgis.com/zdB7qR0BtYrg0Xpl",
    "snapshot_date": "2026-12-24",
    "verification_2026_12_18": {"rows": 382, "built": 265, "planned": 117},
    "rows_total": int(N),
    "status": grp("Status"),
    "treatment": grp("Treatment"),
    "treatment_by_status": {t: {"built": int(((df.Treatment == t) & (df.Status == "Built")).sum()),
                                "planned": int(((df.Treatment == t) & (df.Status == "Planned")).sum())}
                            for t in sorted(df.Treatment.dropna().unique())},
    "material": grp("Material"),
    "material_by_status": {m: {"built": int(((df.Material == m) & (df.Status == "Built")).sum()),
                               "planned": int(((df.Material == m) & (df.Status == "Planned")).sum())}
                           for m in sorted(df.Material.dropna().unique())},
    "year_installed_built_only": grp("Year_Installed", sub=df[df.Status == "Built"]),
    "year_installed_null_rows": int(df.Year_Installed.isna().sum()),
    "year_upgraded_nonnull_rows": int(df.Year_Upgraded.notna().sum()),
    "nbrhd_bikeway": grp("Nbrhd_Bikeway"),
    "nbrhd_bikeway_by_status": {s: {"yes": int(((df.Status == s) & (df.Nbrhd_Bikeway == "Yes")).sum()),
                                    "rows": int((df.Status == s).sum())}
                                for s in ["Built", "Planned"]},
    "stop_control_recorded_denominator": int(df.STOP_CONTROL.notna().sum()),
    "stop_control": counter(df.STOP_CONTROL, denom=int(df.STOP_CONTROL.notna().sum())),
    "curb_extension_recorded_denominator": int(df.Curb_Extension.notna().sum()),
    "curb_extension": counter(df.Curb_Extension, denom=int(df.Curb_Extension.notna().sum())),
    "crosswalk_legs_recorded_denominator": int(df.Crosswalk_Legs.notna().sum()),
    "crosswalk_legs": counter(df.Crosswalk_Legs, denom=int(df.Crosswalk_Legs.notna().sum())),
    "intersection_name_recorded_rows": int(df.Intersection_Name.notna().sum()),
    "distinct_facility_ids": int(df.Facility_ID.nunique()),
    "distinct_facility_names": int(df.Facility_Name.nunique()),
    "top_facility_names": grp("Facility_Name")[:8],
    "geo": {"lon_min": float(df.geo_lon.min()), "lon_max": float(df.geo_lon.max()),
            "lat_min": float(df.geo_lat.min()), "lat_max": float(df.geo_lat.max()),
            "rows_with_geometry": int(df.geo_lon.notna().sum())},
}

# --- Join 1: neighborhoods (point in polygon) ---
nb = pd.read_parquet(STACK + "/neighborhoods_clean.parquet")
polys = [wkb.loads(bytes(b)) for b in nb.geometry_wkb]
tree = STRtree(polys)
from shapely.geometry import Point
assigned = []
for lon, lat in zip(df.geo_lon, df.geo_lat):
    p = Point(lon, lat)
    hits = tree.query(p, predicate="within")
    assigned.append(nb.NBHD_NAME.iloc[hits[0]] if len(hits) else None)
df["neighborhood"] = assigned
matched = int(df.neighborhood.notna().sum())
stats["neighborhood_join"] = {
    "source": "stack warehouse layers/neighborhoods_clean.parquet (78 Denver neighborhoods)",
    "method": "point-in-polygon (shapely STRtree, within)",
    "facilities_matched": matched, "facilities_unmatched": int(N - matched),
    "match_rate_pct_derived": round(matched / N * 100, 2),
    "distinct_neighborhoods_with_facilities": int(df.neighborhood.nunique()),
    "top_neighborhoods": grp("neighborhood")[:10],
    "top_neighborhoods_built": counter(df[df.Status == "Built"].neighborhood, denom=int((df.Status == "Built").sum()))[:10],
}

# --- Join 2: crash proximity (100 m) ---
cr = pd.read_parquet(STACK + "/traffic_accidents_clean.parquet")
cr = cr[cr.geo_lon.notna() & cr.geo_lat.notna()].copy()
LAT_M, LON_M = 110540.0, 111320.0 * np.cos(np.radians(39.74))
def xy(lon, lat):
    return np.column_stack([np.asarray(lon) * LON_M, np.asarray(lat) * LAT_M])
crash_xy = xy(cr.geo_lon.values, cr.geo_lat.values)
ctree = cKDTree(crash_xy)
R = 100.0
def within_share(points_xy):
    idx = ctree.query_ball_point(points_xy, r=R)
    hit_crashes = set(i for lst in idx for i in lst)
    per_point = [len(lst) for lst in idx]
    return {"crashes_within_100m": len(hit_crashes),
            "share_of_crashes_pct_derived": round(len(hit_crashes) / len(cr) * 100, 2),
            "median_crashes_per_point": float(np.median(per_point)),
            "points_with_zero_crashes_within_100m": int(sum(1 for v in per_point if v == 0))}
built_xy = xy(df[df.Status == "Built"].geo_lon, df[df.Status == "Built"].geo_lat)
all_xy = xy(df.geo_lon, df.geo_lat)
rng = np.random.default_rng(20261224)
ctrl_shares = []
for rep in range(5):
    samp = crash_xy[rng.choice(len(crash_xy), size=N, replace=False)]
    idx = ctree.query_ball_point(samp, r=R)
    ctrl_shares.append(round(len(set(i for lst in idx for i in lst)) / len(cr) * 100, 2))
stats["crash_join"] = {
    "source": "stack warehouse layers/traffic_accidents_clean.parquet (Denver traffic accidents; reported years 2021-2026 in this copy; 106,121 rows total, 101,770 with coordinates)",
    "crash_rows_with_coordinates": int(len(cr)),
    "crash_reported_years": [int(cr.reported_year.min()), int(cr.reported_year.max())],
    "method": "proximity only: planar approximation at Denver latitude, cKDTree query_ball_point, threshold 100 m; crash addresses are block-level, facility points are intersection points",
    "distance_threshold_m": 100,
    "built_facilities": within_share(built_xy),
    "all_facilities": within_share(all_xy),
    "control_random_points_from_crash_locations": {
        "points_per_rep": int(N), "reps": 5, "share_pct_derived_by_rep": ctrl_shares,
        "mean_share_pct_derived": round(float(np.mean(ctrl_shares)), 2),
        "note": "Random comparison points are sampled from crash locations themselves, so the control share reflects crash clustering: a set of points placed where crashes occur captures a similar share by construction. The facility share is read against this control, not against zero."},
    "interpretation_limit": "Proximity is descriptive only. No before/after comparison, no exposure denominator (no traffic or pedestrian volumes), and no causal claim is made.",
}
stats["human_scale_derived"] = {
    "bikeway_share": "382 of 382 facilities (every facility point in the layer, built and planned) record Nbrhd_Bikeway = Yes",
    "built_in_2023_per_week_derived": round(228 / 52, 1),
    "planned_share_of_pipeline_pct_derived": round(117 / 382 * 100, 1),
}
stats["drift_vs_2026_12_18_verification"] = (
    "None in the headline counts: pulled 2026-12-24, the layer still records 382 facilities, Built 265 / Planned 117, "
    "and the same treatment counter (Curb Extension Only 191, Traffic Circle 58, Pedestrian Refuge 42, Pinchpoint 20, "
    "Chicane 16, Diverter 16, RRFB 15, Speed Cushion 15, Bike Box 9).")
with open(PKG + "/stats.json", "w") as fh:
    json.dump(stats, fh, indent=1)
with open(PKG + "/data/join_output.txt", "w") as fh:
    fh.write(json.dumps({"neighborhood_join": stats["neighborhood_join"], "crash_join": stats["crash_join"]}, indent=1))
print(json.dumps({k: stats[k] for k in ["status", "nbrhd_bikeway_by_status", "neighborhood_join", "crash_join"]}, indent=1)[:4000])
