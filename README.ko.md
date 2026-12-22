<p align="center">
  <img src="docs/media/logo-crt.gif" alt="Aladu Zero 로고" width="420">
</p>

<p align="center">
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.md">English</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.fr.md">Français</a> ·
  <b>한국어</b> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.pl.md">Polski</a> ·
  <a href="README.pt-BR.md">Português</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh-CN.md">简体中文</a>
</p>

# aladu-zero

Atari 2600용 홈브루 게임입니다(F4 뱅크 스위칭을 쓰는 32K 카트리지). NTSC, PAL, PAL60, PAL-N, SECAM TV를 지원합니다.

빨간 목도리를 두른 말 없는 개 알라두(Aladu)는 사신과 맞서기 위해 서쪽의 움브랄(Umbral)로 떠납니다. 스토리 모드는 한 번만 맞아도 끝나는 로그라이트로, 수호령 10명을 쓰러뜨리고 그 힘을 얻습니다. 대전 모드는 무작위로 만들어지는 탑에서 벌이는 2인 대결입니다.

## 서쪽으로 가는 길

플레이할 때마다 손으로 그린 방들로 새 지도가 만들어집니다. 오르고, 뛰고, 떠도는 영혼을 베며 나아가세요. 한 번만 맞아도 알라두는 모래가 되어 무너지고, 처음부터 다시 시작합니다.

<p align="center">
  <img src="docs/media/explore.gif" alt="발판을 오르며 영혼을 베는 알라두" width="480">
</p>

## 유령 10명, 힘 10가지

수호령은 저마다 하나의 힘을 지니고 있습니다. 쓰러뜨리면 목도리가 그 색으로 바뀌고, 그 힘도 얻습니다.

<p align="center">
  <img src="docs/media/guardian.gif" alt="수호령을 쓰러뜨리고 새 목도리를 얻는 알라두" width="480">
</p>

목도리는 언제든 바꿀 수 있습니다. 검, 데몬의 불덩이, 폴터가이스트가 던지는 물체, 요괴의 번개, 오니의 대시, 라이주의 부스트, 천사의 비행, 그리고 모든 유령을 쓰러뜨리고 영력 게이지가 가득 찼을 때 쓰는 필살기까지.

<p align="center">
  <img src="docs/media/powers.gif" alt="유령들의 힘과 필살기 모음" width="480">
</p>

## 대전

두 플레이어가 무작위 탑을 달려 올라가며 싸웁니다. 한 번만 맞히면 상대는 모래가 되고 1점을 얻습니다.

<p align="center">
  <img src="docs/media/versus.gif" alt="대전용 탑을 오르며 결투하는 두 플레이어" width="480">
</p>

## 다운로드

[Releases](https://github.com/MatheusMFranco/aladu-zero/releases) 페이지에서 최신 ROM을 받아 Atari 2600 또는 Atari 7800 에뮬레이터에서 여세요. 어떤 에뮬레이터든 됩니다. 버전별 변경 사항은 [CHANGELOG.md](CHANGELOG.md)(영어)에 있습니다. 내려받는 파일은 ROM이 하나 든 `.zip`이며, 안에 든 ROM의 이름은 GoodTools 방식을 따릅니다(예: `Aladu Zero (V1.0.0) (PAL) [!].bin`, `[!]`는 검증된 정상 덤프라는 뜻). 에뮬레이터는 `.zip`을 바로 열 수 있고, 플래시 카트리지에 넣을 때는 먼저 압축을 푸세요. 사용하는 TV에 맞는 파일을 고르세요.

| 태그 | TV 방식 | 지역 |
|---|---|---|
| 없음 | NTSC, 60 Hz | 북미, 일본, 대부분의 에뮬레이터 |
| `(PAL-M)` | PAL-M, 60 Hz(NTSC와 같은 ROM) | 브라질 |
| `(PAL)` | PAL B, G, D, K, I, H, 50 Hz | 유럽, 오스트레일리아, 아시아와 아프리카 대부분 |
| `(PAL60)` | 60 Hz의 PAL 색상 | 60 Hz를 지원하는 TV에 연결한 PAL 콘솔 |
| `(PAL-N)` | PAL-N, 50 Hz | 아르헨티나, 우루과이, 파라과이 |
| `(SECAM)` | SECAM, 50 Hz, 8색 | 프랑스, 동유럽 |

PAL-B와 PAL-G(그리고 D, K, I, H)는 전파 신호만 다르기 때문에 PAL ROM 하나로 모두 쓸 수 있습니다. 브라질 콘솔은 PAL-M 컬러 보드를 단 NTSC 기기이고, 아르헨티나 콘솔도 상당수가 그렇습니다. PAL-N 파일에서 화면이 위아래로 흐르면 NTSC 파일을 쓰세요. 50 Hz 버전은 초당 50프레임으로 돌아가므로 게임이 약 17% 느려집니다. SECAM TV는 8색만 표시하므로 그 버전은 가장 가까운 색을 씁니다. 파일 이름을 보고 알맞은 TV 방식을 고르는 에뮬레이터도 있습니다. 그렇지 않으면 설정에서 고르세요.

## 빌드

[DASM](https://dasm-assembler.github.io/) 2.20.18과 Python 3이 필요합니다.

* Windows: `.\build.ps1`. 빌드 후 에뮬레이터에서 ROM을 열려면 `.\build.ps1 -Run`.
* Linux / macOS: `tools/build.sh`. 빌드 후 에뮬레이터에서 ROM을 열려면 `tools/build.sh --run`.

둘 다 `build/aladu.bin`(NTSC)을 만듭니다. 다른 TV 방식은 `PAL`, `PAL60`, `PALN`, `SECAM` 중 하나를 넘기면 됩니다. `.\build.ps1 -Tv PAL` 또는 `tools/build.sh PAL`은 `build/aladu-pal.bin`을 만듭니다. `dasm`은 `PATH`에서 찾으며, 다른 경로를 쓰려면 환경 변수 `DASM`을 설정하세요. ROM을 열려면 `EMULATOR`에 Atari 2600 에뮬레이터의 경로를 설정하세요. 내 컴퓨터에만 있는 경로는 저장소 최상위의 파일에 적을 수도 있습니다. Windows는 `build.local.ps1`, Linux와 macOS는 `build.local.sh`이며, 이 파일들은 Git이 무시합니다.

Windows(`build.local.ps1`):

```powershell
$dasm     = 'C:\tools\dasm\dasm.exe'
$emulator = 'C:\tools\emulator\emulator.exe'
```

Linux(`build.local.sh`):

```bash
dasm="$HOME/tools/dasm/dasm"
emulator="$HOME/tools/emulator/emulator"
```

macOS(`build.local.sh`):

```bash
dasm="$HOME/tools/dasm/dasm"
emulator="/Applications/Emulator.app/Contents/MacOS/Emulator"
```

## 릴리스

push와 pull request가 있을 때마다 GitHub Actions가 TV 방식별로 ROM을 하나씩 빌드하고, 각각 시뮬레이터에서 빠른 테스트를 돌립니다. `main`에서는 `CHANGELOG.md`에 새 버전(`## [X.Y.Z] - date`)이 생기면 모든 ROM과 그 버전의 노트를 담아 릴리스 `vX.Y.Z`를 게시합니다.

게임 디자인 문서는 [위키](https://github.com/MatheusMFranco/aladu-zero/wiki)에, 결정 사항과 그 이유는 [docs/ADR.md](docs/ADR.md)에 있습니다(둘 다 영어).

## 라이선스

이 저장소에 있는 Atari 2600용 데모만 무료입니다. 데모는 배포할 수 있고, 이식판과 개조판(핵), Aladu 팬게임도 만들 수 있습니다. 단, 판매하거나 어떤 방식으로든 돈을 벌어서는 안 됩니다. Aladu Zero를 출처로 밝히고, 비공식 작품임을 분명히 하고, 같은 조건으로 공유해 주세요. 공식 스토어에서 판매하는 상용 버전에는 이 내용이 적용되지 않습니다. 전문은 [LICENSE](LICENSE)에 있습니다(영어).
