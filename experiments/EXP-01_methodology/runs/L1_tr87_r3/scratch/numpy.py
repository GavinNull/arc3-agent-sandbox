"""Tiny, pure-Python NumPy subset used by this offline game run."""
import struct

int16 = int

class ndarray:
    def __init__(self, data, dtype=None):
        if isinstance(data, ndarray): data = data.tolist()
        self.data = [list(r) for r in data]
    @property
    def shape(self): return (len(self.data), len(self.data[0]) if self.data else 0)
    @property
    def size(self): return self.shape[0] * self.shape[1]
    def tolist(self): return [r[:] for r in self.data]
    def tobytes(self): return b''.join(struct.pack('<h', int(v)) for r in self.data for v in r)
    def __len__(self): return len(self.data)
    def __iter__(self): return iter(self.data)
    def __getitem__(self, key):
        if isinstance(key, ndarray):
            return Vector([self.data[r][c] for r in range(self.shape[0]) for c in range(self.shape[1]) if key.data[r][c]])
        if isinstance(key, tuple):
            r, c = key
            if isinstance(r, int) and isinstance(c, int): return self.data[r][c]
            rs = range(*r.indices(self.shape[0])) if isinstance(r, slice) else [r]
            cs = range(*c.indices(self.shape[1])) if isinstance(c, slice) else [c]
            return ndarray([[self.data[i][j] for j in cs] for i in rs])
        return self.data[key]
    def __setitem__(self, key, val):
        if isinstance(key, tuple):
            r, c = key
            rs = list(range(*r.indices(self.shape[0]))) if isinstance(r, slice) else [r]
            cs = list(range(*c.indices(self.shape[1]))) if isinstance(c, slice) else [c]
            if isinstance(val, ndarray):
                for i, rr in enumerate(rs):
                    for j, cc in enumerate(cs): self.data[rr][cc] = val.data[i][j]
            else:
                for rr in rs:
                    for cc in cs: self.data[rr][cc] = val
        else: self.data[key] = val
    def _cmp(self, other, op):
        if isinstance(other, ndarray): return ndarray([[op(a,b) for a,b in zip(x,y)] for x,y in zip(self.data,other.data)])
        return ndarray([[op(a,other) for a in x] for x in self.data])
    def __eq__(self, other): return self._cmp(other, lambda a,b:a==b)
    def __ne__(self, other): return self._cmp(other, lambda a,b:a!=b)
    def __and__(self, other): return ndarray([[bool(a and b) for a,b in zip(x,y)] for x,y in zip(self.data,other.data)])
    def any(self, axis=None):
        if axis is None: return any(v for r in self.data for v in r)
        if axis == 1: return Vector([any(r) for r in self.data])
        return Vector([any(self.data[r][c] for r in range(self.shape[0])) for c in range(self.shape[1])])

class Vector(list):
    def tolist(self): return list(self)
    def __neg__(self): return Vector([-v for v in self])

def array(data, dtype=None): return ndarray(data, dtype)
def zeros(shape, dtype=None): return ndarray([[False if dtype is bool else 0 for _ in range(shape[1])] for _ in range(shape[0])])
def ones_like(a, dtype=None): return ndarray([[True if dtype is bool else 1 for _ in range(a.shape[1])] for _ in range(a.shape[0])])
def ascontiguousarray(a, dtype=None): return array(a, dtype)
def count_nonzero(a):
    vals = a if isinstance(a, list) else (v for r in a.data for v in r)
    return sum(1 for v in vals if v)
def where(mask):
    if isinstance(mask, Vector): return (Vector([i for i,v in enumerate(mask) if v]),)
    rs=[]; cs=[]
    for r,row in enumerate(mask.data):
        for c,v in enumerate(row):
            if v: rs.append(r); cs.append(c)
    return Vector(rs), Vector(cs)
def unique(a, return_counts=False):
    vals = sorted(set(v for r in a.data for v in r))
    if return_counts:
        return Vector(vals), Vector([sum(row.count(v) for row in a.data) for v in vals])
    return Vector(vals)
def lexsort(keys):
    return Vector(sorted(range(len(keys[0])), key=lambda i: tuple(k[i] for k in reversed(keys))))
