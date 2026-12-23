"""The skater's flesh: an anatomical body from the MakeHuman project (CC0 data, taken from the PyPI package `anny`), shaped with its own
sliders, then moved bone by bone onto this film's skeleton. Everything on top of it - skin colours, clothes, hair, performance - is ours.
Rest pose and axes are those of geo_body.py: metres, x to her right, y forward, z up, arms 35 degrees out."""
import json, gzip, os, numpy as np
from scipy import sparse
from scipy.spatial import cKDTree
SRC = os.path.dirname(os.path.abspath(__file__)); B = os.environ.get('BUILD', os.path.join(os.path.dirname(SRC), 'build')); D = B + '/anny/anny/data/'; MH = D + 'mpfb2/'
rad = np.radians
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def st(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rot(ax, a): x, y, z = unit(ax); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
def between(a, b):
    a, b = unit(a), unit(b); v = np.cross(a, b); s = np.linalg.norm(v); return np.eye(3) if s < 1e-9 else rot(v, np.arctan2(s, a @ b))

# ------------------------------------------------------------------ the open data
def read_obj():
    V, F, g, grp, T, FT = [], [], None, [], [], []
    for l in open(MH + '3dobjs/base.obj'):
        if l.startswith('v '): V.append([float(q) for q in l.split()[1:4]])
        elif l.startswith('vt '): T.append([float(q) for q in l.split()[1:3]])
        elif l.startswith('g '): g = l.split()[1]
        elif l.startswith('f '): F.append([int(q.split('/')[0]) - 1 for q in l.split()[1:]]); FT.append([int(q.split('/')[1]) - 1 for q in l.split()[1:]]); grp.append(g)
    T = np.array(T); return np.array(V), F, np.array(grp), np.array([T[q].mean(0) for q in FT])
def target(p, n=19158):
    """A slider's full displacement."""
    f = (gzip.open(p, 'rt') if p.endswith('.gz') else open(p)); d = np.zeros((n, 3))
    for l in f:
        q = l.split()
        if len(q) == 4 and q[0][0] != '#': d[int(q[0])] = [float(k) for k in q[1:]]
    return d
def ax(v): return np.stack([-v[..., 0], v[..., 2], v[..., 1]], -1) * .1                                    # MakeHuman's decimetres, y up -> ours
GR = json.load(open(MH + 'mesh_metadata/basemesh_vertex_groups.json'))
def group(k): return np.concatenate([np.arange(a, b + 1) for a, b in GR[k]])

# ------------------------------------------------------------------ who she is
MACRO = {'macrodetails/caucasian-female-young': 1.}
def macro():
    M = dict(MACRO); mu, we = .22, .52                                                                       # towards an athletic build, towards slim
    for m, a in (('averagemuscle', 1 - mu), ('maxmuscle', mu)):
        for w, b in (('averageweight', 1 - we), ('minweight', we)): M[f'macrodetails/universal-female-young-{m}-{w}'] = a * b; M[f'macrodetails/proportions/female-young-{m}-{w}-idealproportions'] = a * b * .55
    return M
HEADK = []
SHAPE = {'neck/' + k: w for k, w in {'neck-scale-horiz-decr': .35, 'neck-scale-depth-decr': .25, 'measure-neck-height-incr': .22}.items()}
SHAPE |= {'arms/' + k: w for k, w in {'l-upperarm-fat-decr': .35, 'l-upperarm-shoulder-muscle-decr': .40, 'l-lowerarm-fat-decr': .2}.items()}
SHAPE |= {'torso/' + k: w for k, w in {'measure-waist-circ-decr': .25, 'measure-shoulder-dist-decr': .15}.items()} | {'stomach/stomach-tone-incr': .5, 'hands/l-hand-fingers-length-incr': .35, 'hands/l-hand-fingers-diameter-decr': .30, 'hip/hip-scale-horiz-decr': .15}
SHAPE |= {'head/' + k: w for k, w in {'head-oval': .28, 'head-rectangular': .16, 'head-scale-vert-incr': .16, 'head-fat-decr': .30, 'head-scale-horiz-decr': .14}.items()} | {'cheek/' + k: w for k, w in {'l-cheek-bones-incr': .50, 'l-cheek-volume-decr': .10}.items()}
SHAPE |= {'chin/' + k: w for k, w in {'chin-width-decr': .22, 'chin-bones-decr': .12, 'chin-prominent-incr': .10}.items()} | {'forehead/forehead-scale-vert-incr': .20}
SHAPE |= {'eyes/' + k: w for k, w in {'l-eye-scale-incr': .42, 'l-eye-height2-incr': .20, 'l-eye-corner2-up': .18, 'l-eye-bag-decr': .35, 'l-eye-eyefold-down': .22}.items()}
SHAPE |= {'nose/' + k: w for k, w in {'nose-scale-horiz-decr': .14, 'nose-point-width-decr': .12, 'nose-width1-decr': .15, 'nose-width2-decr': .15, 'nose-scale-vert-incr': .10, 'nose-greek-incr': .10}.items()}
SHAPE |= {'mouth/' + k: w for k, w in {'mouth-upperlip-volume-incr': .32, 'mouth-lowerlip-volume-incr': .55, 'mouth-upperlip-height-incr': .22, 'mouth-lowerlip-height-incr': .42, 'mouth-cupidsbow-incr': .15, 'mouth-angles-up': .15, 'mouth-laugh-lines-in': .12}.items()}
# a private likeness, if there is one, lives in build/face.json and never in the repository; without it she has the generic face above
LIKE = json.load(open(B + '/face.json')) if os.path.exists(B + '/face.json') else {}
if LIKE: SHAPE = {k: w for k, w in SHAPE.items() if k.split('/')[0] not in ('head', 'cheek', 'chin', 'eyes', 'nose', 'mouth', 'forehead')} | LIKE['shape']
FACE = 'eyeBlinkLeft eyeBlinkRight eyeSquintLeft eyeSquintRight mouthSmileLeft mouthSmileRight cheekSquintLeft cheekSquintRight mouthPucker jawOpen mouthClose browInnerUp browOuterUpLeft browOuterUpRight mouthDimpleLeft mouthDimpleRight eyeLookDownLeft eyeLookDownRight mouthUpperUpLeft mouthUpperUpRight eyeWideLeft eyeWideRight'.split()
def shaped():
    V, F, g, uv = read_obj()
    for k, w in {**macro(), **SHAPE}.items():
        ks = [k] if '/l-' not in k else [k, k.replace('/l-', '/r-')]
        for q in ks: V = V + w * target(MH + 'targets/' + q + '.target.gz')
    V = ax(V)
    if 'ctrl' in LIKE:
        from scipy.interpolate import RBFInterpolator
        e = [group(f'helper-{s}-eye') for s in 'rl']; f = RBFInterpolator(LIKE['ctrl'], LIKE['disp'], kernel='thin_plate_spline', smoothing=1.); on = np.flatnonzero((V[:, 2] > .55) & (V[:, 1] > .01)); d = np.zeros_like(V); d[on] = f(V[on] * 100) / 100 * np.clip((V[on, 1:2] - .01) / .05, 0, 1)
        for q in e: d[q] = f(V[q].mean(0)[None] * 100 + [[0, 1.4, 0]])[0] / 100
        V = V + d
    BODYB = [k for k in WT if k.startswith(('neck01', 'neck02', 'spine', 'clav', 'should', 'breast', 'upper', 'lower', 'wrist', 'meta', 'finger', 'pelvis', 'root', 'foot', 'toe'))]; w = (1 - bone_w(BODYB)).clip(0, 1); print('head weight above the ears', w[:13380][V[:13380, 2] > .68].min()); w[13380:18002] = np.where(V[13380:18002, 2] > .5, 1, w[13380:18002]); b = V[:13380]; e = V[group('joint-r-eye')].mean(0); q = b[(np.abs(b[:, 2] - e[2] + .02) < .02) & (b[:, 1] > e[1] - .055)]; k = LIKE.get('scale') or .130 / np.ptp(q[:, 0]); o = V[group('joint-head')].mean(0); print('head scale', round(k, 3)); HEADK.append(k)
    for g_ in GR:
        if g_.startswith('joint') and V[group(g_)].mean(0)[2] > o[2] - .06: w[group(g_)] = 1
    return V + (V - o) * (k - 1) * w[:, None], F, g, uv

# ------------------------------------------------------------------ onto our skeleton
ARM = np.array([np.sin(rad(35)), 0, -np.cos(rad(35))]); SHO = np.array([.162, -.008, 1.432]); A1, A2 = .265, .236; ELB = SHO + ARM * A1; WRI = ELB + ARM * A2
HB = np.array([[np.cos(rad(35)), 0, np.sin(rad(35))], [0, 1, 0], -ARM])                                         # rows: back of the hand, thumb side, towards the elbow
def torso(v, J):
    """Hips and shoulders at our heights; above the shoulders nothing is stretched."""
    h, s = J['r-upper-leg'][2], J['r-shoulder'][2]; k = (1.432 - 1.005) / (s - h); z = v[..., 2]; o = v.copy(); o[..., 2] = np.where(z < s, 1.005 + (z - h) * k, 1.432 + z - s); o[..., 1] = v[..., 1] + SHO[1] - J['r-shoulder'][1]; return o
def swing_twist(R, a):
    """R = swing @ twist, the twist being about a; returns the angle of the twist."""
    w = np.sqrt(max(0, 1 + np.trace(R))) / 2; v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (4 * max(w, 1e-6)); return 2 * np.arctan2(v @ a, w)
def frame(a, b): a = unit(a); b = unit(b - a * (a @ b)); return np.stack([a, b, np.cross(a, b)], 1)
def slerp_id(R, u):
    w = np.clip((np.trace(R) - 1) / 2, -1, 1); a = np.arccos(w); v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); return np.eye(3) if a < 1e-6 else rot(v, a * u)
WT = json.load(open(MH + 'rigs/standard/weights.default.json'))['weights']
def bone_w(names, n=19158):
    w = np.zeros(n)
    for k in names:
        for i, x in WT[k]: w[i] += x
    return w
HANDB = lambda s: [f'wrist.{s}'] + [f'metacarpal{i}.{s}' for i in (1, 2, 3, 4)] + [f'finger{f}-{i}.{s}' for f in range(1, 6) for i in (1, 2, 3)]
def fit(V, J):
    """Arms: every bone gets its own turn, stretch and share of the forearm's twist; blended by the open rig's weights."""
    T = torso(V, J); Jt = {k: torso(j[None], J)[0] for k, j in J.items()}; out = T.copy(); W0 = np.ones(len(V)); acc = np.zeros_like(V); info = {}
    for s, c, sx in (('r', 'R', 1), ('l', 'L', -1)):
        m = np.array([sx, 1, 1]); S, E, H = (Jt[f'{s}-{k}'] * m for k in ('shoulder', 'elbow', 'hand')); P = T * m; f = {q: Jt[f'{s}-finger-{q}'] * m for q in ('2-1', '3-1', '5-1')}
        u, w = unit(E - S), unit(H - E); hs = np.cross(u, w); ht = np.cross(ARM, (0, 1., 0)); Ru = frame(ARM, ht) @ frame(u, hs).T; Rf = frame(ARM, ht) @ frame(w, hs).T; zs = -unit(f['3-1'] - H); ys = f['2-1'] - f['5-1']; ys = unit(ys - zs * (ys @ zs)); Rh = HB.T @ np.stack([np.cross(ys, zs), ys, zs])
        su, sf = A1 / np.linalg.norm(E - S), A2 / np.linalg.norm(H - E); stretch = lambda R, a, k: R @ (np.eye(3) + (k - 1) * np.outer(a, a)); tu = swing_twist(between(u, ARM).T @ Ru, u); tw = swing_twist(Rh @ Rf.T, ARM); tw = (tw + np.pi) % (2 * np.pi) - np.pi; info[c] = np.degrees([tu, tw]); Bu = between(u, ARM)
        seg = {f'shoulder01.{c}': (stretch(slerp_id(Bu, .5), u, 1.), S, S * .5 + SHO * .5), f'upperarm01.{c}': (stretch(Bu @ rot(u, tu * .5), u, su), S, SHO), f'upperarm02.{c}': (stretch(Ru, u, su), S, SHO), f'lowerarm01.{c}': (stretch(rot(ARM, tw * .22) @ Rf, w, sf), E, ELB), f'lowerarm02.{c}': (stretch(rot(ARM, tw * .72) @ Rf, w, sf), E, ELB)}
        for k in HANDB(c): seg[k] = (Rh, H, WRI)
        for k, (R, a, b) in seg.items():
            x = bone_w([k]); i = x > 0; acc[i] += x[i, None] * (((P[i] - a) @ R.T + b) * m); W0[i] -= x[i]
    out = T * W0[:, None] + acc; return out, Jt, info

# ------------------------------------------------------------------ smoothing: one step of Catmull-Clark as a matrix, so sliders and weights go through it too
def catmull(F, n):
    F = np.asarray(F); m = len(F); e = np.stack([F, np.roll(F, -1, 1)], -1).reshape(-1, 2); es = np.sort(e, 1); E, inv, cnt = np.unique(es, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); ne = len(E); fi = np.repeat(np.arange(m), 4)
    Fp = sparse.csr_matrix((np.full(4 * m, .25), (fi, F.ravel())), (m, n)); Em = sparse.csr_matrix((np.full(2 * ne, .5), (np.repeat(np.arange(ne), 2), E.ravel())), (ne, n)); EF = sparse.csr_matrix((np.ones(4 * m), (inv, fi)), (ne, m)); bd = cnt < 2
    Ep = sparse.diags(np.where(bd, 1., .5)) @ Em + sparse.diags(np.where(bd, 0, .5 / np.maximum(cnt, 1))) @ EF @ Fp
    VF = sparse.csr_matrix((np.ones(4 * m), (F.ravel(), fi)), (n, m)); nf = np.asarray(VF.sum(1)).ravel(); VE = sparse.csr_matrix((np.ones(2 * ne), (E.ravel(), np.repeat(np.arange(ne), 2))), (n, ne)); nv = np.asarray(VE.sum(1)).ravel(); k = np.maximum(nf, 1)
    onb = np.asarray(VE[:, np.flatnonzero(bd)].sum(1)).ravel() > 0; inn = sparse.diags(1 / k ** 2) @ VF @ Fp + sparse.diags(2 / k / np.maximum(nv, 1)) @ VE @ Em + sparse.diags((k - 3) / k); bdm = sparse.diags(np.full(n, .5)) + .25 * VE[:, np.flatnonzero(bd)] @ Em[np.flatnonzero(bd)]; Vp = sparse.diags((~onb).astype(float)) @ inn + sparse.diags(onb.astype(float)) @ bdm
    M = sparse.vstack([Vp, Ep, Fp]).tocsr(); ei = inv.reshape(m, 4); c = n + ne + np.arange(m); Q = np.stack([np.stack([F[:, i], n + ei[:, i], c, n + ei[:, (i + 3) % 4]], 1) for i in range(4)], 1).reshape(-1, 4); return M, Q
def normals(v, f):
    c = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]]); n = np.zeros_like(v)
    for i in range(4): np.add.at(n, f[:, i], c)
    return unit(n)
def rings(F, seed, n, inside):
    """How many edges away from the seed loop, walking only over the faces marked inside."""
    d = np.full(n, 99); d[seed] = 0; Q = np.asarray(F)[inside]
    for _ in range(40): m = d[Q].min(1); new = d.copy(); [np.minimum.at(new, Q[:, i], np.minimum(np.minimum(d[Q[:, (i + 1) % 4]], d[Q[:, (i + 3) % 4]]) + 1, 99)) for i in range(4)]; d = new
    return d
def islands(uv):
    from PIL import Image
    a = np.asarray(Image.open(D + 'segmentation/body_parts_segmentation.png').convert('RGB')).astype(int); L = dict(head=(90, 86, 255), mouth=(112, 172, 255), eyeR=(253, 249, 16), eyeL=(249, 108, 136)); p = a[np.clip(((1 - uv[:, 1]) * 1024).round().astype(int), 0, 1023), np.clip((uv[:, 0] * 1024).round().astype(int), 0, 1023)]; return {k: (np.abs(p - np.array(c)).sum(1) < 12) for k, c in L.items()}

# ------------------------------------------------------------------ hands: bones turned joint by joint, then written as sliders
def Ry(a): return rot((0, 1, 0), a)
class Hand:
    """The right hand in its own axes: x back of the hand, y thumb side, z towards the elbow; wrist at the origin."""
    def __init__(s, v, J): s.H = (v - WRI) @ HB.T; s.J = {(f, i): (J[f'r-finger-{f}-{i}'] - WRI) @ HB.T for f in range(1, 6) for i in (1, 2, 3, 4)}; s.w = {(f, i): bone_w([f'finger{f}-{i}.R']) for f in range(1, 6) for i in (1, 2, 3)}
    def chain(s, f, th, spr=1., base=None):
        """Rigid moves of the three bones of finger f. th: curls in degrees added to rest; spr: how much of the resting spread is kept; base: free turn of the thumb's root."""
        p = [s.J[f, i] for i in (1, 2, 3, 4)]; d = [unit(p[i + 1] - p[i]) for i in range(3)]; R, t, out = np.eye(3), np.zeros(3), []
        for i in range(3):
            hx = unit(np.cross(d[0], d[2])) if f == 1 else unit(np.array([0, 1., 0]) - d[i] * d[i][1]); q = rot(hx, rad(th[i]))
            if i == 0: q = q @ rot((1, 0, 0), (1 - spr) * np.arctan2(d[0][1], -d[0][2]) * -1.) if f > 1 else (rot((1, 0, 0), rad(base[0])) @ rot((0, 1, 0), rad(base[1])) @ rot((0, 0, 1), rad(base[2])) @ q if base is not None else q)
            t = t + R @ (p[i] - q @ p[i]); R = R @ q; out.append((R, t))
        return out
    def pose(s, P):
        o = s.H.copy()
        for f, a in P.items():
            for i, (R, t) in enumerate(s.chain(f, *a)): w = s.w[f, i + 1]; k = w > 0; o[k] += w[k, None] * (s.H[k] @ R.T + t - s.H[k])
        return o
    def tips(s, f, a): c = s.chain(f, *a); p = [s.J[f, i] for i in (1, 2, 3, 4)]; return [p[0]] + [c[i][0] @ p[i + 1] + c[i][1] for i in range(3)]
    def grip(s, C, r, rf=(.0092, .0082, .0072)):
        """Close every finger on a can (axis along y through C, radius r) until its bones lie one finger's thickness off the metal."""
        from scipy.optimize import minimize
        P = {}; dist = lambda q: np.hypot(q[0] - C[0], q[2] - C[2]); U = (.35, .7, 1.)
        def cost(a, f): q = s.tips(f, (a, .35)); return sum(((dist(q[i] + (q[i + 1] - q[i]) * u) - r - rf[i]) * 100) ** 2 for i in range(3) for u in U) + 1e-5 * ((np.array(a) - (30, 40, 20)) ** 2).sum()
        for f in (2, 3, 4, 5): m = min((minimize(cost, x0, (f,), 'L-BFGS-B', bounds=[(-25, 85), (0, 95), (0, 60)]) for x0 in ((10, 40, 20), (40, 40, 20), (0, 60, 40))), key=lambda m: m.fun); P[f] = (m.x, .35); print('finger', f, np.round(m.x), f'{m.fun:.2f}')
        def ct(a):
            q = s.tips(1, (a[3:6], 1., a[:3])); e = sum(((dist(q[i] + (q[i + 1] - q[i]) * u) - r - .0095) * 100) ** 2 for i in (1, 2) for u in (.3, .65, 1.)); g = np.array([C[0] - (r + .009) * .93, C[1] + .024, C[2] + (r + .009) * .37]); return e + ((q[3] - g) * 100 * (.45, .8, .45)) @ ((q[3] - g) * 100) + 2e-4 * (a ** 2).sum()
        m = min((minimize(ct, x0, method='L-BFGS-B', bounds=[(-50, 50)] * 3 + [(-30, 40), (-15, 55), (-15, 65)]) for x0 in (np.zeros(6), np.array([0, 25, 0, 0, 20, 20.]), np.array([20, 20, 20, 0, 10, 30.]), np.array([-20, 20, -20, 0, 10, 30.]))), key=lambda m: m.fun); P[1] = (m.x[3:6], 1., m.x[:3]); print('thumb', np.round(m.x), f'{m.fun:.2f}'); return P
CAN_R = .0331
def lip_side(F, lipd, v):
    """+1 on the upper lip, -1 on the lower: the inner loop is cut at the corners of the mouth and each half hands its label outwards."""
    F = np.asarray(F); n = len(lipd); E = np.concatenate([np.stack([F[:, i], F[:, (i + 1) % 4]], 1) for i in range(4)]); L = np.flatnonzero(lipd == 0); on = lipd == 0; e = E[on[E].all(1)]; c = [L[np.argmax(v[L, 0])], L[np.argmin(v[L, 0])]]; e = e[~np.isin(e, c).any(1)]
    lab = np.zeros(n); mid = L[np.abs(v[L, 0]) < .004]; lab[mid[np.argmax(v[mid, 2])]] = 1; lab[mid[np.argmin(v[mid, 2])]] = -1
    for _ in range(60): t = np.zeros(n); np.add.at(t, e[:, 0], lab[e[:, 1]]); np.add.at(t, e[:, 1], lab[e[:, 0]]); lab = np.where(lab == 0, np.sign(t), lab)
    for d in range(1, 9): q = E[(lipd[E[:, 0]] == d - 1) & (lipd[E[:, 1]] == d)]; q2 = E[(lipd[E[:, 1]] == d - 1) & (lipd[E[:, 0]] == d)][:, ::-1]; q = np.concatenate([q, q2]); t = np.zeros(n); np.add.at(t, q[:, 1], lab[q[:, 0]]); lab = np.where((lipd == d), np.sign(t), lab)
    return lab
def seal(v, lipd, side, amount=1.):
    """Lips that touch: the gap the open mesh leaves is shared between the two lips and fades away over them."""
    g = np.linspace(-1, 1, 41) * np.abs(v[lipd <= 1, 0]).max(); hw = (g[1] - g[0]) * 1.6; up, lo = np.full(41, np.nan), np.full(41, np.nan); near = lipd <= 4
    for k, q in enumerate(g):
        for sd, o in ((1, up), (-1, lo)):
            i = np.flatnonzero(near & (side == sd) & (np.abs(v[:, 0] - q) < hw))
            if len(i): i = i[v[i, 1] > v[i, 1].max() - .005]; o[k] = v[i, 2].min() if sd > 0 else v[i, 2].max()
    gap = np.clip(np.nan_to_num(up - lo), -.001, .008); gap = np.convolve(np.pad(gap, 3, 'edge'), np.hanning(9)[1:-1] / np.hanning(9)[1:-1].sum(), 'valid'); w = np.clip(1 - np.maximum(lipd - 1, 0) / 6., 0, 1) ** 1.2; o = v.copy(); o[:, 2] -= side * np.interp(v[:, 0], g, gap) * w * amount * np.where(side > 0, .5, .56); print('mouth gap mm', np.round(gap.max() * 1000, 2)); return o
def build():
    """Everything geo_body.py needs, on a mesh smoothed twice."""
    V, F, g, uv = shaped(); J = {k[6:]: V[group(k)].mean(0) for k in GR if k.startswith('joint')}; v, Jt, info = fit(V, J); n0 = 13380; body = g == 'body'; Fb = np.array([f for f, b in zip(F, body) if b]); isl = {k: m[body] for k, m in islands(uv).items()}; Jn = {k[6:]: v[group(k)].mean(0) for k in GR if k.startswith('joint')}; R = {}
    # rings round the mouth and the eyes: the painted lips and lash line follow the mesh's own loops
    headf = isl['head']; mouthv = np.unique(Fb[isl['mouth']]); hv = np.unique(Fb[headf]); lipd = rings(Fb, np.intersect1d(mouthv, hv), n0, headf); eyed = {s: rings(Fb, np.intersect1d(np.unique(Fb[isl['eye' + s]]), hv), n0, headf) for s in 'RL'}
    v = v.copy(); sd_ = lip_side(Fb[headf], lipd, v[:n0]); v[:n0] = seal(v[:n0], lipd, sd_)
    # hands
    h = Hand(v, Jn); q = h.H; palm = q[(np.abs(q[:, 2] + .076) < .010) & (np.abs(q[:, 1]) < .018) & (bone_w(HANDB('R')) > .9)][:, 0].min(); C = np.array([palm - CAN_R + .0005, -.004, -.082]); print('palm', palm, 'can centre', C); R['canl'] = C
    Z = {'relax': {f: ((9, 12, 6), .55) for f in (2, 3, 4, 5)} | {1: ((0, 4, 8), 1., (0, 10, -6))}, 'open': {f: ((-17, -18, -14), 1.05) for f in (2, 3, 4, 5)} | {1: ((-6, -8, -12), 1., (6, -8, 6))}, 'hook': {f: ((-6, 8, 6), .6) for f in (2, 3, 4, 5)} | {1: ((0, -4, 2), 1., (0, -4, 0))}, 'grip': h.grip(C, CAN_R)}
    P = {k: h.pose(z) for k, z in Z.items()}; mir = np.array([-1, 1, 1]); inv = lambda o: o @ HB + WRI; rest = v.copy(); kR = bone_w(HANDB('R')) > 0; rest[kR] = inv(P['relax'])[kR]
    from json import load as _l
    tree = cKDTree(V[:n0] * mir); dm, mi = tree.query(V[:n0]); L_ = np.arange(n0); kL = np.flatnonzero(bone_w(HANDB('L'))[:n0] > 0); rest[kL] = rest[mi[kL]] * mir; keys = {}
    for k in ('open', 'hook', 'grip'):
        d = np.zeros((n0, 3)); d[kR[:n0]] = (inv(P[k]) - inv(P['relax']))[:n0][kR[:n0]]; keys[f'{k}R'] = d; e = np.zeros((n0, 3)); e[kL] = d[mi[kL]] * mir; keys[f'{k}L'] = e
    TV = np.concatenate([group('helper-upper-teeth'), group('helper-lower-teeth')]); Tf = np.array([f for f, q in zip(F, g) if q in ('helper-upper-teeth', 'helper-lower-teeth')]); ti = np.full(len(V), -1); ti[TV] = np.arange(len(TV)); Tm, Tq = catmull(ti[Tf], len(TV)); R['teeth_v'], R['teeth_f'], R['teeth_K'] = Tm @ v[TV], Tq, {}
    for k in FACE: q = HEADK[-1] * ax(target(D + f'faceunits01/targets/faceunits/{k}.target')); keys[k] = q[:n0]; R['teeth_K'][k] = Tm @ q[TV]
    q = rest[:n0] + keys['mouthSmileLeft'] + keys['mouthSmileRight']; c = (seal(q, lipd, sd_) - q) / 2                    # a smile keeps the lips together
    for k in ('mouthSmileLeft', 'mouthSmileRight'): keys[k] = keys[k] + c
    # weights for our bones
    W = {}; w = lambda *k: bone_w(k)[:n0]; z = rest[:n0, 2]
    for c in 'RL': W['cla' + c] = w(f'clavicle.{c}'); W['dlt' + c] = w(f'shoulder01.{c}'); W['utw' + c] = w(f'upperarm01.{c}'); W['uarm' + c] = w(f'upperarm02.{c}'); W['farm' + c] = w(f'lowerarm01.{c}'); W['ftw' + c] = w(f'lowerarm02.{c}'); W['hand' + c] = w(*HANDB(c))
    n1, n2, n3 = w('neck01'), w('neck02'), w('neck03'); tr = w('spine01', 'spine02', 'spine03', 'spine04', 'spine05', 'breast.L', 'breast.R', 'root', 'pelvis.L', 'pelvis.R', 'upperleg01.L', 'upperleg01.R', 'upperleg02.L', 'upperleg02.R'); c_ = st(1.17, 1.27, z); p_ = 1 - st(1.055, 1.16, z)
    W['chest'] = tr * c_ + n1 * .4; W['pelvis'] = tr * p_; W['spine'] = tr * (1 - c_ - p_).clip(0); W['neck'] = n1 * .6 + n2 + n3 * .45; W['head'] = np.maximum(0, 1 - sum(W.values())) * (z > 1.45)
    # keep what the clothes do not swallow whole, drop the eye sockets, smooth twice
    keep = (rest[Fb][:, :, 2].min(1) > .925) & ~isl['eyeR'] & ~isl['eyeL']; hands_arms = bone_w(sum((HANDB(c) + [f'lowerarm02.{c}'] for c in 'RL'), []))[:n0] > .2; keep |= hands_arms[Fb].all(1); Fk = Fb[keep]; used = np.unique(Fk); re = np.full(n0, -1); re[used] = np.arange(len(used)); Fk = re[Fk]; M1, Q1 = catmull(Fk, len(used)); M2, Q2 = catmull(Q1, M1.shape[0]); M = (M2 @ M1).tocsr(); S = lambda a: np.asarray(M @ a[used])
    R.update(v=S(rest[:n0]), f=Q2, W={k: S(a).clip(0) for k, a in W.items()}, keys={k: S(d) for k, d in keys.items()}, J=Jn, lipd=S(np.minimum(lipd, 12).astype(float)), eyed={s: S(np.minimum(eyed[s], 12).astype(float)) for s in 'RL'}); R['n'] = normals(R['v'], Q2)
    e = v[group('helper-r-eye')]; R['eye'] = e.mean(0); R['eye_r'] = float(np.linalg.norm(e - e.mean(0), axis=1).mean()); R['handJ'] = {(f, i): posed_J(h, Z['relax'], f)[i - 1] for f in range(1, 6) for i in (1, 2, 3, 4)}; R['handB'] = {f: back_of(h, Z['relax'], f) for f in range(1, 6)}; return R
def posed_J(h, P, f): return h.tips(f, P[f])
def back_of(h, P, f):
    """Which way the nail of finger f looks."""
    p = [h.J[f, i] for i in (1, 2, 3, 4)]; d = unit(p[3] - p[2]); hx = unit(np.cross(p[1] - p[0], p[3] - p[2])) if f == 1 else np.array([0, 1., 0]); b = np.cross(hx, d); b = b if f == 1 else b * np.sign(b[0]); b = unit(b - d * (b @ d)); return h.chain(f, *P[f])[2][0] @ b
if __name__ == '__main__':
    R = build(); f = R['f']; c = R['v'][f].mean(1); show = (c[:, 2] > 1.40) | (np.abs(c[:, 0]) > .30); v = R['v'] + R['keys']['gripR'] + R['keys']['openL']; np.savez(B + '/geo/try.npz', v=v, f=f[show]); np.savez(B + '/geo/try_attr.npz', lipd=R['lipd'], eyeR=R['eyed']['R'], eyeL=R['eyed']['L']); print(R['v'].shape, {k: round(float(w.max()), 2) for k, w in R['W'].items()}, 'sum', sum(R['W'].values()).min(), 'eye', R['eye'], R['eye_r'])
