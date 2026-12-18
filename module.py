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
ranges.update(equip0=(0x7a2353,13,0,13))
ranges.update(equip1=(0x7b7d65,9,0,9))
ranges.update(equip2=(0x7b8384,13,0,13))
ranges.update(equip3=(0x7b86fd,17,0,17))
ranges.update(equip4=(0x7b8a91,13,0,13))
ranges.update(equip5=(0x79baf2,13,0,13))
ranges.update(shopkeys=(0x2885a3,7,0,7))
ranges.update(maptick=(0x335708,5,0,5))
ranges.update(mapdraw=(0x335e80,7,0,7))
assert orig[offset+0x335e80:offset+0x335e87].hex() == '488b47604885c0', 'Unexpected map motor update'
ranges.update(mapfocus=(0x2ad040,8,0,8))
assert orig[offset+0x2ad040:offset+0x2ad048].hex() == 'c5fb1045c84584e4', 'Unexpected map center branch'
ranges.update(firstactor=(0x6ef35c,7,0,7))
ranges.update(randomactor=(0x6eedf5,7,0,7))
ranges.update(upper=(0x6efbea,7,0,7))
ranges.update(allowcenter=(0x6ef83e,6,0,6))
ranges.update(allowfocus=(0x6efa0e,6,0,6))
ranges.update(padowner=(0x6e8181,7,0,7))
ranges.update(slotreset=(0x6ea500,6,0,6))
ranges.update(titlereset=(0x6ea890,6,0,6))
ranges.update(tick=(0x22e32d,7,0,7),protect=(0x22f58e,5,0,5),recheck=(0x2302ce,12,0,12),roster=(0x2ba610,0x1380,0,0x1380))
ranges.update(menu=(0x2be520,1872,0,1872))
ranges.update(acceptone=(0x7832eb,5,0,5))
ranges.update(accepttwo=(0x783254,5,0,5))
ranges.update(cancelkey=(0x783062,5,0,5))
ranges.update(ghostcheck=(0x6e2b39,7,0,7))
ranges.update(checknear=(0x25c86b,5,0,5))
ranges.update(firstnear=(0x25c908,5,0,5))
ranges.update(againnear=(0x25c926,5,0,5))
ranges.update(anynear=(0x25c10b,5,0,5))
ranges.update(hostnear=(0x25c279,5,0,5))
ranges.update(anypress=(0x25c186,5,0,5))
ranges.update(hostpress=(0x25c2f0,5,0,5))
ranges.update(modal=(0x2bc560,2064,0,2064))
ranges.update(popup_press0=(0x261577,5,0,5))
ranges.update(popup_press1=(0x362503,5,0,5))
ranges.update(popup_press2=(0x36253f,5,0,5))
ranges.update(popup_press3=(0x3625b1,5,0,5))
ranges.update(popup_press4=(0x3625ed,5,0,5))
ranges.update(popup_press5=(0x364f63,5,0,5))
ranges.update(popup_press6=(0x364f9f,5,0,5))
ranges.update(popup_press7=(0x365011,5,0,5))
ranges.update(popup_press8=(0x36504d,5,0,5))
ranges.update(popup_press9=(0x36ae61,5,0,5))
ranges.update(popup_press10=(0x36aea0,5,0,5))
ranges.update(popup_press11=(0x36aedf,5,0,5))
ranges.update(popup_press12=(0x36af1b,5,0,5))
ranges.update(dialogue_press0=(0x5b9b61,5,0,5))
ranges.update(dialogue_press1=(0x5b9c74,5,0,5))
ranges.update(dialogue_press2=(0x5be575,5,0,5))
ranges.update(dialogue_press3=(0x5be653,5,0,5))
ranges.update(dialogue_press4=(0x3151f1,5,0,5))
ranges.update(dialogue_press5=(0x315771,5,0,5))
ranges.update(dialogue_press6=(0x37dfd3,5,0,5))
ranges.update(dialogue_release0=(0x5b9ad8,5,0,5))
ranges.update(prompttarget=(0x25d72f,34,0,34))
ranges.update(options_up=(0x3abc33,13,0,13))
ranges.update(options_down=(0x3abe12,13,0,13))
ranges.update(options_right=(0x3abedd,13,0,13))
ranges.update(options_left=(0x3ac035,13,0,13))
ranges.update(options_key0=(0x3ab9dc,5,0,5))
ranges.update(options_key1=(0x3ab9fc,5,0,5))
ranges.update(options_key2=(0x3abb36,5,0,5))
ranges.update(options_key3=(0x3ae41e,5,0,5))
ranges.update(parry_count=(0x6f6091,7,0,7))
assert orig[offset+0x6f6091:offset+0x6f6098].hex() == '448bb880000000', 'Unexpected parry_count site'
ranges.update(parry_chain=(0x6f6513,7,0,7))
assert orig[offset+0x6f6513:offset+0x6f651a].hex() == '448bb880000000', 'Unexpected parry_chain site'
ranges.update(coin_start=(0x23e38c,7,0,7))
assert orig[offset+0x23e38c:offset+0x23e393].hex() == '488b3d1582e601', 'Unexpected coin_start site'
ranges.update(coin_missing=(0x23e3ff,6,0,6))
assert orig[offset+0x23e3ff:offset+0x23e405].hex() == '0f84c0fcffff', 'Unexpected coin_missing site'
ranges.update(coin_gone=(0x23e442,6,0,6))
assert orig[offset+0x23e442:offset+0x23e448].hex() == '0f847dfcffff', 'Unexpected coin_gone site'
ranges.update(coin_far=(0x23e4fb,6,0,6))
assert orig[offset+0x23e4fb:offset+0x23e501].hex() == '0f86c4fbffff', 'Unexpected coin_far site'
ranges.update(coin_owner=(0x23e501,7,0,7))
assert orig[offset+0x23e501:offset+0x23e508].hex() == '418bb680000000', 'Unexpected coin_owner site'
ranges.update(world_open=(0x26b1e3,5,0,5))
assert orig[offset+0x26b1e3:offset+0x26b1e8].hex() == 'e898000000', 'Unexpected world_open site'
ranges.update(world_resume=(0x78304f,5,0,5))
assert orig[offset+0x78304f:offset+0x783054].hex() == 'e82c82aeff', 'Unexpected world_resume site'
ranges.update(world_up=(0x783405,13,0,13))
assert orig[offset+0x783405:offset+0x783412].hex() == '496344241849ffc54939c57cbc', 'Unexpected world_up site'
ranges.update(world_down=(0x7834cc,13,0,13))
assert orig[offset+0x7834cc:offset+0x7834d9].hex() == '496344241849ffc54939c57cbc', 'Unexpected world_down site'
ranges.update(shop_back=(0x2887f1,5,0,5))
assert orig[offset+0x2887f1:offset+0x2887f6].hex() == 'e80a64b000', 'Unexpected shop_back site'
ranges.update(solo_start=(0x22ef57,5,0,5),pair_start=(0x22f014,5,0,5))
assert orig[offset+0x22ef57:offset+0x22ef5c].hex() == 'e8c4330400', 'Unexpected solo entry call'
assert orig[offset+0x22f014:offset+0x22f019].hex() == 'e807330400', 'Unexpected paired entry call'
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

# Weapon call sites are linked above to the individual runtime loadouts.
for addr in (0x6f034e,0x892dc3,0x892de3):dst[offset+addr+1]=4
# Select the additional player's local stats, and allow the fourth intro.
pack_into=struct.pack_into
pack_into('<i',dst,offset+0x6f39f3,0x2bee70-0x6f39f7)
dst[offset+0x9b91a8]=0x82
assert len(dst)==len(orig)
print('Module SHA256',sha(dst))
assert sha(dst)=='d046bb9ff911cfbfa3d2d03913cfe1191696b73d68307dc56eb57b2784d99f8b', 'Unexpected output. Check LLVM version.'
with Path('build',module).open('xb') as f:f.write(dst)
