"""Get to the Fate/Grand Order lobby (the Chaldea terminal) from wherever the
game is: just launched, its start screens, or any menu.

Usage: python -m fgo.routines.lobby [--debug]

The loop is core.lobby's; this module holds Fate/Grand Order's spec. core.nav
loads it by name as the game's lobby routine, the start of every menu walk,
so keep its path, run() and popups().

- Launch shows a servant's profile under "LOADING." and Fou, then "Please
  Tap the Screen" on it: the launch-tip popup, closed by that line. Then the
  title, whose "Touch Screen" fades fully in and out, so it's tapped as a
  point.
- The lobby is the word "News" top left, which the HUD never hides. The
  quit dialog doesn't dim it, so it matches under it at 1.00: it's a lobby
  dialog, checked before the lobby (core.lobby step 4).
- FGA runs beside the game: run() starts its service first, so every start
  and menu walk brings it up (fgo.companion).
"""

import sys

from core.lobby import Lobby, StartScreen
from core.log import setup
from core.nav import dialog
from fgo import companion, restore_ap
from fgo.config import BACK_KEY, GAME, TEMPLATES_DIR

START = TEMPLATES_DIR / "start-screen"
LOBBY = START / "lobby"
LOGIN_CLOSE = LOBBY / "btn_lobby_login-bonus-close_766-800-388-88.png"

SPEC = Lobby(
    game=GAME,
    back_key=BACK_KEY,
    # The word "News" only: the button's frame is every menu's Close (0.87
    # whole), and MENU shows on Chaldea Gate and Daily Quests too.
    indicator=[LOBBY / "info_lobby_news_104-38-118-46.png"],
    start=StartScreen(
        # "©TYPE-MOON / FGO PROJECT", bottom right; the CONNECTING bar covers
        # it as soon as a tap takes.
        identify=[START / "info_start-screen_copyright_1456-1008-432-46_white.png"],
        tap=(960, 918),  # centre of "Touch Screen", which pulses from full to nothing
        load=60,  # the tap to the lobby took ~12 s (CONNECTING, white fade)
    ),
    dialogs={
        # "Close the application?", opened by Back in the lobby. Cancel, never
        # Close App. Cancel is data-update's Cancel too (0.98), so only the
        # question identifies it.
        "quit": dialog(LOBBY / "info_lobby_quit-text_628-470-662-76.png",
                       LOBBY / "btn_lobby_quit-cancel_464-800-392-90.png"),
        # The day's login bonuses, over the lobby after the 04:00 UTC reset.
        # Their Close is data-updated's (0.98), so each is told by its text:
        # the consecutive one by its title, an event's (whose art changes with
        # the event) by its "Please claim the reward(s)" line, placed by the
        # event's layout.
        "login-bonus": dialog(LOBBY / "info_lobby_login-bonus-title_500-168-820-66.png",
                              LOGIN_CLOSE),
        "event-login-bonus": dialog(
            LOBBY / "info_lobby_event-login-bonus-claim_636-706-350-32_anywhere.png", LOGIN_CLOSE),
        **restore_ap.DIALOGS,  # opened by the AP plus
    },
    launch=60,  # launch to the launch tip took ~6 s, then ~3 s to the title
    # friend-points opened ~1 s after the lobby, missions-updated over 4 s
    # after it, the event's login bonus over 9 s after the consecutive one closed.
    settle=15,
    quiet_after={
        "data-update": 300,  # a 98.86 MB update took under 5 s
        "data-updated": 300,  # its Close downloads too, then goes to the title
        "event-ended": 60,  # its Close goes to the title
        "resume-battle": 60,  # its Abort goes to the lobby over a white screen
    },
)

popups = SPEC.popups


def run():
    return companion.ensure() and SPEC.run()


if __name__ == "__main__":
    setup(debug="--debug" in sys.argv[1:], run=__spec__.name)
    sys.exit(0 if run() else 1)
