<p align="center">
  <img src="docs/media/logo-crt.gif" alt="Logo do Aladu Zero" width="420">
</p>

<p align="center">
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.md">English</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.pl.md">Polski</a> ·
  <b>Português</b> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh-CN.md">简体中文</a>
</p>

# aladu-zero

Um jogo homebrew de Atari 2600 (cartucho de 32K com bankswitching F4), feito para TVs
NTSC, PAL, PAL60, PAL-N e SECAM.

Aladu, um cachorro silencioso com um cachecol vermelho, viaja para o oeste até o Umbral
para enfrentar a Morte. O modo história é um roguelite em que um golpe mata, com 10
fantasmas guardiões cujos poderes você toma; o modo versus é um duelo para dois jogadores
numa torre sorteada.

## O caminho para o oeste

Cada corrida monta um mapa novo com salas desenhadas à mão. Suba, pule, corte as almas
penadas e siga em frente: um golpe e Aladu se desfaz em areia, e a corrida recomeça.

<p align="center">
  <img src="docs/media/explore.gif" alt="Aladu subindo plataformas e cortando almas penadas" width="480">
</p>

## Dez fantasmas, dez poderes

Cada fantasma guardião guarda um poder. Vença-o e seu cachecol ganha a cor dele, e o poder
dele.

<p align="center">
  <img src="docs/media/guardian.gif" alt="Aladu vencendo um fantasma guardião e ganhando um cachecol novo" width="480">
</p>

Troque de cachecol na hora: a espada, a bola de fogo do Demônio, os objetos que o
Poltergeist arremessa, o raio do Yokai, o dash do Oni, o boost do Raiju, o voo do Anjo e,
com todos os fantasmas vencidos e a barra espiritual cheia, o ataque supremo.

<p align="center">
  <img src="docs/media/powers.gif" alt="Uma montagem dos poderes dos fantasmas e do ataque supremo" width="480">
</p>

## Versus

Dois jogadores sobem correndo uma torre sorteada e se enfrentam. Um único golpe transforma
o rival em areia e vale um ponto.

<p align="center">
  <img src="docs/media/versus.gif" alt="Dois jogadores subindo a torre do versus e duelando" width="480">
</p>

## Download

Baixe a ROM mais recente na página de
[Releases](https://github.com/MatheusMFranco/aladu-zero/releases) e abra em qualquer
emulador de Atari 2600 ou Atari 7800. O que mudou em cada versão está no
[CHANGELOG.md](CHANGELOG.md) (em inglês). Cada download é um `.zip` com uma ROM dentro,
com nome no padrão GoodTools, como `Aladu Zero (V1.0.0) (PAL) [!].bin`, em que `[!]`
indica um dump verificado. Os emuladores abrem o `.zip` direto; para um cartucho flash,
descompacte antes. Escolha o arquivo da sua TV:

| Etiqueta | Padrão de TV | Onde |
|---|---|---|
| nenhuma | NTSC, 60 Hz | América do Norte, Japão, a maioria dos emuladores |
| `(PAL-M)` | PAL-M, 60 Hz (a mesma ROM da NTSC) | Brasil |
| `(PAL)` | PAL B, G, D, K, I e H, 50 Hz | Europa, Austrália, a maior parte da Ásia e da África |
| `(PAL60)` | Cores PAL a 60 Hz | Consoles PAL em TVs que aceitam 60 Hz |
| `(PAL-N)` | PAL-N, 50 Hz | Argentina, Uruguai, Paraguai |
| `(SECAM)` | SECAM, 50 Hz, 8 cores | França, Leste Europeu |

O PAL-B e o PAL-G (e D, K, I, H) só mudam no sinal de rádio, então uma ROM PAL serve para
todos. Os consoles brasileiros são máquinas NTSC com uma placa de cor PAL-M, e muitos
argentinos também: se a imagem do arquivo PAL-N rolar, use o NTSC. As versões de 50 Hz
rodam a 50 quadros por segundo, então nelas o jogo fica uns 17% mais lento. As TVs SECAM
mostram só 8 cores, então essa versão usa as mais próximas. Alguns emuladores escolhem o
padrão de TV certo pelo nome do arquivo; em outros, escolha nas configurações.

## Como montar

Precisa do [DASM](https://dasm-assembler.github.io/) 2.20.18 e do Python 3.

* Windows: `.\build.ps1`, ou `.\build.ps1 -Run` para abrir a ROM num emulador depois.
* Linux / macOS: `tools/build.sh`, ou `tools/build.sh --run` para abrir a ROM num emulador
  depois.

Os dois gravam `build/aladu.bin` (NTSC). Para outro padrão de TV, passe `PAL`, `PAL60`,
`PALN` ou `SECAM`: `.\build.ps1 -Tv PAL` ou `tools/build.sh PAL` grava
`build/aladu-pal.bin`. Eles procuram o `dasm` no `PATH`; para usar outro caminho, defina a
variável de ambiente `DASM`. Para abrir a ROM, defina `EMULATOR` com o caminho do seu
emulador de Atari 2600. Caminhos que só existem na sua máquina também podem ir num arquivo
na raiz do repositório, que o Git ignora: `build.local.ps1` no Windows e `build.local.sh`
no Linux e no macOS.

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

O GitHub Actions monta uma ROM por padrão de TV e roda um teste rápido no simulador em
cada uma, a cada push e pull request. Na `main`, quando o `CHANGELOG.md` ganha uma versão
nova (`## [X.Y.Z] - date`), ele publica o release `vX.Y.Z` com todas as ROMs e as notas
daquela versão.

O documento de design do jogo está na
[wiki](https://github.com/MatheusMFranco/aladu-zero/wiki), e as decisões e seus motivos
estão em [docs/ADR.md](docs/ADR.md), os dois em inglês.

## Licença

Só a demo de Atari 2600 deste repositório é gratuita. Você pode compartilhá-la e fazer
ports, hacks e fangames do Aladu, desde que não venda nem ganhe dinheiro com eles de
nenhuma forma. Dê o crédito ao Aladu Zero, deixe claro que o seu trabalho não é oficial e
compartilhe com estas mesmas condições. Nada disso vale para a versão comercial vendida
nas lojas oficiais. O texto completo está em [LICENSE](LICENSE), em inglês.
