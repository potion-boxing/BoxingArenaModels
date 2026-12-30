"""Run isolated Unity player regressions without touching a game installation."""

import sys

from build import filename, game, modules, plugin, stage, studio
from Unity import player

if __name__ == '__main__':
    if '--com3d2' in sys.argv:
        # Retain the original CLI alias. COM3D2 owns the verifier.
        import subprocess

        sys.exit(subprocess.call([sys.executable, game.parent / 'COM3D2/Tools/verify.py', sys.argv[1]]))
    checks = [
        studio.qa / 'VerifyProduction.cs',
        game / 'Tools/VerifyMapList.cs',
        game / 'Tools/VerifyClearance.cs',
    ]
    player.run(sys.argv[1], game, stage, plugin, filename, modules(), 'HS2', checks)
