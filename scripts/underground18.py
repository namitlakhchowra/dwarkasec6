import osmium as o,json,collections,sys
from pathlib import Path
def key(p):return tuple(sorted(map(tuple,p[:-1])))
mapping={}
for w in o.FileProcessor(sys.argv[1]).with_filter(o.filter.EntityFilter(o.osm.WAY)).with_locations():
 a=w.tags
 if 'building' not in a or not w.is_closed():continue
 if a.get('location')=='underground' or a.get('building')=='underground' or a.get('underground')=='yes' or (a.get('building') in ('train_station','parking') and a.get('layer','0').startswith('-')):
  p=[[round((v.location.lon-77.057)*244500),round((28.599-v.location.lat)*277000)] for v in w.nodes if v.location.valid()]
  mapping[key(p)]=w.id
out=Path('build18');idx=json.loads((out/'index.json').read_text());ids=set()
for n in json.loads(Path('delhi16/manifest.json').read_text())[2]:
 p=out/(n+'.json');patch=json.loads(p.read_text()) if p.exists() else []
 changes=[]
 for i,f in enumerate(json.loads(Path('delhi16/'+n+'.json').read_text())):
  if f[0]=='building' and (oid:=mapping.get(key(f[1]))):
   ids.add(oid);changes.append([i,'underground'])
   if n=='9_-3':print(n,i,f[4],oid)
 if changes:
  p.write_text(json.dumps(patch+changes,separators=(',',':')))
  if n not in idx[0]:idx[0].append(n)
idx[1]['underground']=len(ids);(out/'index.json').write_text(json.dumps(idx));print(len(ids))
