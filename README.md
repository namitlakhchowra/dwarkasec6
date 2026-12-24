# Delhi Explorer

[Explore Delhi](https://dwarkasec6.vercel.app/) in a pixel-art view. The original detailed Dwarka area is retained within a city-wide environment. For local use, serve the repository over HTTP (for example, `python3 -m http.server 8000`); opening index.html directly only provides the embedded Dwarka fallback.

Walk with WASD or the arrow keys. Hold Shift to run, B to open Travel, E to enter or leave selected shops, L for labels and M for the map. Zoom with the wheel or plus and minus. Search for a sector number, a metro station or a place, select a result and choose **Go here** to move to a nearby street. Search for **Enterable** to find illustrated shops. The last outdoor position is saved in the browser when storage is available.

## Delhi NCT expansion

The new city geometry is derived from the [OpenStreetMap France NCT extract](https://download.openstreetmap.fr/extracts/asia/india/national_capital_territory_of_delhi-latest.osm.pbf), following OSM relation 1942586. It uses the same local coordinate system and illustration renderer as Dwarka. The data includes 240,151 building outlines outside the existing Dwarka dataset, 1,172 streamed regions, 17,842 named records including 730 locality entries, 216 mapped metro station records and 6,102 bus stop records from the [Delhi Open Transit Data feed](https://otd.delhi.gov.in/). Bus routes reflect static GTFS data; metro trips are simulated from mapped OSM route relations, not live schedules. See [coverage notes](COVERAGE.md).

The overview is rendered from geographic data and local tiles load on demand as you explore. Only recently used region and tile data are retained in memory. Existing custom Dwarka illustrations are preserved; outside Dwarka, building heights, colours, landmarks and other decoration use mapped attributes where available and otherwise illustrative defaults. Neither satellite-level completeness nor individual building visual accuracy is guaranteed. This covers the NCT boundary, not the entire Delhi NCR.

## Geography and illustrations

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The OpenStreetMap-derived database in index.html is provided under the same licence. It uses the [BBBike New Delhi extract](https://download.bbbike.org/osm/bbbike/NewDelhi/) from December 2026 and the original Sector 6 data. The city outline uses Dwarka relation 2816412 and mapped sector polygons. The local coordinate grid is north-up with x = (longitude − 77.057) × 244500 and y = (28.599 − latitude) × 277000.

Sector 15 uses an approximate search point near Bharat Vihar. Sector 16 uses a locality point. Smaller localities appear where mapped. Sector 6 has extra handcrafted details. Colours, heights, trees, shops, interiors and gate positions are illustrations. Coverage varies with the source map. This is for exploration and is not intended for navigation.

## Place finder

Select a category or search a name, abbreviation or sector. Press Enter to select the first result. Choose **Show more** for additional results. Click a marker or tap an open spot inside the map to set a pin, then choose **Go here**. Entries marked “Mapped facility” are unnamed amenities in the source data. The map includes an extra area around Dwarka Mor Metro for access to the station. Locations, classifications and sector assignments are approximate.

## Additional coverage

- 1,974 inferred buildings from [Microsoft Global ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints), India tile 123121303, February 2026. These passed a 0.90 confidence threshold and overlap checks. The handcrafted Sector 6 area is excluded from this layer.
- Over 2,470 additional directory entries from [Overture Maps Places](https://docs.overturemaps.org/guides/places/), release 2026-12-16.0. The selection includes Overture, Meta, Microsoft, DAC, PinMeTo, Uberall and AllThePlaces. Listings can be outdated or duplicated. Arrival points use nearby walkable ground and may be some distance from a real entrance.

These additional datasets use [CDLA Permissive 2.0](CDLA-Permissive-2.0.txt), except AllThePlaces (CC0). See **Data credits** in the app for details.

## Sector 7 and Palam Extension

The walkable boundary extends beyond the sector polygons to include the Ramphal Chowk commercial streets, Palam Extension and part of Palam Village. Neighbourhood labels, the chowk pin and the market entry point are approximate. The highlighted sector outline follows the source polygon. Search for **Sector 7 Market** to visit the commercial street or **Water Body Park Ramphal Chowk** to see the pond.

## Phone controls

Drag the gold thumbstick to move. Drag a short distance to slow down. Tap Run or choose a mode in Travel. Pinch to zoom while exploring or using the map. Tap the search field or the menu beside it to open the directory. Select a place and tap Go here. Tap Back to keep a destination marked while you explore.

## Mobile rendering

The hosted touch layout uses 512 × 512 WebP tiles in `map14/`. The file name is the grid column and row separated by an underscore. The map draws a cropped overview until the visible tiles arrive. Movement warms the next strip of tiles. The browser keeps up to 24 tile references. Desktop and standalone file views retain the embedded canvas renderer.

The images use the same geographic data and credits listed above. If changing the geography or drawing code, refresh the images from `paintBlock(i,j)` after the standalone renderer initializes. Regenerate the overview with reduction 10, the available tile keys and the Sector 6 walls and shop coordinates from `build()` together. Use a new asset directory for changed tiles to avoid stale caches.

## Terrain and movement update

The December 2026 BBBike New Delhi OpenStreetMap extract supplies road names and ground types including pitches, pools, wetlands, the golf course and campuses. The map uses illustrative tree placement, playing surfaces, lake and garden details. Building height is compressed where the projected roof would hide a road. The exploration area is approximate and the artwork contains no Google Earth imagery.

Tap or click a visible point to walk towards it. A local path search tries to go around obstacles and shows the route as dots. Narrow openings or very long detours may stop the walk short. The joystick and movement keys override a tap. Footsteps follow distance travelled, with short movement steps for collision detection. Streams allow crossings on mapped roads and paths.

## Building coverage

The map includes 8,117 additional footprints from [Overture Maps Buildings](https://docs.overturemaps.org/guides/buildings/) release 2026-12-16.0, including Google Open Buildings, Microsoft ML Buildings and OpenStreetMap contributors. The derived building data is available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Outlines may be inferred or clipped for road clearance. Nine sites with illustrative buildings are listed in Data credits. Search for VBPS to reach the illustrated Vishwa Bharati Public School campus in Sector 6.


## Exploring the streets

Open ☼ to switch between daylight, sunset, night and an eight-minute cycle. Try rain or winter fog. Turn on synthesised street sounds or reduce street activity on slower devices. Traffic, signals, pedestrians and trains are illustrative animations. They do not follow live traffic or train schedules.

The north-up minimap shows the explorer, a local walking route and a bearing to a distant pin. It does not use device location. Drop a pin in Map and choose **Report missing place** to review a draft on GitHub. Check the approximate coordinates before posting. No report is sent automatically.

## Coverage review

See the [sector audit](COVERAGE.md) for mapped housing, buildings and unresolved outlines. The project uses illustrated facades, approximate palettes and selected mapped gate locations. The Sector 6 market includes named storefronts such as Archies, Lenskart and Puffs ’N’ Cakes. Shop order, appearance, entrances and interiors are artistic approximations.


## Courtyards and lighting

The latest review uses 128 building matches with OSM level, height or colour tags. The renderer caps tall blocks for visibility. Untagged heights, balconies, rooftop equipment, shop colours and signs are illustrated. Mapped service lanes, footpaths, 29 parking areas and nine roundabouts are supplemented by illustrated dividers, 191 parking bays and 62 driveway segments. Society grounds are outdoor spaces. Private home layouts are not included.

Select the eight-minute cycle under ☼ to see shadows shift and lamps come on. Rain adds puddles and reflections. Tree movement and apartment lights are simulated. See the [coverage review](COVERAGE.md) for the spatial checks and remaining gaps.


## Travel and map comparison

Open **Travel** or press **B**. Walk, cycle or steer a car, scooter or e-rickshaw using the usual movement controls. These are free-roam vehicles. The traffic simulation uses denser and slower flows at 08:00–11:00 and 17:00–20:00 Delhi time, with manual overrides. Traffic queues at nearby mapped signals. The explorer can still cross freely.

Choose a boarding station and destination to ride a simulated metro between 11 stations from Dwarka Mor to Sector 21 and onward to Yashobhoomi. The animation compresses time, includes a transfer at Sector 21 where applicable and finishes near the station exit. Local Blue Line and Airport Express travel is supported. The Grey Line beyond Dwarka is outside this itinerary.

Search for bus route numbers such as 764. Select a stop and tap its name for all routes. The nearest stop is listed in Travel. Stop and route associations come from [Delhi Open Transit Data](https://otd.delhi.gov.in/data/static/), Delhi Buses static GTFS v32. These are static records, not live times.

Open **Map**, select a pin and press **Satellite**. Click the footprint view to recenter both panes. Google Maps imagery loads directly in an online embed. Its scale, availability and capture date can differ from the footprint drawing. An Earth link opens the same coordinates. No imagery is bundled with the project.

The map uses OSM plot and block records where available. The satellite view and directory retain useful details while small businesses remain searchable without permanent shop labels. Entrance styles, platforms, staircases, direction signs, roadside stalls and site art are illustrations. Work sites and open plots are based on mapped land use and can change over time.
