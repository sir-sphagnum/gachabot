# Fate/Grand Order notes

Fate/Grand Order's notes live in `fgo/notes/`, one file per topic. Add to the matching file there rather than here.

- `notes/UI.md`: how each menu behaves (states, how to identify and switch them, quirks found while testing), one section per menu.
- `notes/routines.md`: named groups of routines (e.g. "daily routine") and what each runs.
- `../core/notes/UI.md`: menu behaviour shared with other games, which the notes above cite as "(common: <section>)".

`python -m core.nav fgo goto <menu>` takes the game to any menu in `fgo/templates/` reachable from the lobby (navigate skill).

@notes/UI.md
@notes/routines.md
@../core/notes/UI.md
