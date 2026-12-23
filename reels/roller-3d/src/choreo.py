"""The performance: thirty seconds of skating, camera, traffic and falling groceries, written as numbers. Nothing here draws anything.
bake() returns every track; picture, finishing and sound all read them. Scene metres: x east, y north, z up; the sea is at x < -20."""
import numpy as np, math
from scipy.interpolate import CubicHermiteSpline, PchipInterpolator
FPS, DUR = 30, 30.; NF = 900; G = .15; rad = math.radians; V = lambda *a: np.array(a, float)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def bump(t, a, b, c, d): return ss(a, b, t) * (1 - ss(c, d, t))
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def spline(keys):
    T = np.array([k[0] for k in keys], float); P = np.array([k[1] for k in keys], float); d = np.diff(P, axis=0) / np.diff(T)[:, None]; h = np.diff(T)[:, None]; M = np.empty_like(P); M[0], M[-1] = d[0], d[-1]; M[1:-1] = (d[:-1] * h[1:] + d[1:] * h[:-1]) / (h[1:] + h[:-1]); return CubicHermiteSpline(T, P, M)
def rot(axis, a): x, y, z = unit(axis); c, s = math.cos(a), math.sin(a); C = 1 - c; return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
Rx, Ry, Rz = (lambda a, k=k: rot(np.eye(3)[k], a) for k in range(3))

# ------------------------------------------------------------------ where she goes (as approved in the grey-box version)
SP = spline([(t, (x, y)) for t, x, y in [(-.6, -3.6, -12.6), (0, -2.5, -7.7), (1, .5, .4), (2, -3, 9.2), (3, .5, 17.9), (4, -2.5, 26.7), (5, 0, 35.5), (6, 2.5, 44.3), (6.8, 4.9, 50.9), (7, 6, 52.9), (7.6, 8.8, 57), (8.4, 11.5, 62.5), (9.2, 15.5, 68.5), (10, 20.5, 75), (10.8, 26.5, 80),
    (11.5, 32.5, 80.6), (12, 37, 81.3), (12.4, 40.1, 79.2), (12.8, 43.2, 81.1), (13.2, 46.3, 79.2), (13.8, 49.3, 76.3), (14.3, 50, 72.6), (15, 50.2, 67), (15.8, 50, 60.5), (16.6, 50, 53.5), (17.4, 50, 46.5), (18.2, 50, 39.5), (18.9, 50, 34), (19.5, 50, 29.5), (20.1, 50, 25), (20.6, 49.4, 21.2), (21, 47.8, 18), (21.5, 45, 15.05), (22, 41.8, 15)]])
T_GRAB, TOW = 21.5, 3.02
CR = spline([(t, (x, y)) for t, x, y in [(16, 66, 15), (17.5, 66, 15), (19.5, 53.9, 15), (20.5, 47.9, 15), (21.5, 41.95, 15), (22.5, 35.5, 15), (23.3, 29.5, 15), (24, 24, 15.6), (24.6, 19.5, 18), (25.1, 17, 21.5), (25.6, 16.3, 26), (26.2, 16.2, 33), (27, 16.2, 44), (28, 16.2, 60), (29, 16.2, 78), (30, 16.2, 98), (30.8, 16.2, 115)]])
def ground(x): return G * (1 - float(ss(5.6, 6.4, x)))
JUMP = (6.9, 7.6, 1.15)
def zjump(t): a, b, h = JUMP; s = (t - a) / (b - a); return h * 4 * s * (1 - s) if a < t < b else 0.
def _h2(f, t, e=.12): v = f(t + e) - f(t - e); return unit(v)
def sk_heading(t): return _h2(SP, min(max(t, 0), 21.7))
def cr_heading(t): return _h2(CR, max(t, 17.7))
def root(t):
    """Position on the ground and unit heading, spins excluded."""
    if t < T_GRAB: p = SP(t); h = sk_heading(t); u = float(ss(T_GRAB - .55, T_GRAB, t)); return V(p[0], p[1], ground(p[0]) + zjump(t)), h if u <= 0 else unit(h * (1 - u) + cr_heading(t) * u)
    c, h = CR(t), cr_heading(t); return V(c[0] - h[0] * TOW, c[1] - h[1] * TOW, 0), h
def spin(t): return 2 * math.pi * float(ss(4.86, 5.52, t) + ss(10.86, 11.94, t))
SKID = PchipInterpolator([-1, 0, 30, 31], [0, 0, 0, 0])

# ------------------------------------------------------------------ her body: pelvis, feet and hands as targets; joints by inverse kinematics
HIPZ, L1, L2 = 1.005, .4131, .4141; SHO = V(.162, -.008, 1.432); A1, A2 = .265, .236
def stroke(t):
    """Skating: one leg glides under her while the other pushes out and back, then swings home. Returns pelvis and both feet in her own frame."""
    ph = 1.02 * t + .1; F = {}; b = (ph % 1.)
    for s, o in ((1, 0.), (-1, .5)):
        p = (ph + o) % 1.; gl = 1 - ss(.0, .06, p) + ss(.94, 1, p)
        x = np.interp(p, [0, .12, .38, .60, .72, .86, 1], [.055, .045, .10, .40, .46, .24, .055]); y = np.interp(p, [0, .12, .38, .60, .72, .86, 1], [.10, .10, .02, -.20, -.36, -.20, .10]); z = np.interp(p, [0, .60, .68, .80, .93, 1], [0, 0, .06, .13, .05, 0]); yaw = np.interp(p, [0, .2, .45, .6, .74, .9, 1], [2, 4, 18, 28, 30, 12, 2]); pit = np.interp(p, [0, .55, .70, .85, 1], [0, 0, -24, -14, 0]); F[s] = (V(s * x, y, z), rad(-s * yaw), rad(pit))
    side = math.cos(2 * math.pi * (ph - .22)); up = .018 * math.cos(4 * math.pi * (ph - .1)); return V(.075 * side, -.02, -.135 + up), rad(-5) * side, F, side
def poses(t):
    pel, roll, F, side = stroke(t); sw = side
    d = dict(px=pel[0], py=pel[1], pz=pel[2], pp=rad(13), pr=roll, py_=rad(7) * sw, sp=rad(20), sr=-roll * .8, tw=rad(-13) * sw, nk=rad(-15), hy=0., hr=0.)
    for s, k in ((1, 'R'), (-1, 'L')): d.update({f'f{k}{a}': v for a, v in zip('xyz', F[s][0])}); d[f'f{k}w'], d[f'f{k}p'] = F[s][1], F[s][2]; q = sw * s; d.update({f'h{k}x': .16 - .10 * max(-q, 0) + .10 * max(q, 0), f'h{k}y': -.27 * q + .06, f'h{k}z': -.36 + .10 * abs(q), f'e{k}': 0.})
    P = lambda **k: k
    both = lambda x, y, z, w=0., p=0.: {'fRx': x, 'fLx': -x, 'fRy': y, 'fLy': y, 'fRz': z, 'fLz': z, 'fRw': -w, 'fLw': w, 'fRp': p, 'fLp': p}
    arms = lambda x, y, z: {f'h{k}{a}': v for k in 'RL' for a, v in zip('xyz', (x, y, z))}
    POINT = P(hRx=.10, hRy=.16, hRz=.44, nk=rad(26), sp=rad(4), pp=rad(4), tw=rad(-8)); SPIN = P(px=0, py=0, pz=-.045, pp=rad(2), pr=0, py_=0, sp=rad(2), sr=0, tw=0, nk=rad(-2), **both(.085, .02, 0, rad(6)), **arms(.47, .02, .05))
    TUCK = P(px=0, py=-.06, pz=-.12, pp=rad(20), pr=0, sp=rad(24), tw=rad(6), nk=rad(-22), fRx=.13, fLx=-.13, fRy=.10, fLy=-.05, fRz=.46, fLz=.40, fRw=rad(-8), fLw=rad(10), fRp=rad(8), fLp=rad(-10), hRx=.30, hRy=.30, hRz=-.04, hLx=.42, hLy=-.04, hLz=.06)
    LAND = P(pz=-.30, py=-.08, pp=rad(24), sp=rad(26), nk=rad(-24), **both(.14, .06, 0, rad(4)), **arms(.34, .22, -.16)); c = math.sin(2 * math.pi * (t - 12.0) / .8); SLAL = P(px=.13 * c, py=-.03, pz=-.17, pr=rad(-14) * c, sr=rad(9) * c, tw=rad(16) * c, pp=rad(14), sp=rad(14), fRx=.05 - .20 * c * .6, fLx=-.05 - .20 * c * .6, fRy=.14 * c, fLy=-.14 * c, fRz=0, fLz=0, fRw=rad(-12) * c, fLw=rad(-12) * c, fRp=0, fLp=0, hRx=.36, hRy=.10 + .1 * c, hRz=-.12 + .12 * c, hLx=.36, hLy=.10 - .1 * c, hLz=-.12 - .12 * c)
    GLIDE = P(px=0, py=-.02, pz=-.10, pp=rad(8), pr=0, py_=0, sp=rad(8), sr=0, tw=0, **both(.10, .0, 0, rad(3)), hLx=.22, hLy=.10, hLz=-.34); GLIDE.update(fLy=.10, fRy=-.08)
    SWIPE = P(hLx=.34, hLy=.30, hLz=-.30, tw=rad(16), sp=rad(16), nk=rad(-14)); CATCH = P(hRx=.33, hRy=.20, hRz=.08, tw=rad(-14), nk=rad(8), hy=rad(-26)); HOLD = P(hRx=-.02, hRy=.24, hRz=.05, hLx=-.185 + .34 * float(ss(16.86, 16.99, t)), hLy=.235 - .04 * float(ss(16.86, 16.99, t)), hLz=.115 - .20 * float(ss(16.86, 16.99, t)), nk=rad(-7), hy=rad(-5), tw=rad(-4), sp=rad(5)); DRINK = P(hRx=-.075, hRy=.165, hRz=.155, hLx=.20, hLy=.05, hLz=-.40, nk=rad(15), hy=rad(-5), sp=rad(-3), tw=0)
    CHEER = P(hRx=.20, hRy=.18, hRz=.30, hLx=.30, hLy=.10, hLz=-.28, nk=rad(-4), hy=0)
    DUCK = P(px=.02, py=-.16, pz=-.575, pp=rad(20), pr=0, py_=0, sp=rad(34), sr=0, tw=0, nk=rad(-34), fLx=-.045, fLy=.02, fLz=0, fLw=0, fLp=0, fRx=.10, fRy=.70, fRz=.17, fRw=0, fRp=rad(12), hRx=.16, hRy=.40, hRz=-.12, hLx=.24, hLy=.36, hLz=-.10)
    CHASE = P(pp=rad(20), sp=rad(28), nk=rad(-26), hRx=.12, hRy=.42, hRz=-.10, hLx=.14, hLy=.40, hLz=-.12); br = .010 * math.sin(5.2 * t) + .006 * math.sin(11 * t)
    SKITCH = P(px=0, py=-.12, pz=-.24 + br, pp=rad(22), pr=0, py_=0, sp=rad(20), sr=0, tw=0, nk=rad(-30), hy=0, fRx=.15, fLx=-.15, fRy=.06, fLy=-.02, fRz=0, fLz=0, fRw=rad(-5), fLw=rad(5), fRp=0, fLp=0, eR=1., eL=1.)
    W = [(POINT, bump(t, .65, 1.05, 1.9, 2.35)), (SPIN, bump(t, 4.75, 4.98, 5.42, 5.65)), (LAND, bump(t, 6.45, 6.82, 6.90, 7.05) * .8), (TUCK, bump(t, 6.88, 7.08, 7.40, 7.60)), (LAND, bump(t, 7.45, 7.62, 7.72, 8.15)), (SPIN, bump(t, 10.6, 10.95, 11.80, 12.05)), (SLAL, bump(t, 11.9, 12.15, 13.4, 13.8)), (GLIDE, bump(t, 14.35, 14.7, 18.3, 18.7)), (SWIPE, bump(t, 14.55, 14.86, 14.98, 15.35)),
         (CATCH, bump(t, 15.80, 16.12, 16.30, 16.52)), (HOLD, bump(t, 16.36, 16.62, 17.05, 17.30)), (DRINK, bump(t, 17.08, 17.42, 18.02, 18.34)), (CHEER, bump(t, 18.10, 18.45, 18.55, 18.85)), (DUCK, bump(t, 18.50, 18.95, 19.75, 20.20)), (CHASE, bump(t, 20.35, 20.7, 21.3, 21.5)), (SKITCH, float(ss(T_GRAB - .28, T_GRAB + .06, t)))]
    for q, w in W:
        w = float(w)
        if w > 1e-4:
            for k, v in q.items(): d[k] = d[k] * (1 - w) + v * w
    if t > T_GRAB:                                                              # towed: a hand lets go and she turns to wave at the lens; later a fist in the air
        w = float(bump(t, 22.05, 22.80, 24.15, 24.85)); wv = math.sin(2 * math.pi * 1.9 * t); Q = P(eL=0., hLx=.30 + .10 * wv, hLy=-.10, hLz=.36, tw=rad(38), py_=rad(16), hy=rad(66), nk=rad(-4), sp=rad(6), pp=rad(14)); w2 = float(ss(25.5, 26.0, t)); Q2 = P(eR=0., hRx=.09, hRy=.07 + .03 * math.sin(7 * t), hRz=.47 + .02 * math.sin(14 * t), sp=rad(10), pp=rad(14), nk=rad(-10), tw=rad(-10))
        for q, u in ((Q, w), (Q2, w2)):
            for k, v in q.items(): d[k] = d[k] * (1 - u) + v * u
    return d
def basis(a, b):
    """Right-handed frame with first axis a and second axis as near b as possible."""
    a = unit(a); b = np.asarray(b, float); b = unit(b - a * (a @ b)); return np.stack([a, b, np.cross(a, b)], 1)
def ik(p, q, l1, l2, pole):
    """Middle joint of a two-bone chain from p to q bending towards pole; q is pulled in if out of reach."""
    d = q - p; r = np.linalg.norm(d); m = l1 + l2 - .0015
    if r > m: d = d * m / r; q = p + d; r = m
    a = (l1 * l1 - l2 * l2 + r * r) / (2 * r); h = math.sqrt(max(l1 * l1 - a * a, 0)); u = d / r; n = unit(pole - u * (u @ pole)); return p + u * a + n * h, q
def elbow(u, s, fixed, w, lift):
    """Where the elbow points, in the chest's frame: back and a little out on a hanging arm, carried along as the arm swings, so that it never lines up with the arm."""
    u = unit(u); c = -u[2]; ax = np.cross(V(0, 0, -1), u); f = V(s * .16, -1, 0); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); f = f + K @ f + K @ K @ f / max(1 + c, .08) + V(0, 0, -.55) * math.hypot(u[0], u[1]); return unit(unit(f) * (1 - lift) + unit(fixed) * lift) * (1 - w) + unit(fixed) * w
def T4(R, p, o): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p - R @ o; return M
CANL = V(-.054, -.004, -.082); HB = np.stack([[math.cos(rad(35)), 0, math.sin(rad(35))], [0, 1, 0], [-math.sin(rad(35)), 0, math.cos(rad(35))]]).T       # can in the right palm; the hand's own axes in the rest pose
def solve(t, J, wind=None):
    """All bones at time t as rest-to-pose matrices in the world. J: rest joints."""
    d = poses(t); R0, h = root(t); yaw = math.atan2(-h[0], h[1]) + spin(t); W = Rz(yaw); S = lambda v: R0 + W @ np.asarray(v, float); D = {}
    Rp = W @ Rz(d['py_']) @ Ry(-d['pr']) @ Rx(-d['pp']); pc = S((d['px'], d['py'], J['pelvis'][2] + d['pz'])); D['pelvis'] = T4(Rp, pc, J['pelvis'])
    j = lambda M, n: M[:3, :3] @ J[n] + M[:3, 3]; Rs = W @ Rz(d['py_'] + d['tw'] * .4) @ Ry(-(d['pr'] + d['sr'] * .5)) @ Rx(-(d['pp'] * .8 + d['sp'] * .45)); D['spine'] = T4(Rs, j(D['pelvis'], 'spine'), J['spine'])
    Rc = W @ Rz(d['py_'] + d['tw']) @ Ry(-(d['pr'] + d['sr'])) @ Rx(-(d['pp'] * .7 + d['sp'])); D['chest'] = T4(Rc, j(D['spine'], 'chest'), J['chest'])
    nk = -(d['pp'] * .7 + d['sp']) ; hx = nk * .35 + (d['nk'] - nk * .0) * 1.; Rn = W @ Rz(d['py_'] + d['tw'] * .8 + d['hy'] * .45) @ Ry(-(d['pr'] + d['sr']) * .5) @ Rx(nk * .55 + (d['nk'] + (d['pp'] * .7 + d['sp']) * .8) * .5); D['neck'] = T4(Rn, j(D['chest'], 'neck'), J['neck'])
    Rh = W @ Rz(d['py_'] + d['tw'] * .7 + d['hy']) @ Ry(-(d['pr'] + d['sr']) * .25 - d['hr']) @ Rx(d['nk'] * .55 + (0 if abs(d['nk']) < 0 else 0)); D['head'] = T4(Rh, j(D['neck'], 'head'), J['head'])
    feet = {}
    for k, s in (('R', 1), ('L', -1)):
        H = j(D['pelvis'], 'thigh' + k); Rf = W @ Rz(d[f'f{k}w']) @ Rx(d[f'f{k}p']); A = S((d[f'f{k}x'], d[f'f{k}y'], d[f'f{k}z'] + J['foot' + k][2])); pole = W @ Rz(d[f'f{k}w'] * .6 + d['py_']) @ V(s * .10, 1, .05); K, A = ik(H, A, L1, L2, pole); f0 = V(0, 1, 0)
        for n, p, q, o0, o1 in (('thigh', H, K, 'thigh', 'shin'), ('shin', K, A, 'shin', 'foot')):                  # framed by the knee's hinge, never by the pole itself: a raised thigh can point along it
            Bn = basis(q - p, np.cross(A - H, pole)); w0 = J[o1 + k] - J[o0 + k]; Bo = basis(w0, np.cross(w0, f0)); D[n + k] = T4(Bn @ Bo.T, p, J[o0 + k])
        D['foot' + k] = T4(Rf, A, J['foot' + k]); feet[k] = (A, Rf)
    tr = None
    if t > T_GRAB - .4: c, ch = CR(t), cr_heading(t); tr = c, ch
    for k, s in (('R', 1), ('L', -1)):
        S0 = j(D['chest'], 'uarm' + k); Rg = None; tg = S0 + Rc @ V(s * d[f'h{k}x'], d[f'h{k}y'], d[f'h{k}z']); e = d[f'e{k}']; hf = None
        if tr is not None and e > 0: c, ch = tr; lat = V(ch[1], -ch[0], 0); g = V(c[0], c[1], 0) - V(ch[0], ch[1], 0) * 2.33 + lat * s * .27 + V(0, 0, 1.055); tg = tg * (1 - e) + g * e
        gr = float(bump(t, 15.95, 16.22, 20.15, 20.36)) if k == 'R' else 0.
        if gr > 0:                                                                # the can decides: where it is, how it tilts, and so where the hand must be
            wh, wd = float(bump(t, 16.36, 16.62, 17.05, 17.30)), float(bump(t, 17.08, 17.42, 18.02, 18.34)); mouth = Rh @ (V(0, .012, 1.656) + V(0, .0970, -.0478) - J['head']) + D['head'][:3, :3] @ J['head'] + D['head'][:3, 3]; ax = unit(Rc @ unit(V(.06, -.06, 1)) * (1 - wd) + Rh @ unit(V(.10, -.86, .50)) * wd); r_ = Rc @ rot((0, 0, 1), rad(-28) * wh) @ V(1, 0, 0); r_ = unit(r_ - ax * (r_ @ ax)); Rq = np.stack([r_, ax, np.cross(r_, ax)], 1); c0 = tg + Rc @ V(-.02, .06, 0); cp = c0 * (1 - wh - wd) + (S0 + Rc @ V(-.105, .29, .105)) * wh + (mouth - ax * .060 + Rh @ V(0, .004, -.004)) * wd; tg = tg * (1 - gr) + (cp - Rq @ CANL) * gr
        lift = float(ss(.02, .40, (tg - S0) @ Rc[:, 2])); Rcl = Rc @ Ry(-s * rad(24) * lift); D['cla' + k] = T4(Rcl, j(D['chest'], 'cla' + k), J['cla' + k]); S1 = j(D['cla' + k], 'uarm' + k); pole = Rc @ elbow(Rc.T @ (tg - S1), s, V(s * .75, -.55, -.60) * (1 - lift) + V(s * .9, -.25, -.1) * lift, float(bump(t, 15.55, 15.95, 18.4, 18.9)), float(ss(-.12, .50, (tg - S0) @ Rc[:, 2]))); E, Q = ik(S1, tg, A1, A2, pole); a0 = unit(J['farm' + k] - J['uarm' + k]); f0 = V(0, -1, 0)
        for n, p, q, o0 in (('uarm', S1, E, 'uarm'), ('farm', E, Q, 'farm')): D[n + k] = T4(basis(q - p, np.cross(Q - S1, pole)) @ basis(a0, np.cross(a0, f0)).T, p, J[o0 + k])
        # palm: hangs with the forearm; on the car it lies on the lid; round the can it closes sideways
        fd = unit(Q - E); Rg = D['farm' + k][:3, :3]
        if e > 0: ch = tr[1]; up = V(0, 0, 1); tgt = basis(unit(V(ch[0], ch[1], -.42)), up) @ basis(a0, V(s * math.cos(rad(35)), 0, math.sin(rad(35)))).T; Rg = slerp(Rg, tgt, float(ss(.2, .9, e)))
        if gr > 0: Rg = slerp(Rg, Rq @ HB.T, gr)
        D['hand' + k] = T4(Rg, Q, J['hand' + k])
        # flesh does not turn all at once: the shoulder takes half the swing, the upper arm half its own twist, the forearm two thirds of the wrist's
        Ru, Rf = D['uarm' + k][:3, :3], D['farm' + k][:3, :3]; q = Rcl.T @ Ru; tw = twist(q, a0); Sw = q @ rot(a0, -tw); D['dlt' + k] = T4(Rcl @ slerp(np.eye(3), Sw, .5), S1, J['dlt' + k]); D['utw' + k] = T4(Rcl @ Sw @ rot(a0, tw * .5), S1, J['utw' + k]); D['ftw' + k] = T4(Rf @ rot(a0, twist(Rf.T @ Rg, a0) * .66), E, J['ftw' + k])
    return D, R0, yaw, d
def quat(R):
    w = math.sqrt(max(0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2; x = math.sqrt(max(0, 1 + R[0, 0] - R[1, 1] - R[2, 2])) / 2; y = math.sqrt(max(0, 1 - R[0, 0] + R[1, 1] - R[2, 2])) / 2; z = math.sqrt(max(0, 1 - R[0, 0] - R[1, 1] + R[2, 2])) / 2; return V(w, math.copysign(x, R[2, 1] - R[1, 2]), math.copysign(y, R[0, 2] - R[2, 0]), math.copysign(z, R[1, 0] - R[0, 1]))
def mat3(q): w, x, y, z = unit(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
def twist(R, a): q = quat(R); q = -q if q[0] < 0 else q; return 2 * math.atan2(q[1:] @ a, q[0])
def slerp(A, B, u): a, b = quat(A), quat(B); b = -b if a @ b < 0 else b; return mat3(a * (1 - u) + b * u)

# ------------------------------------------------------------------ camera (as approved, with the lens now a real 15 mm on a gimbal)
CK = [(-.5, 's', .5, 0, 14.2), (0, 's', .5, 0, 12.6), (.7, 's', .5, .15, 8.4), (1.25, 's', .45, .35, 4.5), (1.65, 's', .35, .55, 3.05), (2.05, 's', -.6, 1.5, 4.1), (2.5, 's', -2.1, 1.9, 2.9), (2.9, 's', -2.9, .8, 1.0), (3.3, 's', -1.3, -1.7, .75), (3.65, 's', 1.0, -1.35, 1.45), (3.95, 's', 1.75, -.2, 1.55), (4.35, 's', 2.9, 1.9, .55), (4.75, 's', .4, 3.0, 1.9), (5.1, 's', -2.2, 1.7, 2.9), (5.5, 's', -2.9, .2, 1.2), (5.85, 's', -1.9, .35, .26), (6.35, 's', -2.5, .15, .36), (6.9, 's', -1.3, .5, .32), (7.25, 's', 0, .8, .30), (7.6, 's', 1.5, .65, .45), (8.0, 's', 2.4, .5, 1.15), (8.45, 's', 3.9, .9, 3.5), (8.95, 's', 3.6, 1.9, 2.7), (9.4, 's', 2.3, 2.3, .50),
      (9.85, 's', 1.0, 2.0, 1.45), (10.3, 's', 1.0, 3.9, 2.3), (10.75, 's', 2.4, 2.1, .60), (11.1, 's', 2.0, .4, 1.5), (11.5, 's', 2.9, -1.4, .55), (11.95, 's', 1.1, -2.6, 2.1), (12.4, 'w', 41, 82.7, 1.1), (12.75, 'w', 43.5, 82.6, .60), (13.1, 'w', 46.1, 82.1, 1.75), (13.45, 'w', 48.3, 80.9, 1.5), (13.8, 's', -3, 0, .75), (14.2, 's', -3.3, 0, .45), (14.6, 's', -1.4, .35, 1.6), (14.95, 's', -1.7, .3, 2.45), (15.3, 's', -3.6, .5, .95), (15.55, 's', -2.9, .8, .40), (15.8, 's', -1.2, 1.1, .95), (16, 's', .2, 1.12, 1.35), (16.3, 's', 1.6, .5, 1.5), (16.6, 's', .95, .25, 1.58), (16.85, 's', .80, .14, 1.62), (17, 's', .78, .08, 1.62),
      (17.4, 's', 3.0, -.35, .70), (17.75, 's', .92, -.14, 1.60), (18.05, 's', .82, -.12, 1.62), (18.45, 's', 3.4, 0, 1.75), (18.85, 's', 3.9, .2, .62), (19.45, 's', 2.6, .3, .30), (20.05, 's', 2.5, 1.7, .95), (20.5, 'w', 46.6, 22.9, 1.30), (20.8, 'w', 47.0, 21.75, .80), (21, 'w', 48.1, 20.5, .70), (21.25, 'w', 49.2, 17.5, 1.05), (21.55, 'w', 47.9, 13.7, 1.75), (22.1, 'c', 3.4, -1.7, .85), (22.65, 'c', 1.7, -1.45, 1.35), (23.05, 'c', 1.35, -1.30, 1.50), (23.6, 'c', 3.3, -1.6, .38), (24.15, 'c', 1.7, -1.35, 1.95), (24.7, 'c', 3.9, -.6, .70), (25.25, 'c', 6.2, 0, 3.4), (25.8, 'c', 5.2, .2, 2.3), (26.4, 'w', 17.1, 24.3, 4.8), (27, 'w', 17.5, 28, 8.2), (28, 'w', 18, 34, 13), (29, 'w', 18.5, 40, 18.5), (30, 'w', 19, 44, 24), (30.8, 'w', 19.3, 46, 28)]
def _res(k):
    t, m, a, b, c = k
    if m == 'w': return t, (a, b, c)
    if m == 'c': h = cr_heading(t); C = CR(t); p = C - h * (TOW + a) + V(h[1], -h[0]) * b; return t, (p[0], p[1], c)
    h = sk_heading(t); p = SP(t) + h * a + V(h[1], -h[0]) * b; return t, (p[0], p[1], ground(p[0]) + c)
CP = spline([_res(k) for k in CK]); ROLL = [(0, 0), (2.6, 0), (3.4, -10), (4.2, 8), (5, -6), (5.6, -6), (7.25, 10), (8.2, 0), (10.2, -8), (11.2, 6), (12.6, 0), (14, 8), (15, 0), (16, -6), (17, 0), (17.4, 5), (18, 0), (20.4, 0), (21.3, -9), (22.4, 0), (24.4, 6), (25.6, 0), (31, 0)]
def roll_at(t):
    for (a, x), (b, y) in zip(ROLL, ROLL[1:]):
        if a <= t <= b: return x + (y - x) * float(ss(a, b, t))
    return 0.
def closeness(d): return float(ss(2.35, 1.35, d))
def camera(t, chest, face):
    """The closer the lens comes, the more it looks at her face; further out it holds the whole body."""
    P = CP(t); u = max(float(bump(t, 15.7, 16.3, 18, 18.5)), closeness(np.linalg.norm(face - P)) * float(ss(2.6, 3.2, t)) * (1 - float(bump(t, 5.6, 5.85, 7.7, 8.0))) * .85); tg = chest * (1 - u) + face * u - V(0, 0, .062) * float(bump(t, 16.35, 16.6, 17.05, 17.25)); w = float(ss(26, 28.6, t)); d = np.linalg.norm(tg - P); tg = tg + V(-.40 * d * w, 0, .16 * d * w); v = tg - P; vh = V(v[0], v[1], 0); L = np.linalg.norm(vh); hd = vh / L if L > 1e-4 else V(0, 1, 0); w = 1 - float(ss(1.25, 2.3, t)); a = rad(-220 + 220 * float(ss(0, 2.6, t)))
    if w > 1e-4: hd = unit(hd * (1 - w) + V(math.sin(a), math.cos(a), 0) * w)
    p = math.atan2(v[2], max(L, 1e-4)); D = hd * math.cos(p) + V(0, 0, math.sin(p)); up = -hd * math.sin(p) + V(0, 0, math.cos(p)); up = rot(D, rad(roll_at(t))) @ up; return P, np.stack([np.cross(D, up), up, -D], 1)

# ------------------------------------------------------------------ props
T_CATCH, T_CRACK, T_TOSS, T_ORANGE = 16.25, 16.88, 20.3, 14.87
def car_x(t): return 74. if t < 19 else max(30., 74 - 4. * (t - 19))
def groceries(seed=11):
    g = np.random.default_rng(seed); O, B = [], []
    for l, n in enumerate((4, 3, 2, 1)):
        for i in range(n):
            for j in range(n): O.append((V(51.8 + (i - (n - 1) / 2) * .088, 66.5 + (j - (n - 1) / 2) * .088, .80 + .043 + l * .066), V(g.uniform(-2., .4), g.uniform(-7.5, -3), g.uniform(.4, 2.6)), (3 - l) * .05 + g.uniform(0, .10)))
    for _ in range(46): O.append((V(51.8 + g.uniform(-.30, .30), 66.5 + g.uniform(-.42, .42), .845 + g.uniform(0, .10)), V(g.uniform(-2.2, .5), g.uniform(-7, -2.2), g.uniform(.3, 2.4)), .05 + g.uniform(0, .3)))
    for k in range(30):
        for xs, s in ((48.14, 1), (51.86, -1)):
            y = 64.2 - k * 1.0 + g.uniform(-.3, .3); tt = 14.3
            while tt < 19.6 and SP(tt)[1] > y: tt += .02
            B.append((V(xs, y, 2.22), V(s * g.uniform(.7, 1.7), g.uniform(-1.8, .2), g.uniform(.3, 1.4)), V(*g.uniform(-7, 7, 2), g.uniform(-4, 4)), tt + g.uniform(.02, .35), int(g.integers(0, 12))))
    return O, B
def orange(o, t, r=.044):
    p, v, dl = o; u = t - T_ORANGE - dl
    if u <= 0: return p, 0.
    tf = (v[2] + math.sqrt(v[2] ** 2 + 19.6 * (p[2] - r - .035))) / 9.8
    if u < tf: return p + v * u + V(0, 0, -4.9 * u * u), 6 * u
    e = 0; q = p + v * tf; z = 0; vz = abs(v[2] - 9.8 * tf) * .42; w = u - tf; tb = 2 * vz / 9.8
    while w > tb > .05: w -= tb; vz *= .42; tb = 2 * vz / 9.8
    z = max(0, vz * w - 4.9 * w * w) if tb > .05 else 0; e = (1 - math.exp(-.45 * (u - tf))) / .45; return V(min(51.45, max(48.55, q[0] + v[0] * .4 * e)), q[1] + v[1] * .85 * e, r + .035 + z), 6 * tf + abs(v[1]) * .85 * e / r * .8
def faller(b, t):
    p, v, w, t0, _ = b; u = t - t0
    if u <= 0: return p, V(0, 0, 0)
    tf = (v[2] + math.sqrt(v[2] ** 2 + 19.6 * (p[2] - .12))) / 9.8; c = min(u, tf); q = p + v * c + V(0, 0, -4.9 * c * c)
    if u > tf: e = (1 - math.exp(-3 * (u - tf))) / 3; q = q + V(v[0], v[1], 0) * .5 * e; q[2] = .12; a = w * tf; return q, V(math.pi / 2 * round(a[0] / (math.pi / 2)), 0, a[2] + w[2] * .3 * e)
    q[2] = max(q[2], .12); return q, w * c

# ------------------------------------------------------------------ bake
SUNK = [(0, 102, 34), (5, 114, 39), (7.6, 146, 50), (10.5, 176, 63), (13.8, 200, 64), (14.2, 250, 40), (18.6, 293, 8.2), (22, 296, 5.6), (26, 298.5, 4.2), (30.5, 301, 2.6)]          # azimuth (from north, clockwise), elevation
EVK = [(0, -.1), (6, -.2), (10.5, -.35), (12, -.2), (13.4, -.1), (14.0, .25), (14.7, .10), (18.2, .10), (18.9, .15), (19.45, .55), (20.2, .85), (23, 1.0), (26, 1.15), (30.5, 1.45)]                                    # exposure in stops, lagging behind doors like a real camera
def sun_dir(t): a = [np.interp(t, [k[0] for k in SUNK], [k[i] for k in SUNK]) for i in (1, 2)]; az, el = rad(a[0]), rad(a[1]); return V(math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))
def bake(J, sub=.15, n=NF, hair=True):
    """Every track at three shutter moments (open, middle, close)."""
    U = (-sub, 0, sub); names = [k for k in J if not k.startswith(('h0', 'h1', 'h2', 'wh'))]; out = {k: np.empty((n, 3, 4, 4)) for k in J}; cam = np.empty((n, 3, 3)); cr = np.empty((n, 3, 3, 3)); T = dict(root=np.empty((n, 3)), yaw=np.empty(n), can=np.empty((n, 3, 4, 4)), foc=np.empty(n), ev=np.empty(n), sun=np.empty((n, 3)), lens=np.empty(n), speed=np.empty(n))
    HC = V(0, .012, 1.656); dist = 0.; pr = None
    from collections import defaultdict
    def can_in_hand(D):
        M = D['handR']; R = M[:3, :3] @ HB; r_, ax = R[:, 0], R[:, 1]; return M[:3, :3] @ (J['handR'] + HB @ CANL) + M[:3, 3], np.stack([r_, np.cross(ax, r_), ax], 1)
    Dc, *_ = solve(T_CATCH, J); pc, Rk_c = can_in_hand(Dc); Dt, *_ = solve(T_TOSS, J); pt, Rk_t = can_in_hand(Dt); vt = np.append((SP(T_TOSS + .05) - SP(T_TOSS - .05)) * 10, 0); vtoss = V(vt[0] * .5 + 3, vt[1] * .5, 4.2); p0 = V(48.20, pc[1], 2.16)
    for i in range(n):
        for m, u in enumerate(U):
            t = (i + u) / FPS; D, R0, yaw, d = solve(t, J)
            for k in names: out[k][i, m] = D[k]
            chest = R0 + V(0, 0, 1.20 + d['pz'] * .9); H = D['head']; face = H[:3, :3] @ (HC + V(0, .05, -.01)) + H[:3, 3]; P, C = camera(t, chest, face); cam[i, m], cr[i, m] = P, C
            M = np.eye(4)
            if t < T_CATCH - .42: M[:3, 3] = p0
            elif t < T_CATCH: s = (t - T_CATCH + .42) / .42; M[:3, :3] = rot((1, .4, .2), 4.2 * (1 - s)) @ Rk_c if s > .02 else np.eye(3); M[:3, 3] = V(p0[0] + (pc[0] - p0[0]) * s, pc[1] + (SP(t)[1] - SP(T_CATCH)[1]) * s * 0, p0[2] + (pc[2] - p0[2]) * s * s)
            elif t < T_TOSS: M[:3, 3], M[:3, :3] = can_in_hand(D)
            else: tau = t - T_TOSS; tf = (vtoss[2] + math.sqrt(vtoss[2] ** 2 + 19.6 * (pt[2] - .035))) / 9.8; c = min(tau, tf); M[:3, :3] = rot((1, .5, .1), 9 * c) @ Rk_t; M[:3, 3] = pt + vtoss * c + V(0, 0, -4.9 * c * c)
            T['can'][i, m] = M
            if m == 1: T['root'][i], T['yaw'][i] = R0, yaw; cl = closeness(np.linalg.norm(face - P)); f = face if 15.8 < t < 18.4 else chest * (1 - cl) + face * cl; T['foc'][i] = np.linalg.norm(f - P); T['ev'][i] = np.interp(t, [k[0] for k in EVK], [k[1] for k in EVK]); T['sun'][i] = sun_dir(t); T['lens'][i] = 35 - 17.5 * float(ss(.9, 2.7, t)) + 21 * float(bump(t, 16.28, 16.58, 17.02, 17.22)) + 15 * float(bump(t, 17.55, 17.78, 18.05, 18.28)) + 7.5 * float(bump(t, 20.15, 20.45, 20.72, 21.0)) + 7. * cl * float(bump(t, 2.8, 3.3, 14., 14.4) + bump(t, 21.8, 22.3, 25., 25.6)) * (1 - float(bump(t, 5.6, 5.85, 7.7, 8.0))); v = (root(t + .02)[0] - root(t - .02)[0]) / .04; T['speed'][i] = np.linalg.norm(v)
        dist += T['speed'][i] / FPS
        for k in 'RL':                                                          # wheels turn with the ground they cover
            for q in range(4): n_ = f'wh{q}{k}'; a = -dist / .038; A = np.eye(4); A[:3, :3] = Rx(a % (2 * math.pi)); o = J[n_]; A[:3, 3] = o - A[:3, :3] @ o; out[n_][i] = out['foot' + k][i] @ A
    if hair: chains(out, J, T, n)
    T.update(cam=cam, crot=cr, bones=out); return T
def chains(out, J, T, n, NH=7, sub=8):
    """Hair as three chains of point masses hung from the skull: gravity, air drag against her own speed, the back and shoulders in the way."""
    dt = 1 / FPS / sub; X = np.zeros((3, NH, 3)); Vv = np.zeros_like(X); rest = np.array([[J[f'h{c}{k}'] for k in range(NH)] for c in range(3)]); L = np.linalg.norm(np.diff(rest, axis=1), axis=2); H = out['head'][:, 1]; C = out['chest'][:, 1]; at = lambda M, p: np.einsum('ij,...j->...i', M[:3, :3], p) + M[:3, 3]
    X[:] = at(H[0], rest); g = np.random.default_rng(2); ph = g.uniform(0, 6.28, (3, 3)); tr = np.empty((n, 3, NH, 3))
    for w in range(40 * sub + n * sub):
        i = max(0, (w - 40 * sub) / sub); a, f = int(i), i - int(i); b = min(a + 1, n - 1); M = H[a] * (1 - f) + H[b] * f; Q = C[a] * (1 - f) + C[b] * f; t = i / FPS; tur = 1.6 * np.sin(np.array([7.1, 9.3, 5.7]) * t + ph)
        rt = at(M, rest); wind = (T['root'][b] - T['root'][a]) * FPS if w > 40 * sub else (T['root'][1] - T['root'][0]) * FPS; air = -wind * .72; sp = np.linalg.norm(wind)
        if w <= 40 * sub: vel_frame = wind
        Vv += dt * V(0, 0, -9.8); rel = air[None, None] + tur[:, None] * min(sp, 9) * .10 - (Vv - wind[None, None] * 1.); Vv += dt * 3.4 * np.linspace(.6, 1.15, NH)[None, :, None] * (air[None, None] * 1. + tur[:, None] * min(sp, 9) * .09 - (Vv - wind) * .9) ; Y = X + dt * Vv
        Y[:, 0] = rt[:, 0]
        for _ in range(3):
            for k in range(1, NH): d = Y[:, k] - Y[:, k - 1]; l = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; d = d / l; pr = d if k == 1 else unit(Y[:, k - 1] - Y[:, k - 2]); d = unit(d + pr * .35); d[:, 2] = np.minimum(d[:, 2], .12 - .05 * k); d = unit(d); Y[:, k] = Y[:, k - 1] + d * L[:, k - 1:k]          # hair bends gently and never stands on end
            s0 = rt[:, 1] - rt[:, 0]; e = Y[:, 1] - Y[:, 0]; Y[:, 1] = Y[:, 0] + unit(unit(e) * .55 + unit(s0) * .45) * L[:, :1]                       # strands leave the skull downwards
            Ri = Q[:3, :3]; q = np.einsum('ij,ckj->cki', Ri.T, Y - Q[:3, 3]); z = q[..., 2]; lim = np.where((z < 1.49) & (z > .95) & (np.abs(q[..., 0]) < .20), -.120 - .02 * (z < 1.40), 9); q[..., 1] = np.minimum(q[..., 1], np.where(lim < 9, lim, q[..., 1])); hh = q - V(0, -.01, 1.644); Y = np.einsum('ij,ckj->cki', Ri, q) + Q[:3, 3]; hc = M[:3, :3] @ V(0, -.005, 1.674) + M[:3, 3]; dd = Y - hc; l = np.linalg.norm(dd, axis=2, keepdims=True); Y = np.where((l < .118) & (np.arange(NH)[None, :, None] > 0), hc + dd / l * .118, Y)
        Vv = (Y - X) / dt * .996; m = np.linalg.norm(Vv, axis=2, keepdims=True); Vv = Vv / m.clip(1e-9) * np.minimum(m, 24); X = Y
        if w >= 40 * sub and (w - 40 * sub) % sub == 0: tr[a] = X
    for c in range(3):
        for k in range(NH):
            nm = f'h{c}{k}'
            for i in range(n):
                p = tr[i, c, k]; q = tr[i, c, min(k + 1, NH - 1)] - tr[i, c, max(k - (k == NH - 1), 0)]; o = rest[c, min(k + 1, NH - 1)] - rest[c, max(k - (k == NH - 1), 0)]; side = H[i][:3, :3] @ V(1, 0, 0); out[nm][i, :] = T4(basis(q, side) @ basis(o, V(1, 0, 0)).T, p, rest[c, k])
