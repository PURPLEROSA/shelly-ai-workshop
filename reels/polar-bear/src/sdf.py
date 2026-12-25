"""Signed-distance helpers and marching cubes, all in numpy. Metres, z up."""
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates
F = np.float32
def ln(v): return np.sqrt((v * v).sum(-1))
def st(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def ell(P, c, r, R=None):
    q = P - F(c); q = q @ F(R) if R is not None else q; q = q / F(r); k0 = ln(q); return k0 * (k0 - 1) / (ln(q / F(r)) + 1e-9)
def cone(P, a, b, r1, r2):
    a, b = F(a), F(b); ab = b - a; h = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return ln(P - a - h[..., None] * ab) - (r1 + (r2 - r1) * h)
def su(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def sub(a, b, k): h = np.clip(.5 - .5 * (a + b) / k, 0, 1); return a + (-b - a) * h + k * h * (1 - h)
def rbox(P, c, h, r): q = np.abs(P - F(c)) - (F(h) - r); return ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
def surf(fn, lo, hi, h, chunk=40):
    lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi - lo) / h).astype(int) + 1; ax = [lo[k] + h * np.arange(n[k]) for k in range(3)]; V = np.empty(n, F)
    for i in range(0, n[0], chunk): V[i:i + chunk] = fn(np.stack(np.meshgrid(ax[0][i:i + chunk], ax[1], ax[2], indexing='ij'), -1).astype(F))
    v, f, _, _ = marching_cubes(V, 0., spacing=(h,) * 3); v = (v + lo).astype(F); n_ = grad(fn, v, h * .6); w = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if (w * n_[f[:, 0]]).sum(-1).mean() < 0: f = f[:, ::-1]
    return v, f.astype(np.int32), n_
def grad(fn, v, e): return unit(np.stack([fn((v + d).astype(F)) - fn((v - d).astype(F)) for d in np.eye(3) * e], -1)).astype(F)
_V = np.random.default_rng(5).normal(size=(64, 64, 64)).astype(F)
def noise(P, s, o=0.): return map_coordinates(_V, np.moveaxis(P * s + o, -1, 0), order=1, mode='grid-wrap')
def Rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
