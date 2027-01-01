# Use, port or write?

Ask in this order, and stop at the first yes.

1. **Is it in Blood already?** Look in `std`, then `blood pkg search WORD`, which works offline. Lists such as
   [awesome-blood](https://github.com/hashgraph-online/awesome-blood) and GitHub's topic `blood-lang` know more.
2. **Is there a good library with a small C interface that every Linux has?** Use it at the edge, as the window uses Xlib. Open it while running if the game can do without it, as sound does.
3. **Is there open code that does exactly this, under a licence that fits?** Port it.
4. **Is there a paper, a specification or a file format description?** Write it from that.
5. Otherwise, write it, small.

## When a library is right

| Take the library | Write or port it |
| --- | --- |
| wide and dull: archives, text formats, networking | small, or the heart of the game |
| hard to get right and dangerous to get wrong: cryptography, TLS | needs the same bits on every machine |
| looked after, tested, few dependencies of its own | you need a twentieth of it |
| you can say which version, and replace it later | it would spread through your types |

Blood's own cryptography and TLS packages say that nobody has audited them. Don't rest anything important on them yet.

Preview with `blood pkg add NAME --dry-run`, see which capabilities it asks for, and grant as few as possible. Before adding any project, look at its licence, its
last change, its open issues and its tests, and read the code that you will run.

## Licences

| Licence of the source | May it come in here? |
| --- | --- |
| MIT, BSD, Apache 2.0, zlib, CC0 | yes, with its notice in `licenses/` and a line in [credits](reference/credits.md) |
| MPL, LGPL | ask in an issue first |
| GPL, AGPL | no: this project is MIT |
| none given | no. Public isn't the same as free |
| leaked, or the original game's own code | never |

A translation into another language is still a copy in the eyes of the licence. So is code that an AI wrote while looking at the source.

## How to port

1. **Pin it.** Write down the repository and the commit.
2. **Record the truth first.** Run the original program on small inputs of your own, and keep its outputs as test data.
3. **Lift:** translate it closely, with the same order and the same names where they help. Improve nothing yet.
4. **Compare** with the recorded outputs, byte for byte, or within a limit that you write down.
5. **Shift:** now make it Blood. Errors become values, buffers get owners, flags become enums. The comparison stays green after each step.
6. **Cut** what nobody calls.
7. **Measure** before making it faster.
8. **Credit it** in the same commit.

Take the smallest part that works alone: a decoder, not the engine round it. If after an hour its types are spreading through your code, put a wall round it: bytes
in, plain structs out. Our sound shows this: the banks' layout follows FModBankParser, the decoder is written from the public Vorbis specification, and neither
knows about the other.

## Moving a whole code base

Keep the old one running, and move one part at a time behind a fixed border, with both answers compared. Begin with what has no dependencies (file readers, rules)
and end with the window and the main loop. Don't carry over code whose use nobody can name.
