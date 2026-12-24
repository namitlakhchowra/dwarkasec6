# Delhi NCT coverage

The December 2026 city layer adds geographic footprints and transport data outside the original Dwarka illustration. It covers the entire NCT boundary, not surrounding NCR cities. Counts are source feature records; large features crossing regions may appear in multiple region files.

|Feature|Records|
|---|---:|
|Building outlines|240,151|
|Streets|115,641|
|Lanes|26,759|
|Paths|12,742|
|Avenues|7,673|
|Parks|3,834|
|Housing areas|1,689|
|Schools|849|
|Markets|207|
|Hospitals|110|
|Named directory records|17,842|
|Locality entries|730|
|Metro station records|216|
|Bus stop records|6,102|

Source: [OSM NCT extract](https://download.openstreetmap.fr/extracts/asia/india/national_capital_territory_of_delhi-latest.osm.pbf) (ODbL); Delhi Buses Open Transit Data static GTFS. This is an illustrated map, not a verified survey: mapped features may be incomplete, duplicate records may exist, and appearances and access paths are not site-verified.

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
