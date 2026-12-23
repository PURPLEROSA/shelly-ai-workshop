"""python people.py OUTDIR
The crowd: each body is one distance field evaluated in its pose, clothes and all, then meshed. Walk cycles in 16 phases, a run cycle, and standing, sitting, lying figures."""
import sys, os, numpy as np
sys.argv = sys.argv[:2]; from skimage.measure import marching_cubes
F = np.float32; OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
def ln(v): return np.sqrt((v * v).sum(-1))
def cone(P, a, b, r1, r2): a, b = F(a), F(b); ab = b - a; h = np.clip(((P - a) @ ab) / (ab @ ab + 1e-9), 0, 1); return ln(P - a - h[..., None] * ab) - (r1 + (r2 - r1) * h)
def ell(P, c, r, R=None): q = P - F(c); q = q if R is None else q @ F(R); q = q / F(r); k0 = ln(q); k1 = ln(q / F(r)) + 1e-9; return k0 * (k0 - 1) / k1
def su(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-9)
def ik(p, q, l1, l2, pole):
    d = q - p; r = min(np.linalg.norm(d), l1 + l2 - .002); u = unit(d); q = p + u * r; a = (l1 * l1 - l2 * l2 + r * r) / (2 * r); h = np.sqrt(max(l1 * l1 - a * a, 0)); pole = np.asarray(pole, float); return p + u * a + unit(pole - u * (u @ pole)) * h, q
SKIN, TOP, PANT, SHOE, HAIR, BAG = range(6)
def figure(kind, pose, h=.0095):
    """kind: dict(sex, top, pants, hair, w, H). pose: dict(pel, lean, feet, hands, look, yaw). y is forward."""
    s = kind.get('H', 1.72) / 1.72; w = kind.get('w', 1.); m = kind['sex'] == 'm'; pel = np.array(pose.get('pel', (0, 0, .93)), float); lean = pose.get('lean', .03); tw = pose.get('tw', 0.); up = unit([0, np.sin(lean), np.cos(lean)]); fw = np.cross([1., 0, 0], up) * 1.; X = np.array([np.cos(tw), np.sin(tw), 0]); X = unit(X - up * (X @ up)); fw = np.cross(up, X)
    ch = pel + up * .33; nk = pel + up * .535; hd = nk + unit(up + np.array([0, .0, .5])) * .155 + fw * .012; sh = (.185 if m else .160) * (w ** .5); parts = []
    P = lambda f, c, k=.02: parts.append((f, c, k)); R = np.stack([X, fw, up], 1)
    wa = .118 if m else .100; P(lambda q: ell(q, pel + up * .03, ((.155 if m else .165) * w, .112 * w, .12), R), PANT, .05); P(lambda q: cone(q, pel + up * .06, ch, wa * w, (.132 if m else .112) * w), TOP, .05); P(lambda q: ell(q, ch + up * .06, ((.170 if m else .142) * w, .108 * w, .16), R), TOP, .05)
    if not m: P(lambda q: np.minimum(ell(q, ch + X * .062 + fw * .070 + up * .02, (.055, .05, .052), R), ell(q, ch - X * .062 + fw * .070 + up * .02, (.055, .05, .052), R)), TOP, .03)
    P(lambda q: cone(q, nk - up * .05, hd - up * .05, .052, .046), SKIN, .02); P(lambda q: ell(q, hd + up * .028 - fw * .010, (.073, .092, .092), R), SKIN, .02); P(lambda q: ell(q, hd - up * .030 + fw * .020, (.056, .066, .075), R), SKIN, .02); P(lambda q: cone(q, hd + fw * .078 + up * .006, hd + fw * .098 - up * .024, .008, .012), SKIN, .008)
    hr = kind.get('hair', 'short')
    if hr != 'none': P(lambda q: np.maximum(ell(q, hd + up * .040 - fw * .018, (.080, .098, .094), R), -((q - F(hd)) @ F(up) * .8 - (q - F(hd)) @ F(fw) * .75 + .012)), HAIR, .006)
    if hr == 'long': P(lambda q: cone(q, hd - fw * .060 + up * .02, hd - fw * .105 - up * .26, .070, .045), HAIR, .02)
    if hr == 'bun': P(lambda q: ell(q, hd - fw * .085 + up * .075, (.036, .036, .034)), HAIR, .01)
    if hr == 'cap': P(lambda q: np.maximum(ell(q, hd + up * .048, (.083, .100, .078), R), -((q - F(hd)) @ F(up) - .030)), HAIR, .004); P(lambda q: ell(q, hd + fw * .115 + up * .040, (.060, .055, .008), R), HAIR, .006)
    pt, tp = kind.get('pants', 'long'), kind.get('top', 'tee')
    for i, sx in enumerate((1, -1)):
        hp = pel + X * sx * .088 - up * .01; f = np.array(pose['feet'][i], float); an = np.array([f[0], f[1], f[2] + .085]); kn, an = ik(hp, an, .43, .42, pose.get('kpole', (sx * .12, 1, .1))); fy = f[3] if len(f) > 3 else 0.; fp = f[4] if len(f) > 4 else 0.; fd = np.array([-np.sin(fy) * np.cos(fp), np.cos(fy) * np.cos(fp), np.sin(fp)]); lo = PANT if pt in ('long',) else SKIN; e = .010 if pt == 'long' else 0
        P(lambda q, a=hp, b=kn: cone(q, a, b, .088 * w ** .5, .056 + e), PANT if pt != 'brief' else SKIN, .03); P(lambda q, a=kn, b=an: cone(q, a, b, .054 + e, .038 + 1.4 * e), lo, .02)
        if pt in ('short', 'skirt'): P(lambda q, a=hp, b=hp + (kn - hp) * .72: cone(q, a, b, .098 * w ** .5, .086), PANT, .02)
        P(lambda q, a=an - np.array([0, 0, .035]) - fd * .045, b=an - np.array([0, 0, .045]) + fd * .125: cone(q, a, b, .040, .036), SHOE, .012)
        so = nk - up * .075 + X * sx * sh; ha = np.array(pose['hands'][i], float); ha = so + R @ ha; el, ha = ik(so, ha, .285, .255, R @ np.array(pose.get('epole', (sx * .5, -1, -.4)))); sl = TOP if tp in ('long', 'jacket') else SKIN; t_ = .008 if tp in ('long', 'jacket') else 0; P(lambda q, a=so, b=el: cone(q, a, b, (.050 if m else .041) * w ** .5 + t_, .034 + t_), sl, .025); P(lambda q, a=el, b=ha: cone(q, a, b, .034 + t_, .023 + t_), sl, .015)
        if tp in ('tee',): P(lambda q, a=so, b=so + (el - so) * .62: cone(q, a, b, .058, .052), TOP, .02)
        d = unit(ha - el); P(lambda q, a=ha + d * .02, b=ha + d * .085: cone(q, a, b, .024, .019), SKIN, .012); P(lambda q, a=ha + d * .03, b=ha + d * .055 + fw * .035: cone(q, a, b, .011, .009), SKIN, .01)
    if kind.get('bag'): cb = pel + X * .20 + up * .02; P(lambda q: ell(q, cb, (.05, .13, .12), R), BAG, .004); P(lambda q: cone(q, cb + up * .1, nk - X * .10 - up * .03 + fw * .10, .008, .008), BAG, .004)
    if kind.get('pack'): P(lambda q: ell(q, ch - fw * .16 + up * .02, (.13, .08, .20), R), BAG, .006)
    J = np.array([pel, hd, nk] + [np.array(f[:3]) for f in pose['feet']] + [nk + R @ np.array(k) for k in pose['hands']] + ([] if 'extra' not in pose else pose['extra'])); lo = J.min(0) - .32; hi = J.max(0) + .32; lo[2] = min(lo[2], -.02); n = np.ceil((hi - lo) / h).astype(int) + 1; ax = [lo[k] + h * np.arange(n[k]) for k in range(3)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype(F); D = None
    for f_, _c, k_ in parts: e_ = f_(G); D = e_ if D is None else su(D, e_, k_)
    wv = F(.0035) * np.sin(G[..., 2] * 60 + G[..., 0] * 40); v, f, _, _ = marching_cubes(D, 0, spacing=(h,) * 3); v = (v + lo).astype(F); f = f[:, ::-1]; E = np.stack([q(v[None])[0] + (-.004 if c in (TOP, PANT, HAIR, BAG, SHOE) else 0) for q, c, _ in parts]); reg = np.array([c for _, c, _ in parts])[E.argmin(0)]
    cen = v[f].mean(1); nn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); 
    if (nn * (cen - v.mean(0))).sum(1).mean() < 0: f = f[:, ::-1]
    h2 = (v - F(hd)); face = np.zeros(len(v), F); loc = h2 @ F(R)
    for sx in (-1, 1): face = np.maximum(face, np.exp(-(((loc[:, 0] - sx * .030) / .010) ** 2 + ((loc[:, 2] - .010) / .006) ** 2)) * (loc[:, 1] > .05))
    lip = np.exp(-((loc[:, 0] / .020) ** 2 + ((loc[:, 2] + .048) / .006) ** 2)) * (loc[:, 1] > .05); return v * s, f, reg.astype(F), face, lip
K = dict(dude=dict(sex='m', top='tee', pants='short', hair='cap', w=1.05, H=1.80), girl=dict(sex='f', top='tank', pants='short', hair='long', bag=1, H=1.67), surfer=dict(sex='m', top='none', pants='short', hair='short', H=1.83), tourist=dict(sex='m', top='tee', pants='long', hair='short', w=1.22, H=1.76, pack=1), lady=dict(sex='f', top='long', pants='long', hair='bun', w=1.08, H=1.66), bikini=dict(sex='f', top='tank', pants='brief', hair='long', H=1.70))
def walk(p, run=False):
    F_ = []; Hn = []; A = .30 if not run else .46
    for i, o in enumerate((0., .5)):
        q = (p + o) % 1.; st = .62 if not run else .40; sx = 1 - 2 * i
        if q < st: u = q / st; y = A * (1 - 2 * u) ; z = 0. if u < .7 else (u - .7) / .3 * (.05 if not run else .10); pit = .25 * max(0, 1 - u * 8) - .75 * max(0, (u - .7) / .3)
        else: u = (q - st) / (1 - st); y = -A + 2 * A * (u * u * (3 - 2 * u)); z = (.05 if not run else .10) * (1 - u) + (.10 if not run else .34) * np.sin(np.pi * u) ** 1.2; pit = -.75 * (1 - u) + .25 * u
        F_.append((sx * .075, y, z, 0., pit)); a = np.cos(2 * np.pi * (p + o) + np.pi) * (.24 if not run else .30); Hn.append((sx * (.07 if not run else .04), a + (.05 if not run else .14), -.50 if not run else -.20 + .10 * np.sign(a) * abs(a) / .3))
    b = np.cos(4 * np.pi * p) * (.012 if not run else .035); return dict(pel=(0, 0, .905 - b + (.02 if run else 0)), lean=.05 if not run else .16, feet=F_, hands=Hn, tw=.12 * np.cos(2 * np.pi * p))
ST = dict(phone=dict(feet=[(.12, .02, 0, -.2), (-.11, -.03, 0, .3)], hands=[(-.06, .30, -.13), (.02, .10, -.50)], lean=.04, epole=(.6, -.6, -.7)), talk=dict(feet=[(.14, .05, 0, -.3), (-.13, 0, 0, .3)], hands=[(.12, .34, -.18), (-.16, .26, -.30)]), stand=dict(feet=[(.10, 0, 0, -.25), (-.12, .06, 0, .35)], hands=[(.07, .02, -.51), (-.10, .10, -.42)]), cheer=dict(feet=[(.18, 0, 0, -.2), (-.18, 0, 0, .2)], hands=[(.16, .10, .48), (-.20, .08, .46)]),
          sit=dict(pel=(0, 0, .52), feet=[(.12, .46, 0), (-.11, .40, 0)], hands=[(.06, .34, -.30), (-.05, .36, -.28)], lean=-.08), shoot=dict(pel=(0, 0, 1.10), feet=[(.10, -.02, .14, 0, -.5), (-.10, -.10, .20, 0, -.6)], hands=[(.02, .24, .46), (-.10, .20, .40)], lean=.02), guard=dict(pel=(0, -.05, .80), feet=[(.30, 0, 0, -.5), (-.30, .06, 0, .5)], hands=[(.36, .22, .05), (-.38, .20, .02)], lean=.25), push=dict(feet=[(.09, .20, 0), (-.09, -.18, .02, 0, -.3)], hands=[(.05, .42, -.30), (-.05, .42, -.30)], lean=.10), scan=dict(feet=[(.10, 0, 0), (-.10, 0, 0)], hands=[(.10, .36, -.30), (-.12, .34, -.32)], lean=.14))
if __name__ == '__main__':
    R = {}; from concurrent.futures import ProcessPoolExecutor
    jobs = [(f'{k}_w{i:02d}', K[k], walk(i / 16)) for k in ('dude', 'girl', 'tourist', 'lady', 'surfer') for i in range(16)] + [(f'run_w{i:02d}', dict(sex='f', top='tank', pants='long', hair='long', H=1.70), walk(i / 16, True)) for i in range(16)]
    jobs += [(f'{k}_{p}', K[k], ST[p]) for k, p in (('dude', 'phone'), ('girl', 'phone'), ('girl', 'talk'), ('tourist', 'talk'), ('tourist', 'stand'), ('lady', 'stand'), ('lady', 'talk'), ('surfer', 'stand'), ('dude', 'cheer'), ('girl', 'cheer'), ('bikini', 'stand'), ('bikini', 'cheer'), ('girl', 'sit'), ('lady', 'sit'), ('dude', 'sit'), ('tourist', 'sit'), ('surfer', 'shoot'), ('dude', 'guard'), ('surfer', 'guard'), ('lady', 'push'), ('dude', 'push'), ('tourist', 'push'), ('lady', 'scan'), ('girl', 'scan'))]
    with ProcessPoolExecutor(4) as ex:
        for (n, _, _), (v, f, reg, face, lip) in zip(jobs, ex.map(figure, [j[1] for j in jobs], [j[2] for j in jobs])): R[n + '_v'], R[n + '_f'], R[n + '_r'], R[n + '_e'], R[n + '_l'] = v, f.astype(np.int32), reg, face, lip
    np.savez(OUT + '/people.npz', **R, names=np.array([j[0] for j in jobs])); print(len(jobs), 'figures', sum(len(R[j[0] + '_v']) for j in jobs), 'verts')
