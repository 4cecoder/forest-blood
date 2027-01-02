from field_session import session

with session(give="83:6,307:3") as g:
    g.steps(
        "wait:1",
        "hold:w:4",
        "F9",
        "Right",
        "Right",
        "shot:range",
        "slash",
        *"bow",
        "shot:find",
        "F9",
    )
    for item in [79, 279, 306, 88]:
        g.steps(
            "F9",
            *str(item),
            "Return",
            "F9",
            f'until:"held": {item}',
            "wait:0.5",
            f"shot:held{item}",
        )
        if item == 88:
            g.steps("click", "wait:0.3", "shot:swing", "wait:1", "shot:end")
            continue
        button = "3" if item == 306 else "1"
        g.x("mousedown", button)
        g.steps("wait:1.2", f"shot:aim{item}")
        assert g.trace["wood"]["zoom"] > 0.9 and g.trace["wood"]["model_drawn"]
        if item == 306:
            g.steps("click")
        g.x("mouseup", button)
        g.steps("wait:0.35", f"shot:release{item}", "wait:1")
        assert g.trace["wood"]["shots"] == [79, 279, 306].index(item) + 1
    g.steps("F9", "2", "6", "1", "Return", "F9", "wait:0.5", "shot:saw")
    before = g.trace["wood"]
    g.x("mousedown", "1")
    g.steps("wait:0.9", "shot:cut")
    cut = g.trace["wood"]
    g.x("mouseup", "1")
    g.steps("wait:0.5", "shot:idle")
    assert (
        cut["action"] == 3537
        and cut["blows"] >= before["blows"] + 3
        and cut["swings"] == before["swings"]
    )
    assert cut["fuel"] < before["fuel"] and g.trace["wood"]["action"] == 3545
    assert g.trace["wood"]["blows"] <= cut["blows"] + 1 and cut["tool"]
    g.steps(
        "stem:tree",
        "down:1",
        'until:"falling": 1',
        "up:1",
        'until:"falling": 0',
        "shot:felled",
    )
    assert g.trace["trees"]["felled"] == 1
    assert g.trace["wood"]["swings"] == before["swings"]
