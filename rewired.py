"""Offline Rewired edit for the European PS4 01.04 build. Python 3.10+."""
import hashlib
import struct
from dataclasses import dataclass
from pathlib import Path

ORIGINAL = "436868965eb8872249f15bac711ce687537dcafbb7764ba196ba8b56a8d7612f"
METADATA = "504a1a7cde89bb8488bc74fe2e4d846b660c8826cefebaf5de4bc6c6be81d82d"
MODULE = "2eb1266d3b3125fc8664548c578894d13db75cbcede2446fc2e1f72c97f7c307"
P2_WORDS = (1,2,1,1,0,1,2,0,0,0,0,0,0,1,0)
P2_POS = 0x284
ACTIONS = 0x2e4
COUNTER_BACK = 0x44
COUNT_POS = 0x1c8
P1_POS = 0x20c
NATIVE = ("PlayerOne", "PlayerTwo", "Any", "None")


def need(condition, detail):
    if not condition:
        raise ValueError(detail)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def u32(data, pos):
    return struct.unpack_from("<I", data, pos)[0]


def put(data, pos, value):
    struct.pack_into("<I", data, pos, value)


def string(text):
    encoded = text.encode("utf8")
    return struct.pack("<I", len(encoded)) + encoded + bytes(-len(encoded) % 4)


def identity(index, name, label):
    return struct.pack("<I",index) + string(name) + string(label)


P3 = identity(3, "PlayerThree", "Player Three") + struct.pack("<15I", *P2_WORDS[:-2], 0, 1)


@dataclass(frozen=True)
class Entry:
    row: int
    path: int
    start: int
    length: int
    kind: int

    def data(self, blob):
        return blob[self.start:self.start+self.length]


def index(data):
    """Unity SerializedFile v17 on PS4, little endian objects, no type tree."""
    need(len(data) >= 64, "Truncated header")
    ms, size, version, base = struct.unpack_from(">4I",data)
    need(size == len(data) and version == 17 and data[16] == 0, "Not a PS4 v17 file")
    need(ms+16 <= base <= size and data[20:32] == b"2017.4.40f1\0", "Unexpected Unity version")
    need(u32(data,32) == 31 and data[36] == 0, "Unexpected target or embedded type tree")
    count = u32(data,37)
    pos = 41
    kinds = []
    need(count == 129, "Unexpected type count")
    for _ in range(count):
        need(pos+23 <= base, "Type out of bounds")
        kind = u32(data,pos)
        kinds.append(kind)
        pos += 23 + 16*(kind == 114)
    need(pos+4 <= base, "Missing entry count")
    rows = u32(data,pos)
    pos = (pos+7) & ~3
    need(rows == 1744 and pos+20*rows <= ms+16, "Unexpected directory")
    result = {}
    end = base
    for row in range(pos, pos+20*rows, 20):
        path, offset, length, typ = struct.unpack_from("<qIII",data,row)
        start = base + offset
        need(path not in result and typ < count and length > 0, "Invalid directory entry")
        need(start >= end and start%8 == 0 and start+length <= size, "Object overlap or bounds")
        result[path] = Entry(row, path, start, length, kinds[typ])
        end = start+length
    need(end == size and 1533 in result, "Wrong object set")
    return result



def four_players(original):
    need(sha(original)==ORIGINAL, "Wrong input resources")
    table=index(original)
    e=table[1533]
    data=e.data(original)
    need(len(data)==13700 and u32(data,COUNT_POS)==3 and u32(data,len(data)-COUNTER_BACK)==3, "Expected two players")
    need(u32(data,ACTIONS)==24 and u32(data,0x104)==0, "Action table or assignment")
    # The final two settings keep keyboard input off the extra controllers.
    suffix=struct.pack("<15I",*P2_WORDS[:-2],0,0)
    add=identity(3,"PlayerThree","Player Three")+suffix+identity(4,"PlayerFour","Player Four")+suffix
    need(len(add)==192,"Unexpected slot size")
    obj=bytearray(data[:ACTIONS]+add+data[ACTIONS:])
    put(obj,COUNT_POS,5)
    put(obj,len(obj)-COUNTER_BACK,5)
    put(obj,0x104,1)
    out=bytearray(original)
    out[e.start:e.start+e.length]=obj
    struct.pack_into(">I",out,4,len(out))
    put(out,e.row+12,len(obj))
    for t in table.values():
        if t.start>e.start:
            put(out,t.row+8,u32(original,t.row+8)+len(add))
    need(sha(out)=="c7898c7867503862d3df7bef040a7f597c0d62dab75954ee6dc5d328e1bf742b","Controller verification failed")
    return out
