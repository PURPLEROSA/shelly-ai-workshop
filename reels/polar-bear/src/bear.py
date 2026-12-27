"""python bear.py OUT.npz [hairs]    A polar bear on inline skates: flesh as distance formulas, then a groom of real strands. Faces +y, x is its right side."""
import sys, time; from pose import *
OUT = sys.argv[1]; NH = int(sys.argv[2]) if len(sys.argv) > 2 else 1050000; R = {}; T0 = time.time(); say = lambda *a: print(*a, '%.0fs' % (time.time() - T0), flush=True)
from scipy.interpolate import CubicSpline
LIP = CubicSpline([.075, .100, .150, .200, .245, .285], [-.0400, -.0515, -.0655, -.0672, -.0620, -.0600]); LY = np.linspace(.06, .30, 241); LZ = LIP(LY)          # one unbroken curve: a corner in the line reads as a crack
def lipline(P):
    """Height of the mouth line: rises to the split under the nose, hangs a little to either side of it, then runs back to the corners."""
    x, y = np.abs(P[..., 0]), P[..., 1]; k = st(.205, .248, y); return (np.interp(y, LY, LZ) + k * (.0150 * np.exp(-(x / .0095) ** 1.5) - .0035 * np.exp(-((x - .024) / .012) ** 2))).astype(F)
EN = unit(Rz(-.55) @ Ry(.22) @ np.array([.50, .84, .17])); EC = np.array([.0569, .1109, .0401]) - EN * .0035                      # the right eye: which way it looks, and the middle of the ball
def eyeframe(P, s):
    """Points seen from an eyeball: along the lids, straight out, up."""
    m = np.array([s, 1, 1]); y = EN * m; x = unit(np.cross(y, (0, 0, 1.))); return (P - F(EC * m)) @ F(np.stack([x * s, y, np.cross(x, y)], 1))                # x is positive towards the ear on both sides
def head(P):
    """Long flat skull running straight into a high-bridged muzzle; mouth shut, corners turned up. Distances in head space."""
    d = ell(P, (0, -.018, .004), (.104, .130, .096)); d = su(d, cone(P * F((1.04, 1, 1)), (0, .050, .020), (0, .228, -.022), .076, .043), .04); d = su(d, ell(P, (0, .240, -.028), (.043, .042, .034)), .022)
    for s in (-1, 1):
        d = su(d, ell(P, (s * .064, .006, -.036), (.056, .088, .060)), .035); d = su(d, ell(P, (s * .023, .238, -.046), (.026, .036, .025)), .012); d = su(d, ell(P, (s * .034, .175, -.050), (.022, .055, .022)), .02)                        # cheek, upper lip
        d = su(d, ell(P, (s * .044, .104, .056), (.022, .028, .010)), .018)                                                                                                  # brow
    j = cone(P, (0, .02, -.074), (0, .208, -.083), .050, .0265); d = su(d, j, .006 + .044 * st(.165, .070, P[..., 1])); d = su(d, ell(P, (0, .030, -.084), (.088, .095, .040)), .040)              # the jaw is free at the chin and melts into the cheeks and the throat behind it
    z = P[..., 2] - lipline(P); d = sub(d, np.maximum(np.maximum(np.abs(z) - .0012, .092 - P[..., 1]), -d - .010), .006)
    for s in (-1, 1): d = sub(d, ell(eyeframe(P, s), (0, 0, 0), (.0118, .0165, .0092)), .003)                                                  # a socket the ball fills to the edge from every side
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
hv, hf, hn = surf(headw, HC - (.25, .28, .34), HC + (.25, .42, .22), .0021)
def finer(v, f, n, near, F_, rounds=2):
    """Splits the triangles near the mouth, four for one, and seats the new points on the true surface: lips two millimetres wide need a mesh finer than two millimetres."""
    for _ in range(rounds):
        k = near(v)[f].any(1); E = np.sort(np.stack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1), 2); U, inv = np.unique(E[k].reshape(-1, 2), axis=0, return_inverse=True); key = U[:, 0].astype(np.int64) * len(v) + U[:, 1]; o = np.argsort(key); K = E[..., 0].astype(np.int64) * len(v) + E[..., 1]; j = np.searchsorted(key[o], K).clip(0, len(key) - 1); hit = key[o][j] == K; M = np.where(hit, len(v) + o[j], -1)
        q = ((v[U[:, 0]] + v[U[:, 1]]) / 2).astype(F); m = unit(n[U[:, 0]] + n[U[:, 1]])
        for _i in range(3): q = (q - F_(q.astype(F))[:, None] * m * .9).astype(F)
        T = []; c = (M >= 0).sum(1); a = c == 0; T.append(f[a]); a = c == 3; A, B = f[a], M[a]; T += [np.stack([A[:, 0], B[:, 0], B[:, 2]], 1), np.stack([A[:, 1], B[:, 1], B[:, 0]], 1), np.stack([A[:, 2], B[:, 2], B[:, 1]], 1), B]
        for r in range(3):
            fr_, mr = np.roll(f, -r, 1), np.roll(M, -r, 1); a = (c == 1) & (mr[:, 0] >= 0); A, B = fr_[a], mr[a]; T += [np.stack([A[:, 0], B[:, 0], A[:, 2]], 1), np.stack([B[:, 0], A[:, 1], A[:, 2]], 1)]
            a = (c == 2) & (mr[:, 2] < 0); A, B = fr_[a], mr[a]; T += [np.stack([B[:, 0], A[:, 1], B[:, 1]], 1), np.stack([A[:, 0], B[:, 0], B[:, 1]], 1), np.stack([A[:, 0], B[:, 1], A[:, 2]], 1)]
        v, n, f = np.vstack([v, q]), np.vstack([n, m]), np.vstack(T).astype(f.dtype)
    e = 4e-4; k = near(v); G = np.stack([F_((v[k] + F(np.eye(3)[i] * e))) - F_((v[k] - F(np.eye(3)[i] * e))) for i in range(3)], 1); n[k] = unit(G); return F(v), f, F(n)
def bymouth(v): p = toH(v); return (np.abs(p[:, 2] - lipline(p)) < .011) & (p[:, 1] > .070) & (np.abs(p[:, 0]) < .09)
hf = hf[((hv[hf].mean(1) - np.array([.035, .135, 1.70])) @ unit(np.array([.017, .175, .275]))) > .165]                       # the head ends inside the collar of the body's coat
hv, hf, hn = finer(hv, hf, hn, bymouth, headw); R.update(head_v=hv, head_f=hf, head_n=hn); say('head', len(hv))
# ------------------------------------------------------------------ bare parts of the face
def dist_head(P): return headw(P)
p = toH(hv)
hn_ = hn @ HR_
def lipway(p, n):
    """Distance from the mouth line measured along the skin: above it positive, below it negative."""
    e = 5e-4; gx, gy = [(lipline(p + F(d)) - lipline(p - F(d))) / (2 * e) for d in ((e, 0, 0), (0, e, 0))]; g_ = np.stack([-gx, -gy, np.ones(len(p))], 1); g_ -= (g_ * n).sum(1, keepdims=True) * n; return (p[:, 2] - lipline(p)) / np.maximum(np.linalg.norm(g_, axis=1), .40)
w_ = lipway(p, hn_); tk = st(.088, .165, p[:, 1]); hu, hl = .0019 * tk + .0005, .0034 * tk + .0006
mouthy = np.clip(np.where(w_ > 0, st(hu * 1.5, hu * .7, w_), st(hl * 1.4, hl * .75, -w_)) * st(.088, .104, p[:, 1]), 0, 1)                       # dark lips: a thin edge above, a little more below, thinning out towards the corners
rim = np.zeros(len(p))
for s in (-1, 1): q = eyeframe(p, s); rim = np.maximum(rim, st(1.12, .96, np.linalg.norm((q - (-.0035, 0, -.0006)) / (.0190, .022, .0142), axis=1)))                       # dark skin round the eye, drawn out to a corner towards the nose
nose_c = np.array([0, .272, -.018]); nosey = st(.031, .0255, np.linalg.norm((p - nose_c) * (1, 1.0, 1.25), axis=1)) * st(-.050, -.042, p[:, 2])
from scipy.spatial import cKDTree
lip = mouthy; R['head_bare'] = F(np.clip(np.maximum.reduce([lip, rim, nosey]), 0, 1)); R['head_mouth'] = F(mouthy); say('masks', mouthy.mean().round(3), lip.mean().round(3))
def nose(P):
    """The leather: broad, notched below, two comma nostrils."""
    d = ell(P, nose_c + (0, .003, .002), (.0250, .0145, .0155)); d = su(d, ell(P, nose_c + (0, .003, -.0145), (.0072, .0090, .0125)), .008)
    for s in (-1, 1): d = su(d, ell(P, nose_c + (s * .0165, .000, -.003), (.0105, .0125, .0105)), .008); d = sub(d, ell(P, nose_c + (s * .0118, .0155, -.004), (.0052, .010, .0042), Ry(s * .5)), .004); d = sub(d, ell(P, nose_c + (s * .0210, .011, -.0065), (.007, .008, .0026), Ry(s * .5)), .004)
    return sub(d, np.maximum(np.abs(P[..., 0]) - .0008, P[..., 2] - nose_c[2] - .006), .0025) + .0005 * noise(P, 900.) * .6
a, b, c = surf(nose, nose_c - (.045, .035, .048), nose_c + (.045, .04, .035), .0011); R.update(nose_v=F(fromH(a)), nose_f=b, nose_n=F(c @ HR_.T))
eyes = [fromH(EC * (s, 1, 1)) for s in (-1, 1)]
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
nh = int(NH * .27); nb = NH - nh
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
p = toH(hv); near_ = np.linalg.norm(hv - HC, axis=1); short = st(.02, .20, p[:, 1]); neck_ = lambda p: np.clip(st(-.01, -.13, p[:, 1]) + st(-.09, -.15, p[:, 2]) * st(.10, .02, p[:, 1]), 0, 1)                # where the head's velvet hands over to the coat of the body
w = (1 - R['head_bare']) ** 2 * (1 - .74 * neck_(p)) * (1 + 2.2 * short) * (1 + 1.3 * st(-.065, -.085, p[:, 2])) * st(.180, .200, (hv - NK) @ NU) + 1e-7
i, b = scatter(hv, hf, w, nh); P = (hv[hf[i]] * b[..., None]).sum(1); N = unit((hn[hf[i]] * b[..., None]).sum(1)); p = toH(P); bare = (R['head_bare'][hf[i]] * b).sum(1); k = (bare < .45) & (np.min([np.linalg.norm(p - EC * (s, 1, 1), axis=1) for s in (-1, 1)], axis=0) > .0165); P, N, p, bare = P[k], N[k], p[k], bare[k]
wl = lipway(p, N @ HR_); nearlip = st(.013, .003, np.abs(wl)) * st(.080, .105, p[:, 1]); Dh = np.stack([p[:, 0] * 2.2, -np.ones(len(p)) * .9 - 0 * p[:, 0], np.where(p[:, 2] < -.02, -.55, .10) * (1 - .8 * nearlip)], 1); eyeside = [np.linalg.norm(p - EC * (s, 1, 1), axis=1) for s in (-1, 1)]
for s_, e in zip((-1, 1), eyeside): k_ = st(.046, .020, e)[:, None]; o_ = p - EC * (s_, 1, 1); Dh = Dh * (1 - k_) + k_ * (unit(o_) * 1.3 + np.array([0, -.35, 0]))                     # the coat parts around the eyes
fr = st(.26, .23, p[:, 1]); Dh[:, 0] *= fr; Dh = unit(Dh) @ HR_.T; nk = st(.02, -.10, p[:, 1]) + st(-.09, -.15, p[:, 2]); Dh = unit(Dh * (1 - np.clip(nk, 0, 1))[:, None] + np.clip(nk, 0, 1)[:, None] * np.array([0, -.25, -1.]))
isear = np.maximum(st(.012, .002, ear(p.astype(F), 1)), st(.012, .002, ear(p.astype(F), -1))) * (p[:, 2] > .06); Lh = np.interp(p[:, 1], [-.12, -.02, .06, .12, .18, .26], [.056, .044, .027, .0135, .0085, .0056]); Lh = np.where((p[:, 2] < -.03) & (p[:, 1] < .08), np.maximum(Lh, .036), Lh); Lh = Lh * (1 - isear) + .019 * isear
for e in eyeside: Lh *= .12 + .88 * st(.017, .052, e) ** .9
Lh *= 1 - .74 * nearlip                                                                   # short beside the lips, so that no tuft falls across them
nn_ = neck_(p); Lh = Lh + (.064 - Lh) * nn_ * (1 - isear); Lh *= (1 - .55 * bare / .45 * .8) * (1 + .12 * np.clip(noise(P, 22.), -1.5, 1.5)); L_.append((P, N, Dh, Lh, 1 - nn_)); say('roots')
P, N, D, Ln = [np.concatenate([a[k] for a in L_]) for k in range(4)]; H = np.concatenate([a[4] for a in L_]); m = len(P)
T = unit(D - (D * N).sum(1, keepdims=True) * N); Bn = np.cross(N, T); swirl = .34 * noise(P, 6.)[:, None] + .22 * noise(P, 19., 3.)[:, None]; T = unit(T + swirl * Bn)                         # partings and whorls
lie = .62 - .16 * H * (1 + .25 * noise(P, 13., 9.)); d0 = unit(N * lie[:, None] + T * 1. + g.normal(0, .10, (m, 3))); under_ = g.random(m) < .34; Ln = Ln * np.where(under_, g.uniform(.45, .70, m), g.uniform(.80, 1.12, m)); u = np.linspace(0, 1, KN); grav = np.array([0, -.30, -1.])               # gravity and the wind of the ride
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
C = clump(C, 16, .25, .80, 1.1); C = clump(C, 110, .05, .55, 1.4); C = clump(C, 620, .0, .38, 1.7); fly = g.random(m) < .035; C[fly, 1:] += (g.normal(0, .006, (fly.sum(), 1, 3)) + N[fly][:, None] * .007) * u[None, 1:, None] ** 1.5
over = np.zeros(m, bool)
for s_ in (-1, 1):                                                                              # no strand may lie across an eye
    q = eyeframe(toH(C.reshape(-1, 3)), s_); over |= (((q[:, 0] / .0162) ** 2 + (q[:, 2] / .0128) ** 2 < 1) & (q[:, 1] > 0) & (q[:, 1] < .06)).reshape(m, KN)[:, 2:].any(1)
    q = toH(C.reshape(-1, 3)) - EC * (s_, 1, 1); over |= (((q[:, 0] / .0148) ** 2 + (q[:, 2] / .0128) ** 2 < 1) & (q[:, 1] > .004) & (q[:, 1] < .08)).reshape(m, KN)[:, 1:].any(1)          # nor in front of it when the bear faces the lens
say('over the eyes', over.sum()); C[over] = C[over][:, :1] + (C[over] - C[over][:, :1]) * .12
R['fur'] = C; R['fur_r'] = F(np.where(under_, .00019, .00028) * (1 - .30 * H) * g.uniform(.75, 1.25, m)); R['fur_h'] = F(np.concatenate([a[4] * 0 + (i == 1) for i, a in enumerate(L_)])); R['fur_u'] = under_
for s, (o, M) in FOOT.items(): R['foot' + s] = F(np.vstack([np.hstack([M * SK, o[:, None]]), [0, 0, 0, 1]]))
np.savez(OUT, **R); say('saved')
