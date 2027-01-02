from field_session import session

with session(
    stand="598.15:830.5:0", give="57:2", built="360:597.57:830.77,70:598.15:828"
) as g:
    g.steps("wait:1", "shot:trap", "e", "wait:0.3", "shot:held")
    assert g.trace["rabbit_held"]
    g.steps("click", "wait:0.5", "shot:killed", "e", "wait:0.5", "shot:loot")
    print(g.trace["bag"]["owned"], g.trace["hunt"], flush=True)
    assert g.trace["bag"]["owned"]["76"] == 1 and g.trace["bag"]["owned"]["129"] == 1
    assert g.trace["bag"]["owned"]["57"] == 2
    g.cook_and_eat([598.15, 84, 828], 76, 0)
