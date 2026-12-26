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
