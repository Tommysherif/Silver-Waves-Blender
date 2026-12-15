# SPDX-License-Identifier: GPL-3.0-or-later
"""Reader for the Silver Waves baked style. Only direct numeric arrays, never Python pickle."""
from pathlib import Path
import hashlib
import numpy as np

HAIR = '07939ac9c259c94d356e514d980105a37708f5183ef65ebb8beb6a6c8553e591'
BODY = '3f0305424919346e3c5e6296e1ffa0cfc14f64af4b2b80a8ed5a3c6ee9c3e388'
BODY_NAME = 'bald woman 3d model (5).glb'
HAIR_NAME = 'long wavy hair 3d model.glb'

def check(f, expected):
    h = hashlib.sha256()
    while block := f.read(1024*1024):
        h.update(block)
    if h.hexdigest() != expected:
        name = HAIR_NAME if expected == HAIR else BODY_NAME
        raise ValueError('不匹配，请选原版 / Original file required: ' + name)

def source(path):
    with Path(path).open('rb') as f:
        check(f, HAIR)
        # Offset of the float32 POSITION accessor in this exact, verified GLB.
        f.seek(13779336)
        pts = np.fromfile(f, '<f4', 2724921*3).reshape(-1,3)
    pts = pts[:, [0,2,1]].copy()
    pts[:,1] *= -1
    return pts

def coords(n):
    start = np.cumsum(n, dtype=np.int32) - n
    strand = np.repeat(np.arange(len(n), dtype=np.int32), n)
    j = np.arange(len(strand), dtype=np.int32) - start[strand]
    return start, strand, j

def scaffold(verts, anchors, n):
    """Five source vertices define each strand's piecewise-linear reference."""
    _, strand, j = coords(n)
    u = (4*j).astype('f') / (n[strand]-1).astype('f')
    k = np.minimum(u.astype('i'), 3)
    a,b = verts[anchors[strand,k]], verts[anchors[strand,k+1]]
    return a + (b-a)*(u-k.astype('f'))[:,None]

def unpack(verts, archive, stride, base, poses):
    n = archive['count'].astype('i')
    starts, strand, j = coords(n)
    keep = (np.arange(len(n)) + base) % stride == 0
    take = keep[strand]
    ref = scaffold(verts, archive['anchor'], n)
    # Inverse finite differences, using integers before returning to float.
    res = np.cumsum(np.cumsum(archive['shape'].astype('<i4').T, axis=0, dtype='<i4'), axis=0, dtype='<i4')
    points = (ref + res.astype('f')/262144.)[take]
    radius = (archive['width'][take].astype('f')/255.)**2 * .00027
    if stride>1:
        radius *= stride**.9
    rgba = np.ones((len(points),4), 'f')
    rgba[:,:3] = np.exp2(archive['tint'].T[take].astype('f')/16. - 11.)
    result = {'position':points, 'radius':radius, 'sw_tint':rgba}
    if poses:
        result['sw_front'] = archive['front'][keep].astype('f')
        for key in ('brush','wet','breeze'):
            data = np.cumsum(np.cumsum(archive[key].T, axis=0, dtype='<i2'), axis=0, dtype='<i2')
            result['sw_'+key] = data[take].astype('f') / 48000.
    return n[keep], result
