# Security

**Please don't write the details of a security fault in a public issue.** Report it privately: on this repository's page choose
**Security → Report a vulnerability**. Say what an attacker could do, how to make it happen, and the commit and system you saw it on. A short
file or script that shows it helps most, but never send the game's own files. Please leave time for a fix before telling others. Fixes go to
`main`; there are no older versions to mend.

## What counts

- A game file, save, settings or mod file that makes the program run code, or read or write what it shouldn't. The readers of Unity files take
  bytes from disk, so a damaged or hostile file must end in an error and never in anything else.
- Writing into the game's installation, or anywhere outside the save folder.
- A change to the build or to the checks on GitHub that could reach a contributor's machine.

A crash that needs you to break your own files is an ordinary bug: open an issue.

## Good to know

- The program doesn't use the network. It talks to your screen and sound server, and reads your Steam folder.
- It never runs the game's own code or libraries.
- Live coding (`tools/play live`) loads a shared library that you built from this folder. Don't point it at anybody else's.
- Pull requests are checked on GitHub's own machines, without secrets.
