"""Extend the player list in the in-level pause menu.
Reuse the portrait sprite from the asset file already linked by the level.
"""
from pathlib import Path
import sys,struct,hashlib
if not __debug__:raise RuntimeError("Run Python without -O to enable validation.")
def sha(data):return hashlib.sha256(data).hexdigest()
media=Path('source/Media')
old=(media/'sharedassets8.assets').read_bytes()
mapfile=(media/'sharedassets3.assets').read_bytes()
assert sha(old)=='86632c534ce82121b5f5729b66cad892b7e0293d9eecf22ef9f9d0d0b51a0eda'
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

orig=Objects(old);art=Objects(mapfile)
assert orig.deps[7]=='sharedassets3.assets'
assert art.kind[390]==213 and text_at(art.obj[390],0)=='tooltip_chalice'
assert struct.unpack_from('<2f',art.obj[390],28)==(544.,544.)
assert orig.build(orig.obj,orig.typ)==old
assert len(orig.obj)==9363 and max(orig.obj)==9363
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
 pattern=[5837,8403,8923,6184,8421,5817,8157,7953,8827,6206,8235,7802,9074]
 ids=list(range(max(objs)+1,max(objs)+1+len(pattern)))
 for idx,template in zip(ids,pattern):ty[idx]=orig.typ[template]
 panel,pt,disp,root,rt,pic,pict,pc,img,tag,tagt,tc,text=ids
 objs[panel]=new_go(5837,'Player'+str(n),[pt,disp])
 t=own(8403,panel);objs[pt]=reorder(t,[rt])
 v=own(8923,panel);v[32:44]=ref(img);v[44:56]=ref(text)
 setv(v,56,'i',slot);v[60:72]=ref(root);v[72:84]=ref(0)
 objs[disp]=v
 objs[root]=new_go(6184,'P'+str(n),[rt])
 t=reorder(own(8421,root),[pict,tagt]);t[80:92]=ref(pt)
 move(t,y=row_y(slot));objs[rt]=t
 objs[pic]=new_go(5817,'GamerPic',[pict,pc,img]);objs[pc]=own(7953,pic)
 t=own(8157,pic);t[56:68]=ref(rt)
 # The visible circle covers 368 of 544 pixels, or about 100 pixels at this scale.
 move(t,w=148.,h=148.);objs[pict]=t
 v=own(8827,pic);setv(v,196,'iq',7,390);v[60]=0
 if slot==3:setv(v,44,'4f',1.,.76,.29,1.)
 objs[img]=v
 objs[tag]=new_go(6206,'GamerTag',[tagt,tc,text]);objs[tc]=own(7802,tag)
 t=own(8235,tag);t[56:68]=ref(rt);label_rect(t);objs[tagt]=t
 v=own(9074,tag);label_data(v);v[252:]=txt('P'+str(n));objs[text]=v
 return pt

assert children(objs[8470])==[8176,8403]
for i,(root,tagt,text) in enumerate([(8078,8250,8795),(8421,8235,9074)]):
 t=bytearray(objs[root]);move(t,y=row_y(i));objs[root]=t
 t=bytearray(objs[tagt]);label_rect(t);objs[tagt]=t
 v=bytearray(objs[text]);label_data(v);objs[text]=v
objs[8470]=reorder(objs[8470],[8176,8403,extra(2),extra(3)])
result=orig.build(objs,ty)
parsed=Objects(result);allobj=parsed.obj
assert allobj==objs and parsed.deps==orig.deps
assert len(objs)==9389
assert {i for i,v in orig.obj.items() if v!=allobj[i]}=={8470,8078,8421,8250,8235,8795,9074}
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
walk(8470,8021)
rows=children(allobj[8470]);assert len(rows)==4
for k,t in enumerate(rows):
 pg=rd(allobj[t],4,'q')
 assert go_name(allobj[pg])=='Player'+str(k+1)
 v=allobj[components(pg)[1]]
 assert len(v)==112 and rd(v,56)==k
 pic,tag,root=(rd(v,z,'q') for z in (36,48,64))
 rt=components(root)[0]
 assert children(allobj[t])==[rt] and rd(allobj[rt],32,'f')==row_y(k)
 picture,text=allobj[pic],allobj[tag]
 assert len(picture)==236 and parsed.typ[pic]==parsed.typ[8827]
 assert parsed.typ[tag]==parsed.typ[9074] and rd(text,216)==1
 assert go_name(allobj[rd(picture,4,'q')])=='GamerPic' and go_name(allobj[rd(text,4,'q')])=='GamerTag'
 if k>=2:
  assert rd(v,76,'q')==0 and go_name(allobj[root])==text_at(text,252)=='P'+str(k+1)
  assert struct.unpack_from('<iq',picture,196)==(7,390)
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
 if k:assert prev<top
 prev=name_y+height
 print('P',k+1,'portrait',round(top),round(bottom),'name',round(name_y),round(prev))
print('UI',len(result),sha(result),'objects',len(allobj),'validated')
if '--emit' in sys.argv:
 Path('build/sharedassets8.assets').write_bytes(result)
