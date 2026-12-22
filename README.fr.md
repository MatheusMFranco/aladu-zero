<p align="center">
  <img src="docs/media/logo-crt.gif" alt="Logo d'Aladu Zero" width="420">
</p>

<p align="center">
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.md">English</a> ·
  <a href="README.es.md">Español</a> ·
  <b>Français</b> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.pl.md">Polski</a> ·
  <a href="README.pt-BR.md">Português</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh-CN.md">简体中文</a>
</p>

# aladu-zero

Un jeu homebrew pour Atari 2600 (cartouche de 32K avec bankswitching F4), conçu pour les
téléviseurs NTSC, PAL, PAL60, PAL-N et SECAM.

Aladu, un chien silencieux à l'écharpe rouge, voyage vers l'ouest jusqu'à l'Umbral pour
affronter la Mort. Le mode histoire est un roguelite où un seul coup tue, avec 10 fantômes
gardiens dont vous prenez les pouvoirs ; le mode versus est un duel à deux joueurs sur une
tour aléatoire.

## La route de l'ouest

Chaque partie crée une nouvelle carte à partir de salles dessinées à la main. Grimpez,
sautez, tranchez les esprits errants et continuez : un seul coup et Aladu s'effrite en
sable, et la partie recommence.

<p align="center">
  <img src="docs/media/explore.gif" alt="Aladu grimpant sur des plateformes et tranchant des esprits" width="480">
</p>

## Dix fantômes, dix pouvoirs

Chaque fantôme gardien détient un pouvoir. Battez-le et votre écharpe prend sa couleur, et
son pouvoir.

<p align="center">
  <img src="docs/media/guardian.gif" alt="Aladu battant un fantôme gardien et gagnant une nouvelle écharpe" width="480">
</p>

Changez d'écharpe à la volée : l'épée, la boule de feu du Démon, les objets lancés par le
Poltergeist, la foudre du Yokai, le dash de l'Oni, le boost du Raiju, le vol de l'Ange et,
une fois tous les fantômes battus et la barre spirituelle pleine, l'attaque ultime.

<p align="center">
  <img src="docs/media/powers.gif" alt="Un montage des pouvoirs des fantômes et de l'attaque ultime" width="480">
</p>

## Versus

Deux joueurs grimpent à toute vitesse une tour aléatoire et s'affrontent. Un seul coup
change l'adversaire en sable et rapporte un point.

<p align="center">
  <img src="docs/media/versus.gif" alt="Deux joueurs grimpant la tour du versus et s'affrontant en duel" width="480">
</p>

## Téléchargement

Téléchargez la dernière ROM sur la page
[Releases](https://github.com/MatheusMFranco/aladu-zero/releases) et ouvrez-la dans
n'importe quel émulateur Atari 2600 ou Atari 7800. Les changements de chaque version sont
dans [CHANGELOG.md](CHANGELOG.md) (en anglais). Chaque téléchargement est un `.zip`
contenant une ROM, nommée à la manière de GoodTools, par exemple `Aladu Zero (V1.0.0)
(PAL) [!].bin`, où `[!]` signale un dump vérifié. Les émulateurs ouvrent le `.zip`
directement ; pour une cartouche flash, décompressez-le d'abord. Choisissez le fichier
pour votre téléviseur :

| Étiquette | Norme TV | Où |
|---|---|---|
| aucune | NTSC, 60 Hz | Amérique du Nord, Japon, la plupart des émulateurs |
| `(PAL-M)` | PAL-M, 60 Hz (même ROM que NTSC) | Brésil |
| `(PAL)` | PAL B, G, D, K, I et H, 50 Hz | Europe, Australie, la majeure partie de l'Asie et de l'Afrique |
| `(PAL60)` | Couleurs PAL en 60 Hz | Consoles PAL sur des téléviseurs qui acceptent le 60 Hz |
| `(PAL-N)` | PAL-N, 50 Hz | Argentine, Uruguay, Paraguay |
| `(SECAM)` | SECAM, 50 Hz, 8 couleurs | France, Europe de l'Est |

Le PAL-B et le PAL-G (et D, K, I, H) ne diffèrent que par le signal radio, donc une seule
ROM PAL les couvre tous. Les consoles brésiliennes sont des machines NTSC avec une carte
couleur PAL-M, comme beaucoup de consoles argentines : si l'image du fichier PAL-N défile
verticalement, utilisez le fichier NTSC. Les versions 50 Hz tournent à 50 images par
seconde, donc le jeu y est environ 17 % plus lent. Les téléviseurs SECAM n'affichent que 8
couleurs, donc cette version utilise les plus proches. Certains émulateurs choisissent la
bonne norme TV d'après le nom du fichier ; dans les autres, choisissez-la dans les
réglages.

## Compilation

Nécessite [DASM](https://dasm-assembler.github.io/) 2.20.18 et Python 3.

* Windows : `.\build.ps1`, ou `.\build.ps1 -Run` pour ouvrir ensuite la ROM dans un
  émulateur.
* Linux / macOS : `tools/build.sh`, ou `tools/build.sh --run` pour ouvrir ensuite la ROM
  dans un émulateur.

Les deux produisent `build/aladu.bin` (NTSC). Pour une autre norme TV, passez `PAL`,
`PAL60`, `PALN` ou `SECAM` : `.\build.ps1 -Tv PAL` ou `tools/build.sh PAL` produit
`build/aladu-pal.bin`. Ils cherchent `dasm` dans le `PATH` ; pour utiliser un autre
chemin, définissez la variable d'environnement `DASM`. Pour ouvrir la ROM, donnez à
`EMULATOR` le chemin de votre émulateur Atari 2600. Les chemins qui n'existent que sur
votre machine peuvent aussi aller dans un fichier à la racine du dépôt, que Git ignore :
`build.local.ps1` sous Windows et `build.local.sh` sous Linux et macOS.

Windows, `build.local.ps1` :

```powershell
$dasm     = 'C:\tools\dasm\dasm.exe'
$emulator = 'C:\tools\emulator\emulator.exe'
```

Linux, `build.local.sh` :

```bash
dasm="$HOME/tools/dasm/dasm"
emulator="$HOME/tools/emulator/emulator"
```

macOS, `build.local.sh` :

```bash
dasm="$HOME/tools/dasm/dasm"
emulator="/Applications/Emulator.app/Contents/MacOS/Emulator"
```

## Versions publiées

GitHub Actions compile une ROM par norme TV et lance un test rapide dans le simulateur sur
chacune, à chaque push et pull request. Sur `main`, quand `CHANGELOG.md` contient une
nouvelle version (`## [X.Y.Z] - date`), il publie la release `vX.Y.Z` avec toutes les ROM
et les notes de cette version.

Le document de conception du jeu se trouve dans le
[wiki](https://github.com/MatheusMFranco/aladu-zero/wiki), et les décisions et leurs
raisons dans [docs/ADR.md](docs/ADR.md), tous deux en anglais.

## Licence

Seule la démo pour Atari 2600 de ce dépôt est gratuite. Vous pouvez la partager et faire
des portages, des hacks et des fangames d'Aladu, à condition de ne pas les vendre ni d'en
tirer de l'argent de quelque façon que ce soit. Citez Aladu Zero, indiquez clairement que
votre travail n'est pas officiel et partagez-le aux mêmes conditions. Rien de tout cela ne
s'applique à l'édition commerciale vendue dans les boutiques officielles. Le texte complet
se trouve dans [LICENSE](LICENSE), en anglais.
