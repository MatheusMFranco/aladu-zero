<p align="center">
  <img src="docs/media/logo-crt.gif" alt="Aladu Zero 标志" width="420">
</p>

<p align="center">
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.md">English</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.pl.md">Polski</a> ·
  <a href="README.pt-BR.md">Português</a> ·
  <a href="README.ru.md">Русский</a> ·
  <b>简体中文</b>
</p>

# aladu-zero

一款 Atari 2600 自制游戏（使用 F4 分页切换的 32K 卡带），支持 NTSC、PAL、PAL60、PAL-N 和 SECAM 电视。

阿拉杜（Aladu）是一只沉默寡言的狗，围着红围巾，他一路向西前往翁布拉尔（Umbral），去面对死神。故事模式是一击即死的 Roguelite，有 10 个守护幽灵，打败它们就能夺取它们的力量；对战模式是在随机生成的塔上进行的双人对决。

## 西行之路

每一局都会用手绘的房间拼出一张新地图。攀爬、跳跃、斩杀游荡的灵体，一路前进：只要被击中一次，阿拉杜就会化为沙土崩散，这一局从头再来。

<p align="center">
  <img src="docs/media/explore.gif" alt="阿拉杜攀上平台并斩杀灵体" width="480">
</p>

## 十个幽灵，十种力量

每个守护幽灵都掌握一种力量。打败它，你的围巾就会染上它的颜色，并获得它的力量。

<p align="center">
  <img src="docs/media/guardian.gif" alt="阿拉杜打败守护幽灵并获得新围巾" width="480">
</p>

随时切换围巾：剑、恶魔的火球、骚灵投掷的物体、妖怪的闪电、鬼（Oni）的冲刺、雷兽的加速、天使的飞行，以及在打败所有幽灵并且灵力条满格时可用的终极攻击。

<p align="center">
  <img src="docs/media/powers.gif" alt="幽灵力量与终极攻击的合集" width="480">
</p>

## 对战

两名玩家在随机生成的塔上竞相攀登、一决高下。只要一击，对手就会化为沙土，你得一分。

<p align="center">
  <img src="docs/media/versus.gif" alt="两名玩家攀登对战塔并展开决斗" width="480">
</p>

## 下载

在 [Releases](https://github.com/MatheusMFranco/aladu-zero/releases) 页面下载最新的 ROM，用任意 Atari 2600 或 Atari 7800 模拟器打开即可。每个版本的改动见 [CHANGELOG.md](CHANGELOG.md)（英文）。每个下载文件都是一个 `.zip`，里面有一个按 GoodTools 风格命名的 ROM，例如 `Aladu Zero (V1.0.0) (PAL) [!].bin`，其中 `[!]` 表示经过验证的完好转储。模拟器可以直接打开 `.zip`；用于烧录卡时请先解压。请根据你的电视选择文件：

| 标记 | 电视制式 | 地区 |
|---|---|---|
| 无 | NTSC，60 Hz | 北美、日本、大多数模拟器 |
| `(PAL-M)` | PAL-M，60 Hz（与 NTSC 相同的 ROM） | 巴西 |
| `(PAL)` | PAL B、G、D、K、I 和 H，50 Hz | 欧洲、澳大利亚、亚洲和非洲大部分地区 |
| `(PAL60)` | 60 Hz 的 PAL 色彩 | 接在支持 60 Hz 的电视上的 PAL 主机 |
| `(PAL-N)` | PAL-N，50 Hz | 阿根廷、乌拉圭、巴拉圭 |
| `(SECAM)` | SECAM，50 Hz，8 色 | 法国、东欧 |

PAL-B 和 PAL-G（以及 D、K、I、H）只在无线电信号上有区别，所以一个 PAL ROM 就能通用。巴西的主机是装有 PAL-M 色彩板的 NTSC 机器，许多阿根廷主机也是如此：如果 PAL-N 文件的画面上下滚动，请改用 NTSC 文件。50 Hz 版本以每秒 50 帧运行，因此游戏会慢约 17%。SECAM 电视只能显示 8 种颜色，所以该版本使用最接近的颜色。有些模拟器会根据文件名选择正确的电视制式；其他模拟器请在设置中选择。

## 构建

需要 [DASM](https://dasm-assembler.github.io/) 2.20.18 和 Python 3。

* Windows：`.\build.ps1`，或用 `.\build.ps1 -Run` 在构建后用模拟器打开 ROM。
* Linux / macOS：`tools/build.sh`，或用 `tools/build.sh --run` 在构建后用模拟器打开 ROM。

两者都会生成 `build/aladu.bin`（NTSC）。要生成其他电视制式，传入 `PAL`、`PAL60`、`PALN` 或 `SECAM`：`.\build.ps1 -Tv PAL` 或 `tools/build.sh PAL` 会生成 `build/aladu-pal.bin`。它们会在 `PATH` 中查找 `dasm`；要使用其他路径，请设置环境变量 `DASM`。要打开 ROM，请把 `EMULATOR` 设为你的 Atari 2600 模拟器的路径。只存在于你本机的路径也可以写进仓库根目录下的文件，Git 会忽略这些文件：Windows 用 `build.local.ps1`，Linux 和 macOS 用 `build.local.sh`。

Windows（`build.local.ps1`）：

```powershell
$dasm     = 'C:\tools\dasm\dasm.exe'
$emulator = 'C:\tools\emulator\emulator.exe'
```

Linux（`build.local.sh`）：

```bash
dasm="$HOME/tools/dasm/dasm"
emulator="$HOME/tools/emulator/emulator"
```

macOS（`build.local.sh`）：

```bash
dasm="$HOME/tools/dasm/dasm"
emulator="/Applications/Emulator.app/Contents/MacOS/Emulator"
```

## 发布

每次 push 和 pull request 时，GitHub Actions 都会为每种电视制式构建一个 ROM，并在模拟器中对每个 ROM 运行快速测试。在 `main` 上，当 `CHANGELOG.md` 出现新版本（`## [X.Y.Z] - date`）时，它会发布 `vX.Y.Z` 版本，附带所有 ROM 和该版本的说明。

游戏设计文档见 [Wiki](https://github.com/MatheusMFranco/aladu-zero/wiki)，各项决策及其理由见 [docs/ADR.md](docs/ADR.md)（均为英文）。

## 许可

只有本仓库中的 Atari 2600 试玩版是免费的。你可以分享它，也可以制作它的移植版、改版（hack）以及 Aladu 的同人游戏，但不得出售，也不得以任何方式借此获利。请注明出自 Aladu Zero，明确说明你的作品是非官方的，并以相同的条款分享。以上内容均不适用于在官方商店销售的商业版。完整条款见 [LICENSE](LICENSE)（英文）。
