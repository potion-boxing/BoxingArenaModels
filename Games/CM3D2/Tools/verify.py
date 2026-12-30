"""Check the CM3D2 archive in the isolated Unity 5.6.4 test player."""

import sys

from build import filename, game, modules, plugin, stage, studio
from Unity import player

if __name__ == '__main__':
    tests = game.parent / 'COM3D2/Tools'
    checks = [studio.qa / 'VerifyExtraItems.cs'] + [
        tests / name for name in ('VerifyProduction.cs', 'VerifyShadows.cs', 'VerifyPhotoItems.cs')
    ]
    player.run(sys.argv[1], game, stage, plugin, filename, modules(), 'COM3D2', checks)
