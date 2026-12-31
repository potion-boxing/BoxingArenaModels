"""Bake the verified GLBs into layer-switchable Koikatsu Studio sets.

Run with Python 3 and NumPy. No game assets or Blender installation required.
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME.parents[1]
OUT = GAME / 'Builds/stage/BepInEx/plugins/SkylineBoxing'
sys.path.insert(0, str(ROOT / 'Common/Tools'))
from Unity import skymap  # noqa: E402 - shared tools path is configured above

SETS = skymap.SETS


def save(*data):
    return skymap.save(*data, output=OUT)


def pack_map(title, rigged=False, split_arena=False, adjust_print=None):
    # Keep the original callable and writer hook for existing exporters.
    return save(*skymap.decode_map(title, rigged, split_arena, adjust_print, source_root=ROOT, expected=SETS))


def audit_capture():
    """Cross-check the current isolated Unity capture against the placement manifests."""
    items = json.loads((ROOT / '.work/maps/scene.json').read_text('utf8'))['items']
    seen = defaultdict(list)
    for name, phases in zip(SETS, (range(1, 6), (7,), (8,))):
        path = ROOT / 'Common/Blender/Maps' / name / ('Skyline_' + name + '.json')
        rows = json.loads(path.read_text('utf8'))
        keys = set()
        for row in rows:
            i = int(row['name'].split('_')[0])
            item = items[i]
            assert row['phase'] in phases and row['phase'] == item['phase']
            assert row['source'] == item['path'] and row['asset'] == item['asset'], row['name']
            assert row['unityMatrix'] == item['matrix'] and row['active'] == item['active']
            key = row['source'], row['mesh'], tuple(row['unityMatrix'])
            assert key not in keys, key
            keys.add(key)
            seen[i].append(row['name'])
    excluded = {
        i
        for i, item in enumerate(items)
        if item['path'].startswith('TrainingRoom/GloveCabinets/') or item['mesh'].startswith('GloveShared')
    }
    assert set(seen) == set(range(len(items))) - excluded
    for i, parts in seen.items():
        if items[i]['mesh'] in ('GlassHall', 'TrainingStructure', 'WeighIn'):
            assert len(parts) == 3 and all(
                any(p.endswith(s) for p in parts) for s in ('Ceiling', 'Walls', 'Floor')
            )
        else:
            assert len(parts) == 1, parts
    print('PASS Unity capture:', len(seen), 'renderers, no missing or duplicate placements')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Validation needs asserts enabled')
    if '--audit' in sys.argv:
        audit_capture()
    rigged = '--rigged' in sys.argv
    if rigged:
        OUT = ROOT / ('.work/kks/RigStage' if '--sunshine' in sys.argv else '.work/kk/RigStage')
    OUT.mkdir(parents=True, exist_ok=True)
    report = {name: pack_map(name, rigged, split_arena=rigged and name == "Arena") for name in SETS}
    ((OUT if rigged else GAME / 'Builds') / 'audit.json').write_text(
        json.dumps(report, indent=2), encoding='utf8'
    )
