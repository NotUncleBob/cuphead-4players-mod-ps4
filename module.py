"""Compile the offline local co-op module against one verified European build."""
from pathlib import Path
import hashlib,struct
if not __debug__:raise RuntimeError("Run without -O")
def sha(b):return hashlib.sha256(b).hexdigest()
offset=63056
module='Il2CppUserAssemblies.prx'
import sys
orig=Path('source/Media/Modules',module).read_bytes()
assert sha(orig)=='2eb1266d3b3125fc8664548c578894d13db75cbcede2446fc2e1f72c97f7c307'
dst=bytearray(orig)
ranges={"count":[2288496,1824,557,703],
 "spawn":[2288496,1824,1451,1740],
 "lateb":[2290784,608,385,568],
 "retire":[2293952,560,384,477],
 "display":[2876688,3344,1913,2400],
 "hud":[7832496,1136,564,998],
 "inputs":[7235088,624,455,601],
 "clear":[7269648,160,106,149],
 "loadout":[7208000,32,0,32],
 "battle":[2332144,2512,1169,1227],
 "advance":[2334784,1520,1010,1068],
 "pit":[7885984,432,227,290],
 "focus":[7272896,464,84,403],
 "centerxy":[7272432,464,84,403],
 "stats":[2876688,3344,2400,2630],
 "coop":[2856976,8576,0,3458],
 "key":[2536064,432,364,369],
 "sub":[7833632,1552,239,244],
 "notify":[7833632,1552,714,720],
 "card":[7847264,384,71,79],
 "charge":[7838320,2528,2202,2221],
 "refresh":[7842976,608,59,66],
 "format":[7222016,192,144,185],
 "planeid":[10194016,896,77,82],
 "active":[10175392,176,56,65],
 "airintro":[10194912,1760,83,92],
 "airweapon":[10252048,560,329,334],
 "airtint":[10177104,2528,2106,2113],
 "airrender":[10194912,1760,653,660],
 "resetplane":[10202144,272,186,195],
 "reviveplane":[10204672,256,180,189],
 "groundmat":[7896480,6992,3948,3999],
 "airmat":[10177104,2528,1921,1972],
 "groundgold":[7896480,6992,4097,4116],
 "airgold":[10177104,2528,2070,2089],
 "showchalice":[7913760,288,240,247],
 "noinfo":[2876688,3344,0,1],
 "airpaint":[10201872,272,188,197],
 "profiles":[13061152,1424,0,6]}

ranges.update(survive=(0x22e2c7,77,0,77),choose=(0x22ec79,7,0,7),
 capacity1=(0x22ec88,5,0,5),capacity2=(0x22ecab,5,0,5),
 latea=(0x22f593,49,0,49),fallback=(0x2bef56,20,0,20),
 ex=(0x2bef6a,55,0,55),box=(0x2bf095,15,0,15),
 padstate=(0x2bf254,124,0,124),mapthird=(0x6e332a,102,0,102))
ranges.update(entryhp=(0x6f72ee,7,0,7))
ranges.update(pausekeys=(0x782e84,7,0,7))
ranges.update(tick=(0x22e32d,7,0,7),protect=(0x22f58e,5,0,5),recheck=(0x2302ce,12,0,12),roster=(0x2ba610,0x1380,0,0x1380))
b=Path("build/coop.elf").read_bytes()
def section(i):return struct.unpack_from('<II4Q2I2Q',b,struct.unpack_from('<Q',b,40)[0]+64*i)
N,table=struct.unpack_from('<HH',b,60);tab=section(table)[4]
asm={}
for i in range(1,N):
 idx,kind,fl,addr,start,length,*_=section(i)
 if not length or not fl&2:continue
 name=b[tab+idx:b.index(0,tab+idx)].decode()[1:]
 asm[name]=(addr,b[start:start+length])

assert set(asm)==set(ranges)
seen=set()
for key,(st,size,l,h) in ranges.items():
 addr,data=asm[key]
 assert addr==st+l and 0<len(data)<=h-l and h<=size,(key,len(data),h-l)
 chunk=set(range(st+l,st+h))
 assert not (seen&chunk)
 seen.update(chunk)
 dst[offset+st+l:offset+st+h]=data.ljust(h-l,b'\x90')

# IDs 1, 2 and 3 use the same equipment slot. Keep the game's invalid-ID path.
weapons=[
  ("LevelPlayerWeaponManager.LevelInit", 0x7a22a0, 0x1f0, 0xad, 0xb3, 0xc0, 0xc6, 0xca, 0x1c5),
  ("LevelPlayerWeaponManager.HandleWeaponSwitch", 0x7b7c80, 0x160, 0xdf, 0xe5, 0xee, 0xf4, 0xf8, 0x14d),
  ("LevelPlayerWeaponManager.HandleWeaponFiring (1)", 0x7b7de0, 0xb50, 0x59e, 0x5a4, 0x5b1, 0x5b7, 0x5bb, 0xb2d),
  ("LevelPlayerWeaponManager.HandleWeaponFiring (2)", 0x7b7de0, 0xb50, 0x917, 0x91d, 0x92e, 0xa1d, 0xa21, 0xb2d),
  ("LevelPlayerWeaponManager.StartSuper", 0x7b8930, 0x2d0, 0x15b, 0x161, 0x16e, 0x174, 0x178, 0x2bd),
  ("LevelPlayerAnimationController.OnSuper", 0x79ba40, 0x1f0, 0xac, 0xb2, 0xbf, 0xce, 0xdc, 0x1cb),
]
pack=struct.pack
for name,start,size,read_id,at,one,two,finish,bad in weapons:
 guard=(b'\x77'+pack('<b',bad-at-5) if name.endswith('HandleWeaponSwitch')
        else b'\x0f\x87'+pack('<i',bad-at-9))
 second=(b'\x0f\x85'+pack('<i',two-one) if name.endswith('Firing (2)')
         else b'\x75'+pack('<b',two-one))
 choose=b'\x83\xf9\x03'+guard+b'\x85\xc9'+second
 assert len(choose)==one-at
 dst[offset+start+at:offset+start+one]=choose
for addr in (0x6f034e,0x892dc3,0x892de3):dst[offset+addr+1]=4
# Select the additional player's local stats, and allow the fourth intro.
pack_into=struct.pack_into
pack_into('<i',dst,offset+0x6f39f3,0x2bee70-0x6f39f7)
dst[offset+0x9b91a8]=0x82
assert len(dst)==len(orig)
print('Module SHA256',sha(dst))
assert sha(dst)=='e481a7caeb63bb37ce6929e23e36531df726e78cc716777ebe0d1abc9cd6d4a4', 'Unexpected output. Check LLVM version.'
with Path('build',module).open('xb') as f:f.write(dst)
