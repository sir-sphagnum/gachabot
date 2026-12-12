"""Farm Enter the Treasure Vault - Extreme (the highest QP quest) with FGA:
pick the quest, then start FGA's battle script with a refill of blue apples.

Usage: python -m fgo.routines.qp [--blues N] [--debug]

1. The lobby, then Chaldea Gate. The lobby's banner list keeps the scroll
   it was left at, so the banner is found anywhere and scrolled to.
2. Daily Quests, likewise scrolled to in Chaldea Gate's list.
3. Extreme: the list's bottom row, where it opens. It opens Select Support,
   or with AP short, Restore AP. There, with --blues 0 (the default) there's
   nothing to run: close it and stop (success). Otherwise use one Bronzed
   Cobalt Fruit (blue apple) for this first run; it counts towards N. Its OK
   spends, so it's tapped once and waited on.
4. On Select Support, FGA's play button opens its launcher (the battle
   config the user chose, Rasputin QP). Refill: Blue, the count brought to
   0 with -, then + for each blue apple left. OK starts the script, which
   picks the support, starts the quest and repeats it until AP and the
   refill run out.
5. Wait for FGA's summary (its OK with the launcher closed), then OK on it, Close on the game's Restore AP under it (which also drops the
   quest's repeat dialog), and the lobby routine walks back from Daily
   Quests.

Every list entry here moves with its list's scroll: their images are
_anywhere. Bronzed Cobalt Fruit's row also shows on Use Fruit's own dialog
(0.88), so it's tapped only while Restore AP shows.
"""

import argparse
import sys

from core.device import wait_until
from core.input import capture, tap
from core.log import logger, setup
from core.nav import goto, locate, scroll_to, tap_until, wait_clear
from core.vision import diff
from fgo.config import GAME, TEMPLATES_DIR

log = logger(__file__)

LOBBY = TEMPLATES_DIR / "start-screen" / "lobby"
GATE = LOBBY / "chaldea-gate"
DAILY = GATE / "daily-quests"
SUPPORT = DAILY / "support-select"
FGA = TEMPLATES_DIR / "common" / "fga"

CHALDEA_GATE = LOBBY / "btn_lobby_chaldea-gate_1086-196-434-74_anywhere.png"
DAILY_QUESTS = GATE / "btn_chaldea-gate_daily-quests_1300-324-398-72_anywhere.png"
EXTREME = DAILY / "btn_daily-quests_support-select_1168-236-464-42_anywhere.png"
RESTORE_AP = DAILY / "info_daily-quests_restore-ap-title_830-52-260-56.png"
RESTORE_AP_CLOSE = DAILY / "btn_daily-quests_restore-ap-close_792-884-336-84.png"
COBALT = DAILY / "btn_daily-quests_use-cobalt-fruit_686-450-740-60_anywhere.png"
USE_FRUIT = DAILY / "info_daily-quests_use-fruit-title_674-76-572-60.png"
USE_FRUIT_OK = DAILY / "btn_daily-quests_use-fruit-ok_1066-830-388-88.png"
SUPPORT_TITLE = SUPPORT / "info_support-select_title_1384-10-520-82.png"

PLAY = FGA / "btn_fga_play_10-1024-62-46.png"  # only while FGA's script isn't running
LAUNCHER = FGA / "info_fga_refill-label_886-32-78-28.png"
BLUE = FGA / "btn_fga_blue_1212-66-56-32.png"
BLUE_ON = FGA / "info_fga_blue-on_1212-66-56-32.png"  # Blue outlined: 1.00 picked, no match unpicked
REFILL_0 = FGA / "info_fga_refill-0_1276-30-30-34.png"
MINUS = FGA / "btn_fga_minus_1228-30-30-32.png"
PLUS = FGA / "btn_fga_plus_1326-30-30-32.png"
OK = FGA / "btn_fga_ok_1318-956-48-32.png"
COUNT_BOX = (1276, 30, 30, 34)
COUNT_CHANGED = 5  # diff over COUNT_BOX: 0 -> 1 read 11.6, an unchanged count ~0
MAX_REFILL = 50    # - taps to bring the count to 0, more than FGA was ever left at
RUN_SECONDS = 240  # a run of Extreme took 2:58 on average (2026-12-12)
STARTED = 15       # seconds after OK for FGA's play icon to turn into pause
AP_MAX, AP_COST = 142, 40  # at account level 151

# Swipes (x1, y1, x2, y2): down shows a list's top, up its bottom.
LIST_DOWN = (1400, 300, 1400, 900)
LIST_UP = (1400, 900, 1400, 250)
FRUIT_UP = (960, 760, 960, 250)  # Restore AP's item list, Bronzed Cobalt below the fold


def run(blues=0, delay=1.5, tries=5):
    """True once FGA's script is started on Extreme (or AP is short with no
    blues to spend), False if a step failed.

    blues: blue apples FGA may eat, one of them here when AP is short.
    """
    if not goto(GAME, "lobby"):
        log.error("lobby not reached")
        return False
    if not scroll_to(CHALDEA_GATE, LIST_DOWN) or not goto(GAME, "chaldea-gate", here="lobby"):
        log.error("chaldea-gate not reached")
        return False
    if not scroll_to(DAILY_QUESTS, LIST_DOWN) or not goto(GAME, "daily-quests", here="chaldea-gate"):
        log.error("daily-quests not reached")
        return False
    if not scroll_to(EXTREME, LIST_UP):
        log.error("Treasure Vault - Extreme not found in Daily Quests")
        return False
    hit = tap_until(EXTREME, [SUPPORT_TITLE, RESTORE_AP], delay, tries)
    if not hit:
        log.error("Extreme opened neither Select Support nor Restore AP")
        return False
    if hit[0] == str(RESTORE_AP):
        if blues == 0:
            log.info("AP short and no blue apples to spend, nothing to run")
            if not tap_until(RESTORE_AP_CLOSE, lambda s: not locate(RESTORE_AP, s), delay, tries,
                             popups=False):
                log.error("Restore AP not closed")
                return False
            return True
        if not _restore_ap(delay, tries):
            return False
        blues -= 1
    log.info(f"on Select Support, starting FGA with {blues} blue apples")
    if not _start_fga(blues, delay, tries):
        return False
    return _finish(blues, delay, tries)


def _restore_ap(delay, tries):
    """Use one Bronzed Cobalt Fruit from Restore AP. True once Select Support shows."""
    log.info("AP short, using a Bronzed Cobalt Fruit")
    if not scroll_to(COBALT, FRUIT_UP):
        log.error("Bronzed Cobalt Fruit not in Restore AP")
        return False
    if not tap_until(COBALT, USE_FRUIT, delay, tries, popups=False):
        log.error("Use Fruit to Restore AP didn't open")
        return False
    ok = locate(USE_FRUIT_OK, capture())
    if not ok:
        log.error("Use Fruit's OK not on screen")
        return False
    tap(ok[0], ok[1])  # spends the fruit: tapped once
    if not wait_clear(SUPPORT_TITLE, 20):
        log.error("Select Support didn't follow the fruit")
        return False
    return True


def _start_fga(blues, delay, tries):
    """Open FGA's launcher, set its refill to `blues` blue apples, and press OK."""
    if not tap_until(PLAY, LAUNCHER, delay, tries, popups=False):
        log.error("FGA's launcher didn't open (is its service running?)")
        return False
    if not locate(BLUE_ON, capture()) and not tap_until(BLUE, BLUE_ON, delay, tries, popups=False):
        log.error("FGA's refill not set to Blue")
        return False
    for _ in range(MAX_REFILL):  # the launcher keeps the count from the last run
        if locate(REFILL_0, capture()):
            break
        if not _step(MINUS, delay):
            log.error("FGA's refill count didn't go down")
            return False
    else:
        log.error(f"FGA's refill count not 0 after {MAX_REFILL} taps on -")
        return False
    for i in range(blues):
        if not _step(PLUS, delay):
            log.error(f"FGA's refill count stuck at {i}")
            return False
    log.info(f"FGA refill: {blues} blue apples, starting the script")
    if not tap_until(OK, lambda s: not locate(LAUNCHER, s), delay, tries, popups=False):
        log.error("FGA's launcher didn't close on OK")
        return False
    return True


def _finish(blues, delay, tries):
    """Wait for FGA's script to end, close its summary and Restore AP, and
    go back to the lobby."""
    # Right after OK the play icon still shows for a moment: a wait that
    # looked for it at once took FGA for done before it started (2026-12-12).
    if not wait_until(lambda: not locate(PLAY, capture()), STARTED, interval=1):
        log.error(f"FGA's script not started {STARTED}s after OK")
        return False
    runs = AP_MAX // AP_COST + blues + 1
    log.info(f"FGA running, waiting up to {runs} runs for it to end")
    # FGA drives the game meanwhile, so nothing here taps or closes popups.
    # Its script ends on a summary with OK, the launcher's OK; its lines
    # differ (no average time after one run), and its play icon moves up
    # under Android's navigation bar, so neither marks the end.
    if not wait_until(lambda: _summary(capture()), runs * RUN_SECONDS, interval=10):
        log.error(f"FGA still running after {runs * RUN_SECONDS}s")
        return False
    if not tap_until(OK, lambda s: not _summary(s), delay, tries, popups=False):
        log.error("FGA's summary not closed")
        return False
    if wait_until(lambda: locate(RESTORE_AP, capture()), 3):
        if not tap_until(RESTORE_AP_CLOSE, lambda s: not locate(RESTORE_AP, s), delay, tries,
                         popups=False):
            log.error("Restore AP not closed")
            return False
    log.info("FGA done, back to the lobby")
    if not goto(GAME, "lobby"):
        log.error("lobby not reached")
        return False
    return True


def _summary(screen):
    """FGA's end-of-script summary: its OK showing with the launcher closed."""
    return locate(OK, screen) and not locate(LAUNCHER, screen)


def _step(button, delay):
    """Tap one of the refill count's - or + and wait for the count to change."""
    before = capture()
    hit = locate(button, before)
    if not hit:
        return False
    tap(hit[0], hit[1])
    return wait_until(lambda: diff(before, capture(), COUNT_BOX) > COUNT_CHANGED, delay) is not None


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--blues", type=int, default=0)
    p.add_argument("--debug", action="store_true")
    a = p.parse_args()
    setup(debug=a.debug, run=__spec__.name)
    sys.exit(0 if run(blues=a.blues) else 1)
