"""WHO=panda python panda.py OUT.npz [hairs]    A fat, fluffy giant panda on inline skates: flesh as distance formulas, then a coat of real strands, black and white by where they grow. Faces +y, x is its right side.
The method is that of ../../polar-bear/src/bear.py; the anatomy, the face and the markings are the panda's own."""
import sys, os, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../polar-bear/src')); os.environ['WHO'] = 'panda'; from pose import *
from scipy.interpolate import CubicSpline; from scipy.spatial import cKDTree
OUT = sys.argv[1]; NH = int(sys.argv[2]) if len(sys.argv) > 2 else 1200000; R = {}; T0 = time.time(); say = lambda *a: print(*a, '%.0fs' % (time.time() - T0), flush=True); q_ = lambda P: (P - NK_) @ NU
# ------------------------------------------------------------------ the head, in head space: y out of the nose, z up
NOSE = np.array([0, .1890, -.0200]); EN = unit(Rz(-EYR[0]) @ np.array([0, 1., .10])); EC = EYE
LIP = CubicSpline([.072, .097, .127, .152, .177, .202], [-.0440, -.0590, -.0685, -.0695, -.0655, -.0640]); LY = np.linspace(.057, .217, 241); LZ = LIP(LY)
def lipline(P):
    """A short mouth that turns up at the corners and meets the nose in a small split."""
    x, y = np.abs(P[..., 0]), P[..., 1]; k = st(.147, .182, y); return (np.interp(y, LY, LZ) + .0120 * st(.018, .050, x) + k * (.0105 * np.exp(-(x / .0095) ** 1.5) - .0030 * np.exp(-((x - .022) / .013) ** 2))).astype(F)
def eyeframe(P, s):
    m = np.array([s, 1, 1]); y = EN * m; x = unit(np.cross(y, (0, 0, 1.))); return (P - F(EC * m)) @ F(np.stack([x * s, y, np.cross(x, y)], 1))
def head(P):
    """A ball of a skull, cheeks like a hamster's, a short blunt muzzle."""
    d = ell(P, (0, -.018, .014), (.156, .136, .124)); d = su(d, ell(P, (0, .042, .046), (.108, .074, .064)), .05)
    for s in (-1, 1): d = su(d, ell(P, (s * .092, .014, -.042), (.096, .094, .088)), .045)
    d = su(d, cone(P * F((1, 1, 1.05)), (0, .064, -.030), (0, .136, -.040), .080, .058), .035); d = su(d, ell(P, (0, .155, -.034), (.047, .036, .034)), .022)
    for s in (-1, 1): d = su(d, ell(P, (s * .0245, .159, -.0530), (.0300, .0300, .0250)), .012); d = su(d, ell(P, (s * .064, .092, .025), (.028, .027, .012)), .022)                                     # upper lip, brow
    d = su(d, cone(P, (0, .025, -.082), (0, .130, -.083), .064, .031), .008 + .050 * st(.117, .047, P[..., 1])); d = su(d, ell(P, (0, .010, -.090), (.100, .085, .050)), .045)                         # chin and double chin
    z = P[..., 2] - lipline(P); d = sub(d, np.maximum.reduce([np.abs(z) - .0011, .098 - P[..., 1], np.abs(P[..., 0]) - .047, -d - .009]), .006)
    for s in (-1, 1): d = sub(d, ell(eyeframe(P, s), (0, -.001, 0), (.0175, .0215, .0155)), .004)
    return d
def ear(P, s):
    q = P - F((s * EARC[0], EARC[1], EARC[3])); q = q @ F(Ry(np.radians(s * 36)) @ Rx(np.radians(6))); return sub(ell(q, (0, 0, .020), (.055, .023, .053)), ell(q, (0, .022, .025), (.038, .015, .036)), .010)
def limb(P, a, b, c, r): return su(cone(P, a, b, r[0], r[1]), cone(P, b, c, r[1], r[2]), .05)
def paw(P, w, e, up):
    """A broad mitten with five short toes."""
    a = unit(w - e); x = unit(np.cross(a, up)); z = np.cross(x, a); M = np.stack([x, a, z], 1); q = (P - F(w)) @ F(M) / PS; d = ell(q, (0, .046, 0), (.100, .088, .068))
    for u in TOES: d = su(d, cone(q, (u * .9, .080, -.004), (u * 1.20, .112 - abs(u) * .34, -.014), .036, .033), .016)
    return d * PS, M
HQ, BQ = (.0060, .0140) if os.environ.get('FAST') else (.0032, .0092); PS, TOES = 1.32, (-.066, -.034, .0, .034, .066); UPR, UPL = np.array([.1, -.35, 1.]), np.array([-.1, -.25, 1.])
def legs(P): return np.minimum(limb(P, HR, KR, AR, LEG_), limb(P, HL, KL, AL, LEG_))
def torso(P):
    d = ell(P, *TRUNK[0]); d = su(d, ell(P, *TRUNK[1]), .14); d = su(d, ell(P, *TRUNK[2]), .15); d = su(d, cone(P, *NECKC[:2], *NECKC[2]), .12)
    for H_, K_, A_ in ((HR, KR, AR), (HL, KL, AL)): d = su(d, limb(P, H_, K_, A_, LEG_), .075)
    d = su(d, ell(P, (0, -.445, 1.02), (.075, .07, .06)), .05)
    for S_, E_, W_ in ((SR, ER, WR), (SL, EL, WL)): d = su(d, limb(P, S_, E_, W_, ARM_), .075)
    return d + .010 * noise(P, 4.3) + .003 * noise(P, 11., 2.)
def body(P): d = torso(P); d = su(d, paw(P, WR, ER, UPR)[0], .035); return su(d, paw(P, WL, EL, UPL)[0], .035)
def headw(P): p = toH(P); d = head(p); d = su(d, su(ear(p, 1), ear(p, -1), .001), .012) * HS; return su(d, torso(P), .05)
from multiprocessing import get_context; job_ = lambda k: surf(*(BODY_ if k else HEAD_)); BODY_ = (body, (-1.16, -.84, .30), (1.20, .86, 2.12), BQ); HEAD_ = (headw, HC - (.46, .38, .40), HC + (.46, .44, .42), HQ)
def _j(k): return job_(k)
with get_context('fork').Pool(2) as _p: (hv, hf, hn), (v, f, n) = _p.map(_j, (0, 1))                       # head and body at the same time
R.update(body_v=v, body_f=f, body_n=n); say('skins', len(v), len(hv))
def finer(v, f, n, near, F_, rounds=2):
    """Splits the triangles near the mouth, four for one, and seats the new points on the true surface."""
    for _ in range(rounds):
        k = near(v)[f].any(1); E = np.sort(np.stack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1), 2); U = np.unique(E[k].reshape(-1, 2), axis=0); key = U[:, 0].astype(np.int64) * len(v) + U[:, 1]; o = np.argsort(key); K = E[..., 0].astype(np.int64) * len(v) + E[..., 1]; j = np.searchsorted(key[o], K).clip(0, len(key) - 1); hit = key[o][j] == K; M = np.where(hit, len(v) + o[j], -1)
        q = ((v[U[:, 0]] + v[U[:, 1]]) / 2).astype(F); m = unit(n[U[:, 0]] + n[U[:, 1]])
        for _i in range(3): q = (q - F_(q.astype(F))[:, None] * m * .9).astype(F)
        T = []; c = (M >= 0).sum(1); a = c == 0; T.append(f[a]); a = c == 3; A, B = f[a], M[a]; T += [np.stack([A[:, 0], B[:, 0], B[:, 2]], 1), np.stack([A[:, 1], B[:, 1], B[:, 0]], 1), np.stack([A[:, 2], B[:, 2], B[:, 1]], 1), B]
        for r in range(3):
            fr_, mr = np.roll(f, -r, 1), np.roll(M, -r, 1); a = (c == 1) & (mr[:, 0] >= 0); A, B = fr_[a], mr[a]; T += [np.stack([A[:, 0], B[:, 0], A[:, 2]], 1), np.stack([B[:, 0], A[:, 1], A[:, 2]], 1)]
            a = (c == 2) & (mr[:, 2] < 0); A, B = fr_[a], mr[a]; T += [np.stack([B[:, 0], A[:, 1], B[:, 1]], 1), np.stack([A[:, 0], B[:, 0], B[:, 1]], 1), np.stack([A[:, 0], B[:, 1], A[:, 2]], 1)]
        v, n, f = np.vstack([v, q]), np.vstack([n, m]), np.vstack(T).astype(f.dtype)
    e = 4e-4; k = near(v); G = np.stack([F_((v[k] + F(np.eye(3)[i] * e))) - F_((v[k] - F(np.eye(3)[i] * e))) for i in range(3)], 1); n[k] = unit(G); return F(v), f, F(n)
def bymouth(v): p = toH(v); return (np.abs(p[:, 2] - lipline(p)) < .011) & (p[:, 1] > .060) & (np.abs(p[:, 0]) < .095)
hf = hf[q_(hv[hf].mean(1)) > .095]; hv, hf, hn = finer(hv, hf, hn, bymouth, headw, 1 if os.environ.get('FAST') else 2); R.update(head_v=hv, head_f=hf, head_n=hn); say('head', len(hv))
# ------------------------------------------------------------------ bare parts of the face
p = toH(hv); hn_ = hn @ HR_
def lipway(p, n):
    e = 5e-4; gx, gy = [(lipline(p + F(d)) - lipline(p - F(d))) / (2 * e) for d in ((e, 0, 0), (0, e, 0))]; g_ = np.stack([-gx, -gy, np.ones(len(p))], 1); g_ -= (g_ * n).sum(1, keepdims=True) * n; return (p[:, 2] - lipline(p)) / np.maximum(np.linalg.norm(g_, axis=1), .40)
w_ = lipway(p, hn_); tk = st(.092, .140, p[:, 1]); hu, hl = .0016 * tk + .0005, .0026 * tk + .0005; mouthy = np.clip(np.where(w_ > 0, st(hu * 1.5, hu * .7, w_), st(hl * 1.4, hl * .75, -w_)) * st(.097, .108, p[:, 1]) * st(.050, .042, np.abs(p[:, 0])), 0, 1)
rim = np.zeros(len(p))
for s in (-1, 1): q = eyeframe(p, s); rim = np.maximum(rim, st(1.15, .96, np.linalg.norm((q - (-.0015, 0, 0)) / (.0215, .028, .0183), axis=1)))
nosey = st(.034, .028, np.linalg.norm((p - NOSE) * (1, 1.0, 1.28), axis=1)) * st(-.052, -.044, p[:, 2]); R['head_bare'] = F(np.clip(np.maximum.reduce([mouthy, rim, nosey]), 0, 1)); R['head_mouth'] = F(mouthy)
def nose(P):
    """Broad, soft-cornered, like a rounded triangle."""
    d = ell(P, NOSE + (0, .003, .002), (.0285, .0150, .0155)); d = su(d, ell(P, NOSE + (0, .003, -.0120), (.0100, .0095, .0125)), .010)
    for s in (-1, 1): d = su(d, ell(P, NOSE + (s * .0175, .000, -.002), (.0115, .0125, .0110)), .008); d = sub(d, ell(P, NOSE + (s * .0125, .0160, -.0035), (.0056, .010, .0042), Ry(s * .5)), .004); d = sub(d, ell(P, NOSE + (s * .0220, .011, -.0060), (.0070, .008, .0026), Ry(s * .5)), .004)
    return sub(d, np.maximum(np.abs(P[..., 0]) - .0008, P[..., 2] - NOSE[2] - .004), .0025) + .0003 * noise(P, 900.)
a, b, c = surf(nose, NOSE - (.050, .038, .048), NOSE + (.050, .04, .036), .0011); R.update(nose_v=F(fromH(a)), nose_f=b, nose_n=F(c @ HR_.T)); R['eyes'] = F([fromH(EC * (s, 1, 1) - EN * (s, 1, 1) * .0042) for s in (-1, 1)]); R['eye_r'] = F(ER_ * HS); R['head_R'] = F(HR_); cl = []
for w, e, up in ((WR, ER, UPR), (WL, EL, UPL)):
    M = paw(np.zeros((1, 3), F), w, e, up)[1]
    for u in TOES: b0 = np.array([u * 1.20, .116 - abs(u) * .34, -.010]) * PS; cl.append([(M @ (b0 + d)) + w for d in ((0, .014, .004), (0, .036, .003), (0, .049, -.005), (0, .057, -.015))])
R['claws'] = F(cl)
# ------------------------------------------------------------------ black and white
def patch(p):
    """The eye patches: drops that hang outwards. Positive inside, in head units."""
    o = np.full(len(p), -1.)
    for s in (-1, 1):
        x, z = p[:, 0] * s - EC[0], p[:, 2] - EC[2]; a = np.radians(44); l, c = x * np.sin(a) - z * np.cos(a), x * np.cos(a) + z * np.sin(a); l = l - .0150; w = .0270 + .0050 * np.clip(l / .04, -1, 1); o = np.maximum(o, (1 - np.sqrt((l / .0470) ** 2 + (c / w) ** 2)) * .034 - st(.055, .025, p[:, 1]) * .2)
    return o
def ink(P, head_=None):
    """Where the coat is black, in metres inside the edge: arms and the yoke over the shoulders, legs, ears, eyes."""
    P = P.astype(F); n = .016 * noise(P, 6.5) + .007 * noise(P, 19., 4.); a = np.minimum(limb(P, SR + .15 * (ER - SR), ER, WR, ARM_), limb(P, SL + .15 * (EL - SL), EL, WL, ARM_)); a = np.minimum(a, np.minimum(paw(P, WR, ER, UPR)[0], paw(P, WL, EL, UPL)[0]))
    zc = 1.575 - .055 * st(.0, .30, P[:, 1]) + .03 * st(.0, -.2, P[:, 1]); sh = np.abs(P[:, 0]); yoke = np.maximum(P[:, 2] - zc - .092 - .19 * st(.13, .33, sh), zc - P[:, 2] - .092 - .05 * st(.10, .34, sh)); tr = np.min([ell(P, *e) for e in TRUNK], axis=0); ax = np.maximum(a - .11, np.minimum(a - .020, a - tr - .015)); k = su(ax, np.maximum(yoke, a - .60), .05)
    for H_, K_, A_ in ((HR, KR, AR), (HL, KL, AL)):                                          # a leg is black from a third of the way down the thigh, all the way round
        q = limb(P, H_, K_, A_, LEG_); u = unit(K_ - H_); top = .36 * np.linalg.norm(K_ - H_) - (P - F(H_)) @ F(u); l = np.maximum(q - .075, top); k = np.minimum(k, l)
    k = k + n
    if head_ is not None: p = toH(P); e = np.maximum(st(.012, .002, ear(p.astype(F), 1)), st(.012, .002, ear(p.astype(F), -1))) * (p[:, 2] > EARC[3] - .012); q = q_(P); rd = np.linalg.norm(P - F(NK_) - q[:, None] * F(NU), axis=1); k = np.where((q > .12) & (rd < .285 + .25 * st(.17, .24, q)), 1., k); return np.maximum.reduce([-k, patch(p) * HS + .003 * noise(P, 40.), (e - .4) * .05])
    return -k
# ------------------------------------------------------------------ groom
g = np.random.default_rng(3); KN = 9
def scatter(v, f, w, n):
    A = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2 * w[f].mean(1); i = g.choice(len(f), n, p=A / A.sum()); a = g.random((n, 2)); s = a.sum(1) > 1; a[s] = 1 - a[s]; return i, np.stack([1 - a.sum(1), a[:, 0], a[:, 1]], 1)
SEG = [(TRUNK[0][0], TRUNK[2][0], .40, (0, 0, -1)), (HC, NK_, .24, None), (HR, KR, .19, None), (KR, AR, .13, None), (HL, KL, .19, None), (KL, AL, .13, None), (SR, ER, .16, None), (ER, WR, .12, None), (SL, EL, .16, None), (EL, WL, .12, None), (WR, WR + unit(WR - ER) * .16, .10, None), (WL, WL + unit(WL - EL) * .16, .10, None)]
def flow(P):
    W = 0; D = 0
    for a, b, r, d in SEG:
        a, b = np.asarray(a, float), np.asarray(b, float); u = unit(b - a) if d is None else np.asarray(d, float); dd = np.maximum(cone(P.astype(F), a, b, r, r), 0) + .015; w = 1 / dd ** 3; W = W + w; D = D + w[:, None] * u
    return D / W[:, None]
L_ = []; nh = int(NH * .30); nb = NH - nh; QA, QB = .130, .160; near = lambda P: st(.50, .46, np.linalg.norm(P - HC, axis=1)); covered = st(QA, QB, q_(v)) * near(v); foot = np.zeros(len(v))
for K_, A_ in ((KR, AR), (KL, AL)): ax_ = unit(A_ - K_); foot = np.maximum(foot, st(.085, .110, (v - A_) @ ax_) * (np.linalg.norm(v - A_, axis=1) < .22))
i, b = scatter(v, f, (1 - covered) * (1 - foot) + 1e-4, nb); P = (v[f[i]] * b[..., None]).sum(1); N = unit((n[f[i]] * b[..., None]).sum(1)); D = flow(P); pawd = np.minimum(np.linalg.norm(P - (WR + unit(WR - ER) * .08), axis=1), np.linalg.norm(P - (WL + unit(WL - EL) * .08), axis=1)); arm = np.minimum(cone(P.astype(F), SR, WR, .13, .09), cone(P.astype(F), SL, WL, .13, .09)) < .03; under = np.clip(-N[:, 2], 0, 1); cuff = np.minimum(np.linalg.norm(P - AR, axis=1), np.linalg.norm(P - AL, axis=1))
Ln = .092 + .020 * st(1.6, 1.1, P[:, 2]) + arm * under * .020; Ln *= (.38 + .62 * st(.11, .22, pawd)) * (.72 + .28 * st(.14, .30, cuff)); Ln *= 1 + .16 * np.clip(noise(P, 9.), -1.5, 1.5); L_.append((P, N, D, Ln, np.zeros(nb)))
p = toH(hv); neck_ = lambda P: st(.235, .165, q_(P)); w = (1 - R['head_bare']) ** 2 * (1 - .55 * neck_(hv)) * (1 + 1.6 * st(.06, .16, p[:, 1])) * st(QA - .01, QB - .01, q_(hv)) + 1e-7
i, b = scatter(hv, hf, w, nh); P = (hv[hf[i]] * b[..., None]).sum(1); N = unit((hn[hf[i]] * b[..., None]).sum(1)); p = toH(P); bare = (R['head_bare'][hf[i]] * b).sum(1); k = (bare < .45) & (np.min([np.linalg.norm(p - EC * (s, 1, 1), axis=1) for s in (-1, 1)], axis=0) > .0200); P, N, p, bare = P[k], N[k], p[k], bare[k]
wl = lipway(p, N @ HR_); nearlip = st(.019, .004, np.abs(wl)) * st(.088, .104, p[:, 1]) * st(.060, .046, np.abs(p[:, 0])); eyeside = [np.linalg.norm(p - EC * (s, 1, 1), axis=1) for s in (-1, 1)]; Dh = unit(p - np.array([0, .200, -.030])) + np.array([0, -.25, 0]) + st(-.0, -.07, p[:, 2])[:, None] * st(.14, .06, p[:, 1])[:, None] * np.array([0, -.1, -.45]); Dh[:, 2] *= 1 - .7 * nearlip                                   # the face is a dandelion: every hair points away from the nose
for s_, e in zip((-1, 1), eyeside): k_ = st(.050, .024, e)[:, None]; o_ = p - EC * (s_, 1, 1); Dh = Dh * (1 - k_) + k_ * (unit(o_) * 1.2 + np.array([0, -.35, 0]))
nn_ = neck_(P); Dh = unit(unit(Dh) @ HR_.T * (1 - nn_)[:, None] + nn_[:, None] * np.array([0, -.10, -1.])); isear = np.maximum(st(.012, .002, ear(p.astype(F), 1)), st(.012, .002, ear(p.astype(F), -1))) * (p[:, 2] > EARC[3] - .012)
for s in (-1, 1): k_ = isear * (p[:, 0] * s > 0); o_ = unit(p - np.array([s * (EARC[0] - .012), EARC[1], EARC[3] - .01])); Dh = Dh * (1 - k_[:, None]) + k_[:, None] * (o_ @ HR_.T)                   # ears are pompoms
side = st(.05, .13, np.abs(p[:, 0])); Lh = np.interp(p[:, 1], [-.15, -.03, .05, .085, .122, .157, .187], [.078, .066, .046, .031, .0170, .0100, .0070]); Lh = Lh + side * st(.02, -.05, p[:, 2]) * st(.13, .05, p[:, 1]) * .034; lo = st(-.035, -.065, p[:, 2]) * st(.100, .030, p[:, 1]); Lh = Lh + np.maximum(.054 - Lh, 0) * lo; Lh = Lh * (1 - isear) + .040 * isear
for e in eyeside: Lh *= .16 + .84 * st(.0195, .068, e) ** .9
Lh *= 1 - .82 * nearlip; Lh = Lh + (.086 - Lh) * nn_ * (1 - isear); Lh *= (1 - .55 * bare / .45 * .8) * (1 + .12 * np.clip(noise(P, 22.), -1.5, 1.5)); L_.append((P, N, Dh, Lh, 1 - nn_)); say('roots')
P, N, D, Ln = [np.concatenate([a[k] for a in L_]) for k in range(4)]; H = np.concatenate([a[4] for a in L_]); m = len(P); nb_ = len(L_[0][0]); K = np.concatenate([ink(P[:nb_]), ink(P[nb_:], True)]); INK = F(st(-.007, .007, K + g.normal(0, .0045, m)))
T = unit(D - (D * N).sum(1, keepdims=True) * N); Bn = np.cross(N, T); swirl = .30 * noise(P, 6.)[:, None] + .20 * noise(P, 19., 3.)[:, None]; T = unit(T + swirl * Bn * (1 - .6 * H)[:, None])
lie = .92 - .12 * H * (1 + .25 * noise(P, 13., 9.)); d0 = unit(N * lie[:, None] + T * 1. + g.normal(0, .11, (m, 3))); under_ = g.random(m) < .36; Ln = Ln * np.where(under_, g.uniform(.45, .72, m), g.uniform(.80, 1.14, m)); u = np.linspace(0, 1, KN); grav = np.array([0, -.25, -1.])
C = np.empty((m, KN, 3), F); C[:, 0] = P - N * .004; d = d0.copy()
for j in range(1, KN):
    d = unit(d + ((.060 - .030 * H) * np.minimum(Ln / .05, 1.6))[:, None] * grav + .04 * T * (1 if j < 5 else 0) + g.normal(0, .038, (m, 3))); C[:, j] = C[:, j - 1] + d * (Ln / (KN - 1))[:, None]; inn = ((C[:, j] - P) * N).sum(1) < .0012 + .0035 * u[j]; C[inn, j] += N[inn] * (.0012 + .0035 * u[j] - ((C[inn, j] - P[inn]) * N[inn]).sum(1))[:, None]
say('grown', m)
def clump(C, spacing, k0, k1, pw):
    """Neighbours of one colour lean together towards the tip."""
    n = max(8, int(m / spacing)); c = g.choice(m, n, replace=False); _, j = cKDTree(C[c, 0]).query(C[:, 0], workers=-1); amt = g.uniform(k0, k1, n)[j]; Q = C[c][j]; same = (np.linalg.norm(C[:, 0] - Q[:, 0], axis=1) < .02) & (np.abs(INK - INK[c][j]) < .5); s = (Ln / np.maximum(Ln[c][j], 1e-4)).clip(0, 1.25)
    for q in range(1, KN): t = Q[:, 0] + (Q[:, q] - Q[:, 0]) * s[:, None]; a = (amt * u[q] ** pw * same)[:, None]; C[:, q] += (t - C[:, q]) * a
    return C
C = clump(C, 16, .30, .84, 1.05); C = clump(C, 120, .12, .66, 1.3); C = clump(C, 700, .05, .46, 1.6); fly = g.random(m) < .045; C[fly, 1:] += (g.normal(0, .006, (fly.sum(), 1, 3)) + N[fly][:, None] * .008) * u[None, 1:, None] ** 1.5; over = np.zeros(m, bool)
for s_ in (-1, 1):                                                                              # no strand may lie across an eye
    q = eyeframe(toH(C.reshape(-1, 3)), s_); over |= (((q[:, 0] / .0196) ** 2 + (q[:, 2] / .0168) ** 2 < 1) & (q[:, 1] > 0) & (q[:, 1] < .07)).reshape(m, KN)[:, 2:].any(1); q = toH(C.reshape(-1, 3)) - EC * (s_, 1, 1); over |= (((q[:, 0] / .0182) ** 2 + (q[:, 2] / .0162) ** 2 < 1) & (q[:, 1] > .004) & (q[:, 1] < .09)).reshape(m, KN)[:, 1:].any(1)
say('over the eyes', over.sum()); C[over] = C[over][:, :1] + (C[over] - C[over][:, :1]) * .12
R['fur'] = C; R['fur_r'] = F(np.where(under_, .00020, .00029) * (1 - .25 * H) * g.uniform(.75, 1.25, m)); R['fur_h'] = F(np.arange(m) >= nb_); R['fur_u'] = under_; R['fur_ink'] = INK; R['body_ink'] = F(st(-.010, .010, ink(v))); R['head_ink'] = F(st(-.008, .008, ink(hv, True)))
for s, (o, M) in FOOT.items(): R['foot' + s] = F(np.vstack([np.hstack([M * SK, o[:, None]]), [0, 0, 0, 1]]))
np.savez(OUT, **R); say('saved')
