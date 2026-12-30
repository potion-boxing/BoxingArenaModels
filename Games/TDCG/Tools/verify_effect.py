import runpy
from pathlib import Path

compile_effect = runpy.run_path(str(Path(__file__).resolve().parents[3] / "Common/Tools/compile_effect.py"))[
    "compile_effect"
]

if __name__ == '__main__':
    compile_effect(Path(__file__).with_name('Skyline.cgfx').read_bytes())
