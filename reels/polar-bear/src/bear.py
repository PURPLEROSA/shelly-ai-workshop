"""python bear.py OUT.npz [hairs]    A polar bear on inline skates: flesh as distance formulas, then a groom of real strands. Faces +y, x is its right side."""
import sys, time; from sdf import *
OUT = sys.argv[1]; NH = int(sys.argv[2]) if len(sys.argv) > 2 else 700000; R = {}; T0 = time.time(); say = lambda *a: print(*a, '%.0fs' % (time.time() - T0), flush=True)
# ------------------------------------------------------------------ pose: a long glide on the right leg, arms out for balance
SK = 1.32                                                                              # skate scale, for a bear's foot
FOOT = {'R': (np.array([.13, .13, 0.]), Rz(np.radians(-3))), 'L': (np.array([-.50, -.40, .125]), Rz(np.radians(33)) @ Rx(np.radians(-17)) @ Ry(np.radians(9)))}
def top(s): o, M = FOOT[s]; return o + M @ np.array([0, -.012, .330]) * SK                # the mouth of the boot
AR, KR, HR = top('R'), np.array([.225, .330, .715]), np.array([.185, -.02, 1.015]); AL, KL, HL = top('L'), np.array([-.365, -.03, .735]), np.array([-.185, -.05, 1.025])
SR, ER, WR = np.array([.250, .16, 1.700]), np.array([.545, .09, 1.600]), np.array([.775, .28, 1.690]); SL, EL, WL = np.array([-.190, .16, 1.720]), np.array([-.495, .16, 1.690]), np.array([-.700, .35, 1.850])
HC = np.array([.055, .425, 2.040]); HR_ = Rz(np.radians(9)) @ Ry(np.radians(7)) @ Rx(np.radians(-29)); HS = 1.16                    # head: place, turn and tilt, size
def toH(P): return ((P - F(HC)) @ F(HR_)) / HS                                         # world -> head space (y out of the nose)
def fromH(p): return np.asarray(p) * HS @ HR_.T + HC
EYE = np.array([.0500, .1210, .0375]); ER_ = .0142; LY, LZ = [.085, .105, .150, .200, .245, .285], [-.030, -.046, -.0665, -.0680, -.062, -.060]
def lipline(y): return np.interp(y, LY, LZ).astype(F)
def head(P):
    """Long flat skull running straight into a high-bridged muzzle; mouth shut, corners turned up. Distances in head space."""
    d = ell(P, (0, -.018, .004), (.104, .130, .096)); d = su(d, cone(P * F((1.04, 1, 1)), (0, .050, .020), (0, .228, -.022), .076, .043), .04); d = su(d, ell(P, (0, .240, -.028), (.043, .042, .034)), .022)
    for s in (-1, 1):
        d = su(d, ell(P, (s * .064, .006, -.036), (.056, .088, .060)), .035); d = su(d, ell(P, (s * .023, .238, -.046), (.026, .036, .025)), .012); d = su(d, ell(P, (s * .034, .175, -.050), (.022, .055, .022)), .02)                        # cheek, upper lip
        d = su(d, ell(P, (s * .044, .104, .056), (.022, .028, .010)), .018)                                                                                                  # brow
    j = cone(P, (0, .02, -.074), (0, .208, -.083), .050, .0265); d = su(d, j, .006); z = P[..., 2] - lipline(P[..., 1]); d = sub(d, np.maximum(np.maximum(np.abs(z) - .0012, .092 - P[..., 1]), -d - .010), .006)
    for s in (-1, 1): q = P - F(EYE * (s, 1, 1)); d = sub(d, ell(q, (0, .004, 0), (.0148, .018, .0108), Rz(s * -.55) @ Ry(s * .22)), .004)
    return d
def ear(P, s):
    q = P - F((s * .094, -.058, .070)); q = q @ F(Ry(np.radians(s * 42)) @ Rx(np.radians(10))); return sub(ell(q, (0, 0, .008), (.032, .017, .033)), ell(q, (0, .018, .012), (.020, .014, .021)), .008)
def limb(P, a, b, c, r): return su(cone(P, a, b, r[0], r[1]), cone(P, b, c, r[1], r[2]), .05)
def paw(P, w, e, up):
    """Broad forepaw with four toes, held open."""
    a = unit(w - e); x = unit(np.cross(a, up)); z = np.cross(x, a); M = np.stack([x, a, z], 1); q = (P - F(w)) @ F(M) / 1.16; d = ell(q, (0, .055, 0), (.092, .090, .054))
    for i, u in enumerate((-.060, -.021, .021, .060)): d = su(d, cone(q, (u * .9, .085, -.004), (u * 1.22, .140 - abs(u) * .35, -.016), .034, .029), .016)
    return d * 1.16, M
UPR, UPL = np.array([.1, -.35, 1.]), np.array([-.1, -.25, 1.])
def torso(P):
    d = ell(P, (.0, -.055, 1.090), (.330, .315, .290)); d = su(d, ell(P, (.01, .045, 1.275), (.345, .325, .295)), .12); d = su(d, ell(P, (.03, .110, 1.56), (.290, .250, .255)), .14); d = su(d, cone(P, (.035, .135, 1.70), (.052, .310, 1.975), .205, .118), .12)
    d = su(d, limb(P, HR, KR, AR, (.215, .160, .104)), .11); d = su(d, limb(P, HL, KL, AL, (.215, .160, .104)), .11); d = su(d, ell(P, (0, -.37, 1.06), (.05, .06, .045)), .05)
    d = su(d, limb(P, SR, ER, WR, (.150, .118, .084)), .10); d = su(d, limb(P, SL, EL, WL, (.150, .118, .084)), .10); return d + .010 * noise(P, 4.3) + .004 * noise(P, 11., 2.)
def body(P):
    d = torso(P); d = su(d, paw(P, WR, ER, UPR)[0], .035); d = su(d, paw(P, WL, EL, UPL)[0], .035); return d
def headw(P): p = toH(P); d = head(p); d = su(d, su(ear(p, 1), ear(p, -1), .001), .010) * HS; return su(d, torso(P), .05)
v, f, n = surf(body, (-1.06, -.72, .30), (1.12, .80, 2.12), .0085); R.update(body_v=v, body_f=f, body_n=n); say('body', len(v))
hv, hf, hn = surf(headw, HC - (.25, .28, .34), HC + (.25, .42, .22), .0030); R.update(head_v=hv, head_f=hf, head_n=hn); say('head', len(hv))
# ------------------------------------------------------------------ bare parts of the face
def dist_head(P): return headw(P)
p = toH(hv)
z = p[:, 2] - lipline(p[:, 1]); mouthy = np.clip(st(.0050, .0030, np.abs(z) + .004 * st(.150, .105, p[:, 1])) * st(.100, .112, p[:, 1]), 0, 1); mouthy = np.maximum(mouthy, st(.0040, .0022, np.abs(p[:, 0])) * (p[:, 1] > .24) * (p[:, 2] < -.03) * (z > -.002))
rim = np.zeros(len(p))
for s in (-1, 1): q = (p - EYE * (s, 1, 1)) @ (Rz(s * -.55) @ Ry(s * .22)); rim = np.maximum(rim, st(1.32, 1.12, np.linalg.norm(q / (.0152, .02, .0120), axis=1)))
nose_c = np.array([0, .272, -.018]); nosey = st(.031, .0255, np.linalg.norm((p - nose_c) * (1, 1.0, 1.25), axis=1)) * st(-.050, -.042, p[:, 2])
from scipy.spatial import cKDTree
lip = mouthy; R['head_bare'] = F(np.clip(np.maximum.reduce([lip, rim, nosey]), 0, 1)); R['head_mouth'] = F(mouthy); say('masks', mouthy.mean().round(3), lip.mean().round(3))
def nose(P):
    """The leather: broad, notched below, two comma nostrils."""
    d = ell(P, nose_c + (0, .003, .002), (.0250, .0145, .0155)); d = su(d, ell(P, nose_c + (0, .004, -.018), (.010, .010, .016)), .008)
    for s in (-1, 1): d = su(d, ell(P, nose_c + (s * .0165, .000, -.003), (.0105, .0125, .0105)), .008); d = sub(d, ell(P, nose_c + (s * .0118, .0155, -.004), (.0052, .010, .0042), Ry(s * .5)), .004); d = sub(d, ell(P, nose_c + (s * .0210, .011, -.0065), (.007, .008, .0026), Ry(s * .5)), .004)
    return sub(d, np.maximum(np.abs(P[..., 0]) - .0008, P[..., 2] - nose_c[2] - .006), .0025) + .0005 * noise(P, 900.) * .6
a, b, c = surf(nose, nose_c - (.045, .035, .048), nose_c + (.045, .04, .035), .0011); R.update(nose_v=F(fromH(a)), nose_f=b, nose_n=F(c @ HR_.T))
eyes = []                                                                                # each eyeball sits so that a third of it shows
for s in (-1, 1):
    q = F((EYE * (s, 1, 1))[None]); o_ = q
    for _ in range(12): q = q - grad(head, q, .002) * head(q)[:, None]
    dr = unit(np.array([s * .42, .86, .22])); eyes.append(fromH(q[0] + dr * (.0118 - ER_)))
R['eyes'] = F(eyes); R['eye_r'] = F(ER_ * HS); R['head_R'] = F(HR_)
cl = []                                                                                   # claws: short dark hooks
for w, e, up in ((WR, ER, UPR), (WL, EL, UPL)):
    M = paw(np.zeros((1, 3), F), w, e, up)[1]
    for u in (-.060, -.021, .021, .060): b0 = np.array([u * 1.22, .140 - abs(u) * .35, -.010]) * 1.16; cl.append([(M @ (b0 + d)) + w for d in ((0, .016, .004), (0, .038, .004), (0, .052, -.004), (0, .061, -.015))])
R['claws'] = F(cl)
# ------------------------------------------------------------------ groom
g = np.random.default_rng(3); KN = 9
def scatter(v, f, w, n):
    A = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2 * w[f].mean(1); i = g.choice(len(f), n, p=A / A.sum()); a = g.random((n, 2)); s = a.sum(1) > 1; a[s] = 1 - a[s]; b = np.stack([1 - a.sum(1), a[:, 0], a[:, 1]], 1); return i, b
bones = [(HC, (HC + SR + SL) / 3, None)]
SEG = [((.0, -.055, 1.09), (.03, .11, 1.66), .32, (0, 0, -1)), ((.05, .31, 1.975), (.035, .135, 1.70), .18, None), (HR, KR, .17, None), (KR, AR, .11, None), (HL, KL, .17, None), (KL, AL, .11, None), (SR, ER, .14, None), (ER, WR, .10, None), (SL, EL, .14, None), (EL, WL, .10, None), (WR, WR + unit(WR - ER) * .16, .08, None), (WL, WL + unit(WL - EL) * .16, .08, None)]
def flow(P):
    """Which way the coat lies: along each limb towards the paw, down the trunk, down the neck."""
    W = 0; D = 0
    for a, b, r, d in SEG:
        a, b = np.asarray(a, float), np.asarray(b, float); u = unit(b - a) if d is None else np.asarray(d, float); dd = np.maximum(-(-cone(P.astype(F), a, b, r, r)), 0) + .015; w = 1 / dd ** 3; W = W + w; D = D + w[:, None] * u
    return D / W[:, None]
L_ = []
nh = int(NH * .34); nb = NH - nh
# body: long, heavy on the back of the arms, belly and thighs, short on the paws
NK = np.array([.035, .135, 1.70]); NU = unit(np.array([.017, .175, .275])); isneck = lambda q: st(.190, .215, (q - NK) @ NU) * st(.44, .40, np.linalg.norm(q - HC, axis=1)); covered = isneck(v)
foot = np.zeros(len(v))
for s, K_, A_ in (('R', KR, AR), ('L', KL, AL)): ax_ = unit(A_ - K_); t_ = (v - A_) @ ax_; foot = np.maximum(foot, st(.085, .110, t_) * (np.linalg.norm(v - A_, axis=1) < .2))
w = (1 - covered) * (1 - foot) + 1e-4
i, b = scatter(v, f, w, nb); P = (v[f[i]] * b[..., None]).sum(1); N = unit((n[f[i]] * b[..., None]).sum(1)); D = flow(P)
pawd = np.minimum(np.linalg.norm(P - (WR + unit(WR - ER) * .07), axis=1), np.linalg.norm(P - (WL + unit(WL - EL) * .07), axis=1)); arm = np.minimum(cone(P.astype(F), SR, WR, .1, .07), cone(P.astype(F), SL, WL, .1, .07)) < .03; under = np.clip(-N[:, 2], 0, 1)
Ln = .058 + .026 * st(1.6, 1.1, P[:, 2]); Ln = Ln + arm * under * .045; Ln = Ln * (.40 + .60 * st(.10, .20, pawd)); Ln = Ln * (1 - .18 * st(.75, .50, P[:, 2])); Ln *= 1 + .16 * np.clip(noise(P, 9.), -1.5, 1.5)
L_.append((P, N, D, Ln, np.zeros(nb)))
# head: velvet on the muzzle, longer over the cheeks and the back of the skull
p = toH(hv); near_ = np.linalg.norm(hv - HC, axis=1); short = st(.02, .20, p[:, 1]); w = (1 - R['head_bare']) ** 2 * (1 + 2.2 * short) * (1 + 1.3 * st(-.065, -.085, p[:, 2])) * st(.180, .200, (hv - NK) @ NU) + 1e-7
i, b = scatter(hv, hf, w, nh); P = (hv[hf[i]] * b[..., None]).sum(1); N = unit((hn[hf[i]] * b[..., None]).sum(1)); p = toH(P); bare = (R['head_bare'][hf[i]] * b).sum(1); k = bare < .45; P, N, p, bare = P[k], N[k], p[k], bare[k]
Dh = np.stack([p[:, 0] * 2.2, -np.ones(len(p)) * .9 - 0 * p[:, 0], np.where(p[:, 2] < -.02, -.55, .10)], 1); eyeside = [np.linalg.norm(p - EYE * (s, 1, 1), axis=1) for s in (-1, 1)]
fr = st(.26, .23, p[:, 1]); Dh[:, 0] *= fr; Dh = unit(Dh) @ HR_.T; nk = st(.02, -.10, p[:, 1]) + st(-.09, -.15, p[:, 2]); Dh = unit(Dh * (1 - np.clip(nk, 0, 1))[:, None] + np.clip(nk, 0, 1)[:, None] * np.array([0, -.25, -1.]))
isear = np.maximum(st(.012, .002, ear(p.astype(F), 1)), st(.012, .002, ear(p.astype(F), -1))) * (p[:, 2] > .06); Lh = np.interp(p[:, 1], [-.12, -.02, .06, .12, .18, .26], [.056, .044, .027, .0135, .0085, .0056]); Lh = np.where((p[:, 2] < -.03) & (p[:, 1] < .08), np.maximum(Lh, .036), Lh); Lh = Lh * (1 - isear) + .019 * isear
for e in eyeside: Lh *= .40 + .60 * st(.016, .045, e)
Lh *= (1 - .55 * bare / .45 * .8) * (1 + .12 * np.clip(noise(P, 22.), -1.5, 1.5)); L_.append((P, N, Dh, Lh, np.ones(len(P)))); say('roots')
P, N, D, Ln = [np.concatenate([a[k] for a in L_]) for k in range(4)]; H = np.concatenate([a[4] for a in L_]); m = len(P)
T = unit(D - (D * N).sum(1, keepdims=True) * N); Bn = np.cross(N, T); swirl = .34 * noise(P, 6.)[:, None] + .22 * noise(P, 19., 3.)[:, None]; T = unit(T + swirl * Bn)                         # partings and whorls
lie = np.where(H > 0, .46, .62) * (1 + .25 * noise(P, 13., 9.)); d0 = unit(N * lie[:, None] + T * 1. + g.normal(0, .10, (m, 3))); under_ = g.random(m) < .34; Ln = Ln * np.where(under_, g.uniform(.45, .70, m), g.uniform(.80, 1.12, m)); u = np.linspace(0, 1, KN); grav = np.array([0, -.30, -1.])               # gravity and the wind of the ride
C = np.empty((m, KN, 3), F); C[:, 0] = P - N * .004; d = d0.copy()
for j in range(1, KN):
    d = unit(d + (.085 * np.minimum(Ln / .05, 1.6))[:, None] * grav + .05 * T * (1 if j < 5 else 0) + g.normal(0, .035, (m, 3))); C[:, j] = C[:, j - 1] + d * (Ln / (KN - 1))[:, None]
    inn = ((C[:, j] - P) * N).sum(1) < .0012 + .0035 * u[j]; C[inn, j] += N[inn] * (.0012 + .0035 * u[j] - ((C[inn, j] - P[inn]) * N[inn]).sum(1))[:, None]
say('grown', m)
def clump(C, spacing, k0, k1, pw):
    """Neighbours lean together towards the tip and end in points, as a coat does."""
    n = max(8, int(m / spacing)); c = g.choice(m, n, replace=False); _, j = cKDTree(C[c, 0]).query(C[:, 0], workers=-1); amt = g.uniform(k0, k1, n)[j]; Q = C[c][j]; same = np.linalg.norm(C[:, 0] - Q[:, 0], axis=1) < .02; s = (Ln / np.maximum(Ln[c][j], 1e-4)).clip(0, 1.25)
    for q in range(1, KN): t = Q[:, 0] + (Q[:, q] - Q[:, 0]) * s[:, None]; a = (amt * u[q] ** pw * same)[:, None]; C[:, q] += (t - C[:, q]) * a
    return C
C = clump(C, 18, .30, .90, 1.0); C = clump(C, 95, .05, .60, 1.3); C = clump(C, 420, .0, .45, 1.6); fly = g.random(m) < .035; C[fly, 1:] += (g.normal(0, .006, (fly.sum(), 1, 3)) + N[fly][:, None] * .007) * u[None, 1:, None] ** 1.5
R['fur'] = C; R['fur_r'] = F(np.where(under_, .00022, .00034) * np.where(H > 0, .66, 1.) * g.uniform(.75, 1.25, m)); R['fur_h'] = F(H); R['fur_u'] = under_
for s, (o, M) in FOOT.items(): R['foot' + s] = F(np.vstack([np.hstack([M * SK, o[:, None]]), [0, 0, 0, 1]]))
np.savez(OUT, **R); say('saved')
