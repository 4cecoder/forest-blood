"""Read-only player data coverage. Store only aggregate counts and error metrics."""
import argparse
import collections
import json
import math
import struct
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("install", type=Path)
parser.add_argument("--compare", type=Path)
args = parser.parse_args()
data = args.install / "TheForest_Data"


def read(command, path):
    return json.loads(subprocess.check_output([root/"unity", command, path], timeout=120))


def cross(a,b):
    x,y,z = a
    u,v,w = b
    return (y*w-z*v, z*u-x*w, x*v-y*u)


def apply(tr, point):
    # Double precision point-by-point reference, independent of be.core matrix products.
    x,y,z,w,tx,ty,tz,sx,sy,sz = tr
    q = (x,y,z)
    v = (point[0]*sx,point[1]*sy,point[2]*sz)
    p = cross(q,v)
    r = cross(q,p)
    factor = 2/(x*x+y*y+z*z+w*w) if any(tr[:4]) else 0
    return tuple(a+b+factor*(w*c+d) for a,b,c,d in zip((tx,ty,tz),v,p,r))


def positions(path, entries):
    raw = path.read_bytes()
    assert raw[16] == 0
    nodes = {}
    for item in entries:
        if item['class_id'] not in (4,224):
            continue
        start = item['offset']
        owner = struct.unpack_from('<iq',raw,start)
        pose = struct.unpack_from('<10f',raw,start+12)
        children, = struct.unpack_from('<I',raw,start+52)
        end = start+56+children*12
        assert end+12 <= start+item['size']
        file_id,parent = struct.unpack_from('<iq',raw,end)
        assert file_id == owner[0] == 0
        nodes[int(item['name'])] = (owner[1],pose,parent)
    world = read("world",path)
    assert len(world) == len(nodes) == len({r['transform'] for r in world})
    error = 0
    for obj in world:
        key = int(obj["transform"])
        owner,tr,parent = nodes[key]
        assert owner == int(obj['owner'])
        point = tr[4:7]
        visited = {key}
        while parent:
            assert parent not in visited
            visited.add(parent)
            _,tr,parent = nodes[parent]
            point = apply(tr,point)
        delta = math.dist(point,obj["position"])
        if not math.isfinite(delta):
            raise ValueError("nonfinite position")
        error = max(error,delta)
    return len(world),error


levels = sorted(p for p in data.glob("level*") if p.name[5:].isdigit())
shared = sorted(data.glob('sharedassets*.assets'))
files = levels + shared + [data/"globalgamemanagers",data/"globalgamemanagers.assets",data/"resources.assets"]
assert levels and shared
known = {}
links = collections.Counter()
meshes = collections.Counter()
mesh_ids = set()
pending = collections.Counter()
counts = collections.Counter()
error = 0
for path in files:
    result = read("components",path)
    external = {e['file']:e['path'] for e in result['externals']}
    external[0] = path.name
    for s in result['scripts']:
        known[path.name,s['id']] = s['class_name']
    for c in result['components']:
        s = c['script']
        links[external.get(s['file']),s['path']] += 1
    entries = read("inspect",path)["entries"]
    mesh_ids.update((path.name,e['name']) for e in entries if e['class_id']==43)
    if path in levels:
        n,delta = positions(path,entries)
        error = max(error,delta)
        counts["transforms"] += n
        for f in read("scene",path)['filters']:
            m = f['mesh']
            pending[external.get(m['file']),m['path']] += 1
    if path in shared:
        summary = read('mesh-report',path)
        meshes['decoded'] += summary['decoded']
        meshes['skipped'] += len(summary['skipped'])
        meshes['vertices'] += summary['vertices']
for path in (data/"Resources").iterdir():
    if path.name in ("unity default resources","unity_builtin_extra"):
        entries = read("inspect",path)["entries"]
        mesh_ids.update(("library/"+path.name,e['name']) for e in entries if e['class_id']==43)
counts.update(levels=len(levels),files=len(files),scripts=len(known),components=sum(links.values()),
              null_scripts=sum(n for k,n in links.items() if k[1]=="0"),
              resolved_components=sum(n for k,n in links.items() if k in known),
              filters=sum(pending.values()),null_meshes=sum(n for k,n in pending.items() if k[1]=='0'),
              resolved_meshes=sum(n for k,n in pending.items() if k in mesh_ids))
systems = collections.Counter()
for key,n in links.items():
    name = known.get(key,'').lower()
    for group in ('inventory','craft','storage','equip','pickup','weapon','save','health','hunger','thirst','stamina','build','network'):
        if group in name:
            systems[group] += n
result = dict(counts=dict(counts),shared_meshes=dict(meshes),keyword_matches=dict(systems),
              max_world_position_error=round(error,8))
print(json.dumps(result,sort_keys=True,indent=2),flush=True)
if args.compare:
    expected = json.loads(args.compare.read_text())
    tolerance = max(0.002,expected.pop("max_world_position_error"))
    if result.pop("max_world_position_error") <= tolerance and result == expected:
        raise SystemExit(0)
    raise SystemExit("Coverage changed; inspect differences before replacing the baseline")
