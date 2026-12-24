# Reviewer notes

Thesis (recorded before analysis, 2026-12-24 build, set by Alex's pick the evening before): Denver's traffic calming is concentrated on neighborhood bikeways, and the 117 planned facilities are the test of whether treatment reaches beyond that network.

Claims most likely to be challenged:
- The 100 percent neighborhood-bikeway share (382 of 382, derived from the Nbrhd_Bikeway field as recorded). It rests entirely on that field: the layer records "Yes" for every row, built and planned. If the layer's scope is itself limited to the neighborhood bikeway program, the 100 percent is a property of the dataset's coverage, not of all traffic calming in Denver. The brief states this scope caveat prominently and makes no claim about calming outside this layer.
- The crash proximity figures. They are a proximity count at 100 meters, not an effectiveness measure: facilities were sited where they are for reasons this dataset does not record, crashes are block-address geocoded, and no before/after comparison is made. The brief labels the comparison descriptive and prints the random-point control alongside it.
- The 2023 installation concentration (228 of 265 built, 86.0 percent, derived). Year_Installed is as recorded; a bulk data-entry or program-start effect in 2023 would produce the same pattern. The brief reports the field as recorded and does not interpret the cause.

Methods checks that could not be completed:
- Pedestrian Demand Index comparison: no local copy of a pedestrian demand layer exists in the warehouse, so no demand comparison was performed; stated in the brief.
- Exposure: the layer carries no traffic volume, speed, or pedestrian count denominator, so no rate per unit of exposure is computed; stated prominently in the brief. The crash proximity share uses all geocoded crashes as its denominator and a random-point control, not an exposure rate.
- Street-name-matched join check: the crash layer's addresses are block-level street addresses, not intersection names, so a street-name-matched join rate cannot be computed; the join is proximity-only and is labeled as such.

Surprising finding: the planned pipeline does not extend beyond the bikeway network at all in this layer (117 of 117 planned also record Nbrhd_Bikeway "Yes"), and the planned mix differs from the built mix: pinchpoints (16 of 20 planned) and chicanes (11 of 16 planned) are mostly still in the pipeline, while all 15 speed cushions are already built.
