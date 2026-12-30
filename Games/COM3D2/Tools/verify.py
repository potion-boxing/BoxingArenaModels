"""Run isolated Unity player regressions without touching a game installation."""

import sys

from build import filename, game, plugin, stage, studio
from Unity import player

if __name__ == '__main__':
    checks = [
        studio.qa / 'VerifyExtraItems.cs',
        studio.maid / 'PhotoHooks.cs',
        game / 'Tools/VerifyProduction.cs',
        game / 'Tools/VerifyShadows.cs',
        game / 'Tools/VerifyPhotoItems.cs',
    ]
    player.run(sys.argv[1], game, stage, plugin, filename, studio.maid_modules(), 'COM3D2', checks)
