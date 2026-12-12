"""FGA (Fate/Grand Automata), the app Fate/Grand Order runs beside.

Usage: python -m fgo.companion     start FGA's service, if it isn't running

fgo's lobby routine calls ensure() first, so every way the bot starts or
walks the game (fgo.bot, core.device start/restart, core.nav) brings FGA up.
FGA isn't in core.device.GAMES, so starting another game leaves it running,
its overlay button over that game's screen: stop it by hand.
"""

import sys

from core.adb import adb
from core.device import start_game
from core.log import logger, setup
from core.nav import tap_until
from fgo.config import GAME, TEMPLATES_DIR

log = logger(__file__)

PACKAGE = "io.github.fate_grand_automata"
# The foreground service behind FGA's overlay play button: running while its
# main screen offers Stop Service, gone while it offers Start Service.
SERVICE = "ScriptRunnerService"
ACCESSIBILITY = f"{PACKAGE}/.accessibility.TapperService"
START_SERVICE = TEMPLATES_DIR / "common" / "fga" / "btn_fga_start-service_1732-936-170-62.png"


def running():
    return SERVICE in adb("shell", "dumpsys", "activity", "services", PACKAGE)


def grant():
    """Turn on everything FGA needs to start its service, as the user had it:
    its accessibility service, which Android drops whenever FGA is
    force-stopped (core.device's restart closes every app that way), drawing
    over other apps, its notification, and screen capture, so no consent
    dialog can stop it. Each is a no-op when already on."""
    enabled = adb("shell", "settings", "get", "secure", "enabled_accessibility_services")
    services = [s for s in enabled.split(":") if s and s != "null"]
    if ACCESSIBILITY not in services:
        adb("shell", "settings", "put", "secure", "enabled_accessibility_services",
            ":".join(services + [ACCESSIBILITY]))
        log.info("turned FGA's accessibility service on")
    adb("shell", "settings", "put", "secure", "accessibility_enabled", "1")
    adb("shell", "appops", "set", PACKAGE, "SYSTEM_ALERT_WINDOW", "allow")
    adb("shell", "appops", "set", PACKAGE, "PROJECT_MEDIA", "allow")
    adb("shell", "pm", "grant", PACKAGE, "android.permission.POST_NOTIFICATIONS")


def start():
    """Start FGA's service from FGA's main screen, which takes the front.
    True once it runs."""
    if running():
        return True
    grant()
    # monkey's launch did nothing on Waydroid; am start with the launcher
    # activity, looked up since an update can rename it, brings FGA up.
    component = adb("shell", "cmd", "package", "resolve-activity", "--brief",
                    "-c", "android.intent.category.LAUNCHER", PACKAGE).splitlines()[-1]
    adb("shell", "am", "start", "-n", component)
    if tap_until(START_SERVICE, lambda screen: running(), delay=3, popups=False) is None:
        log.error("FGA's service didn't start")
        return False
    log.info("FGA's service started")
    return True


def ensure():
    """FGA's service running and the game in front. True once both are."""
    if running():
        return True
    return start() and start_game(GAME)


if __name__ == "__main__":
    setup(run=__spec__.name)
    sys.exit(0 if ensure() else 1)
