"""Build both four-row pause panels and link the map players to the DLC atlas."""
from pathlib import Path
import argparse,struct,hashlib
if not __debug__:raise RuntimeError("Run Python without -O to enable validation.")
def sha(data):return hashlib.sha256(data).hexdigest()
parser=argparse.ArgumentParser()
parser.add_argument('--emit',action='store_true')
parser.add_argument('--map-only',action='store_true')
parser.add_argument('--media',type=Path,default=Path('source/Media'))
parser.add_argument('--output',type=Path,default=Path('build'))
args=parser.parse_args()
media=args.media
mapfile=(media/'sharedassets3.assets').read_bytes()
assert sha(mapfile)=='3979fb203d4650faddd89b50ba6dbadae7cd72f1e686a37938b9c451d9199ad2'
def rd(b,j,fmt='i'):return struct.unpack_from('<'+fmt,b,j)[0]
def setv(b,j,fmt,*values):struct.pack_into('<'+fmt,b,j,*values)
def align(n,a):return (n+a-1)&-a
def ref(i):return struct.pack('<iq',0,i)
def txt(s):
 b=s.encode('utf8')
 return struct.pack('<i',len(b))+b.ljust(align(len(b),4),b'\0')
def text_at(v,i):
 n=rd(v,i);return bytes(v[i+4:i+4+n]).decode('utf8')
class Objects:
 def __init__(self,b):
  self.data=b
  meta,size,ver,base=struct.unpack_from('>4I',b)
  assert size==len(b) and ver==17 and b[16]==b[36]==0 and base%16==0
  self.base=base;self.end=meta+20
  kinds=[];p=41
  for _ in range(rd(b,37)):
   tag=rd(b,p);kinds.append(tag);p+=23+16*(tag==114)
  self.npos=p;n=rd(b,p);p=self.tab=align(p+4,4)
  self.obj={};self.typ={};self.kind={}
  prev=0;last=0
  for _ in range(n):
   i,off,size,t=struct.unpack_from('<qIIi',b,p);p+=20
   assert i>prev and off==align(last,8) and base+off+size<=len(b)
   prev=i;last=off+size
   self.obj[i]=b[base+off:base+off+size];self.typ[i]=t;self.kind[i]=kinds[t]
  assert last+base==len(b)
  self.tail=p
  refs=rd(b,p);p+=4
  for _ in range(refs):p=align(p+4,4)+8
  nf=rd(b,p);p+=4;self.deps={}
  for index in range(1,nf+1):
   p=b.index(0,p)+1+20
   end=b.index(0,p)
   self.deps[index]=b[p:end].decode('utf8');p=end+1
  assert p<=self.end and not any(b[p:self.base])
 def build(self,objs,ty):
  b=self.data;out=bytearray(b[:self.tab]);setv(out,self.npos,'i',len(objs))
  body=bytearray()
  for i,v in sorted(objs.items()):
   body.extend(bytes((-len(body))%8))
   out.extend(struct.pack('<qIIi',i,len(body),len(v),ty[i]))
   body.extend(v)
  out+=b[self.tail:self.end]
  m=len(out)-20
  out.extend(bytes((-len(out))%16))
  struct.pack_into('>4I',out,0,m,len(out)+len(body),17,len(out))
  return bytes(out+body)

art=Objects(mapfile)
assert art.kind[390]==213 and text_at(art.obj[390],0)=='tooltip_chalice'
assert struct.unpack_from('<2f',art.obj[390],28)==(544.,544.)

def map_art(panel):
 """Reference the player's existing DLC atlases in the map prefab."""
 import re
 source=(media/'sharedassets8.assets').read_bytes()
 assert sha(source) in {
  '86632c534ce82121b5f5729b66cad892b7e0293d9eecf22ef9f9d0d0b51a0eda',
  'bc2a40da683d87b4e6f35dcc96058383b470d16516678182004f46c9d337e746'}
 level=Objects(source)
 world=Objects(panel)
 assert world.deps[1]==level.deps[1]=='globalgamemanagers.assets'
 assert level.deps[7]=='sharedassets3.assets'
 # Do not introduce a reverse dependency on the level, a second atlas,
 # or any texture data. Only the render keys, geometry and tags are needed.
 objects=dict(world.obj)
 types=dict(world.typ)
 def add(template,data):
  i=max(objects)+1
  objects[i]=data
  types[i]=world.typ[template]
  return i
 assert text_at(world.obj[1688],0)=='world_map_chalice_win_0001'
 assert text_at(level.obj[10],0)=='ChaliceRecolor'
 assert struct.unpack_from('<iq',level.obj[10],20)==(1,14)
 shader=level.obj[10]
 factor=shader.index(txt('_RecolorFactor'))+len(txt('_RecolorFactor'))
 assert rd(shader,factor,'f')==0.0
 materials=[]
 for gold in (0,1):
  mat=bytearray(shader)
  setv(mat,factor,'f',float(gold))
  materials.append(add(2,mat))
 # Follow the order of the original clips, including the extra zero
 # in the native name of the tenth running frame.
 frames=[]
 for action,count,clip in [('idle',10,151),('run',16,194)]:
  names={}
  for i,v in level.obj.items():
   if level.kind[i]!=213:continue
   match=re.fullmatch('chalice_'+action+'_([0-9]+)',text_at(v,0))
   if not match:continue
   index=int(match.group(1))
   assert index not in names
   names[index]=i
  ids=[names[j] for j in range(1,count+1)]
  assert len(names)==count and b''.join(map(ref,ids)) in level.obj[clip]
  for i in ids:
   sprite=level.obj[i]
   pos=sprite.index(txt('Chalice'))
   assert rd(sprite,pos-4)==1 and sprite[pos+12:pos+48]==bytes(36)
   assert rd(sprite,align(4+rd(sprite,0),4)+40,'f')==1.0
   frames.append(add(1688,sprite))
 # Preserve the portal's two original entries. Two presenters follow,
 # then the disabled frame references and two native map loading poses.
 parent=3080
 animation=5082
 t=world.obj[parent]
 links=world.obj[animation]
 assert rd(t,52)==7 and t[-12:]==ref(0)
 assert rd(links,72)==2 and links[76:100]==ref(3205)+ref(3209)
 assert world.obj[3096][52:]==bytes(4)+ref(parent)
 assert world.obj[2681][-1]==1 and world.obj[3210][120:132]==ref(0)
 child_ids=[]
 renderers=[]
 for index in range(2,32):
  go,transform,renderer=range(max(objects)+1,max(objects)+4)
  holder=4<=index<30
  actor=not holder and index<4
  # Inactive holders give the prefab typed sprite references. Only one
  # presentation renderer is ever enabled on a joined extra player.
  node=world.obj[2681][:4]+ref(transform)+ref(renderer)+world.obj[2681][28:32]
  node+=txt('MapPose'+str(index))+world.obj[2681][-3:-1]+bytes([int(not holder)])
  assert add(2681,node)==go
  tr=bytearray(world.obj[3096])
  tr[:12]=ref(go)
  if actor:
   # Match the feet and the roughly 0.92 unit height of the map walk.
   setv(tr,28,'3f',0.,-0.10,0.)
   setv(tr,40,'3f',1/172,1/172,1.)
  assert add(3096,tr)==transform
  view=bytearray(world.obj[3210])
  view[:12]=ref(go)
  view[12]=0
  view[120:132]=ref(frames[index-4] if holder else (0 if actor else 1688))
  if not holder:view[60:72]=ref(materials[index&1])
  assert add(3210,view)==renderer
  child_ids.append(transform)
  renderers.append(renderer)
 objects[parent]=t[:52]+struct.pack('<I',7+len(child_ids))+t[56:-12]+b''.join(map(ref,child_ids))+t[-12:]
 objects[animation]=links[:72]+struct.pack('<I',32)+links[76:100]+b''.join(map(ref,renderers))+links[100:]
 data=world.build(objects,types)
 check=Objects(data)
 assert check.obj==objects and check.deps==world.deps
 assert {i for i,v in world.obj.items() if check.obj[i]!=v}=={parent,animation}
 assert len(check.obj)==len(world.obj)+118
 assert all(check.kind[i]!=28 for i in set(check.obj)-set(world.obj))
 assert check.obj[animation][76+32*12:]==links[100:]
 for index,renderer in enumerate(renderers,2):
  assert rd(check.obj[animation],80+index*12,'q')==renderer
  view=check.obj[renderer]
  assert check.kind[renderer]==212 and view[12]==0
  node=check.obj[rd(view,4,'q')]
  child=rd(node,8,'q')
  assert node[16:28]==ref(renderer) and check.obj[child][-12:]==ref(parent)
  assert rd(check.obj[parent],60+12*(index+5),'q')==child
  if 4<=index<30:
   assert not node[-1] and view[120:132]==ref(frames[index-4])
  else:
   mat=check.obj[rd(view,64,'q')]
   assert node[-1] and rd(mat,factor,'f')==float(index&1)
   assert view[120:132]==ref(0 if index<4 else 1688)
 print('PASS map sprite links, 10 idle and 16 run frames, native loading poses and two independent materials')
 return data

def build_panel(filename,source,container,parent,rows,pattern,sprite_file):
 orig=Objects(source)
 assert orig.build(orig.obj,orig.typ)==source
 if sprite_file:
  assert orig.deps[sprite_file]=='sharedassets3.assets'
  assert len(orig.obj)==max(orig.obj)==9363
 else:
  assert source==mapfile
  assert len(orig.obj)==max(orig.obj)==6183
 first,second=rows
 assert pattern[1]==second[0] and pattern[4]==second[1]
 assert pattern[10]==second[2] and pattern[12]==second[3]
 objs=dict(orig.obj);ty=dict(orig.typ)
 def go_name(v):return text_at(v,8+rd(v,0)*12)
 def children(v):return [rd(v,60+j*12,'q') for j in range(rd(v,52))]
 def reorder(v,ids):
  return bytearray(v[:52]+struct.pack('<I',len(ids))+b''.join(map(ref,ids))+v[56+12*rd(v,52):])
 def move(v,x=None,y=None,w=None,h=None):
  o=len(v)-24
  for i,val in enumerate((x,y)):
   if val is None:continue
   delta=val-rd(v,o+i*4,'f')
   setv(v,o+i*4,'f',val);setv(v,28+i*4,'f',rd(v,28+i*4,'f')+delta)
  for i,val in enumerate((w,h)):
   if val!=None:setv(v,o+8+i*4,'f',val)
 def new_go(idx,name,components):
  v=orig.obj[idx];j=4+rd(v,0)*12
  return bytearray(struct.pack('<i',len(components))+b''.join(map(ref,components))+v[j:j+4]+txt(name)+v[-3:])
 def own(idx,go):
  v=bytearray(orig.obj[idx]);v[:12]=ref(go);return v
 def label_rect(v):
  # Right-align the name within the space reserved for profiles.
  move(v,x=74.,y=-80.,w=276.,h=28.)
 def label_data(v):
  # Fit long names on one line and disable rich text.
  assert rd(v,208)==20 and rd(v,228)==2
  setv(v,216,'iii',1,12,20)
  setv(v,232,'4i',0,0,0,0)
  v[60]=0
 def row_y(n):return -56.-144.*n
 def extra(slot):
  n=slot+1
  ids=list(range(max(objs)+1,max(objs)+1+len(pattern)))
  for idx,template in zip(ids,pattern):ty[idx]=orig.typ[template]
  panel,pt,disp,root,rt,pic,pict,pc,img,tag,tagt,tc,text=ids
  objs[panel]=new_go(pattern[0],'Player'+str(n),[pt,disp])
  t=own(pattern[1],panel);objs[pt]=reorder(t,[rt])
  v=own(pattern[2],panel);v[32:44]=ref(img);v[44:56]=ref(text)
  setv(v,56,'i',slot);v[60:72]=ref(root);v[72:84]=ref(0)
  objs[disp]=v
  objs[root]=new_go(pattern[3],'P'+str(n),[rt])
  t=reorder(own(pattern[4],root),[pict,tagt]);t[80:92]=ref(pt)
  move(t,y=row_y(slot));objs[rt]=t
  objs[pic]=new_go(pattern[5],'GamerPic',[pict,pc,img]);objs[pc]=own(pattern[7],pic)
  t=own(pattern[6],pic);t[56:68]=ref(rt)
  # The visible circle covers 368 of 544 pixels, or about 100 pixels at this scale.
  move(t,w=148.,h=148.);objs[pict]=t
  v=own(pattern[8],pic);setv(v,196,'iq',sprite_file,390);v[60]=0
  if slot==3:setv(v,44,'4f',1.,.76,.29,1.)
  objs[img]=v
  objs[tag]=new_go(pattern[9],'GamerTag',[tagt,tc,text]);objs[tc]=own(pattern[11],tag)
  t=own(pattern[10],tag);t[56:68]=ref(rt);label_rect(t);objs[tagt]=t
  v=own(pattern[12],tag);label_data(v);v[252:]=txt('P'+str(n));objs[text]=v
  return pt

 assert children(objs[container])==[first[0],second[0]]
 for i,(_,root,tagt,text) in enumerate(rows):
  t=bytearray(objs[root]);move(t,y=row_y(i));objs[root]=t
  t=bytearray(objs[tagt]);label_rect(t);objs[tagt]=t
  v=bytearray(objs[text]);label_data(v);objs[text]=v
 objs[container]=reorder(objs[container],[first[0],second[0],extra(2),extra(3)])
 result=orig.build(objs,ty)
 parsed=Objects(result);allobj=parsed.obj
 assert allobj==objs and parsed.deps==orig.deps
 assert len(objs)==len(orig.obj)+26
 assert {i for i,v in orig.obj.items() if v!=allobj[i]}=={container,*first[1:],*second[1:]}
 assert parsed.data[parsed.tail:parsed.end]==orig.data[orig.tail:orig.end]
 # Check parent and child links in both directions and validate object types.
 def components(g):
  v=allobj[g];return [rd(v,8+12*j,'q') for j in range(rd(v,0))]
 def walk(t,parent):
  assert parsed.kind[t]==224 and t not in visited
  visited.add(t);v=allobj[t];ids=children(v)
  assert rd(v,60+12*len(ids),'q')==parent
  g=rd(v,4,'q');assert parsed.kind[g]==1
  refs=components(g)
  assert refs[0]==t and all(rd(allobj[r],4,'q')==g for r in refs)
  for child in ids:walk(child,t)
 visited=set()
 walk(container,parent)
 panels=children(allobj[container]);assert len(panels)==4
 for k,t in enumerate(panels):
  pg=rd(allobj[t],4,'q')
  assert go_name(allobj[pg])=='Player'+str(k+1)
  v=allobj[components(pg)[1]]
  assert len(v)==112 and rd(v,56)==k
  pic,tag,root=(rd(v,z,'q') for z in (36,48,64))
  rt=components(root)[0]
  assert children(allobj[t])==[rt] and rd(allobj[rt],32,'f')==row_y(k)
  picture,text=allobj[pic],allobj[tag]
  assert len(picture)==236 and parsed.typ[pic]==parsed.typ[pattern[8]]
  assert parsed.typ[tag]==parsed.typ[pattern[12]] and rd(text,216)==1
  assert go_name(allobj[rd(picture,4,'q')])=='GamerPic' and go_name(allobj[rd(text,4,'q')])=='GamerTag'
  if k>=2:
   assert rd(v,76,'q')==0 and go_name(allobj[root])==text_at(text,252)=='P'+str(k+1)
   assert struct.unpack_from('<iq',picture,196)==(sprite_file,390)
   assert (rd(picture,52,'f')<.5)==(k==3)
   assert len(children(allobj[rt]))==2
  else:assert picture==orig.obj[pic]
  # Measure the row in the virtual coordinate system of the 1280 x 720 canvas.
  # Account for the transparent padding around the circle (368/544 visible).
  cy=360-190-149.5-row_y(k)+58
  size=104 if k<2 else 148*368/544
  top,bottom=cy-size/2,cy+size/2
  tagrect=allobj[components(rd(text,4,'q'))[0]]
  x,y,width,height=struct.unpack_from('<4f',tagrect,len(tagrect)-24)
  name_y=cy-58+50-y-height/2
  assert top>69 and bottom<name_y and name_y+height<665
  assert 640+355-55+50+x-width/2>892
  if k:assert previous_end<top
  previous_end=name_y+height
  print('P',k+1,'portrait',round(top),round(bottom),'name',round(name_y),round(previous_end))
 if not sprite_file:result=map_art(result)
 print(filename,len(result),sha(result),'objects',len(Objects(result).obj),'validated')
 if args.emit:
  with (args.output/filename).open('xb') as output:
   output.write(result)

# The map owns the sprite, while the level uses an external dependency.
# Object IDs differ even though the original panels share the same layout.
build_panel('sharedassets3.assets',mapfile,4173,4032,
            [(4608,4228,4305,5344),(4795,4227,4291,5783)],
            [2850,4795,5617,2500,4227,2912,4802,3490,5933,2935,4291,3428,5783],0)
if not args.map_only:
 old=(media/'sharedassets8.assets').read_bytes()
 assert sha(old)=='86632c534ce82121b5f5729b66cad892b7e0293d9eecf22ef9f9d0d0b51a0eda'
 build_panel('sharedassets8.assets',old,8470,8021,
             [(8176,8078,8250,8795),(8403,8421,8235,9074)],
             [5837,8403,8923,6184,8421,5817,8157,7953,8827,6206,8235,7802,9074],7)
