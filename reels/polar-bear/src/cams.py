"""Twelve ways to film one jump. Track space: the bear skates along +y, takes off at y=-2, is highest over y=0 and lands at y=2; the low sun is on its right (+x).
Each camera is a function of time that gives place, aim, roll, lens (on 36 mm of picture width), focus distance and f-number."""
import numpy as np, motion as MO; from motion import K, ap, st, eul, HM, V0, BI; from pose import *
from scipy.ndimage import gaussian_filter1d
N_ = lambda t, s, f=1.: np.stack([np.sin(2.1 * f * t + s) + .6 * np.sin(4.7 * f * t + 2 * s) + .3 * np.sin(9.3 * f * t + 3 * s), np.sin(1.7 * f * t + 5 * s) + .6 * np.sin(5.3 * f * t + s) + .3 * np.sin(8.1 * f * t + 4 * s), np.sin(1.9 * f * t + 7 * s) + .6 * np.sin(4.1 * f * t + 6 * s) + .3 * np.sin(10.3 * f * t + s)], -1) / 1.9        # a hand that breathes
def V(*a): return np.stack(np.broadcast_arrays(*[np.asarray(x, float) for x in a]), -1)
def lookat(p, a, roll=0.):
    f = unit(a - p); r = unit(np.cross(f, np.array([0, 0, 1.]))); u = np.cross(r, f); c, s = np.cos(np.radians(roll))[..., None] if np.ndim(roll) else np.cos(np.radians(roll)), np.sin(np.radians(roll))[..., None] if np.ndim(roll) else np.sin(np.radians(roll)); r, u = r * c + u * s, u * c - r * s; return np.stack([r, u, -f], -1)
def sm(x, fps, s): return gaussian_filter1d(x, s * fps, axis=0, mode='nearest')
class Act:
    """Where the bear's parts are, sampled finely, so cameras can hold on to them."""
    def __init__(s, perf=MO.perf):
        s.g = g = np.arange(-.25, 2.3, 1 / 96); o = perf(g); S = np.stack([MO.pose(o, i) for i in range(len(g))]); R = o['pos'] - HM; P = lambda n, p: np.stack([ap(S[i, BI[n]], np.asarray(p, float)) + R[i] for i in range(len(g))]); s.hip, s.head, s.chest = o['pos'], P('head', fromH((0, .06, 0))), P('chest', (.03, .1, 1.5)); s.nose = P('head', fromH((0, .28, -.01))); s.R = R; s.S = S; s.foot = {k: np.stack([MO.T4(R[i]) @ S[i, BI['foot' + k]] @ MO.BIND['foot' + k] for i in range(len(g))]) for k in 'RL'}; s.hrot = S[:, BI['head'], :3, :3] @ HR_
    def at(s, x, t): x = getattr(s, x) if isinstance(x, str) else x; q = x.reshape(len(x), -1); return np.stack([np.interp(t, s.g, q[:, j]) for j in range(q.shape[1])], -1).reshape(len(t), *x.shape[1:])
    def soft(s, x, w): return sm(getattr(s, x) if isinstance(x, str) else x, 96, w)
COOL = dict(row=[(-.02, -.80, .0), (.03, .0, .05), (-.01, .80, -.04)], near=(-1.95, -2.55, .5))           # coolers to clear, and the one beside the lens
def cameras(t, A=None):
    A = A or Act(); t = np.asarray(t, float); y = V0 * (t - 1.); O = {}; hip = lambda w=.0: A.at(A.soft('hip', w) if w else 'hip', t); mid = lambda w: hip(w) + V(0 * t, 0 * t, 0 * t + .28)
    def put(k, name, p, a, lens, fst, roll=0., foc=None, R=None, card=1., ev=0., eye=1.): R = lookat(p, a, roll) if R is None else R; O[k] = dict(name=name, p=p, R=R, lens=np.broadcast_to(np.asarray(lens, float), t.shape).copy(), foc=np.broadcast_to(np.asarray(np.linalg.norm(a - p, axis=-1) if foc is None else foc, float), t.shape).copy(), fst=float(fst), card=card, ev=ev, eye=eye)
    # 1  tracking shot: runs ahead of the bear, sun at its back
    p = V(-2.35 + .25 * t, y + 3.15 - .2 * t, .46 + 0 * t) + N_(t, 1.) * .022; h = hip(.10); a = V(.02 + 0 * t, h[:, 1] + .1, 1.30 + .62 * (h[:, 2] - 1.0)); put(1, 'TRACKING SHOT', p, a + N_(t, 4.) * .02, 40, 4., -2.)
    # 2  low angle: a camera left on the ground; the bear goes over it
    p = V(-1.02 + 0 * t, .55 + 0 * t, .16 + 0 * t); h = hip(.05); a = V(.05 + 0 * t, h[:, 1], h[:, 2] + .20 + .22 * st(.4, .9, t) * st(1.6, 1.2, t)); put(2, 'LOW ANGLE', p, a, 25, 5.6, card=.7)
    # 3  top shot: straight down, sun to the top of the frame, so the shadow slides out from under the wheels and comes back
    p = V(-1.25 + 0 * t, .74 * y, 8.8 + 0 * t); R = np.tile(np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]]).T, (len(t), 1, 1)); r_ = np.radians(K(t, (0, -7), (2, 7), sm=.1)[:, 0]); R = np.stack([Rz(q) for q in r_]) @ R; put(3, 'TOP SHOT', p, p - V(0, 0, 10. + 0 * t), 66, 8., R=R, foc=7.2, card=.8)
    # 4  dutch angle: the horizon gives up
    q = K(t, (0, 0), (2, 1), sm=.2)[:, 0]; p = V(-3.0 + .25 * q, 2.7 + .5 * q, .60 + 0 * t) + N_(t, 2.) * .015; h = hip(.07); a = V(.0 + 0 * t, h[:, 1] * .93, h[:, 2] + .34); put(4, 'DUTCH ANGLE', p, a, 30, 4., 17 + 9 * q)
    # 5  rack focus: ice pop first, then the bear
    c = np.array([-1.93, -2.60, .42]); p = np.array([-2.10, -2.97, .505]) + V(.03 * t, .05 * t, 0 * t) + N_(t, 3.) * .004; h = hip(.16); w = st(.22, 1.0, t)[:, None]; a = V(-1.75 + 0 * t, -2.1 + 0 * t, .475 + 0 * t) * (1 - w) + w * (p + unit(V(-.35 + 0 * t, h[:, 1] * .9 + .2, .55 + .55 * h[:, 2]) - p) * .97); f0 = np.linalg.norm(c - p, axis=1); f1 = np.linalg.norm(A.at('hip', t) - p, axis=1); w = K(t, (0, 0), (.46, 0), (.70, 1), (2, 1), sm=.03)[:, 0]; put(5, 'RACK FOCUS', p, a, 33, 1.4, foc=1 / ((1 - w) / f0 + w / f1), card=.8)
    # 6  silhouette: long lens, straight into the sun
    s_ = unit(np.array([.98, -.158, 0])); p = V(*(-s_ * 11.5)) + V(0 * t, .52 * y, .80 + 0 * t); a = V(0 * t, .52 * y + .02, 1.92 + 0 * t); put(6, 'SILHOUETTE', p, a, 92, 8., card=0., ev=-1.15, eye=0.)
    # 7  crash zoom
    p = V(-2.7 + 0 * t, 9.0 + 0 * t, 1.55 + 0 * t) + N_(t, 6.) * .01; z = K(t, (0, 0), (.50, 0), (.72, 1.05), (.80, 1.), (1.42, 1.), (1.58, 0), (2, 0), sm=.014)[:, 0]; h, f = hip(.06), A.at(A.soft('head', .02), t); a = V(.0 + 0 * t, h[:, 1], 1.55 + .75 * (h[:, 2] - 1)) * (1 - z[:, None]) + z[:, None] * (f + V(0 * t, 0 * t, 0 * t - .04)); L = 62 * (500 / 62.) ** z; put(7, 'CRASH ZOOM', p, a + N_(t, 9., 1.6) * .008 * np.clip(z, 0, 1)[:, None], L, 5.6, foc=np.linalg.norm(A.at('nose', t) - p, axis=1) + .10, card=1.5)
    # 8  skate cam: rides ahead of the boot, on the sunny side; close to it in the air, a metre further on the ground so that the head leaning over the lens keeps its shape
    M = A.at(A.foot['R'], t); M[:, :3, :3] = np.stack([np.linalg.svd(m)[0] @ np.linalg.svd(m)[2] for m in M[:, :3, :3]]); sh = np.exp(-np.clip(t - 1.5, 0, 9) / .10) * (t > 1.5) + .3 * np.exp(-np.clip(t - .5, 0, 9) / .06) * (t > .5); buzz = N_(t, 2., 9.) * (.0012 + .012 * sh[:, None]); g = 1 - st(.20, .66, t) * st(1.74, 1.28, t); lp, la = np.array([.15, .62, .055]) * SK + V(0 * g, g, 0 * g), np.array([-.035, .0, .37]) * SK + V(0 * g, 0 * g, .72 * g)
    p = np.einsum('nij,nj->ni', M[:, :3, :3], lp) + M[:, :3, 3] + buzz + V(.40 * st(.08, .28, t) * st(.90, .68, t), 0 * t, .10 * st(.36, .50, t) * st(.90, .68, t)); p[:, 2] = .05 + np.logaddexp(0, (p[:, 2] - .05) / .012) * .012; a = np.einsum('nij,nj->ni', M[:, :3, :3], la) + M[:, :3, 3]; up = M[:, :3, 2]; f = unit(a - p); r = unit(np.cross(f, up)); put(8, 'SKATE CAM', p, a, 18, 7., R=np.stack([r, np.cross(r, f), -f], -1), foc=.75 + .75 * g, card=.5)
    # 9  dolly zoom: the bear keeps its size, the street behind it does not
    d = K(t, (0, 9.6), (.25, 9.3), (1.75, 2.75), (2, 2.55), sm=.12)[:, 0]; h = hip(.05); p = V(-.30 - .85 * st(.9, 1.7, t), h[:, 1] + d, .95 + .22 * (h[:, 2] - 1)); a = V(.0 + 0 * t, h[:, 1], h[:, 2] * .72 + .72); put(9, 'DOLLY ZOOM', p, a, 36 * d / 3.35, 8.)
    # 10  a full circle around the jump
    q = np.radians(-118 + 360 * K(t, (-.1, -.03), (.2, .05), (1.8, .95), (2.1, 1.03), sm=.10)[:, 0]); h = hip(.06); p = V(3.35 * np.sin(q), h[:, 1] + 3.35 * np.cos(q), 1.05 + .30 * (h[:, 2] - 1)); a = V(.0 + 0 * t, h[:, 1], h[:, 2] * .80 + .62); put(10, '360 ORBIT', p, a, 33, 5.6, 4 * np.sin(q))
    # 11  fpv drone: chases, dives under the wheels, turns to watch the landing
    p = K(t, (-.2, (1.7, -11.6, 3.7)), (.0, (1.2, -9.4, 3.0)), (.5, (.2, -4.9, 1.55)), (.8, (-.72, -2.2, .82)), (1.0, (-1.08, -.25, .74)), (1.2, (-1.2, 1.9, .86)), (1.5, (-1.0, 4.7, 1.2)), (2.0, (-.7, 7.4, 1.45)), (2.2, (-.7, 8.3, 1.5)), sm=.05); b = A.at(A.soft('hip', .03), t) + np.array([0, 0, .28]); roll = K(t, (0, -9), (.45, 10), (.85, -16), (1.0, -22), (1.2, -10), (1.5, 6), (2, -4), sm=.06)[:, 0]; put(11, 'FPV DRONE', p, b, 18, 8., roll, foc=np.clip(np.linalg.norm(b - p, axis=1), .8, 9), card=.5)
    # 12  through the bear's own eyes
    hR = A.at(A.hrot, t); e = np.einsum('nij,j->ni', hR, np.array([.0, -.055, .200]) * HS) + A.at('head', t) - np.einsum('nij,j->ni', hR, np.array([0, .06, 0]) * HS); g = K(t, (-.2, (.0, 3.3, .75)), (.35, (0, 2.7, .3)), (.62, (0, 2.6, .9)), (1.0, (.03, 1.9, -1.30)), (1.3, (.02, 1.9, -1.25)), (1.55, (0, 2.6, -.7)), (2.2, (0, 5., .3)), sm=.06); put(12, 'POV', e, e + unit(g), 16.5, 8., K(t, (0, 2), (.7, -4), (1.2, 4), (1.6, -5), (2.2, 2), sm=.08)[:, 0], foc=1.3, card=.4)
    return O
def face_camera(t):
    """Camera 0, the opening: a slow push towards a bear who has just noticed you."""
    A = Act(MO.face_idle); t = np.asarray(t, float); q = np.radians(38); d = 1.52 - .13 * t; h = sm(A.head, 96, .25); h = A.at(h, t); a = h * .35 + h.mean(0) * .65 + np.array([-.01, .02, -.082]); p = a + np.stack([-np.sin(q) * d, np.cos(q) * d, -.05 + 0 * t], -1) + N_(t, 3.) * .006; R = lookat(p, a + N_(t, 8.) * .004, -1.5); return {0: dict(name='', p=p, R=R, lens=np.full(len(t), 90.), foc=np.linalg.norm(A.at('nose', t) - p, axis=1) + .10, fst=9., card=1.25, ev=0., eye=1.6)}
