// Deterministic PeerJS doubles exercise the actual game protocol without public network traffic.
const fs=require('node:fs'),assert=require('node:assert/strict'),{EventEmitter}=require('node:events')
const html=fs.readFileSync(__dirname+'/../index.html','utf8')
const source=html.slice(html.indexOf('function friends36(){'),html.indexOf('const paintFriends=friends36()'))
const peers=new Map(),timers=new Set()
class Link extends EventEmitter{
 constructor(label){super();this.label=label;this.open=true}
 send(data){
  const copy=JSON.parse(JSON.stringify(data))
  queueMicrotask(()=>{if(this.open)this.other.emit('data',copy)})
 }
 close(){
  if(!this.open)return
  this.open=false;this.other.open=false;this.emit('close');this.other.emit('close')
 }
}
class Peer extends EventEmitter{
 constructor(id){
  super();this.id=typeof id==='string'?id:crypto.randomUUID();peers.set(this.id,this);this.links=[]
  queueMicrotask(()=>this.emit('open',this.id))
 }
 connect(key,opts){
  const host=peers.get(key),a=new Link(opts.label),b=new Link(opts.label)
  a.other=b;b.other=a;this.links.push(a)
  if(!host){queueMicrotask(()=>this.emit('error',{type:'peer-unavailable'}));return a}
  host.links.push(b)
  queueMicrotask(()=>{host.emit('connection',b);b.emit('open');a.emit('open')})
  return a
 }
 reconnect(){this.disconnected=false;this.emit('open',this.id)}
 destroy(){peers.delete(this.id);for(const l of this.links)l.close()}
}
function client(x){
 const el=()=>({value:'',style:{},children:[],replaceChildren(){this.children=[]},append(e){this.children.push(e)},close(){}})
 const elements={},$=id=>elements[id]??=el(),draws=[]
 const env={$,window:{Peer},document:{createElement:el},setInterval:f=>{timers.add(f);return f},
  clearInterval:f=>timers.delete(f),addEventListener:()=>{},player:{x,y:0,dir:2},ride:false,drive:'walk',
  heading:0,walk:0,room:null,journey:null,west:-500,north:-500,spanX:1000,spanY:1000,
  modes:{walk:1,cycle:1,car:1,auto:1,scooter:1},map:false,dirty:false,time:1,
  c:{save(){},restore(){},translate(){},rotate(){}},stroke(){},paint(){draws.push('direction')},ink:'black',kid(){draws.push('kid')},vehicle(){draws.push('car')},
  sceneLight:()=>[0],sign(){},box(){},oval(){draws.push('map')},toggle(){},selectPoint:p=>draws.push(p)}
 const paint=new Function('env','with(env){'+source+';return friends36()}')(env)
 return {$,env,draws,paint:()=>paint(400,400,100,100,1),async join(code){
  $('friendCode').value=code
  await $('friendJoin').onclick()
  await frame()
 }}
}
async function frame(){
 await new Promise(setImmediate)
 for(const fn of timers)fn()
 await new Promise(setImmediate)
}
;(async()=>{
 const h=client(0),a=client(10),b=client(20),c=client(30),d=client(40)
 await a.join('bad');assert.equal(peers.size,0)
 await h.$('friendCreate').onclick();await frame()
 const code=h.$('friendCode').value
 assert.equal(code.length,12)
 await a.join(code.toLowerCase());await b.join(code);await c.join(code);await frame()
 for(const user of [h,a,b,c])assert.equal(user.$('friendList').children.length,3)
 await d.join(code);assert.match(d.$('friendStatus').textContent,/full/)
 a.env.ride=true;a.env.drive='car';a.env.player.x=75
 await frame();await frame()
 h.paint();assert.deepEqual(h.draws,['car','kid','kid'])
 b.env.map=true;b.paint();assert.equal(b.draws.filter(x=>x==='map').length,6)
 h.$('friendList').children[0].onclick();assert.equal(h.draws.at(-1)[0],75)
 a.env.room={};await frame();await frame()
 assert(h.$('friendList').children[0].disabled)
 c.$('friendLeave').onclick();await frame();assert.equal(h.$('friendList').children.length,2)
 await d.join(code);await frame();assert.equal(h.$('friendList').children.length,3)
 const host=peers.get('delhi36-'+code)
 const before=timers.size
 host.disconnected=true;host.emit('disconnected')
 await new Promise(resolve=>setTimeout(resolve,850));await frame()
 assert.equal(host.disconnected,false)
 assert.equal(timers.size,before)
 assert.equal(h.$('friendList').children.length,3)
 a.env.room=null;a.env.player.x=450
 await frame();await frame();await frame();h.paint()
 assert(h.draws.includes('direction'))
 host.links.at(-1).emit('data',[1,2,'unknown',0,0,0]);await frame()
 assert.equal(h.$('friendList').children.length,2)
 h.$('friendLeave').onclick();await frame()
 assert.equal(timers.size,0);assert.equal(peers.size,0)
 await b.join(code);assert.match(b.$('friendStatus').textContent,/unavailable/)
 assert.equal(b.$('friendCode').value,code)
 console.log('Passed reconnect, off-screen markers, 4-player sync, movement, map, meeting pins, away, capacity, invalid messages, rejoin and host exit.')
})().catch(e=>{console.error(e);process.exitCode=1})
