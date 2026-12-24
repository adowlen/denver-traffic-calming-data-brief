# Sources - Denver Traffic Calming Facilities, 2026-12-24

Primary source for the facility figures: ODC_TRANS_TRAFFICCALMING_P2 (TRANS_TRAFFICCALMING_P2), Denver Open Data Catalog, ArcGIS FeatureServer layer 383, services1.arcgis.com/zdB7qR0BtYrg0Xpl, pulled live 2026-12-24. Server count 382 = pulled rows 382 (data/pull_log.json). Service data last-edit epoch 1786130420700 ms per service metadata. All facility figures are in stats.json; derived figures are labeled derived.

- Total 382; Built 265 (69.4 percent, derived), Planned 117 (30.6 percent, derived) - stats.json status.
- Nbrhd_Bikeway: Yes on 382 of 382; Built 265 of 265, Planned 117 of 117 - stats.json nbrhd_bikeway, nbrhd_bikeway_by_status.
- Treatments: Curb Extension Only 191, Traffic Circle 58, Pedestrian Refuge 42, Pinchpoint 20, Chicane 16, Diverter 16, RRFB 15, Speed Cushion 15, Bike Box 9; built/planned split per treatment (pinchpoint 4 built / 16 planned; chicane 5 / 11; speed cushion 15 / 0) - stats.json treatment, treatment_by_status.
- Year_Installed (built only): 2023: 228 (86.0 percent of built, derived), 2022: 15, 2021: 10, 2020: 7, 2019: 5; null on all 117 planned; Year_Upgraded null on all 382 - stats.json year_installed_built_only, year_installed_null_rows, year_upgraded_nonnull_rows.
- Materials: Paint and Post 236, Paint, Post, and Asphalt 63, Paint 24, Concrete 18, Asphalt 16, Paint, Post, and Rubber 11, Metal 11, Rubber 3; paint-named materials 334 of 382 (87.4 percent, derived, computed from the material counter) - stats.json material.
- STOP_CONTROL (recorded on 328, not recorded on 54): All-way 115, Partial 111, Uncontrolled 72, Signal 30 - stats.json stop_control, stop_control_recorded_denominator.
- Curb_Extension (recorded on 326, not recorded on 56): Partial 129, Full 110, recorded string None 87 - stats.json curb_extension, curb_extension_recorded_denominator.
- Crosswalk_Legs (recorded on 328, not recorded on 54): All 159, recorded string None 124, Partial 45 - stats.json crosswalk_legs, crosswalk_legs_recorded_denominator.
- Intersection_Name recorded on 352 of 382 - stats.json intersection_name_recorded_rows. Facility_Name: 38 distinct strings; N Perry St 32, N Kearney St 25, S Kearney St 24 - stats.json top_facility_names.
- Drift check against the 2026-12-18 verification of this layer: no drift in headline counts (382 total, Built 265 / Planned 117, identical treatment counter) - stats.json drift_vs_2026_12_18_verification.

Join sources (local warehouse copies under the goal's hidden_files/stack/denver/layers/):
- Neighborhoods: neighborhoods_clean.parquet (78 Denver neighborhoods). Point-in-polygon assignment: 382 of 382 matched; 33 neighborhoods hold facilities; Five Points 45, Sloan Lake 34, Washington Park West 33, Whittier 28, Speer 24 - stats.json neighborhood_join; detail in data/join_output.txt.
- Traffic accidents: traffic_accidents_clean.parquet (106,121 records, reported years 2021-2026; 101,770 with coordinates). Proximity join at 100 m: 2,332 crashes (2.29 percent, derived) within 100 m of a built facility point; 2,781 (2.73 percent, derived) within 100 m of any facility point; median 6 crashes per built point; 9 built points with none; random-point control (382 points sampled from crash locations, 5 repetitions) mean 26.46 percent (derived) - stats.json crash_join; detail in data/join_output.txt.
- Pedestrian Demand Index: no local copy exists in the warehouse; comparison not performed (stated in the brief).
