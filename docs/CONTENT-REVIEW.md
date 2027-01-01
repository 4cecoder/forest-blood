# Content review: character likenesses, performances and opening choreography

Issue [#34](https://github.com/4cecoder/forest-blood/issues/34). Creative
deliverables are kept separate from engine milestones [#1–#7](https://github.com/4cecoder/forest-blood/issues/1).
Engine work can be verified with synthetic fixtures, original designs and local
compatibility tests; this review does not block engine tests, local file readers
or the Linux launcher. PR [#30](https://github.com/4cecoder/forest-blood/pull/30)
covers the first mesh reader and launcher only.

**Rule:** do not commit game files, recordings or decompiler output. Supplied
source material stays outside this repository. Until a row is verified, its
permission status is `unverified — do not use in production`.

## Registry

Decision values: `use` (verified permission, usable), `original-replacement`
(replace with original design), `deferred` (not yet decided / not yet needed).
Source is the player's own installation (Steam build 20229486) unless a row
says otherwise. Every row below is currently `unverified` and `deferred`:
no permission has been verified by this review.

### Characters and equipment (#1–#5)

| Asset | Source | Permission | Intended use | Decision | Engine issue |
| --- | --- | --- | --- | --- | --- |
| Main character likeness / model / costume | Player's own installation | unverified — do not use in production | Third-person body, #3 | deferred | [#3](https://github.com/4cecoder/forest-blood/issues/3) |
| Enemy likenesses / models / costumes | Player's own installation | unverified — do not use in production | Enemies, #4 | deferred | [#4](https://github.com/4cecoder/forest-blood/issues/4) |
| Wildlife likenesses / models | Player's own installation | unverified — do not use in production | Wildlife, #5 | deferred | [#5](https://github.com/4cecoder/forest-blood/issues/5) |
| First-person equipment artwork / attachments | Player's own installation | unverified — do not use in production | Held items, #2 | deferred | [#2](https://github.com/4cecoder/forest-blood/issues/2) |
| Item artwork (inventory / crafting) | Player's own installation | unverified — do not use in production | Inventory, #2 / #11 | deferred | [#2](https://github.com/4cecoder/forest-blood/issues/2) |
| Skeletal animation performances (original clips) | Player's own installation | unverified — do not use in production | Rig playback, #1 | deferred | [#1](https://github.com/4cecoder/forest-blood/issues/1) |
| Distinctive models / costumes (named characters) | Player's own installation | unverified — do not use in production | Characters, #1–#5 | deferred | [#1](https://github.com/4cecoder/forest-blood/issues/1) |

### Opening (#6)

| Asset | Source | Permission | Intended use | Decision | Engine issue |
| --- | --- | --- | --- | --- | --- |
| Timmy (likeness / model) | Player's own installation | unverified — do not use in production | Opening scene, #6 | deferred | [#6](https://github.com/4cecoder/forest-blood/issues/6) |
| Passengers (likenesses / models) | Player's own installation | unverified — do not use in production | Opening scene, #6 | deferred | [#6](https://github.com/4cecoder/forest-blood/issues/6) |
| Man who carries Timmy away | Player's own installation | unverified — do not use in production | Opening scene, #6 | deferred | [#6](https://github.com/4cecoder/forest-blood/issues/6) |
| Book / survival-guide artwork | Player's own installation | unverified — do not use in production | Opening / story, #6 / #15 | deferred | [#6](https://github.com/4cecoder/forest-blood/issues/6) |
| Staged action and camera choreography | Player's own installation | unverified — do not use in production | Scene playback, #6 | deferred | [#6](https://github.com/4cecoder/forest-blood/issues/6) |
| Dialogue and recordings (audio) | Player's own installation | unverified — do not use in production | Timed audio cues, #6 | deferred | [#6](https://github.com/4cecoder/forest-blood/issues/6) |
| Storm and lighting sequence | Player's own installation | unverified — do not use in production | Weather / lighting, #6 / #13 | deferred | [#6](https://github.com/4cecoder/forest-blood/issues/6) |

### Environment (#7)

| Asset | Source | Permission | Intended use | Decision | Engine issue |
| --- | --- | --- | --- | --- | --- |
| Vegetation artwork / models | Player's own installation | unverified — do not use in production | Trees / plants, #7 | deferred | [#7](https://github.com/4cecoder/forest-blood/issues/7) |
| Log models / recorded effects | Player's own installation | unverified — do not use in production | Logs, #7 | deferred | [#7](https://github.com/4cecoder/forest-blood/issues/7) |

Simulation, damage, persistence and generic effects remain in
[#7](https://github.com/4cecoder/forest-blood/issues/7) — only exact source
artwork, models and recorded effects are deferred here.

## Sections

- **Characters / equipment:** exact named likenesses, distinctive models,
  costumes, item artwork and matching original animation performances
  ([issues #1–#5](https://github.com/4cecoder/forest-blood/issues/1)).
- **Opening:** Timmy, the passengers and the man who carries him away, book
  artwork, staged action and camera choreography, dialogue, recordings and
  the precise storm and lighting sequence
  ([issue #6](https://github.com/4cecoder/forest-blood/issues/6)).
- **Environment:** exact source artwork, models and recorded effects for
  vegetation and logs ([issue #7](https://github.com/4cecoder/forest-blood/issues/7)).

## Future asset intake checklist

- [ ] Record source (installation build / original design / third party).
- [ ] Record permission: holder, scope, expiry — or mark
      `unverified — do not use in production`.
- [ ] Record intended use and linked engine issue (#1–#7).
- [ ] Decide: `use`, `original-replacement`, or `deferred`.
- [ ] Keep supplied source material outside the repository; commit only this
      Markdown registry, never game files, recordings or decompiler output.
- [ ] Re-verify before production use; a `deferred` row blocks production use.

*The Forest is a trademark of Endnight Games. This project is an unofficial fan
project, not made, endorsed or supported by Endnight Games.*
