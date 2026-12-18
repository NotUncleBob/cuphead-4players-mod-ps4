"""Rebuild the boot scene and controller data locally. OnGUI stays disabled."""
from pathlib import Path
import hashlib,struct
import rewired as rw

BASE_SCENE='37675b50f1dc7dd6bebde90632a10e1e248a0272a9d97958a64625ee15f95c16'
GLOBAL='78106c5b8032773b66892b67372dfd8d5ed1ea95b679b925751111dade34e83a'
PANEL='DEBUG_RewiredPrinter'
SCRIPT=994
LAYOUT=bytes.fromhex('05524b8f659e7bfe5756d1335fec24ba')
# Unique local type label. Actual script resolution uses script index 1 and the
# external MonoScript reference. Original project GUID is unavailable.
TAG=hashlib.sha256(b'CUSA20469/01.04/pad-diagnostic/DEBUG_RewiredPrinter').digest()[:16]
P=struct.pack
u=rw.u32
put=rw.put
sha=rw.sha
need=rw.need


def inspect(data):
    ms,size,version,base=struct.unpack_from('>4I',data)
    need(size==len(data) and version==17 and data[36]==0 and ms+20<=base,'Unity header')
    pos=41
    types=[]
    for _ in range(u(data,37)):
        end=pos+23+16*(u(data,pos)==114)
        types.append(data[pos:end])
        pos=end
    count=u(data,pos)
    pos=(pos+7)&~3
    rows={}
    content={}
    spans=[]
    for _ in range(count):
        ident,start,n,typ=struct.unpack_from('<qIII',data,pos)
        need(start%8==0 and n>0 and ident not in rows and typ<len(types),'Directory')
        rows[ident]=data[pos:pos+20]
        pos+=20
        end=start+base+n
        spans.append((base+start,end))
        need(end<=size,'Object out of bounds')
        content[ident]=data[base+start:end]
    ns=u(data,pos)
    pos+=4
    scripts=list(struct.iter_unpack('<Iq',data[pos:pos+12*ns]))
    pos+=12*ns
    spans.sort()
    need(all(l[1]<=r[0] for l,r in zip(spans,spans[1:])),'Overlapping objects')
    need(spans[-1][1]==size and pos<ms+20,'Unexpected footer')
    return types,rows,content,scripts,data[pos:ms+20],base


def make_scene(old,registry):
    need(sha(old)==BASE_SCENE and sha(registry)==GLOBAL,'Unknown scene build')
    types,rows,items,scripts,tail,base=inspect(old)
    need(scripts==[(1,515)] and list(items)==list(range(1,12)) and len(types)==9,'Scene changed')
    need(types[8][:7]==P('<IBh',114,0,0) and types[8][-16:]==LAYOUT,'Original behaviour')
    need(items[11]==P('<IqIIqI',0,1,1,1,515,0),'Original behaviour pointer')
    script=inspect(registry)[2][SCRIPT]
    need(script==rw.string(PANEL)+P('<i',0)+LAYOUT+rw.string(PANEL)+rw.string('')+
         rw.string('Assembly-CSharp.dll')+bytes(1),'Panel is not present with the expected fields')
    # One independent root, so DontDestroyOnLoad cannot retain a camera or the start scene.
    new_type=P('<IBh',114,0,1)+TAG+LAYOUT
    body=bytearray(old[base:])
    go=P('<IIqIqI',2,0,13,0,14,0)+rw.string('P3 Monitor')+P('<HB',0,1)
    transform=P('<Iq4f3f3fIIq',0,12,0,0,0,1,0,0,0,1,1,1,0,0,0)
    need(transform[12:]==items[3][12:],'Transform layout')
    behaviour=P('<IqIIqI',0,12,1,1,SCRIPT,0)
    added={}
    for i,typ,b in [(12,0,go),(13,1,transform),(14,9,behaviour)]:
        body.extend(bytes(-len(body)%8))
        added[i]=P('<qIII',i,len(body),len(b),typ)
        body.extend(b)
    meta=bytearray(old[:37]+P('<I',10)+b''.join(types)+new_type+P('<I',14))
    meta.extend(bytes(-len(meta)%4))
    meta.extend(b''.join(rows.values())+b''.join(added.values()))
    meta.extend(P('<IIqIq',2,1,515,1,SCRIPT)+tail)
    need(len(meta)<=base,'Scene directory too large')
    struct.pack_into('>II',meta,0,len(meta)-20,base+len(body))
    out=bytes(meta)+bytes(base-len(meta))+bytes(body)
    ts,rs,objs,ss,extra,at=inspect(out)
    need(ts==types+[new_type] and ss==scripts+[(1,SCRIPT)] and at==base and extra==tail,'Scene references')
    need(all(rs[i]==rows[i] and objs[i]==items[i] for i in items),'Original scene changed')
    need([objs[i] for i in (12,13,14)]==[go,transform,behaviour],'Panel not linked')
    # Derive the original directory from the edited one, with no original object data.
    rev=bytearray(out[:37]+P('<I',9)+b''.join(ts[:-1])+P('<I',11))
    rev.extend(bytes(-len(rev)%4))
    rev.extend(b''.join(rs[i] for i in range(1,12))+P('<IIq',1,*ss[0])+extra)
    struct.pack_into('>II',rev,0,len(rev)-20,at+struct.unpack_from('<I',rs[12],8)[0])
    restored=bytes(rev)+bytes(at-len(rev))+out[at:at+struct.unpack_from('<I',rs[12],8)[0]]
    need(sha(restored)==BASE_SCENE,'Scene restoration failed')
    return out



media=Path('source/Media')
scene=make_scene((media/'level0').read_bytes(), (media/'globalgamemanagers.assets').read_bytes())
need(sha(scene)=='5cdc68159468143a508c006b3b62a665d059d42a1833da562986ed8aceccfb8f','Wrong scene')
for name,data in [('level0',scene),('resources.assets',rw.four_players((media/'resources.assets').read_bytes()))]:
    with Path('build',name).open('xb') as f:f.write(data)
    print(name,sha(data))
