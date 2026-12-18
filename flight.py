"""Build private copies of the flight controller, clips and sprites for P4."""
from pathlib import Path
import sys,subprocess,struct,hashlib,json
if not __debug__:raise RuntimeError("Run Python without -O to enable validation.")
# The eight-byte texture key is part of the verified v1.04.1 asset format.
# Both the stored texture name and all 109 sprite identifiers depend on it.
RELEASE_TEXTURE_KEY = bytes.fromhex('50 34 5f 56 65 72 64 65')

def sha(data):return hashlib.sha256(data).hexdigest()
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


from pathlib import Path
import struct,hashlib,re
from functools import lru_cache
@lru_cache(None)
def decode(b):
 p=0;out=bytearray()
 def length(n):
  nonlocal p
  if n==15:
   while True:
    t=b[p];n+=t;p+=1
    if t!=255:break
  return n
 while p<len(b):
  s=b[p];p+=1
  n=length(s>>4);out+=b[p:p+n];p+=n
  if p==len(b):break
  d=b[p]+(b[p+1]<<8);p+=2;assert d and d<=len(out)
  for i in range(length(s&15)+4):out.append(out[-d])
 return bytes(out)

data=Path(sys.argv[1]).read_bytes()
assert sha(data)=='030db63bc46ab0cc0649b28736b5bfb73c5b6fa62c41469fae3ed61c508d159b'
p=50; packed,real,fl=struct.unpack_from('>III',data,p-12)
meta=decode(data[p:p+packed]);assert len(meta)==real
p+=packed;cnt=struct.unpack_from('>I',meta,16)[0];q=20
blocks=[]
for k in range(cnt):
 n,size,flag=struct.unpack_from('>IIH',meta,q);q+=10
 blocks.append((p,n,size,flag));p+=size
assert p==len(data)
files={}
for j in range(struct.unpack_from('>I',meta,q)[0]):
 q+=4 if j==0 else 0
 start,n,flags=struct.unpack_from('>QQI',meta,q);q+=20
 l=meta.index(0,q);s=meta[q:l].decode();q=l+1
 files[s]=(start,n)
def readat(start,n):
 out=bytearray()
 total=0
 for p,length,size,flag in blocks:
  if total+length>start and total<start+n:
   chunk=data[p:p+size]
   if flag&63:chunk=decode(chunk)
   out+=chunk[max(0,start-total):min(length,start+n-total)]
  total+=length
 return bytes(out)
res=readat(*next(iter(files.values())))
pos=res.index(b'sactx-4096');p=41
types=[]
def u(b,i):return struct.unpack_from('<I',b,i)[0]
for _ in range(u(res,37)):
 t=u(res,p);p+=23+16*(t==114);n,sz=struct.unpack_from('<II',res,p);p+=8+n*24+sz;types.append(t)
base=struct.unpack_from('>I',res,12)[0];count=u(res,p);p=(p+7)&~3
obj={}
for j in range(count):
 id,o,n,t=struct.unpack_from('<qIIi',res,p);p+=20;obj[id]=(types[t],res[base+o:base+o+n])
from PIL import Image
at=obj[1032189556269525572][1]
def getrec(v):
 ix=at.index(v[((u(v,0)+7)&~3)+60:((u(v,0)+7)&~3)+84])
 return struct.unpack_from('<q',at,ix+28)[0],struct.unpack_from('<4f',at,ix+48),u(at,ix+100)

names={v[4:4+u(v,0)].decode():v for i,(t,v) in obj.items() if t==213}
old=Path('source/Media/sharedassets9.assets').read_bytes()
assert sha(old)=='2de9e0cb303c09fed6060e390f16de87e863ecff7cf7ff0c7ed658ce4103200b'
orig=Objects(old)
assert orig.build(orig.obj,orig.typ)==old
m=orig.obj.copy();ty=orig.typ.copy()
def alloc(parent):
 i=max(m)+1;m[i]=m[parent];ty[i]=ty[parent];return i
assert len(m)==max(m)==4301
assert orig.kind[353]==91 and text_at(m[353],0)=='animator_player_plane'
assert orig.kind[5]==28 and u(m[5],64)==25
tex=alloc(5);ctrl=alloc(353)
plan={};clips={};swaps={}
# Replace the clip table references at the end of the controller.
# Preserve every state, event and binding for Cuphead and Mugman.
def bindings(id):
 v=m[id];end=len(v)-{189:56,192:52}.get(id,4)
 out=[]
 while end>=12 and u(v,end-12)==0 and orig.kind.get(rd(v,end-8,'q'))==213:
  end-=12;out.append((end,rd(v,end+4,'q')))
 assert out and u(v,end-4)==len(out),(id,len(out),end)
 return out
selected=[161,162,163,164,167,168,169,181,182,183,184,185,186,189,192,195,196,197,198]
for k in selected:
 assert orig.kind[k]==74
 clips[k]=alloc(k);v=bytearray(m[k])
 for j,s in bindings(k):
  nm=text_at(m[s],0)
  if nm.startswith(('chalice_plane_','chalice_shmup_shrink_')):
   assert nm in names
   if s not in swaps:
    swaps[s]=alloc(s)
    tid,(x,y,w,h),fl=getrec(names[nm])
    assert fl in (65,69,73,77)
    plan[s]=(nm,tid,round(x),round(y),round(w),round(h),fl&12)
   v[j:j+12]=ref(swaps[s])
 assert v!=m[k]
 m[clips[k]]=bytes(v)
assert len(plan)==109,len(plan)
v=bytearray(m[353]);assert u(v,16912)==49
replaced=set()
for j in range(16916,16916+49*12,12):
 s=rd(v,j+4,'q');assert u(v,j)==0 and orig.kind[s]==74
 if s in clips:v[j:j+12]=ref(clips[s]);replaced.add(s)
assert replaced==set(selected)
m[ctrl]=bytes(v)
# Decode the stored BC7 blocks in memory. The JavaScript step
# places the decoded tiles on a separate sheet.
S=2048;pad=4;xx=yy=pad;row=0;payload=bytearray();headers=[]
assert list(files.values())[1][0]==819516
for s in sorted(plan,key=lambda id:(-plan[id][5],id)):
 nm,tid,x,y,w,h,fl=plan[s]
 if xx+w+pad>S:yy+=row+pad*2;xx=pad;row=0
 assert yy+h+pad<=S,(nm,yy,h)
 row=max(row,h)
 texture=obj[tid][1];stride=u(texture,56)*4;ofs=u(texture,124)
 x0,y0=x//4,y//4;x1,y1=(x+w+3)//4,(y+h+3)//4
 raw=readat(819516+ofs+y0*stride,stride*(y1-y0))
 bc=b''.join(raw[r*stride+16*x0:r*stride+16*x1] for r in range(y1-y0))
 bw,bh=(x1-x0)*4,(y1-y0)*4
 payload+=Image.frombytes('RGBA',(bw,bh),bc,'bcn',(7,'BC7')).tobytes()
 headers.append(dict(name=nm,w=w,h=h,bw=bw,bh=bh,ox=x%4,oy=y%4,flip=fl,x0=xx,y0=yy))
 # Match the standalone sprite format used by the original portrait.
 # Derive the UVs from the local sprite transform in Unity 2017.
 v=bytearray(m[s]);z=align(u(v,0)+4,4)
 assert u(v,z+84)==1 and text_at(v,z+88)=='ChalicePlane'
 assert v[z+104:z+140]==bytes(36)
 j=z+116+76;j+=4+align(u(v,j),4)
 assert u(v,j)==9 and u(v,j+8)==8 and u(v,j+44)==20*u(v,j+4)
 j+=48+u(v,j+44)
 tx,ty0,tw,th,dx,dy=struct.unpack_from('<6f',v,j)
 assert (round(tw),round(th))==(w,h) and abs(tx-dx)<.001 and abs(ty0-dy)<.001,(nm,tw,th,w,h)
 assert u(v,j+32)==64 and rd(v,j+36,'f')==rd(v,j+44,'f')==1
 for d,d0,t in [(0,xx,tx),(4,yy,ty0)]:
  shift=d0-round(t);setv(v,j+d,'f',t+shift)
  off=j+40+2*d;setv(v,off,'f',rd(v,off,'f')+shift)
 # Give each pose its own key, texture reference and rectangle.
 # Keep the original vertices, pivot and clipping outline.
 v[z+60:z+76]=hashlib.sha256(RELEASE_TEXTURE_KEY + b'/' + nm.encode()).digest()[:16]
 m[swaps[s]]=bytes(v[:z+84])+bytes(16)+ref(tex)+bytes(v[z+128:])
 xx+=w+2*pad
head=json.dumps(dict(size=S,poses=headers),separators=(',',':')).encode()
print('Poses',len(plan),'clips',len(clips),'rows used',yy+row)
sheet=subprocess.run(['node',str(Path(__file__).with_name('plane_colors.js'))],input=struct.pack('<I',len(head))+head+payload,stdout=subprocess.PIPE,check=True).stdout
assert len(sheet)==S*S*4
# Store one local RGBA32 mip level and leave the DLC untouched.
v=bytearray(m[5][:120]);setv(v,52,'5i',S,S,len(sheet),4,1);setv(v,116,'i',len(sheet))
m[tex]=txt(RELEASE_TEXTURE_KEY.decode('ascii'))+bytes(v[44:])+sheet+bytes(12)
# Store the alternate controller on a single inactive child.
# This keeps the reference serialized without adding an actor or renderer.
go=alloc(3716);rt=alloc(3933);anim=alloc(4024)
assert m[3716][4:28]==ref(3933)+ref(4117) and text_at(m[3716],32)=='Chalice'
assert len(m[3933])==68 and u(m[3933],52)==0 and m[3933][56:]==ref(3881)
assert m[4024][28:40]==ref(353)
v=bytearray(m[3716]);v[4:28]=ref(rt)+ref(anim);v[36:43]=b'Variant';v[-1]=0;m[go]=bytes(v)
m[rt]=ref(go)+m[3933][12:56]+ref(3933)
v=bytearray(m[4024]);v[:12]=ref(go);v[12]=0;v[28:40]=ref(ctrl);m[anim]=bytes(v)
m[3933]=m[3933][:52]+struct.pack('<i',1)+ref(rt)+ref(3881)
result=orig.build(m,ty);post=Objects(result)
assert post.deps==orig.deps and post.obj==m and post.typ==ty
assert [k for k,v in orig.obj.items() if m[k]!=v]==[3933]
assert m[rt][56:]==ref(3933) and m[3933][56:68]==ref(rt) and not m[go][-1] and not m[anim][12]
for s,alt in swaps.items():
 va=m[alt];z=align(u(va,0)+4,4)
 assert va[z+84:z+112]==bytes(16)+ref(tex)
 assert va[:z+60]==m[s][:z+60]
 assert post.kind[alt]==213
for k,new in clips.items():
 checks=bytearray(m[new])
 for j,s in bindings(k):
  assert checks[j:j+12]==ref(swaps.get(s,s))
  checks[j:j+12]=ref(s)
 assert checks==m[k]
print('P4 sprite sheet',sha(sheet),'objects',len(m))
print('Flight assets',len(result),sha(result))
if '--emit' in sys.argv:Path('build/sharedassets9.assets').write_bytes(result)
