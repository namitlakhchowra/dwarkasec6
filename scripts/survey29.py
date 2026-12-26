"""Supplement delhi16 with OSM measurements and posted speeds. Usage: python3 scripts/survey29.py nct.pbf"""
from pathlib import Path
import osmium as o, re,sys,json,collections
def xy(v):return [round((v.lon-77.057)*244500),round((28.599-v.lat)*277000)]
def key(p):return ','.join(map(str,[*p[0],*p[1],*p[-2],*p[-1],len(p)]))
def num(s,cap):
 m=re.fullmatch(r"([0-9]+(?:[.][0-9]+)?)\s*(m|metres?|meters?|ft|feet|'|km/h|mph)?",s.strip().lower())
 if not m:return None
 n=round(float(m[1])*(.3048 if m[2] in ('ft','feet',"'") else 1.60934 if m[2]=='mph' else 1),2)
 if 0<n<=cap:return int(n) if n.is_integer() else n
base=json.loads(Path('index.html').read_text().split('cityPlaces]=')[1].split(';\n')[0])[2]
dw={key(f[1]) for f in base if f[0]=='building'}
roads={};details={};stats=collections.Counter()
for w in o.FileProcessor(sys.argv[1]).with_locations().with_areas():
 a=w.tags
 if w.is_way() and a.get('highway') in ('primary','motorway','trunk','secondary','tertiary','unclassified','living_street','residential','primary_link','secondary_link','motorway_link','trunk_link'):
  limit=num(a.get('maxspeed',''),140)
  if limit:
   p=[xy(n.location)for n in w.nodes if n.location.valid()]
   if len(p)>1:roads[key(p)]=limit
 if not (w.is_way() or w.is_area() and not w.from_way()) or 'building' not in a:continue
 h=num(a.get('height') or a.get('building:height',''),350)
 lv=num(a.get('building:levels',''),100)
 tags={k:a[t] for k,t in [('c','building:colour'),('r','roof:colour'),('mat','building:material'),('roofmat','roof:material')] if t in a}
 if h:tags['h']=h
 if lv:tags['lv']=lv
 if not tags:continue
 for nodes in ([w.nodes] if w.is_way() else w.outer_rings()):
  p=[xy(n.location)for n in nodes if n.location.valid()]
  if len(p)<4:continue
  k=key(p)
  if k in dw or lv and lv>11 or h and ('height' not in a or re.search("ft|feet|'",a.get('height',''))) or h and lv and abs(h/3-lv)>.5:
   details[k]=tags;stats.update(tags.keys())
print(stats,len(details),len(roads))
# Keep the lookup embedded so the first decoded region always has the attributes.
html=Path('index.html')
source=html.read_text()
marker='const [survey29,speeds29]='
a=source.index(marker)+len(marker)
b=source.index('\n',a)
html.write_text(source[:a]+json.dumps([details,roads],separators=(',',':'))+source[b:])
