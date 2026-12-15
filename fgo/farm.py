"""Farm one quest with FGA, from its row in an open quest list to the lobby.

Routines that farm (fgo.routines.qp, christmas_lotto_2026) call farm() with
their walk from the lobby to the quest list, the quest's row and FGA's battle
config. With the game not running, farm() starts it, and the walk's
goto takes it from launch to the lobby.

1. The row opens Select Support, or with AP short, Restore AP. There, with
   blues 0 there's nothing to run: close it and stop (success). Otherwise use
   one Bronzed Cobalt Fruit (blue apple) for this first run; it counts towards
   blues. Its OK spends, so it's tapped once and waited on.
2. On Select Support, start FGA's script (fgo.launcher) with the config and a
   refill of the blue apples left. The script picks the support, starts the
   quest and repeats it until AP and the refill run out.
3. Wait for FGA's summary for as long as its run count keeps going up
   (fgo.launcher.wait_done), and close it, then Close on the game's Restore AP
   under it (which also drops the quest's repeat dialog), and the lobby
   routine walks back from the quest list.

A server reset during step 3 (fgo/notes/UI.md, Farming with FGA) leaves FGA
running behind a popup or the title. Then FGA is stopped, the game taken back
to the lobby, and all of it done again with the blue apples left.

Restore AP and Use Fruit are the same screens for every quest; their images
live with daily-quests. Bronzed Cobalt Fruit's row also shows on Use Fruit's
own dialog (0.88), so it's tapped only while Restore AP shows.
"""

import argparse
import sys
import time

from core.device import is_running, restart_with, start_game, wait_until
from core.input import capture, tap
from core.log import logger, setup
from core.nav import goto, locate, scroll_to, tap_until, wait_clear
from fgo import companion, launcher, restore_ap
from fgo.config import GAME
from fgo.restore_ap import DAILY

log = logger(__file__)

COBALT = DAILY / "btn_daily-quests_use-cobalt-fruit_686-450-740-60_anywhere.png"
USE_FRUIT = DAILY / "info_daily-quests_use-fruit-title_674-76-572-60.png"
USE_FRUIT_OK = DAILY / "btn_daily-quests_use-fruit-ok_1066-830-388-88.png"
SUPPORT_TITLE = DAILY / "support-select" / "info_support-select_title_1384-10-520-82.png"

RUN_SECONDS = 240  # a run took 2:58 on average on Extreme (2026-12-12), 3:13 on the lotto (2026-12-13)
MAX_RESETS = 3  # resets to farm on after: a day has two, and a farm of 100 apples takes ~6 h
# FGA's script counts as hung once this long passes with no run finished.
# Runs that went long: the lost fight on 2026-12-14 (16 turns), the support
# search after a restart (fgo/notes/UI.md, Farming with FGA).
RUN_STALL = 3 * RUN_SECONDS

# Swipes (x1, y1, x2, y2): down shows a list's top, up its bottom.
LIST_DOWN = (1400, 300, 1400, 900)
LIST_UP = (1400, 900, 1400, 250)
FRUIT_UP = (960, 760, 960, 250)  # Restore AP's item list, Bronzed Cobalt below the fold


def farm(walk, quest, config, blues=0, delay=1.5, tries=5):
    """Farm `quest` with FGA's `config` (a pair from fgo.launcher). True once
    FGA is done and the lobby is reached, or AP is short with no blues to
    spend; False if a step failed.

    walk: takes the game from wherever it is to where `quest` (its row) is on
        screen; True once it is.
    blues: blue apples to spend at most, server resets included.
    """
    # walk's goto then takes it from launch to the lobby (its lobby routine).
    if not is_running(GAME) and not start_game(GAME):
        log.error(f"{GAME} not started")
        return False
    for _ in range(MAX_RESETS + 1):
        if not walk():
            return False
        left = _farm(quest, config, blues, delay, tries)
        if left is None:
            return False
        if left is DONE:
            return True
        blues = left
        if not _after_reset():
            return False
    log.error(f"stopped by {MAX_RESETS + 1} server resets")
    return False


DONE = "done"


def _farm(quest, config, blues, delay, tries):
    """One go at farm(), from the quest's row: DONE, None if a step failed, or
    the blue apples left when a server reset cut it off."""
    hit = tap_until(quest, [SUPPORT_TITLE, restore_ap.TITLE], delay, tries)
    if not hit:
        log.error(f"{quest.name} opened neither Select Support nor Restore AP")
        return None
    if hit[0] == str(restore_ap.TITLE):
        if blues <= 0:
            log.info("AP short and no blue apples to spend, nothing to run")
            return DONE if restore_ap.close(delay, tries) else None
        if not _restore_ap(delay, tries):
            return None
        blues -= 1
    log.info(f"on Select Support, starting FGA with {blues} blue apples")
    if not launcher.start(config, blues, delay, tries):
        return None
    started = time.monotonic()
    result = launcher.wait_done(RUN_STALL, delay, tries)
    if result == launcher.RESET:
        return _left(blues, time.monotonic() - started)
    if not result:
        return None
    if wait_until(lambda: locate(restore_ap.TITLE, capture()), 3) and not restore_ap.close(delay, tries):
        return None
    log.info("FGA done, back to the lobby")
    if not goto(GAME, "lobby"):
        log.error("lobby not reached")
        return None
    return DONE


def _left(blues, seconds):
    """The blue apples still to spend after a reset `seconds` into FGA's script,
    or None when its run count can't be read. Each run is taken to have cost
    one: some ran on AP instead, which leaves apples unspent, never too many
    spent."""
    runs = launcher.runs_done(capture())
    if runs is None:
        log.error("server reset, and FGA's run count not readable")
        return None
    # Counts of 100 and up were never seen: if one is read short, the time
    # says better.
    runs = max(runs, int(seconds // RUN_SECONDS))
    left = max(0, blues - runs)
    log.warning(f"server reset after {runs} runs, farming on with {left} of {blues} blue apples")
    return left


def _after_reset():
    """Stop FGA's script and take the game to the lobby. True once it's there."""
    if not companion.stop():
        log.error("FGA not stopped")
        return False
    if goto(GAME, "lobby"):
        return True
    log.warning("lobby not reached, restarting the device")
    return restart_with(GAME)


def main(run, doc):
    """A farming routine's command line: --blues N and --debug."""
    p = argparse.ArgumentParser(description=doc.split("\n\n")[0])
    p.add_argument("--blues", type=int, default=0, help="blue apples to spend at most (default 0)")
    p.add_argument("--debug", action="store_true")
    a = p.parse_args()
    setup(debug=a.debug, run=sys.modules["__main__"].__spec__.name)
    sys.exit(0 if run(a.blues) else 1)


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
