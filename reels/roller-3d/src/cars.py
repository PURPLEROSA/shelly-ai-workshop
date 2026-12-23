"""Vehicles. The everyday sedan comes from logan-view (MIT); the 80s sedan, the police cruiser, pickup, school bus and taco truck are built here. All face +y."""
from bl import *; import sys
sys.path.insert(0, os.path.join(os.path.dirname(SRC), 'vendor', 'logan'))
def P(name, col, rough=.5, metal=0., var=0., **k):
    m, t = material(name)
    if t:
        c = (*col, 1)
        if var: n = t.noise(t.ob(), 6, 5, .65); c = t.mix(n, tuple(v * (1 - var) for v in col), tuple(min(1, v * (1 + var)) for v in col))
        t.out(t.pbr(c, rough, metal, **k))
    return m
def paint(name, col, flake=0., rough=.26):
    """Two layers under a clear coat, optionally with metal flake that sparkles."""
    m, t = material(name)
    if t:
        ob = t.ob(); d = t.mul(t.rng(t.noise(ob, 9, 5, .7), .45, .75), .10); c = t.mix(t.mul(d, .35 if max(col) < .05 else 1.), (*col, 1), (.30, .26, .22, 1)); k = {'Coat Weight': 1., 'Coat Roughness': .035}
        if flake: f = t.n('ShaderNodeTexVoronoi', {'Vector': ob, 'Scale': 1500.}); lw = t.n('ShaderNodeLayerWeight', {'Blend': .35}).outputs['Facing']; c = t.mix(lw, c, tuple(v * .35 for v in col)); k['Normal'] = t.n('ShaderNodeNormalMap', {'Strength': .22, 'Color': f.outputs['Color']}, space='OBJECT').outputs[0]
        t.out(t.pbr(c, rough, flake, **k))
    return m
def emit(name, col, e, base=None, rough=.3): return P(name, base or tuple(min(1, v) for v in col), rough, **{'Emission Color': (*col, 1), 'Emission Strength': e})
def glass(): return P('carglass', (.012, .015, .017), .03, **{'Specular IOR Level': .9})
def decal(S, tex, a, b, c, d): S.quad(a, b, c, d, tex, uv=np.array([(0, 0), (1, 0), (1, 1), (0, 1)]))
def picmat(f, rough=.4, e=0.):
    m, t = material('pic_' + f)
    if t: c = t.img(f + '.png', t.uv()); t.out(t.pbr(c, rough, **({'Emission Color': c, 'Emission Strength': e} if e else {})))
    return m
def body(S, x, half, belt, low, prof, mat='paint', arches=(), n=61, r=.44, axle=.33):
    """Lofted lower body: stations along y, a closed cross-section, wheel arches pushed in."""
    y = np.linspace(x[0], x[-1], n); H, Bt, Lo = np.interp(y, x, half), np.interp(y, x, belt), np.interp(y, x, low); prof = np.array(prof); k = len(prof); V = np.stack([H[:, None] * prof[None, :, 0], np.repeat(y[:, None], k, 1), Lo[:, None] + (Bt - Lo)[:, None] * prof[None, :, 1]], -1)
    for wy in arches: d = np.hypot(V[..., 1] - wy, V[..., 2] - axle); q = (d < r) & (np.abs(V[..., 0]) > .55); V[..., 0] = np.where(q, np.sign(V[..., 0]) * .66, V[..., 0])
    i = np.arange(n - 1)[:, None] * k; j = np.arange(k); F = np.stack([i + j, i + (j + 1) % k, i + k + (j + 1) % k, i + k + j], -1).reshape(-1, 4); S.add(V.reshape(-1, 3), F[:, ::-1], mat, True); S.add(V[0], np.arange(k)[None], mat); S.add(V[-1], np.arange(k)[None, ::-1], mat); return lambda q: np.interp(q, y, Bt), lambda q: np.interp(q, y, H)
def house(S, st_, roofz, mat='paint', wr=.70):
    """Greenhouse: (y, z) of windscreen foot, roof front, roof back, back-window foot; glass all round, pillars and roof in paint."""
    (y0, z0), (y1, z1), (y2, z2), (y3, z3) = st_; wb = .80; q = lambda y, z, w: [(-w, y, z), (w, y, z)]; a, b = q(y0, z0, wb), q(y1, z1 - .03, wr); c, d = q(y2, z2 - .03, wr), q(y3, z3, wb); S.quad(a[1], a[0], b[0], b[1], 'glass'); S.quad(d[0], d[1], c[1], c[0], 'glass')
    for s in (0, 1): sx = (-1, 1)[s]; f = [(sx * wb, y0, z0), (sx * wr, y1, z1 - .03), (sx * wr, y2, z2 - .03), (sx * wb, y3, z3)]; S.quad(*(f if s else f[::-1]), 'glass'); [S.tube((sx * (wb + .005), ya, za), (sx * (wr + .004), yb, zb - .02), .030, mat, 8) for ya, za, yb, zb in ((y0, z0, y1, z1), (y3, z3, y2, z2))]; ym = (y1 + y2) / 2 - .05; S.tube((sx * (wb + .003), ym, (z0 + z3) / 2 - .01), (sx * (wr + .003), ym, z1 - .02), .032, 'trim', 8)
    v, f = bevel_box(2 * wr + .06, abs(y1 - y2) + .10, .075, .034, 3); S.add(v + (0, (y1 + y2) / 2, (z1 + z2) / 2), f, mat, True)
def wheels(S, ys, hw=.79, r=.33, style='alloy'):
    for sx in (-1, 1):
        for y in ys:
            c = np.array([sx * hw, y, r]); A = np.array([[0, 0, sx], [0, 1, 0], [1, 0, 0]], float); T, f = lathe([(r * .62, -.10), (r * .90, -.105), (r, -.075), (r, .075), (r * .90, .105), (r * .66, .100)], 36, False); S.add(T @ A.T + c, [f[0] if sx < 0 else f[0][:, ::-1]], 'tyre', True); R, f = lathe([(r * .66, .100), (r * .60, .070), (r * .20, .055), (.001, .062)], 36, False); S.add(R @ A.T + c, [f[0] if sx < 0 else f[0][:, ::-1]], 'rim' if style == 'steel' else 'dark', True)
            for k in range(10 if style != 'steel' else 5): a = 2 * np.pi * k / (10 if style != 'steel' else 5); d = np.array([0, np.cos(a), np.sin(a)]); S.tube(c + d * r * .12 + (sx * .078, 0, 0), c + d * r * .63 + (sx * .088, 0, 0), .013 if style != 'steel' else .02, 'rim', 6)
            S.tube(c + (sx * .06, 0, 0), c + (sx * .10, 0, 0), .045, 'rim', 14)
BOX = [(-.90, 0), (-1, .10), (-1.005, .45), (-1, .55), (-1, .86), (-.965, .97), (-.90, 1.), (-.5, 1.012), (0, 1.018), (.5, 1.012), (.90, 1.), (.965, .97), (1, .86), (1, .55), (1.005, .45), (1, .10), (.90, 0)]
def sedan80():
    """Metallic purple, square-shouldered, pop-up era: the car from the reference photo, repainted."""
    S = Soup(); L = 2.24; bl, hf = body(S, [-L, -2.1, -1.1, .75, 1.9, L], [.80, .85, .865, .865, .85, .80], [.86, .90, .92, .92, .84, .76], [.36, .24, .22, .22, .24, .34], BOX, arches=(-1.36, 1.38)); house(S, [(.86, .915), (.22, 1.36), (-.86, 1.36), (-1.50, .915)], 1.36); wheels(S, (-1.36, 1.38)); 
    for y0, y1, z0, z1 in ((L - .02, L + .10, .40, .56), (-L - .10, -L + .02, .42, .58)): v, f = bevel_box(1.72, y1 - y0, z1 - z0, .03, 3); S.add(v + (0, (y0 + y1) / 2, (z0 + z1) / 2), f, 'trim', True)
    v, f = bevel_box(1.60, .10, .10, .02); S.add(v + (0, L + .02, .27), f, 'paint'); S.box(-.36, .36, L - .01, L + .03, .60, .735, 'dark'); [S.box(-.35, .35, L + .025, L + .04, z, z + .012, 'chrome') for z in np.arange(.615, .73, .026)]
    for sx in (-1, 1):
        S.box(sx * .40, sx * .64, L - .01, L + .035, .60, .735, 'head', .008); S.box(sx * .655, sx * .80, L - .02, L + .03, .60, .735, 'amber', .008); S.box(sx * .30, sx * .80, -L - .03, -L + .01, .66, .80, 'tail', .008); S.box(sx * .845, sx * .872, L - .5, L - .30, .56, .61, 'amber'); S.box(sx * .87, sx * 1.04, .52, .64, .93, 1.03, 'paint', .02)
        for z, m in ((.565, 'pin1'), (.590, 'pin2')): S.box(sx * .868, sx * .8735, -2.02, 1.98, z, z + .013, m)
        for y in (.80, -.12, -1.02): S.box(sx * .864, sx * .870, y, y + .008, .30, .90, 'dark')
        for y in (.0, -.95): S.box(sx * .868, sx * .885, y - .02, y + .12, .80, .825, 'chrome', .005)
    decal(S, 'plate', (.17, -L - .105, .43), (-.17, -L - .105, .43), (-.17, -L - .105, .56), (.17, -L - .105, .56)); return S
def cruiser():
    """Black-and-white with a light bar. Its tail is what she holds on to, so the tail is built closely."""
    S = Soup(); L = 2.42; bl, hf = body(S, [-L, -2.25, -1.2, .9, 2.1, L], [.86, .91, .935, .935, .90, .82], [.985, 1.02, 1.03, 1.00, .90, .80], [.40, .27, .23, .23, .26, .36], BOX, arches=(-1.46, 1.46), r=.46, axle=.35); house(S, [(1.02, .99), (.36, 1.44), (-.82, 1.45), (-1.50, 1.02)], 1.45, 'paint', .72); wheels(S, (-1.46, 1.46), .84, .35, 'steel')
    for sx in (-1, 1):
        S.box(sx * .925, sx * .9415, -.98, .92, .34, .985, 'white', .004); [S.box(sx * .940, sx * .9435, y, y + .010, .34, .99, 'dark') for y in (.92, -.05, -.98)]; q = [(sx * .944, y, z) for y, z in ((-.66, .60), (.66, .60), (.66, .84), (-.66, .84))]; q = q if sx > 0 else [q[1], q[0], q[3], q[2]]; decal(S, 'police', *q); [S.box(sx * .94, sx * .958, y, y + .14, .90, .925, 'chrome', .005) for y in (.0, -.90)]; S.box(sx * .94, sx * 1.10, .62, .76, 1.0, 1.12, 'paint', .02); S.tube((sx * .86, .84, 1.05), (sx * .93, .98, 1.09), .055, 'chrome', 14)
        S.box(sx * .44, sx * .87, -L - .035, -L + .02, .70, .90, 'tail', .015); S.box(sx * .40, sx * .50, -L - .038, -L + .02, .74, .86, 'head', .01); S.box(sx * .42, sx * .80, L - .05, L + .02, .60, .76, 'head', .02); S.tube((sx * .52, -L + .12, .30), (sx * .52, -L - .06, .29), .035, 'chrome', 14); [S.tube((sx * .30, L + .10, z), (sx * .30, L + .06, .72), .025, 'trim') for z in (.36,)]
    for y0, y1, z0, z1, m in ((-L - .12, -L + .02, .42, .62, 'paint'), (L - .02, L + .10, .38, .58, 'paint')): v, f = bevel_box(1.80, y1 - y0, z1 - z0, .045, 3); S.add(v + (0, (y0 + y1) / 2, (z0 + z1) / 2), f, m, True)
    S.box(-.90, .90, -L - .128, -L - .10, .50, .535, 'trim'); v, f = bevel_box(1.62, .86, .030, .014, 2); S.add(v + (0, -L + .47, 1.025), f, 'paint', True); S.box(-.30, .30, -L - .012, -L + .01, .92, .955, 'chrome', .005); S.box(-.36, .36, L, L + .03, .62, .74, 'dark'); S.tube((-.34, L + .14, .50), (.34, L + .14, .50), .028, 'trim'); S.tube((-.34, L + .14, .74), (.34, L + .14, .74), .028, 'trim')
    decal(S, 'plate', (.17, -L - .022, .70), (-.17, -L - .022, .70), (-.17, -L - .022, .84), (.17, -L - .022, .84)); q = [(.42, -1.47, 1.045), (-.42, -1.47, 1.045)]; decal(S, 'police', (.36, -L - .124, .545), (-.36, -L - .124, .545), (-.36, -L - .124, .61), (.36, -L - .124, .61))
    v, f = bevel_box(1.22, .30, .05, .02, 2); S.add(v + (0, -.16, 1.515), f, 'trim')
    for i, x in enumerate(np.linspace(-.52, .52, 6)): v, f = bevel_box(.185, .27, .095, .03, 3); S.add(v + (x, -.16, 1.575), f, 'bar%s' % ('R' if i < 3 else 'B'), True)
    S.tube((.35, -1.2, 1.2), (.35, -1.35, 1.95), .006, 'dark', 5); return S
def pickup():
    S = Soup(); L = 2.75; bl, hf = body(S, [-L, -2.6, -.6, 1.0, 2.4, L], [.90, .95, .97, .97, .95, .88], [1.08, 1.10, 1.10, 1.10, 1.04, .92], [.52, .42, .40, .40, .42, .50], BOX, arches=(-1.72, 1.72), r=.52, axle=.40); house(S, [(1.10, 1.08), (.52, 1.72), (-.50, 1.72), (-.62, 1.09)], 1.72, 'paint', .76); wheels(S, (-1.72, 1.72), .86, .40); S.box(-.80, .80, -2.62, -.72, 1.085, 1.112, 'dark')
    for sx in (-1, 1): S.box(sx * .60, sx * .88, L - .03, L + .03, .72, .90, 'head', .02); S.box(sx * .78, sx * .93, -L - .03, -L + .02, .72, 1.00, 'tail', .01); S.box(sx * .96, sx * 1.14, .75, .90, 1.10, 1.28, 'trim', .02)
    for y0, y1 in ((L, L + .12), (-L - .14, -L)): S.box(-.92, .92, y0, y1, .52, .68, 'chrome', .03)
    S.box(-.52, .52, L, L + .04, .72, .90, 'dark'); decal(S, 'plate', (.16, -L - .145, .54), (-.16, -L - .145, .54), (-.16, -L - .145, .66), (.16, -L - .145, .66)); return S
def bus():
    S = Soup(); v, f = bevel_box(2.44, 9.0, 2.35, .16, 4); S.add(v + (0, -.9, 1.85), f, 'busy', True); v, f = bevel_box(2.0, 1.9, 1.05, .16, 4); S.add(v + (0, 4.3, 1.12), f, 'busy', True); S.quad((1.08, 3.62, 1.78), (-1.08, 3.62, 1.78), (-1.05, 3.55, 2.75), (1.05, 3.55, 2.75), 'glass')
    for sx in (-1, 1):
        for z in (.98, 1.42): S.box(sx * 1.215, sx * 1.232, -5.3, 3.5, z, z + .07, 'dark')
        for y in np.arange(-5.0, 2.8, .86): S.box(sx * 1.21, sx * 1.228, y, y + .70, 1.90, 2.62, 'glass', .02); S.box(sx * 1.205, sx * 1.24, y - .03, y + .73, 2.24, 2.27, 'dark')
        S.box(sx * .62, sx * .92, 5.22, 5.28, .92, 1.16, 'head', .03); S.box(sx * .70, sx * .95, 3.50, 3.60, 2.86, 3.02, 'amber', .02)
    wheels(S, (-3.4, 4.0), 1.08, .50); S.box(-1.1, 1.1, 5.24, 5.40, .50, .74, 'dark', .03); S.box(-1.2, 1.2, -5.52, -5.40, .50, .74, 'dark', .03); return S
def taco():
    S = Soup(); v, f = bevel_box(2.30, 5.6, 2.55, .08, 3); S.add(v + (0, -.6, 1.80), f, 'teal', True); v, f = bevel_box(2.1, 1.5, 1.7, .16, 4); S.add(v + (0, 2.85, 1.30), f, 'teal', True); S.quad((.95, 3.58, 1.40), (-.95, 3.58, 1.40), (-.90, 3.30, 2.08), (.90, 3.30, 2.08), 'glass'); S.box(1.14, 1.165, -2.6, 1.2, 1.55, 2.55, 'warmin'); S.box(1.14, 1.46, -2.7, 1.3, 1.46, 1.52, 'chrome', .01); S.box(1.15, 2.35, -2.8, 1.4, 2.62, 2.66, 'pinkaw')
    [S.tube((2.3, y, 2.62), (1.17, y, 2.0), .012, 'chrome', 6) for y in (-2.7, 1.3)]; wheels(S, (-2.2, 2.6), 1.0, .42)
    for sx in (-1, 1): q = [(sx * 1.156, y, z) for y, z in (((-2.9, 1.0), (1.7, 1.0), (1.7, 2.3), (-2.9, 2.3)) if sx < 0 else ((-2.9, 2.72), (1.7, 2.72), (1.7, 3.05), (-2.9, 3.05)))]; q = q if sx > 0 else [q[1], q[0], q[3], q[2]]; decal(S, 'tacos', *q); S.box(sx * .62, sx * .90, 3.58, 3.63, .86, 1.06, 'head', .02)
    return S
COL = dict(red=(.42, .018, .014), silver=(.50, .50, .51), white=(.76, .75, .72), blue=(.025, .075, .24), black=(.012, .012, .014), sand=(.46, .38, .28), green=(.04, .13, .09), orange=(.62, .20, .02))
def mats(n):
    base = dict(glass=glass, tyre=lambda: P('tyre', (.017, .017, .018), .85, var=.3), trim=lambda: P('trimblack', (.022, .022, .024), .55), dark=lambda: P('cardark', (.008, .008, .009), .5), rim=lambda: P('rim', (.60, .60, .62), .22, 1.), chrome=lambda: P('chrome', (.70, .70, .72), .12, 1.), head=lambda: emit('headlamp', (1., .90, .70), 1.6, (.8, .8, .78), .1), tail=lambda: emit('taillamp', (1., .02, .010), .55, (.30, .008, .007), .18), amber=lambda: emit('amber', (1., .36, .03), .7, (.6, .20, .02), .2), white=lambda: paint('pwhite', (.80, .79, .77)), busy=lambda: paint('pbus', (.80, .42, .012)), teal=lambda: paint('pteal', (.03, .36, .36)), pinkaw=lambda: P('pinkaw', (.75, .10, .28), .8), warmin=lambda: emit('warmin', (1., .66, .34), 2.0, (.5, .4, .3)), pin1=lambda: emit('pin1', (.05, .75, .75), .15), pin2=lambda: emit('pin2', (.95, .10, .45), .15), police=lambda: picmat('police'), plate=lambda: picmat('plate'), tacos=lambda: picmat('tacos', .5, .15), barR=lambda: emit('barR', (1., .02, .03), 1., (.30, .01, .01), .12), barB=lambda: emit('barB', (.03, .10, 1.), 1., (.01, .03, .35), .12)); return base[n]()
def build(kind, colour=None):
    S = dict(sedan80=sedan80, cruiser=cruiser, pickup=pickup, bus=bus, taco=taco)[kind](); get = lambda n: (paint('p_purple', (.17, .022, .34), .75, .30) if colour == 'purple' else paint('p_' + colour, COL[colour])) if n == 'paint' else mats(n); o = S.build(f'{kind}_{colour}', get); me = o.data; bpy.data.objects.remove(o); return me
def everyday():
    """logan-view's sedan in six colours, turned to face +y."""
    import nykit as NK
    out = []
    for k in range(1, 6): me = NK.car(k); me.transform(Matrix.Rotation(rad(90), 4, 'Z')); out.append(me)
    return out
