"""Build Delhi Explorer bus patterns from Delhi Open Transit Data GTFS v32.
Usage: python3 scripts/build_buses26.py /path/to/gtfs.zip (requires Shapely 2).
Stop indices correspond to delhi16/catalog.json. Distances use map pixels.
"""
import collections,csv,io,json,math,re,sys,zipfile
from pathlib import Path
import shapely as sh
z=zipfile.ZipFile(sys.argv[1])
out=Path("buses26");out.mkdir(exist_ok=True)
def read(name):
 return csv.DictReader(io.TextIOWrapper(z.open(name+'.txt'),encoding='utf-8-sig'))
def coords(lat,lon):return round((float(lon)-77.057)*244500),round((28.599-float(lat))*277000)
def write(name,data):
 (out/(str(name)+'.json')).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
catalog=json.load(open('delhi16/catalog.json'))[1]
lookup={(x,y,n.strip()):i for i,(x,y,n,_) in enumerate(catalog)}
stops={}
for p in read('stops'):
 xy=coords(p['stop_lat'],p['stop_lon'])
 if (*xy,p['stop_name'].strip()) in lookup:stops[p['stop_id']]=lookup[*xy,p['stop_name'].strip()]
routes={r['route_id']:re.sub('(UP|DOWN)$','',r['route_short_name'].strip()) for r in read('routes')}
trips={};freq=collections.Counter()
for t in read('trips'):
 k=t['route_id'],t['shape_id']
 trips.setdefault(k,t['trip_id']);freq[k]+=1
calls={v:[] for v in trips.values()}
for t in read('stop_times'):
 if t['trip_id'] in calls:calls[t['trip_id']].append((int(t['stop_sequence']),stops.get(t['stop_id'])))
shapes=collections.defaultdict(list)
for r in read('shapes'):
 shapes[r['shape_id']].append((int(r['shape_pt_sequence']),coords(r['shape_pt_lat'],r['shape_pt_lon'])))
print(len(stops),len(shapes),len(calls),flush=True)
city=sh.Polygon(json.load(open('delhi16/manifest.json'))[0]).buffer(60)
sh.prepare(city)
patterns={};seen=set()
for key,freqn in freq.most_common():
 rid,sid=key
 points=[p for i,p in sorted(shapes[sid])]
 if len(points)<2:continue
 line=sh.LineString(points).simplify(1.8)
 if not line.length:continue
 track=[(round(x),round(y))for x,y in line.coords]
 cum=[0]
 for a,b in zip(track,track[1:]):cum.append(cum[-1]+math.dist(a,b))
 indices=[i for _,i in sorted(calls[trips[key]])]
 if len(indices)<2:continue
 if indices[0]!=None and math.dist(catalog[indices[0]][:2],track[-1])+100<math.dist(catalog[indices[0]][:2],track[0]):
  track.reverse();cum=[cum[-1]-v for v in reversed(cum)]
 # Match stops to line segments in travel order, including long straight roads.
 cells=collections.defaultdict(list)
 for j,((x,y),(u,v)) in enumerate(zip(track,track[1:])):
  if x==u and y==v:continue
  for a in range(min(x,u)//250,max(x,u)//250+1):
   for b in range(min(y,v)//250,max(y,v)//250+1):cells[a,b].append(j)
 seq=[];last=-1
 def flush():
  if len(seq)<2:return
  name=routes[rid];ids=[i for i,j,d,q in seq]
  ident=name,tuple(ids)
  if ident in seen:return
  path=[seq[0][3]];offsets=[0];prev=seq[0][1]
  for i,j,d,q in seq[1:]:
   for pos in track[prev+1:j+1]+[q]:
    if pos!=path[-1]:path.append(pos)
   offsets.append(len(path)-1);prev=j
  if not sh.covers(city,sh.LineString(path)):return
  seen.add(ident);patterns[ident]=[name,ids,offsets,path]
 for i in indices:
  if i is None:flush();seq=[];continue
  if seq and i==seq[-1][0]:continue
  x,y=catalog[i][:2];best=None
  near={j for a in range(x//250-1,x//250+2) for b in range(y//250-1,y//250+2) for j in cells.get((a,b),[])}
  for j in near:
   if cum[j+1]<last+4:continue
   u,v=track[j];dx=track[j+1][0]-u;dy=track[j+1][1]-v
   f=min(1,max(0,((x-u)*dx+(y-v)*dy)/(dx*dx+dy*dy)))
   q=round(u+dx*f),round(v+dy*f);delta=math.dist(q,(x,y))
   d=cum[j]+f*(cum[j+1]-cum[j])
   if delta>215 or last>=0 and d<last+4:continue
   score=delta+.002*d
   if best is None or score<best[0]:best=score,j,d,q
  if best is None:flush();seq=[];continue
  _,j,d,q=best
  if seq and d-last>12000:flush();seq=[]
  seq.append((i,j,d,q));last=d
 flush()
# Drop short workings fully covered by other patterns with the same service number.
kept=[];byname=collections.defaultdict(list)
for row in sorted(patterns.values(),key=lambda v:-len(v[1])):
 name,ids,offsets,path=row
 runs=byname[name]
 if any(any(p[j:j+len(ids)]==ids for j,x in enumerate(p) if x==ids[0]) for p in runs):continue
 runs.append(ids);kept.append(row)
directory=[];buckets=collections.defaultdict(list)
for idx,(name,ids,offsets,path) in enumerate(kept):
 directory.append([name,ids])
 flat=list(path[0])
 for a,b in zip(path,path[1:]):flat.extend([b[0]-a[0],b[1]-a[1]])
 buckets[idx//24].append([offsets,flat])
for k,v in buckets.items():write(k,v)
write('routes',directory)
print(len(kept),len(byname),len({i for _,ids in directory for i in ids[:-1]}),sum(len(ids) for _,ids in directory))
