import osmium as o,shapely as sh,json,collections,math,sys
from pathlib import Path
out=Path('roads19');out.mkdir(exist_ok=True)
man=json.load(open('delhi16/manifest.json'));city=sh.Polygon(man[0]);sh.prepare(city)
chunks=collections.defaultdict(list);stats=collections.Counter();circles=[];marks={};directory=[];seen=set()
def coords(ns):return [[round((n.location.lon-77.057)*244500),round((28.599-n.location.lat)*277000)] for n in ns if n.location.valid()]
def add(k,p,m):
 x,y=zip(*p);l,t,r,b=min(x),min(y),max(x),max(y)
 if not sh.intersects(city,sh.box(l,t,r+1,b+1)):return
 stats[k]+=1
 for i in range((l-100)//4096,(r+100)//4096+1):
  for j in range((t-110)//4096,(b+105)//4096+1):chunks[str(i)+'_'+str(j)].append([k,p,m])
def area(a,p):
 if len(p)<4:return
 n=a.get('name:en')or a.get('name','')
 k=a.get('amenity')
 if k not in ('college','university','school','hospital') and not (a.get('landuse')=='residential' and n):return
 if a.get('building') or tuple(map(tuple,p)) in seen:return
 g=sh.Polygon(p)
 if g.area<1200 or g.area>24000000:return
 seen.add(tuple(map(tuple,p)));add('estate19',p,[n,k or 'housing'])
 if n and k in ('college','university'):
  q=g.representative_point()
  if sh.contains_xy(city,q.x,q.y):directory.append([round(q.x),round(q.y),n,k,'school'])
for w in o.FileProcessor(sys.argv[1]).with_areas():
 a=w.tags
 if w.is_area():
  if not w.from_way():
   for ring in w.outer_rings():area(a,coords(ring))
  continue
 if not w.is_way():continue
 if w.is_closed() and ('amenity'in a or 'landuse'in a):area(a,coords(w.nodes))
 if a.get('waterway')=='drain':
  p=coords(w.nodes)
  if len(p)>1:add('drain19',p,a.get('covered')=='yes' or a.get('tunnel') in ('culvert','yes'))
 if 'highway' not in a:continue
 d={k:a[k] for k in ('oneway','junction','turn:lanes','turn:lanes:forward','turn:lanes:backward','lanes:forward','lanes:backward','divider','median','parking:left','parking:right','parking:both','parking:lane:both','destination','destination:forward','destination:backward','destination:lanes','destination:ref','destination:en','sidewalk','cycleway') if k in a}
 if not d:continue
 p=coords(w.nodes)
 if len(p)<2:continue
 if d.get('junction')=='roundabout':circles.append(sh.LineString(p))
 marks[tuple(map(tuple,p))]=d
for g in sh.get_parts(sh.polygonize(circles)):
 if 130<g.area<450000:add('circle19',[[round(x),round(y)] for x,y in g.exterior.coords],None)
base=json.loads(Path('index.html').read_text().split('cityPlaces]=')[1].split(';\n')[0])[2]
basepatch=[]
for f in base:
 if f[0] in ('street','lane','avenue','path'):
  d=marks.get(tuple(map(tuple,f[1])))
  if d:basepatch.append([f[1],d])
(out/'dwarka.json').write_text(json.dumps(basepatch,separators=(',',':')))
for name in man[2]:
 rows=json.load(open('delhi16/'+name+'.json'))
 for i,f in enumerate(rows):
  if f[0] not in ('street','lane','avenue','path'):continue
  d=marks.get(tuple(map(tuple,f[1])))
  if d:
   chunks[name].append(['tags',i,d]);stats.update(d.keys())
for n,rows in chunks.items():(out/(n+'.json')).write_text(json.dumps(rows,separators=(',',':'),ensure_ascii=False))
(out/'index.json').write_text(json.dumps([list(chunks),stats,directory],ensure_ascii=False))
print(stats,len(chunks),len(directory))
