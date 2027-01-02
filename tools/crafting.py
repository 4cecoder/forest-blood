"""Every installed recipe against the original's rules.

`unity crafting` lays out each recipe in the game's own code, in several ways, and says what was there before and after. This
file reads the recipe book and the cog's parts from the installation by itself, works out what the original's cog would leave,
and compares. It shares nothing with rules/bag, so that one mistake isn't made twice.

Where the game leaves the original on purpose, this follows the game:
  again   arrows that all have an effect can't get it once more; the original takes cloth and booze for nothing
  refund  a bag closed while the weapon still rises gives all parts back; the original loses them
  limbs   a toy's second arm or leg is numbered after the first; the original goes by which one shows
"""
import base64
import json
import math
import struct
import subprocess

MAKE, IMPROVE, ADD = 0, 1, 2
DAMAGE, SPEED, BURNING = 0, 2, 7
TOY_ROBOT = 179
SIMPLE = {7, 8, 10, 11, 12, 21, 23, 26, 28, 29}
KNOWN = SIMPLE | {9, 16, 17, 18, 19, 22, 27}
UNSEEN = 3  # a part's pattern: used up without a piece that shows
NAMES = {7: "burning", 8: "sticky", 9: "cassette", 10: "burning arrows", 11: "green paint", 12: "orange paint", 16: "map or toy piece",
         17: "battery", 18: "flare ammo", 19: "load arrows", 21: "poisoned arrows", 22: "extra burning", 23: "incendiary",
         26: "bone arrows", 27: "camcorder tape", 28: "poisoned weapon", 29: "modern arrows"}


class Reader:
    """One script's own fields, behind the 28 bytes and the name that every behaviour starts with."""

    def __init__(self, raw):
        self.raw, self.at = raw, 28
        self.text()

    def take(self, form):
        out = struct.unpack_from("<" + form, self.raw, self.at)
        self.at += struct.calcsize("<" + form)
        return out if len(out) > 1 else out[0]

    def text(self):
        size = self.take("i")
        self.at += size + 3 & ~3
        return self.raw[self.at - (size + 3 & ~3):][:size].decode("utf-8", "replace")

    def many(self, form):
        return [self.take(form) for _ in range(self.take("i"))]


def read_book(raw):
    r, out = Reader(raw), []
    r.take("i")
    for _ in range(r.take("i")):
        one = dict(id=r.take("i"), kind=r.take("i"), name=r.text(), batch=r.take("i") != 0)
        r.take("i")
        one.update(product=r.take("i"), least=r.take("i"), most=r.take("i"), costs=r.many("ii"),
                   gains=[(kind, amount) for kind, amount, _ in r.many("ifi")], hidden=r.take("i") != 0, once=r.take("i") != 0)
        out.append(one)
    if r.at != len(raw):
        raise ValueError(f"recipe book: {len(raw) - r.at} bytes left")
    return out


def read_parts(raw):
    r, out = Reader(raw), {}
    for _ in range(r.take("i")):
        item, pattern = r.take("ii")
        r.take("iqf")
        pieces, fit, _ = r.take("iii")
        gains, curve = r.many("ifi"), r.many("ffff")
        r.take("iii")
        out[item] = dict(pattern=pattern, pieces=pieces, fit=fit, gains=gains, curve=curve)
    return out, r.take("ffff")


def on_curve(keys, x):
    """Unity's AnimationCurve between two keys: time, value, slope in, slope out."""
    if x <= keys[0][0]:
        return keys[0][1]
    for (t0, v0, _, out), (t1, v1, into, _) in zip(keys, keys[1:]):
        if x <= t1:
            d, s = t1 - t0, (x - t0) / (t1 - t0)
            return ((2*s**3 - 3*s**2 + 1) * v0 + (s**3 - 2*s**2 + s) * d * out
                    + (3*s**2 - 2*s**3) * v1 + (s**3 - s**2) * d * into)
    return keys[-1][1]


class State:
    """What lies where. Copies are (effect, value) pairs, those with an effect first; None is a plain one."""

    def __init__(self, raw):
        self.bag, self.mat = ({s["item"]: [None] * s["quantity"] for s in raw[k]} for k in ("bag", "mat"))
        for m in reversed(raw["marks"]):
            pile = (self.bag if m["at"] == "Bag" else self.mat)[m["item"]]
            pile.remove(None)
            pile.insert(0, (m["bonus"], m["value"]))
        self.grown = {(g["item"], g["by"]): g["count"] for g in raw["grown"]}
        self.battery = raw["battery"]

    def key(self):
        def pile(p):
            return {i: sorted(c if c and c[0] != -1 else (-1, 0) for c in cs) for i, cs in p.items() if cs}
        return pile(self.bag), pile(self.mat), {k: n for k, n in self.grown.items() if n}, round(self.battery, 3)

    def lies(self, item):
        return len(self.mat.get(item, ()))


class Cog:
    def __init__(self, book, parts, items):
        self.book, self.parts, self.items = book, parts, {i["id"]: i for i in items}

    def limit(self, s, item):
        most = self.items[item]["most"] or 9999
        for i, fact in self.items.items():
            if s.bag.get(i) or s.mat.get(i):
                most += sum(h["quantity"] for h in fact["holds"] if h["item"] == item)
        return most

    def grows(self, item):
        return self.items[item]["grows"]

    def carries(self, s, r):
        item = r["product"]
        if r["kind"] == IMPROVE and r["once"] and s.lies(item):
            asked = s.mat[item] if r["batch"] else s.mat[item][:1]
            if any(all(c and c[0] == kind for c in asked) for kind, _ in r["gains"]):
                return False
        return item == r["costs"][0][0] or s.lies(item) > 0 or len(s.bag.get(item, ())) < self.limit(s, item)

    def choose(self, s):
        """Number of the recipe that goes on, how often, and whether that was the item's limit instead of a count."""
        fits = [n for n, r in enumerate(self.book) if r["costs"] and any(s.mat.values())
                and {i for i, c in s.mat.items() if c} <= {i for i, _ in r["costs"]} and self.carries(s, r)]
        fits.sort(key=lambda n: (len(self.book[n]["costs"]), self.book[n]["kind"]))
        best, size = None, 0
        for n in fits:
            costs = self.book[n]["costs"]
            need = sum(max(a, 1) for _, a in costs)
            if all(s.lies(i) >= max(a, 1) for i, a in costs) and (need > size if best is not None else not self.book[n]["hidden"]):
                best, size = n, need
        if best is not None and any(self.book[n]["kind"] != IMPROVE for n in fits):
            r = self.book[best]
            return best, self.grows(r["product"]) if r["kind"] == IMPROVE else 1, r["kind"] == IMPROVE
        for n in fits:
            r = self.book[n]
            if r["kind"] == IMPROVE:
                times = self.count(s, r)
                return (n, times, False) if times else (None, 0, False)
        return None, 0, False

    def part(self, r):
        if len(r["costs"]) < 2:
            return None
        part = self.parts.get(r["costs"][1][0])
        return part if part and part["pattern"] != UNSEEN else None

    def count(self, s, r):
        times = self.grows(r["product"])
        if self.part(r):
            times -= sum(n for (item, _), n in s.grown.items() if item == r["product"])
        for k, (item, amount) in enumerate(r["costs"]):
            if s.lies(item) < max(amount, 1):
                return 0
            if amount == 0:
                times = 1
            elif k:
                times = min(times, s.lies(item) // amount)
        return max(times, 0)

    def gain(self, s, item, n):
        room = self.limit(s, item) - len(s.bag.get(item, ())) - s.lies(item)
        s.bag.setdefault(item, []).extend([None] * max(min(n, room), 0))

    def home(self, s):
        for item in list(s.mat):
            pile = s.bag.setdefault(item, [])
            room = max(self.limit(s, item) - len(pile), 0)
            pile.extend(s.mat[item][:room])
            s.mat[item] = []

    def turn(self, s, n, times, seconds, cog_seconds):
        """Every state that may follow. More than one only if the bag closes while parts go on: how far the weapon turns for each
        is chance."""
        r = self.book[n]
        product, costs = r["product"], r["costs"]
        same = r["kind"] == IMPROVE and product == costs[0][0]
        first = (s.mat.get(costs[1][0]) or [None])[0] if len(costs) > 1 else None
        for k, (item, amount) in enumerate(costs):
            if k or not (same or r["kind"] == ADD):
                del s.mat[item][:amount * (times if k else 1)]
        for item, amount in costs:
            if amount == 0:
                s.bag.setdefault(item, []).extend(s.mat.pop(item, []))
        if r["kind"] == ADD:
            self.gain(s, product, r["least"])
        elif not same:
            s.mat.setdefault(product, []).extend([None] * r["least"])
        if r["kind"] != IMPROVE:
            return [s]
        for kind, amount in r["gains"]:
            self.improve(s, r, kind, amount, times, first)
        part = self.part(r)
        if r["gains"] or not part:
            return [s]
        by, each = costs[1]
        before = s.grown.get((product, by), 0)
        total = max(min(times * each * part["pieces"], part["fit"] - before), 0)
        up, _, put, spin = cog_seconds
        rest = seconds - up
        low = 0 if rest < 0 else min(total, int(rest / (put + spin) + 1e-3))
        high = 0 if rest < 0 else min(total, int(rest / put + 1e-3))
        out = []
        for done in range(low, high + 1):
            left = times if rest < 0 else (total - done) // part["pieces"]
            t = State(dict(bag=[], mat=[], marks=[], grown=[], battery=s.battery))
            t.bag, t.mat = ({i: list(c) for i, c in p.items()} for p in (s.bag, s.mat))
            t.grown = {**s.grown, (product, by): before + math.ceil(done / part["pieces"])}
            for item, amount in costs[1:]:
                t.mat.setdefault(item, []).extend([None] * (amount * left))
            out.append(t)
        return out

    def improve(self, s, r, kind, amount, times, first):
        pile = s.mat[r["product"]]
        old = pile[0]
        if kind in SIMPLE:
            for k in range(len(pile) if r["batch"] else 1):
                pile[k] = (kind, 0)
        elif kind == 22:
            if old and old[0] == BURNING:
                pile[0] = (kind, 0)
        elif kind in (9, 27):
            if old and old[0] == kind and old[1]:
                self.gain(s, int(old[1]), 1)
            pile[0] = (kind, r["costs"][1][0])
        elif kind == 16:
            bits, piece = int(old[1]) if old else 0, int(amount)
            if r["product"] == TOY_ROBOT and piece in (0, 2) and bits >> piece & 1:
                piece += 1
            pile[0] = (kind, bits | 1 << piece)
        elif kind == 17:
            s.battery = min(max(s.battery + amount, 0), 100)
        elif kind == 18:
            ammo = next(i for i, f in self.items.items() if f["name"] == "FlareGunAmmo")
            self.gain(s, ammo, int(amount * times))
        elif kind == 19:
            pile[0] = first


def check(report):
    """One group of tools/play parity: what differs, and how many recipes and effects there are."""
    book = read_book(base64.b64decode(report["book"]))
    parts, cog_seconds = read_parts(base64.b64decode(report["parts"]))
    cog = Cog(book, parts, report["items"])
    differs, matches = [], 0

    def compare(name, engine, installed, same):
        nonlocal matches
        if same:
            matches += 1
        else:
            differs.append(dict(name=name, engine=engine, installed=installed))

    near = lambda a, b: len(a) == len(b) and all(math.isclose(x, y, rel_tol=1e-4, abs_tol=1e-4) for x, y in zip(a, b))
    compare("seconds to lift, lay down, set and turn", report["seconds"], list(cog_seconds), near(report["seconds"], cog_seconds))
    for g in report["gains"]:
        part = parts.get(g["by"])
        if not part:
            compare(f"part {g['by']}", "fitted", None, False)
            continue
        worth = {kind: amount for kind, amount, _ in part["gains"]}
        # Every upgradeable item of the installation takes the same number.
        most = report["items"][0]["grows"]
        for name, n in (("one", 1), ("thirty", 30)):
            falls = sum(on_curve(part["curve"], k / most) for k in range(n))
            want = [worth.get(SPEED, 0) * falls, worth.get(DAMAGE, 0) * falls]
            compare(f"{name} of part {g['by']}: speed, damage", g[name], want, near(g[name], want))

    wrong, seen, by_limit, limit_matters = {}, set(), 0, 0
    for t in report["turns"]:
        number = t["recipe"]
        seen.add(number)
        before = State(t["before"])
        chosen, times, limited = cog.choose(before)
        if limited:
            by_limit += 1
        bad = None
        if (-1 if chosen is None else chosen) != t["chosen"] or times != t["times"]:
            bad = dict(chosen=[t["chosen"], t["times"]], expected=[chosen, times])
        else:
            after = [before] if chosen is None else cog.turn(before, chosen, times, t["closed"], cog_seconds)
            if limited:
                s = State(t["before"])
                count = cog.turn(s, chosen, cog.count(s, book[chosen]), t["closed"], cog_seconds)
                limit_matters += [x.key() for x in count] != [x.key() for x in after]
            got, home = State(t["after"]).key(), State(t["home"]).key()
            fits = [x for x in after if x.key() == got]
            if not fits:
                bad = dict(after=str(got), expected=str(after[0].key()))
            else:
                cog.home(fits[0])
                if fits[0].key() != home:
                    bad = dict(home=str(home), expected=str(fits[0].key()))
        if bad:
            wrong.setdefault(number, []).append(dict(turn=t["name"], **bad))
    for n, r in enumerate(book):
        small = [i for i, a in r["costs"] if cog.items[i]["room"] < max(a, 1)]
        if small:
            wrong.setdefault(n, []).append(dict(turn="laid out", no_room_on_the_mat_for=small))
        strange = [k for k, _ in r["gains"] if r["kind"] == IMPROVE and k not in KNOWN]
        if strange or r["least"] != r["most"] or r["kind"] not in (MAKE, IMPROVE, ADD):
            wrong.setdefault(n, []).append(dict(turn="read", unknown_effects=strange, amount=[r["least"], r["most"]], kind=r["kind"]))
        if n not in seen:
            wrong.setdefault(n, []).append(dict(turn="missing"))
        compare(f"recipe {n} {r['name']}", wrong.get(n, [])[:3], "see expected", n not in wrong)
    used = {}
    for r in book:
        if r["kind"] == IMPROVE:
            for kind in {k for k, _ in r["gains"]}:
                used[kind] = used.get(kind, 0) + 1
    return dict(matches=matches, differs=differs, missing=[], total=matches + len(differs),
                percent=round(100 * matches / (matches + len(differs)), 2),
                recipes=dict(all=len(book), make=sum(r["kind"] == MAKE for r in book), improve=sum(r["kind"] == IMPROVE for r in book),
                             add=sum(r["kind"] == ADD for r in book), hidden=sum(r["hidden"] for r in book)),
                effects={f"{k} {NAMES.get(k, '?')}": used[k] for k in sorted(used)}, turns=len(report["turns"]),
                improved_by_limit=dict(turns=by_limit, where_counting_differs=limit_matters))


def crafting(binary, install):
    raw = subprocess.run([binary, "crafting"] + ([install] if install else []), capture_output=True, text=True, timeout=60)
    if raw.returncode:
        raise ValueError(f"inspector crafting exited {raw.returncode}: rebuild it with ./forest build inspector")
    return check(json.loads(raw.stdout))
