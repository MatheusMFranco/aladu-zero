<p align="center">
  <img src="docs/media/logo-crt.gif" alt="Logo de Aladu Zero" width="420">
</p>

<p align="center">
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.md">English</a> ·
  <b>Español</b> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.pl.md">Polski</a> ·
  <a href="README.pt-BR.md">Português</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh-CN.md">简体中文</a>
</p>

# aladu-zero

Un juego homebrew para Atari 2600 (cartucho de 32K con bankswitching F4), hecho para
televisores NTSC, PAL, PAL60, PAL-N y SECAM.

Aladu, un perro silencioso con una bufanda roja, viaja al oeste, hasta el Umbral, para
enfrentarse a la Muerte. El modo historia es un roguelite en el que un solo golpe mata,
con 10 fantasmas guardianes cuyos poderes tomas; el modo versus es un duelo para dos
jugadores en una torre aleatoria.

## El camino al oeste

Cada partida arma un mapa nuevo con salas dibujadas a mano. Trepa, salta, corta a los
espíritus errantes y sigue adelante: un golpe y Aladu se deshace en arena, y la partida
vuelve a empezar.

<p align="center">
  <img src="docs/media/explore.gif" alt="Aladu trepando por plataformas y cortando espíritus" width="480">
</p>

## Diez fantasmas, diez poderes

Cada fantasma guardián guarda un poder. Derrótalo y tu bufanda toma su color, y su poder.

<p align="center">
  <img src="docs/media/guardian.gif" alt="Aladu derrotando a un fantasma guardián y ganando una bufanda nueva" width="480">
</p>

Cambia de bufanda al vuelo: la espada, la bola de fuego del Demonio, los objetos que lanza
el Poltergeist, el rayo del Yokai, el dash del Oni, el boost del Raiju, el vuelo del Ángel
y, con todos los fantasmas derrotados y la barra espiritual llena, el ataque definitivo.

<p align="center">
  <img src="docs/media/powers.gif" alt="Un montaje de los poderes de los fantasmas y del ataque definitivo" width="480">
</p>

## Versus

Dos jugadores suben a toda prisa una torre aleatoria y se enfrentan. Un solo golpe
convierte al rival en arena y suma un punto.

<p align="center">
  <img src="docs/media/versus.gif" alt="Dos jugadores subiendo la torre del versus y batiéndose en duelo" width="480">
</p>

## Descarga

Descarga la ROM más reciente desde la página de
[Releases](https://github.com/MatheusMFranco/aladu-zero/releases) y ábrela en cualquier
emulador de Atari 2600 o Atari 7800. Los cambios de cada versión están en
[CHANGELOG.md](CHANGELOG.md) (en inglés). Cada descarga es un `.zip` con una ROM dentro,
con el nombre al estilo GoodTools, como `Aladu Zero (V1.0.0) (PAL) [!].bin`, donde `[!]`
indica un volcado verificado. Los emuladores abren el `.zip` directamente; para un
cartucho flash, descomprímelo antes. Elige el archivo para tu televisor:

| Etiqueta | Norma de TV | Dónde |
|---|---|---|
| ninguna | NTSC, 60 Hz | Norteamérica, Japón, la mayoría de los emuladores |
| `(PAL-M)` | PAL-M, 60 Hz (la misma ROM que NTSC) | Brasil |
| `(PAL)` | PAL B, G, D, K, I y H, 50 Hz | Europa, Australia, la mayor parte de Asia y África |
| `(PAL60)` | Colores PAL a 60 Hz | Consolas PAL en televisores que aceptan 60 Hz |
| `(PAL-N)` | PAL-N, 50 Hz | Argentina, Uruguay, Paraguay |
| `(SECAM)` | SECAM, 50 Hz, 8 colores | Francia, Europa del Este |

PAL-B y PAL-G (y D, K, I, H) solo se diferencian en la señal de radio, así que una ROM PAL
sirve para todas. Las consolas brasileñas son máquinas NTSC con una placa de color PAL-M,
y también muchas argentinas: si la imagen del archivo PAL-N se desplaza hacia arriba o
hacia abajo, usa el NTSC. Las versiones de 50 Hz funcionan a 50 cuadros por segundo, así
que en ellas el juego va un 17% más lento. Los televisores SECAM muestran solo 8 colores,
así que esa versión usa los más parecidos. Algunos emuladores eligen la norma de TV
correcta por el nombre del archivo; en otros, elígela en la configuración.

## Compilar

Necesita [DASM](https://dasm-assembler.github.io/) 2.20.18 y Python 3.

* Windows: `.\build.ps1`, o `.\build.ps1 -Run` para abrir la ROM en un emulador al
  terminar.
* Linux / macOS: `tools/build.sh`, o `tools/build.sh --run` para abrir la ROM en un
  emulador al terminar.

Ambos generan `build/aladu.bin` (NTSC). Para otra norma de TV, pasa `PAL`, `PAL60`, `PALN`
o `SECAM`: `.\build.ps1 -Tv PAL` o `tools/build.sh PAL` genera `build/aladu-pal.bin`.
Buscan `dasm` en el `PATH`; para usar otra ruta, define la variable de entorno `DASM`.
Para abrir la ROM, define `EMULATOR` con la ruta de tu emulador de Atari 2600. Las rutas
que solo existen en tu máquina también pueden ir en un archivo en la raíz del repositorio,
que Git ignora: `build.local.ps1` en Windows y `build.local.sh` en Linux y macOS.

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

## Versiones publicadas

GitHub Actions compila una ROM por norma de TV y ejecuta una prueba rápida en el simulador
con cada una, en cada push y pull request. En `main`, cuando `CHANGELOG.md` tiene una
versión nueva (`## [X.Y.Z] - date`), publica la release `vX.Y.Z` con todas las ROM y las
notas de esa versión.

El documento de diseño del juego está en la
[wiki](https://github.com/MatheusMFranco/aladu-zero/wiki), y las decisiones y sus motivos,
en [docs/ADR.md](docs/ADR.md), ambos en inglés.

## Licencia

Solo la demo de Atari 2600 de este repositorio es gratuita. Puedes compartirla y hacer
ports, hacks y fangames de Aladu, siempre que no los vendas ni ganes dinero con ellos de
ninguna forma. Da crédito a Aladu Zero, deja claro que tu trabajo no es oficial y
compártelo con estas mismas condiciones. Nada de esto se aplica a la versión comercial que
se vende en las tiendas oficiales. El texto completo está en [LICENSE](LICENSE), en
inglés.
