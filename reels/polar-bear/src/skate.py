"""python skate.py OUT.npz    One inline skate built the way a real one is: liner, moulded shell, hinged cuff, laces, strap and ratchet buckle, milled frame, four wheels
with hubs, bearings and bolts. Metres at human size, y towards the toe, ground at z = 0. Parts are stored as part_v / part_f / part_n."""
import sys, time; from sdf import *
R = {}; T0 = time.time(); OUT = sys.argv[1]
def put(k, v, f, n=None): R[k + '_v'], R[k + '_f'] = F(v), np.int32(f); R[k + '_n'] = F(n) if n is not None else F(vnorm(v, f)); print(k, len(v), '%.0fs' % (time.time() - T0), flush=True)
def vnorm(v, f): w = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.zeros_like(v); [np.add.at(n, f[:, k], w) for k in range(3)]; return unit(n)
WY = np.array([-.118, -.036, .046, .128]); WR = .040; AX = .040; SOLE = .101
def oval(P, zs, a, b, cy, n=2.3):
    z = P[..., 2]; A, B, C = (np.interp(z, zs, q).astype(F) for q in (a, b, cy)); u, w = np.abs(P[..., 0]) / A, np.abs(P[..., 1] - C) / B; return ((u ** n + w ** n) ** (1 / n) - 1) * np.minimum(A, B)
def last(P):
    """The foot inside: toe box, instep, heel, ankle."""
    d = ell(P, (0, .112, .134), (.049, .074, .040)); d = su(d, ell(P, (.004, .070, .140), (.050, .070, .043)), .02); d = su(d, cone(P, (0, .085, .140), (0, -.050, .146), .044, .043), .02); d = su(d, cone(P, (0, .072, .168), (0, .012, .232), .031, .044), .035); d = su(d, oval(P, [.13, .19, .26, .34], [.043, .045, .049, .055], [.055, .055, .060, .066], [-.030, -.026, -.020, -.014]), .03); return d
def shell(P):
    z, y = P[..., 2], P[..., 1]; o = last(P) - .0045; d = np.maximum(o, SOLE - z); d = np.maximum(d, z - .232 - .30 * np.maximum(-y - .01, 0)); d = np.maximum(d, -(o + .0042))
    slot = np.maximum(np.abs(P[..., 0]) - (.0135 + .05 * np.maximum(z - .19, 0)), -(z - .155 - .0 * y)); slot = np.maximum(slot, .012 - y); slot = np.maximum(slot, np.hypot(np.maximum(y - .110, 0), P[..., 0]) - .0135 - 1. * (y < .110)); d = sub(d, slot - .001, .003)                      # open throat over the tongue
    line = np.abs(o + 0) * 0 + np.abs(z - (.122 + .012 * st(.05, .17, y))); d = d + .0011 * st(.0022, .0006, line)                                                                            # parting line of the mould
    for k in range(5): c = (.0, .150 - .011 * k, 0); d = d + .0010 * st(.0024, .0012, np.abs(y - (.154 - .010 * k) - .25 * (z - .15))) * st(.010, .004, np.abs(z - .150)) * (np.abs(P[..., 0]) > .024)      # vents
    return d
def cuff(P):
    z, y = P[..., 2], P[..., 1]; o = last(P) - .0105; top = .322 + .030 * st(.0, -.07, y); low = .196 + .030 * st(-.02, .05, y); d = np.maximum(o, z - top); d = np.maximum(d, low - z); d = np.maximum(d, -(o + .0048)); th = np.maximum(np.abs(P[..., 0]) - (.021 + .08 * np.maximum(z - .25, 0)), -(y - .0)); d = sub(d, th, .004)
    return d + .0012 * st(.0018, .0005, np.abs(z - low - .008))
def liner(P):
    z, y = P[..., 2], P[..., 1]; o = last(P) - .0025; d = np.maximum(o, z - .352 - .030 * st(.0, -.07, y)); d = np.maximum(d, .15 - z); roll = np.abs(o + .003) - .0085; d = su(d, ln(np.stack([np.maximum(np.abs(o + .002) - .004, 0), np.maximum(np.abs(z - .341 - .030 * st(.0, -.07, y)) - .008, 0)], -1)) - .0062, .006)
    d = np.maximum(d, -np.maximum(o + .012, .30 - z)); return d + .0007 * np.sin(z * 2 * np.pi / .012) * st(.24, .27, z) + .00025 * noise(P, 700.)
def tongue(P):
    y, z = P[..., 1], P[..., 2]; o = last(P) - .0065; d = np.maximum(o, np.abs(P[..., 0]) - .0225 - .06 * np.maximum(z - .2, 0)); d = np.maximum(d, -(o + .010)); d = np.maximum(d, .152 - z); d = np.maximum(d, z - .372); d = np.maximum(d, .004 - y); return d + .0006 * np.sin((z - y) * 2 * np.pi / .009) - .0018
def sole(P): y = P[..., 1]; w = np.interp(y, [-.11, -.06, 0, .09, .15, .19], [.030, .036, .030, .042, .036, .018]).astype(F); return np.maximum(oval(P, [.09, .11], [.0435, .0435], [.139, .139], [.037, .037], 2.9) + .0 * w, np.abs(P[..., 2] - .0975) - .0062) - .0012
def frame(P):
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; lo = .030 + .0 * y; prof = np.maximum(np.abs(y - .005) - (.158 - .55 * np.maximum(z - .045, 0)), np.maximum(z - .092, .029 - z)); prof = prof - .0
    for a in WY: prof = np.minimum(np.maximum(prof, .0), 9) * 0 + prof
    for a, b in zip(WY, WY[1:]): c = (a + b) / 2; prof = np.maximum(prof, -(np.hypot(y - c, (z - .024) * .9) - .0185))                                 # scallops and lightening windows
    side = np.maximum(np.abs(x - .0148) - .0014, prof - .0); boss = np.min(np.stack([np.hypot(y - a, z - AX) for a in WY], -1), -1); side = su(side, np.maximum(boss - .0095, np.abs(x - .0152) - .0024), .002); side = np.maximum(side, -(boss - .0042)); deck = rbox(P, (0, .005, .0905), (.0165, .128, .0022), .001); mount = np.minimum(rbox(P, (0, -.066, .0925), (.029, .030, .0026), .0012), rbox(P, (0, .098, .0925), (.031, .033, .0026), .0012)); return su(su(side, deck, .003), mount, .004)
for k, fn, lo, hi, h in (('shell', shell, (-.066, -.115, .094), (.066, .200, .275), .0014), ('cuff', cuff, (-.082, -.110, .188), (.082, .080, .362), .0014), ('liner', liner, (-.075, -.100, .148), (.075, .09, .400), .0016), ('tongue', tongue, (-.036, -.004, .148), (.036, .135, .378), .0013), ('sole', sole, (-.050, -.118, .088), (.050, .195, .106), .0014), ('frame', frame, (-.034, -.170, .024), (.034, .180, .098), .0010)): put(k, *surf(fn, lo, hi, h))
# ------------------------------------------------------------------ wheel: moulded urethane on a spoked hub; bearings and bolt heads
def lathe(p, n=72): p = np.asarray(p, float); a = np.arange(n) * 2 * np.pi / n; k = len(p); v = np.stack([np.repeat(p[:, 1, None], n, 1), p[:, 0, None] * np.cos(a), p[:, 0, None] * np.sin(a)], -1).reshape(-1, 3); i = np.arange(k)[:, None] * n; j = np.arange(n); nx = (np.arange(k)[:, None] + 1) % k * n; q = np.stack([i + j, i + (j + 1) % n, nx + (j + 1) % n, nx + j], -1).reshape(-1, 4); f = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); w = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); c = v[f].mean(1); r = np.hypot(c[:, 1], c[:, 2]); ctr = p.mean(0); out = np.stack([c[:, 0] - ctr[1], (r - ctr[0]) * c[:, 1] / r, (r - ctr[0]) * c[:, 2] / r], 1); return v, (f[:, ::-1] if (w * out).sum() < 0 else f)
t = np.linspace(-1, 1, 25); prof = [(.0265 + (WR - .0265) * (1 - np.abs(s) ** 2.6) ** (1 / 1.9), .0119 * s) for s in t]; prof += [(.0250, .0105), (.0242, .0085), (.0242, -.0085), (.0250, -.0105)]; put('tyre', *lathe(prof, 120))
def hub(P):
    x = np.abs(P[..., 0]); r = np.hypot(P[..., 1], P[..., 2]); a = np.arctan2(P[..., 2], P[..., 1]); d = np.maximum(np.abs(r - .0233) - .0017, x - .0090); d = np.minimum(d, np.maximum(np.abs(r - .0125) - .0017, x - .0092)); m = np.abs((a / (2 * np.pi) * 6) % 1 - .5) * 2 * np.pi / 6 * r; return su(d, np.maximum(np.maximum(m - .0019, np.abs(r - .0175) - .0062), x - .0066), .0012)
put('hub', *surf(hub, (-.011, -.027, -.027), (.011, .027, .027), .0007)); put('bearing', *lathe([(.0108, .0084), (.0108, -.0084), (.0092, -.0084), (.0092, .0084)], 48)); put('seal', *lathe([(.0093, .0080), (.0093, -.0080), (.0058, -.0080), (.0058, .0080)], 48))
def bolt(P): r = np.hypot(P[..., 1], P[..., 2]); x = np.abs(P[..., 0]); a = np.arctan2(P[..., 2], P[..., 1]); hexr = r * np.cos((a % (np.pi / 3)) - np.pi / 6); d = np.maximum(r - .0064 + .25 * np.maximum(x - .0185, 0), x - .0200); return np.maximum(d, -np.maximum(hexr - .0030, .0180 - x))
put('bolt', *surf(bolt, (-.0215, -.0075, -.0075), (.0215, .0075, .0075), .0005)); R['wy'], R['axle'] = F(WY), F(AX)
# ------------------------------------------------------------------ things that lie on the surface: laces, strap, ratchet
def onto(fn, p, off=0., it=14):
    p = np.array(p, F)
    for _ in range(it): p = p - grad(fn, p, .0008) * (fn(p) - off)[:, None]
    return p
def tube(p, r, n=10, sq=1.):
    p = np.asarray(p, float); T = unit(np.gradient(p, axis=0)); up = np.array([0, .6, .8]); A = unit(np.cross(T, up)); B = np.cross(T, A); a = np.arange(n) * 2 * np.pi / n; r = np.broadcast_to(r, len(p)); v = (p[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * A[:, None] + sq * np.sin(a)[None, :, None] * B[:, None])).reshape(-1, 3); i = np.arange(len(p) - 1)[:, None] * n; j = np.arange(n); q = np.stack([i + j, i + (j + 1) % n, i + n + (j + 1) % n, i + n + j], -1).reshape(-1, 4); return v, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
def join(L): o = 0; V, Q = [], []; [(V.append(v), Q.append(f + sum(len(a) for a in V[:-1]))) for v, f in L]; return np.concatenate(V), np.concatenate(Q)
both = lambda P: np.minimum(last(P) - .0092, 9.); ys = np.linspace(.118, .050, 6); zs = np.linspace(.178, .222, 6); hole = lambda i, s: np.array([s * (.0205 + .0010 * i), ys[i], zs[i]]); L = []; E_ = []
for i in range(6):
    E_ += [onto(both, [hole(i, s)], -.004)[0] for s in (-1, 1)]
    for s in (-1, 1):
        if i < 5: a, b = hole(i, s), hole(i + 1, -s); q = np.linspace(0, 1, 22)[:, None]; p = onto(both, a + (b - a) * q, .0) + 0; p += grad(both, p, .001) * (.0022 * np.sin(np.pi * q[:, 0]) * (1 if s > 0 else .35))[:, None]; L.append(tube(p, .0021, 8, .62))
a, b = hole(0, -1), hole(0, 1); L.append(tube(onto(both, a + (b - a) * np.linspace(0, 1, 14)[:, None], .0), .0021, 8, .62))
for s in (-1, 1): c = onto(both, [hole(5, -s)], .001)[0]; q = np.linspace(0, 1, 40); loop = np.stack([c[0] * (1 - q) + s * .030 * np.sin(q * np.pi) , c[1] + .012 * np.sin(q * np.pi) + .010 * q, c[2] - .020 * np.sin(q * np.pi * .9) - .012 * q], 1); L.append(tube(loop, .0021, 8, .62))
put('laces', *join(L)); rings = []
for e in E_: n = grad(both, F(e[None]), .001)[0]; x = unit(np.cross(n, (0, 0, 1.))); y = np.cross(n, x); a = np.linspace(0, 2 * np.pi, 25); rings.append(tube(e + n * .0012 + .0042 * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y), .0012, 8))
put('eyelets', *join(rings))
def band(fn, zf, a0, a1, w, th, off, n=90, k=7, cy=-.018):
    """A strap wrapped round fn at height zf(angle); angle 0 looks towards the toe."""
    a = np.linspace(a0, a1, n); s = np.linspace(-1, 1, k); rows = []
    for u in s: p = np.stack([.09 * np.sin(a), cy + .09 * np.cos(a), zf(a) + u * w / 2], 1); 
    out = []; inn = []
    for u in s:
        z = zf(a) + u * w / 2; lo, hi = np.full(n, .01), np.full(n, .13)
        for _ in range(22): m = (lo + hi) / 2; q = np.stack([m * np.sin(a), cy + m * np.cos(a), z], 1); s_ = fn(F(q)) - off < 0; lo = np.where(s_, m, lo); hi = np.where(s_, hi, m)
        e = th * (1 - .35 * abs(u) ** 6); inn.append(np.stack([lo * np.sin(a), cy + lo * np.cos(a), z], 1)); out.append(np.stack([(lo + e) * np.sin(a), cy + (lo + e) * np.cos(a), z], 1))
    ring = np.stack(out + inn[::-1], 1); K = ring.shape[1]; v = ring.reshape(-1, 3); i = np.arange(n - 1)[:, None] * K; j = np.arange(K); q = np.stack([i + j, i + (j + 1) % K, i + K + (j + 1) % K, i + K + j], -1).reshape(-1, 4); f = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); return v, f
of = lambda P: np.minimum(last(P) - .0108, 9.); hull = lambda P: oval(P, [.13, .19, .26, .36], [.0540, .0560, .0600, .0675], [.066, .066, .071, .078], [-.030, -.026, -.020, -.014])
z1 = lambda a: .305 + .004 * np.cos(a); put('strap', *band(hull, z1, -1.75, 1.75, .021, .0026, .0006, 120)); pw = lambda a: .305 + .004 * np.cos(a); put('teeth', *join([band(hull, z1, a, a + .022, .012, .0040, .0008, 3, 5) for a in np.arange(.15, 1.0, .045)])); put('buckle', *join([band(hull, z1, .62, 1.22, .027, .0075, .0010, 30), band(hull, lambda a: .305 + .004 * np.cos(a), .50, .66, .019, .0100, .0010, 10), band(hull, z1, 1.18, 1.34, .030, .0048, .0010, 10)]))
inst = lambda P: last(P) - .0095; q = np.linspace(-1, 1, 90); path = np.stack([.056 * np.sin(q * 2.1), .022 + .066 * np.cos(q * 2.1), .2165 + .010 * q ** 2], 1)
def ribbon(fn, path, w, th, off, k=7):
    c = onto(fn, path, off); T = unit(np.gradient(c, axis=0)); N = grad(fn, F(c), .001); S = unit(np.cross(T, N)); s = np.linspace(-1, 1, k); o = np.stack([onto(fn, c + S * u * w / 2, off + th * (1 - .4 * abs(u) ** 6)) for u in s], 1); i_ = np.stack([onto(fn, c + S * u * w / 2, off - .0004) for u in s[::-1]], 1); ring = np.concatenate([o, i_], 1); n, K = ring.shape[:2]; v = ring.reshape(-1, 3); i = np.arange(n - 1)[:, None] * K; j = np.arange(K); q = np.stack([i + j, i + (j + 1) % K, i + K + (j + 1) % K, i + K + j], -1).reshape(-1, 4); return v, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
put('velcro', *ribbon(inst, path, .024, .0030, .0040)); 
def pivot(P): r = np.hypot(P[..., 1] + .022, P[..., 2] - .212); x = np.abs(P[..., 0]); d = np.maximum(r - .0115, np.abs(x - .056) - .0050); return np.maximum(d, -np.maximum(np.abs(P[..., 1] + .022 + (P[..., 2] - .212) * .3) - .0013, .0592 - x))
put('pivot', *surf(pivot, (-.064, -.036, .198), (.064, -.008, .226), .0009)); np.savez(OUT, **R)
