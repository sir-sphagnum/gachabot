# Fate/Grand Order UI notes

How Fate/Grand Order menus behave, one section per menu: how to tell a menu's states apart and switch between them, and anything else learned while automating it. Templates live in `fgo/templates/` (see the map skill for the scheme). `fgo/CLAUDE.md` imports this file, so Claude Code loads it only in sessions that read files under `fgo/`. Patterns Fate/Grand Order shares with other games are in `core/notes/UI.md`, cited here as "(common: <section>)".

Android Back closes menus (`BACK_KEY = "back"`); on the lobby it opens quit.

## Launch

Launch → white logo splash → "CONNECTING." → launch-tip → title (`start-screen`) → CONNECTING → white fade → lobby. On 2026-12-12 the launch tip showed ~6 s after launch, the title ~3 s after its tap, and the lobby ~12 s after the title's tap.

- **Loads** (`common/loading/fou/`): "CONNECTING." or "LOADING." bottom right, next to the white Fou silhouette. Identified by Fou, white-only (1760, 932), 1.00 on both and not found elsewhere. Over the title art (after its tap) Fou isn't found, so that phase is covered by the START tap's `load` wait instead (common: Loading screens). Most of a load's frames are black enough to count as black anyway.
- **app-version** (stop screen, `common/stops/app-version/`): "App Version Error: App updated. Please reconnect to download from the store.", Close, over CONNECTING. Shown when the installed app is older than the server's (2.95.0 on 2026-12-12). Its Close opens the Play Store page, where Update installs the new app: that's outside the game, so the lobby loop stops here for the user. Identified by its title (686, 168).
- **data-update** (popup): "Data Update: Game data will be updated. Data Size: n MB", Cancel and Begin Data Update. Shown on the first launch after an app or data update. Closed by Begin Data Update (1064, 804), which downloads over a TYPE-MOON logo with a "Download n%" bar at the bottom left (no template: the spec's `quiet_after`, 300 s, waits it out). 98.86 MB took under 5 s. Identified by its "Game data will be updated." line (548, 338), at most 0.17 elsewhere. Its Cancel is quit's Cancel (0.98): neither is an identifier.
- **launch-tip** (popup): a servant's profile ("SERVANT", name, class, lore), a different one each launch, under "LOADING." and Fou, then "Please Tap the Screen" at the bottom once loaded. The line didn't change over 30 s, so it's both the identifier and the close (668, 980; common: Tap anywhere), at most 0.19 elsewhere. "ID : Tap here to display." at the bottom left reveals the account ID: never tapped, never cropped.

## start-screen

The title: the Fate/Grand Order "Cosmos in the Lostbelt" logo, "Touch Screen", Data Transfer and Clear Cache bottom left, the version line, "ID : Tap here to display." (bottom centre; reveals the account ID, never tapped) and "©TYPE-MOON / FGO PROJECT" bottom right. Identified by the copyright line (1456, 1008), at most 0.17 elsewhere. "Touch Screen" fades from full to nothing about once a second (common: Moving parts), so it's tapped as a point (960, 918). The CONNECTING bar covers the copyright line as soon as the tap takes.

## lobby

The Chaldea terminal: the Master's portrait with Lv, AP and Saint Quartz bottom left, the present box and the mission clipboard next to them, event banners on the right, MENU bottom right. Identified by the word "News" on the top-left button (104, 38), 1.00 under the quit dialog. The button's frame is the Close / Return button of every menu, and the whole button scored 0.87 on Daily Quests and Chaldea Gate, so the lobby routine took Daily Quests for the lobby (2026-12-12); the word scores at most 0.66 there. MENU (bottom right) shows on Chaldea Gate and Daily Quests too (0.99), so it identifies nothing (Rule 5). The HUD never hides, so nothing needs waking. The event-item counters at the top right switch between events' items.

- **AP** is the stamina (common: Stamina sink, `core/notes/dailies.md`): "AP 48/142" under the level bar, with "Next Point Recovered" and "Until Full Recovery" timers. Its max rises with the Master's level.
- **quit** (state): Back on the lobby opens "Close the application?" with Cancel and Close App. No dim: News still matches at 1.00 around it, so it's a lobby dialog, closed before the lobby is counted. Identified by its question (628, 470), at most 0.25 elsewhere; closed by Cancel (464, 800).
- **friend-points** (popup): "Received Friend Points." with the support uses since the last login, ~1 s after the lobby shows. Closed by Close (240, 890), never by Support Setup, Recommended Support Setup or Friend Point Summon. Title (626, 50), at most 0.06 elsewhere.
- **news** (popup): the news board (News / Maintenance / Updates / Issues / Facebook / X tabs, a Next arrow), seen on the first launch on 2026-12-12 and not on the next. Identified by its Facebook and X tabs (1226, 140), at most 0.09 elsewhere; closed by the X top right (1822, 6). On that launch the game hung on it: the X tap timed out in ADB, and Android showed "Fate/GO isn't responding" with every tap after. Wait didn't help; a restart did. On 2026-12-13 it showed again after a restart and hung the same way on the X tap. Its close has never been seen working.

## mail

The present box: the gift icon next to the Master's portrait (590, 944; it scores 0.95 under the present box's dim, so it's a button, not an identifier). Identified by its "Present Box" title (1476, 14), at most 0.08 elsewhere. Receive All, Receive Non-Cards and Receive Selected on the right; "No. of Presents: n / 400" at the top. With nothing to receive, "All received." shows over the list.

## chaldea-gate

The lobby's "Chaldea Gate" banner. The lobby's banner list keeps the scroll it was left at (on 2026-12-12 Chaldea Gate sat at y≈340 once and y≈200 after a swipe, and a tap where it had been opened Ordeal Call I), so the banner is cut `_anywhere` and brought on screen with a swipe down (1400,300 → 1400,900) first. Under the present box's dim it still scores 0.85, so it's tapped only on the lobby. Identified by its "Chaldea Gate" title top right (1362, 10), at most 0.44 elsewhere. Its own list (Daily Quests, Interlude, Rank Up Quests, …) scrolls too; Daily Quests' label is `_anywhere`.

## daily-quests

Treasure Vault quests (QP): Intermediate (Lv 10, 20 AP), Advanced (Lv 25, 30 AP), Expert (Lv 40, 40 AP), Extreme (Lv 60, 40 AP). Opens scrolled to the bottom, at the quest played last ("Previous" tag), which was Extreme. Identified by its "Daily Quests" title (1440, 8), at most 0.36 elsewhere. Extreme's title (`btn_daily-quests_support-select`, `_anywhere`) scores 0.98–1.00 on its row and doesn't take Expert's.

- A quest opens Select Support, or with AP short **restore-ap** (state): "Restore AP" (830, 52) with Saint Quartz, Golden Fruit (+100%), Silver Fruit (+50%), Bronzed Cobalt Fruit (+40 AP, the user's "blue apple"), Bronze Fruit (3 for +30), Close, and Exchange (blue saplings into Cobalt Fruit). Bronzed Cobalt is below the fold: a swipe 960,760 → 960,250 inside the list shows it.
- A row opens **use-fruit** (state): "Use Fruit to Restore AP" (674, 76), a count slider (1 to max), the AP before and after, Cancel and OK (1066, 830). OK spends the fruit and goes straight to Select Support. The row's "Use 1 to restore +40 AP." line shows on this dialog too (0.88), so it's tapped only while restore-ap shows.

## support-select

"Select Support" (1384, 10), with class filters and supports as rows: each row shows the friend's name and the servant. The routine takes the first row as a point (787, 490), since its contents change. It opens **confirm-party** ("Confirm Party", 1400, 10): the party, the support marked +SUPPORT, and Start Quest, which spends the quest's AP.

**qp** (`python -m fgo.bot qp`, `python -m fgo.routines.qp --blues N`): lobby → Chaldea Gate → Daily Quests → Extreme → Select Support, then FGA's launcher with a refill of N blue apples (default 0, as e7's hunt defaults to 0 leifs), and OK. With AP short, N 0 closes Restore AP and stops (success); N above 0 eats one Bronzed Cobalt Fruit there, which counts towards N. It then waits for FGA's summary, its OK showing with the launcher closed (up to 4 min a run, for the runs AP and N allow), taps OK on it, Close on Restore AP, and walks back to the lobby. Confirm Party was reached once by hand to check the party: Party 15, which the game keeps between runs.
- On 2026-12-12 with 56 AP and 1 blue (by hand, before the routine's last version): 2 runs, 3 turns each, 2:58 a run, 6:00 in all, refills 1/1. FGA ended on its summary "AP ran out!" over the game's Restore AP, which covered the quest's repeat dialog; Close on Restore AP dropped both, and after a black load the game was on Daily Quests. Close (top left, 16, 12, the same button on every menu) walks Daily Quests → Chaldea Gate → lobby.

## FGA

FGA (Fate/Grand Automata, `io.github.fate_grand_automata`) runs beside the game: the user wants it up whenever the game is. fgo's lobby routine starts it first (`fgo/companion.py`), so every start and menu walk brings it up, and core stays unaware of it. It isn't a game, so it isn't in `core.device.GAMES`, and starting another game leaves it running.

FGA's screens are native Android views, laid out by Android's display density, unlike the game's. Their templates were cut at 180, the density `core.adb` pins on Waydroid (`WAYDROID_DENSITY`, why there). At 213, where Android had booted, the Start Service button sat at (1696–1899, 920–995).

- **Permissions:** its accessibility service (`TapperService`), drawing over other apps, its notification, and screen capture. Android drops the accessibility service whenever FGA is force-stopped (seen 2026-12-12 after `core.device stop`), and `core.device restart` closes every app that way, so `fgo/companion.py` turns all four on over adb before each start. Screen capture was refused once and unused by a start that worked; it's allowed so its consent dialog can never block a start.
- Its main screen shows "Accessibility Service: ENABLED" (DISABLED, with "Enable in Settings", while it's off) and Start Service bottom right, which turns into a red Stop Service once the service runs. The button spans (1732–1902, 936–998); `fgo/companion.py` taps (1810, 962) while FGA is in front and its service isn't running. Android's UI dump (`uiautomator dump`) can't find it: it kept returning FGA's screen as it was before accessibility was turned on (DISABLED, no Start Service). After the accessibility service was turned back on, opening FGA started the service by itself within ~3 s, before Start Service showed: the tap is the fallback. Whether it runs is read from Android (`ScriptRunnerService` in `dumpsys activity services`), not from the screen.
- **Update:** when Play has a newer FGA, Google Play's "Update available" dialog (Learn more / Update) opens over its main screen and covers Start Service, so `fgo/companion.py` fails its start (seen 2026-12-13, build 3092). Update installed 3094 in ~10 s; the user approves updates.
- While it runs, its round play button floats at the bottom left (over the Master's portrait in the lobby), away from every identifier the bot matches.
- **Launcher:** the play button (bottom left, 10, 1024; it shows pause while a script runs, so `btn_fga_play` matches only while FGA is idle) opens a panel over the game: the battle configs on the left (Rasputin QP, the only one, picked), Refill (- n +, then Copper / Blue / Silver / Gold), Wait for AP Regeneration, LIMIT (Runs, Materials, CEs, each ticked or not), Support Image Maker, Cancel, OK. While it's open Android's navigation bar shows and the play button moves up to (40, 985). On 2026-12-12 no apple type was picked and the count was 0, greyed; picking Blue outlines it (`info_fga_blue-on`, no match unpicked) and lights the count and +. A count change reads 11.6 by `core.vision.diff` over (1276, 30, 30, 34), an unchanged one ~0. OK (1318, 956; the summary's OK too) closes the panel and starts the script from Select Support: it picks its own support (Altria Caster, from the config) and goes on to Confirm Party and the quest.
- **Summary:** when its script ends FGA shows why ("AP ran out!"), chips for refills used, time and runs, then "Average time per run:" (`info_fga_summary`, 562, 118; not shown after a single run) and turns, with OK. The play icon is back under it.
- Its autoskill files go in `/sdcard/FGA/` (e.g. `Rasputin QP.fga`), next to its `support/` folder.
