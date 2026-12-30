"""Detect same-facing surface conflicts in metres using Blender's BVH."""

import sys

import numpy as np
from mathutils.bvhtree import BVHTree


def conflicts(xyz):
    n = len(xyz)
    tree = BVHTree.FromPolygons(
        xyz.reshape(-1, 3).tolist(), np.arange(n * 3).reshape(-1, 3).tolist(), all_triangles=True
    )
    normals = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    pairs = set()
    for i, tri in enumerate(xyz):
        normal = normals[i]
        center = tri.mean(axis=0)
        for p in (center, *(0.4 * center + 0.6 * tri)):
            for _, _, j, _ in tree.find_nearest_range(p, 0.00003):
                if j == i or (i, j) in pairs or (j, i) in pairs:
                    continue
                if normal @ normals[j] < 0.999999:
                    continue
                if np.max(np.abs((tri - xyz[j, 0]) @ normals[j])) > 0.00003:
                    continue
                pairs.add((min(i, j), max(i, j)))
    return interiors(xyz, np.asarray(sorted(pairs), dtype='i4').reshape(-1, 2))


def interiors(xyz, pairs):
    # Exclude neighbouring triangles sharing only a border.
    keep = np.ones(len(pairs), bool)
    for a, b in (pairs.T, pairs.T[::-1]):
        t = xyz[a]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        for k in range(3):
            axis = np.cross(n, t[:, (k + 1) % 3] - t[:, k])
            projection = np.einsum('ijk,ik->ij', xyz[b] - t[:, k, None, :], axis)
            keep &= projection.max(1) > np.linalg.norm(axis, axis=1) * 1e-6
    return pairs[keep]


def layers(xyz, indices, pairs):
    """Assign depth to intersecting sheets, keeping connected faces together."""
    roots = np.arange(indices.max() + 1)
    while True:
        old = roots.copy()
        np.minimum.at(roots, indices, roots[indices].min(axis=1)[:, None])
        roots = roots[roots]
        if np.array_equal(old, roots):
            break
    ids = roots[indices[:, 0]]
    neighbors = {}
    for a, b in pairs:
        i, j = ids[a], ids[b]
        if i == j:
            continue
        neighbors.setdefault(i, set()).add(j)
        neighbors.setdefault(j, set()).add(i)
    levels = np.zeros(len(roots), int)
    for i in sorted(neighbors):
        used = {levels[j] for j in neighbors[i] if j < i}
        while levels[i] in used:
            levels[i] += 1
    print(
        'pairs, same island, max level',
        len(pairs),
        np.sum(ids[pairs[:, 0]] == ids[pairs[:, 1]]),
        levels.max(),
        flush=True,
    )
    # Conflicting faces within one island are separate layers too.
    per_face = levels[ids]
    internal = pairs[ids[pairs[:, 0]] == ids[pairs[:, 1]]]
    for a, b in internal:
        per_face[b] = max(per_face[b], per_face[a] + 1)
    return per_face


def offsets(xyz, indices):
    pairs = conflicts(xyz)
    depth = layers(xyz, indices, pairs)
    n = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None]
    # Only faces parallel to a conflicting surface receive a depth offset.
    selected = np.unique(pairs)
    delta = np.zeros_like(n)
    delta[selected] = n[selected] * depth[selected, None] * 0.00025
    if np.max(np.linalg.norm(delta, axis=1)) > 0.002:
        raise ValueError("Excessive layer separation")
    return delta


if __name__ == '__main__':
    path = sys.argv[-1]
    with np.load(path) as f:
        delta = offsets(f['xyz'].astype('f8'), f['indices'])
        np.save(path + '.offsets', delta)
