# Delhi Explorer

[Explore Delhi](https://exploredelhi.vercel.app/) in a pixel-art view. New online visits start at India Gate. Open Map → Highlights for 40 featured destinations across Delhi. Dwarka sectors remain available through search and the Sectors filter. For local use, serve the repository over HTTP (for example, `python3 -m http.server 8000`); opening index.html directly only provides the embedded Dwarka fallback.

### Production build

Run `node scripts/publish.cjs` to build the static site in `dist/`. Serve that directory over HTTP to test the compressed map and directory. Vercel runs this build on deployment. Plain JSON remains available for browsers without gzip decoding. Run `node scripts/contact30.cjs` from the project root to check movement.

### Play with friends

Open **Travel → Play with friends → Create room**. Share the 12-character code privately. Up to three friends can enter it under **Join room**. Close Travel to resume exploring. Use **Find on map** to pin a friend's current spot and **Go here** to meet there. Map markers move live, while meeting pins stay where you placed them.

The host must stay online. Refreshing or closing the host page ends the room. Players in interiors, on the Metro or in a time trial appear away. Traffic, time settings and vehicles remain local to each player. Only share the code with people you trust. Anyone with it can join, and WebRTC connections can reveal IP addresses. No device GPS, camera, microphone or chat is used.

Multiplayer loads PeerJS 1.5.4 on demand from jsDelivr with unpkg as a fallback and uses PeerJS cloud signaling. Some networks block direct connections. Solo play works without the multiplayer service. Use HTTPS or localhost. Test room behavior with `node scripts/friends36.cjs`.

In street view, arrows point toward distant friends. If signaling drops, the game retries while keeping active connections open. If a direct connection closes, the guest can retry with the same code while the host is still online.

### Closed circuits

Choose **Travel → Time trials** and select Garden Loop or River Chicane. After the countdown, steer with the arrow keys, WASD or by dragging on the track. Follow the yellow gates in sequence and cross the finish line going forward. Barrier contact adds a one-second penalty. Press R to retry or Escape to return to your previous location. Each fictional circuit has a separate local best time.

### Streets and Metro

Junctions alternate green, amber and a brief all-red clearance. Cross traffic waits while the other direction moves. With street activity enabled, use **Travel → Metro → Find a passing train** to locate a surface track. Trains use simulated timings. Boarding still requires a station.

The production build generates a map layer with major roads and the Yamuna. Opening the map loads it on demand. Run `node scripts/contact30.cjs` to test traffic, circuits, Metro geometry and collisions.

### Getting around

Open **Travel** to choose a vehicle. Steer with the arrow keys, WASD or the joystick. Use the **Car speed** slider in Travel or press `[` and `]` while driving to adjust the maximum speed from 25% to 150%. The browser remembers your setting. Buildings block movement. You can cross trees, compound walls, water and traffic. The map boundary still applies.

### Building details and traffic

At street-level map zoom, tap a loaded footprint away from a label to see available mapped height, floor count and colour information. Some older illustrated areas and bespoke landmarks have their own artwork. Tall buildings retain mapped measurements but are compressed to at most 99 world units of vertical projection. The second mapped wall colour is used as trim. Named colours and material shades are approximations. Balcony spans, glazing, grille details, plants and rooftop equipment are illustrations. The source has no verified balcony layouts.

The embedded supplement uses December 2026 OpenStreetMap NCT data (© OpenStreetMap contributors, ODbL 1.0). Rebuild from the project root using pyosmium with `python3 scripts/survey29.py nct.pbf`. It updates the inline lookup in index.html. The geometry key uses the first and last two projected vertices and point count. An audit found 2,189 matching road geometry keys with posted speed data. Traffic uses these as speed caps where available. Player controls keep accelerated exploration speeds.

Ambient traffic can transfer across matching road endpoints on the same level while respecting mapped one-way directions. Signals, queues, steering and indicators are simulated. Short, disconnected or unsupported segments can still recycle vehicles. Turn restrictions, interior junctions and real traffic conditions are incomplete.

### Metro map and Delhi lighting

Open Map → Metro to see mapped line colours, dashed underground sections and station dots. White rings mark stops associated with more than one service reference in the local network. Tap a station to see the lines serving it. The route data is a snapshot and can contain gaps. Street trains use matching track colours where available. Rebuild metro28.json with `python3 scripts/metro28.py nct.pbf` using pyosmium and the same OpenStreetMap NCT extract as delhi16 (© OpenStreetMap contributors, ODbL 1.0).

Street settings → Light defaults to Delhi time (IST). Seasonal dawn and dusk are approximate.

### Neighbourhood map

Zoom in between the NCT overview and street view for a tiled map with building outlines, parks, roads, railways and water. Road names follow the direction of mapped segments where they fit. The 1,267 local images load by viewport. Enter decimal latitude and longitude in search (for example `28.61272, 77.22949`) to check a point inside Delhi. Go here uses nearby walkable ground if necessary.

The street and neighbourhood views include an additional 197,990 estimated footprints in 531 regions. See [coverage and limitations](COVERAGE.md). The full-city overview remains simplified.

### Pixel detail

Use Street settings → Pixel detail. Auto renders at 2× per axis on typical street views and drops to 1× on large views. High requests 2× for larger views within canvas limits. Light uses 1×. Zoom and tap coordinates stay in world units. The overview and original raster tiles retain their source resolution.

On Auto, new street tiles use standard detail at speed. At lower speeds the previous page remains visible as the sharper version renders. High retains the previous resolution policy. Repeated collision and traffic checks use local spatial indexes. Dense daytime views cache a shadow layer with an extra 64 world units around the viewport.

The renderer caches 512- or 1024-pixel square street tiles. Estimated RGBA storage for cached street tiles is capped at 40 MiB on touch layouts and 72 MiB on desktop. Very wide views use standard tiles. This budget excludes other canvases, images and browser overhead.

### Neighbourhood walks

Open Map → Highlights and choose Go here. Search also includes individual colleges and IGI terminals.

- Connaught Place uses the mapped Inner, Middle and Outer Circle roads with cream colonnades and double lamps.
- Chandni Chowk adds shop awnings, balconies and wires along the smaller market lanes.
- Lutyens’ Delhi uses low garden houses, hedges and planted avenues around Akbar Road.
- Hauz Khas includes the lakeshore, the two madrasa wings, the tomb of Feroz Shah Tughlaq and village lanes.
- MAIT in Rohini Sector 22 uses the education perimeter (OpenStreetMap way 1123780371), campus buildings, three gates, sports fields and two fountains. Search MAIT to see the campus and 16 destinations including blocks 1–8 and 11, the circular library, auditorium and administration building. Façades, planting, signs and pedestrian paving are illustrations.
- North Campus uses the mapped grounds of Hindu, St Stephen’s, Miranda House, Ramjas, Kirori Mal and Hansraj to vary the architecture.
- IGI Airport includes terminal buildings and four illustrated runway paths. Select IGI Airport · Runway view with street activity enabled to see an aircraft pass.
- Nehru Place uses commercial façades and paving along pedestrian routes.

Footprints, historic outlines and runway endpoints come from the existing OpenStreetMap NCT extract. District boundaries, architecture, foliage, storefronts and signs are interpretive. Aircraft are simulated. The explorer does not represent current flight information or real-world access permissions.


Walk with WASD or the arrow keys. Hold Shift to run, B to open Travel, E to enter or leave selected shops, L for labels and M for the map. Zoom with the wheel or plus and minus. Search for a sector number, a metro station or a place, select a result and choose **Go here** to move to a nearby street. Search for **Enterable** to find illustrated shops. The last outdoor position is saved in the browser when storage is available.

## Street and landscape detail

The detail17 layer streams separately in 590 regions. It includes conventional railways and platforms, pedestrian crossings, street furniture, land use, parking surfaces and the interior rings of mapped courtyards and water polygons. It adds searchable road and railway station references. Long streets can have multiple search points. Illustrations for parked vehicles, trees, storefronts, narrow lanes and road widths use approximations. The full-city overview remains simplified. The original central Dwarka phone tiles retain their existing illustration.

This data comes from the same OpenStreetMap extract as delhi16, under ODbL 1.0. Run `python3 scripts/build_detail17.py nct.pbf` in the repository root with the original extract and existing delhi16 regions. Interior rings reference base feature indices and must be rebuilt after any change to the base data. The keys embedded in index.html must match detail17/index.json.

## Delhi NCT expansion

The NCT streets, named areas and public landmarks are derived from the [December 2026 OpenStreetMap France NCT extract](https://download.openstreetmap.fr/extracts/asia/india/national_capital_territory_of_delhi-latest.osm.pbf), using relation 1942586 and the same local coordinate grid as Dwarka. The current version adds both tagged ways and multipolygon outer rings. The new layer has 453,167 building records (242,206 OSM, 210,961 independent inferred footprints), 1,267 streamed regions, 18,718 named directory records, 216 mapped metro station records, and 6,102 bus stops from [Delhi Open Transit Data](https://otd.delhi.gov.in/). Bus routes reflect static GTFS data; metro trips are simulated from mapped route relations.

### Independent building comparison

The [neighbourhood audit](delhi16/neighbourhood-audit.csv) groups 827 named locality/sector reference points by nearest geographic point (an approximation, not official ward boundaries). We screened 530,805 detections from Microsoft's [Global ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints) tiles 123121303 and 123121312 from the 2026-11-12 dataset. Accepted detections require at least 0.90 source confidence, a valid footprint of plausible size, and no substantial overlap with existing footprints, mapped ground roads or water. The detailed Dwarka area is retained rather than automatically edited. The report records 3,070 unmatched high-confidence candidates in Dwarka for review, and rejected candidates elsewhere. Microsoft data is licensed under [CDLA Permissive 2.0](CDLA-Permissive-2.0.txt). The OSM-derived additions are ODbL 1.0.

### Visual realism

The renderer uses mapped colours, materials, roof forms, levels and heights where present; taller buildings are vertically compressed for the illustrated view. Unknown facades use clearly illustrative DDA, Old Delhi and residential palettes. Named housing areas with mapped gates may have illustrated boundary details, and gate positions may be inferred where no mapped gate exists. Mapped road width/lanes, service type, bridge and tunnel tags guide the road rendering; the walking surface models crossings in two dimensions rather than simulating true vertical levels. Footbridges use pedestrian deck details. The four bespoke public landmark illustrations draw on actual mapped sites and public architectural descriptions: [India Gate](https://delhitourism.gov.in/tourist_place/india_gate.html), [Red Fort](https://whc.unesco.org/en/list/231/), [Lotus Temple](https://www.incredibleindia.gov.in/en/delhi/delhi/lotus-temple), and [Akshardham](https://www.incredibleindia.gov.in/en/delhi/delhi/akshardham-temple). They are not survey-grade exterior models.

Only nearby detailed geometry loads at once. The old detailed Dwarka layer and static map tiles are preserved. This covers the NCT, not the entire Delhi NCR. Neither satellite-level completeness nor individual facade accuracy is guaranteed.

### Rebuild

Install Python packages `osmium shapely numpy pillow`. Use the December 2026 OSM PBF, the two Microsoft gzip files listed in the [2026-11-12 dataset index](https://bfppub.blob.core.windows.net/%24web/2026-11-12/dataset-links.csv). Run against a fresh output directory before integrating its generated manifest:

```sh
python3 scripts/build_delhi_osm.py --html index.html --pbf nct.pbf --output delhi-new
python3 scripts/audit_delhi_footprints.py --html index.html --output delhi-new --ms 123121312.gz 123121303.gz
```

See [coverage notes](COVERAGE.md) for measured coverage, caveats and audit results.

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

Tap or click a visible point to walk towards it. A local path search tries to go around obstacles and shows the route as dots. Narrow openings or very long detours may stop the walk short. The joystick and movement keys override a tap. Footsteps follow distance travelled, with short movement steps for collision detection.

## Building coverage

The map includes 8,117 additional footprints from [Overture Maps Buildings](https://docs.overturemaps.org/guides/buildings/) release 2026-12-16.0, including Google Open Buildings, Microsoft ML Buildings and OpenStreetMap contributors. The derived building data is available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Outlines may be inferred or clipped for road clearance. Nine sites with illustrative buildings are listed in Data credits. Search for VBPS to reach the illustrated Vishwa Bharati Public School campus in Sector 6.


## Exploring the streets

Open ☼ to switch between daylight, sunset, night and an eight-minute cycle. Try rain or winter fog. Turn on synthesised street sounds or reduce street activity on slower devices. Traffic, signals, pedestrians and trains are illustrative animations. They do not follow live traffic or train schedules.

The north-up minimap shows the explorer, a local walking route and a bearing to a distant pin. It does not use device location.

## Coverage review

See the [sector audit](COVERAGE.md) for mapped housing, buildings and unresolved outlines. The project uses illustrated facades, approximate palettes and selected mapped gate locations. The Sector 6 market includes named storefronts such as Archies, Lenskart and Puffs ’N’ Cakes. Shop order, appearance, entrances and interiors are artistic approximations.


## Courtyards and lighting

The latest review uses 128 building matches with OSM level, height or colour tags. The renderer caps tall blocks for visibility. Untagged heights, balconies, rooftop equipment, shop colours and signs are illustrated. Mapped service lanes, footpaths, 29 parking areas and nine roundabouts are supplemented by illustrated dividers, 191 parking bays and 62 driveway segments. Society grounds are outdoor spaces. Private home layouts are not included.

Select the eight-minute cycle under ☼ to see shadows shift and lamps come on. Rain adds puddles and reflections. Tree movement and apartment lights are simulated. See the [coverage review](COVERAGE.md) for the spatial checks and remaining gaps.


## Travel and map comparison

Open **Travel** or press **B**. Walk, cycle or steer a car, scooter or e-rickshaw using the usual movement controls. These are free-roam vehicles. The traffic simulation uses denser and slower flows at 08:00–11:00 and 17:00–20:00 Delhi time, with manual overrides. Traffic queues at nearby mapped signals. The explorer can still cross freely.

Go to a Metro station and tap **Ride metro** or press **E**. Choose a connected destination. The boarding station is set automatically. Ride in the coach, tap a bench or aisle, switch to the window view, pause or request the next stop. Line changes are automatic. Cancel returns to the original location. Skip to arrival takes you to the destination. Station sequences follow the mapped network. Tunnel views use nearby mapped track tags and are approximate. Timing and scenery are illustrative.

Driving preloads map regions in the direction of travel and draws simplified local streets and footprints while detailed tiles render. The preview still depends on the network for a new region.

### Streets and landmark labels

The map shows major landmarks, colleges and housing by default. Small businesses are searchable. The map uses OSM plot and block records where available. Entrance styles, platforms, staircases, direction signs, roadside stalls and site art are illustrations. Work sites and open plots are based on mapped land use and can change over time.

The roads19 overlay uses the same NCT extract from © OpenStreetMap contributors (ODbL). Rebuild with Python, osmium and Shapely 2 using `python3 scripts/build_roads19.py /path/to/nct.pbf` from the project root. The overlay contains 3,145 mapped site outlines, 891 drain lines and 207 roundabout polygons. Site outlines indicate mapped perimeters and do not certify the presence of a wall. Road tag counts can include repeated records across tile edges.

The illustration uses 2D layers for bridges and tunnels. Signs use available destination tags. Some U-turn arrows and median markings are inferred from mapped road geometry. The original hand-drawn central Dwarka tiles retain portions of their earlier street art.
