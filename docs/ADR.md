# Architecture decision record

A short log, with the date and the reason for each decision.

## 2026-12-21

* The Angel becomes an aura in story mode: with its scarf and some bar, Aladu flies the
  whole time, and stops when the bar runs out.
* Only the Phantom goes through walls. The bonus that blinded the traps is gone; her
  stealth passive stays.
* Air bubbles come out of the hero's mouth underwater, in the terrain color and not
  white. Reason: the ball uses `COLUPF`, and the TIA has no free object left.
* Flying with ↑↑↑ under another scarf ends on landing. Reason: with the Angel as an aura,
  endless flight became unnecessary and confusing.
* Walking on the ceiling has a step animation: 2 poses (legs together and a stride, every
  4 px). The arenas only have the first one. Reason: there is no room in the arenas' video
  bank (`packopt` found no solution).
* Platforms the hero can never reach are gone. Only the "tower + cliff F" room of group 1
  had an unreachable top; it was replaced by "pillar + wall F". The sanctuary lintel
  stays (it is decoration).
* Ending: the whole ALADU, closer to the center, with the credits below in 3 lines:
  CREATED BY / MATHEUS / DE FRANCO. Reason: the full name does not fit in 40 columns with
  the 3×5 font. The left-to-right reveal is gone (it made the logo look cut off) and the
  button only works after ~1 s. Beating the game starts a new game (powers and ghosts
  from zero).
* In versus, P2's sprite faces where it last moved. Its scarf trails behind, on the side
  it faces.
* Ult: it only exists with every power, and it gives a visible signal, a 32-frame flash
  (white sky, terrain in silhouette). It unlocks when the 10th ghost falls (bit 7 of
  `powers+1`). Death does not count: it leads to the ending.

## 2026-12-21 (logo and versus colors)

* The official logo (a white ALADU in front of a red 0) is on the menu and in the ending.
  Scale: 3 lines per art row on the letters and ~2 on the caps of the 0, so it fits with
  the credits in the ending (192 lines). Reason: at the true scale the logo would take
  ~160 lines.
* The 0 is 10 columns wide, not 12, with 2-column walls. Reason: the Atari pixel is wide,
  and with 12 columns the 0 looked almost round.
* In versus, P1 and P2 have no scarf, and their color does not change with powers. Only
  P2's color is drawn at random for each match; P1 is always black. Reason: P1's color
  comes per line from ROM tables, and the arenas' video bank has no room for any solid
  color table. Only black and a light cream that vanishes in the sand sky were left.
* The 8 P2 colors are dark and none is black: contrast of 2 or more with every color of
  the 4 versus skies (sand, blue, green and blue-gray), which are light, far from the
  platform blue and as far apart from each other as possible. The old pool blue vanished
  in the blue sky (seen in an emulator), and a dark blue was the platform color.
* The slash, the boost wave and the aura (the enemy object at double width) touch the
  right edge at x=140, not 141, on both sides. Reason: at double width the TIA draws 1 px
  later, and the last pixel showed up on the left edge (the simulator now shows it).
* The simulator delays players at x2/x4 width by 1 pixel, like the real TIA (checked in
  an emulator).

## 2026-12-21 (boss theme and P2 attack)

* Music in boss fights: one theme with a version for each boss ("theme and variations"),
  instead of a different song for each one (which would need 64K).
* The theme is new, different from the map track, in E Phrygian (a threatening sound),
  with 32 steps. Reason: it fits in 16 bytes, and the logic bank had 103 free.
* The versions only change the timbre of each phrase and the tempo. Reason: `AUDC` changes
  the pitch without going out of tune, and each version costs 1 byte. Death gets the low
  buzz in both phrases, the heaviest version.
* The theme plays on channel 1 (the ambience one). Reason: the arenas and Umbral have no
  ambience sound, and on channel 0 the hits would cut the music. The map track is silent
  during the fight, so the two melodies do not mix.
* To make it fit (bank 3 was left with 0 free bytes), the phrase counter was rewritten
  (3 bytes less) and versus goes through `SoundVs`. Bank 6 was left with 2 bytes.
* In versus, P2's attack goes where it faces, and so do the shot, the object, the spike
  and the shield. Before, it always aimed at P1 and turned the sprite toward it, and P2
  could not hit the versus ghost on the side away from P1. The Yokai's lightning stays
  on P1's column (that is its power). The dash and the boost without the joystick also go
  where it faces. With P2 at the edge facing it, the shot and the object come out against
  the edge.
* Time guards: the story sound only runs with 6 (x64 cycles) to spare, not 5, because the
  theme costs ~100 cycles; the enemy only moves with 7, not 6. Reason: in the arena test,
  the worst frame reached the end 16 cycles late (the limit is ~26 before the frame gains
  a line), because of the enemy, the shot and Death together, not the sound. With 7, the
  enemy waits one frame in ~1% of arena frames.

## 2026-12-21 (animated ending and a tougher Death)

* The title and the credits light up in the ending in sequence, one part at a time. The
  lighting is a bit register (`sec` + `ror` over 6 bytes) that becomes the AND masks of
  the colors, not a color table per frame. Reason: bank 6 had 2 free bytes; this way the
  animation costs ~20 bytes. The room came from removing the `MenuGrp` table (the kernel
  counts the groups by the blank rows). The ~0.5 s black pause at the start is the
  register's 1st byte.
* The red 0 lights up on the `RESP` line (with the `and`, `RESP0` lands 1 cycle later) and
  `HMP0`/`HMP1` make up for the 3 px. Checked: the menu and the lit ending match the old
  ones pixel for pixel in the simulator.
* Aladu crumbling in the wind after beating Death lasts longer: `DeathUpdate` counts every
  2 frames only with `mode` bit 7 (the normal death does not change). The title comes in
  with `htimer` at 112: the crumbling goes from 0.4 s to 0.8 s and the whole scene from
  ~2.7 s to ~3.7 s. With 160 it would be ~5 s, too long.
* Death is tougher: 9 lives (3 phases of 3), lunge at 5 (6 in phase 3, before 4/5) and
  the shot is the Demon's fast fireball (3, before 2). The new patterns have lunges in all
  3 phases. Reason: with the old patterns, phase 3 had no lunge, so "speeds up at the end"
  never showed. This changes design rule 5, which asked for short phases.
* Bytes for this in bank 3 (which had 0 free): `LBit8` and `LPowBit` share the same bytes,
  `Diag` became part of `SfxMode`, and Death's entry in `GPat` became the 1st of
  `DeathPat`.

## 2026-12-21 (build without local paths)

* `build.ps1` finds DASM on the `PATH` or through the `DASM` variable, like
  `tools/build.sh`, and `-Run` opens the emulator set in `EMULATOR`. Paths that only exist
  on one machine go in `build.local.ps1`, which Git ignores. Reason: the repository cannot
  depend on one machine's folders.
* `tools/build.sh` does the same on Linux and macOS: it reads `build.local.sh` at the root
  of the repository, `--run` opens the emulator in `EMULATOR` and `--test` takes the same
  quick snapshots as `-Test`. Reason: the README shows the local file for all three
  systems, and the two scripts should behave alike.
* Kept out of the repository: `build/`, `previews/`, `build.local.ps1`, `build.local.sh`,
  `wiki/` (the local copy of the wiki), Python environments, editor and system files, and
  `tools/sheet.py` (it only builds image sheets for review; it is not needed to build or
  test the game).

## 2026-12-21 (one ROM per TV standard)

* The build takes the TV standard: `NTSC` (default), `PAL`, `PAL60`, `PALN` and `SECAM`
  (`.\build.ps1 -Tv PAL`, `tools/build.sh PAL`). CI builds and tests all five, and the
  release publishes `-NTSC`, `-PAL-M` (a copy of the NTSC one), `-PAL`, `-PAL60`, `-PAL-N`
  and `-SECAM`. The suffixes follow the names emulators use to pick the standard from the
  file name.
* PAL-B and PAL-G (and D, K, I, H) only differ in the radio signal; the PAL Atari is the
  same, so one PAL ROM covers all of them. That is why there are no separate files.
* PAL-M (Brazil): the consoles there are NTSC inside, with a board that converts the
  color. So the ROM is the NTSC one. In Argentina (PAL-N) many consoles are like that
  too; the PAL-N version is for the ones that run at 50 Hz with NTSC colors (the way
  emulators treat PAL-N).
* 50 Hz (PAL, PAL-N, SECAM): 312 lines. VBLANK gets 30 more timer units (25 lines) and
  overscan 29 (25 lines), in the game and on the menu; the play area keeps its 192 lines,
  centered. The game is about 17% slower, because there is no room to make up the speed
  (bank 3 has no free bytes).
* The overscan time guards (`GRAIN_T`, `ENEMY_T`, `SOUND_T`, `VS_T`, `ENVLATE_T` and the
  others) add the same slack (`OS_EXTRA`). This way the game makes the same choices as on
  NTSC and the extra time is only spent waiting. Reason: with more time to spare, the
  versus sand moved faster and the game played differently from NTSC.
* Colors: the generator converts each NTSC color to the standard's palette and writes
  `build/gen-*/tv.inc` with `TVC_xx` (the NTSC color `$xx`, converted), which the code
  uses instead of fixed values. On PAL the luminance stays the same and only the hue moves
  to the closest one. On SECAM (8 colors picked by luminance) the closest hue wins,
  weighed against brightness; the scarf and chakra colors keep bit 1, which the kernel
  uses to turn the missile on and off; in each zone the terrain and the enemy avoid the
  sky colors, or the walls would vanish.
* NTSC stays byte for byte the same. The tables change values on PAL, so the video bank
  packing order for PAL and PAL60 is a different one (found with
  `tools/packopt.py 120 PAL`).
* The simulator has PAL and SECAM palettes like those of emulators and accepts 312 lines;
  the bot reads the ROM's standard from the `.sym` file (`TV_ID`) and checks for 262 or
  312 lines. On 50 Hz the picture sits 25 lines lower, and the simulator takes that off
  for the tests that look at pixels.

## 2026-12-21 (GoodTools file names)

* The release ROMs follow the GoodTools naming, but only with the title and the version:
  `Aladu Zero (VX.Y.Z) (PAL) [!].bin`, with no tag for NTSC and `(PAL-M)`, `(PAL)`,
  `(PAL60)`, `(PAL-N)` or `(SECAM)` for the others, and `[!]` (verified good dump) on
  every file. The year and the author are left out to keep the name short. Reason: those
  tags are the ones emulators read from the file name. Checked in an emulator: every tag
  picks the right palette and frame height, both as a loose `.bin` and inside a `.zip`.
* Each ROM is shipped inside a `.zip` named `aladu-zero-vX.Y.Z-<TV>.zip`, labeled with the
  GoodTools name on the release page. Reason: GitHub replaces spaces, parentheses and
  brackets in release file names with dots, which would lose the name and the detection;
  the name inside a `.zip` stays as it is, and many emulators open the `.zip` directly.
* The local build keeps `build/aladu*.bin`, so the tools and tests do not deal with spaces
  and brackets.

## 2026-12-21 (license)

* The project has its own license, in `LICENSE`. Anyone can share the game from this
  repository for free and make ports, hacks and fangames of Aladu, as long as nothing is
  sold or earns money, the work credits Aladu Zero, says it is unofficial and keeps the
  same terms. Ports and hacks start from this repository. The commercial edition sold in
  official stores is not covered. Reason: the owner welcomes ports, hacks and fangames of
  the free version, and only the commercial edition is sold. No standard license says this
  exactly: CC BY-NC-SA 4.0 is the closest, but it does not separate the commercial edition
  or mention fangames built only on the world and its characters.
* `src/vcs.h` and `src/macro.h` keep DASM's CC0 and are left out of that license.

## 2026-12-21 (wiki)

* The game design document moved to the GitHub wiki, in English, as a GDD split by subject
  (design, presentation and production), and `docs/DESIGN.md` is gone. Reason: a wiki is
  easier to read and to link to than one long file, and it reads like a GDD for players
  and contributors.
* The wiki is its own Git repository (`aladu-zero.wiki.git`). Its local copy lives in
  `wiki/`, which the main repository ignores. Images point to `docs/media` in the main
  repository, so nothing is stored twice.
* What the old document said that the code no longer does was left out of the GDD: elite
  enemies, the run seed on the death screen and fixed teaching rooms in zone 1. The GDD
  describes the game as it is built.

## 2026-12-21 (website)

* The website is static HTML that `tools/site.py` writes to `build/site`, one folder per
  language, with English at the root. The `Website` workflow builds it and publishes it to
  GitHub Pages on every push to `main` that touches the site, the changelog or the art.
  Reason: each page has its own address, title and description in each language, which
  search engines and AI agents read without running scripts, and no server is needed.
* It covers the 31 languages Steam supports. The texts live in `site/i18n/<code>.json`,
  with `en.json` as the source; a missing string falls back to English. Guardian names
  stay in Latin letters, except in Japanese, Korean and Chinese, which use their own.
  Reason: the names are part of the game's look, and those four languages already have
  words for most of these spirits.
* The menu is a Phaser 4 scene, loaded from jsDelivr with an SRI hash. Every page link is
  also a plain HTML link, so the site works without the scene and with any input.
  Reason: the scene is the first impression, but nobody should need it to reach a page.
* The sprites come from the same data as the ROM (`tools/gen_assets.py` and
  `tools/vcsim.py`), so the site looks like the game and changes with it.
* With reduced motion on, the capture still plays, but weather, lightning, flicker and
  flashes are off. Reason: the capture is how the menu shows where each link goes, and the
  rest is decoration.
* No cookies and no tracking. The site only stores the chosen language in the browser and
  reads public release and issue data from the GitHub API.
* Bug reports go through a GitHub issue form (`.github/ISSUE_TEMPLATE/bug_report.yml`).
  The report page fills it in through the URL, so a player reaches a ready issue in one
  click. Reason: issues are where the work is tracked, and a form gets the version, TV
  standard and platform every time.
* The base URL comes from the Pages settings at build time (`--url` locally). A custom
  domain only needs to be set there.

## 2026-12-22 (website on phones)

* The touch buttons sit in a deck below the scene instead of over it. Reason: over the
  scene they covered Aladu and the ghosts, which are the menu.
* The header has a menu with every gate, its ghost and its color, on narrow and touch
  screens. While the scene is in view, choosing a gate there sends Aladu to it; further down
  the page it is a plain link. Reason: a phone shows about three of the eleven gates, and
  nobody should have to walk the whole street to find a page.
* The scene acts on a tap, not on the first touch, and a sideways swipe pans the street.
  Reason: scrolling the page with a finger on the scene used to open a gate by accident.
* On touch screens the scene scales in steps of one device pixel instead of whole CSS
  pixels, and ignores height-only resizes. Reason: it fills the screen and stays sharp, and
  it does not jump when the browser hides its address bar.
* Going back to a page kept in the browser's memory resets the scene. Reason: it used to
  remember that it was leaving and open the same gate again.

## 2026-12-22 (website look, ratings and page transition)

* The website uses the look of the PC game: its colors, cut corners, gold brackets, key caps
  and typeface. Reason: both games belong to the same world and should be recognized as such.
* The typeface is Hack, cut down to the Latin, Greek and Cyrillic letters the site needs
  (43 KB) and served from the site with its license. Vietnamese, Arabic, Japanese, Korean,
  Thai and Chinese use the fonts of the system. Reason: Hack does not draw them.
* Each rating system has a pixel icon drawn for the site, with its acronym and the expected
  level, in shapes that do not follow the official ones. The site says that the icons are not
  official and that no board reviewed the game. Reason: the ESRB asks for written permission
  to use its icons, USK allows its symbols only for the rating it issued, and the PEGI code
  treats a label without its license as a breach. Showing them would also claim a rating the
  game does not have. Once a store issues the ratings through IARC, the official icons can
  replace these where its terms allow it. Read on 2026-12-22:
  [ESRB](https://www.esrb.org/terms-of-use/),
  [USK](https://usk.de/en/home/age-classification-for-games-and-apps/graphic-templates/),
  [PEGI](https://pegi.info/pegi-code-of-conduct) and
  [IARC](https://globalratings.com/faq/).
* The list has 26 systems: IARC, ClassInd, ESRB, SMECCV, INCAA, CCC, Ley 1554, PEGI, USK, JSO,
  RARS, CERO, EOCS, GRAC, CADPA, GSRR, IGRS, IMDA, ABEI, BIS, ESRA, GAMR, NMA, ACB, OFLC and
  FPB. Countries where no game rating system could be confirmed are left out, such as
  Kazakhstan, Thailand, Hong Kong, Malaysia and Belarus.
* The expected level of ESRB, PEGI, IGRS, CCC, ACB, GSRR, SMECCV, Ley 1554, ABEI, CERO, GRAC
  and ClassInd follows criteria read on 2026-12-22. The other levels are inferred from those,
  because no detailed criteria were found, and need a check before any use in a store.
  Sources:
  [overview](https://en.wikipedia.org/wiki/Video_game_content_rating_system),
  [ESRB](https://www.esrb.org/ratings-guide/),
  [PEGI](https://pegi.info/what-do-the-labels-mean),
  [IGRS](https://en.wikipedia.org/wiki/Indonesia_Game_Rating_System),
  [CCC](https://en.wikipedia.org/wiki/Chilean_video_game_content_rating_system),
  [ACB](https://en.wikipedia.org/wiki/Australian_Classification_Board),
  [GSRR](https://en.wikipedia.org/wiki/Game_Software_Rating_Regulations),
  [Ley 1554](https://normograma.mintic.gov.co/mintic/compilacion/docs/ley_1554_2012.htm),
  [CERO](https://www.cero.gr.jp/en/publics/index/17/) and
  [ClassInd](https://en.wikipedia.org/wiki/Brazilian_advisory_rating_system).
* Country names come from the CLDR data in Node, written to `site/regions.json` by
  `tools/regions.mjs`. Reason: 31 languages of country names are not worth translating by hand.
* The page transition runs across two real page loads. The old page is painted on a canvas and
  broken into cubes, the start time and the chosen ghost go to `sessionStorage`, and the new
  page picks up the same cubes at the same moment. Reason: every page keeps its own address
  and works without scripts, and the player still sees one continuous movement.
* The full transition takes about 2.6 seconds and the calm one about 1.5. Calm cells shrink
  and grow in place, with no flight or spin, and it is the default with reduced motion on. The
  footer switch overrides it either way. If three.js or WebGL is missing, links open as usual.
* three.js is pinned to 0.185.1, loaded from jsDelivr with integrity hashes. Reason: later
  versions ship no minified files, and the hashes keep the CDN from changing the code.
* The loading screen shows only on the first visit, marked by `aladu-seen` in the browser's
  storage. It stays for at least 2.2 seconds, leaves when the scene is ready, and never lasts
  more than 7. A key or a tap skips it. Reason: the first visit is the one that downloads
  the engine; later visits use the cache and should open at once.
* With reduced motion on, Aladu still runs, since that is what shows the page is loading, but
  the gates stand still and the screen closes without the dash.
* The site icon is Aladu's portrait, kept in `site/icons` in every size a browser asks for.
  The 16 pixel one takes the color at the center of each cell instead of the average. Reason:
  averaging merged his two eyes into one gray mark.
* "Aladu" is the name of the franchise and "Aladu Zero" is the first game. The line about
  authorship in the footer names the franchise, since the characters and the art belong to
  all of it.
* The guardians have translated names on the website. The words for angel, wraith, phantom and
  demon are translated. The names of folklore creatures, such as the Oni and the Raiju, keep
  their name and change only the spelling or the alphabet. Reason: they are proper names of
  those creatures. Where the word for phantom is also the common word for ghost, the site
  uses another one, such as "Vulto" in Portuguese. In Indonesian and Malay, where "hantu"
  means any ghost, the guardian is "Hantu Tanah", the earth ghost, which fits its stone spike.
* The notice for browsers without JavaScript takes the place of the game scene and moves with
  CSS only. The rest of the page stays readable below it, and the language menu of the header,
  which needs JavaScript, gives way to the list in the footer.
* Every large panel of a page has the width, the spacing and the gold corners of the title
  panel, and the footer starts on the same line. The title shows the ghost of the page's gate,
  without a border, and the page that was not found shows Death. The header has only the name.
* The scenes of "How to play" are recorded from the ROM in the project's own simulator, not
  drawn again for the site. Reason: they show what the game really does. The recorder only
  prepares the room, the enemy and the scarf, holds the enemy in place and turns the flashes
  of storms and kills off, so the ultimate attack is the only scene with a flash.
* The scenes are GIFs of 160 by 128 pixels, about 430 KB in all, loaded as the reader reaches
  them, and they play without JavaScript. Two game frames become one: a color that blinks
  every other frame turns into a half tone, and black keeps its edge.
* The scenes play with reduced motion on, like the screenshots of the same page, because the
  movement is the information. A button pauses all of them and the browser remembers it.
* The footer says that the age rating may change depending on the version
  of the game and the laws of each country. It is the owner's choice, not a legal statement: the
  levels on the site stay an estimate for the current version.
* The About page has no section with every level and country of the rating systems, and the
  footer no longer links to it. The owner asked for this because the game has no official
  rating from the Play Store or Steam yet. The icons of the footer stay, marked as an estimate.
* The website has its own link cover, `site/cover.png`, drawn by `tools/site_cover.py` with the
  title logo, the face of the site icon and a sunset in the colors of the game. Nothing else, so
  it stays readable at the size of a chat preview, and both ends of the scarf fit in the picture.
  The owner asked for it. It is 1200x630 and under 600 KB, as the
  [WhatsApp rules](https://developers.facebook.com/documentation/business-messaging/whatsapp/link-previews)
  read on 2026-12-22 ask, and the logo and Aladu fit the central square that some apps crop.
  `docs/media/social-preview.png` stays as the image of the GitHub repository.
* The Portuguese texts call the wandering spirits "almas penadas". Reason: the owner's choice,
  a term every Brazilian knows from ghost stories. The other languages keep their own term.
* The wandering spirits take names from Brazilian folklore, chosen by the owner to fit the
  drawings they already had. The hitodama is now the Curacanga, a fireball with a head inside,
  and the onryo is the Mapinguari, a hairy giant with one eye. The kasa-obake is the Saci, the
  gaki is the Corpo-Seco, the chochin-obake is the Cuia, from the Cabeca de Cuia legend, and
  the ittan-momen is the Suindara. The names are the same in every language, in its own
  alphabet. The game shows no names, so the ROM did not change, and the source keeps the old
  labels. The platform trap is still the ittan-momen.
* On the ghosts page, Death shares the grid with the guardians and fills the two columns beside
  the Raiju. With two columns or one, it takes the whole row.
* The home page has no summary table. The owner asked to remove it.
* The About page shows three screenshots, in three columns or one, so the grid has no hole. The
  owner asked to remove the one of a zone being explored. The README and the wiki still use it.
* The social links of the footer show only their icons, at twice their pixel size. The name of
  each network stays as a tooltip and for screen readers. The owner asked for icons only.
* The footer has no list of languages, since the header already has a menu for them. The owner
  asked for this. The list still shows without JavaScript, because the menu needs it to work.

## 2026-12-22 (empty changelog)

* `CHANGELOG.md` has no entries until the first official release. The owner asked for this.
  Reason: a changelog tells what is new since the last release, and there is none yet.
* While it has no version, the CI still builds and tests the ROMs but publishes nothing, and
  the website says that no version is out yet. The first `## [X.Y.Z] - date` section with
  notes that reaches `main` publishes the first release.

## 2026-12-22 (FAQ answers and icons)

* The FAQ answer about which ROM to pick names the countries where each language is spoken,
  with their own TV standard, instead of Brazil in every language. The owner asked for this.
* The standards come from the lists of the PAL, SECAM and NTSC articles of Wikipedia, read on
  this date. Bulgaria, Czechia, Greece, Hungary, Poland and Ukraine moved from SECAM to PAL in
  the 1990s, so they get PAL. Russia stayed on SECAM, but the consoles there may be PAL, so the
  Russian answer covers both.
* The questions of the FAQ and troubleshooting pages show a plus when closed and a minus when
  open, in the same box as the menu button. The owner asked for icons that make sense, since
  the old arrows did not say that the box opens and closes.

## 2026-12-22 (no age rating on the website)

* The footer has no age rating section: no icons, levels or countries. The owner asked to
  remove it, since no store or board has rated the game yet. The page data for search engines
  no longer states an age either.
* This replaces the choices above about the icons, the list of systems and the country names.
  Their sources stay in this file as a reference for when a store asks for a rating.

## 2026-12-22 (short footer)

* The footer has only the page transition switch, the credits with the license and the source
  code, and the note that Aladu Zero is an independent homebrew game. The owner asked for this.
  The social links are on the contact page, the pages are in the gates at the top, and the FAQ
  says that the site has no cookies and no tracking.

## 2026-12-22 (tools kept out of the repository)

* `tools/logo/`, `packopt.py`, `timing.py`, `site_cover.py`, `site_icons.py` and
  `site_moves.py` are in `.gitignore`, like `sheet.py`. The owner asked for this. Reason: no
  build uses them, since what they make (the logo tables, the cover, the icons, the scenes and
  the packing order) is already in the repository.
* The other seven files of `tools` stay: without them the ROM, its tests, the releases and the
  website cannot be built.

## 2026-12-22 (sheet music in the wiki)

* The Audio page of the wiki has the scores of Aladu's theme (the map track) and of the boss
  theme, asked for by the owner. The pictures are `docs/media/score-aladu.png`,
  `score-death.png` and `score-guardians.png`.
* The villain's theme is shown first in Death's version, since Death is the last boss. The
  other two timbres have their own picture, because the melody starts on another note.
* The scores are drawn from the tables of the game, not written by hand, and every note was
  compared with what the ROM plays. The script that draws them stays out of the repository,
  like the other helpers.

## 2026-12-22 (one place for each subject)

* The owner asked to remove repeated text from the wiki and the website and to keep each subject
  in one place.
* Wiki: the Game Overview page became part of Home. Inputs are in Controls; death, the sword,
  the bar and the impact in Core Mechanics; powers, scarf colors and the ultimate in Ghost Forms
  and Powers; spirits, traps, guardians and Death in Enemies and Guardians; zones and generation
  in World and Levels; reasons in Design Pillars; code in Technical Design. The other pages link
  to them.
* Website: the FAQ went from eleven questions to four (price, fan projects, language, privacy),
  since the others repeated the About, Download, Report a bug and Contact pages. Which ROM to
  pick, with the countries of each language, is now on the Download page. The power of each ghost
  is written only on the Ghosts page; "How to play" keeps the scenes with a link. Troubleshooting
  links to the TV standard table and to "How to play" instead of explaining them again.
* Contact lost the bug card, because the header and the menu already have the report button, and
  the two buttons that repeated the links of the text.
* Kept on purpose: the home page is a summary, so its first sentence and its cards touch subjects
  that have their own page.

## 2026-12-22 (no names of emulators or other games)

* The README files, the wiki, the website and this log name no emulator, no other game and
  nothing from pop culture. The owner asked for this. Reason: the game runs in any Atari 2600
  emulator, and its texts should stand on their own.
* The build scripts have no default emulator: `-Run` and `--run` open the one set in `EMULATOR`
  or in the local file, and stop with a message before building when there is none.
* The bug report asks for the name and the version of the emulator, since the texts no longer
  suggest one.
