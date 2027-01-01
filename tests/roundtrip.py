"""Generate only synthetic bytes. Run from the project root."""
import json
import subprocess
import tempfile
from pathlib import Path
from struct import pack


def serialized(v, endian):
    def put(fmt, *values):
        return pack(endian + fmt, *values)

    wide = v == 22
    trees = v >= 19
    header = 48 if wide else 20
    meta = b"synthetic\0" + put("iBi", 13, trees, 1)
    meta += put("iBh", 114, 0, 0) + bytes(32)
    if trees:
        meta += put("ii", 1, 2) + bytes(32) + b"x\0"
        if v >= 21:
            meta += put("ii", 1, 0)
    meta += put("i", 1)
    meta += bytes(-len(meta) % 4)
    meta += put("q", -7) + put("Q" if wide else "I", 1) + put("Ii", 3, 0)
    meta += bytes(13 if v >= 20 else 9)
    offset = (header + len(meta) + 15) & ~15
    size = offset + 4
    h = pack(">4IB3x", 0 if wide else len(meta), 0 if wide else size,
             v, 0 if wide else offset, endian == ">")
    if wide:
        h += pack(">IQQQ", len(meta), size, offset, 0)
    return (h + meta).ljust(offset, b"\0") + b"_A\0B"


def bundle(v, tail, compressed, distance=1, length=10, mode=None):
    block = b"\x11Z" + pack("<H", distance) + b"\x50abcde" if compressed else b"ZZZZZZabcde"
    codec = 3 if compressed else 0
    info = bytes(16) + pack(">I", 2) + pack(">IIH", 2, 2, 0)
    info += pack(">IIHI", 11, len(block), codec if mode is None else mode, 2)
    info += pack(">QQI", 1, length, 4) + b"../unsafe\0"
    info += pack(">QQI", 11, 2, 0) + b"second\0"
    table = bytes([240, len(info)-15]) + info if compressed else info
    flags = 64 | (128 if tail else 0) | (2 if compressed else 0)
    if v >= 7:
        flags |= 512
    h = b"UnityFS\0" + pack(">I", v) + b"5.x.x\0synthetic\0"
    pad = bytes(-(len(h)+20) % 16) if v >= 7 else b""
    data = b"XY" + block
    body = pad + (data + table if tail else table + (bytes(-len(table)%16) if v >= 7 else b"") + data)
    return h + pack(">QIII", len(h)+20+len(body), len(table), len(info), flags) + body


with tempfile.TemporaryDirectory(dir=".") as folder:
    path = Path(folder) / "fixture"

    def run(data, index=None, bad=False):
        path.write_bytes(data)
        args = ["inspect", path] if index is None else ["unpack", path, str(index)]
        result = subprocess.run(["./unity", *args], capture_output=True, timeout=5)
        if bad:
            assert result.returncode > 0 and not result.stdout, result
        else:
            assert result.returncode == 0, result.stderr
            return json.loads(result.stdout) if index is None else result.stdout

    for version in range(17, 23):
        for order in "<>":
            sample = serialized(version, order)
            obj = run(sample)["entries"][0]
            assert obj["name"] == "-7" and obj["class_id"] == 114
            assert run(sample, 0) == b"A\0B"
            run(sample[:-1], bad=True)
    for version in range(6, 9):
        for tail in (True, False):
            for compressed in (True, False):
                sample = bundle(version, tail, compressed)
                assert run(sample)["entries"][0]["name"] == "../unsafe"
                assert run(sample, 0) == b"YZZZZZZabc"
                assert run(sample, 1) == b"de"
                run(sample, 2, bad=True)
    for invalid in (dict(distance=0), dict(distance=2), dict(length=13), dict(mode=1)):
        run(bundle(7, True, True, **invalid), bad=True)
    run(b"", bad=True)
    print("Synthetic SerializedFile and UnityFS checks passed")


def scene_fixture(parent=0):
    def string(s):
        return pack("<I", len(s)) + s + bytes(-len(s) % 4)

    def ref(i):
        return pack("<iq", 0, i)

    records = [
        (1, pack("<i", 2) + ref(2) + ref(4) + bytes(4) + string(b"Test") + bytes(4)),
        (4, ref(1) + pack("<10fi", 0, 0, 0, 1, 3, 4, 5, 1, 1, 1, 0) + ref(parent)),
        (115, string(b"Test") + bytes(20) + string(b"Example") + string(b"Demo") + string(b"Test.dll") + bytes(4)),
        (114, ref(1) + bytes(4) + ref(3) + string(b"")),
    ]
    if parent:
        records.append((4, ref(1) + pack("<10fi", 0, 0, 1, 0, 10, 20, 30, 2, 3, 4, 0) + ref(0)))
    m = b"5.6.5p4\0" + pack("<iBi", 19, 0, len(records))
    for cls, _ in records:
        m += pack("<iBh", cls, 0, -1) + bytes(32 if cls == 114 else 16)
    m += pack("<i", len(records))
    m += bytes(-len(m) % 4)
    data = b""
    for i, (_, obj) in enumerate(records):
        m += pack("<qIII", i+1, len(data), len(obj), i)
        data += obj
    m += bytes(9)
    start = (20 + len(m) + 15) & ~15
    return (pack(">4I4x", len(m), start + len(data), 17, start) + m).ljust(start, b"\0") + data


with tempfile.TemporaryDirectory(dir=".") as folder:
    root = Path(folder)
    data = root / "TheForest_Data"
    (data / "Managed").mkdir(parents=True)
    (data / "Managed/Test.dll").touch()
    level = data / "level0"
    payload = scene_fixture()
    level.write_bytes(payload)
    files = json.loads(subprocess.check_output(["./unity", "forest", root]))
    assert {f["kind"] for f in files} == {"managed", "serialized-candidate"}
    scene = json.loads(subprocess.check_output(["./unity", "scene", level]))
    assert scene["entities"][0]["name"] == "Test"
    assert scene["transforms"][0]["position"] == [3, 4, 5]
    assert scene["scripts"][0]["assembly"] == "Test.dll"
    assert scene["behaviours"][0]["script"]["path"] == "3"
    catalog = json.loads(subprocess.check_output(["./unity","components",level]))
    assert catalog["scripts"][0]["id"] == catalog["components"][0]["script"]["path"] == "3"
    assert catalog["components"][0]["owner"]["path"] == "1"
    assert catalog["components"][0]["enabled"] is False
    n = len(payload)
    info = bytes(16) + pack(">IIIHIQQI", 1, n, n, 0, 1, 0, n, 4) + b"../unsafe\0"
    h = b"UnityFS\0" + pack(">I", 6) + b"x\0y\0"
    level.write_bytes(h + pack(">QIII", len(h)+20+len(info)+n, len(info), len(info), 64) + info + payload)
    command = ["./unity", "extract", level, root/"out"]
    subprocess.run(command, check=True)
    assert (root/"out/0.bin").read_bytes() == payload
    assert len(json.loads((root/"out/0.objects/index.json").read_text())["entries"]) == 4
    assert (root/"out/0.objects/2.bin").read_bytes().find(b"Test.dll") >= 0
    assert not (root/"unsafe").exists()
    assert subprocess.run(command, capture_output=True).returncode > 0
    print("Forest inventory, scene links and nested extraction passed")
    batch = root / "batch"
    subprocess.run(["./unity", "forest-extract", root, batch], check=True)
    inventory = json.loads((batch/"sources.json").read_text())
    index = next(i for i, source in enumerate(inventory) if source["path"] == "level0")
    assert (batch/str(index)/"0.bin").read_bytes() == payload
    assert not (batch/str(1-index)).exists()

    level.write_bytes(scene_fixture(5))
    placements = json.loads(subprocess.check_output(["./unity", "world", level]))
    assert placements[0]["position"] == [4, 8, 50]
    assert placements[1]["position"] == [10, 20, 30]
    for parent in (2, 99):
        level.write_bytes(scene_fixture(parent))
        result = subprocess.run(["./unity", "world", level], capture_output=True)
        assert result.returncode > 0 and not result.stdout
    print("Blood Engine world transforms, cycles and missing parents passed")


def texture_fixture(fmt, payload, external):
    # One 3x2 texture. Non-multiple dimensions exercise partial edge blocks.
    image = bytes(4) + pack("<15I", 3, 2, len(payload), fmt, 1, 0, 1, 2,
                             0, 0, 0, 0, 0, 1, 0 if external else len(payload))
    if external:
        image += pack("<III", 3, len(payload), 4) + b"test"
    else:
        image += payload
    meta = b"5.6.5p4\0" + pack("<iBi", 19, 0, 1) + pack("<iBh", 28, 0, -1) + bytes(16)
    meta += pack("<i", 1)
    meta += bytes(-len(meta) % 4) + pack("<qIII", 1, 0, len(image), 0) + bytes(9)
    header = pack(">4I4x", len(meta), 128 + len(image), 17, 128)
    return (header + meta).ljust(128, b"\0") + image


with tempfile.TemporaryDirectory(dir=".") as folder:
    asset = Path(folder) / "fixture.assets"
    stream = Path(folder) / "test"
    red = bytes([255, 0, 0, 255])
    block = pack("<HHI", 0xf800, 0, 0)
    for fmt, payload in [(3, red[:3]*6), (4, red*6), (10, block), (12, bytes([255])+bytes(7)+block)]:
        for external in (False, True):
            asset.write_bytes(texture_fixture(fmt, payload, external))
            stream.write_bytes(b"pad"+payload)
            cmd = ["./unity", "rgba", asset, "0"] + ([stream] if external else [])
            assert subprocess.check_output(cmd) == red*6
            if external:
                stream.write_bytes(b"pad"+payload[:-1])
                assert subprocess.run(cmd, capture_output=True).returncode > 0
    print("Embedded and streamed RGB, RGBA, BC1 and BC3 passed")

replay = json.loads(subprocess.check_output(["./unity","inventory-replay","tests/inventory.json"]))
assert replay["accepted"] == [True,True,False,True,True,False,True,True,True]
assert replay["state"] == [dict(item=1,carried=1,stored=0,equipped=False),
                           dict(item=2,carried=1,stored=0,equipped=True)]
print("Inventory replay passed")
