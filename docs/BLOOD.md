# Writing good Blood

For Blood 0.0.28, the version named in `workspace.blood`. The language is young and changes without keeping old code working, so its own guide
(`blood guide`, and `~/.blood/default/share/skill`) comes before anything you remember, or an AI does.

## Habits

- **Test beside the rule.** Write `test "..." { }` in the same file, and say in its name what must be true.
- **Make wrong states impossible.** An `enum` with data beats three flags that can disagree. Use `match` and name every case.
- **A missing thing is an `Option`, a failed thing is a `fails`.** Pass failures on with `?`. Use `??` only where the other value is truly right, since it hides the reason.
- **Don't index what came from a file.** `v[i]` past the end stops the program. Check the length, or use `get`, which can fail.
- **Ask for little in `needs { }`.** A function that needs no files and no clock can be tested without either.
- **Limit every package with `caps`.** Here `forest.rules` needs none.
- **Write the type of a bare number:** `let n:u64 = 0`. Checked arithmetic stops on overflow; use `@overflow(wrap)` only for hashes and random numbers.
- **Borrow by default.** Pass `mut` when you change something, `move` when you hand it over. Clone when it must outlive its owner, and not in an inner loop.
- **Reuse buffers in what runs each frame:** `clear()` instead of a new list.
- **Free what Blood can't see.** Textures, buffers and handles of C libraries need an owner that frees them, with `defer` where the scope is short.
- **Maths that must be the same everywhere** comes from `be.core`, not the system's library.
- **C calls stay at the edge,** in `viewer`, behind a small Blood function with plain types.

## Things that caught us

| You see | Because |
| --- | --- |
| `duplicate_definition` | all files of a package share one namespace; put the system's word in the name |
| a closure can't be stored | one that captures can only be passed straight into a call |
| `view_escapes` | a view into something that ends here; clone the text or number |
| `no impl of std.Eq` | add `Eq` to the type's one `@derive`, or compare what matters |
| expected `Vec<T>`, found `[T; 3]` | write the type: `let xs:Vec<T> = [...]` |
| the live window opens the game again after a push | a kept struct changed; see [LIVE.md](LIVE.md) |

## The loop

1. Write a failing test, then the code.
2. Run `tools/play check`.
3. With the live window open, run `tools/play live push` and try it.

Read the first error only: later ones often follow from it.
