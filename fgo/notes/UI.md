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

The Chaldea terminal: the Master's portrait with Lv, AP and Saint Quartz bottom left, the present box and the mission clipboard next to them, event banners on the right, MENU bottom right. Identified by the "News" button top left (16, 12) and MENU (1660, 940), at most 0.78 and 0.66 elsewhere (both on friend-points, which covers the middle). The HUD never hides, so nothing needs waking. The event-item counters at the top right switch between events' items.

- **AP** is the stamina (common: Stamina sink, `core/notes/dailies.md`): "AP 48/142" under the level bar, with "Next Point Recovered" and "Until Full Recovery" timers. Its max rises with the Master's level.
- **quit** (state): Back on the lobby opens "Close the application?" with Cancel and Close App. No dim: News and MENU still match at 1.00 around it, so it's a lobby dialog, closed before the lobby is counted. Identified by its question (628, 470), at most 0.25 elsewhere; closed by Cancel (464, 800).
- **friend-points** (popup): "Received Friend Points." with the support uses since the last login, ~1 s after the lobby shows. Closed by Close (240, 890), never by Support Setup, Recommended Support Setup or Friend Point Summon. Title (626, 50), at most 0.06 elsewhere.
- **news** (popup): the news board (News / Maintenance / Updates / Issues / Facebook / X tabs, a Next arrow), seen on the first launch on 2026-12-12 and not on the next. Identified by its Facebook and X tabs (1226, 140), at most 0.09 elsewhere; closed by the X top right (1822, 6). On that launch the game hung on it: the X tap timed out in ADB, and Android showed "Fate/GO isn't responding" with every tap after. Wait didn't help; a restart did. Its close has never been seen working.

## mail

The present box: the gift icon next to the Master's portrait (590, 944; it scores 0.95 under the present box's dim, so it's a button, not an identifier). Identified by its "Present Box" title (1476, 14), at most 0.08 elsewhere. Receive All, Receive Non-Cards and Receive Selected on the right; "No. of Presents: n / 400" at the top. With nothing to receive, "All received." shows over the list.

## FGA

FGA (Fate/Grand Automata, `io.github.fate_grand_automata`) runs beside the game: the user wants it up whenever the game is. fgo's lobby routine starts it first (`fgo/companion.py`), so every start and menu walk brings it up, and core stays unaware of it. It isn't a game, so it isn't in `core.device.GAMES`, and starting another game leaves it running.

- **Permissions:** its accessibility service (`TapperService`), drawing over other apps, its notification, and screen capture. Android drops the accessibility service whenever FGA is force-stopped (seen 2026-12-12 after `core.device stop`), and `core.device restart` closes every app that way, so `fgo/companion.py` turns all four on over adb before each start. Screen capture was refused once and unused by a start that worked; it's allowed so its consent dialog can never block a start.
- Its main screen shows "Accessibility Service: ENABLED" and Start Service bottom right (`common/fga/`, 1732, 936), which turns into a red Stop Service once the service runs. After the accessibility service was turned back on, opening FGA started the service by itself within ~3 s, before Start Service showed: the tap is the fallback, and a run that never sees the button is fine. Whether it runs is read from Android (`ScriptRunnerService` in `dumpsys activity services`), not from the screen.
- While it runs, its round play button floats at the bottom left (over the Master's portrait in the lobby), away from every identifier the bot matches.
- Its autoskill files go in `/sdcard/FGA/` (e.g. `Rasputin QP.fga`), next to its `support/` folder.
