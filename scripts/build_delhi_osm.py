import argparse, osmium as o, shapely as sh, json, collections, math, os, re, zipfile,csv,io
from PIL import Image, ImageDraw
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--html',required=True);ap.add_argument('--pbf',required=True);ap.add_argument('--bus',required=True);ap.add_argument('--output',required=True);args=ap.parse_args()
s=Path(args.html).read_text()
old,districts,features,oldplaces=json.loads(s.split('cityPlaces]=')[1].split(';\n')[0])
dw=sh.Polygon(old);sh.prepare(dw)
file=args.pbf
out=Path(args.output);out.mkdir(exist_ok=True)
def xy(v):return [round((v.lon-77.057)*244500),round((28.599-v.lat)*277000)]
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')))
border=set();lines=[];refs=set()
for r in o.FileProcessor(file).with_filter(o.filter.EntityFilter(o.osm.RELATION)):
 if r.id==1942586:border={m.ref for m in r.members if m.type=='w' and m.role!='inner'}
 if r.tags.get('route')=='subway':
  ms=[m.ref for m in r.members if m.type=='n' and ('stop' in m.role or 'platform' in m.role or not m.role)]
  if ms:lines.append([r.tags.get('ref',''),r.tags.get('name',''),ms]);refs.update(ms)
boundary=[]
for w in o.FileProcessor(file).with_filter(o.filter.EntityFilter(o.osm.WAY)).with_locations():
 if w.id in border:
  p=[xy(n.location)for n in w.nodes if n.location.valid()]
  if len(p)>1:boundary.append(sh.LineString(p))
rings=sh.get_parts(sh.polygonize(boundary))
assert len(rings),len(boundary)
city=max(rings,key=lambda g:g.area).simplify(5);sh.prepare(city)
print('boundary',city.bounds,len(city.exterior.coords),flush=True)
bds=list(city.bounds);west,north=(math.floor(v/512)*512 for v in bds[:2]);east,south=(math.ceil(v/512)*512 for v in bds[2:])
dim=[west,north,east-west,south-north]
chunks=collections.defaultdict(list); counts=collections.Counter();pois=[];areas=[];railnodes={};signal=[]
def point(p,n,k,detail=''):
 if n and 2<len(n)<110 and sh.contains_xy(city,*p) and not sh.contains_xy(dw,*p):pois.append([*p,n,detail,k])
def category(a):
 if a.get('railway') in ('station','halt') and (a.get('station')=='subway' or a.get('subway')=='yes'):return 'station'
 if a.get('place') in ('suburb','neighbourhood','quarter','village','town','hamlet'):return 'locality'
 if a.get('amenity') in ('school','college','university'):return 'school'
 if a.get('amenity') in ('hospital','clinic'):return 'hospital'
 if a.get('landuse')=='residential':return 'housing'
 if a.get('leisure') in ('park','garden','nature_reserve'):return 'park'
 if a.get('shop')=='mall' or a.get('amenity')=='marketplace':return 'market'
 if a.get('tourism') in ('attraction','museum','gallery','zoo') or a.get('historic'):return 'landmark'
 if a.get('leisure') in ('sports_centre','stadium'):return 'park'
 if a.get('highway')=='bus_stop':return 'bus'
 if a.get('shop') or a.get('amenity') in ('library','restaurant','cafe','bank','pharmacy','community_centre','place_of_worship'):return 'poi'
 return None
def paintkind(a,closed):
 h=a.get('highway','');n=a.get('natural','');l=a.get('landuse','');le=a.get('leisure','');am=a.get('amenity','')
 if h in ('motorway','trunk','primary','secondary','motorway_link','trunk_link','primary_link','secondary_link'):return 'avenue'
 if h in ('tertiary','tertiary_link','residential','unclassified','living_street'):return 'street'
 if h in ('service','track','pedestrian'):return 'lane'
 if h in ('footway','path','cycleway','steps'):return 'path'
 if a.get('railway') in ('subway','light_rail') and a.get('tunnel') not in ('yes','building_passage') and a.get('location')!='underground':return 'metro'
 if a.get('waterway') in ('river','canal','stream','drain'):return 'stream'
 if not closed:return None
 if a.get('name:en',a.get('name'))=='India Gate' and a.get('historic')=='monument':return 'building'
 if a.get('name:en',a.get('name'))=='Red Fort' and a.get('historic')=='castle':return 'fort'
 if a.get('building') not in (None,'no','construction','roof'):return 'building'
 if a.get('building')=='construction' or l in ('construction','brownfield','industrial','commercial','railway'):return 'yard'
 if n=='water' or l=='reservoir':return 'water'
 if n=='wetland':return 'wetland'
 if n in ('wood','scrub') or l=='forest':return 'wood'
 if l in ('farmland','grass','meadow','orchard','greenfield') or n=='grassland':return 'meadow'
 if le in ('park','garden','recreation_ground','nature_reserve'):return 'park'
 if le=='pitch':return 'court'
 if le=='playground':return 'play'
 if le=='swimming_pool':return 'pool'
 if l=='residential':return 'housing'
 if am in ('school','college','university'):return 'school'
 if am=='hospital':return 'hospital'
 if am=='marketplace' or l=='retail':return 'market'
 if am=='parking':return 'lot'
 if a.get('aeroway') in ('apron','runway','taxiway','aerodrome'):return 'yard'
 return None
allf=[];gatepts=[];roadstats=collections.Counter();attrstats=collections.Counter();seenarea=set()
def num(x):
 try:return float(re.match(r'^\s*(\d+(?:\.\d+)?)',str(x)).group(1))
 except:return None
def attr(a):
 m={k:v for k,t in [('c','building:colour'),('r','roof:colour'),('shape','roof:shape'),('mat','building:material'),('type','building'),('roofmat','roof:material')] if (v:=a.get(t))}
 if 'height' in a and (h:=num(a['height'])):m['h']=h
 return m
def roadattr(a):
 m={}
 for k,t in [('bridge','bridge'),('tunnel','tunnel'),('layer','layer'),('service','service'),('surface','surface'),('sidewalk','sidewalk'),('highway','highway')]:
  if t in a and a[t]!='no':m[k]=a[t]
 if 'width' in a and (w:=num(a['width'])):m['w']=round(w*2.5,1)
 if 'lanes' in a and (ln:=num(a['lanes'])):m['lanes']=int(ln)
 return m
def add(k,p,n,a):
 if len(p)<2:return
 l,t,r,b=sh.LineString(p).bounds
 if not sh.intersects(city,sh.box(l,t,r+1,b+1)) or (sh.contains_xy(dw,(l+r)/2,(t+b)/2) and k!='water'):return
 if k=='building':
  if (r-l)*(b-t)<12:return
  try:lv=max(1,min(11,round(float(a.get('building:levels') or float(a['height'].split()[0])/3)))) 
  except:lv=0
  usage='school' if a.get('building')=='school' else 'hospital' if a.get('building')=='hospital' else 'lot'
  m=attr(a)
  if n=='India Gate':m['mon']='india';lv=14;m['h']=42
  if n=='Lotus Temple':m['mon']='lotus'
  if n=='Akshardham' and a.get('building')=='temple':m['mon']='akshar'
  if n=='Lahori Gate' and a.get('historic')=='city_gate':m['mon']='lahori'
  if lv:attrstats['height_or_levels']+=1
  for key in ('c','r','shape','mat','mon'):
   if key in m:attrstats[key]+=1
  f=[k,p,usage,lv,n,0,m] if m else [k,p,usage,lv,n]
 elif k in ('avenue','street','lane','path'):
  m=roadattr(a);f=[k,p,n,m]
  for key in ('bridge','tunnel','service','w'):
   if key in m:roadstats[key]+=1
  if m.get('bridge') and k=='path':roadstats['footbridge']+=1
 elif k=='housing':f=[k,p,n,{'res':a.get('residential',''),'name':n}]
 else:f=[k,p,n]
 allf.append(f);counts[k]+=1
 for i in range(math.floor((l-110)/4096),math.floor((r+110)/4096)+1):
  for j in range(math.floor((t-110)/4096),math.floor((b+110)/4096)+1):chunks[(i,j)].append(f)
for w in o.FileProcessor(file).with_locations().with_areas():
 if w.is_area():
  if w.from_way():continue
  a=w.tags;k=paintkind(a,True);n=a.get('name:en')or a.get('name','')
  if not k or k in ('avenue','street','lane','path','metro','stream'):continue
  for ring in w.outer_rings():
   p=[xy(v.location)for v in ring if v.location.valid()]
   if len(p)<4:continue
   # Skip an outer ring that was already rendered as an ordinary tagged way.
   key=tuple(sorted(map(tuple,p[:-1])));
   if key in seenarea:continue
   add(k,p,n,a);seenarea.add(key)
   if n:
    q=sh.Polygon(p).representative_point();cat=category(a)
    if cat:point([round(q.x),round(q.y)],n,cat)
  continue
 if w.is_node():
  a=w.tags
  if w.id in refs:
   railnodes[w.id]=[xy(w.location),a.get('name:en')or a.get('name',''),a.get('location','')]
  if a.get('highway')=='traffic_signals':signal.append(xy(w.location))
  if a.get('barrier') in ('gate','lift_gate') and w.location.valid():gatepts.append(xy(w.location))
  n=a.get('name:en') or a.get('name','')
  if n:
   k=category(a)
   if k:point(xy(w.location),n,k)
  continue
 if not w.is_way():continue
 a=w.tags;k=paintkind(a,w.is_closed());n=a.get('name:en')or a.get('name','');cat=category(a)if n else None
 if not k and not cat:continue
 p=[xy(v.location)for v in w.nodes if v.location.valid()]
 if len(p)<2:continue
 if cat:
  g=sh.Polygon(p)if w.is_closed() and len(p)>3 else sh.LineString(p)
  q=g.representative_point();point([round(q.x),round(q.y)],n,cat)
 if k:
  if k not in ('avenue','street','lane','path','metro','stream') and len(p)<4:continue
  add(k,p,n,a)
  if w.is_closed() and len(p)>3 and k not in ('avenue','street','lane','path','metro','stream'):seenarea.add(tuple(sorted(map(tuple,p[:-1]))))
# Assign mapped gates to named housing only when a gate is close to its perimeter.
import numpy as np
gates=sh.points(np.array(gatepts));gindex=sh.STRtree(gates)
for f in allf:
 if f[0]!='housing' or not f[2]:continue
 g=sh.LineString(f[1]);ix=gindex.query(g,predicate='dwithin',distance=9)
 if len(ix):
  q=min(ix,key=lambda i:g.distance(gates[i]));f[3]['gate']=gatepts[q]
  roadstats['housing_mapped_gate']+=1
print('attributes',attrstats,'roads',roadstats,flush=True)
print('features',counts,'chunks',len(chunks),'poi',len(pois),flush=True)
# Metro stop members in order; collapse duplicate platform/stop names, retain real coordinates.
rail={};seq=[]
for ref,name,ms in lines:
 route=[]
 for id in ms:
  if id not in railnodes:continue
  p,n,loc=railnodes[id]
  if not n or not sh.contains_xy(city,*p):continue
  key=re.sub(r'[^a-z0-9]','',n.lower().replace('metro station','').replace('metro',''))
  if not key:continue
  if key not in rail:rail[key]=[*p,n,'','station']
  if not route or route[-1]!=key:route.append(key)
 if len(route)>1:seq.append([ref,name,route])
railkeys=list(rail)
railway=[[railkeys.index(key) for key in route]for _,_,route in seq]
# deduplicate public named points, prefer station catalog.
for v in rail.values():
 if not sh.contains_xy(dw,*v[:2]):pois.append(v)
for v in rail.values():
 if not sh.contains_xy(dw,*v[:2]):add('station',[[*v[:2]],[v[0]+1,v[1]+1]],v[2],{})
# bus static routes
z=zipfile.ZipFile(args.bus)
def csvdata(n):return csv.DictReader(io.TextIOWrapper(z.open(n+'.txt'),encoding='utf-8-sig'))
routes={r['route_id']:re.sub('(UP|DOWN)$','',r['route_short_name'])for r in csvdata('routes')}
trips={r['trip_id']:routes.get(r['route_id'])for r in csvdata('trips')}
stops={}
for r in csvdata('stops'):
 x,y=round((float(r['stop_lon'])-77.057)*244500),round((28.599-float(r['stop_lat']))*277000)
 if sh.contains_xy(city,x,y) and not sh.contains_xy(dw,x,y):stops[r['stop_id']]=[x,y,r['stop_name'],set()]
for line in z.open('stop_times.txt'):
 a=line.decode().split(',')
 if len(a)>3 and a[3]in stops and trips.get(a[0]):stops[a[3]][3].add(trips[a[0]])
bus=[[x,y,n,sorted(t)]for x,y,n,t in stops.values()if t]
print('bus',len(bus),'rail stations',len(rail),'routes',len(seq),flush=True)
unique={}
for p in pois:
 key=(round(p[0]/100),round(p[1]/100),p[2].lower(),p[4]);unique[key]=p
pois=list(unique.values())
for (i,j),rows in chunks.items():dump(out/f'{i}_{j}.json',rows)
dump(out/'catalog.json',[pois,bus,list(rail.values()),[[ref,name,r]for (ref,name,_),r in zip(seq,railway)],signal])
dump(out/'manifest.json',[list(city.exterior.coords),dim,[f'{i}_{j}'for i,j in chunks],dict(counts),len(pois),len(bus),len(rail),dict(attrstats),dict(roadstats)])
# city-wide overview
res=37
im=Image.new('RGB',(math.ceil(dim[2]/res),math.ceil(dim[3]/res)),'#263e4c');d=ImageDraw.Draw(im)
def pix(p):return [(round((x-west)/res),round((y-north)/res))for x,y in p]
d.polygon(pix(city.exterior.coords),fill='#c8d4a0')
palette={'wood':'#8bb67b','meadow':'#c6d29c','housing':'#dfd3b3','yard':'#c7b7a0','park':'#8bc277','market':'#e5c18c','school':'#dec7a7','hospital':'#e9c9bb','lot':'#c9c7a8','water':'#6bafc5','wetland':'#90b8ac','court':'#8fa977'}
order=list(palette)+['stream','path','lane','street','avenue','metro','building','fort']
for f in sorted(allf+features,key=lambda f:order.index(f[0])if f[0]in order else -1):
 k,p,*_=f
 if k in palette:d.polygon(pix(p),fill=palette[k])
 elif k=='building':d.polygon(pix(p),fill='#b09e86')
 elif k=='fort':d.line(pix(p),fill='#ab6351',width=2)
 elif k in ('avenue','metro','stream','street','lane','path'):d.line(pix(p),fill={'avenue':'#fdf5dd','metro':'#648da8','stream':'#70adc5','street':'#e1dccc','lane':'#e1dccc','path':'#e1dccc'}[k],width=2 if k=='avenue'else 1)
d.line(pix(city.exterior.coords),fill='#f8e5b8',width=2);im.save(out/'overview.webp',quality=86)
print('done',dim,len(pois),flush=True)
