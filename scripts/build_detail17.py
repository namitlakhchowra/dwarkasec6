import osmium as o,shapely as sh,collections,json,sys,math
from pathlib import Path
base=Path('delhi16');out=Path('detail17');out.mkdir(exist_ok=True)
man=json.loads((base/'manifest.json').read_text());city=sh.Polygon(man[0]);sh.prepare(city)
def xy(v):return [round((v.lon-77.057)*244500),round((28.599-v.lat)*277000)]
def coords(r):return [xy(n.location) for n in r if n.location.valid()]
chunks=collections.defaultdict(list);counts=collections.Counter();holes={};poi={};cross={};orient={}
def key(p):return tuple(sorted(map(tuple,p[:-1])))
def add(k,p,m=None):
 if not p:return
 x,y=zip(*p);l,t,r,b=min(x),min(y),max(x),max(y)
 if not sh.intersects(city,sh.box(l,t,r+1,b+1)):return
 counts[k]+=1
 for i in range((l-110)//4096,(r+110)//4096+1):
  for j in range((t-110)//4096,(b+110)//4096+1):chunks[f'{i}_{j}'].append([k,p,m])
for w in o.FileProcessor(sys.argv[1]).with_areas():
 a=w.tags
 if w.is_area():
  if not w.from_way():
   for r in w.outer_rings():
    h=[coords(q) for q in w.inner_rings(r)];h=[v for v in h if len(v)>=4]
    if h:holes[key(coords(r))]=h
  continue
 if w.is_relation():continue
 n=a.get('name:en')or a.get('name','');rail=a.get('railway');hw=a.get('highway')
 if w.is_node():
  if not w.location.valid():continue
  v=xy(w.location)
  if hw=='crossing' and a.get('crossing')!='no':cross[w.id]=v
  if a.get('natural')=='tree':add('tree17',[v])
  if a.get('amenity') in ('bench','shelter','waste_basket'):add(a['amenity'],[v])
  if hw=='street_lamp':add('lamp17',[v])
  if rail in ('station','halt') and a.get('station')!='subway' and a.get('subway')!='yes' and n and sh.contains_xy(city,*v):poi[n,'rail']=[*v,n,'Railway station','rail']
  continue
 if not w.is_way():continue
 if hw and hw not in ('path','cycleway','footway','steps','pedestrian'):
  for i,q in enumerate(w.nodes):
   if q.ref in cross and len(w.nodes)>1:
    v=w.nodes[max(0,i-1)].location;u=w.nodes[min(len(w.nodes)-1,i+1)].location
    if v.valid() and u.valid():
     x,y=xy(v);X,Y=xy(u);orient[q.ref]=[round(math.atan2(Y-y,X-x),3),24 if hw in ('primary','secondary','trunk') else 13]
  if n and hw in ('primary','secondary','tertiary','trunk','residential','living_street','unclassified','service'):
   p=coords(w.nodes)
   if p:
    x,y=p[len(p)//2];k=(n,x//5000,y//5000)
    if sh.contains_xy(city,x,y):poi[k]=[x,y,n,'Road','street']
 k=None
 if rail=='rail' and a.get('tunnel')!='yes':k='rail17'
 elif rail=='platform':k='platform17'
 elif a.get('aeroway') in ('runway','taxiway','apron'):k=a['aeroway']
 elif a.get('natural') in ('tree_row','sand','scrub'):k=a['natural']
 elif a.get('landuse') in ('farmland','orchard','industrial','commercial','construction','grass'):k=a['landuse']
 elif a.get('barrier') in ('hedge','city_wall','fence','wall'):k=a['barrier']
 elif a.get('leisure')=='pitch':k='pitch17'
 elif a.get('amenity')=='parking' and a.get('parking') not in ('underground','multi-storey'):k='parking17'
 if k:
  p=coords(w.nodes)
  if len(p)>1:add(k,p,[int(w.is_closed()),a.get('sport',''),a.get('bridge','')])
for q,v in cross.items():
 if q in orient:add('cross17',[v],orient[q])
for name in man[2]:
 data=json.loads((base/(name+'.json')).read_text())
 for j,f in enumerate(data):
  if f[0] not in ('building','water','housing','wood','meadow','park','yard','school','hospital','market'):continue
  h=holes.get(key(f[1]))
  if h:chunks[name].append(['void',j,h]);counts['ringCopies']+=1
def dump(fn,v):(out/fn).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')))
for k,v in chunks.items():dump(k+'.json',v)
dump('directory.json',list(poi.values()));dump('index.json',[list(chunks),counts,len(poi)])
print(counts,len(chunks),len(poi))
