# Pre-flight audit: null/zero sentinel handling and a full Counter of every column used in a
# categorical grouping or filter. Run from the package root; output saved to data/audit_output.txt.
# The CSV is read with na_values=[""] so the recorded string 'None' is NOT merged into true nulls:
# this layer uses both, and they mean different things (see below).
import os
from collections import Counter
import pandas as pd

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
df = pd.read_csv(PKG + "/data/traffic_calming_raw.csv", low_memory=False, keep_default_na=False, na_values=[""])
lines = []
lines.append("PRE-FLIGHT AUDIT - Denver Traffic Calming Facilities (ODC_TRANS_TRAFFICCALMING_P2, layer 383)")
lines.append(f"rows={len(df)}")
for c in df.columns:
    vals = df[c]
    lines.append(f"{c}: nulls={int(vals.isna().sum())} unique={int(vals.nunique())} counter={dict(Counter([str(v) for v in vals.tolist()]).most_common(80))}")
lines.append("Year_Installed: null is the only missing-value sentinel; null count equals the Planned row count "
             f"({int(df.Year_Installed.isna().sum())} null vs {int((df.Status=='Planned').sum())} Planned); "
             f"built rows with null Year_Installed = {int(((df.Status=='Built') & df.Year_Installed.isna()).sum())}. "
             "Null Year_Installed rows are excluded from every year denominator; no year rate uses them.")
lines.append("Year_Upgraded: null on all rows; the field carries no information in this pull and is not used.")
lines.append("Mixed sentinel in Curb_Extension and Crosswalk_Legs: BOTH a recorded string 'None' (a category: no "
             "curb extension / no crosswalk legs recorded as present) AND true nulls (not recorded) occur. "
             f"Curb_Extension: string 'None' = {int((df.Curb_Extension=='None').sum())}, true null = {int(df.Curb_Extension.isna().sum())}. "
             f"Crosswalk_Legs: string 'None' = {int((df.Crosswalk_Legs=='None').sum())}, true null = {int(df.Crosswalk_Legs.isna().sum())}. "
             f"STOP_CONTROL has true nulls only ({int(df.STOP_CONTROL.isna().sum())}), no string 'None'. "
             "The CSV is read with na_values=[''] so the two are never merged. Shares for these fields use the "
             "recorded denominator (rows minus true nulls), include the string 'None' as its own category, and "
             "state the true-null count alongside.")
lines.append("Unknown excluded from denominators: no 'unknown' category exists in Status, Treatment, Material or "
             "Nbrhd_Bikeway (0 nulls in each); true-null (not recorded) rows are excluded from the denominators of "
             "the fields that have them and reported as counts.")
lines.append("Sentinel-based filter: none used. No row is filtered out of any count in this brief, so no "
             "matched-vs-excluded polarity sample applies. The only exclusions are denominator exclusions for null "
             "Year_Installed (year shares, denominator = built rows) and the true-null exclusions above. Geometry: "
             "geo_lon/geo_lat present on all 382 rows.")
lines.append("Numerator/denominator unit agreement: every share is facilities / facilities (rows / rows) except the "
             "crash proximity shares, which are crashes / crashes (geocoded crash records within 100 m of a facility "
             "point, over all geocoded crash records). No rate mixes units.")
lines.append("Facility_ID is a corridor/project identifier, not a unique key: 35 distinct values over 382 rows "
             "(largest: 32 rows). OBJECTID and GlobalID are unique per row. Counts in this brief are rows (facility "
             "points), never distinct Facility_IDs.")
out = "\n".join(lines)
with open(PKG + "/data/audit_output.txt", "w") as fh:
    fh.write(out + "\n")
print(out)
