"""Artifact grid check in Python: same rule as sim/grid.mjs fits() (biggest first, backtracking, no rotation).
Sizes from sim/artifacts.json; names match by letters and digits (slug or display name). Default: one 8x8 page (30M).
"""
import json, os, re

_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_norm = lambda s: re.sub(r'[^a-z0-9]', '', str(s).lower())
_SIZE = {_norm(k): tuple(v) for k, v in json.load(open(os.path.join(_HERE, 'sim', 'artifacts.json')))['sizes'].items()}


def size(name):
    k = _norm(name)
    if k in _SIZE:
        return _SIZE[k]
    if 'the' + k in _SIZE:
        return _SIZE['the' + k]
    raise KeyError(f'unknown artifact {name}')


def fits(names, pages=((8, 8),)):
    rects = [size(n) for n in names]
    grids = [[[0] * w for _ in range(h)] for w, h in pages]
    if sum(a * b for a, b in rects) > sum(w * h for w, h in pages):
        return False
    order = sorted(range(len(rects)), key=lambda i: -rects[i][0] * rects[i][1])

    def can(g, x, y, rw, rh):
        h, w = len(g), len(g[0])
        return x + rw <= w and y + rh <= h and all(not g[j][i] for j in range(y, y + rh) for i in range(x, x + rw))

    def put(g, x, y, rw, rh, v):
        for j in range(y, y + rh):
            for i in range(x, x + rw):
                g[j][i] = v

    def place(k):
        if k == len(order):
            return True
        rw, rh = rects[order[k]]
        for g in grids:
            for y in range(len(g) - rh + 1):
                for x in range(len(g[0]) - rw + 1):
                    if can(g, x, y, rw, rh):
                        put(g, x, y, rw, rh, 1)
                        if place(k + 1):
                            return True
                        put(g, x, y, rw, rh, 0)
        return False
    return place(0)
