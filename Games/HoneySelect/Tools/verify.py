"""Run isolated Unity player regressions without touching a game installation."""
import sys
from build import game, stage, studio, plugin, filename, modules
from Unity import player

if __name__=='__main__':
    checks=[studio.qa/'VerifyProduction.cs']
    player.run(sys.argv[1],game,stage,plugin,filename,modules(),'HS1',checks)
