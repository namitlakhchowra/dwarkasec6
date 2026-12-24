"""Screen Google Open Buildings from local Overture extracts (geom WKB, src).
Run in project root with the parquet paths as arguments. ODbL, see README.
"""
import json,sys,collections,math
from pathlib import Path
import duckdb,numpy as np,shapely as sh
def read(p):return json.loads(p.read_text()) if p.exists() else []
def write(p,v):p.write_text(json.dumps(v,separators=(',',':')))
root=Path('delhi16'); out=Path('blocks27');out.mkdir(exist_ok=True)
man=read(root/'manifest.json');city=sh.Polygon(man[0]);sh.prepare(city)
dw,_,base,_=json.loads(Path('index.html').read_text().split('cityPlaces]=')[1].split(';\n')[0])
dw=sh.Polygon(dw).buffer(0);sh.prepare(dw)
barriers=[];seen=set()
width={'avenue':13,'street':8,'lane':6,'path':3,'stream':6,'rail17':5,'metro':6,'runway':65,'taxiway':29}
areas={'building','water','wetland','pool','park','court','play','lot','wood','fort','apron','parking17','pitch17','farmland','orchard','construction'}
def collect(f):
 k,p=f[:2]
 if k not in width and k not in areas:return
 key=(k,hash(tuple(map(tuple,p))))
 if key in seen:return
 seen.add(key)
 if k in width and len(p)>1:
  m=f[3] if len(f)>3 and isinstance(f[3],dict) else {}
  margin=max(width[k],m.get('w',0)/2+1,m.get('lanes',0)*3.75+1)
  barriers.append(sh.LineString(p).buffer(margin,quad_segs=2))
 elif len(p)>3:barriers.append(sh.Polygon(p))
for f in base:collect(f)
for n in man[2]:
 for f in read(root/(n+'.json')):collect(f)
for layer in ('detail17','build18'):
 for file in Path(layer).glob('*_*.json'):
  for f in read(file):
   if layer=='detail17':collect(f)
   elif f[0]==-1:collect(['building',f[1]])
del seen
print('barriers',len(barriers),flush=True)
tree=sh.STRtree(barriers)
glist=[]
for filename in sys.argv[1:]:
 cur=duckdb.connect().execute("select geom from read_parquet(?) where src='Google Open Buildings'",[filename])
 while rows:=cur.fetchmany(20000):
  a=sh.from_wkb([r[0]for r in rows]);a=sh.transform(a,lambda xy:np.rint((xy-[77.057,28.599])*[244500,-277000]))
  a=a[(sh.get_type_id(a)==3)&sh.contains(city,a)&~sh.intersects(dw,a)&sh.is_valid(a)]
  size=sh.area(a)
  a=a[(size>=125)&(size<19000)&(size>.028*sh.length(a)**2)&(sh.get_num_interior_rings(a)==0)]
  if not len(a):continue
  clear=np.ones(len(a),dtype=bool)
  clear[tree.query(a,predicate='intersects')[0]]=False
  glist.extend(a[clear])
print('clear',len(glist),flush=True)
g=np.asarray(glist,dtype=object);gt=sh.STRtree(g)
# Require a cluster of neighbouring detections, and prefer the larger of overlaps.
centres=sh.centroid(g)
near=np.bincount(gt.query(centres,predicate='dwithin',distance=120)[0],minlength=len(g))
blocked=set();patch=collections.defaultdict(list);counts=collections.Counter()
for i in np.argsort(-sh.area(g),kind='stable'):
 if i in blocked or near[i]<4:continue
 geom=g[i];blocked.update(gt.query(geom,predicate='intersects'))
 p=[[int(x),int(y)]for x,y in geom.exterior.coords]
 l,t,r,b=geom.bounds
 x,y=centres[i].coords[0];counts[f'{int(x//4096)}_{int(y//4096)}']+=1
 for u in range(int((l-110)//4096),int((r+110)//4096)+1):
  for v in range(int((t-115)//4096),int((b+115)//4096)+1):
   patch[f'{u}_{v}'].append([-2,p])
for n,extra in patch.items():write(out/(n+'.json'),read(Path('build18')/(n+'.json'))+extra)
write(out/'index.json',[sorted(patch),counts])
print(sum(counts.values()),len(counts),len(patch),counts.most_common(4))
