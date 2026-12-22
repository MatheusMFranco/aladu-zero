<p align="center">
  <img src="docs/media/logo-crt.gif" alt="Aladu Zero のロゴ" width="420">
</p>

<p align="center">
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.md">English</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.ko.md">한국어</a> ·
  <b>日本語</b> ·
  <a href="README.pl.md">Polski</a> ·
  <a href="README.pt-BR.md">Português</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh-CN.md">简体中文</a>
</p>

# aladu-zero

Atari 2600 用のホームブリューゲームです（F4 バンク切り替えの 32K カートリッジ）。NTSC、PAL、PAL60、PAL-N、SECAM のテレビに対応しています。

赤いマフラーを巻いた無口な犬、アラドゥ（Aladu）は、死神と対決するため西のウンブラル（Umbral）へと旅立ちます。ストーリーモードは一撃で倒れるローグライトで、10 体の守護霊を倒してその力を手に入れます。バーサスモードは、ランダムな塔で戦う 2 人対戦です。

## 西への道

プレイのたびに、手描きの部屋から新しいマップが作られます。登って、跳んで、さまよう霊を斬りながら進みましょう。一撃でアラドゥは砂になって崩れ、最初からやり直しです。

<p align="center">
  <img src="docs/media/explore.gif" alt="足場を登り、霊を斬るアラドゥ" width="480">
</p>

## 10 体の霊、10 の力

守護霊はそれぞれ一つの力を持っています。倒せばマフラーがその色に変わり、その力も手に入ります。

<p align="center">
  <img src="docs/media/guardian.gif" alt="守護霊を倒して新しいマフラーを手に入れるアラドゥ" width="480">
</p>

マフラーはその場で切り替えられます。剣、デーモンの火球、ポルターガイストが投げる物体、妖怪の雷、鬼のダッシュ、雷獣のブースト、天使の飛行、そしてすべての霊を倒し、霊力ゲージが満タンのときは必殺技。

<p align="center">
  <img src="docs/media/powers.gif" alt="霊の力と必殺技のモンタージュ" width="480">
</p>

## バーサス

2 人のプレイヤーがランダムな塔を駆け上がって戦います。一撃で相手は砂になり、1 ポイント獲得です。

<p align="center">
  <img src="docs/media/versus.gif" alt="バーサスの塔を登りながら決闘する 2 人のプレイヤー" width="480">
</p>

## ダウンロード

[Releases](https://github.com/MatheusMFranco/aladu-zero/releases) ページから最新の ROM をダウンロードし、Atari 2600 か Atari 7800 のエミュレーターで開いてください（どのエミュレーターでも動きます）。各バージョンの変更点は [CHANGELOG.md](CHANGELOG.md)（英語）にあります。ダウンロードできるのは ROM が 1 つ入った `.zip` で、中の ROM は GoodTools 式の名前です（例：`Aladu Zero (V1.0.0) (PAL) [!].bin`。`[!]` は検証済みの正しいダンプを表します）。エミュレーターは `.zip` をそのまま開けます。フラッシュカートリッジで使う場合は、先に展開してください。お使いのテレビに合うファイルを選んでください。

| タグ | テレビ方式 | 地域 |
|---|---|---|
| なし | NTSC、60 Hz | 北米、日本、ほとんどのエミュレーター |
| `(PAL-M)` | PAL-M、60 Hz（NTSC と同じ ROM） | ブラジル |
| `(PAL)` | PAL B、G、D、K、I、H、50 Hz | ヨーロッパ、オーストラリア、アジアとアフリカの大部分 |
| `(PAL60)` | 60 Hz の PAL カラー | 60 Hz に対応したテレビにつないだ PAL 本体 |
| `(PAL-N)` | PAL-N、50 Hz | アルゼンチン、ウルグアイ、パラグアイ |
| `(SECAM)` | SECAM、50 Hz、8 色 | フランス、東ヨーロッパ |

PAL-B と PAL-G（および D、K、I、H）の違いは電波の信号だけなので、PAL の ROM 一つですべてに対応します。ブラジルの本体は PAL-M のカラー基板を積んだ NTSC 機で、アルゼンチンの本体の多くも同じです。PAL-N のファイルで画面が縦に流れる場合は、NTSC のファイルを使ってください。50 Hz 版は毎秒 50 フレームで動くため、ゲームは約 17% 遅くなります。SECAM のテレビは 8 色しか表示できないので、その版では最も近い色を使います。ファイル名から正しいテレビ方式を選ぶエミュレーターもあります。そうでない場合は設定で選んでください。

## ビルド

[DASM](https://dasm-assembler.github.io/) 2.20.18 と Python 3 が必要です。

* Windows：`.\build.ps1`。ビルド後にエミュレーターで ROM を開くなら `.\build.ps1 -Run`。
* Linux / macOS：`tools/build.sh`。ビルド後にエミュレーターで ROM を開くなら `tools/build.sh --run`。

どちらも `build/aladu.bin`（NTSC）を出力します。別のテレビ方式にするには `PAL`、`PAL60`、`PALN`、`SECAM` のいずれかを渡します。`.\build.ps1 -Tv PAL` または `tools/build.sh PAL` で `build/aladu-pal.bin` が出力されます。`dasm` は `PATH` から探します。別のパスを使う場合は環境変数 `DASM` を設定してください。ROM を開くには、環境変数 `EMULATOR` に Atari 2600 エミュレーターのパスを設定します。自分のマシンにしかないパスは、リポジトリの直下に置いたファイルにも書けます。Windows では `build.local.ps1`、Linux と macOS では `build.local.sh` です。これらのファイルは Git が無視します。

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

## リリース

push と pull request のたびに、GitHub Actions がテレビ方式ごとに ROM を 1 つずつビルドし、それぞれシミュレーターで簡単なテストを実行します。`main` では、`CHANGELOG.md` に新しいバージョン（`## [X.Y.Z] - date`）が追加されると、すべての ROM とそのバージョンのノートを添えてリリース `vX.Y.Z` を公開します。

ゲームデザインドキュメントは [Wiki](https://github.com/MatheusMFranco/aladu-zero/wiki)、決定事項とその理由は [docs/ADR.md](docs/ADR.md) にあります（どちらも英語）。

## ライセンス

無料なのは、このリポジトリにある Atari 2600 用の体験版だけです。体験版は配布でき、移植版や改造版（ハック）、Aladu のファンゲームも作れます。ただし、販売したり、どんな形でもお金を得たりしてはいけません。Aladu Zero のクレジットを記載し、非公式の作品であることをはっきり示し、同じ条件で公開してください。公式ストアで販売される製品版には、これらは一切適用されません。全文は [LICENSE](LICENSE) にあります（英語）。
