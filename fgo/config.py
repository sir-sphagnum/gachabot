"""Fate/Grand Order settings shared by the bot and its routines."""

from core import templates_dir
from core.device import package

GAME = "fgo"                 # key in core.device.GAMES and this package's name
PACKAGE = package(GAME)      # Android package name
TEMPLATES_DIR = templates_dir(GAME)  # fgo/templates/

# The key that closes the current menu: Android Back closes the present box,
# and on the lobby opens "Close the application?".
BACK_KEY = "back"
