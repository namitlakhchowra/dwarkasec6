// Run with Node. Only drawing and browser controls are stubbed.
const fs=require('fs'),assert=require('node:assert/strict')
function createCanvas(width,height){
 const ctx=new Proxy({createRadialGradient:()=>({addColorStop:noop})}, {get:(obj,key)=>obj[key]??noop})
 return {...el(),width,height,getContext:()=>ctx}
}
class Image {}
let root=__dirname+'/../',nodes={},noop=()=>{}
const el=()=>({classList:{toggle:noop,contains:noop,add:noop,remove:noop},setAttribute:noop,removeAttribute:noop,setPointerCapture:noop,style:{},value:'',children:[],append(...b){this.children.push(...b)},blur:noop,showModal(){this.open=true},close(){this.open=false},click(){this.onclick?.()},replaceChildren(){this.children=[]},getBoundingClientRect:()=>({top:61,left:10,width:130,height:130})})
const window={matchMedia:()=>({matches:true})},document={documentElement:{style:{setProperty:noop}},getElementById:id=>nodes[id]??=['game','radar','splitMap','carriage','track37'].includes(id)?createCanvas(252,252):el(),createElement:t=>t==='canvas'?createCanvas(1,1):el(),addEventListener:noop,querySelectorAll:()=>[]},innerWidth=390,innerHeight=844,addEventListener=noop,requestAnimationFrame=noop,localStorage={setItem(k,v){this[k]=v},getItem(k){return this[k]}},location={protocol:'https:'}
const fetch=async url=>({ok:true,json:async()=>JSON.parse(fs.readFileSync(root+url))})
eval(fs.readFileSync(root+'index.html','utf8').split('<script>')[1].split('</script>')[0]+`
;(async()=>{
 for(let i=0;i<100&&!delhiLoaded;i++)await new Promise(r=>setTimeout(r,100))
 assert(delhiLoaded)
 await destination15(player.x,player.y)
 assert(corridors37.length>0)
 console.log(corridors37.length,'surface corridors')
 const junction=[10,10],adjacent=[55,15]
 junctions37([junction,adjacent])
 assert.equal(junction.offset37,adjacent.offset37)
 for(let t=0;t<64;t+=.25){
  const a=signal37(junction,0,t),b=signal37(adjacent,1,t)
  assert(!(a[0]&&b[0]))
  assert(a[1]>0&&b[1]>0)
 }
 const pt=[30,0];pt.offset37=0
 assert.deepEqual([0,12,15,16,31,32].map(t=>signal37(pt,0,t)[0]),[2,1,0,0,0,2])
 const road37=['avenue',[[0,0],[400,0]]],lane37=laneInfo(road37)
 const testCar={type:'car',dir:1,id:5,d:100,v:24}
 Object.assign(lane37,{lights:[[180,pt,0]],signalCount:signals.length,peak:false,fleet:[testCar],clock:16,speed29:0})
 for(let i=1;i<=90;i++){time=16+i/20;trafficFlow(road37,lane37,false)}
 assert(Math.abs(testCar.d-159)<.1&&testCar.v<.1,JSON.stringify(testCar))
 time=33;trafficFlow(road37,lane37,false)
 assert(testCar.d>159&&testCar.v>0)
 const saved=[player.x,player.y]
 launch37(0,0)
 const side=race37.a+Math.PI/2
 for(let t=3000;t<4200;t+=16)step37(race37,t,Math.cos(side),Math.sin(side))
 assert(race37.penalty>0&&race37.next===1)
 quit37()
 for(let idx=0;idx<courses37.length;idx++){
  launch37(idx,0)
  const r=race37
  trackFrame37(100)
  step37(r,2000,1,0)
  assert.equal(r.next,1)
  assert.equal(r.speed,0)
  for(let t=3000;t<65000&&!r.done;t+=16){
   const near=nearest37(r,r.x,r.y)
   const [tx,ty]=along(r.lane,(near.d+29)%r.lane.total)
   step37(r,t,tx-r.x,ty-r.y)
  }
  console.log(r.course.name,r.next,r.elapsed,r.penalty)
  assert(r.done&&r.next===12&&r.best>0)
  launch37(idx,0)
  assert.equal(race37.best,r.best)
  quit37()
  assert.deepEqual([player.x,player.y],saved)
 }
 time=12
 for(const {lane} of corridors37.slice(0,4)){
  const [x,y]=along(lane,lane.total/2)
  metroStreet37(400,400,200-x,200-y,.75)
 }
 $('watch37').onclick()
 assert(map&&pin&&pin[2]==='Metro viewpoint')
 toggle();pin=null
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
