import json,sys,gzip,collections,math,csv
import duckdb,shapely as sh,numpy as np
from pathlib import Path
root=Path('delhi16');out=Path('build18')
def read(p):return json.loads(p.read_text())
man=read(root/'manifest.json');city=sh.Polygon(man[0]);sh.prepare(city)
dw,_,base,_=json.loads(Path('index.html').read_text().split('cityPlaces]=')[1].split(';\n')[0]);dw=sh.Polygon(dw).buffer(0);sh.prepare(dw)
existing=[];obstacles=[];seen=set()
def collect(f):
 k,p=f[:2]
 if k not in ['building','water','pool','street','lane','path','avenue','stream','metro'] or len(p)<2:return
 key=hash((k,tuple(map(tuple,p))))
 if key in seen:return
 seen.add(key)
 if k in ('water','pool','building') and len(p)>3:
  (existing if k=='building' else obstacles).append(sh.Polygon(p).buffer(0))
 elif k in ('street','avenue','lane','path','metro','stream'):
  obstacles.append(sh.LineString(p).buffer({'avenue':10,'street':5,'lane':4,'path':2,'metro':5,'stream':5}[k],quad_segs=1))
for n in man[2]:
 for f in read(root/(n+'.json')):collect(f)
for f in base:collect(f)
del seen
et=sh.STRtree(existing);ot=sh.STRtree(obstacles)
print('indexed',len(existing),flush=True)
google=[]
for filename in sorted(Path('/tmp').glob('o18-*.parquet')):
 print('reading',filename,flush=True)
 cur=duckdb.connect().execute("select geom from read_parquet(?) where src='Google Open Buildings'",[str(filename)])
 while rows:=cur.fetchmany(20000):
  a=sh.from_wkb([r[0]for r in rows]);a=sh.transform(a,lambda xy:(xy-[77.057,28.599])*[244500,-277000])
  a=a[sh.contains(city,sh.centroid(a))&sh.is_valid(a)]
  google.extend(a)
print('google',len(google),flush=True)
G=np.array(google,dtype=object);gt=sh.STRtree(G);GA=sh.area(G)
stats=collections.Counter();extra=collections.defaultdict(list);batch=[];used=set();summary=collections.defaultdict(collections.Counter)
def process():
 if not batch:return
 B=np.array([g for g,c in batch],dtype=object);A=sh.area(B);a,b=gt.query(B,predicate='intersects')
 overlap=sh.area(sh.intersection(B[a],G[b]));iou=overlap/np.maximum(1,A[a]+GA[b]-overlap)
 matches={}
 for i,j,v in zip(a,b,iou):
  if v>=.65 and v>matches.get(i,(0,None))[0]:matches[i]=(v,j)
 for i,(g,c) in enumerate(batch):
  x,y=g.centroid.coords[0];name=f'{int(x//4096)}_{int(y//4096)}'
  if i not in matches:reason='unresolved'
  elif len(et.query(g,predicate='intersects')):reason='existing_overlap'
  elif len(ot.query(g,predicate='intersects')):reason='infrastructure_conflict'
  elif sh.contains_xy(dw,x,y):reason='dwarka_review'
  elif matches[i][1] in used:reason='repeat'
  else:
   used.add(matches[i][1]);reason='added'
   p=[[round(u),round(v)]for u,v in g.exterior.coords];l,t,r,b=g.bounds
   for u in range(math.floor((l-110)/4096),math.floor((r+110)/4096)+1):
    for v in range(math.floor((t-115)/4096),math.floor((b+115)/4096)+1):
     extra[f'{u}_{v}'].append([-1,p,round(matches[i][0],3)])
  stats[reason]+=1;summary[name][reason]+=1
 batch.clear()
for filename in sys.argv[1:]:
 with gzip.open(filename,'rt') as z:
  for line in z:
   row=json.loads(line);coords=row['geometry']['coordinates'][0];lon,lat=coords[0]
   if not(76.83<lon<77.36 and 28.39<lat<28.9):continue
   p=[(round((x-77.057)*244500),round((28.599-y)*277000))for x,y in coords]
   x=sum(q[0] for q in p[:-1])/(len(p)-1);y=sum(q[1] for q in p[:-1])/(len(p)-1)
   if not sh.contains_xy(city,x,y):continue
   g=sh.Polygon(p);c=row['properties'].get('confidence')or 0
   if c>=.9 and not sh.contains_xy(dw,x,y):continue
   if not g.is_valid or not 60<=g.area<=200000:stats['invalid_or_size']+=1;continue
   batch.append((g,c))
   if len(batch)>=4000:process()
process()
print(stats,flush=True)
for n,features in extra.items():
 p=out/(n+'.json');old=read(p) if p.exists() else []
 p.write_text(json.dumps([f for f in old if f[0]!=-1]+features,separators=(',',':')))
idx=read(out/'index.json');idx[0]=sorted(set(idx[0])|set(extra));idx=idx[:3]+[stats,len(G)];(out/'index.json').write_text(json.dumps(idx))
with open(out/'corroboration.csv','w')as fp:
 w=csv.writer(fp);labels=['added','unresolved','existing_overlap','infrastructure_conflict','repeat','dwarka_review'];w.writerow(['region',*labels])
 for n,d in sorted(summary.items()):w.writerow([n,*[d[k]for k in labels]])
