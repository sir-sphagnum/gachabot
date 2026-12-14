"""Turn AP into as many Bronzed Cobalt Fruit ("blue apples") as it allows,
each for 40 AP and 1 Bronze Sapling, then go back to the lobby.

Usage: python -m fgo.routines.make_blue [--debug]

1. The lobby, then the plus left of the AP bar: Restore AP.
2. Exchange, whose count is how many can be made now. 0: nothing to make, so
   close Restore AP and stop (success).
3. Raise the slider, which opens at 1, to its max.
4. Exchange in that dialog spends, so it's tapped once and waited on (Rule 2).
5. Close the result, then Restore AP, and the lobby.
"""

import sys

from core.device import wait_until
from core.input import capture, tap
from core.log import logger, setup
from core.nav import goto, locate, tap_until, wait_clear
from core.vision import diff
from fgo import restore_ap
from fgo.config import GAME, TEMPLATES_DIR

log = logger(__file__)

AP_PLUS = TEMPLATES_DIR / "start-screen" / "lobby" / "btn_lobby_ap-plus_226-1022-44-42.png"

ZERO = 0.9  # score for the count's 0 (common: Reading a zero); 2 scored 0.45, others weren't seen
AMOUNT_BOX = (1444, 704, 44, 42)  # the number of fruit the exchange makes
AMOUNT_CHANGED = 10  # diff over AMOUNT_BOX: 1 -> 2 reads 37.6, an unchanged one 0
MAX_STEPS = 10  # + taps at most; full AP (142) makes 3, so 2 taps


def run(delay=1.5, tries=5):
    """True once the fruit are made (or there's AP for none) and the game is
    back in the lobby, False if a step failed.

    delay, tries: as in core.nav.tap_until, for each tap.
    """
    if not goto(GAME, "lobby"):
        log.error("lobby not reached")
        return False
    if not tap_until(AP_PLUS, restore_ap.TITLE, delay, tries):
        log.error("Restore AP didn't open")
        return False
    hit = tap_until(restore_ap.EXCHANGE, [restore_ap.COBALT, _none], delay, tries)
    if not hit:
        log.error("the exchange didn't open")
        return False
    if hit[0] == _none:
        log.info("AP or saplings short, no blue apples to make")
    elif not _exchange(delay, tries):
        return False
    if not restore_ap.close(delay, tries):
        return False
    if not goto(GAME, "lobby"):
        log.error("lobby not reached")
        return False
    return True


def _none(screen):
    """Restore AP showing with 0 on its Exchange."""
    return locate(restore_ap.TITLE, screen) and locate(restore_ap.EXCHANGE_0, screen, ZERO)


def _exchange(delay, tries):
    """Make the most the open exchange dialog allows. True once Restore AP is back."""
    if not _to_max(delay, tries):
        return False
    confirm = locate(restore_ap.CONFIRM, capture())
    if not confirm:
        log.error("the exchange's confirm not on screen")
        return False
    log.info("exchanging")
    tap(confirm[0], confirm[1])  # spends AP and saplings: tapped once
    if not wait_clear(restore_ap.RECEIVED, 20):
        log.error("no result after the exchange")
        return False
    if not tap_until(restore_ap.RECEIVED_CLOSE, restore_ap.TITLE, delay, tries, popups=False):
        log.error("the exchange's result not closed")
        return False
    log.info("blue apples made")
    return True


def _to_max(delay, tries):
    """Raise the amount until the slider's knob is at its right end. True once it is."""
    for step in range(MAX_STEPS):
        screen = capture()
        if locate(restore_ap.AT_MAX, screen):
            log.info(f"amount at its max, {step + 1}")
            return True
        for _ in range(tries):
            plus = locate(restore_ap.PLUS, screen)
            if plus:
                tap(plus[0], plus[1])
            if wait_until(lambda: diff(screen, capture(), AMOUNT_BOX) > AMOUNT_CHANGED, delay):
                break
        else:
            # Where the knob sits with a max of 1 hasn't been seen: an amount
            # that + can't raise is at its max wherever the knob is.
            log.info(f"amount doesn't go up, taking {step + 1}")
            return True
    log.error(f"amount not at its max after {MAX_STEPS} steps")
    return False


if __name__ == "__main__":
    setup(debug="--debug" in sys.argv[1:], run=__spec__.name)
    sys.exit(0 if run() else 1)
