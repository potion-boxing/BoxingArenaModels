"""Bind the scene inspection to its exact model, metadata and thumbnail."""

import json
from hashlib import sha256
from pathlib import Path


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check(title, model, folder):
    meta = json.loads(model.with_suffix('.json').read_text(encoding='utf8'))
    png = folder / (title + '.png')
    report = json.loads((folder / (title + '-qa.json')).read_text(encoding='utf8'))
    if not report['ok'] or not report['pass'] or report['errors']:
        raise ValueError('Failed scene QA: ' + title)
    if (
        report['model'] != digest(model)
        or report['model'] != meta['tsoSHA256']
        or report['preview'] != digest(png)
        or report['metadata'] != digest(model.with_suffix('.json'))
    ):
        raise ValueError('Stale scene QA: ' + title)
    if title == 'ArenaNight' and meta.get('lighting') != 'Ring only':
        raise ValueError('Missing ring-only lighting')
    if (
        meta['source'] != ('Arena' if title == 'ArenaNight' else title)
        or not report['objects']
        or len(report['objects']) != meta['strips']
    ):
        raise ValueError('Incomplete scene QA: ' + title)
    effect = Path(__file__).with_name('Skyline.cgfx')
    source = '\n'.join(effect.read_text(encoding='ascii').splitlines()).encode('ascii')
    if meta.get('effect') != effect.name or meta.get('effectSHA256') != sha256(source).hexdigest():
        raise ValueError('Missing or stale embedded effect: ' + title)
    return meta
