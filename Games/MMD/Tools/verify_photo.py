"""Compile every delivered preset and check per-stage dependencies."""

import runpy
import sys

import photo
from build import FOCUS, GAME, OUT


def check():
    compile_fx = (
        runpy.run_path(str(GAME.parents[1] / 'Common/Tools/compile_effect.py'))['compile_effect']
        if sys.platform == 'win32'
        else None
    )
    for title in FOCUS:
        stage = "Skyline_" + title
        effects = photo.files(title)
        assert len(effects) == {'Arena': 20, 'Training': 10, 'WeighIn': 5}[title]
        assert len(set(effects.values())) == len(effects)
        for name, source in effects.items():
            assert (OUT / stage / name).read_bytes() == source
            text = source.decode("cp932")
            assert stage + ".pmx" in text
            assert ("Fighter.pmx" in text) == name.startswith('RopeContact')
            assert ("#define SKYLINE_FEED" in text) == name.endswith("_Feed.fx")
            assert ("#define TRAINING" in text) == (title == "Training")
            assert ("BlueLamp" in text) == (title == "Arena")
            assert text.count("float pool=") == 1
            assert text.count("float3 delta = deflect(") == int(name.startswith("RopeContact"))
            if name.endswith("_Feed.fx"):
                assert source == b"#define SKYLINE_FEED\n" + effects[name.replace("_Feed.fx", ".fx")]
            if compile_fx:
                compile_fx(source)
        print(title, len(effects), 'compiled' if compile_fx else 'static checks only')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    check()
