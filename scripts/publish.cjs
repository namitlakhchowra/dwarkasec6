// Build the static site with only the active map layers. No npm dependencies.
const fs=require('node:fs'),zlib=require('node:zlib'),path=require('node:path')
const out=path.resolve(process.argv[2]||'dist')
fs.mkdirSync(out,{recursive:true})
for(const item of ['map14','delhi16','detail17','atlas27','blocks27','roads19','build18','metro28.json','CDLA-Permissive-2.0.txt']){
 fs.cpSync(item,path.join(out,item),{recursive:true})
}
let html=fs.readFileSync('index.html','utf8')
const data=[]
for(const suffix of ['cityPlaces','places','speeds29']){
 const start=html.indexOf(suffix+']=')+suffix.length+2
 const end=html.indexOf('\n',start)
 data.push(JSON.parse(html.slice(start,end).replace(/;$/,'')))
 html=html.slice(0,start)+'bundle['+(data.length-1)+'];'+html.slice(end)
}
function pack(name,contents){
 const packed=zlib.gzipSync(contents,{level:9})
 fs.writeFileSync(path.join(out,name+'.bin'),packed)
 console.log(name,contents.length,'→',packed.length,'bytes')
}
const world=Buffer.from(JSON.stringify(data))
fs.writeFileSync(path.join(out,'world35.json'),world)
pack('world35',world)
pack('delhi16/catalog35',fs.readFileSync('delhi16/catalog35.json'))
html=html.replace('const packedSite=false','const packedSite=true')
 .replace('// CITY_DATA','const bundle=await loadJSON("world35")')
 .replace('const packedSite=true',';(async()=>{\nconst packedSite=true')
 .replace('</script>','})().catch(loadFailure)\n</script>')
fs.writeFileSync(path.join(out,'index.html'),html)

// Build a city overview and separate local street tiles from the existing OSM extract.
const base=[],seen=new Set(),tiles=new Map(),extent=16384
const areas=new Set(['housing','yard','park','wood','wetland','water','meadow','farmland','industrial','commercial','school','hospital','market','apron','grass'])
const lines=new Set(['stream','rail17','runway','taxiway'])
function indexRoads(features){
 for(const [kind,points,name,tags] of features){
  let type=kind
  if(kind==='avenue'||kind==='street'){
   type=tags?.highway||(kind==='avenue'?'primary':'residential')
   if(!['motorway','trunk','primary','secondary','tertiary'].includes(type))type=type.endsWith('_link')?'link':'residential'
  }else if(!areas.has(kind)&&!lines.has(kind))continue
  if(points.length<2)continue
  const area=areas.has(type),local=type==='residential'||type==='tertiary'||type==='link'||type==='taxiway'
  let l=Infinity,t=Infinity,r=-Infinity,b=-Infinity
  for(const [x,y] of points){l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y)}
  const size=Math.max(b-t,r-l)
  if(area&&(points.length<3||size<130)||type==='residential'&&size<70)continue
  const id=type+':'+points[0]+'|'+points.at(-1)+'|'+points.length+'|'+points[points.length>>1]
  if(seen.has(id))continue
  seen.add(id)
  // Simplify by distance to the chord, preserving bends, ring closures and junctions.
  const path=[points[0]],tolerance=local?5:area?16:8
  function section(i,j){
   const [x,y]=points[i],u=points[j][0]-x,v=points[j][1]-y
   let best=tolerance*tolerance,cut=-1
   for(let k=i+1;k<j;k++){
    const dx=points[k][0]-x,dy=points[k][1]-y
    const m=Math.max(0,Math.min(1,(dx*u+dy*v)/(u*u+v*v||1)))
    const d=(dx-m*u)**2+(dy-m*v)**2
    if(d>best){best=d;cut=k}
   }
   if(cut<0)path.push(points[j])
   else{section(i,cut);section(cut,j)}
  }
  section(0,points.length-1)
  if(area&&path.length<3)continue
  const item=[type,path,typeof name==='string'?name:'']
  if(!local){base.push(item);continue}
  for(let i=Math.floor(l/extent);i<=Math.floor(r/extent);i++)
   for(let j=Math.floor(t/extent);j<=Math.floor(b/extent);j++){
    const key=i+'_'+j
    if(!tiles.has(key))tiles.set(key,[])
    tiles.get(key).push(item)
   }
 }
}
indexRoads(data[0][2])
for(const key of JSON.parse(fs.readFileSync('delhi16/manifest.json'))[2])
 indexRoads(JSON.parse(fs.readFileSync('delhi16/'+key+'.json')))
for(const file of fs.readdirSync('detail17').filter(n=>/^-?\d+_-?\d+\.json$/.test(n)))
 indexRoads(JSON.parse(fs.readFileSync('detail17/'+file)))
fs.mkdirSync(path.join(out,'streets38'),{recursive:true})
for(const [key,items] of tiles)fs.writeFileSync(path.join(out,'streets38',key+'.json'),JSON.stringify(items))
const overview=Buffer.from(JSON.stringify([base,Array.from(tiles.keys()),extent]))
fs.writeFileSync(path.join(out,'network38.json'),overview)
pack('network38',overview)
