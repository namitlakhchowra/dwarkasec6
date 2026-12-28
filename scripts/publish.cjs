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

// Small overview layer from the project's own mapped arterials and Yamuna polygons.
// Keep it out of the startup bundle. The map requests it on first use.
const network=new Map()
function indexRoads(features){
 for(const [kind,points,name,tags] of features){
  const type=kind==='water'&&/yamuna/i.test(name)?'river':
   kind==='avenue'&&['primary','trunk','motorway'].includes(tags?.highway)?tags.highway:null
  if(!type||points.length<2)continue
  const id=type+':'+points[0]+'|'+points[points.length-1]+'|'+points.length+'|'+points[Math.floor(points.length/2)]
  if(network.has(id))continue
  const line=[points[0]]
  for(let i=1;i<points.length-1;i++){
   const [x,y]=line[line.length-1]
   if(Math.hypot(points[i][0]-x,points[i][1]-y)>38)line.push(points[i])
  }
  line.push(points[points.length-1])
  network.set(id,[type,line,typeof name==='string'?name:''])
 }
}
indexRoads(data[0][2])
for(const key of JSON.parse(fs.readFileSync('delhi16/manifest.json'))[2]){
 indexRoads(JSON.parse(fs.readFileSync('delhi16/'+key+'.json')))
}
fs.writeFileSync(path.join(out,'network37.json'),JSON.stringify([...network.values()]))
