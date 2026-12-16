"""Farm one quest with FGA, from its row in an open quest list to the lobby.

Routines that farm (fgo.routines.qp, christmas_lotto_2026) call farm() with
their walk from the lobby to the quest list, the quest's row and FGA's battle
config. With the game not running, farm() starts it, and the walk's
goto takes it from launch to the lobby.

1. The row opens Select Support, or with AP short, Restore AP. There, with
   apples 0 there's nothing to run: close it and stop (success). Otherwise use
   one of the farm's fruit (FRUITS: Bronzed Cobalt, the blue apple, Silver or
   Golden) for this first run; it counts towards apples. Its OK spends, so
   it's tapped once and waited on.
2. On Select Support, start FGA's script (fgo.launcher) with the config and a
   refill of the apples left. The script picks the support, starts the quest
   and repeats it until AP and the refill run out.
3. Wait for FGA's summary for as long as its run count keeps going up
   (fgo.launcher.wait_done), and close it, then Close on the game's Restore AP
   under it (which also drops the quest's repeat dialog), and the lobby
   routine walks back from the quest list.

A server reset during step 3 (fgo/notes/UI.md, Farming with FGA) leaves FGA
running behind a popup or the title. Then FGA is stopped, the game taken back
to the lobby, and all of it done again with the apples left.

Restore AP and the fruits' dialogs are the same screens for every quest;
their images live with daily-quests. Bronzed Cobalt Fruit's row also shows on
Use Fruit's own dialog (0.88), so a fruit's row is tapped only while Restore AP
shows.
"""

import argparse
import math
import sys
import time
from collections import namedtuple

from core.device import is_running, restart_with, start_game, wait_until
from core.input import capture, tap
from core.log import logger, setup
from core.nav import goto, locate, scroll_to, tap_until, wait_clear
from fgo import companion, launcher, restore_ap
from fgo.config import GAME
from fgo.restore_ap import DAILY

log = logger(__file__)

# A fruit a farm refills AP with: its row in Restore AP, the dialog the row
# opens (its identifier, and its OK, which spends), its refill button in FGA's
# launcher, and the runs one fruit gives at least. The row opens a count
# slider ("Use Fruit to Restore AP") while two or more fit, a plain question
# while only one does: below 40 AP, the farm's case, that's Golden's alone
# (fgo/notes/UI.md, daily-quests). A run
# is 40 AP on both farms; Silver Fruit fills half the AP max, Golden all of
# it: 71 and 142 on 2026-12-15 (rising with the Master's level), so 1 and 3
# runs.
Fruit = namedtuple("Fruit", "name row dialog ok refill runs")
FRUITS = {
    "blue": Fruit("Bronzed Cobalt Fruit",
                  DAILY / "btn_daily-quests_use-cobalt-fruit_686-450-740-60_anywhere.png",
                  DAILY / "info_daily-quests_use-fruit-title_674-76-572-60.png",
                  DAILY / "btn_daily-quests_use-fruit-ok_1066-830-388-88.png", launcher.BLUE, 1),
    "silver": Fruit("Silver Fruit",
                    DAILY / "btn_daily-quests_use-silver-fruit_686-635-290-52_anywhere.png",
                    DAILY / "info_daily-quests_use-fruit-title_674-76-572-60.png",
                    DAILY / "btn_daily-quests_use-fruit-ok_1066-830-388-88.png", launcher.SILVER, 1),
    "gold": Fruit("Golden Fruit",
                  DAILY / "btn_daily-quests_use-golden-fruit_686-414-290-52_anywhere.png",
                  DAILY / "info_daily-quests_use-golden-fruit_384-312-900-66.png",
                  DAILY / "btn_daily-quests_use-golden-fruit-ok_1066-800-388-88.png", launcher.GOLD, 3),
}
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


def farm(walk, quest, config, apples=0, fruit="blue", delay=1.5, tries=5):
    """Farm `quest` with FGA's `config` (a pair from fgo.launcher). True once
    FGA is done and the lobby is reached, or AP is short with no apples to
    spend; False if a step failed.

    walk: takes the game from wherever it is to where `quest` (its row) is on
        screen; True once it is.
    apples: fruit to spend at most, server resets included.
    fruit: which, a key of FRUITS.
    """
    fruit = FRUITS[fruit]
    # walk's goto then takes it from launch to the lobby (its lobby routine).
    if not is_running(GAME) and not start_game(GAME):
        log.error(f"{GAME} not started")
        return False
    for _ in range(MAX_RESETS + 1):
        if not walk():
            return False
        left = _farm(quest, config, apples, fruit, delay, tries)
        if left is None:
            return False
        if left is DONE:
            return True
        apples = left
        if not _after_reset():
            return False
    log.error(f"stopped by {MAX_RESETS + 1} server resets")
    return False


DONE = "done"


def _farm(quest, config, apples, fruit, delay, tries):
    """One go at farm(), from the quest's row: DONE, None if a step failed, or
    the apples left when a server reset cut it off."""
    hit = tap_until(quest, [SUPPORT_TITLE, restore_ap.TITLE], delay, tries)
    if not hit:
        log.error(f"{quest.name} opened neither Select Support nor Restore AP")
        return None
    if hit[0] == str(restore_ap.TITLE):
        if apples <= 0:
            log.info(f"AP short and no {fruit.name} to spend, nothing to run")
            return DONE if restore_ap.close(delay, tries) else None
        if not _restore_ap(fruit, delay, tries):
            return None
        apples -= 1
    log.info(f"on Select Support, starting FGA with {apples} {fruit.name}")
    if not launcher.start(config, fruit.refill, apples, delay, tries):
        return None
    started = time.monotonic()
    result = launcher.wait_done(RUN_STALL, delay, tries)
    if result == launcher.RESET:
        return _left(apples, fruit, time.monotonic() - started)
    if not result:
        return None
    if wait_until(lambda: locate(restore_ap.TITLE, capture()), 3) and not restore_ap.close(delay, tries):
        return None
    log.info("FGA done, back to the lobby")
    if not goto(GAME, "lobby"):
        log.error("lobby not reached")
        return None
    return DONE


def _left(apples, fruit, seconds):
    """The apples still to spend after a reset `seconds` into FGA's script,
    or None when its run count can't be read. Each fruit.runs runs (rounded
    up) are taken to have cost one: some ran on AP or on a fruit's leftover
    instead, which leaves apples unspent, never too many spent."""
    runs = launcher.runs_done(capture())
    if runs is None:
        log.error("server reset, and FGA's run count not readable")
        return None
    # A third digit can be misread (fgo.launcher, RUNS_X): if it's read short,
    # the time says better.
    runs = max(runs, int(seconds // RUN_SECONDS))
    left = max(0, apples - math.ceil(runs / fruit.runs))
    log.warning(f"server reset after {runs} runs, farming on with {left} of {apples} {fruit.name}")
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
    """A farming routine's command line: one of --blue N, --silver N or
    --gold N (default 0 blue), and --debug."""
    p = argparse.ArgumentParser(description=doc.split("\n\n")[0])
    apples = p.add_mutually_exclusive_group()
    for fruit in FRUITS:
        apples.add_argument(f"--{fruit}", type=int, metavar="N",
                            help=f"{FRUITS[fruit].name} to spend at most")
    p.add_argument("--debug", action="store_true")
    a = p.parse_args()
    setup(debug=a.debug, run=sys.modules["__main__"].__spec__.name)
    fruit = next((f for f in FRUITS if getattr(a, f) is not None), "blue")
    sys.exit(0 if run(getattr(a, fruit) or 0, fruit) else 1)


def _restore_ap(fruit, delay, tries):
    """Use one `fruit` from Restore AP. True once Select Support shows."""
    log.info(f"AP short, using a {fruit.name}")
    if not scroll_to(fruit.row, FRUIT_UP):
        log.error(f"{fruit.name} not in Restore AP")
        return False
    if not tap_until(fruit.row, fruit.dialog, delay, tries, popups=False):
        log.error(f"{fruit.name}'s dialog didn't open")
        return False
    ok = locate(fruit.ok, capture())
    if not ok:
        log.error(f"{fruit.name}'s OK not on screen")
        return False
    tap(ok[0], ok[1])  # spends the fruit: tapped once
    if not wait_clear(SUPPORT_TITLE, 20):
        log.error("Select Support didn't follow the fruit")
        return False
    return True
