"""A bolt fired into the floor is real ammunition again after one pickup."""

from field_session import session

with session(give="307:2") as g:
    g.steps("F9", "3", "0", "6", "Return", "F9", 'until:"weapon_clip": 3474')
    x, y, z = g.trace["position"]
    g.point([x, y - 4, z + 2])
    g.steps(
        "click", 'until:"lodged": true', "wait:4.1", "click", "wait:0.5", "shot:pair"
    )
    assert g.trace["bag"]["owned"].get("307", 0) == 0
    assert g.trace["wood"]["bolt_count"] == 2 and g.trace["wood"]["bolt_in_reach"]
    g.steps("e", "wait:0.4", "shot:first")
    assert g.trace["bag"]["owned"].get("307", 0) == 1
    assert g.trace["wood"]["lodged"]
    g.steps("wait:13", "shot:past-timeout")
    assert g.trace["wood"]["bolt_count"] == 1
    g.steps(
        "c",
        "until:SLOT 1",
        "Return",
        "until:world",
        "wait:1",
        "Escape",
        "until:EXIT TO MAIN MENU",
        "Down",
        "Down",
        "Return",
        "until:SINGLE PLAYER",
        "Return",
        "until:CONTINUE",
        "Down",
        "Return",
        "until:SLOT 1",
        "wait:0.5",
        "Return",
        "until:world",
        "wait:1",
        "shot:reopened",
    )
    assert g.trace["wood"]["bolt_count"] == 1
    g.point([x, y - 4, z + 2])
    g.steps("e", "wait:0.4", "shot:second")
    assert g.trace["bag"]["owned"]["307"] == 2
    assert not g.trace["wood"]["lodged"]
    g.steps("e", "wait:0.4", "shot:again")
    assert g.trace["bag"]["owned"]["307"] == 2
