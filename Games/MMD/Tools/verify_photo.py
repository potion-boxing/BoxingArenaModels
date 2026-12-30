"""Compile every delivered preset and check per-stage dependencies."""
import runpy
import sys
from build import GAME, OUT, FOCUS
import photo

def check():
    compile_fx = runpy.run_path(str(GAME.parent/'TDCG/Tools/verify_effect.py'))['compile_effect'] if sys.platform=='win32' else None
    for title in FOCUS:
        stage = "Skyline_"+title
        effects = photo.files(title)
        assert len(effects)==dict(Arena=20,Training=10,WeighIn=5)[title]
        assert len(set(effects.values()))==len(effects)
        for name,source in effects.items():
            assert (OUT/stage/name).read_bytes()==source
            text=source.decode("cp932")
            assert stage+".pmx" in text
            assert ("Fighter.pmx" in text)==name.startswith('RopeContact')
            assert ("#define SKYLINE_FEED" in text)==name.endswith("_Feed.fx")
            if compile_fx:
                compile_fx(source)
        print(title,len(effects),'compiled' if compile_fx else 'static checks only')

if __name__=='__main__':
    check()
