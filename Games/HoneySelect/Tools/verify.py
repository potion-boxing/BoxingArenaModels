"""Run isolated Unity player regressions without touching a game installation."""

import os
import sys
from pathlib import Path

from build import filename, game, modules, plugin, stage, studio
from Unity import player

if __name__ == '__main__':
    os.environ['SKYLINE_IPA_SDK'] = str(Path(sys.argv[2]).resolve())
    checks = [studio.qa / 'VerifyProduction.cs']
    player.run(sys.argv[1], game, stage, plugin, filename, modules(), 'HS1', checks)
