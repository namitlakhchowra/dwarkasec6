import shapely as sh,numpy as np,collections,json,sys,re,math,gzip,csv
from pathlib import Path
root=Path('delhi16');out=Path('build18');out.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text())
def save(p,d):p.write_text(json.dumps(d,separators=(',',':')))
man=read(root/'manifest.json');city=sh.Polygon(man[0]);sh.prepare(city)
ids={};geoms=[];meta=[];refs=collections.defaultdict(list);patch=collections.defaultdict(list);count=collections.Counter();soc=[];road=[];water=[]
def add(f,n,j):
 k,p=f[:2]
 if k!='building' or len(p)<4:return
 key=tuple(map(tuple,p))
 if key not in ids:
  g=sh.Polygon(p)
  if not g.is_valid:g=g.buffer(0)
  ids[key]=len(geoms);geoms.append(g)
  m=f[6] if len(f)>6 and isinstance(f[6],dict) else {}
  meta.append((m.get('source')=='ms',bool(m.get('mon')),bool(f[3] or m.get('c')),m.get('type','')))
 i=ids[key];refs[i].append((n,j))
for n in man[2]:
 data=read(root/(n+'.json'))
 for j,f in enumerate(data):
  add(f,n,j)
  if f[0]=='housing' and f[2] and re.search(r'\bDDA\b|CGHS|co.?operative|apartments|flats',f[2],re.I):soc.append((sh.Polygon(f[1]).buffer(0),f[2]))
s=Path('index.html').read_text();dw,_,base,_=json.loads(s.split('cityPlaces]=')[1].split(';\n')[0])
for j,f in enumerate(base):add(f,'base',j)
print('indexed',len(geoms),flush=True)
G=np.array(geoms,dtype=object);A=sh.area(G);T=sh.STRtree(G);removed={};review=set()
for i,g in enumerate(geoms):
 if (g.is_empty or A[i]<5) and not meta[i][1]:removed[i]='degenerate'
for start in range(0,len(G),8000):
 a,b=T.query(G[start:start+8000]);a+=start;ok=(a<b)&(A[a]>0)&(A[b]>0);a=a[ok];b=b[ok]
 overlap=sh.area(sh.intersection(G[a],G[b]));mx=np.maximum(A[a],A[b]);mn=np.minimum(A[a],A[b])
 for u,v,large,small in zip(a,b,overlap/mx,overlap/mn):
  if small<.5:continue
  if meta[u][0] and not meta[v][0] or meta[v][1] or (meta[v][2] and not meta[u][2] and not meta[v][0]):u,v=v,u
  if meta[v][1] or refs[v][0][0]=='base':continue
  if large>=.88 or (meta[v][0] and small>=.75):removed[v]='duplicate'
  elif large>.50:review.add(int(v))
print('removed',collections.Counter(removed.values()),'overlap review',len(review),flush=True)
assigned={}
for poly,name in sorted(soc,key=lambda v:v[0].area,reverse=True):
 if poly.is_empty or poly.area>4e6:continue
 kind='dda' if re.search(r'\bDDA\b',name,re.I) else 'cghs' if re.search('CGHS|co.?operative',name,re.I) else 'apartments'
 ix=T.query(poly)
 for i in ix[sh.contains(poly,sh.point_on_surface(G[ix]))]:
  if meta[i][3] in ('yes','','residential','apartments'):assigned[i]=kind
for i,rr in refs.items():
 k=removed.get(i) or assigned.get(i)
 if not k:continue
 count[k]+=1
 for n,j in rr:
  if n!='base':patch[n].append([j,k])
for n,v in patch.items():save(out/(n+'.json'),v)
save(out/'index.json',[list(patch),count,len(review)])
with open(out/'review.csv','w')as fp:
 w=csv.writer(fp);w.writerow(['longitude','latitude','decision','region','index'])
 for i in sorted(set(removed)|review):
  pt=G[i].centroid
  if not pt.is_empty:w.writerow([round(77.057+pt.x/244500,6),round(28.599-pt.y/277000,6),removed.get(i,'review'),*refs[i][0]])
print('done',dict(count),flush=True)
