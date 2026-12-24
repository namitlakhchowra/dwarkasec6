# Delhi neighbourhood map revision 27

[Region counts](blocks27/index.json) record 197,990 additional outlines by centroid across 531 grid squares. Padded copies reach 535 regions. The source is Google Open Buildings via Overture Maps Buildings 2026-12-16.0. The derived database and map tiles also use OpenStreetMap contributors and the Microsoft footprints described below. ODbL 1.0 applies to the derived database.

The import tests geometry, compactness, size, clustering and separation from the previous buildings, transport corridors, water, parks and other mapped open ground. New outlines do not intersect one another. This is a spatial filter on one detection source. It cannot verify current existence, building use, floors, access or facade appearance. Some structures are missing or misidentified. The central Dwarka artwork is preserved. The older review counts below apply to their original layers.

Run `python3 scripts/infill27.py /path/to/extracts/*.parquet` with the projected-column Overture extracts used by verify18.py (geom as longitude/latitude WKB and src as the source dataset string). Then run `python3 scripts/atlas27.py`. Dependencies include DuckDB, NumPy, Shapely 2 and Pillow. The blocks27 patches carry forward corresponding build18 corrections and add records marked -2. The atlas uses the same outlines at four world units per pixel and includes 3,875 candidate street labels. Refresh the key sets in index.html from both index files and bump asset paths before republishing.

# Delhi building revision 18

The streamed building corrections apply after the original data and its courtyard references load. Base counts below are historical. The overview and baked central Dwarka artwork retain the previous geometry.

- [Overlap review](build18/review.csv) records 6,948 likely duplicates suppressed in the detailed renderer, plus seven unresolved near-overlaps. The screen uses intersection over larger area of at least 88%, or a Microsoft candidate with at least 75% of its area covered. Two underground structures were separately suppressed after matching their OSM tags.
- [Candidate comparison by region](build18/corroboration.csv) covers low-confidence Microsoft detections and Dwarka detections, including previously mapped candidates. 684,143 Google Open Buildings records from Overture Maps 2026-12-16.0 were used for comparison. 910 outlines passed an intersection-over-union threshold of 0.65 and checks against existing buildings, buffered infrastructure and water. The unmatched 273,975 candidates are unresolved. Lack of overlap is inconclusive because Overture integrates several sources and does not include every raw detection. The original central artwork is protected from automatic replacement.
- The streamed renderer classifies DDA and cooperative housing using explicit society names and spatial containment, plus mapped building types for houses, apartments and commercial uses. Subtypes can be wrong. Roof placement follows the longest footprint edge. Balcony, terrace and arcade designs are illustrations. Heights use mapped metres or floor counts where present and visual estimates elsewhere, with a 99-pixel cap. No citywide photographic colour verification was available.
- Connaught Place arcade reference: [Connaught place building.JPG](https://commons.wikimedia.org/wiki/File:Connaught_place_building.JPG), Wikimedia Commons, CC BY-SA 3.0. The photograph was used for visual reference only and is not distributed. Other colours are mapped tags or illustrative palettes.

The derived corrections use the same ODbL 1.0 and CDLA data credits described below. Overture building sources include Google Open Buildings. For reproduction use scripts/audit18.py, scripts/verify18.py with the two Microsoft gzip paths, and scripts/underground18.py with the OSM PBF. verify18.py expects DuckDB extracts named /tmp/o18-*.parquet with geom as WKB and src as the first source dataset, from the [Overture building collection](https://stac.overturemaps.org/2026-12-16.0/buildings/building/collection.json), partitions 00398, 00404, 00405, filtered to 76.83–77.36 E and 28.40–28.89 N. Rebuild the embedded buildKeys18 index after regeneration.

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
