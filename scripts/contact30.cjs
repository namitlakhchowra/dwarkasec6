// Run with Node and @napi-rs/canvas. Tests the inline game script with a mobile viewport.
const fs=require('fs'),{createCanvas,Image:CanvasImage}=require('@napi-rs/canvas'),assert=require('assert')
let root=__dirname+'/../',nodes={},noop=()=>{}
const el=()=>({classList:{toggle:noop,contains:noop,add:noop,remove:noop},setAttribute:noop,setPointerCapture:noop,style:{},value:'',children:[],append(...b){this.children.push(...b)},blur:noop,showModal(){this.open=true},close(){this.open=false},click(){this.onclick?.()},replaceChildren(){this.children=[]},getBoundingClientRect:()=>({top:61,left:10,width:130,height:130})})
const window={matchMedia:()=>({matches:true})},document={documentElement:{style:{setProperty:noop}},getElementById:id=>nodes[id]??=['game','radar','splitMap','carriage'].includes(id)?createCanvas(252,252):el(),createElement:t=>t==='canvas'?createCanvas(1,1):el(),addEventListener:noop,querySelectorAll:()=>[]},innerWidth=390,innerHeight=844,addEventListener=noop,requestAnimationFrame=noop,localStorage={setItem(k,v){this[k]=v},getItem(k){return this[k]}},location={protocol:'https:'}
const fetch=async url=>({ok:true,json:async()=>JSON.parse(fs.readFileSync(root+url))})
class Image extends CanvasImage{set src(path){super.src=fs.readFileSync(root+path);if(this.onload)this.onload()}}
eval(fs.readFileSync(root+'index.html','utf8').split('<script>')[1].split('</script>')[0]+`
;(async()=>{
 for(let i=0;i<100&&!delhiLoaded;i++)await new Promise(r=>setTimeout(r,100))
 assert(delhiLoaded)
 await destination15(player.x,player.y)
 assert(prefs.steering31==='assist')
 const oldAllowed=allowed
 const x0=42100,y0=-3900,k31=keyAt(x0,y0),saved=grid.get(k31)
 allowed=()=>true
 function road31(w,slope=0){
  resetTouches();room=null;ride=true;drive='car';prefs.activity='normal';time=5
  deck19=null;driver29.a=heading=0
  player.x=camX=x0;player.y=camY=y0
  const f=Object.assign(['street',[[x0-30,y0-30*slope],[x0+300,y0+300*slope]],'Test',{w}],{l:x0-30,t:y0-130,r:x0+300,b:y0+130,id:1})
  grid.set(k31,[f]);keys.d=true
 }
 const step31=()=>{time+=1/60;update(1/60)}
 road31(16,.4)
 for(let i=0;i<70;i++)step31()
 assert(player.x>x0+90&&Math.abs(player.y-y0-(player.x-x0)*.4+4)<2)
 keys={s:true};let prior=player.y;for(let i=0;i<16;i++)step31()
 assert(player.y>prior+5)
 road31(9);for(let i=0;i<40;i++)step31();assert(pace<=96)
 road31(24);keys={};axisX=.4;for(let i=0;i<40;i++)step31();assert(pace<70&&pace>40)
 road31(24);let parked={}
 for(let i=0;i<110;i++){
  actors30.length=0;register30(x0+65,y0-5,0,'car',0,parked)
  step31()
 }
 assert(!hit30&&player.x>x0+100)
 road31(14)
 for(let i=0;i<120;i++){
  actors30.length=0;register30(x0+65,y0+3.08,Math.PI,'car',0,parked)
  step31()
 }
 assert(!hit30&&player.x>x0+95)
 road31(9)
 for(let i=0;i<90;i++){
  actors30.length=0;register30(x0+48,y0,0,'car',0,parked);step31()
 }
 assert(hit30&&player.x<x0+33)
 keys={a:true};prior=player.x;for(let i=0;i<12;i++)step31();assert(player.x<prior-3)
 road31(14);prefs.steering31='manual';for(let i=0;i<30;i++)step31();assert(pace===335&&player.y===y0)
 grid.set(k31,saved);allowed=oldAllowed
 console.log('Steering, lanes, touch throttle, passing, braking, reverse and manual controls passed')

 player.x=camX=x0;player.y=camY=y0;resetTouches()
 let origin
 outer:for(let v=-170;v<170;v+=9)for(let u=-170;u<170;u+=9){
  if(Array.from({length:52},(_,i)=>allowed(player.x+u+i,player.y+v)).every(Boolean)){origin=[player.x+u,player.y+v];break outer}
 }
 assert(origin)
 let [X,Y]=origin
 function init30(k){
  resetTouches();prefs.activity='normal';drive=k;ride=k!=='walk';room=null;deck19=null;time=10;heading=driver29.a=0
  player.x=camX=X;player.y=camY=Y
 }
 for(let kind of ['car','auto','scooter','cycle','walk']){
  init30(kind);let car={v:20}
  register30(X+21,Y,Math.PI,'car',0,car)
  pace=335;keys.d=true;update(.08)
  if(kind==='walk'){time+=.08;update(.08)};assert(hit30&&car.brake&&car.v===0&&pace===0&&player.x<X+12.1,kind)
  const hit=hit30,x0=player.x;time+=.05;update(.05);assert(hit===hit30&&player.x===x0)
  keys={a:true};time+=.04;update(.04);assert(player.x<x0)
 }
 init30('car')
 register30(X+20,Y,0,'car',1,{})
 pace=335;keys.d=true;update(.08);assert(player.x>X+25&&!hit30)
 init30('car');let held={v:42}
 assert(register30(X+23,Y,Math.PI,'car',0,held,true)&&held.stop30>time&&held.brake&&!hit30)
 init30('car')
 const f=Object.assign(['path',[[X-110,Y],[X+110,Y]],'',{}],{id:0}),l=laneInfo(f),local={upper28:[]}
 c=ctx;c.save();c.translate(100-X,150-Y)
 assert(walker30(f,l,0,()=>true,local))
 const start=actors30[0].x
 keys.d=true;pace=335;update(.08)
 assert(hit30&&hit30.soft&&pace===0&&player.x<X+8&&l.walk30.start===time)
 time+=.23;actors30.length=0;assert(walker30(f,l,0,()=>true,local))
 assert(Math.hypot(actors30[0].x-start,actors30[0].y-Y)>5)
 for(let i=0;i<50;i++){
  time+=.04;actors30.length=0;walker30(f,l,0,()=>true,local)
 }
 assert(time-l.walk30.start<.8)
 player.x=X+45
 for(let i=0;i<40;i++){
  time+=.04;actors30.length=0;walker30(f,l,0,()=>true,local)
 }
 assert(time-l.walk30.start>1.35)
 flash30(0,0);c.restore()
 init30('car');prefs.activity='off';register30(X+19,Y,0,'car',0,{});assert(!blocked30(2,0))
 console.log('Passed maximum speed, walking, cycle, car, scooter, e-rickshaw, reverse escape, repeat suppression, flyover, approach braking, pedestrian recovery, activity off')
})().catch(e=>{console.error(e);process.exitCode=1})
`)
