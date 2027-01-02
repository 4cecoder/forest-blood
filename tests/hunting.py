import math
from field_session import session

with session(stand="873.36:742.25:0", give="307:7", built="70:865:773.5") as g:
    g.steps(
        "F9",
        "3",
        "0",
        "6",
        "Return",
        "F9",
        'until:"held": 306',
        "wait:0.3",
        "shot:start",
    )
    g.x("mousedown", "3")
    g.steps("wait:0.4")
    for j in range(4):
        for _ in range(100):
            if not g.trace["wildlife"][1][4]:
                break
            g.steps("wait:0.06")
        target = g.trace["hunt"]["deer"][:]
        target[1] += 0.25
        g.point(target)
        g.steps("click", "wait:0.7", f"shot:hit{j}")
        if g.trace["hunt"]["down"]:
            break
        g.steps("wait:3.6")
    g.x("mouseup", "3")
    assert g.trace["hunt"]["down"]
    for _ in range(13):
        target = g.trace["hunt"]["carcass"]
        d = math.dist(g.trace["position"][::2], target[::2])
        if d < 3:
            break
        g.point(target)
        g.steps(f"hold:w:{min(0.8, (d - 1) / 6)}", "wait:0.3")
    g.steps("shot:near", "e", "wait:0.6", "shot:loot")
    assert g.trace["bag"]["owned"]["123"] == 4 and g.trace["bag"]["owned"]["126"] == 1
    g.cook_and_eat([865, 85, 773.5], 123, 3)
