"""Fate/Grand Order bot entry point.

Usage: python -m fgo.bot start          launch Fate/Grand Order (or bring it to the front), closing any other running game
       python -m fgo.bot stop           force-stop Fate/Grand Order
       python -m fgo.bot back           close the current menu
       python -m fgo.bot ROUTINE ...    run routines from fgo.routines.ROUTINES, in order

Add --debug to also log each tap and wait.
"""

import sys

from core import device
from core.input import back as press_back
from core.log import logger, setup
from fgo.config import BACK_KEY, GAME
from fgo.routines import ROUTINES

log = logger(__file__)


def start():
    """Launch Fate/Grand Order. Returns True once it is in focus."""
    return device.start_game(GAME)


def stop():
    return device.stop_game(GAME)


def back():
    """Close the current menu (BACK_KEY; see fgo.config)."""
    press_back(BACK_KEY)


COMMANDS = {"start": start, "stop": stop, "back": back}


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a != "--debug"]
    setup(debug="--debug" in sys.argv[1:], run=f"{__spec__.name}-{'-'.join(names)}")
    unknown = [n for n in names if n not in COMMANDS and n not in ROUTINES]
    if not names or unknown:
        if unknown:
            print(f"Unknown: {', '.join(unknown)}")
        print(__doc__)
        print("Routines:", ", ".join(ROUTINES) or "(none yet)")
        sys.exit(1)
    for name in names:
        # Routines run with the emulator's memory kept in check (core.device.with_room).
        result = COMMANDS[name]() if name in COMMANDS else device.with_room(GAME, ROUTINES[name])
        if result is False:
            log.error(f"{name}: failed")
            sys.exit(1)
        log.info(f"{name}: ok")
