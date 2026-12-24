# Delhi NCT coverage and building audit

The December 2026 map pass retained the existing detailed Dwarka area and added OSM multipolygon geometry, mapped architecture/transport attributes, and independently inferred Microsoft footprints.

|Feature or attribute|Records|
|---|---:|
|OSM building outlines outside original Dwarka|242,206|
|Added Microsoft inferred building outlines|210,961|
|Total building records in new city layer|453,167|
|Building height or level tags|8,461|
|Building colour tags|2,975|
|Roof shape tags|6,601|
|Residential areas|2,595|
|Housing outlines with mapped gate nearby|876|
|Mapped bridge segments|2,714|
|Mapped pedestrian bridge segments (subset)|637|
|Mapped tunnel segments|778|
|Tagged service road segments|1,371|
|Mapped road width tags|265|
|Named directory records|18,718|
|Map regions|1,267|

## Independent footprint comparison

[Neighbourhood audit CSV](delhi16/neighbourhood-audit.csv) covers 827 named locality/sector reference points. Records are assigned to the nearest reference point using a 128-unit grid approximation, not administrative boundaries.

|Screening decision|Detections|
|---|---:|
|Independent Microsoft detections inside NCT|530,805|
|Accepted new inferred footprints|210,961|
|Matched overlap with existing buildings|44,522|
|Below confidence threshold or unavailable confidence|266,052|
|Potential road conflicts|5,889|
|Potential water conflicts|211|
|Invalid or implausible size|100|
|Held for review inside existing Dwarka layer|3,070|

Source: [OSM NCT extract](https://download.openstreetmap.fr/extracts/asia/india/national_capital_territory_of_delhi-latest.osm.pbf) (ODbL), and [Microsoft Global ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints), 2026-11-12, India tiles 123121303 and 123121312 (CDLA Permissive 2.0). These are algorithmic spatial comparisons, not a field survey. Source footprints may contain duplicates or miss buildings; the confidence filter intentionally excludes uncertain detections. Relation outer polygons may simplify inner courtyards. Architectural details without source tags remain illustrations, and overpasses/underpasses are visualized within a 2D exploration model.

# Dwarka coverage review

[Building decisions](building-review.csv) cover all 887 candidates from the previous audit. We added 103 estimated outlines. We excluded 462 for road, rail or stream clearance, 265 for overlap with water, parking or open space, 44 at the boundary, 10 too close to buildings and 3 overlapping other candidates. These tests can miss real buildings. The confidence score is from the source dataset.

[Housing review](housing-review.csv) covers all 180 previously unnamed residential outlines. We matched 18 to likely directory names inside the outline. These are estimates. The remaining 162 have no reliable name match. Some outlines describe whole blocks. Gate matches count mapped gates within five drawing units of a boundary.

These are spatial checks against the December 2026 OSM and Overture data in the project. They do not establish ground truth or current occupancy. Sector counts use outline centres or review points and fall back to the nearest sector reference where needed. Decorative blocks are excluded. Added outlines are included in the building total.

|Sector|Buildings|Labelled housing|Unlabelled housing|Added estimates|
|---|---|---|---|---|
|1|1267|2|3|2|
|2|429|13|0|0|
|3|1022|17|10|3|
|4|339|28|8|1|
|5|351|23|0|2|
|6|347|45|1|11|
|7|1792|12|17|2|
|8|1784|1|1|3|
|9|254|17|3|2|
|10|344|28|20|2|
|11|200|13|10|2|
|12|511|24|13|0|
|13|329|5|10|2|
|14|736|3|2|2|
|15|1379|3|5|6|
|16|1653|2|0|2|
|17|559|3|4|8|
|18|227|7|18|4|
|19|915|13|9|7|
|20|8|0|0|0|
|21|602|0|1|0|
|22|175|14|12|5|
|23|1770|8|14|6|
|24|584|1|0|24|
|25|393|0|0|0|
|26|1265|0|0|0|
|27|149|0|0|0|
|28|441|0|1|7|
|29|176|0|0|0|
|Total|20001|282|162|103|
