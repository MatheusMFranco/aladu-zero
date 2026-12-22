<p align="center">
  <img src="docs/media/logo-crt.gif" alt="Logo Aladu Zero" width="420">
</p>

<p align="center">
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.md">English</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.ja.md">日本語</a> ·
  <b>Polski</b> ·
  <a href="README.pt-BR.md">Português</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh-CN.md">简体中文</a>
</p>

# aladu-zero

Gra homebrew na Atari 2600 (kartridż 32K z przełączaniem banków F4), przygotowana dla
telewizorów NTSC, PAL, PAL60, PAL-N i SECAM.

Aladu, milczący pies z czerwonym szalikiem, wędruje na zachód, do Umbralu, by zmierzyć się
ze Śmiercią. Tryb fabularny to roguelite, w którym jedno trafienie zabija, z 10 duchami
strażnikami, których moce przejmujesz; tryb versus to pojedynek dla dwóch graczy na
losowej wieży.

## Droga na zachód

Każde podejście tworzy nową mapę z ręcznie rysowanych komnat. Wspinaj się, skacz, tnij
błąkające się duchy i idź dalej: jedno trafienie i Aladu rozsypuje się w piasek, a
podejście zaczyna się od nowa.

<p align="center">
  <img src="docs/media/explore.gif" alt="Aladu wspina się po platformach i tnie duchy" width="480">
</p>

## Dziesięć duchów, dziesięć mocy

Każdy duch strażnik skrywa moc. Pokonaj go, a twój szalik przejmie jego kolor i jego moc.

<p align="center">
  <img src="docs/media/guardian.gif" alt="Aladu pokonuje ducha strażnika i zdobywa nowy szalik" width="480">
</p>

Zmieniaj szaliki w biegu: miecz, kula ognia Demona, przedmioty rzucane przez Poltergeista,
piorun Yokai, dash Oni, boost Raiju, lot Anioła i, gdy wszystkie duchy są pokonane, a
pasek duchowy jest pełny, atak ostateczny.

<p align="center">
  <img src="docs/media/powers.gif" alt="Zestawienie mocy duchów i ataku ostatecznego" width="480">
</p>

## Versus

Dwóch graczy ściga się w górę losowej wieży i walczy. Jedno trafienie zmienia rywala w
piasek i daje punkt.

<p align="center">
  <img src="docs/media/versus.gif" alt="Dwóch graczy wspina się po wieży trybu versus i walczy w pojedynku" width="480">
</p>

## Pobieranie

Pobierz najnowszy ROM ze strony
[Releases](https://github.com/MatheusMFranco/aladu-zero/releases) i otwórz go w dowolnym
emulatorze Atari 2600 lub Atari 7800. Zmiany w każdej wersji są opisane w
[CHANGELOG.md](CHANGELOG.md) (po angielsku). Każdy plik do pobrania to `.zip` z jednym
ROM-em w środku, nazwanym w stylu GoodTools, na przykład `Aladu Zero (V1.0.0) (PAL)
[!].bin`, gdzie `[!]` oznacza zweryfikowany zrzut. Emulatory otwierają `.zip`
bezpośrednio; na kartridż flash najpierw go rozpakuj. Wybierz plik dla swojego telewizora:

| Oznaczenie | Norma TV | Gdzie |
|---|---|---|
| brak | NTSC, 60 Hz | Ameryka Północna, Japonia, większość emulatorów |
| `(PAL-M)` | PAL-M, 60 Hz (ten sam ROM co NTSC) | Brazylia |
| `(PAL)` | PAL B, G, D, K, I i H, 50 Hz | Europa, Australia, większość Azji i Afryki |
| `(PAL60)` | Kolory PAL przy 60 Hz | Konsole PAL na telewizorach obsługujących 60 Hz |
| `(PAL-N)` | PAL-N, 50 Hz | Argentyna, Urugwaj, Paragwaj |
| `(SECAM)` | SECAM, 50 Hz, 8 kolorów | Francja, Europa Wschodnia |

PAL-B i PAL-G (oraz D, K, I, H) różnią się tylko sygnałem radiowym, więc jeden ROM PAL
obsługuje je wszystkie. Brazylijskie konsole to maszyny NTSC z płytką koloru PAL-M,
podobnie jak wiele argentyńskich: jeśli obraz z pliku PAL-N przewija się w pionie, użyj
pliku NTSC. Wersje 50 Hz działają z prędkością 50 klatek na sekundę, więc gra jest w nich
około 17% wolniejsza. Telewizory SECAM pokazują tylko 8 kolorów, więc ta wersja używa
najbliższych. Niektóre emulatory rozpoznają właściwą normę TV po nazwie pliku; w innych
wybierz ją w ustawieniach.

## Kompilacja

Wymaga [DASM](https://dasm-assembler.github.io/) 2.20.18 i Pythona 3.

* Windows: `.\build.ps1` lub `.\build.ps1 -Run`, aby potem otworzyć ROM w emulatorze.
* Linux / macOS: `tools/build.sh` lub `tools/build.sh --run`, aby potem otworzyć ROM w
  emulatorze.

Oba zapisują `build/aladu.bin` (NTSC). Dla innej normy TV podaj `PAL`, `PAL60`, `PALN` lub
`SECAM`: `.\build.ps1 -Tv PAL` albo `tools/build.sh PAL` zapisuje `build/aladu-pal.bin`.
Szukają `dasm` w `PATH`; aby użyć innej ścieżki, ustaw zmienną środowiskową `DASM`. Aby
otworzyć ROM, ustaw `EMULATOR` na ścieżkę swojego emulatora Atari 2600. Ścieżki, które
istnieją tylko na twoim komputerze, można też wpisać do pliku w głównym katalogu
repozytorium, który Git ignoruje: `build.local.ps1` w Windows i `build.local.sh` w
Linuksie i macOS.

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

## Wydania

GitHub Actions przy każdym pushu i pull requeście kompiluje jeden ROM na każdą normę TV i
uruchamia na każdym szybki test w symulatorze. Na `main`, gdy w `CHANGELOG.md` pojawi się
nowa wersja (`## [X.Y.Z] - date`), publikuje wydanie `vX.Y.Z` ze wszystkimi ROM-ami i
notatkami tej wersji.

Dokument projektowy gry jest na [wiki](https://github.com/MatheusMFranco/aladu-zero/wiki),
a decyzje i ich powody w [docs/ADR.md](docs/ADR.md), oba po angielsku.

## Licencja

Darmowe jest tylko demo na Atari 2600 z tego repozytorium. Możesz je udostępniać, robić
jego porty i hacki oraz tworzyć gry fanowskie o Aladu, o ile ich nie sprzedajesz i w żaden
sposób na nich nie zarabiasz. Podaj Aladu Zero jako źródło, zaznacz wyraźnie, że twoja
praca jest nieoficjalna, i udostępniaj ją na tych samych warunkach. Nic z tego nie dotyczy
wersji komercyjnej sprzedawanej w oficjalnych sklepach. Pełny tekst znajduje się w pliku
[LICENSE](LICENSE), po angielsku.
