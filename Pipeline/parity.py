"""Compare Skyline releases without trusting ZIP order, compression or checksums."""

import argparse
import hashlib
import io
import json
import stat
import struct
import uuid
import zipfile
import zlib
from pathlib import Path


def _pe_payload(raw):
    """Remove known build IDs in local compiler outputs, preserving IL and resources."""
    data = bytearray(raw)

    def read(fmt, offset):
        return struct.unpack_from('<' + fmt, data, offset)

    (pe,) = read('I', 60)
    if data[:2] != b'MZ' or data[pe : pe + 4] != b'PE\0\0':
        raise ValueError('Not a PE')
    (count,) = read('H', pe + 6)
    (size,) = read('H', pe + 20)
    opt = pe + 24
    (magic,) = read('H', opt)
    directories = opt + {0x10B: 96, 0x20B: 112}[magic]
    if directories + 15 * 8 > opt + size or any(read('II', directories + 4 * 8)):
        raise ValueError('Unsupported or signed PE')
    data[pe + 8 : pe + 12] = bytes(4)

    def offset(rva, length):
        for i in range(count):
            base, span, start = read('III', opt + size + i * 40 + 12)
            pos = start + rva - base
            if base <= rva and rva + length <= base + span and pos + length <= len(data):
                return pos
        raise ValueError('Invalid PE address')

    cli, cli_size = read('II', directories + 14 * 8)
    if cli:
        header = offset(cli, cli_size)
        metadata, length = read('II', header + 8)
        root = offset(metadata, length)
        if data[root : root + 4] != b'BSJB' or any(read('II', header + 32)):
            raise ValueError('Unsupported or strong-named assembly')
        (version_size,) = read('I', root + 12)
        cursor = root + 16 + version_size
        (streams,) = read('H', cursor + 2)
        cursor += 4
        heaps = {}
        for _ in range(streams):
            start, span = read('II', cursor)
            end = data.index(0, cursor + 8, cursor + 40)
            name = bytes(data[cursor + 8 : end])
            cursor = (end + 4) & ~3
            if start + span > length or name in heaps:
                raise ValueError('Bad metadata stream')
            heaps[name] = root + start, span
        guid, span = heaps[b'#GUID']
        if span != 16 or guid < cursor:
            raise ValueError('Expected one module GUID')
        mvid = uuid.UUID(bytes_le=bytes(data[guid : guid + span]))
        data[guid : guid + span] = bytes(span)
        # Legacy csc includes its own MVID in the static array helper type name.
        start, span = heaps[b'#Strings']
        name = b'<PrivateImplementationDetails>{' + str(mvid).upper().encode() + b'}\0'
        index = data.find(name, start, start + span)
        if index >= 0:
            data[index + len(name) - 38 : index + len(name) - 2] = b'0' * 36

    debug, size_debug = read('II', directories + 6 * 8)
    if debug:
        if size_debug % 28:
            raise ValueError('Invalid debug directory')
        pos = offset(debug, size_debug)
        for entry in range(pos, pos + size_debug, 28):
            kind, length, address, pointer = read('IIII', entry + 12)
            if kind == 16 and not (length or address or pointer):
                data[entry + 4 : entry + 8] = bytes(4)
            if not length:
                continue
            if offset(address, length) != pointer:
                raise ValueError('Invalid debug record')
            if kind == 2 and data[pointer : pointer + 4] == b'RSDS' and length >= 25:
                data[entry + 4 : entry + 8] = bytes(4)
                data[pointer + 4 : pointer + 20] = bytes(16)
            if kind == 19 and length == 39 and data[pointer : pointer + 7] == b'SHA256\0':
                data[pointer + 7 : pointer + length] = bytes(32)
    return data


def _same_pe(left, right, name):
    try:
        a, b = _pe_payload(left), _pe_payload(right)
        if name == 'Boards/SkylineBoards.dll':
            if __package__:
                from .boards import same_boards
            else:
                from boards import same_boards
            return same_boards(a, b)
        return a == b
    except (ValueError, KeyError, struct.error):
        return False


def _unity_graph(raw):
    """Preserve serialized values and labeled edges, independent of assigned path IDs."""
    import sys

    # UnityPyBoost 1.26.2 can access-violate on sequential Unity 5.x bundles.
    sys.modules.setdefault('UnityPy.UnityPyBoost', None)
    import UnityPy

    env = UnityPy.load(raw)
    (bundle,) = env.files.values()
    files = {f.name.lower(): f for f in env.assets}
    if not files or len(files) != len(bundle.files):
        raise ValueError("Unsupported Unity bundle members")
    graph = {}
    for name, asset in files.items():
        externals = [name] + [e.path.lower() for e in asset.externals]
        dependencies = tuple((e.path, e.guid, e.type) for e in asset.externals)
        header = (asset.name, asset.unity_version, asset.target_platform, dependencies)
        for obj in asset.objects.values():
            kind = obj.type.name
            refs = []

            def visit(value, refs=refs, externals=externals):
                if isinstance(value, dict):
                    if set(value) == {'m_FileID', 'm_PathID'} and value['m_PathID']:
                        external = externals[value['m_FileID']]
                        target = external.split('/')[-1]
                        if target in files:
                            refs.append((target, value['m_PathID']))
                            return ('pointer', external)
                    return tuple((k, visit(v)) for k, v in value.items())
                if isinstance(value, (list, tuple)):
                    return tuple(visit(v) for v in value)
                if isinstance(value, float):
                    return struct.pack('>d', value)
                return value

            if kind in ('Mesh', 'Shader', 'Texture2D', 'TextAsset', 'MonoScript'):
                content = hashlib.sha256(obj.get_raw_data()).digest()
            else:
                tree = obj.read_typetree()
                if kind == 'AssetBundle' and tree['m_PreloadTable']:
                    # The KK text list emits one independent preload per entry.
                    table = tree['m_PreloadTable']
                    indices = []
                    for _, entry in tree['m_Container']:
                        index = entry['preloadIndex']
                        if entry['preloadSize'] != 1 or table[index] != entry['asset']:
                            raise ValueError('Unrecognized preload table')
                        indices.append(index)
                        entry['preloadIndex'] = 0
                    if sorted(indices) != list(range(len(table))):
                        raise ValueError('Unexpected unused preloads')
                    del tree['m_PreloadTable']
                content = visit(tree)
            schema = obj.serialized_type.old_type_hash
            graph[name, obj.path_id] = ((header, kind, schema, content), refs)
    return graph


def _same_unity(left, right):
    """Require a bijection preserving every node value and each ordered edge."""
    graphs = [_unity_graph(blob) for blob in (left, right)]
    colors = [dict.fromkeys(graph, 0) for graph in graphs]
    for _ in range(64):
        palette = {}
        for graph, mapping in zip(graphs, colors):
            incoming = {key: [] for key in graph}
            for key, (_, edges) in graph.items():
                for index, target in enumerate(edges):
                    incoming[target].append((mapping[key], index))
            updated = {}
            for key, (value, edges) in graph.items():
                signature = (
                    mapping[key],
                    value,
                    tuple(mapping[t] for t in edges),
                    tuple(sorted(incoming[key])),
                )
                updated[key] = palette.setdefault(signature, len(palette))
            mapping.update(updated)
        if sorted(colors[0].values()) != sorted(colors[1].values()):
            return False
        if len(palette) == len(graphs[0]):

            def canonical(graph, mapping):
                return {mapping[k]: (v, [mapping[t] for t in edges]) for k, (v, edges) in graph.items()}

            return canonical(graphs[0], colors[0]) == canonical(graphs[1], colors[1])
    return False


def _index(archive, prefix, differences):
    entries = {}
    for item in archive.infolist():
        name = item.orig_filename
        if name in entries or name != item.filename or stat.S_ISLNK(item.external_attr >> 16):
            differences.append(f'{prefix}{name}: duplicate or unsupported entry')
        entries[name] = item
    return entries


def _walk(left, right, prefix, result):
    differences = result['differences']
    with zipfile.ZipFile(left) as baseline, zipfile.ZipFile(right) as candidate:
        a = _index(baseline, prefix, differences)
        b = _index(candidate, prefix, differences)
        for name in sorted(a.keys() | b.keys()):
            label = prefix + name
            if name not in a or name not in b:
                differences.append(label + (': missing' if name in a else ': extra'))
                continue
            source, rebuilt = baseline.read(a[name]), candidate.read(b[name])
            if name.lower().endswith(('.zip', '.zipmod', '.pmp')):
                result['containers'] += 1
                _walk(io.BytesIO(source), io.BytesIO(rebuilt), label + '!/', result)
            elif source == rebuilt:
                result['identical'] += 1
            elif name.lower().endswith(('.dll', '.addon32')) and _same_pe(source, rebuilt, name):
                result['normalized'].append(label)
            elif name.endswith('.unity3d') and _same_unity(source, rebuilt):
                result['normalized'].append(label)
            else:
                differences.append(f'{label}: content differs')
                result['changed'][label] = [hashlib.sha256(v).hexdigest() for v in (source, rebuilt)]


def compare(baseline: Path, candidate: Path) -> dict:
    """Return a JSON-compatible comparison. Unreadable archives fail closed."""
    result = {'differences': [], 'identical': 0, 'containers': 0, 'normalized': [], 'changed': {}}
    try:
        _walk(baseline, candidate, '', result)
    except (
        zipfile.BadZipFile,
        OSError,
        RuntimeError,
        ValueError,
        EOFError,
        ImportError,
        KeyError,
        IndexError,
        TypeError,
        AttributeError,
        struct.error,
        zlib.error,
    ) as error:
        result['differences'].append(f'Cannot compare archives: {error}')
    result['ok'] = not result['differences']
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('candidate', type=Path)
    args = parser.parse_args()
    report = compare(args.baseline, args.candidate)
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report['ok'] else 1)
