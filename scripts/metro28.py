"""Build metro polylines from the same NCT OpenStreetMap PBF as delhi16."""
import collections,json,sys,osmium as osm
from pathlib import Path
refs=collections.defaultdict(set)
for r in osm.FileProcessor(sys.argv[1]).with_filter(osm.filter.EntityFilter(osm.osm.RELATION)):
 ref=r.tags.get('ref')
 if r.tags.get('route')=='subway' and ref in [*'123456789','AEx']:
  for m in r.members:
   if m.type=='w' and 'platform' not in m.role:refs[m.ref].add(ref)
def xy(v):return [round((v.lon-77.057)*244500),round((28.599-v.lat)*277000)]
lines=[]
for w in osm.FileProcessor(sys.argv[1]).with_filter(osm.filter.EntityFilter(osm.osm.WAY)).with_locations():
 if w.id not in refs or w.tags.get('railway') not in ('subway','light_rail','rail'):continue
 p=[xy(n.location) for n in w.nodes if n.location.valid()]
 if len(p)<2:continue
 tunnel=w.tags.get('tunnel') in ('yes','building_passage') or w.tags.get('location')=='underground'
 lines.append([sorted(refs[w.id])[0],int(tunnel),p])
Path('metro28.json').write_text(json.dumps(lines,separators=(',',':')))
print(len(lines),collections.Counter(r for r,t,p in lines),sum(t for r,t,p in lines))
