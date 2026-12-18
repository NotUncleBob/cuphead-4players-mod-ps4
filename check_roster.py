"""Exercise the linked x86-64 code with mocked Unity calls. Requires Unicorn 2.1.4."""
from pathlib import Path
import struct
import sys
import re
import itertools
from unicorn import Uc, UC_ARCH_X86, UC_MODE_64, UC_HOOK_CODE
from unicorn.x86_const import *
src=Path(__file__).parent
elf=Path(sys.argv[1] if len(sys.argv)>1 else 'build/coop.elf').read_bytes()
def section(i):
    return struct.unpack_from('<II4Q2I2Q',elf,struct.unpack_from('<Q',elf,40)[0]+64*i)
def word(b,i):
    return b[i:b.index(0,i)].decode()
m=Uc(UC_ARCH_X86,UC_MODE_64)
m.mem_map(0x200000,0x2000000)
m.mem_map(0x3000000,0x300000)
symbols={k:int(v,16) for k,v in re.findall(r'^(\w+) = (0x[0-9a-fA-F]+);', (src/'coop.ld').read_text(),re.M)}
for n in range(struct.unpack_from('<H',elf,60)[0]):
    i,kind,flags,address,start,size,link,*_=section(n)
    if flags&2 and size:
        m.mem_write(address,elf[start:start+size])
    if kind==2:
        off=section(link)[4]
        for name,_,_,_,val,_ in struct.iter_unpack('<IBBHQQ',elf[start:start+size]):
            if name: symbols[word(elf,off+name)]=val
def put(a,v,w=8):
    m.mem_write(a,int(v).to_bytes(w,'little'))
def get(a,w=8):
    return int.from_bytes(m.mem_read(a,w),'little')
def r(key):
    return m.reg_read(globals()['UC_X86_REG_'+key.upper()])
def w(key,v):
    m.reg_write(globals()['UC_X86_REG_'+key.upper()],v)
def finish(v=0):
    sp=r('rsp')
    w('rax',v)
    w('rip',get(sp))
    w('rsp',sp+8)
L,A,B,H,T,S,V,D,G,P=[0x3000000+i*0x1000 for i in range(10)]
STOP=0x3210000
players=[0x3100000+i*0x1000 for i in range(4)]
pads=[0x3110000+i*0x1000 for i in range(4)]
tags=[0x3120000+i*0x1000 for i in range(4)]
pos,leave,join=0x3200010,0x3200020,0x3200030
def actor(i):
    return get(A+32+i*8)
def activate(i,yes=True):
    put(A+32+8*i,players[i] if yes else 0)
def mask():
    return sum(1<<i for i in range(4) if actor(i))
def reset(second=False):
    global connected,edges,held,dead,paused,blocked,events,names,failed
    global live_center
    live_center = None
    m.mem_write(L,bytes(0x20000))
    connected=set(range(4))
    dead=set()
    edges=set()
    held=set()
    paused=blocked=failed=False
    events=[]
    names=tags.copy()
    put(L+0x70,1,1)
    put(L+0xd0,1,1)
    put(L+0xb0,A)
    put(L+0xd8,B)
    put(L+0xa8,H)
    put(H+0x60,H+0x100)
    put(A+0x18,4)
    put(B+0x18,4)
    put(symbols['LevelType'],T)
    put(T+0xa0,S)
    put(S,L)
    put(L+16,1)
    put(symbols['ManagerType'],G)
    put(G+0xa0,P)
    put(P+8,int(second),1)
    put(V+0x200,pos)
    put(V+0x290,leave)
    put(V+0x2b0,join)
    for i in range(4):
        put(players[i],V)
        put(players[i]+0x10,1)
        put(players[i]+0x80,i,4)
        put(pads[i]+0x38,pads[i])
        put(pads[i]+0x30,pads[i])
        activate(i,i==0 or (i==1 and second))
def invoke(name,**values):
    sp=0x32f0008
    put(sp,STOP)
    w('rsp',sp)
    w('rbp',sp+0x8000)
    for k,v in values.items():w(k,v)
    saved={k:r(k) for k in ('rbx','r12','r13','r14','r15','rbp')}
    m.emu_start(symbols[name],STOP,count=8000)
    assert r('rip')==STOP and r('rsp')==sp+8,(name,hex(r('rip')))
    assert all(r(k)==v for k,v in saved.items()),(name,saved)
    return r('rax')
def service(uc,pc,size,label):
    assert r('rsp')%16==8,(hex(pc),label)
    a,b,c=r('rdi'),r('rsi'),r('rdx')
    if label=='OriginalKey':return finish(any((i,b) in edges for i in (0,1)))
    if label=='SetSelection':
        assert a==H
        put(a+0x98,b,4)
        return finish()
    if label=='PrivateMaterial':return finish(a)
    if label=='MaterialFloat':
        events.append(('material',a,r('xmm0') & 0xffffffff))
        return finish()
    if label=='UsualButton':return finish(any((i,b) in edges for i in (0,1)))
    if label=='Released':return finish((pads.index(a),b) in released)
    if label=='NativeNear':
        return finish(b in native_near)
    if label=='CreateDialogue':
        assert c in pads[:2]
        put(B+0x70,c)
        return finish(B)
    if label=='CurrentMap':return finish(D)
    if label=='NewMapInit':return finish(D+0xa00)
    if label=='GetTransform':return finish(a)
    if label=='OwnsController':
        return finish(bindings.get(pads.index(a))==b)
    if label=='RandomInt':
        assert b==0 and 0<=roll<c
        return finish(roll)
    if label=='ActivateHeart':
        assert a==D and get(D+0x68) and not get(H+0x98,1)
        events.append(('spark',get(H+0x88,4)))
        put(H+0x98,1,1)
        events.append(('rescue',get(H+0x88,4)))
        return finish()
    if label=='GhostContact':
        assert a==H and not get(a+0x98,1)
        put(a+0x98,1,1)
        events.append(('rescue',get(a+0x88,4)))
        return finish()
    if label=='GetPosition' and a in points:
        w('xmm0',int.from_bytes(struct.pack('<ff',*points[a]),'little'))
        return finish()
    if label=='GetPosition':
        i=players.index(a)
        w('xmm0',int.from_bytes(struct.pack('<ff',1.0+i,2.0-3*i),'little'))
        return finish()
    if label=='CreateMapPlayer':
        assert get(c+0x10)==0x400000003f800000 and not get(c+0x18,4)
        assert not get(B+0x20+b,1)
        assert not actor(1) or names[1]==tags[0]
        events.append(('map',b))
        return finish(0 if failed else players[b])
    if label=='FindMapControllers':return finish(D+0xb00)
    if label=='MapLeave':
        events.append(('mapleave',players.index(a)))
        return finish()
    if label=='ShopRestore':
        events.append(('restored',a))
        return finish()
    if label=='ShopText':
        events.append(('text',b.to_bytes(8,'little')))
        return finish()
    if label=='TextFromBytes':
        return finish(get(b,8))
    if label=='CurrentSlot':return finish(0)
    if label=='ReadSlot':return finish(D)
    if label in ('SuperUnlocked','IsUnlocked'):
        assert b==0x7ffffffe
        return finish(c in owned)
    if label=='IsPaused':return finish(paused)
    if label=='Interrupting':return finish(blocked)
    if label=='GetPlayerInput':return finish(pads[b])
    if label=='JoystickCount':return finish(int(pads.index(a) in connected))
    if label=='MappedButton':return finish((pads.index(a),b) in held)
    if label=='Pressed':return finish((pads.index(a),b) in edges)
    if label=='IsDead':return finish(players.index(a) in dead)
    if label=='ReadName':
        if a==globals().get('row_root'):return finish(fallback)
        return finish(names[players.index(a)])
    if label=='WriteName':
        names[players.index(a)]=b
        return finish()
    if label=='Position':
        if live_center is not None and a == players[0]:
            w("xmm0", live_center)
            w("xmm1", 0)
            return finish()
        w('xmm0',0x400000003f800000+players.index(a))
        w('xmm1',0)
        return finish()
    if label=='CreatePlayer':
        assert c==get(L+0x6c,4) and not actor(b)
        assert all(not actor(i) or names[i]==tags[0] for i in range(1,4))
        events.append(('create',b))
        return finish(0 if failed else players[b])
    if label=='Join':
        i=players.index(a)
        assert actor(i)==a and names==tags
        events.append(('join',i))
        return finish()
    if label=='hud_for':
        assert a==H and actor(b)
        events.append(('hud',b))
        return finish()
    if label=='Leave':
        assert not actor(b) and players.index(a)==b
        events.append(('leave',b))
        return finish()
    if label=='SetPlayer':
        assert a==0 and c==0
        events.append(('clear',b))
        return finish()
    if label in ('Playing','DefaultJoysticks','EnableJoysticks'):return finish()
    raise AssertionError(label)
symbols.update(Position=pos,Leave=leave,Join=join)
points={}
released=set()
for label in ('CreateDialogue','Released','UsualButton','NativeNear','ActivateHeart','GhostContact','PrivateMaterial','MaterialFloat','SetSelection','OriginalKey','OwnsController','RandomInt','CurrentMap','NewMapInit','GetTransform','GetPosition','CreateMapPlayer','FindMapControllers','MapLeave','ShopRestore','ShopText','CurrentSlot','ReadSlot','TextFromBytes','SuperUnlocked','IsUnlocked','IsPaused','Interrupting','GetPlayerInput','JoystickCount','MappedButton','Pressed','IsDead','ReadName','WriteName','Position','CreatePlayer','Join','hud_for','Leave','SetPlayer','Playing','DefaultJoysticks','EnableJoysticks'):
    pc=symbols[label]
    m.hook_add(UC_HOOK_CODE,service,user_data=label,begin=pc,end=pc)
def tick(*down):
    edges.clear()
    edges.update((i,2) for i in down)
    invoke('level_tick',rdi=L)
def confirmed_leave(i):
    global paused
    held.update([(i,5),(i,6)])
    for _ in range(90):tick()
    held.clear()
    assert actor(i)
    paused=True
    edges.add((0,18 if i==2 else 20))
    assert invoke('pause_shortcuts',rbx=H)
    assert actor(i)
    assert invoke('profile_prompt',rsi=i).to_bytes(8,'little')==b'Remove P'
    edges.clear()
    edges.add((0,13))
    assert invoke('pause_shortcuts',rbx=H)
    assert not actor(i)
    paused=False
    edges.clear()
count=0
for plane,second,order in itertools.product([0,1],[False,True],[(2,3),(3,2)]):
    reset(second)
    put(L+0x6c,plane,4)
    start=mask()
    tick()
    assert mask()==start
    for i in order:
        tick(i)
        start|=1<<i
        assert mask()==start and names==tags
    assert len([1 for k,i in events if k=='hud'])==2
    if not second:
        assert invoke('protected_create',r13=A,rsi=1,rdx=plane)==players[1]
        assert names==tags
        activate(1)
    for _ in range(61):tick()
    confirmed_leave(order[0])
    assert mask()==15^(1<<order[0])
    assert events[-2:]==[('leave',order[0]),('clear',order[0])]
    tick(order[0])
    assert not actor(order[0])
    for _ in range(30):tick()
    tick(order[0])
    assert mask()==15
    confirmed_leave(order[1])
    assert actor(0) and actor(1) and actor(order[0]) and not actor(order[1])
    count+=1
reset()
connected.remove(2)
tick(2,3)
assert mask()==9
connected.add(2)
tick(2)
assert mask()==13
reset(True)
failed=True
tick(3)
assert names==tags and mask()==3
reset()
paused=True
tick(2,3)
paused=False
blocked=True
tick(3)
blocked=False
assert mask()==1
put(L+0xf0,1,1)
tick(3)
put(L+0xf0,0,1)
assert mask()==1
dead.add(0)
tick(3)
assert mask()==1
dead.clear()
tick(2,3)
assert mask()==13
dead.update([0,2])
assert invoke('living_anchor',rdi=A)==players[3]
dead.add(3)
assert invoke('living_anchor',rdi=A)==0
print('PASS',count,'ordered join/leave sequences, both modes, controller gap, blocked input, failed creation, simultaneous joins and survivor selection')

reset()
tick(3)
assert get(P+0x2d,1)==8
reset()
put(P+0x2d,8,1)
connected.remove(3)
tick()
assert mask()==1
connected.add(3)
tick()
assert mask()==9
tick()
assert len(events)==3
for i in (1,2,3):
    reset()
    activate(i)
    stats=players[i]+0x300
    put(players[i]+0x68,stats)
    maximum=3 if i==1 else 4
    put(stats+0x70,maximum,4)
    invoke('note_initial_join',rdi=players[i])
    invoke('set_join_hp',rbx=stats)
    assert get(stats+0x74,4)==maximum
    invoke('set_join_hp',rbx=stats)
    assert get(stats+0x74,4)==1
    invoke('note_initial_join',rdi=players[i])
    invoke('set_join_hp',rbx=stats)
    assert get(stats+0x74,4)==1
reset()
tick(2,3)
for _ in range(60):tick()
confirmed_leave(3)
assert get(P+0x2d,1)==4
for _ in range(40):tick()
assert mask()==5
print('PASS first entry HP, normal revival, repeated entry, connected opt-in, retry and explicit leave')

for modifier,side,removed in itertools.product((5,6,11,12),(18,20),(2,3)):
    reset(True)
    tick(2,3)
    paused=True
    held={(0,modifier)}
    edges={(0,side)}
    assert not invoke('pause_shortcuts',rbx=H) and mask()==15
    held.clear()
    edges={(0,18),(0,20)}
    assert not invoke('pause_shortcuts',rbx=H)
    edges={(0,side)}
    blocked=True
    assert not invoke('pause_shortcuts',rbx=H) and mask()==15
    blocked=False
    assert invoke('pause_shortcuts',rbx=H) and mask()==15
    edges={(0,13)}
    assert invoke('pause_shortcuts',rbx=H) and mask()==15
    edges={(0,14)}
    assert invoke('pause_shortcuts',rbx=H) and mask()==15
    edges.clear()
    paused=False
    confirmed_leave(removed)
    assert events[-1]==('clear',removed)
    assert get(P+0x2d,1)==12^(1<<removed)
    assert get(L+0xcd+3*removed,1)==30
print('PASS paused slot removal, held modifier, conflicting inputs, blocked state and cooldown')

reset()
put(D+0x60,D+0x200)
put(D+0x218,D+0x300)
put(D+0x220,D+0x400)
owned={0x56d49a09,0x570f520f,0x591c13ba}
put(P+0x2d,12,1)
def select(i,action):
    global held,edges
    held={(i,11)}
    edges={(i,action)}
    invoke('gear_keys',rsi=i)
def choice(i,field):
    return invoke('get_choice',rdi=field,rsi=i)
select(2,18)
select(2,20)
select(2,16)
assert [choice(2,i) for i in range(3)]==[1,3,2]
assert [choice(3,i) for i in range(3)]==[0,0,0]
assert invoke('gear_preview',rsi=2).to_bytes(8,'little')==b'P3  PEA '
select(3,18)
select(3,18)
select(3,16)
assert choice(3,0)==3 and choice(3,2)==2
assert get(P+0x2d,1)&12==12 and choice(2,2)==2
gear=D+0x600
put(gear+0x1c,0x5aba36f6,4)
before=bytes(m.mem_read(D,0x500))
assert invoke('apply_equipment',rdi=gear,rsi=2)==gear
assert [get(gear+0x10+4*i,4) for i in range(4)]==[0x56d49a09,0x570f520f,0x591c13ba,0x5aba36f6]
select(2,19)
assert not any(choice(2,i) for i in range(3))
assert choice(3,0)==3 and choice(3,2)==2
owned.clear()
put(gear+0x10,0x123,4)
invoke('apply_equipment',rdi=gear,rsi=3)
assert get(gear+0x10,4)==0x123
assert bytes(m.mem_read(D,0x500))==before
print('PASS independent equipment, input, preview, locked items, supers, reset and unchanged source inventories')

reset()
owned={0x56d49a09}
shop=D+0x700
put(shop+0x108,1,4)
put(shop+0x90,D+0xa00)
put(shop+0x60,D+0xb00)
put(D+0xb18,4,4)
put(P+0x38,P+0x200)
put(P+0x2d,12,1)
put(D+0x60,D+0x200)
put(D+0x218,D+0x300)
put(D+0x220,D+0x400)
before=bytes(m.mem_read(D,0x500))
held={(3,11)}
edges={(3,18)}
invoke('shop_options',rdi=shop)
assert events==[('text',b'P4  PEA ')]
assert choice(3,0)==1 and choice(2,0)==0
held.clear()
invoke('shop_options',rdi=shop)
invoke('shop_options',rdi=shop)
assert events[1:]==[('restored',shop)] and get(P+0x2d,1)==12
put(shop+0x50,1,4)
held={(2,11)}
edges={(2,18)}
invoke('shop_options',rdi=shop)
assert len(events)==2 and choice(2,0)==0
assert bytes(m.mem_read(D,0x500))==before
print('PASS shop preview, restoration and independent selection without inventory writes')

for second in (False,True):
    reset(second)
    put(A+0x18,2)
    put(D+0x90,A)
    put(P+0x30,B)
    put(B+0x22,0x0101,2)
    put(symbols['MapInitType'],T)
    put(symbols['MapSearch'],T)
    put(D+0xb18,4)
    for i in range(4):
        put(D+0xb20+8*i,players[i])
        put(players[i]+0x68,i,4)
        put(players[i]+0x80,0)
    put(players[0]+0x6e,0,2)
    edges={(3,2)}
    initial=bytes(m.mem_read(A,0x40))
    invoke('map_update',rdi=players[0])
    invoke('map_update',rdi=players[0])
    assert events==[('map',3)] and names==tags
    assert get(P+0x2d,1)==8 and get(B+0x22,2)==0x0101
    edges={(2,2)}
    failed=True
    invoke('map_update',rdi=players[0])
    assert names==tags and get(P+0x2d,1)==8
    failed=False
    invoke('map_update',rdi=players[0])
    assert get(P+0x2d,1)==12
    held={(3,6)}
    edges={(3,5)}
    invoke('map_update',rdi=players[0])
    assert ('mapleave',3) not in events
    assert get(P+0x2d,1)==12 and names==tags
    put(players[0]+0x6e,0,2)
    held.clear()
    edges.clear()
    invoke('map_update',rdi=players[0])
    assert events[-2:]==[('map',2),('map',3)]
    assert bytes(m.mem_read(A,0x40))==initial
print('PASS map entry with and without P2, opt-in return, protected inputs, failed creation, intact native slots and animation flags')

cases=0
for active in (4,8,12,6,10,14):
    reset(bool(active&2))
    for i in (2,3):
        activate(i,active&(1<<i))
    assert invoke('party_array')==A
    assert invoke('multi')&255
    for losses in range(16):
        dead={i for i in range(4) if losses&(1<<i)}
        live=[i for i in range(4) if actor(i) and i not in dead]
        wanted=players[live[0]] if live else 0
        assert invoke('living_anchor',rdi=A)==wanted
        for roll in range(max(1,len(live))):
            chosen=invoke('random_survivor',rdi=A)
            assert chosen==(players[live[roll]] if live else 0)
        assert invoke('upper_position',rdi=A)==len(live)
        if live:
            x,y=struct.unpack('<ff',r('xmm0').to_bytes(16,'little')[:8])
            assert abs(x-sum(1+i for i in live)/len(live))<1e-5
            assert y==max(2-3*i for i in live)
        cases+=1
reset()
assert invoke('party_array')==0
assert not invoke('multi')
print('PASS',cases,'survivor and camera combinations, including missing actors, negative height, revive and no survivors')

reset()
bindings={2:0x3220030,3:0x3220040}
assert invoke('second_candidate',rdi=0)==0
assert invoke('second_candidate',rdi=0x3220020)==0x3220020
for value in bindings.values():
    assert invoke('second_candidate',rdi=value)==0
bindings.pop(3)
assert invoke('second_candidate',rdi=0x3220040)==0x3220040
put(P+0x2c,0xffffffff,4)
put(P+0x30,B)
invoke('clear_session')
assert get(P+0x2c,4)==0xff and get(P+0x30)==B
print('PASS controller ownership, unassigned controller, empty candidate and session boundaries')

for i in (2,3):
    reset()
    tick(i)
    paused=True
    for direction,expected in ((19,1),(16,0)):
        edges={(i,direction)}
        assert invoke('pause_shortcuts',rbx=H)
        assert get(H+0x98,4)==expected
    for action in (13,14):
        edges={(i,action)}
        assert invoke('menu_button',rdi=H,rsi=action)
        dead.add(i)
        assert not invoke('menu_button',rdi=H,rsi=action)
        dead.clear()
    held={(i,11)}
    edges={(i,19)}
    invoke('pause_shortcuts',rbx=H)
    assert get(H+0x98,4)==0
print('PASS P3 and P4 pause navigation, accept, cancel and equipment isolation')

for i in range(4):
    reset()
    put(symbols['RecolorReady'],1,1)
    put(symbols['RecolorName'],L)
    put(H+0x70,players[i])
    for field,array in ((0xa8,B),(0x120,D)):
        put(H+field,array)
        put(array+0x18,3)
        put(array+0x20,array+0x200)
        put(array+0x28,0)
        put(array+0x30,array+0x300)
        for layer in (0x200,0x300):put(array+layer+0x10,1)
    put(H+0x510,1)
    invoke('remember_chalice',r14=H,rax=H+0x500)
    assert get(H+0x168)==H+0x500
    expected=[B+0x200,B+0x300,D+0x200,D+0x300,H+0x500] if i>=2 else []
    assert events==[('material',renderer,0x3f800000 if i==3 else 0) for renderer in expected]
print('PASS main, aim and jump palettes, missing layers and native slot isolation')

rescues=0
for survivor in (2,3):
    for target in range(4):
        if target==survivor:continue
        for case in ('contact','edge','far','diagonal','no dash','not parrying','no target','reviving','other alive','paused','blocked','exiting','plane','limit','missing event','dead','ending','invalid','disabled','native first','rescuer lost','listener missing','second frame pause'):
            reset(True)
            tick(2,3)
            dead=set(range(4))-{survivor}
            player=players[survivor]
            put(H+0x88,target,4)
            put(H+0x68,D)
            put(D+0x10,1)
            put(D+0x68,int(case!='listener missing'))
            put(D+0x88,int(case!='disabled'),1)
            put(H+0xb0,1)
            put(H+0xb8,int(case!='missing event'))
            put(H+0xa8,10 if case=='limit' else 1,4)
            put(H+0x98,int(case=='exiting'),1)
            put(L+0x6c,int(case=='plane'),4)
            put(L+0xf0,int(case=='ending'),1)
            put(player+0xc0,B+0x600)
            put(B+0x610,1)
            put(B+0x692,int(case!='not parrying'),1)
            put(B+0x6c0,B+0x800)
            put(B+0x810,int(case!='no dash'),4)
            put(player+0x88,int(case=='reviving'),1)
            if case=='other alive':dead.remove(next(i for i in dead if i!=target))
            if case=='dead':dead.add(survivor)
            if case=='no target':activate(target,False)
            if case=='invalid':put(H+0x88,4,4)
            paused=case=='paused'
            blocked=case=='blocked'
            posxy={'edge':(54,0),'far':(55,0),'diagonal':(42,42)}.get(case,(15,-10))
            points={D:(0,0),player:posxy}
            events.clear()
            eligible=case in ('contact','edge','other alive','native first','rescuer lost','listener missing','second frame pause')
            assert invoke('check_ghost',rbx=H)==int(case=='exiting')
            assert not events
            assert get(H+0x99,1)==(survivor if eligible else 0),(case,survivor,target)
            if case=='native first':put(H+0x98,1,1)
            if case=='rescuer lost':activate(survivor,False)
            if case=='second frame pause':
                paused=True
                assert not invoke('check_ghost',rbx=H)
                assert not events
                paused=False
            for _ in range(2):invoke('check_ghost',rbx=H)
            expected=[]
            if eligible and case not in ('native first','rescuer lost'):
                if case!='listener missing':expected.append(('spark',target))
                expected.append(('rescue',target))
            assert events==expected,(survivor,target,case,events)
            rescues+=1
points.clear()
print('PASS',rescues,'ghost checks, both rescuers, native priority, distance, interruptions and duplicate guards')

def check_map_setup():
    global native_near,points
    reset()
    native_near=set()
    put(A+0x18,2)
    put(D+0x88,1,4)
    put(D+0x90,A)
    put(H+0x70,2,4)
    m.mem_write(H+0x74,struct.pack('<fff',8,-12,32))
    for i,actor_ptr in enumerate(players):
        put(actor_ptr+0x64,0,4)
        put(actor_ptr+0x68,i,4)
        put(actor_ptr+0x6c,0,4)
        put(actor_ptr+0x90,0,8)
    put(players[0]+0x6e,0x0c0c,2)
    points={H:(-128,160),players[2]:(-120,148),players[3]:(-80,148)}

def cache_point(i,allowed=True):
    assert invoke('cache_map_point',rdi=players[i],rsi=int(allowed))==int(allowed)

def door_key(i):
    edges.clear()
    edges.add((i,13))
    return bool(invoke('map_press',rbx=H,rdi=pads[0],rsi=13))

check_map_setup()
initial=bytes(m.mem_read(A,0x40))
held={(2,2)}
cache_point(2)
assert not invoke('map_near',rdi=H,rsi=0) and not door_key(2)
held.clear()
cache_point(2)
cache_point(3)
assert invoke('map_near',rdi=H,rsi=0) and door_key(2) and not door_key(3)
assert not door_key(0)
native_near={0}
assert door_key(0) and not door_key(3)
native_near.clear()
for flag in (0x64,0x6c,0x90):
    put(players[2]+flag,1,1)
    cache_point(2)
    assert not door_key(2)
    put(players[2]+flag,0,1)
cache_point(2,False)
assert not door_key(2)
assert bytes(m.mem_read(A,0x40))==initial and get(D+0x88,4)==1
cases=0
for rule,i,j,local,near in itertools.product(range(4),(2,3),(2,3),(False,True),(False,True)):
    check_map_setup()
    put(H+0x70,rule,4)
    if local:native_near.add(0)
    points[players[i]]=(-120,180 if near else 181)
    points[players[5-i]]=(0,0)
    cache_point(2)
    cache_point(3)
    extra=rule in (0,2) and near
    assert bool(invoke('map_near',rdi=H,rsi=0))==(local or extra)
    assert door_key(j)==(extra and i==j)
    assert door_key(0)==local
    assert not invoke('map_near',rdi=H,rsi=1)
    native_near.add(1)
    assert invoke('map_near',rdi=H,rsi=1)
    put(D+0x88,4,4)
    assert not door_key(j)
    cases+=1
print('PASS',cases,'map activation cases, independent distance and X, join key, prompt, state and native-only rules')

def camera_center(second):
    base = 0x32f0008 + 0x8000
    m.mem_write(base - 0x38, struct.pack('<ff', *points[players[0]]))
    invoke('map_camera_center', rbx=players[0], r12=int(second))
    ready = bool(r('eflags') & 64)
    xy = struct.unpack('<ff', (r('xmm0') & ((1 << 64) - 1)).to_bytes(8, 'little'))
    return ready, xy

camera_cases = 0
for second, extras, axis, sign, blocked_slot in itertools.product(
        (False, True), (0, 4, 8, 12), (0, 1), (-1, 1), (None, 2, 3)):
    check_map_setup()
    activate(1, second)
    put(players[0]+0x6e, extras, 1)
    points[players[0]] = (5.75, -0.375)
    points[players[1]] = (5.5, -0.25)
    for index in (2, 3):
        point = [5.625, -0.5]
        point[axis] = sign * (-8.625 if index == 2 else 11.125)
        points[players[index]] = tuple(point)
        cache_point(index, index != blocked_slot)
    snapshot = bytes(m.mem_read(A, 0x40))
    ready, xy = camera_center(second)
    assert ready == (not second or bool(extras))
    selected = [points[players[0]]]
    if extras:
        if second:
            selected.append(points[players[1]])
        selected.extend(points[players[i]] for i in (2, 3) if extras & (1 << i))
    assert xy == tuple((max(v)+min(v))/2 for v in zip(*selected)), (selected, xy)
    assert bytes(m.mem_read(A, 0x40)) == snapshot
    camera_cases += 1

check_map_setup()
points[players[0]] = (-0.125, 2.5)
points[players[3]] = (1.875, -4.75)
held = {(3, 2)}
cache_point(3)
assert camera_center(False) == (True, (0.875, -1.125))
assert get(players[0]+0x91, 1) == 0
for flag in (0x6e, 0x6f, 0x93):
    put(players[0]+flag, 0, 1)
    assert camera_center(False) == (True, points[players[0]])
    put(players[0]+flag, 8, 1)
put(D+0x88, 2, 4)
assert camera_center(True) == (False, points[players[0]])
put(D+0x88, 1, 4)
held.clear()
for step in range(512):
    points[players[3]] = (-2+step/128, -3.25)
    cache_point(3)
    assert camera_center(False)[1] == ((-2.125+step/128)/2, -0.375)
points[H] = (-8, 12)
m.mem_write(H+0x7c, struct.pack('<f', 0.625))
for x in (0.625, 0.64):
    points[players[3]] = (x, 0)
    cache_point(3)
    assert door_key(3) == (x == 0.625)
print('PASS', camera_cases, 'map camera configurations, 512 smooth steps, held join, inactive slots and fractional prompts')

# Run the late map update with the same renderer ordering as the prefab.
# Include the branch back into the game's motor for the ladder case.
def check_map_sprites():
    base = 0x31e0000
    motor, animation, rows, original = (base+i*0x400 for i in range(4))
    renderers = [base+0x1000+i*0x40 for i in range(32)]
    sprites = [base+0x2000+i*0x40 for i in range(32)]
    texture = base+0x3000
    calls = []
    exposed = {}
    def render_service(cpu, pc, size, label):
        assert r('rsp') % 16 == 8
        a, b = r('rdi'), r('rsi')
        if label == 'MapLateContinue':
            assert a == motor and r('rax') == get(motor+0x60)
            assert bool(r('eflags') & 64) == (not r('rax'))
            return finish()
        calls.append((label, a, b))
        if label == 'GameTime':
            w('xmm0', int.from_bytes(struct.pack('<f', now), 'little'))
            return finish()
        if label == 'ReadSprite':
            return finish(sprites[renderers.index(a)])
        if label == 'SpriteTexture':
            return finish(texture if loaded or sprites.index(a) >= 30 else 0)
        if label == 'SetVisible':
            exposed[a] = b
        elif label in ('ReadLayer', 'ReadOrder'):
            assert a == original
            return finish(0x123456 if label == 'ReadLayer' else 73)
        return finish()

    services = ['MapLateContinue', 'GameTime', 'ReadSprite', 'WriteSprite', 'SpriteTexture',
                'SetMirror', 'ReadLayer', 'WriteLayer', 'ReadOrder', 'WriteOrder', 'SetVisible']
    hooks = [m.hook_add(UC_HOOK_CODE, render_service, user_data=label,
                        begin=symbols[label], end=symbols[label]) for label in services]
    check_map_setup()
    put(texture+16, 1)
    put(original+16, 1)
    put(animation+0xa0, rows)
    put(animation+0xc0, original)
    put(rows+0x18, 32)
    for index, item in enumerate(renderers):
        put(rows+32+8*index, item)
        put(item+16, 1)
    invoke('map_late_update', rdi=motor)
    for i in (0, 1):
        put(motor+0x60, players[i])
        put(players[i]+0x80, animation)
        invoke('map_late_update', rdi=motor)
    assert not calls
    n = 0
    for i, movement, direction, loaded in itertools.product((2, 3), (0, 1), (-1, 0, 1), (False, True)):
        put(motor+0x60, players[i])
        put(players[i]+0x80, animation)
        put(players[i]+0x64, 3 if direction == 0 else 0, 4)
        put(animation+0xbc, movement, 4)
        put(animation+0xd0, direction & 0xffffffff, 4)
        for frame in range(16 if movement else 10):
            now = (frame+0.25)/(24 if movement else 12)
            calls.clear()
            exposed.clear()
            invoke('map_late_update', rdi=motor)
            target = renderers[i if loaded else i+28]
            assert exposed == {original: 0, renderers[i]: int(loaded), renderers[i+28]: int(not loaded)}
            assert ('WriteLayer', target, 0x123456) in calls and ('WriteOrder', target, 73) in calls
            flips = [c for c in calls if c[0] == 'SetMirror']
            assert flips == ([('SetMirror', target, int(direction < 0))] if direction else [])
            image = sprites[frame + (14 if movement else 4)]
            writes = [c for c in calls if c[0] == 'WriteSprite']
            assert writes == ([('WriteSprite', target, image)] if loaded else [])
            n += 1
    for address, bad in ((animation+0xc0, 0), (animation+0xa0, 0), (rows+0x18, 2),
                         (renderers[3]+16, 0), (texture+16, 0)):
        old = get(address)
        put(address, bad)
        exposed.clear()
        invoke('map_late_update', rdi=motor)
        assert not exposed
        put(address, old)
    for hook in hooks:
        m.hook_del(hook)
    print('PASS', n, 'map sprite cases, original slots, mirror, layering, fallback, ladder and incomplete objects')

check_map_sprites()

# Revive P1 first, middle and last, with all three possible teammates.
sequences=0
for rescuer in (2,3):
    for order in itertools.permutations(sorted(set(range(4))-{rescuer})):
        reset(True)
        tick(2,3)
        dead=set(order)
        points={D:(1,0)}
        put(D+0x10,1)
        put(D+0x68,1)
        put(D+0x88,1,1)
        for i in (2,3):
            motor=B+0x400+(i-2)*0x300
            put(players[i]+0x88,0,1)
            put(players[i]+0xc0,motor)
            put(motor+0x10,1)
            put(motor+0x92,1,1)
            put(motor+0xc0,motor+0x180)
            put(motor+0x190,1,4)
            points[players[i]]=(0 if i==rescuer else 500,0)
        for target in order:
            put(H+0x88,target,4)
            put(H+0x68,D)
            put(H+0xb0,1)
            put(H+0xb8,1)
            put(H+0x98,0,2)
            events.clear()
            assert not invoke('check_ghost',rbx=H) and get(H+0x99,1)==rescuer
            assert invoke('check_ghost',rbx=H)
            assert events==[('spark',target),('rescue',target)]
            dead.remove(target)
        assert not dead
        sequences+=1
points.clear()
print('PASS',sequences,'rescue orders including P1 first, middle and last')

cases=0
for i,button,method in itertools.product((2,3),(13,14,16,18,19,20),('dialogue_press','popup_press')):
    check_map_setup()
    put(D+0x10,1)
    put(D+0x88,4,4)
    put(players[0]+0x92,1<<i,1)
    released=set()
    edges={(i,button)}
    assert invoke(method,rdi=pads[0],rsi=button)
    assert not invoke(method,rdi=pads[0],rsi=8)
    edges.clear()
    assert not invoke(method,rdi=pads[0],rsi=button)
    released={(i,13)}
    assert invoke('dialogue_release',rdi=pads[0],rsi=13)
    released.clear()
    edges={(i,button)}
    blocked=True
    assert not invoke(method,rdi=pads[0],rsi=button)
    blocked=False
    for field in (0x6e,0x6f,0x92):
        original=get(players[0]+field,1)
        put(players[0]+field,0,1)
        assert not invoke(method,rdi=pads[0],rsi=button)
        put(players[0]+field,original,1)
    put(D+0x10,0)
    assert not invoke(method,rdi=pads[0],rsi=button)
    edges={(0,button)}
    assert invoke(method,rdi=pads[0],rsi=button)
    cases+=1
print('PASS',cases,'map modal inputs, blocked controls, button release, choices and native priority')

for i in (2,3):
    check_map_setup()
    points[players[i]]=(-120,148)
    points[players[5-i]]=(0,0)
    put(symbols['MapSearch'],T)
    put(D+0xb18,4)
    for j in range(4):
        put(D+0xb20+8*j,players[j])
        put(players[j]+0x70,pads[j])
        put(pads[j]+0x10,1)
        put(pads[j]+0x58,j,4)
    cache_point(i)
    initial=bytes(m.mem_read(A,0x40))
    assert invoke('spawn_prompt',rbx=H,r14=pads[0])==B and get(B+0x70)==pads[i]
    assert invoke('spawn_prompt',rbx=H,r14=pads[1])==B and get(B+0x70)==pads[1]
    native_near={0}
    assert invoke('spawn_prompt',rbx=H,r14=pads[0])==B and get(B+0x70)==pads[0]
    native_near.clear()
    put(symbols['MapSearch'],0)
    assert invoke('spawn_prompt',rbx=H,r14=pads[0])==B and get(B+0x70)==pads[0]
    assert bytes(m.mem_read(A,0x40))==initial
print('PASS prompt position for P3 and P4, native ownership, overlap and missing scene lookup')

# The four inline directional loops branch to different native code.
# Verify the exact continuation after a missed poll and a handled poll.
def menu_exit(uc,pc,size,label):
    events.append(label)
    w('rip',STOP)
for branch in ('Up','Down','Left','Right'):
    for step in ('Loop','Apply','Continue'):
        label='Option'+branch+step
        pc=symbols[label]
        m.hook_add(UC_HOOK_CODE,menu_exit,user_data=label,begin=pc,end=pc)

def option_loop(branch,index,expected):
    events.clear()
    put(B+0x18,2,4)
    sp=0x32f0000
    w('rsp',sp)
    w('r12',B)
    w('r13',index)
    m.emu_start(symbols['options_'+branch.lower()+'_tail'],STOP,count=3000)
    assert r('rsp')==sp and r('r13')==index+1
    assert events==['Option'+branch+expected],(branch,events,expected)

cases=0
for i,scene in itertools.product((2,3),('level','map')):
    if scene=='level':
        reset()
        tick(i)
        paused=True
    else:
        check_map_setup()
        put(D+0x10,1)
        put(D+0x88,4,4)
        put(players[0]+0x92,1<<i,1)
    for button in (8,13,14):
        edges={(i,button)}
        assert invoke('options_press',rdi=H,rsi=button)
        blocked=True
        assert not invoke('options_press',rdi=H,rsi=button)
        blocked=False
        edges={(0,button)}
        assert invoke('options_press',rdi=H,rsi=button)
        cases+=1
    for branch,button in (('Up',16),('Down',19),('Right',20),('Left',18)):
        edges={(i,button)}
        option_loop(branch,0,'Loop')
        option_loop(branch,1,'Apply')
        edges={(5-i,button)}
        option_loop(branch,1,'Continue')
        edges=set()
        option_loop(branch,1,'Continue')
        edges={(i,button)}
        if scene=='level':dead.add(i)
        else:put(players[0]+0x6e,0,1)
        option_loop(branch,1,'Continue')
        if scene=='level':dead.clear()
        else:put(players[0]+0x6e,12,1)
        cases+=1
print('PASS',cases,'options, all four native direction branches, accept, cancel, interruptions and inactive players')

for branch, step in itertools.product(('Up','Down'), ('Loop','Apply','Continue')):
    label='World'+branch+step
    pc=symbols[label]
    m.hook_add(UC_HOOK_CODE,menu_exit,user_data=label,begin=pc,end=pc)

def world_loop(branch,index,expected):
    events.clear()
    put(B+0x18,2,4)
    sp=0x32f0000
    w('rsp',sp)
    w('r12',B)
    w('r13',index)
    m.emu_start(symbols['world_'+branch.lower()+'_tail'],STOP,count=3000)
    assert r('rsp')==sp and r('r13')==index+1
    assert events==['World'+branch+expected],(branch,events,expected)

for i in (2,3):
    check_map_setup()
    put(D+0x10,1)
    put(players[0]+0x92,1<<i,1)
    for state in (1,4):
        put(D+0x88,state,4)
        for button in (8,15,13,14):
            key='world_pause_key' if button in (8,15) else 'menu_button'
            for owner in (0,1,i,5-i):
                edges={(owner,button)}
                assert bool(invoke(key,rdi=H,rsi=button))==(owner!=5-i)
            edges={(i,button)}
            blocked=True
            assert not invoke(key,rdi=H,rsi=button)
            blocked=False
            if button in (13,14):
                assert not invoke('world_pause_key',rdi=H,rsi=button)
        for direction,button in (('Up',16),('Down',19)):
            edges={(i,button)}
            world_loop(direction,0,'Loop')
            world_loop(direction,1,'Apply')
            blocked=True
            world_loop(direction,1,'Continue')
            blocked=False
            edges={(5-i,button)}
            world_loop(direction,1,'Continue')
            edges=set()
            held={(i,button)}
            world_loop(direction,1,'Continue')
    put(D+0x10,0)
    edges={(i,8)}
    assert not invoke('world_pause_key',rdi=H,rsi=8)
print('PASS map pause, resume, selection and confirmation, no held repeats or missing-player input')

# Each native panel observes the same edge. No inventory changes or
# movement for absent controllers, preview buttons, or purchase input.
cases=0
for mask_value, key_owner, panel in itertools.product((0,4,8,12),range(4),(0,1)):
    reset(bool(panel))
    shop=D+0x700
    put(shop+0x108,1,4)
    put(shop+0x50,panel,4)
    put(P+0x2d,mask_value | 0xf1,1)
    before=bytes(m.mem_read(D,0x1000))
    def shop_read(action=14):
        return bool(invoke('shop_back',rdi=pads[panel],rsi=action,r15=shop))
    edges={(key_owner,14)}
    expected=panel==key_owner or bool(mask_value & (1<<key_owner))
    assert shop_read()==expected
    connected.discard(key_owner)
    assert shop_read()==(panel==key_owner)
    connected.add(key_owner)
    blocked=True
    assert shop_read()==(panel==key_owner)
    blocked=False
    put(shop+0x108,2,4)
    assert shop_read()==(panel==key_owner)
    put(shop+0x108,1,4)
    put(shop+0x138,1,1)
    assert shop_read()==(panel==key_owner)
    put(shop+0x138,0,1)
    edges={(key_owner,13)}
    assert not shop_read()
    assert shop_read(13)==(panel==key_owner)
    held={(key_owner,14)}
    edges=set()
    assert not shop_read()
    assert bytes(m.mem_read(D,0x1000))==before
    assert get(P+0x2d,1)==mask_value | 0xf1
    cases+=1
print('PASS',cases,'shop exit cases across two panels, including disconnection and purchase isolation')

# Exercise both map rows through the actual display update, including
# joystick lookup, a reassigned pad, an unavailable name and menu re-entry.
display=0x3170000
row_root=display+0x100
image=display+0x200
caption=display+0x300
picture=display+0x400
fallback=display+0x500
font_table=display+0x1000
list_table=display+0x2000
interface=display+0x3000
profile_calls={'ReadCaption':0x3200040,'WriteCaption':0x3200050,'FirstJoystick':0x3200060}
def display_service(uc,pc,size,label):
    assert reg_aligned(),label
    a,b,c=r('rdi'),r('rsi'),r('rdx')
    if label=='PlayerJoysticks':return finish(a+0x300)
    if label=='FirstJoystick':return finish(a+0x100)
    if label=='JoystickSystemId':
        index=pads.index(a-0x400)
        w('rdx',1)
        return finish(system_ids[index])
    if label=='PadDetails':
        assert c in system_ids
        put(a+0x10,tags[c] if have_name else 0)
        return finish(a)
    if label=='SelfActive':return finish(row_root in visible)
    if label=='ComponentObject':
        assert a==image
        return finish(picture)
    if label=='SetObjectActive':
        assert a in (picture,row_root)
        if b:visible.add(a)
        else:visible.discard(a)
        events.append(('active',a,b))
        return finish()
    if label=='ReadCaption':
        assert a==caption
        return finish(get(caption+0x30))
    if label=='EqualNames':return finish(b==c)
    if label=='WriteCaption':
        assert a==caption
        put(caption+0x30,b)
        events.append(('name',b))
        return finish()
    raise AssertionError(label)

def reg_aligned():
    return r('rsp')%16==8

for label in ('PlayerJoysticks','JoystickSystemId','PadDetails','SelfActive','ComponentObject',
              'SetObjectActive','EqualNames',*profile_calls):
    address=profile_calls.get(label,symbols.get(label))
    m.hook_add(UC_HOOK_CODE,display_service,user_data=label,begin=address,end=address)

def setup_display(slot):
    global visible,system_ids,have_name
    visible=set()
    system_ids=[0,1,3,2]
    have_name=True
    m.mem_write(display,bytes(0x4000))
    put(display+0x50,image)
    put(display+0x58,caption)
    put(display+0x60,slot,4)
    put(display+0x68,row_root)
    for obj in (image,caption,row_root):put(obj+0x10,1)
    put(caption,font_table)
    put(font_table+0x590,profile_calls['ReadCaption'])
    put(font_table+0x5a0,profile_calls['WriteCaption'])
    put(symbols['JoystickListType'],interface)
    put(list_table+0x102,1,2)
    put(list_table+0x98,interface+0x100)
    put(interface+0x100,interface)
    put(list_table+0x140,profile_calls['FirstJoystick'])
    for pad,tag in zip(pads,tags):
        put(pad+0x10,1)
        put(pad+0x300,list_table)
        put(pad+0x4e8,1)
        put(tag+0x10,6,4)

def refresh_display():
    invoke('profile_update',rdi=display)
    return get(caption+0x30) if row_root in visible else 0

profile_cases=0
for i,joined,second in itertools.product((2,3),(0,4,8,12),(False,True)):
    check_map_setup()
    setup_display(i)
    activate(1,second)
    put(D+0x10,1)
    put(D+0x88,4,4)
    put(players[0]+0x6e,joined,1)
    put(players[0]+0x92,joined,1)
    put(S,0)
    held={(i,11)}
    expect=tags[system_ids[i]] if joined & (1<<i) else 0
    assert refresh_display()==expect
    assert (picture in visible)==bool(expect)
    events.clear()
    assert refresh_display()==expect and not events
    system_ids=[0,1,2,3]
    assert refresh_display()==(tags[i] if expect else 0)
    have_name=False
    assert refresh_display()==(fallback if expect else 0)
    put(players[0]+0x6f,0,1)
    assert not refresh_display()
    put(players[0]+0x6f,12,1)
    assert refresh_display()==(fallback if expect else 0)
    put(D+0x10,0)
    assert not refresh_display()
    profile_cases+=1
for i in (2,3):
    reset()
    setup_display(i)
    activate(i)
    dead.add(i)
    assert refresh_display()==tags[system_ids[i]]
    activate(i,False)
    assert not refresh_display()
    profile_cases+=1
print('PASS',profile_cases,'pause profile cases including independent joins, controller order, fallback and dead actors')

# Check both position consumers on the real entry path. The actor and the
# join animation must agree even when P2 is missing or the level restarts.
def packed_point(x, y):
    return int.from_bytes(struct.pack("<ff", x, y), "little")


def record_position(uc, pc, size, operation):
    index = r("rsi") if operation == "create" else players.index(r("rdi"))
    position_calls.append((operation, index, r("xmm0") & ((1 << 64) - 1)))


position_calls = []
for operation, symbol in (("create", "CreatePlayer"), ("join", "Join")):
    pc = symbols[symbol]
    m.hook_add(UC_HOOK_CODE, record_position, user_data=operation, begin=pc, end=pc)


def allocate_slots(level_type, mode, multiplayer=True):
    """Run the count selector and the two patched allocation arguments."""
    put(L + 0x68, level_type, 4)
    put(L + 0x6c, mode, 4)
    put(L + 0x70, int(multiplayer), 1)
    marker = 0x77777777777777
    put(L + 0xd1, marker, 7)
    w("r15", L)
    w("r12", 0)
    w("rsp", 0x32f0000)
    m.emu_start(0x22ec79, 0x22ec80, count=60)
    assert r("rip") == 0x22ec80 and r("rsp") == 0x32f0000
    capacity = r("r12")
    assert capacity in (2, 4)
    assert get(L + 0xd1, 7) == (0 if capacity == 4 else marker)
    assert get(L + 0xd0, 1) == 1 and get(L + 0xd8) == B
    for pc, array in ((0x22ec88, A), (0x22ecab, B)):
        w("rsi", 0)
        m.emu_start(pc, pc + 3, count=1)
        assert r("rip") == pc + 3 and r("rsi") == capacity
        put(array + 0x18, capacity, 4)
    return capacity


for kind, mode, allowed in itertools.product((1, 0, 2, 3, 0xffffffff), (0, 1, 2, 0xffffffff), (True, False)):
    reset()
    expected_capacity = 4 if kind <= 2 and mode <= 1 and allowed else 2
    actual_capacity = allocate_slots(kind, mode, allowed)
    assert actual_capacity == expected_capacity, ("Slot count", kind, mode, allowed, actual_capacity)
print("PASS 40 slot counts including non-battle rooms, disabled co-op and invalid modes")


def check_positions(first, second, members, expected, *, plane=True, delayed=False, late=False, level_type=0):
    reset(second)
    position_calls.clear()
    assert allocate_slots(level_type, int(plane)) == 4
    put(L + 0xf8, packed_point(*first[0]))
    put(L + 0x104, packed_point(*first[1]))
    put(P + 0x2d, 0 if late else members, 1)
    if delayed:
        put(L + 0xd0, 0, 1)
        tick()
        put(L + 0xd0, 1, 1)
        put(H + 0x60, 0)
        tick()
        put(H + 0x60, H + 0x100)
        assert not position_calls
    if late:
        tick()
        assert not position_calls
        tick(*(i for i in (2, 3) if members & (1 << i)))
    else:
        tick()
    for _ in range(3):
        tick()
    wanted = [(kind, i, packed_point(*expected[i])) for i in (2, 3)
              if members & (1 << i) for kind in ("create", "join")]
    assert position_calls == wanted, (position_calls, wanted)
    assert mask() == 1 + 2 * int(second) + members and names == tags
    assert get(L + 0xf8) == packed_point(*first[0])
    assert get(L + 0x104) == packed_point(*first[1])
    assert get(L + 0xd7, 1) & 1


formation_cases = 0
anchor = {2: (1, 2), 3: (1, 2)}
for pair in (((-550, 74.3), (-450, -79.8)), ((180, -30), (60, 140))):
    corners = {2: (pair[1][0], pair[0][1]), 3: (pair[0][0], pair[1][1])}
    assert len(set(pair) | set(corners.values())) == 4
    for second, members in itertools.product((False, True), (4, 8, 12)):
        check_positions(pair, second, members, corners)
        check_positions(pair, second, members, corners, delayed=True)
        check_positions(pair, second, members, anchor, plane=False)
        check_positions(pair, second, members, anchor, late=True)
        formation_cases += 4
for pair in (((0, 0), (0, 0)), ((1, 0), (1, 7)), ((0, 4), (3, 4)),
             ((float("nan"), 0), (1, 4))):
    check_positions(pair, True, 12, anchor)
    formation_cases += 1
print("PASS", formation_cases, "entry positions including both callbacks, missing P2, delayed HUD, late joins and ground controls")


def enter_ground(points, members, swapped, level_type=0, late=0, motion=(0, 0)):
    """Drive the two P1 call sites, the real P2 branch, and both extra slots."""
    global live_center
    second = bool(members & 2)
    reset(second)
    activate(0, False)
    activate(1, False)
    position_calls.clear()
    assert allocate_slots(level_type, 0) == 4
    put(P + 0x2c, swapped, 1)
    put(P + 0x2d, 0xf1 | (members & 12), 1)
    data = D + 0x500
    put(L + 0x80, data)
    for i, xy in enumerate(points):
        put(data + 16 + 8*i, packed_point(*xy))
    original = bytes(m.mem_read(data, 40))
    sp = 0x32f0000
    start = 0x22f014 if second else 0x22ef57
    for key, value in dict(rsp=sp, r15=L, rbx=A, rdi=0, rsi=0, rdx=0, rcx=0,
                           xmm0=packed_point(*points[0 if second else 2])).items():
        w(key, value)
    m.emu_start(start, start + 5, count=400)
    assert r("rip") == start + 5 and r("rax") == players[0] and r("rsp") == sp
    assert r("rcx") == 0 and r("rdi") == 0
    activate(0)
    if second:
        m.emu_start(0x22f11b, symbols["spawn_end"], count=400)
        assert r("rip") == symbols["spawn_end"] and r("rsp") == sp
        assert actor(1) == players[1] and get(L + 0xd7, 1) == 2
    put(H + 0x60, 0)
    tick()
    assert not get(L + 0xd7, 1) & 1
    put(H + 0x60, H + 0x100)
    x, y = struct.unpack("<ff", position_calls[0][2].to_bytes(8, "little"))
    live_center = packed_point(x + motion[0], y + motion[1])
    tick()
    live_center = None
    assert get(L + 0xd7, 1) & 1
    if late:
        tick(*(i for i in (2, 3) if late & (1 << i)))
    tick()
    assert mask() == members | late and names == tags
    assert bytes(m.mem_read(data, 40)) == original
    assert get(P + 0x2c, 1) == swapped
    assert get(P + 0x2d, 1) == 0xf1 | ((members | late) & 12)
    created = {i: xy for op, i, xy in position_calls if op == "create"}
    joined = {i: xy for op, i, xy in position_calls if op == "join"}
    assert joined == {i: xy for i, xy in created.items() if i >= 2}
    assert len(position_calls) == len(created) + len(joined)
    return {i: struct.unpack("<ff", xy.to_bytes(8, "little")) for i, xy in created.items()}


def check_ground(points, members, swapped, level_type=0):
    actual = enter_ground(points, members, swapped, level_type)
    slots = sorted(actual, reverse=True)
    front, rear, solo = points
    step = front[0] - rear[0]
    size = len(slots)
    if size == 1:
        assert actual == {0: solo}
    elif size == 2:
        assert [actual[i] for i in slots] == [rear, front]
    else:
        expected = [rear[0] + rank * step for rank in range(size)]
        heights = [rear[1] if rank % 2 == 0 else front[1] for rank in range(size)]
        if level_type == 1 and round(rear[0], 1) == -255.4 and size == 4:
            expected = [-129.1, -255.4, -381.7, -508.0]
        elif rear == (-450, -250) and size == 4:
            expected = [-570, -450, -330, -210]
        elif rear == (-490, -100) and size == 4:
            expected = [-608, -488, -368, -248]
        elif rear == (-575, 45):
            expected = [-235, -575, -405] if size == 3 else [-405, -235, -575, -405]
            heights = [45, 45, -70] if size == 3 else [160, 45, 45, -70]
        elif rear == (-495, -150):
            expected = [-230, -230, 35] if size == 3 else [-230, 35, -175, 90]
            heights = [-238, 30, 170] if size == 3 else [-238, 170, 33, -183]
        elif round(rear[0], 1) == -604.3:
            expected = ([-723.95, -484.65, -245.35] if size == 3 else
                        [-532.51, -293.21, -484.65, -245.35])
        row = [actual[i] for i in slots]
        assert all(abs(x - want) < 0.001 and y == height
                   for (x, y), want, height in zip(row, expected, heights)), (points, row, expected)
        assert abs(row[-1][0] - row[-2][0] - step) < 0.001
        if rear in ((-575, 45), (-495, -150)):
            if rear == (-575, 45):
                assert row[-1] == front and row[-2] == rear
                assert max(x for x, y in row) <= -235
                if size == 4:
                    assert row[0] == (front[0], front[1] + 230)
            else:
                assert max(x for x, y in row) <= 90
                assert row[0][1] < -200
            assert all(abs(x1-x2) >= 150 or abs(y1-y2) >= 150
                       for (x1, y1), (x2, y2) in itertools.combinations(row, 2))
        else:
            assert len(set(x for x, y in row)) == size
    return actual


ground_cases = 0
for front, rear in (((-460, -93), (-580, -93)), ((-370, -240), (-535, -240)),
                    ((-330, -250), (-450, -250)), ((-370, -100), (-490, -100)),
                    ((-405, -70), (-575, 45)), ((-230, 30), (-495, -150)),
                    ((-365, -171.6), (-604.3, -171.6)), ((-473, 0), (-680, 0)),
                    ((27.5, 20), (-123.25, 20)), ((-220, 10), (-70, 10))):
    ground_points = [struct.unpack("<ff", struct.pack("<ff", *xy)) for xy in (front, rear, (-410, 10))]
    for members, swapped, kind in itertools.product(range(1, 16, 2), (0, 1), (0, 2)):
        check_ground(ground_points, members, swapped, kind)
        ground_cases += 1
for members, late in ((1, 12), (3, 12), (5, 8), (9, 4), (7, 8), (11, 4)):
    ground_points = ((-460, -93), (-580, -93), (-510, -93))
    result = enter_ground(ground_points, members, 1, 2, late)
    for i in (2, 3):
        if late & (1 << i):
            assert result[i] == (1, 2)
    assert {i: xy for i, xy in result.items() if members & (1 << i)} == check_ground(ground_points, members, 1, 2)
    ground_cases += 1
print("PASS", ground_cases, "ground starts including both P1 choices, sparse rosters, ledges and late joins")

# Exercise the initial native call with invalid or inapplicable scene data.
for field, value, size in (
    (L + 0x6c, 1, 4), (L + 0x68, 3, 4), (L + 0x70, 0, 1),
    (L + 0xd7, 1, 1), (L + 0xb0, 0, 8), (A + 0x18, 2, 4),
    (L + 0x80, 0, 8), (G + 0xa0, 0, 8), (P + 0x2d, 0xf1, 1),
    (D + 16, packed_point(-580, 0), 8), (D + 16, packed_point(float("inf"), 0), 8),
    (D + 24, packed_point(-580, float("nan")), 8),
):
    reset(True)
    activate(0, False)
    activate(1, False)
    put(L + 0x80, D)
    put(P + 0x2d, 12, 1)
    put(D + 16, packed_point(-460, -93))
    put(D + 24, packed_point(-580, -93))
    put(field, value, size)
    position_calls.clear()
    native = packed_point(123, -45)
    invoke("initial_player", r15=L, rdi=0, rsi=0, rdx=get(L + 0x6c, 4), rcx=0,
           xmm0=native, xmm1=77)
    assert position_calls == [("create", 0, native)]
    assert r("xmm1") == 77 and r("rcx") == 0
print("PASS 12 native start fallbacks including flight, disabled co-op and invalid points")

# The plane moves between CreatePlayers and the first playable update.
# Keep the initial P1/P2 coordinates in the creation log, then report the
# live P1 center when the extra actors ask for a join anchor.
deck_points = [struct.unpack("<ff", struct.pack("<ff", x, -171.6))
               for x in (-365, -604.3, -604.3)]
deck_cases = 0
landing_cases = 0
for movement in ((565, -118), (477, -95), (80, 14), (-6, 10), (0, -100), (870, -102)):
    dx, dy = movement
    for members, swapped in itertools.product((5, 9, 7, 11, 13, 15), (0, 1)):
        initial = check_ground(deck_points, members, swapped)
        after = enter_ground(deck_points, members, swapped, motion=movement)
        for index, (x, y) in initial.items():
            actual = after[index]
            target = (x + dx, y + dy) if index >= 2 else (x, y)
            assert abs(actual[0] - target[0]) < 0.001 and abs(actual[1] - target[1]) < 0.001, (
                "Moving deck", movement, members, index, actual, target)
        positions = [x + (dx if i < 2 else 0) for i, (x, _) in after.items()]
        assert all(-764 + dx + 30 < x < -190 + dx - 30 for x in positions)
        if members == 15:
            # The native pair travels with the wing while the two join
            # effects finish. Test the observed drift and nearby values.
            assert min(b - a for a, b in itertools.pairwise(sorted(positions))) > 47
            for drift in (52, 62, 72, 82, 92):
                landing = [after[i][0] + (dx if i < 2 else -drift)
                           for i in (3, 1, 2, 0)]
                gaps = [b - a for a, b in itertools.pairwise(landing)]
                assert min(gaps) > 98 and max(gaps) < 141, (drift, landing, gaps)
                assert -764 + dx + 50 < landing[0] < landing[-1] < -190 + dx - 50
                if drift == 72:
                    assert max(gaps) - min(gaps) < 1
                landing_cases += 1
        else:
            assert min(b - a for a, b in itertools.pairwise(sorted(positions))) > 119
        deck_cases += 1
for members, late in ((1, 12), (3, 12), (5, 8), (9, 4), (7, 8), (11, 4)):
    live = enter_ground(deck_points, members, 0, late=late, motion=(565, -118))
    for i in (2, 3):
        if late & (1 << i):
            assert live[i] == (1, 2)
    deck_cases += 1
print("PASS", deck_cases, "moving deck cases with translated XY, missing P2 and late arrivals")
assert landing_cases == 60
print("PASS", landing_cases, "four-player landings with estimated wing travel during the join effect")

# Match the six non-battle ground rooms in EU 01.04. The flight lesson
# uses the same two plane vectors as the other flight scenes.
ROOM_STARTS = {
    8: ((-350, -270), (-470, -270), (-410, -270)),
    40: ((-400, -239), (-520, -239), (-460, -239)),
    47: ((-380, -253), (-500, -253), (-440, -253)),
    63: ((-381.7, 0), (-255.4, 0), (-316.37, 0)),
    67: ((-460, -201), (-580, -201), (-520, -201)),
    76: ((-180, -175), (-330, -175), (-250, -175)),
}


def check_room_entry(index, starts):
    room_points = [struct.unpack("<ff", struct.pack("<ff", *p)) for p in starts]
    for members, swapped in itertools.product(range(1, 16, 2), (0, 1)):
        row = check_ground(room_points, members, swapped, 1)
        assert set(row) == {i for i in range(4) if members & (1 << i)}
        xs = sorted(x for x, y in row.values())
        assert all(b - a > 115 for a, b in itertools.pairwise(xs))
        assert xs[0] >= -580 and xs[-1] <= 120, (index, xs)
        if index == 63:
            assert min(xs) > -550 and max(xs) < -100
    for members, late in ((1, 12), (3, 12), (5, 8), (9, 4), (7, 8), (11, 4)):
        row = enter_ground(room_points, members, 0, 1, late)
        assert all(row[i] == (1, 2) for i in (2, 3) if late & (1 << i))
        assert {i: p for i, p in row.items() if members & (1 << i)} == check_ground(room_points, members, 0, 1)


for room_index, room_starts in ROOM_STARTS.items():
    check_room_entry(room_index, room_starts)
print("PASS 96 initial formations and 36 late joins across six non-battle ground rooms")

lesson_pair = ((-550, 74.3), (-450, -79.8))
lesson_corners = {2: (-450, 74.3), 3: (-550, -79.8)}
for second, members in itertools.product((False, True), (4, 8, 12)):
    check_positions(lesson_pair, second, members, lesson_corners, level_type=1)
    check_positions(lesson_pair, second, members, lesson_corners, level_type=1, delayed=True)
    check_positions(lesson_pair, second, members, anchor, level_type=1, late=True)
print("PASS 18 flight tutorial entries including delayed starts and mid-lesson joins")
