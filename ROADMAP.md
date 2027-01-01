# Roadmap

Five steps, each of which can be played when it's done. There are no dates: a step is finished when its checks pass. Progress is on the
[milestones](https://github.com/4cecoder/forest-blood/milestones), and the state of each system in [docs/GAPS.md](docs/GAPS.md).

| Step | You can | Finished when |
| --- | --- | --- |
| 1. Solid ground | play, save and come back without surprises | memory, loading and frame time have limits that a test holds; leaks are zero; saves of older versions open; each finished system has a scenario |
| 2. Wood and shelter | live on the island alone: fell, carry, build, cook, sleep | a script fells a tree, builds a cabin on a slope, lights a fire, sleeps, saves and finds it all again |
| 3. Alive | see your own hands, Timmy, animals and enemies | the opening plays with its people; an animal can be hunted; an enemy can be met, fought and escaped |
| 4. The whole island | go down into the caves, through storms, to the end | the story can be played from the crash to an ending |
| 5. Together | play with others, on more systems | two players share a game; Windows or macOS opens a window |

**Order inside a step:** what others wait for comes first. In step 3 that is issue 1, skinned bodies, which five others need.
Steps 1 and 2 need no bodies, so they can go on beside step 3.

## How work is planned

1. **An issue for each gap,** with what is known, where the code goes and a "Done when" that a test can check.
2. **Small enough for one system and one pull request.** Split what isn't.
3. **A milestone for each step,** and the label `in progress` while somebody is on it.
4. **Found on the way?** Open an issue, and stay with your own.
5. **Finished** means: tests, the play-through, a line in [CHANGELOG.md](CHANGELOG.md), and docs/GAPS.md up to date.

## Not planned

Copying game files into the repository, running the original's own code, and working with its official servers.
