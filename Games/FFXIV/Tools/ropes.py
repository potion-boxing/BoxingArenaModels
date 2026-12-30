"""Static pose options in a rigid prop. Coordinates are in FFXIV model space."""
import numpy as np


def presets(title):
    yield 'Straight', (), 0, 'rest'
    if title == 'WeighIn':
        return
    rings = ('Main',) if title == 'Arena' else ('West','East')
    for ring in rings:
        label = '' if ring == 'Main' else ring + ' - '
        for side, direction in enumerate(('+X', '-Z', '-X', '+Z')):
            yield label+'Lean '+direction, (ring,), side, 'lean'
        yield label+'Press down +Z', (ring,), 3, 'press'
    if len(rings) == 2:
        yield 'Both - Lean +Z', rings, 3, 'lean'
        yield 'Both - Press down +Z', rings, 3, 'press'


def oriented(v, faces):
    # Split only triangles with a conflicting or ambiguous mean shading normal.
    # Preserve source winding, UVs and all neighbouring normals.
    a,b,c = v[faces.T,:3].astype('f8')
    n = np.cross(b-a,c-a)
    length = np.linalg.norm(n,axis=1)
    assert length.min() > 0
    n /= length[:,None]
    bad = np.sum(n*v[faces,3:6].mean(1),1) <= 1e-6
    if not bad.any():
        return v, faces, 0
    corners = v[faces[bad].ravel()].copy()
    corners[:,3:6] = np.repeat(n[bad],3,axis=0)
    faces = faces.astype('i4')
    faces[bad] = len(v) + np.arange(len(corners)).reshape(-1,3)
    return np.vstack((v,corners)),faces,int(bad.sum())


def bend(v, ring, side, pose, heights=(.40,1.30)):
    # All ropes and their vertical ties undergo the same differentiable warp.
    # Clip at the fixed attachments. Smooth the peak of a tensioned tent curve.
    out = v.copy()
    normal = 0 if side%2 == 0 else 2
    along = 2-normal
    sign = (1,-1,-1,1)[side]
    s = v[:,along].astype('f8') - (11.30 if ring=='East' and along==0 else 0)
    assert abs(s).max() < 2.941
    y = v[:,1].astype('f8')
    a = .34
    d = np.hypot(s,a)
    span = np.hypot(2.94,a)-a
    weight = np.maximum(1-(d-a)/span,0)
    slope = -s/(d*span)
    bottom, top = heights
    t = np.clip((y-bottom)/(top-bottom),0,1)
    # Top ropes move furthest. Compress height only in the press preset.
    t0, dt = (.18,.82) if pose=='lean' else (.06,.94)
    f = t0+dt*t*t*(3-2*t)
    df = dt*6*t*(1-t)/(top-bottom)
    dx, dy = (.43*sign,-.045) if pose=='lean' else (.11*sign,-.24)
    out[:,normal] += dx*weight*f
    out[:,1] += dy*weight*f
    # Inverse-transpose of I + displacement * gradient(weight*f)^T.
    det = 1+dy*weight*df
    assert det.min()>.60
    correction = (dx*v[:,normal+3]+dy*v[:,4])/det
    out[:,along+3] -= correction*slope*f
    out[:,4] -= correction*weight*df
    out[:,3:6] /= np.linalg.norm(out[:,3:6],axis=1,keepdims=True)
    anchors = abs(s) >= 2.93999
    assert np.allclose(out[anchors,:3],v[anchors,:3],atol=1e-6)
    return out


def posed(parts, spans, rings, side, pose):
    result = list(parts)
    for ring in rings:
        for tier in range(5):
            for i,start,end in spans[ring,side,tier]:
                v,faces,mid,colors = result[i]
                if v is parts[i][0]:
                    v = v.copy()
                v[start:end] = bend(v[start:end],ring,side,pose)
                result[i] = v,faces,mid,colors
    return result
