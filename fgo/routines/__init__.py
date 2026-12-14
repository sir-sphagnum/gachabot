"""Fate/Grand Order routines, one module each.

A routine module exposes run() and is registered in ROUTINES so fgo.bot can
run it by name, e.g.:

    # fgo/routines/arena.py
    def run(): ...

    # here
    from fgo.routines import arena
    ROUTINES = {"arena": arena.run}

core.device restart runs the "lobby" entry after starting the game, and
core.nav loads fgo/routines/lobby.py by name, so keep both names.
"""

from fgo.routines import christmas_lotto_2026, lobby, make_blue, qp

ROUTINES = {"lobby": lobby.run, "qp": qp.run, "christmas_lotto_2026": christmas_lotto_2026.run,
            "make_blue": make_blue.run}
