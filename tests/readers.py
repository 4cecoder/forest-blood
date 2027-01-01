"""Synthetic Unity 5.6 triangle with an external script reference."""
import json
import subprocess
import tempfile
from pathlib import Path
from struct import pack


def fixture(index=2, size=36, rich=False):
    mesh = pack("<IIIII", 0, 1, 0, 3, 0) + bytes(32)
    mesh += bytes(32) + pack("<I3H2x", 6, 0, 1, index)
    if rich:
        channels = [(0,0,0,3), (0,12,0,3), (0,24,2,1), (1,0,1,2),
                    (1,4,1,2), (1,8,1,2), (1,12,1,2), (1,16,0,4)]
        data = pack("<6f4B", 0,1,2, 0,0,1, 255,0,0,255)*3 + bytes(12)
        data += pack("<8e4f", .25,-.5, 1,2, 3,4, 5,6, 1,0,0,-1)*3
        mesh += pack("<IIII", 0,255,3,8)
        mesh += b"".join(bytes(row) for row in channels)
        mesh += pack("<I",len(data)) + data
    else:
        mesh += pack("<IIII4BI", 0, 1, 3, 1, 0, 0, 0, 3, size)
        mesh += pack("<9f", 0, 0, 0, 1, 0, 0, 0, 1, 0)
    meta = b"5.6.5p4\0" + pack("<iBi", 19, 0, 1) + pack("<iBh", 43, 0, -1) + bytes(16)
    meta += pack("<i", 1)
    meta += bytes(-len(meta) % 4) + pack("<qIII", 1, 0, len(mesh), 0)
    meta += pack("<iiqi", 1, 1, -7, 1) + bytes(1) + bytes(range(16))
    meta += pack("<i", 3) + b"other.assets\0\0"
    header = pack(">4I4x", len(meta), 192 + len(mesh), 17, 192)
    return (header + meta).ljust(192, b"\0") + mesh


with tempfile.TemporaryDirectory(dir=".") as folder:
    file = Path(folder)/"sample"
    file.write_bytes(fixture())
    cmd = ["./unity", "mesh", file, "0"]
    result = json.loads(subprocess.check_output(cmd))
    assert result["positions"] == [[0,0,0],[1,0,0],[0,1,0]]
    assert result["indices"] == [0,1,2]
    assert result["sections"] == [dict(first=0,count=3,topology=0)]
    deps = json.loads(subprocess.check_output(["./unity", "deps", file]))
    assert deps["scripts"] == [dict(file=1,path="-7")]
    assert deps["externals"] == [dict(file=1,path="other.assets",kind=3,guid=list(range(16)))]
    for invalid in [fixture(index=3), fixture(size=35)]:
        file.write_bytes(invalid)
        assert subprocess.run(cmd,capture_output=True).returncode > 0
    print("Mesh and dependency fixtures passed")

    file.write_bytes(fixture(rich=True))
    result = json.loads(subprocess.check_output(cmd))
    assert result["normals"] == [[0,0,1]]*3
    assert result["colors"] == [[1,0,0,1]]*3
    assert result["tangents"] == [[1,0,0,-1]]*3
    for i, uv in enumerate([[.25,-.5],[1,2],[3,4],[5,6]]):
        assert result[f"uv{i}"] == [uv]*3
    report = json.loads(subprocess.check_output(["./unity","mesh-report",file]))
    assert report == dict(decoded=1, vertices=3, normals=1, colors=1, tangents=1, uv0=1, skipped=[])
    print("Aligned mesh streams and eight vertex channels passed")
