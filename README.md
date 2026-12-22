<p align="center">
  <img src="docs/media/logo-crt.gif" alt="Aladu Zero logo" width="420">
</p>

<p align="center">
  <a href="README.de.md">Deutsch</a> ·
  <b>English</b> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.pl.md">Polski</a> ·
  <a href="README.pt-BR.md">Português</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh-CN.md">简体中文</a>
</p>

# aladu-zero

An Atari 2600 homebrew game (32K cartridge with F4 bankswitching), built for NTSC, PAL,
PAL60, PAL-N and SECAM TVs.

Aladu, a silent dog with a red scarf, travels west to Umbral to face Death. Story mode is
a one-hit-kill roguelite with 10 guardian ghosts whose powers you take; versus mode is a
two-player duel on a random tower.

## The road west

Every run builds a new map from hand-drawn rooms. Climb, jump, slash the wandering
spirits and keep going: one hit and Aladu crumbles into sand, and the run starts over.

<p align="center">
  <img src="docs/media/explore.gif" alt="Aladu climbing platforms and slashing spirits" width="480">
</p>

## Ten ghosts, ten powers

Each guardian ghost holds a power. Beat it and your scarf takes its color, and its power.

<p align="center">
  <img src="docs/media/guardian.gif" alt="Aladu beating a guardian ghost and earning a new scarf" width="480">
</p>

Swap scarves on the fly: the sword, the Demon's fireball, the Poltergeist's thrown
objects, the Yokai's lightning, the Oni's dash, the Raiju's boost, the Angel's flight,
and, with every ghost beaten and a full spirit bar, the ultimate attack.

<p align="center">
  <img src="docs/media/powers.gif" alt="A montage of the ghost powers and the ultimate attack" width="480">
</p>

## Versus

Two players race up a random tower and fight it out. A single hit turns the rival into
sand and scores a point.

<p align="center">
  <img src="docs/media/versus.gif" alt="Two players climbing the versus tower and dueling" width="480">
</p>

## Download

Get the latest ROM from the
[Releases](https://github.com/MatheusMFranco/aladu-zero/releases) page and open it in any
Atari 2600 or Atari 7800 emulator. What changed in each version is in
[CHANGELOG.md](CHANGELOG.md). Each download is a `.zip` with one ROM inside, named the
GoodTools way, like `Aladu Zero (V1.0.0) (PAL) [!].bin`, where `[!]` marks a verified good
dump. Emulators open the `.zip` directly; for a flash cartridge, unzip it first. Pick the
file for your TV:

| Tag | TV standard | Where |
|---|---|---|
| none | NTSC, 60 Hz | North America, Japan, most emulators |
| `(PAL-M)` | PAL-M, 60 Hz (same ROM as NTSC) | Brazil |
| `(PAL)` | PAL B, G, D, K, I and H, 50 Hz | Europe, Australia, most of Asia and Africa |
| `(PAL60)` | PAL colors at 60 Hz | PAL consoles on TVs that accept 60 Hz |
| `(PAL-N)` | PAL-N, 50 Hz | Argentina, Uruguay, Paraguay |
| `(SECAM)` | SECAM, 50 Hz, 8 colors | France, Eastern Europe |

PAL-B and PAL-G (and D, K, I, H) only differ in the radio signal, so one PAL ROM covers
all of them. Brazilian consoles are NTSC machines with a PAL-M color board, and so are
many Argentine ones: if the PAL-N file rolls, use the NTSC one. The 50 Hz versions run at
50 frames per second, so the game is about 17% slower there. SECAM TVs show only 8 colors,
so that version uses the closest ones. Some emulators pick the right TV standard from the
file name; in others, choose it in the settings.

## Build

Needs [DASM](https://dasm-assembler.github.io/) 2.20.18 and Python 3.

* Windows: `.\build.ps1`, or `.\build.ps1 -Run` to open the ROM in an emulator afterwards.
* Linux / macOS: `tools/build.sh`, or `tools/build.sh --run` to open the ROM in an
  emulator afterwards.

Both write `build/aladu.bin` (NTSC). For another TV standard, pass `PAL`, `PAL60`, `PALN`
or `SECAM`: `.\build.ps1 -Tv PAL` or `tools/build.sh PAL` writes `build/aladu-pal.bin`.
They look for `dasm` on the `PATH`; to use another path, set the `DASM` environment
variable. To open the ROM, set `EMULATOR` to the path of your Atari 2600 emulator. Paths
that only exist on your machine can also go in a file at the root of the repository, which
Git ignores: `build.local.ps1` on Windows and `build.local.sh` on Linux and macOS.

Windows, `build.local.ps1`:

```powershell
$dasm     = 'C:\tools\dasm\dasm.exe'
$emulator = 'C:\tools\emulator\emulator.exe'
```

Linux, `build.local.sh`:

```bash
dasm="$HOME/tools/dasm/dasm"
emulator="$HOME/tools/emulator/emulator"
```

macOS, `build.local.sh`:

```bash
dasm="$HOME/tools/dasm/dasm"
emulator="/Applications/Emulator.app/Contents/MacOS/Emulator"
```

## Releases

GitHub Actions builds one ROM per TV standard and runs a quick simulator test on each,
on every push and pull request. On `main`, when `CHANGELOG.md` has a new version
(`## [X.Y.Z] - date`), it publishes the release `vX.Y.Z` with all the ROMs and that
version's notes.

The game design document is in the
[wiki](https://github.com/MatheusMFranco/aladu-zero/wiki), and the decisions and their
reasons are in [docs/ADR.md](docs/ADR.md).

## License

Only the Atari 2600 demo in this repository is free. You can share it and make ports,
hacks and fangames of Aladu, as long as you don't sell them or make money from them in any
way. Credit Aladu Zero, make it clear that your work is unofficial and share it under
these same terms. None of this applies to the commercial edition sold in official stores.
The full text is in [LICENSE](LICENSE).
