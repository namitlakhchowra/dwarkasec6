"""Build 1:4 neighbourhood maps from the same regions used by the street renderer."""
import json,math,collections
from pathlib import Path
from PIL import Image,ImageDraw
def read(p):return json.loads(p.read_text()) if p.exists() else []
root=Path('delhi16');out=Path('atlas27');out.mkdir(exist_ok=True)
city,dim,names,*_=read(root/'manifest.json')
_,_,base,_=json.loads(Path('index.html').read_text().split('cityPlaces]=')[1].split(';\n')[0])
dw=collections.defaultdict(list)
for f in base:
 if not f[1]:continue
 x,y=zip(*f[1])
 for i in range((min(x)-50)//4096,(max(x)+50)//4096+1):
  for j in range((min(y)-50)//4096,(max(y)+50)//4096+1):dw[f'{i}_{j}'].append(f)
colors={'yard':'#d9cec4','housing':'#eae3d9','meadow':'#cddfb2','wood':'#99c79d','park':'#a9d694','market':'#f2d7ad','school':'#f4e5bf','hospital':'#f5d1cd','lot':'#dad8d1','wetland':'#a1cfbe','water':'#80c4df','pool':'#80c4df','court':'#82b898','play':'#bad993','building':'#bbaea5'}
lines={'fort':('#a96954',3),'stream':('#7fbfd6',2),'rail17':('#8d8691',1),'path':('#fffaf0',1),'lane':('#fffdf8',2),'street':('#ffffff',4),'avenue':('#ffdc88',6),'runway':('#9e9da1',11),'taxiway':('#b2b0af',4),'metro':('#648199',2)}
allkeys=sorted(set(names)|set(dw)|set(read(Path('blocks27/index.json'))[0]))
labels={}
for name in allkeys:
 i,j=map(int,name.split('_'));x=i*4096;y=j*4096
 def pix(p):return [(round((a-x)/4),round((b-y)/4))for a,b in p]
 im=Image.new('RGB',(1024,1024),'#263e4c');d=ImageDraw.Draw(im)
 d.polygon(pix(city),'#e7e7ce')
 data=read(root/(name+'.json'))
 holes={}
 for f in read(Path('detail17')/(name+'.json')):
  if f[0]=='void':holes[f[1]]=f[2]
  elif f[0] in lines:data.append(f)
 patches=read(Path('blocks27')/(name+'.json')) or read(Path('build18')/(name+'.json'))
 for idx,v,*rest in patches:
  if idx<0:data.append(['building',v])
  elif v in ('duplicate','degenerate','underground'):data[idx]=None
 buckets=collections.defaultdict(list)
 for a,f in enumerate(data+dw[name]):
  if f and (f[0] in colors or f[0] in lines):buckets[f[0]].append((a,f))
 for k,color in colors.items():
  for a,f in buckets[k]:
   if len(f[1])<3:continue
   p=pix(f[1])
   if a in holes:
    mask=Image.new('1',im.size);md=ImageDraw.Draw(mask);md.polygon(p,1)
    for h in holes[a]:md.polygon(pix(h),0)
    im.paste(color,(0,0,1024,1024),mask)
   else:d.polygon(p,color,outline='#a99d93' if k=='building' else None)
 roads={}
 for k,(color,w) in lines.items():
  paths=[]
  for a,f in buckets[k]:
   p=f[1];pts=pix(p)
   if len(pts)<2:continue
   paths.append(pts)
   if k in ('avenue','street'):
    d.line(pts,fill='#c5bba5',width=w+2,joint='curve')
    if len(f)<3 or not isinstance(f[2],str) or not f[2]:continue
    for (u,v),(r,t) in zip(p,p[1:]):
     mx=(u+r)//2;my=(v+t)//2;length=math.hypot(r-u,t-v)
     if x<=mx<x+4096 and y<=my<y+4096 and length>max(65,roads.get(f[2],[0])[0]):
      roads[f[2]]=[int(length),mx,my,round((math.atan2(t-v,r-u)+math.pi/2)%math.pi-math.pi/2,3),f[2]]
  for pts in paths:d.line(pts,fill=color,width=w,joint='curve')
 labels[name]=sorted(roads.values(),reverse=True)[:20]
 d.line(pix(city),fill='#fff1c8',width=4)
 im.save(out/(name+'.webp'),lossless=True,quality=45,method=2)
(out/'index.json').write_text(json.dumps(labels,ensure_ascii=False,separators=(',',':')))
print(len(labels),sum(map(len,labels.values())))
