<p align="center">
  <img src="docs/media/logo-crt.gif" alt="Logo von Aladu Zero" width="420">
</p>

<p align="center">
  <b>Deutsch</b> ·
  <a href="README.md">English</a> ·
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

Ein Homebrew-Spiel für den Atari 2600 (32K-Modul mit F4-Bankswitching), gebaut für NTSC-,
PAL-, PAL60-, PAL-N- und SECAM-Fernseher.

Aladu, ein schweigsamer Hund mit rotem Schal, reist nach Westen bis ins Umbral, um sich
dem Tod zu stellen. Der Story-Modus ist ein Roguelite, in dem ein einziger Treffer tötet,
mit 10 Wächtergeistern, deren Kräfte du übernimmst; der Versus-Modus ist ein Duell für
zwei Spieler auf einem zufälligen Turm.

## Der Weg nach Westen

Jeder Durchlauf baut eine neue Karte aus handgezeichneten Räumen. Klettere, springe,
schlage die umherirrenden Geister und mach weiter: Ein Treffer, und Aladu zerfällt zu
Sand, und der Durchlauf beginnt von vorn.

<p align="center">
  <img src="docs/media/explore.gif" alt="Aladu klettert über Plattformen und schlägt Geister" width="480">
</p>

## Zehn Geister, zehn Kräfte

Jeder Wächtergeist trägt eine Kraft in sich. Besiege ihn, und dein Schal nimmt seine Farbe
an, und seine Kraft.

<p align="center">
  <img src="docs/media/guardian.gif" alt="Aladu besiegt einen Wächtergeist und bekommt einen neuen Schal" width="480">
</p>

Wechsle den Schal im Handumdrehen: das Schwert, den Feuerball des Dämons, die Gegenstände,
die der Poltergeist wirft, den Blitz des Yokai, den Dash des Oni, den Boost des Raiju, den
Flug des Engels und, wenn alle Geister besiegt sind und die Geisterleiste voll ist, den
ultimativen Angriff.

<p align="center">
  <img src="docs/media/powers.gif" alt="Ein Zusammenschnitt der Geisterkräfte und des ultimativen Angriffs" width="480">
</p>

## Versus

Zwei Spieler rennen einen zufälligen Turm hinauf und kämpfen es aus. Ein einziger Treffer
verwandelt den Gegner in Sand und bringt einen Punkt.

<p align="center">
  <img src="docs/media/versus.gif" alt="Zwei Spieler klettern den Versus-Turm hinauf und duellieren sich" width="480">
</p>

## Download

Lade die neueste ROM von der Seite
[Releases](https://github.com/MatheusMFranco/aladu-zero/releases) herunter und öffne sie
in einem beliebigen Emulator für Atari 2600 oder Atari 7800. Was sich in jeder Version
geändert hat, steht in [CHANGELOG.md](CHANGELOG.md) (auf Englisch). Jeder Download ist
eine `.zip` mit einer ROM, benannt nach GoodTools-Art, etwa `Aladu Zero (V1.0.0) (PAL)
[!].bin`, wobei `[!]` einen geprüften Dump kennzeichnet. Emulatoren öffnen die `.zip`
direkt; für ein Flash-Modul entpacke sie vorher. Wähle die Datei für deinen Fernseher:

| Kennung | Fernsehnorm | Wo |
|---|---|---|
| keine | NTSC, 60 Hz | Nordamerika, Japan, die meisten Emulatoren |
| `(PAL-M)` | PAL-M, 60 Hz (dieselbe ROM wie NTSC) | Brasilien |
| `(PAL)` | PAL B, G, D, K, I und H, 50 Hz | Europa, Australien, große Teile Asiens und Afrikas |
| `(PAL60)` | PAL-Farben mit 60 Hz | PAL-Konsolen an Fernsehern, die 60 Hz können |
| `(PAL-N)` | PAL-N, 50 Hz | Argentinien, Uruguay, Paraguay |
| `(SECAM)` | SECAM, 50 Hz, 8 Farben | Frankreich, Osteuropa |

PAL-B und PAL-G (und D, K, I, H) unterscheiden sich nur im Funksignal, deshalb deckt eine
PAL-ROM alle ab. Brasilianische Konsolen sind NTSC-Geräte mit einer PAL-M-Farbplatine,
viele argentinische ebenso: Wenn das Bild der PAL-N-Datei durchläuft, nimm die NTSC-Datei.
Die 50-Hz-Versionen laufen mit 50 Bildern pro Sekunde, das Spiel ist dort also etwa 17 %
langsamer. SECAM-Fernseher zeigen nur 8 Farben, deshalb nutzt diese Version die
ähnlichsten. Manche Emulatoren erkennen die richtige Fernsehnorm am Dateinamen; in anderen
wählst du sie in den Einstellungen.

## Bauen

Benötigt [DASM](https://dasm-assembler.github.io/) 2.20.18 und Python 3.

* Windows: `.\build.ps1`, oder `.\build.ps1 -Run`, um die ROM danach in einem Emulator zu
  öffnen.
* Linux / macOS: `tools/build.sh`, oder `tools/build.sh --run`, um die ROM danach in einem
  Emulator zu öffnen.

Beide schreiben `build/aladu.bin` (NTSC). Für eine andere Fernsehnorm gib `PAL`, `PAL60`,
`PALN` oder `SECAM` an: `.\build.ps1 -Tv PAL` oder `tools/build.sh PAL` schreibt
`build/aladu-pal.bin`. Sie suchen `dasm` im `PATH`; für einen anderen Pfad setze die
Umgebungsvariable `DASM`. Zum Öffnen der ROM setze `EMULATOR` auf den Pfad deines
Atari-2600-Emulators. Pfade, die es nur auf deinem Rechner gibt, können auch in eine Datei
im Hauptverzeichnis des Repositorys, die Git ignoriert: `build.local.ps1` unter Windows
und `build.local.sh` unter Linux und macOS.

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

GitHub Actions baut bei jedem Push und Pull Request eine ROM pro Fernsehnorm und führt mit
jeder einen kurzen Test im Simulator aus. Auf `main` veröffentlicht es, sobald
`CHANGELOG.md` eine neue Version hat (`## [X.Y.Z] - date`), das Release `vX.Y.Z` mit allen
ROMs und den Notizen dieser Version.

Das Designdokument des Spiels steht im
[Wiki](https://github.com/MatheusMFranco/aladu-zero/wiki), die Entscheidungen und ihre
Gründe in [docs/ADR.md](docs/ADR.md), beide auf Englisch.

## Lizenz

Nur die Demo für das Atari 2600 in diesem Repository ist kostenlos. Du darfst sie
weitergeben und Ports, Hacks und Fangames von Aladu machen, solange du sie nicht verkaufst
und auf keine Weise Geld damit verdienst. Nenne Aladu Zero als Quelle, mach klar, dass
deine Arbeit inoffiziell ist, und gib sie unter denselben Bedingungen weiter. Nichts davon
gilt für die kommerzielle Ausgabe, die in den offiziellen Shops verkauft wird. Der
vollständige Text steht in [LICENSE](LICENSE), auf Englisch.
