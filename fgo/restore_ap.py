"""Restore AP and the exchange it opens (Bronze Saplings and AP into Bronzed
Cobalt Fruit): the images and the close shared by the lobby's spec, the farms
(fgo.farm) and fgo.routines.make_blue.

The lobby's AP plus and a quest with AP short open the same dialogs. Their
images live with daily-quests, where they were first cut.
"""

from core.log import logger
from core.nav import dialog, locate, tap_until
from fgo.config import TEMPLATES_DIR

log = logger(__file__)

DAILY = TEMPLATES_DIR / "start-screen" / "lobby" / "chaldea-gate" / "daily-quests"

TITLE = DAILY / "info_daily-quests_restore-ap-title_830-52-260-56.png"
CLOSE = DAILY / "btn_daily-quests_restore-ap-close_792-884-336-84.png"
EXCHANGE = DAILY / "btn_daily-quests_restore-ap-exchange_1250-886-170-40.png"
EXCHANGE_0 = DAILY / "info_daily-quests_exchange-0_1346-931-32-38.png"  # the count on EXCHANGE

# The exchange dialog. Its item line, so no other exchange is taken for it.
COBALT = DAILY / "info_daily-quests_exchange-cobalt_720-204-686-36.png"
CANCEL = DAILY / "btn_daily-quests_exchange-cancel_534-850-334-86.png"
PLUS = DAILY / "btn_daily-quests_exchange-plus_1334-426-50-54.png"
AT_MAX = DAILY / "info_daily-quests_exchange-at-max_1260-424-56-54.png"  # the slider's knob, far right
CONFIRM = DAILY / "btn_daily-quests_exchange-confirm_1050-848-336-88.png"  # spends
RECEIVED = DAILY / "info_daily-quests_exchange-received_616-502-692-46.png"
RECEIVED_CLOSE = DAILY / "btn_daily-quests_exchange-received-close_766-798-388-86.png"

# "News" still matches beside all three (0.96), so the lobby's spec closes
# them before it counts the lobby (Rule 1).
DIALOGS = {
    "exchange-received": dialog(RECEIVED, RECEIVED_CLOSE),
    "exchange": dialog(COBALT, CANCEL),
    "restore-ap": dialog(TITLE, CLOSE),
}


def close(delay=1.5, tries=5):
    """Close Restore AP. True once it's gone."""
    if not tap_until(CLOSE, lambda s: not locate(TITLE, s), delay, tries, popups=False):
        log.error("Restore AP not closed")
        return False
    return True
