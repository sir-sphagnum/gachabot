"""FGA's script launcher: pick the battle config, set the refill, start the
script, wait for it to end or for a server reset to cut it off. Routines that
farm with FGA call start() on Select Support, then wait_done(). Starting FGA itself is fgo.companion's.
"""

import time
from functools import cache

import numpy as np

from core.device import wait_until
from core.input import capture, tap
from core.log import logger
from core.nav import locate, tap_until
from core.vision import diff, find, load
from fgo.config import TEMPLATES_DIR

log = logger(__file__)

FGA = TEMPLATES_DIR / "common" / "fga"

# A config's row in the launcher's list: (the row unpicked, the row picked).
# Picked turns white on dark into dark on light blue, so neither image matches
# the other state (at most 0.54). _anywhere: a new config moves the rows.
RASPUTIN_QP = (FGA / "btn_fga_rasputin-qp_564-64-104-22_anywhere.png",
               FGA / "info_fga_rasputin-qp-on_564-31-104-22_anywhere.png")
CHRISTMAS_LOTTO_2026 = (FGA / "btn_fga_christmas-lotto-2026_564-31-178-22_anywhere.png",
                        FGA / "info_fga_christmas-lotto-2026-on_564-31-178-22_anywhere.png")

PLAY = FGA / "btn_fga_play_10-1024-62-46.png"  # only while FGA's script isn't running
LAUNCHER = FGA / "info_fga_refill-label_886-32-78-28.png"
# A refill fruit's button: (unpicked, picked). Picked is outlined: 1.00
# picked, no match unpicked.
BLUE = (FGA / "btn_fga_blue_1212-66-56-32.png", FGA / "info_fga_blue-on_1212-66-56-32.png")
SILVER = (FGA / "btn_fga_silver_1261-66-56-32.png", FGA / "info_fga_silver-on_1261-66-56-32.png")
GOLD = (FGA / "btn_fga_gold_1311-66-56-32.png", FGA / "info_fga_gold-on_1311-66-56-32.png")
REFILL_0 = FGA / "info_fga_refill-0_1276-30-30-34.png"
MINUS = FGA / "btn_fga_minus_1228-30-30-32.png"
PLUS = FGA / "btn_fga_plus_1326-30-30-32.png"
OK = FGA / "btn_fga_ok_1318-956-48-32.png"
COUNT_BOX = (1276, 30, 30, 34)
COUNT_CHANGED = 1.7  # diff over COUNT_BOX: 5 -> 6 reads 3.43, the least of any step to 99; an unchanged count 0
MAX_REFILL = 200   # - taps to bring the count to 0: it was left above 100 once
STEP_PAUSE = 0.5   # seconds after a step: at this pace 91 and 93 taps moved the count by exactly that; without it 100 - taps left 8

# The runs finished, on FGA's floating button while its script runs: up to
# three digits, each place's left edge in RUNS_X. They're light blue on a
# see-through button, so they're read as the darker of blue and green, which
# stands out over any backdrop: in colour 5 was taken for 6 over gold. A right
# digit scored at least 0.90, an empty place at most 0.62, over 60 counts from
# 0 to 68.
RUNS = FGA / "runs"  # 0.png to 9.png, cut that way, grey
RUNS_X, RUNS_Y, RUNS_W, RUNS_H = (52, 60, 67), 1036, 8, 10
RUNS_MATCH = 0.8
# The third digit sits 7 px after the second, and the button's circle clips it
# (fgo/notes/UI.md, FGA), so it's matched on the part the circle shows, less
# its first column, where the second digit's edge is. On 102, its 2 scored
# 0.93 (next best 0.64); an empty third place at most 0.37 on 4 saved counts.
# Masked, 5, 6 and 8 score up to 0.87 on each other, so a misread is possible:
# wait_done only needs the count to change, and farm's _left takes the time
# as a floor.
BUTTON, BUTTON_R = (41, 1047), 32

# What a server reset (00:00 and 04:00 UTC) leaves on screen, FGA's script
# still running behind it: the data-updated popup, or the title.
RESETS = [TEMPLATES_DIR / "common" / "popups" / "data-updated"
          / "info_data-updated_message_216-480-1490-124.png",
          TEMPLATES_DIR / "start-screen" / "info_start-screen_copyright_1456-1008-432-46_white.png"]
ENDED, RESET = "ended", "reset"  # wait_done's results

# A servant's details panel, opened mid-battle: FGA's script sits on it until
# it's closed (fgo/notes/UI.md, Farming with FGA). The tabs score at most 0.26
# on every other saved screen, the X 0.29.
BATTLE = TEMPLATES_DIR / "common" / "battle"
DETAILS = BATTLE / "info_battle_servant-details_320-68-684-76.png"
DETAILS_CLOSE = BATTLE / "btn_battle_servant-details-close_1584-46-96-96.png"
# FGA opens these panels itself to learn each servant's cards, and closes them
# within seconds, so one is closed only when two checks in a row (CHECK_EVERY
# apart) show the same servant's card art here. The art scored 1.00 on itself,
# 0.21 against another servant's card, 0.05 with the panel closed.
DETAILS_CARD = (330, 240, 330, 370)
SAME_CARD = 0.95
CHECK_EVERY = 10   # seconds between wait_done's looks at the screen

STARTED = 15       # seconds after OK for FGA's play icon to turn into pause


def start(config, refill, count, delay=1.5, tries=5):
    """Open FGA's launcher, pick `config` (one of the pairs above), set the
    refill to `count` of the fruit `refill` (BLUE, SILVER or GOLD), and press OK.
    True once the launcher closed."""
    row, picked = config
    fruit, fruit_on = refill
    if not tap_until(PLAY, LAUNCHER, delay, tries, popups=False):
        log.error("FGA's launcher didn't open (is its service running?)")
        return False
    # Before the refill: the launcher opens on the config used last, and
    # another config's script would play this quest with the wrong party.
    if not tap_until(row, picked, delay, tries, popups=False):
        log.error(f"FGA's battle config not picked ({picked.name})")
        return False
    if not tap_until(fruit, fruit_on, delay, tries, popups=False):
        log.error(f"FGA's refill not set ({fruit_on.name})")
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
    for i in range(count):
        if not _step(PLUS, delay):
            log.error(f"FGA's refill count stuck at {i}")
            return False
    log.info(f"FGA refill: {count} ({fruit.name}), starting the script")
    if not tap_until(OK, lambda s: not locate(LAUNCHER, s), delay, tries, popups=False):
        log.error("FGA's launcher didn't close on OK")
        return False
    return True


def wait_done(stall, delay=1.5, tries=5):
    """Wait for FGA's script to end, for as long as it keeps finishing runs:
    up to `stall` seconds after it started or after its run count last went
    up. ENDED once it has ended and its summary is closed, RESET when a
    server reset cut it off (its script still runs), None if neither came or
    a step failed.

    No total deadline: how many runs the script makes depends on the AP it
    starts with, which can be over the cap, and on level-ups, which refill AP
    mid-farm."""
    # Right after OK the play icon still shows for a moment: a wait that
    # looked for it at once took FGA for done before it started (2026-12-12).
    if not wait_until(lambda: not locate(PLAY, capture()), STARTED, interval=1):
        log.error(f"FGA's script not started {STARTED}s after OK")
        return None
    log.info(f"FGA running, waiting for it to end while it finishes a run every {stall}s")
    # FGA drives the game meanwhile, so nothing here taps or closes popups,
    # but for a servant details panel left open, which stops it. Its script
    # ends on a summary with OK, the launcher's OK; its lines differ (no average time after one run), and its play icon moves up
    # under Android's navigation bar, so neither marks the end.
    runs, since = None, time.monotonic()
    card = None  # the open panel's card art at the last check, else None
    while True:
        screen = capture()
        result = _result(screen)
        if result:
            break
        if not locate(DETAILS, screen):
            card = None
        elif card is not None and find(card, screen, DETAILS_CARD, threshold=SAME_CARD):
            log.warning(f"servant details open over FGA's battle for {CHECK_EVERY}s, closing it")
            if not tap_until(DETAILS_CLOSE, lambda s: not locate(DETAILS, s), delay, tries, popups=False):
                log.error("servant details not closed")
                return None
            card = None
            continue
        else:
            x, y, w, h = DETAILS_CARD
            card = screen[y:y + h, x:x + w].copy()
        count = runs_done(screen)
        if count is not None and count != runs:
            log.debug(f"FGA: {count} runs done")
            runs, since = count, time.monotonic()
        if time.monotonic() - since > stall:
            log.error(f"FGA's run count still at {runs} after {stall}s")
            return None
        time.sleep(CHECK_EVERY)
    if result == RESET:
        return RESET
    log.info(f"FGA's script ended, its run count last read at {runs}")
    if not tap_until(OK, lambda s: not _summary(s), delay, tries, popups=False):
        log.error("FGA's summary not closed")
        return None
    return ENDED


def runs_done(screen):
    """The runs FGA's script has finished, read off its floating button, or
    None when no number shows there."""
    light = screen[..., :2].min(axis=2)
    number = ""
    for n, x in enumerate(RUNS_X):
        place = light[RUNS_Y:RUNS_Y + RUNS_H, x:x + RUNS_W]
        hits = [(hit[2], d) for d in "0123456789"
                if (hit := find(_digit(d, n), place, threshold=RUNS_MATCH))]
        if not hits:
            break
        number += max(hits)[1]
    return int(number) if number else None


@cache
def _digit(d, place):
    """Digit d's image for a place of the run count: the third masked to what
    the button's circle shows (RUNS_X)."""
    path = RUNS / f"{d}.png"
    if place < 2:
        return path
    x0 = RUNS_X[place]
    ys, xs = np.mgrid[RUNS_Y:RUNS_Y + RUNS_H, x0:x0 + RUNS_W]
    shown = ((xs - BUTTON[0]) ** 2 + (ys - BUTTON[1]) ** 2 <= BUTTON_R ** 2) & (xs > x0)
    return np.dstack([load(path, templates=True), shown.astype(np.uint8) * 255])


def _result(screen):
    if _summary(screen):
        return ENDED
    return RESET if any(locate(t, screen) for t in RESETS) else None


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
    if wait_until(lambda: diff(before, capture(), COUNT_BOX) > COUNT_CHANGED, delay) is None:
        return False
    time.sleep(STEP_PAUSE)
    return True
