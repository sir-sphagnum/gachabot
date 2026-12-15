"""Farm the Christmas 2026 event's Helping the Helper Elves - Foreign
Delicacies (Lv 90++, Lancers, 40 AP) with FGA, refilling AP with up to N blue,
silver or golden apples. The event ends 2026-12-24.

Usage: python -m fgo.routines.christmas_lotto_2026 [--blue N | --silver N | --gold N] [--debug]

1. The lobby, then the event's banner, found anywhere and scrolled to: the
   lobby's banner list keeps the scroll it was left at.
2. The quest's row. The event's list opens on the quest played last, which is
   this one while it's the only one farmed; after another quest, or new ones
   unlocking, it can be above or below, so both ways are searched. From there
   it's fgo.farm's.
"""

from core.log import logger
from core.nav import goto, scroll_to
from fgo import launcher
from fgo.config import GAME, TEMPLATES_DIR
from fgo.farm import LIST_DOWN, LIST_UP, farm, main

log = logger(__file__)

LOBBY = TEMPLATES_DIR / "start-screen" / "lobby"
EVENT = LOBBY / "btn_lobby_christmas-2026_1004-280-370-112_anywhere.png"
# The row's "Lv.90++" and Lancer icon, not its title: the game draws the title
# at two widths, and an image of one scores 0.42 on the other.
QUEST = (LOBBY / "christmas-2026"
         / "btn_christmas-2026_support-select_1672-280-172-92_anywhere.png")


def walk():
    """The lobby to the quest's row in the event's list. True once it's on screen."""
    if not goto(GAME, "lobby"):
        log.error("lobby not reached")
        return False
    if not scroll_to(EVENT, LIST_DOWN) or not goto(GAME, "christmas-2026", here="lobby"):
        log.error("christmas-2026 not reached")
        return False
    if not scroll_to(QUEST, LIST_UP) and not scroll_to(QUEST, LIST_DOWN):
        log.error("Foreign Delicacies not found in the event's quest list")
        return False
    return True


def run(apples=0, fruit="blue"):
    """True once the farm is done (or AP is short with no apples to spend),
    False if a step failed. fruit: "blue", "silver" or "gold" (fgo.farm.FRUITS)."""
    return farm(walk, QUEST, launcher.CHRISTMAS_LOTTO_2026, apples, fruit)


if __name__ == "__main__":
    main(run, __doc__)
