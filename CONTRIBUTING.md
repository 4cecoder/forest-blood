# Contributing

Pick an [issue](https://github.com/4cecoder/forest-blood/issues), say in it that you're on it, and read [docs/WIRING.md](docs/WIRING.md): it shows how a
system is put together and joined to the game. Issues marked **in progress** have somebody on them already, so ask first.

The habits behind the code, the commands and the automation are in [docs/PRACTICES.md](docs/PRACTICES.md). [docs/BLOOD.md](docs/BLOOD.md) is about the language, and
[docs/PORTING.md](docs/PORTING.md) about when to use a library, port something or write it.

## What never goes in

- The game's files, or anything taken from them: models, pictures, screenshots, sounds, texts, decompiled code.
- Code under GPL or without a licence, or leaked code. Ports of MIT, BSD, Apache 2.0 or CC0 code are fine: put the licence in `licenses/` and a
  line in the README's credits.
- Your home folder, name, mail address or keys.

Facts are fine: a speed, a count, an object's name, a rule in your own words. Say where each came from, and mark a guess as a guess.

## Before a pull request

1. Tests first, in the same file as the rule. Plant a bug or two and see them fail.
2. `tools/play check` passes: types, lint, tests and the build.
3. `tools/play smoke` passes, if you have the game. Add steps that use what you built. Without the game, say so; somebody else will run it.
4. `tools/play leaks` passes, if the player can do your thing over and over.
5. One system a pull request. In shared files change single lines only.

By sending a change you agree that it is published under the [MIT licence](LICENSE).

Working with an AI agent is welcome. The same rules hold, and you answer for what it writes. Every `tools/play` command prints JSON, for that purpose.
