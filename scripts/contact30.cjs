// Run with Node. Only drawing and browser controls are stubbed.
const fs=require('fs'),assert=require('node:assert/strict')
function createCanvas(width,height){
 const ctx=new Proxy({createRadialGradient:()=>({addColorStop:noop})}, {get:(obj,key)=>obj[key]??noop})
 return {...el(),width,height,getContext:()=>ctx}
}
class Image {}
let root=__dirname+'/../',nodes={},noop=()=>{}
const el=()=>({classList:{toggle:noop,contains:noop,add:noop,remove:noop},setAttribute:noop,setPointerCapture:noop,style:{},value:'',children:[],append(...b){this.children.push(...b)},blur:noop,showModal(){this.open=true},close(){this.open=false},click(){this.onclick?.()},replaceChildren(){this.children=[]},getBoundingClientRect:()=>({top:61,left:10,width:130,height:130})})
const window={matchMedia:()=>({matches:true})},document={documentElement:{style:{setProperty:noop}},getElementById:id=>nodes[id]??=['game','radar','splitMap','carriage'].includes(id)?createCanvas(252,252):el(),createElement:t=>t==='canvas'?createCanvas(1,1):el(),addEventListener:noop,querySelectorAll:()=>[]},innerWidth=390,innerHeight=844,addEventListener=noop,requestAnimationFrame=noop,localStorage={setItem(k,v){this[k]=v},getItem(k){return this[k]}},location={protocol:'https:'}
const fetch=async url=>({ok:true,json:async()=>JSON.parse(fs.readFileSync(root+url))})
eval(fs.readFileSync(root+'index.html','utf8').split('<script>')[1].split('</script>')[0]+`
;(async()=>{
 for(let i=0;i<100&&!delhiLoaded;i++)await new Promise(r=>setTimeout(r,100))
 assert(delhiLoaded)
 await destination15(player.x,player.y)
 const X=42100,Y=-3900,key=keyAt(X,Y)
 const polygon=[[X+40,Y-50],[X+65,Y-50],[X+65,Y+50],[X+40,Y+50],[X+40,Y-50]]
 function feature(kind,type){
  return Object.assign([kind,polygon,null,null,null,null,{type}],
    {l:X+40,r:X+65,t:Y-50,b:Y+50})
 }
 function cross(mode){
  resetTouches()
  player.x=camX=X;player.y=camY=Y
  drive=mode;ride=mode!=='walk';keys.d=true
  pace=450
  for(let i=0;i<20&&player.x<X+80;i++){time+=.08;update(.08)}
  return player.x-X
 }
 assert(allowed(X,Y))
 grid.set(key,[])
 assert.equal(prefs.carSpeed,100)
 for(const percent of [25,100,150]){
  $('carSpeed').value=String(percent)
  $('carSpeed').oninput()
  assert.equal(JSON.parse(localStorage.getItem('dwarka.scene.v1')).carSpeed,percent)
  ride=true;drive='car';keys={d:true};pace=800
  player.x=camX=X;player.y=camY=Y
  update(.08)
  assert.equal(pace,450*percent/100)
 }
 $('loading35').hidden=true
 onkeydown({key:'['});assert.equal(prefs.carSpeed,145)
 onkeydown({key:']'});assert.equal(prefs.carSpeed,150)
 onkeydown({key:']'});assert.equal(prefs.carSpeed,150)
 for(const mode of ['walk','cycle','car','scooter','auto']){
  for(const kind of ['tree','park','stream','pool','water','wall','fence']){
   grid.set(key,[feature(kind)])
   assert(cross(mode)>=80,mode+' blocked by '+kind)
  }
  grid.set(key,[feature('building','wall')])
  assert(cross(mode)>=80,mode+' blocked by compound wall')
  grid.set(key,[feature('building','apartments')])
  const stop=cross(mode)
  assert(stop>0&&stop<40,mode+' crossed a building or failed to move')
  if(mode==='car')assert(stop<=31)
  keys={a:true};update(.08)
  assert(player.x<X+stop,mode+' failed to reverse')
 }
 const courtyard=feature('building','apartments')
 courtyard.holes=[[[X+46,Y-5],[X+58,Y-5],[X+58,Y+5],[X+46,Y+5],[X+46,Y-5]]]
 grid.set(key,[courtyard])
 assert(allowed(X+50,Y))
 assert(!allowed(X+42,Y))
 assert(!allowed(2938,1918),'Dwarka building must remain solid')
 assert(!allowed(999999,999999),'Map limits must remain active')
 console.log('Passed building, scenery, courtyard, reversing and boundary checks in all travel modes.')
})().catch(e=>{console.error(e);process.exitCode=1})
`)
