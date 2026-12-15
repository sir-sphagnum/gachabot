"""Farm Enter the Treasure Vault - Extreme (the highest QP quest) with FGA,
refilling AP with up to N blue, silver or golden apples.

Usage: python -m fgo.routines.qp [--blue N | --silver N | --gold N] [--debug]

1. The lobby, then Chaldea Gate. The lobby's banner list keeps the scroll
   it was left at, so the banner is found anywhere and scrolled to.
2. Daily Quests, likewise scrolled to in Chaldea Gate's list.
3. Extreme: the list's bottom row, where it opens. From there it's fgo.farm's.

Every list entry here moves with its list's scroll: their images are
_anywhere.
"""

from core.log import logger
from core.nav import goto, scroll_to
from fgo import launcher
from fgo.config import GAME, TEMPLATES_DIR
from fgo.farm import LIST_DOWN, LIST_UP, farm, main

log = logger(__file__)

LOBBY = TEMPLATES_DIR / "start-screen" / "lobby"
GATE = LOBBY / "chaldea-gate"

CHALDEA_GATE = LOBBY / "btn_lobby_chaldea-gate_1086-196-434-74_anywhere.png"
DAILY_QUESTS = GATE / "btn_chaldea-gate_daily-quests_1300-324-398-72_anywhere.png"
EXTREME = GATE / "daily-quests" / "btn_daily-quests_support-select_1168-236-464-42_anywhere.png"


def walk():
    """The lobby to Extreme's row in Daily Quests. True once it's on screen."""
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
    return True


def run(apples=0, fruit="blue"):
    """True once the farm is done (or AP is short with no apples to spend),
    False if a step failed. fruit: "blue", "silver" or "gold" (fgo.farm.FRUITS)."""
    return farm(walk, EXTREME, launcher.RASPUTIN_QP, apples, fruit)


if __name__ == "__main__":
    main(run, __doc__)
