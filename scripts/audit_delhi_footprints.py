"""Merge independent, openly licensed ML footprints with mapped geometry and audit all catalogued locality points."""
import argparse,collections,csv,gzip,json,math,re,sys,time
from pathlib import Path
import numpy as np
import shapely as sh
from PIL import Image,ImageDraw
ap=argparse.ArgumentParser();ap.add_argument('--html',required=True);ap.add_argument('--output',required=True);ap.add_argument('--ms',nargs='+',required=True);args=ap.parse_args()
out=Path(args.output)
def read(p):return json.loads(p.read_text())
def write(p,data):p.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
man=read(out/'manifest.json');city=sh.Polygon(man[0]).buffer(0);sh.prepare(city);west,north,spanx,spany=man[1]
s=Path(args.html).read_text();dwarka,districts,oldf,oldplaces=json.loads(s.split('cityPlaces]=')[1].split(';\n')[0]);dw=sh.Polygon(dwarka).buffer(0);sh.prepare(dw)
pois=read(out/'catalog35.json')[0];localities=[p for p in pois if p[4]=='locality']
# Include distinct named Dwarka sectors / localities; nearest-point grouping is an audit proxy, not a legal ward boundary.
localities += [p for p in oldplaces if p[4] in ('sector','locality','local') and p[2]]
for d in districts:
 if len(d)<2:continue
 g=sh.Polygon(d[1]);p=g.representative_point();localities.append([p.x,p.y,'Dwarka Sector '+str(d[0]),'','sector'])
localities=list({(p[2],round(p[0]/250),round(p[1]/250)):p for p in localities}.values())
lp=sh.points(np.array([p[:2] for p in localities]));lt=sh.STRtree(lp)
audit=[collections.Counter()for _ in localities];qcache={}
def group(x,y):
 k=(math.floor(x/128),math.floor(y/128))
 if k not in qcache:qcache[k]=int(lt.nearest(sh.Point(*((k[0]+.5)*128,(k[1]+.5)*128))))
 return qcache[k]
# Deduplicate repeated region copies. Source footprints within the current detailed Dwarka layer are also compared.
seen=set();mapped=[];roads=[];water=[];counts=collections.Counter()
def collect(f,legacy=False):
 k,p,*_=f
 if k not in ('building','avenue','street','lane','path','water','pool','fort') or len(p)<2:return
 key=(k,tuple(tuple(v) for v in p))
 if key in seen:return
 seen.add(key)
 if k=='building' and len(p)>=4:
  g=sh.Polygon(p)
  if not g.is_valid:g=g.buffer(0)
  if g.is_empty:return
  mapped.append(g);z=g.centroid;audit[group(z.x,z.y)]['mapped']+=1
 elif k in ('avenue','street','lane','path'):
  m=f[3] if len(f)>3 and isinstance(f[3],dict)else {}
  if m.get('bridge') or m.get('tunnel'):return
  # Only ground-level alignments should disqualify overlapping ML outlines.
  g=sh.LineString(p);roads.append(g.buffer(max(1.2,min(6,m.get('w',{'avenue':17,'street':9,'lane':5,'path':3}[k])*.3)),cap_style=2,join_style=2))
 elif k in ('water','pool') and len(p)>=4:
  g=sh.Polygon(p).buffer(0)
  if not g.is_empty:water.append(g)
 elif k=='fort' and len(p)>=3:
  roads.append(sh.LineString(p).buffer(4))
for name in man[2]:
 for f in read(out/(name+'.json')):collect(f)
for f in oldf:collect(f,True)
print('spatial index',len(mapped),len(roads),len(water),'catalogued neighbourhood groups',len(audit),flush=True)
bt=sh.STRtree(mapped);rt=sh.STRtree(roads);wt=sh.STRtree(water)
mapped=np.array(mapped,dtype=object);roads=np.array(roads,dtype=object);water=np.array(water,dtype=object)
chunks=collections.defaultdict(list);accepted=[];batch=[]
def process(batch):
 if not batch:return
 geoms=np.array([g for g,*_ in batch],dtype=object);areas=sh.area(geoms)
 status=np.zeros(len(batch),dtype=np.int8)
 # Match overlap to existing mapped and Dwarka inferred buildings before testing other conflicts.
 a,b=bt.query(geoms,predicate='intersects')
 if len(a):
  overlap=sh.area(sh.intersection(geoms[a],mapped[b]))
  status[a[overlap>areas[a]*.23]]=1
 for tree,arr,code,threshold in [(rt,roads,2,.21),(wt,water,3,.18)]:
  ix=np.flatnonzero(status==0)
  a,b=tree.query(geoms[ix],predicate='intersects')
  if len(a):
   hits=ix[a];overlap=sh.area(sh.intersection(geoms[hits],arr[b]))
   status[hits[overlap>areas[hits]*threshold]]=code
 for (g,p,conf,height,x,y,idx),st in zip(batch,status):
  if st:
   label=['','matched','road_conflict','water_conflict'][st];audit[idx][label]+=1;counts[label]+=1;continue
  if sh.contains_xy(dw,x,y):
   audit[idx]['dwarka_review']+=1;counts['dwarka_review']+=1;continue
  l,t,r,b=g.bounds
  meta={'source':'ms'}
  if height is not None and height>1:meta['h']=round(height,1)
  lv=max(1,min(20,round(height/3)))if height and height>1 else 0
  f=['building',p,'lot',lv,'',0,meta]
  for i in range(math.floor((l-110)/4096),math.floor((r+110)/4096)+1):
   for j in range(math.floor((t-115)/4096),math.floor((b+115)/4096)+1):chunks[f'{i}_{j}'].append(f)
  accepted.append(p);audit[idx]['added']+=1;counts['added']+=1

for fn in args.ms:
 print('scan',fn,flush=True)
 with gzip.open(fn,'rt') as z:
  for line in z:
   try:
    row=json.loads(line);coords=row['geometry']['coordinates'][0];prop=row['properties'];lon,lat=coords[0]
   except (KeyError,IndexError,TypeError,ValueError):continue
   if not (77.057+(west-70)/244500<=lon<=77.057+(west+spanx+70)/244500 and 28.599-(north+spany+70)/277000<=lat<=28.599-(north-70)/277000):continue
   p=[[round((lon-77.057)*244500),round((28.599-lat)*277000)]for lon,lat in coords]
   if len(p)<4:continue
   x=sum(v[0]for v in p[:-1])/(len(p)-1);y=sum(v[1]for v in p[:-1])/(len(p)-1)
   if not sh.contains_xy(city,x,y):continue
   idx=group(x,y);audit[idx]['source_candidates']+=1;counts['source_candidates']+=1
   conf=prop.get('confidence');height=prop.get('height')
   if conf is None or conf<.90:audit[idx]['low_confidence']+=1;counts['low_confidence']+=1;continue
   g=sh.Polygon(p)
   if not g.is_valid:g=g.buffer(0)
   if g.is_empty or g.geom_type!='Polygon' or g.area<60 or g.area>200000:
    audit[idx]['invalid_or_size']+=1;counts['invalid_or_size']+=1;continue
   g=g.simplify(1.0,preserve_topology=True);p=[[round(a),round(b)]for a,b in g.exterior.coords]
   if len(p)<4:continue
   batch.append((g,p,conf,height,x,y,idx))
   if len(batch)>=4096:
    process(batch);batch=[]
    if counts['source_candidates']%100000<10000:print(dict(counts),flush=True)
 process(batch);batch=[]
 print('source completed',fn,dict(counts),flush=True)
# Store enriched regions with versioned immutable paths; no duplicated whole-city download in the browser.
for name,rows in chunks.items():
 path=out/(name+'.json');data=read(path)if path.exists()else []
 if not path.exists():man[2].append(name)
 data.extend(rows);write(path,data)
man[3]['building']+=counts['added'];man.append(dict(counts));write(out/'manifest.json',man)
im=Image.open(out/'overview.webp').convert('RGB');d=ImageDraw.Draw(im);sx=im.width/spanx;sy=im.height/spany
for p in accepted:d.polygon([(round((x-west)*sx),round((y-north)*sy))for x,y in p],fill='#b4a38a')
im.save(out/'overview.webp',quality=86)
fields=['mapped','source_candidates','matched','added','road_conflict','water_conflict','low_confidence','invalid_or_size','dwarka_review']
with (out/'neighbourhood-audit.csv').open('w')as f:
 w=csv.writer(f);w.writerow(['locality','latitude','longitude',*fields,'review'])
 for p,a in sorted(zip(localities,audit),key=lambda v:v[0][2].casefold()):
  flag='No independent detections; check coverage' if not a['source_candidates'] else 'Review flagged candidates' if a['road_conflict']+a['water_conflict']+a['dwarka_review']+a['low_confidence'] else 'Compared; not field verified'
  w.writerow([p[2],round(28.599-p[1]/277000,6),round(77.057+p[0]/244500,6),*[a[k]for k in fields],flag])
print('DONE',dict(counts),'audit rows',len(audit),'regions',len(man[2]),flush=True)
