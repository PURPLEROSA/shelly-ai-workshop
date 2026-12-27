"""The performance: one jump, two seconds, 24 frames a second, and the rig that carries skin and coat through it.
Everything lives on a beat of half a second: take-off at .5, apex at 1.0, landing at 1.5. python motion.py writes build/jump.npz (poses only)."""
import os, sys; from pose import *; import numba as nb
from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d; from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); BB = os.path.join(os.path.dirname(HERE), 'build'); FPS, NJ, SUBS = 24, 48, 8; V0 = 4.0                 # shown speed: real life slowed to about four fifths
HM = (HR + HL) / 2; J1, J2, NK_ = np.array([.01, -.02, 1.18]), np.array([.025, .06, 1.42]), np.array([.035, .135, 1.70]); SKB = fromH((0, -.055, -.045)); LT, LS_ = np.linalg.norm(KR - HR), np.linalg.norm(AR - KR); LU, LF = np.linalg.norm(ER - SR), np.linalg.norm(WR - ER)
BONES = ['pelvis', 'spine', 'chest', 'neck', 'head', 'uarmR', 'farmR', 'pawR', 'uarmL', 'farmL', 'pawL', 'thighR', 'shinR', 'footR', 'thighL', 'shinL', 'footL']; BI = {n: i for i, n in enumerate(BONES)}
def T4(p, R=None): M = np.eye(4); M[:3, 3] = p; M[:3, :3] = np.eye(3) if R is None else R; return M
def at(J, R): return T4(J) @ T4((0, 0, 0), R) @ T4(-np.asarray(J, float))
def ap(M, p): return M[:3, :3] @ p + M[:3, 3]
def eul(p, r, y): return Rz(np.radians(y)) @ Rx(np.radians(p)) @ Ry(np.radians(r))                       # pitch (nose up +), roll, yaw in degrees
def ik(a, c, l1, l2, pole):
    d = c - a; L = np.linalg.norm(d); L_ = min(L, (l1 + l2) * .995); u = d / L; c = a + u * L_; x = (l1 ** 2 - l2 ** 2 + L_ ** 2) / (2 * L_); h = np.sqrt(max(l1 ** 2 - x ** 2, 0)); p = pole - (pole @ u) * u; p = p / np.linalg.norm(p); return a + u * x + p * h, c
def frame(a, b, h): y = unit(b - a); x = unit(h - (h @ y) * y); return T4(a, np.stack([x, y, np.cross(x, y)], 1))
def hinge(a, k, c): return unit(np.cross(k - a, c - k))
def limb2(a, k, c, h=None): h = hinge(a, k, c) if h is None else h; return frame(a, k, h), frame(k, c, h)
BIND = {}
for s, (a, k, c, sa, e, w) in {'R': (HR, KR, AR, SR, ER, WR), 'L': (HL, KL, AL, SL, EL, WL)}.items(): BIND['thigh' + s], BIND['shin' + s] = limb2(a, k, c); BIND['uarm' + s], BIND['farm' + s] = limb2(sa, e, w); BIND['paw' + s] = T4(w, BIND['farm' + s][:3, :3]); BIND['foot' + s] = T4(FOOT[s][0], FOOT[s][1])
# ------------------------------------------------------------------ keys. Times in seconds; feet and hands in the bear's own space, y forward
def K(t, *kv, sm=.030):
    """Keys to a smooth curve: monotone between keys, then rounded, so nothing overshoots and nothing snaps."""
    kt = np.array([k[0] for k in kv], float); v = np.array([np.atleast_1d(k[1]) for k in kv], float); g = np.arange(-1.2, 3.2, 1 / 480); y = PchipInterpolator(kt, v, extrapolate=False)(np.clip(g, kt[0], kt[-1])); y = gaussian_filter1d(y, sm * 480, axis=0) if sm else y; return np.stack([np.interp(t, g, y[:, j]) for j in range(y.shape[1])], -1)
GAIN, TAKE = .80, 1.19                                                                   # rise of the hips after the wheels leave the ground; hip height at that moment
ANK = np.array([0, -.012, .330]) * SK                                                    # from the wheels' contact line to the ankle
def perf(t):
    """All curves at times t. pos: middle of the hips on the track (y=0 at the apex, z=0 the ground)."""
    t = np.atleast_1d(np.asarray(t, float)); o = {'t': t}
    hz = K(t, (-1.2, 1.09), (-.3, 1.08), (0, 1.04), (.20, .91), (.33, .85), (.41, .93), (.5, TAKE), (.6, 1.33), (1.4, 1.33), (1.5, TAKE), (1.58, .98), (1.68, .85), (1.76, .84), (1.95, 1.0), (2.15, 1.07), (3.2, 1.08), sm=.012)[:, 0]
    o['air'] = air = (t > .5) & (t < 1.5); hz = np.where(air, TAKE + GAIN * (1 - ((t - 1) / .5) ** 2), hz); trk = V0 * (t - 1.)
    o['pos'] = np.stack([K(t, (-1.2, -.02), (0, -.03), (.35, .02), (1., .0), (1.7, .02), (3.2, .0))[:, 0], trk + K(t, (-1.2, 0), (0, .0), (.33, -.07), (.5, .03), (1, 0), (1.55, -.06), (1.7, -.03), (2, 0), (3.2, 0))[:, 0], hz], -1)
    o['pelvis'] = K(t, (-1.2, (-6, 2, 3)), (0, (-10, 3, 4)), (.33, (-26, 0, 0)), (.52, (4, 0, -4)), (.78, (6, -3, -16)), (1.05, (4, -4, -18)), (1.35, (-6, 0, -5)), (1.55, (-14, 0, 0)), (1.72, (-27, 0, 2)), (2.0, (-8, -2, 2)), (3.2, (-5, 0, 0)))          # pitch, roll, yaw
    o['spine'] = K(t, (-1.2, (-4, -1, 0)), (0, (-6, -2, -2)), (.35, (-17, 0, 0)), (.55, (6, 0, 4)), (.85, (13, 3, 15)), (1.1, (12, 4, 17)), (1.4, (-2, 0, 4)), (1.62, (-13, 0, 0)), (1.76, (-17, 1, -2)), (2.02, (-1, 1, 0)), (3.2, (-2, 0, 0)))
    o['head'] = K(t, (-1.2, (-2, 0, 0)), (0, (-3, 2, 2)), (.33, (3, 0, 0)), (.55, (14, -3, 2)), (.9, (11, -6, 6)), (1.15, (2, -5, 5)), (1.45, (-13, 0, 0)), (1.7, (-7, 2, -2)), (1.95, (6, 5, -5)), (3.2, (4, 3, -4)))                                   # in the world, not on the chest
    # ankles: across and ahead on the track, height below the hips (used only in the air; on the ground the wheels are on the ground)
    d0 = TAKE - ANK[2]
    o['fR'] = K(t, (-1.2, (.15, .09, -d0)), (.5, (.15, .09, -d0)), (.62, (.15, .17, -d0 + .02)), (.86, (.17, .60, -.33)), (1.10, (.17, .63, -.30)), (1.33, (.16, .33, -.62)), (1.47, (.16, .17, -d0)), (3.2, (.16, .17, -d0)), sm=.028)
    o['fL'] = K(t, (-1.2, (-.16, -.05, -d0)), (.5, (-.16, -.06, -d0)), (.62, (-.16, -.24, -d0 + .03)), (.86, (-.19, -.62, -.36)), (1.10, (-.19, -.65, -.33)), (1.33, (-.18, -.36, -.60)), (1.47, (-.17, -.10, -d0)), (3.2, (-.17, -.10, -d0)), sm=.028)
    o['aR'] = K(t, (-1.2, (0, 0, -3)), (.46, (0, 0, -3)), (.58, (-24, 0, -3)), (.86, (24, 2, -9)), (1.12, (24, 2, -9)), (1.36, (9, 0, -4)), (1.47, (0, 0, -3)), (3.2, (0, 0, -3)), sm=.018)                                                                  # the skate: toe up, roll, turn-out
    o['aL'] = K(t, (-1.2, (0, 0, 5)), (.46, (0, 0, 5)), (.58, (-26, 0, 6)), (.86, (-64, 0, 14)), (1.12, (-66, 0, 14)), (1.36, (-18, 0, 7)), (1.47, (0, 0, 5)), (3.2, (0, 0, 5)), sm=.018)
    for s, q in (('R', .02), ('L', -.02)):
        f = o['f' + s]; f[:, 1] += trk; f[:, 2] = np.where(air, np.maximum(hz + f[:, 2], ANK[2]), ANK[2]); o['a' + s] = o['a' + s] * np.array([1., 1, 1]) * np.stack([st(.49, .53, t) * st(1.51, 1.47, t)] * 2 + [np.ones_like(t)], -1)
    # wrists on the chest: out (away from the body), forward, up, from the shoulder
    o['hR'] = K(t, (-1.2, (.30, .20, -.34)), (0, (.34, .12, -.36)), (.33, (.32, -.33, -.30)), (.46, (.36, -.10, -.36)), (.60, (.40, .22, .18)), (.86, (.48, -.10, .33)), (1.12, (.50, -.12, .34)), (1.42, (.52, .10, .20)), (1.62, (.42, .32, -.06)), (1.78, (.36, .33, -.20)), (2.0, (.44, .12, -.02)), (3.2, (.40, .15, -.2)), sm=.035)
    o['hL'] = K(t, (-1.2, (.32, .16, -.34)), (0, (.36, .08, -.34)), (.33, (.32, -.33, -.28)), (.46, (.36, -.08, -.36)), (.60, (.30, .34, .16)), (.86, (.22, .42, .32)), (1.12, (.25, .41, .33)), (1.42, (.46, .22, .22)), (1.62, (.42, .32, -.02)), (1.78, (.40, .30, -.20)), (2.0, (.46, .08, .08)), (3.2, (.40, .15, -.2)), sm=.035)
    o['paw'] = K(t, (-1.2, 0), (.35, -15), (.6, 25), (1., 32), (1.4, 10), (1.7, -20), (2., 15), (3.2, 0))[:, 0]
    o['spin'] = (V0 * t + .25 * np.sin(3 * t)) / (.040 * SK); o['blink'] = 0 * t; o['ear'] = 0 * t; return o
def wink(t, c, w=.060): x = np.abs(t - c) / w; return st(2.0, .75, x)                     # shut in a tenth of a second, open a little slower
from scipy.spatial.transform import Rotation as RR
HB = Rz(np.radians(9)) @ Ry(np.radians(7)) @ Rx(np.radians(-29))
def pose(o, i):
    """Skinning matrices of frame i in the root's space. The root only travels: root = hips - HM."""
    S = {}; root = o['pos'][i] - HM; S['pelvis'] = at(HM, eul(*o['pelvis'][i])); h = eul(*(o['spine'][i] / 2)); S['spine'] = S['pelvis'] @ at(J1, h); S['chest'] = S['spine'] @ at(J2, h); C_ = S['chest'][:3, :3]
    rv = RR.from_matrix(C_.T @ eul(*o['head'][i]) @ HB.T).as_rotvec(); S['neck'] = S['chest'] @ at(NK_, RR.from_rotvec(rv * .45).as_matrix()); S['head'] = S['neck'] @ at(SKB, RR.from_rotvec(rv * .55).as_matrix())
    for s, H_, W_, sg in (('R', HR, SR, 1), ('L', HL, SL, -1)):
        Rf = eul(*o['a' + s][i]); a, c = ap(S['pelvis'], H_), o['f' + s][i] - root; k, c = ik(a, c, LT, LS_, np.array([sg * .40, 1., .10])); B = limb2(a, k, c); S['thigh' + s] = B[0] @ np.linalg.inv(BIND['thigh' + s]); S['shin' + s] = B[1] @ np.linalg.inv(BIND['shin' + s]); S['foot' + s] = T4(c - Rf @ ANK, Rf) @ np.linalg.inv(BIND['foot' + s])
        h = o['h' + s][i]; sh = ap(S['chest'], W_ + np.array([sg * .01, 0, .05 * st(-.1, .3, h[2])])); w = sh + C_ @ np.array([sg * h[0], h[1], h[2]]); e, w = ik(sh, w, LU, LF, C_ @ np.array([sg * .55, -.55, -.75])); B = limb2(sh, e, w); S['uarm' + s] = B[0] @ np.linalg.inv(BIND['uarm' + s]); S['farm' + s] = B[1] @ np.linalg.inv(BIND['farm' + s]); S['paw' + s] = T4(w, B[1][:3, :3] @ Rx(np.radians(o['paw'][i]))) @ np.linalg.inv(BIND['paw' + s])
    return np.stack([S[n] for n in BONES])
# ------------------------------------------------------------------ skin
def weights(P):
    """How much each bone owns a point: nearness to the primitives the body was built from, softened, with the trunk shared out by height."""
    P = np.asarray(P, F); c = lambda a, b, r: cone(P, a, b, r[0], r[1]); D = np.full((len(P), len(BONES)), 9., F); A, B, G = (.215, .160), (.160, .104), (.150, .118)
    tr = np.minimum(np.minimum(ell(P, (.0, -.055, 1.090), (.330, .315, .290)), ell(P, (.01, .045, 1.275), (.345, .325, .295))), ell(P, (.03, .110, 1.56), (.290, .250, .255)))
    for s, H_, Kn, An, Sh, El, Wr in (('R', HR, KR, AR, SR, ER, WR), ('L', HL, KL, AL, SL, EL, WL)):
        u = unit(Wr - El); D[:, BI['thigh' + s]] = c(H_ + .30 * (Kn - H_), Kn, (.190, .160)); D[:, BI['shin' + s]] = c(Kn, An, B); D[:, BI['foot' + s]] = c(An + .10 * (An - Kn), An + .5 * (An - Kn), (.104, .104)) + .01
        D[:, BI['uarm' + s]] = c(Sh + .25 * (El - Sh), El, (.142, .118)); D[:, BI['farm' + s]] = c(El, Wr, (.118, .084)); D[:, BI['paw' + s]] = c(Wr + u * .05, Wr + u * .16, (.088, .080))
    lo, hi = st(1.30, 1.02, P[:, 2]), st(1.28, 1.58, P[:, 2]); nk = np.minimum(c((.035, .135, 1.73), (.052, .300, 1.96), (.190, .118)), 9.); hd = np.minimum(ell(toH(P), (0, -.02, .0), (.112, .140, .105)) * HS, cone(toH(P), (0, .05, .0), (0, .26, -.03), .085, .050) * HS)
    tau = np.full(len(P), .030, F); L = np.zeros_like(D); E = np.exp(-(np.clip(D, -.4, .6)) / .028); T = np.exp(-tr / .034); E[:, BI['pelvis']] = T * lo; E[:, BI['chest']] = T * hi; E[:, BI['spine']] = T * np.clip(1 - lo - hi, 0, 1); E[:, BI['neck']] = np.exp(-nk / .030); E[:, BI['head']] = np.exp(-hd / .020)
    y = toH(P)[:, 1]; q = (P - NK_) @ unit(np.array([.017, .175, .275])); hn = st(.21, .34, q) ; E[:, BI['head']] *= hn + 1e-6; far = st(1.75, 1.45, P[:, 2])[:, None]; E[:, [BI['neck'], BI['head']]] *= 1 - far + 1e-9
    left = st(.05, -.05, P[:, 0]); 
    for n in BONES:                                                                       # limbs never pull on the other side
        if n[-1] in 'RL' and n not in ('pelvis',): E[:, BI[n]] *= (1 - left) if n[-1] == 'R' else left
    up = st(1.30, 1.42, P[:, 2])
    for n in ('uarm', 'farm', 'paw'): E[:, [BI[n + 'R'], BI[n + 'L']]] *= up[:, None]
    for n in ('thigh', 'shin', 'foot'): E[:, [BI[n + 'R'], BI[n + 'L']]] *= st(1.25, 1.05, P[:, 2])[:, None]
    rigid = st(.262, .300, q) * (np.linalg.norm(P - HC, axis=1) < .50); E = E / E.sum(1, keepdims=True); E *= (1 - rigid)[:, None]; E[:, BI['head']] += rigid; return (E / E.sum(1, keepdims=True)).astype(F)
def top4(w): i = np.argsort(-w, 1)[:, :4]; v = np.take_along_axis(w, i, 1); return i.astype(np.int32), (v / v.sum(1, keepdims=True)).astype(F)
def dq(S):
    """Dual quaternions of rigid matrices: joints bend without collapsing."""
    q = RR.from_matrix(S[:, :3, :3]).as_quat()[:, [3, 0, 1, 2]]; t = S[:, :3, 3]; w, x, y, z = q.T; a, b, c = t.T; d = .5 * np.stack([-a * x - b * y - c * z, a * w + b * z - c * y, -a * z + b * w + c * x, a * y - b * x + c * w], 1); return np.concatenate([q, d], 1).astype(F)
@nb.njit(parallel=True, fastmath=True, cache=True)
def blend(Q, idx, wt):
    """Per point: a rigid 3x4 matrix from its four bones."""
    n = len(idx); O = np.empty((n, 3, 4), np.float32)
    for i in nb.prange(n):
        b = np.zeros(8, np.float32); r = Q[idx[i, 0]]
        for k in range(4):
            q = Q[idx[i, k]]; s = wt[i, k] * (1. if q[0] * r[0] + q[1] * r[1] + q[2] * r[2] + q[3] * r[3] >= 0 else -1.)
            for j in range(8): b[j] += s * q[j]
        m = 1. / np.sqrt(b[0] ** 2 + b[1] ** 2 + b[2] ** 2 + b[3] ** 2); w, x, y, z, dw, dx, dy, dz = b[0] * m, b[1] * m, b[2] * m, b[3] * m, b[4] * m, b[5] * m, b[6] * m, b[7] * m
        O[i, 0, 0] = 1 - 2 * (y * y + z * z); O[i, 0, 1] = 2 * (x * y - w * z); O[i, 0, 2] = 2 * (x * z + w * y); O[i, 1, 0] = 2 * (x * y + w * z); O[i, 1, 1] = 1 - 2 * (x * x + z * z); O[i, 1, 2] = 2 * (y * z - w * x); O[i, 2, 0] = 2 * (x * z - w * y); O[i, 2, 1] = 2 * (y * z + w * x); O[i, 2, 2] = 1 - 2 * (x * x + y * y)
        O[i, 0, 3] = 2 * (-dw * x + dx * w - dy * z + dz * y); O[i, 1, 3] = 2 * (-dw * y + dx * z + dy * w - dz * x); O[i, 2, 3] = 2 * (-dw * z - dx * y + dy * x + dz * w)
    return O
def move(M, P): return np.einsum('nij,nj->ni', M[:, :, :3], P) + M[:, :, 3]
@nb.njit(parallel=True, fastmath=True, cache=True)
def hairs(C, M, N, L, fl, lg):
    """Carry every strand rigidly with its root, add the flesh's wobble, then let it trail, lift and swing by lg towards the tip. Lengths are kept."""
    n, k, _ = C.shape; O = np.empty((n, k, 3), np.float32)
    for i in nb.prange(n):
        nx = M[i, 0, 0] * N[i, 0] + M[i, 0, 1] * N[i, 1] + M[i, 0, 2] * N[i, 2]; ny = M[i, 1, 0] * N[i, 0] + M[i, 1, 1] * N[i, 1] + M[i, 1, 2] * N[i, 2]; nz = M[i, 2, 0] * N[i, 0] + M[i, 2, 1] * N[i, 1] + M[i, 2, 2] * N[i, 2]
        s = min(L[i] / .060, 1.4) ** 1.4; ex, ey, ez = lg[i, 0] * s, lg[i, 1] * s, lg[i, 2] * s; d = ex * nx + ey * ny + ez * nz
        if d < 0: ex -= .85 * d * nx; ey -= .85 * d * ny; ez -= .85 * d * nz
        m = np.sqrt(ex * ex + ey * ey + ez * ez) + 1e-9; q = .62 * L[i] * np.tanh(m / (.62 * L[i])) / m; ex *= q; ey *= q; ez *= q; px = py = pz = 0.; ox = oy = oz = 0.
        for j in range(k):
            a, b, c = C[i, j, 0], C[i, j, 1], C[i, j, 2]; u = (j / (k - 1)) ** 1.6; x = M[i, 0, 0] * a + M[i, 0, 1] * b + M[i, 0, 2] * c + M[i, 0, 3] + fl[i, 0]; y = M[i, 1, 0] * a + M[i, 1, 1] * b + M[i, 1, 2] * c + M[i, 1, 3] + fl[i, 1]; z = M[i, 2, 0] * a + M[i, 2, 1] * b + M[i, 2, 2] * c + M[i, 2, 3] + fl[i, 2]
            if j == 0: O[i, 0, 0] = x; O[i, 0, 1] = y; O[i, 0, 2] = z
            else:
                l = np.sqrt((x - ox) ** 2 + (y - oy) ** 2 + (z - oz) ** 2); gx, gy, gz = x + ex * u - O[i, j - 1, 0], y + ey * u - O[i, j - 1, 1], z + ez * u - O[i, j - 1, 2]; g = l / (np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-9); O[i, j, 0] = O[i, j - 1, 0] + gx * g; O[i, j, 1] = O[i, j - 1, 1] + gy * g; O[i, j, 2] = O[i, j - 1, 2] + gz * g
            ox, oy, oz = x, y, z
    return O
def fatmask(P):
    """Where the flesh is loose: belly, rump, thighs, chest; nothing on the head, hands and shins."""
    e = lambda c, r: np.exp(-np.maximum((((P - np.array(c)) / np.array(r)) ** 2).sum(1), 0)); return np.clip(1.0 * e((.01, .16, 1.17), (.26, .22, .20)) + .8 * e((0, -.33, 1.05), (.25, .16, .18)) + .5 * e((.21, .10, .92), (.14, .16, .16)) + .5 * e((-.25, -.02, .92), (.14, .16, .16)) + .45 * e((.03, .26, 1.47), (.22, .14, .13)) + .3 * e((.40, .10, 1.60), (.12, .10, .10)) + .3 * e((-.35, .14, 1.66), (.12, .10, .10)), 0, 1).astype(F)
def face_idle(t):
    """Two seconds before the jump: it looks past you, then slowly at you, and blinks once, dry. It starts in three-quarter view, the bear's best side."""
    t = np.atleast_1d(np.asarray(t, float)); o = perf(np.full(len(t), -1.0)); o['t'] = t; n = np.ones(len(t)); o['pos'] = np.stack([.012 * np.sin(1.6 * t), .02 * np.sin(1.1 * t + 1), HM[2] + .07 + .008 * np.sin(2 * np.pi * .42 * t)], -1)
    o['pelvis'] = np.stack([-2 + 1. * np.sin(1.3 * t), 1.5 * np.sin(.9 * t), 4 + 0 * t], -1); o['spine'] = np.stack([1.5 + 1.8 * np.sin(2 * np.pi * .42 * t - .6), 1.2 * np.sin(.9 * t + .5), 2 * n], -1); o['head'] = K(t, (-1.2, (0, 2, 2)), (.20, (0, 2, 3)), (.62, (-3, 5, 31)), (.80, (-3, 6, 34)), (1.30, (-3, 6, 34)), (1.62, (-6, 12, 35)), (3.2, (-6, 13, 35)), sm=.05); 
    for s, x, y in (('R', .15, .06), ('L', -.17, -.05)): o['f' + s] = np.stack([x * n, y * n, ANK[2] * n], -1); o['a' + s] = np.tile([0., 0, -4 if s == 'R' else 8], (len(t), 1)); o['h' + s] = np.tile([.33, .16, -.33], (len(t), 1)) + .008 * np.stack([np.sin(1.2 * t), np.cos(1.4 * t), np.sin(1.7 * t)], -1)
    o['spin'] = 0 * t; o['air'] = t > 99; o['blink'] = np.maximum(wink(t, 1.12, .075), .03 + .10 * st(1.3, 1.6, t)); o['ear'] = wink(t, 1.52, .045) + .6 * wink(t, 1.68, .045); return o
class Flesh:
    """Bones fold skin where flesh would only give. Round the neck and the shoulders the skin is relaxed as one sheet, head and body together, and its own relief is laid back on it (a delta mush); the coat follows."""
    def __init__(s, V, N, nb_, root, vi, vw, cell=.011, rounds=int(os.environ.get('RELAX', 90))):
        NU = unit(np.array([.017, .175, .275])); s.q = lambda P: (P - NK_) @ NU; near = np.linalg.norm(V - HC, axis=1) < .42; out = np.ones(len(V), bool); d, j = cKDTree(V[nb_:]).query(V[:nb_], workers=-1); e = V[nb_:][j] - V[:nb_]; e = e - (e * N[:nb_]).sum(1, keepdims=True) * N[:nb_]; out[:nb_] = ~(near[:nb_] & (s.q(V[:nb_]) > .200) & (np.linalg.norm(e, axis=1) < .004)); k = np.nonzero(out & (V[:, 2] > 1.15))[0]                 # the end of the body's neck, inside the head, is not skin
        k = s.spaced(V, k, cell); d, j = cKDTree(V[k]).query(V[k], k=14, workers=-1); k = k[((d < 2.4 * cell) & ((N[k][j] * N[k][:, None]).sum(2) > .2)).sum(1) >= 9]; s.r = V[k].astype(np.float64); s.vi, s.vw = vi[k], vw[k]; d, j = cKDTree(s.r).query(s.r, k=14, workers=-1); w = np.exp(-(d / (1.3 * cell)) ** 2) * (d < 3.2 * cell) * ((N[k][j] * N[k][:, None]).sum(2) > .2); from scipy.sparse import csr_matrix
        s.W = csr_matrix(((w / w.sum(1, keepdims=True)).ravel(), j.ravel(), np.arange(0, j.size + 1, 14)), (len(k), len(k))); s.n = rounds; s.d = s.r - s.relax(s.r); T = cKDTree(s.r); s.at = [s.near(T, P) for P in (V, root)]; print('relaxed skin', len(k), 'points', flush=True)
    def spaced(s, V, k, c):
        """An even scatter of skin points, none closer to another than .8 c."""
        g = np.random.default_rng(6); k = k[np.unique(np.floor(V[k] / (c * .5)).astype(int), axis=0, return_index=True)[1]]; k = k[g.permutation(len(k))]; nb = cKDTree(V[k]).query_ball_point(V[k], c * .8, workers=-1); ok = np.ones(len(k), bool)
        for i, q in enumerate(nb):
            if ok[i]: ok[q] = False; ok[i] = True
        return k[ok]
    def relax(s, x, n=None):
        for _ in range(n or s.n): x = s.W @ x
        return x
    def mask(s, P): return (st(.46, .31, -(-cone(P.astype(F), (.03, .11, 1.52), SKB, 0., 0.))) * st(.375, .285, s.q(P))).astype(F)
    def near(s, T, P): m = s.mask(P); k = np.nonzero(m > .002)[0]; d, j = T.query(P[k], k=5, workers=-1); w = 1 / (d + .003) ** 2; return k, j, (w / w.sum(1, keepdims=True)).astype(F), m[k]
    def pose(s, Q):
        """Rigid motions of the relaxed sheet, one for each of its points."""
        M = blend(Q, s.vi, s.vw).astype(np.float64); R = M[:, :, :3]; p = np.einsum('nij,nj->ni', R, s.r) + M[:, :, 3]; u, _, v = np.linalg.svd(s.relax(R.reshape(-1, 9)).reshape(-1, 3, 3)); R = u @ v; p = s.relax(p) + np.einsum('nij,nj->ni', R, s.d); return s.relax(np.concatenate([R, (p - np.einsum('nij,nj->ni', R, s.r))[:, :, None]], 2).reshape(-1, 12), 5).reshape(-1, 3, 4).astype(F)
    def mix(s, M, T, which): k, j, w, m = s.at[which]; M = M.copy(); M[k] += (np.einsum('nk,nkij->nij', w, T[j]) - M[k]) * m[:, None, None]; return M
class Bear:
    """The groomed bear in any frame of a performance."""
    def __init__(s, npz=None, perf_=perf, frames=NJ, pre=1.0, keep=1.):
        s.b = b = dict(np.load(npz or BB + '/bear.npz')); s.perf = perf_
        if keep < 1: q = np.random.default_rng(1).random(len(b['fur'])) < keep; b['fur'], b['fur_r'], b['fur_h'] = b['fur'][q], b['fur_r'][q] / np.sqrt(keep) ** .9, b['fur_h'][q]
        V = np.concatenate([b['body_v'], b['head_v']]); N = np.concatenate([b['body_n'], b['head_n']]); s.nb_ = len(b['body_v']); s.V = V; W = weights(V); s.vi, s.vw = top4(W); s.vf = fatmask(V); root = b['fur'][:, 0]; j = cKDTree(V).query(root, workers=-1)[1]; s.hi, s.hw = s.vi[j], s.vw[j]; s.flesh = Flesh(V, N, s.nb_, root, s.vi, s.vw); s.hn = N[j].astype(F); s.hf = s.vf[j]; s.C = np.ascontiguousarray(b['fur'].astype(F)); s.L = np.linalg.norm(np.diff(s.C, axis=1), axis=2).sum(1).astype(F)
        # eyelids: skin above and below each eye slides over the ball; ears: turn about their roots
        h = toH(b['head_v']); Rh = HB; s.lid = []; hr = toH(root); near = np.nonzero(b['fur_h'] > 0)[0]
        for sg, e in ((-1, 0), (1, 1)):
            Ey = Rz(sg * -.55) @ Ry(sg * .22); c = toH(b['eyes'][e]); f = lambda q: (lambda l: (st(.036, .021, np.abs(l[:, 0])) * np.where(l[:, 2] > 0, st(.062, .013, l[:, 2]), st(.030, .012, -l[:, 2])) * st(.050, .034, np.abs(l[:, 1])), l))((q - EYE * (sg, 1, 1)) @ Ey); w, l = f(h); k = np.nonzero(w > 1e-3)[0]; wr, lr = f(hr[near]); kr = np.nonzero(wr > 1e-3)[0]; s.lid.append((k, w[k], l[k], near[kr], wr[kr], lr[kr], Ey, EYE * (sg, 1, 1), c))
        s.earv = []
        for sg in (-1, 1): ew = lambda q: st(.060, .040, np.linalg.norm(q - np.array([sg * .094, -.058, .088]), axis=1)) * st(.055, .075, q[:, 2]); w = ew(h); k = np.nonzero(w > 1e-3)[0]; wr = ew(hr[near]); kr = np.nonzero(wr > 1e-3)[0]; s.earv.append((k, w[k], near[kr], wr[kr], np.array([sg * .094, -.058, .066])))
        bad = np.zeros(len(s.C), bool)
        for bl in (.03, .08, .13):                                                                # a lid at rest moves a little, and must not carry a strand onto the ball
            C_ = s.express(bl, 0.)[1]
            for (k, w, l, kr, wr, lr, Ey, E0, c), sg in zip(s.lid, (-1, 1)):
                near_ = np.nonzero(np.linalg.norm(hr - c, axis=1) < .075)[0]; q = toH(C_[near_].reshape(-1, 3)) - c.astype(F); e_ = q @ Ey.astype(F); hit = ((e_[:, 0] / .0125) ** 2 + (e_[:, 2] / .0100) ** 2 < 1) & (e_[:, 1] > 0) & (e_[:, 1] < .06) | ((q[:, 0] / .0125) ** 2 + (q[:, 2] / .0100) ** 2 < 1) & (q[:, 1] > .004) & (q[:, 1] < .08); bad[near_] |= hit.reshape(len(near_), -1).any(1)
        s.C[bad] = s.C[bad][:, :1] - .012 * s.hn[bad][:, None]; s.lid = [(k, w, l, kr[~bad[kr]], wr[~bad[kr]], lr[~bad[kr]], *r) for k, w, l, kr, wr, lr, *r in s.lid]; print('strands kept off the eyes', int(bad.sum()), flush=True)
        cl = b['claws'].reshape(-1, 3); s.cl = cl; ci = np.where(cl[:, 0] > 0, BI['pawR'], BI['pawL']).astype(np.int32); s.ci = np.stack([ci] * 4, 1); s.cw = np.tile(F([1, 0, 0, 0]), (len(cl), 1))
        s.S_, s.root, s.o = s.bones(np.arange(frames) / FPS)
        # springs on a few thousand skin points: the coat (slow, loose) and the fat (quicker, damped)
        g = np.random.default_rng(2); s.k = k = g.choice(len(V), 5000, replace=False); dt = 1 / (FPS * SUBS); n0 = int(pre * FPS * SUBS); tt = (np.arange(-n0, (frames + 1) * SUBS + 1)) * dt; Sb, R_, _ = s.bones(tt); Pk = np.stack([move(blend(dq(Sb[i]), s.vi[k], s.vw[k]), V[k]) + R_[i] for i in range(len(tt))]).astype(np.float64); acc = np.zeros_like(Pk); acc[1:-1] = (Pk[2:] - 2 * Pk[1:-1] + Pk[:-2]) / dt ** 2; acc = gaussian_filter1d(acc, 1.5, axis=0); acc = acc * np.minimum(1, 45 / (np.linalg.norm(acc, axis=2, keepdims=True) + 1e-6)); out = {}
        vel = np.gradient(Pk, dt, axis=0); wind = -(vel - np.array([0, V0, 0])) * 6.                                                                                     # air pushes back on limbs that sweep
        for nm, f_, z, a_ in (('lag', 2.3, .30, acc - wind), ('fat', 3.1, .20, acc)):
            w = 2 * np.pi * f_; e = np.zeros_like(Pk[0]); v = np.zeros_like(e); E = []
            for i in range(len(tt)):
                v = v + (-w * w * e - 2 * z * w * v - a_[i]) * dt; e = e + v * dt
                if i >= n0 and (i - n0) % SUBS == 0 and (i - n0) // SUBS < frames: E.append(e.copy())
            out[nm] = np.stack(E).astype(F)
        s.lag, s.fat = out['lag'], out['fat']; tr = cKDTree(V[k]); s.vn = tr.query(V, k=4, workers=-1); s.hnn = [q[j] for q in s.vn]
    def bones(s, t): o = s.perf(t); return np.stack([pose(o, i) for i in range(len(o['t']))]), (o['pos'] - HM), o
    def spread(s, E, nn): d, i = nn; w = 1 / (d + .01) ** 2; w = (w / w.sum(1, keepdims=True)).astype(F); return (E[i] * w[..., None]).sum(1)
    def express(s, blink, ear):
        """Rest skin and coat with the lids down by blink and the left ear turned by ear. Untouched arrays when nothing moves."""
        if blink < .01 and ear < .01: return s.V, s.C
        V, C = s.V.copy(), s.C.copy(); hw = lambda q: (np.asarray(q) * HS @ HR_.T + HC).astype(F)
        def slide(l, w):
            up = l[:, 2] > -.0035; z = np.where(up, l[:, 2] - blink * w * .0150, l[:, 2] + blink * w * .0045); return np.stack([l[:, 0], l[:, 1], z], -1)
        for k, w, l, kr, wr, lr, Ey, E0, c in s.lid:
            if blink >= .01:
                def go(l, w, r): q = slide(l, w) @ Ey.T + E0; d = q - c; n = np.linalg.norm(d, axis=1, keepdims=True); front = d[:, 1:2] > -.004; return np.where(front & (n < r), c + d / n * r, q)
                V[s.nb_ + k] = hw(go(l, w, ER_ * 1.05)); C[kr] += (hw(go(lr, wr, ER_ * 1.06)) - s.C[kr, 0])[:, None]
        if ear >= .01:
            k, w, kr, wr, c = s.earv[1]; R = Rz(-.55 * ear) @ Rx(-.35 * ear); tw = lambda P, w: (lambda q: hw(q + ((q - c) @ R.T + c - q) * w[..., None]))(toH(P)); V[s.nb_ + k] = tw(V[s.nb_ + k], w); C[kr] = tw(C[kr].reshape(-1, 3), np.repeat(wr, C.shape[1])).reshape(len(kr), -1, 3)
        return V, np.ascontiguousarray(C.astype(F))
    def frame(s, i):
        """Everything that bends, in the root's space, for frame i."""
        V, C = s.express(float(s.o['blink'][i]), float(s.o['ear'][i])); Q = dq(s.S_[i]); fat = lambda nn, m: s.spread(s.fat[i], nn) * (np.clip(m, 0, 1) * .30)[:, None]; T = s.flesh.pose(Q); v = move(s.flesh.mix(blend(Q, s.vi, s.vw), T, 0), V) + fat(s.vn, s.vf); h = hairs(C, s.flesh.mix(blend(Q, s.hi, s.hw), T, 1), s.hn, s.L, fat(s.hnn, s.hf), s.spread(s.lag[i], s.hnn) * .55); return dict(body=v[:s.nb_], head=v[s.nb_:], fur=h, claws=move(blend(Q, s.ci, s.cw), s.cl))
    def rigid(s, i, n): M = s.S_[i][BI[n]].copy(); M[:3, 3] += s.root[i]; return M
if __name__ == '__main__':
    import time; t0 = time.time(); B = Bear(); print('ready %.1fs' % (time.time() - t0)); t0 = time.time(); [B.frame(i) for i in (0, 12)]; print('two frames %.1fs' % (time.time() - t0)); print('lag cm', np.abs(B.lag).max((0, 1)) * 100, 'fat cm', (np.abs(B.fat) * .3).max((0, 1)) * 100)
    for i in range(0, NJ, 4): print(i, 'hips', B.o['pos'][i].round(2), 'wheels R/L', *[(ap(B.rigid(i, 'foot' + s), np.append(FOOT[s][0][:2], FOOT[s][0][2]))).round(3) for s in 'RL'])
