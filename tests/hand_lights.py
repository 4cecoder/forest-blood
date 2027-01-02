"""The left slot remains active through a right-hand swing and a flashlight swap."""

from field_session import session

with session() as g:
    g.steps("wait:0.6", "l", "wait:1.6", "shot:lighter")
    assert g.trace["wood"]["light"] == 48
    assert {48, 51}.issubset(g.trace["figures"]["held_models"])
    g.steps("F9", "8", "0", "Return", "F9", "wait:1", "shot:axe")
    assert g.trace["wood"]["light"] == 48 and g.trace["wood"]["model_drawn"]
    strength = g.trace["care"]["strength"]
    g.steps(
        "click",
        "wait:1.3",
        "F6",
        "F9",
        "5",
        "1",
        "Return",
        "F9",
        "wait:1.8",
        "shot:beam",
    )
    assert g.trace["care"]["strength"] > strength
    assert g.trace["wood"]["light"] == 51 and g.trace["care"]["battery"] < 100
    g.steps("l", "wait:0.6", "shot:off")
    assert g.trace["wood"]["light"] == 0
    g.steps("l", "wait:1.5", "shot:on")
    assert g.trace["wood"]["light"] == 51
