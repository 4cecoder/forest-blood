"""Check the actual weapon palette and attachments separately from the arm clip."""

from field_session import session

with session(give="307:2") as g:
    g.steps(
        "F9", "3", "0", "6", "Return", "F9", 'until:"weapon_clip": 3474', "shot:loaded"
    )
    loaded = g.trace["wood"]
    assert loaded["bolt"] and loaded["model_drawn"]
    g.steps(
        "down:3",
        "wait:0.5",
        "click",
        'until:"weapon_clip": 3389',
        "wait:0.15",
        "shot:open",
    )
    opened = g.trace["wood"]
    assert not opened["bolt"] and opened["shots"] == 1
    assert abs(opened["string"][2] - loaded["string"][2]) > 0.4
    g.steps(
        'until:"bolt": true', "shot:loading", 'until:"weapon_clip": 3474', "shot:ready"
    )
    assert g.trace["wood"]["string"] == loaded["string"]
    assert g.trace["wood"]["lodged"], "The first bolt should remain at the solid impact"
    g.steps("click", "up:3", 'until:"weapon_clip": 3282', "shot:empty")
    assert not g.trace["wood"]["bolt"] and g.trace["wood"]["shots"] == 2
    g.steps("wait:4", "click", "wait:0.4", "shot:dry")
    assert g.trace["wood"]["shots"] == 2 and not g.trace["wood"]["bolt"]
