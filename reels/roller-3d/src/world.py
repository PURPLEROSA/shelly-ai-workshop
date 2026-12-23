"""Venice Beach from rules: boardwalk, coast road, side street, supermarket, garage yard, town, palms, crowd, traffic."""
from bl import *; import cars as K, choreo as C, ground as GR; from ground import st
import plants as PL, nykit as NK, lib as LL, hawaii as HW
G = C.G; g = np.random.default_rng(21); FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
P, emit, picmat = K.P, K.emit, K.picmat
def stucco(name, col, dirt=.5):
    m, t = material('st_' + name)
    if t: p = t.pos(); n = t.noise(t.scl(p, (1, 1, .22)), .55, 6, .66); f = t.noise(p, 26, 4, .7); z = t.sep(p)[2]; c = t.mix(t.rng(n, .42, .74, 0, dirt), (*col, 1), tuple(v * .55 for v in col)); c = t.mix(t.mul(t.rng(z, 1.2, .1), .35), c, (.16, .14, .12, 1)); t.out(t.pbr(c, .88, Normal=t.bump(f, .012, .45), **{'Specular IOR Level': .25}))
    return m
TINT = dict(cream=(.66, .57, .43), white=(.74, .71, .65), coral=(.70, .30, .22), mint=(.38, .58, .50), sky=(.32, .50, .64), pink=(.72, .38, .42), sun=(.74, .52, .20), grey=(.46, .45, .43), brick=(.34, .14, .09), lilac=(.48, .38, .60))
def getm(n):
    if n in TINT: return stucco(n, TINT[n])
    d = dict(trimw=lambda: P('trimw', (.72, .70, .66), .6, var=.08), concrete=lambda: P('concrete', (.40, .38, .35), .85, var=.2), roof=lambda: P('roof', (.22, .21, .20), .9, var=.3), win=lambda: panes('winglass'), shop=lambda: panes('shopglass', True), metal=lambda: P('metalg', (.42, .43, .44), .38, .85, var=.1), dark=lambda: P('darkm', (.025, .025, .028), .5), wood=lambda: P('woodm', (.26, .165, .095), .7, var=.35), steel=lambda: P('steelw', (.60, .61, .62), .32, .9), red=lambda: P('redp', (.50, .025, .03), .45, var=.15), teal=lambda: P('tealp', (.04, .32, .32), .5, var=.15), pink=lambda: P('pinkp', (.74, .12, .30), .7, var=.1), yellow=lambda: P('yelp', (.74, .46, .03), .5, var=.1), blue=lambda: P('bluep', (.03, .13, .38), .5, var=.15), green=lambda: P('greenp', (.05, .22, .11), .5, var=.2), white=lambda: P('whitep', (.80, .79, .76), .5, var=.05), tile=lambda: P('tilew', (.76, .76, .73), .25), rubber=lambda: P('rubber', (.018, .018, .019), .8), glassd=lambda: clear(), lampw=lambda: emit('lampw', (1., .80, .52), 5.), tubew=lambda: emit('tubew', (.92, 1., .95), 14.), tubep=lambda: emit('tubep', (.72, .22, 1.), 16.), paper=lambda: P('paper', (.78, .74, .66), .8), card=lambda: P('card', (.42, .29, .17), .85, var=.15))
    if n in d: return d[n]()
    return picmat(n, .5)
def panes(name, shop=False):
    """Window glass that hides a cheap room: a few random numbers per pane give blinds, dim walls, lamps, or a stocked shop window."""
    m, t = material(name)
    if not t: return m
    p = t.pos(); x, y, z = t.sep(p)[:]; nx, ny, _ = t.sep(t.n('ShaderNodeNewGeometry').outputs['True Normal'])[:]; u = t.add(t.mul(x, t.m('ABSOLUTE', ny)), t.mul(y, t.m('ABSOLUTE', nx))); wn = lambda a, b, c=0.: t.n('ShaderNodeTexWhiteNoise', {0: t.n('ShaderNodeCombineXYZ', {0: a, 1: b, 2: c}).outputs[0]}, noise_dimensions='3D'); fl = lambda v, k: t.m('FLOOR', t.m('DIVIDE', v, k))
    if shop:
        inc = t.n('ShaderNodeNewGeometry').outputs['Incoming']; ix, iy, iz = t.sep(inc)[:]; du = t.add(t.mul(ix, t.m('ABSOLUTE', ny)), t.mul(iy, t.m('ABSOLUTE', nx))); dn = t.m('MAXIMUM', t.add(t.mul(t.m('ABSOLUTE', ix), t.m('ABSOLUTE', nx)), t.mul(t.m('ABSOLUTE', iy), t.m('ABSOLUTE', ny))), .15); U = t.m('SUBTRACT', u, t.mul(t.m('DIVIDE', du, dn), 1.6)); Z = t.m('SUBTRACT', z, t.mul(t.m('DIVIDE', iz, dn), 1.6)); r = wn(fl(U, .155), fl(Z, .42)); s_ = wn(fl(U, 5.8), 3.); goods = t.mul(t.m('LESS_THAN', t.m('FRACT', t.m('DIVIDE', U, .155)), .84), t.m('LESS_THAN', t.m('FRACT', t.m('DIVIDE', Z, .42)), t.add(.45, t.mul(r.outputs[0], .45)))); c = t.mix(goods, (.13, .092, .060, 1), t.mix(t.add(.50, t.mul(r.outputs[0], .30)), t.mix(.62, r.outputs[1], (0, 0, 0, 1)), (.20, .13, .08, 1))); c = t.mix(t.rng(Z, 2.35, 2.75), c, (1., .86, .62, 1)); e = t.mix(1., c, t.mix(s_.outputs[0], (1., .74, .48, 1), (.86, .92, 1., 1)), 'MULTIPLY'); t.out(t.pbr((.012, .014, .016, 1), .03, **{'Specular IOR Level': .7, 'Emission Color': e, 'Emission Strength': .55})); return m
    r = wn(fl(u, 1.55), fl(t.m('SUBTRACT', z, 4.2), 3.4)); a, b_, c_ = t.n('ShaderNodeSeparateColor', {0: r.outputs[1]}).outputs[:]; v = t.m('FRACT', t.m('DIVIDE', t.m('SUBTRACT', z, 4.2), 3.4)); bl = t.mul(t.m('GREATER_THAN', v, t.m('SUBTRACT', 1., t.mul(t.m('POWER', a, 1.6), .72))), t.m('GREATER_THAN', b_, .3)); sl = t.mul(t.m('PINGPONG', z, .03), 9.); col = t.mix(bl, (.020, .026, .030, 1), t.mix(c_, (.42, .38, .32, 1), (.60, .58, .54, 1))); lit = t.m('GREATER_THAN', c_, .86); em = t.mix(bl, (1., .70, .40, 1), (.62, .42, .24, 1)); t.out(t.pbr(col, .05, **{'Specular IOR Level': .65, 'Emission Color': em, 'Emission Strength': t.mul(lit, .32)})); return m
def clear():
    m, t = material('clearglass')
    if t: f = t.n('ShaderNodeFresnel', {'IOR': 1.45}).outputs[0]; t.out(t.n('ShaderNodeMixShader', {0: t.m('MINIMUM', t.add(f, .04), .9), 1: t.n('ShaderNodeBsdfTransparent', {0: (.90, .96, .94, 1)}), 2: t.n('ShaderNodeBsdfGlossy', {'Color': (1, 1, 1, 1), 'Roughness': .01})}))
    return m
def awning_mat(name, a, b=(.80, .77, .70)):
    m, t = material('aw_' + name)
    if t: x, y, z = t.sep(t.pos())[:]; s = t.m('LESS_THAN', t.m('FRACT', t.mul(t.add(x, y), 1.6)), .5); c = t.mix(s, (*a, 1), (*b, 1)); t.out(t.n('ShaderNodeMixShader', {0: .3, 1: t.pbr(c, .85), 2: t.n('ShaderNodeBsdfTranslucent', {0: c})}))
    return m
class Side:
    """One face of a house: u along it, v up, d outwards; hands world boxes to the soup."""
    def __init__(s, S, f, x0, x1, y0, y1):
        if f in 'WE': y0, y1 = y0 + .006, y1 - .006                                       # two walls must never share a plane at the corner
        s.S, s.f = S, f; s.L = (y1 - y0) if f in 'WE' else (x1 - x0); s.b = (x0, x1, y0, y1)
    def box(s, u0, u1, v0, v1, d0, d1, m, bev=0.):
        x0, x1, y0, y1 = s.b
        if s.f == 'W': s.S.box(x0 - d1, x0 - d0, y0 + u0, y0 + u1, v0, v1, m, bev)
        elif s.f == 'E': s.S.box(x1 + d0, x1 + d1, y0 + u0, y0 + u1, v0, v1, m, bev)
        elif s.f == 'S': s.S.box(x0 + u0, x0 + u1, y0 - d1, y0 - d0, v0, v1, m, bev)
        else: s.S.box(x0 + u0, x0 + u1, y1 + d0, y1 + d1, v0, v1, m, bev)
    def pt(s, u, v, d): x0, x1, y0, y1 = s.b; return dict(W=(x0 - d, y0 + u, v), E=(x1 + d, y0 + u, v), S=(x0 + u, y0 - d, v), N=(x0 + u, y1 + d, v))[s.f]
    def pic(s, tex, u0, u1, v0, v1, d, uv=(0, 0, 1, 1)):
        a, b, c, e = uv; fl = s.f in 'WN'; q = [s.pt(u, v, d) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]; U = [(a, b), (c, b), (c, e), (a, e)]
        if fl: q = [q[1], q[0], q[3], q[2]]
        s.S.quad(*q, tex, uv=np.array(U))
SHOPN = 12
def house(S, x0, x1, y0, y1, h, tint, faces='W', shops='W', trim='trimw', bay=3.1, fh=3.4, seed=0):
    """Glass core behind piers and spandrels: real window depth. Ground floor in shopfronts with awnings and signs."""
    q = np.random.default_rng(seed); z0 = 4.2; S.box(x0 + .4, x1 - .4, y0 + .4, y1 - .4, z0, h - .4, 'win'); S.box(x0 + .5, x1 - .5, y0 + .5, y1 - .5, 0, z0, 'shop'); S.box(x0, x1, y0, y1, h - .35, h, 'roof')
    for f in 'WESN':
        s = Side(S, f, x0, x1, y0, y1); L = s.L; s.box(0, L, h - .4, h + .75, -.42, .02, tint)
        if f not in faces: s.box(0, L, 0, h, -.42, .0, tint); continue
        s.box(-.08, L + .08, h + .70, h + .84, -.46, .12, trim, .02); s.box(0, L, h - .75, h - .55, -.1, .16, trim, .02); n = max(2, int((L - .8) / bay)); w = L / n; pw = q.uniform(.75, 1.25); nf = int((h - z0 - .4) / fh)
        for i in range(n + 1): u = np.clip(i * w - pw / 2, 0, L - pw); s.box(u, u + pw, z0 if f in shops else 0, h, -.42, 0, tint)
        for k in range(nf + 1): v = z0 + k * fh; s.box(0, L, v - .10, v + 1.02 if k < nf else h, -.40, -.02, tint)
        for k in range(nf):
            v = z0 + k * fh
            for i in range(n): s.box(i * w + pw / 2, (i + 1) * w - pw / 2, v + .99, v + 1.07, -.38, .09, trim, .01); s.box((i + .5) * w - .03, (i + .5) * w + .03, v + 1.07, v + fh - .1, -.40, -.33, trim)
            for i in range(n):
                if q.random() < .20: u = (i + .5) * w - .38; s.box(u, u + .76, v + 1.07, v + 1.50, -.35, .28, 'metal', .02)
        s.box(0, L, h * 0 + 3.55, z0, -.45, .10, trim, .02)
        if f in shops:
            m = max(1, int(L / 7.5)); sw = L / m
            for i in range(m + 1): u = np.clip(i * sw - .4, 0, L - .8); s.box(u, u + .8, 0, 3.6, -.5, .04, tint)
            for i in range(m):
                a, b = i * sw + .4, (i + 1) * sw - .4; s.box(a, b, 0, .45, -.48, -.05, 'dark'); s.box(a, b, 2.72, 2.80, -.50, -.40, 'metal'); d = a + .6; s.box(d, d + .07, .1, 2.75, -.50, -.38, 'metal'); s.box(d + 1.1, d + 1.17, .1, 2.75, -.50, -.38, 'metal'); k = int(q.integers(SHOPN)); s.box(a + .15, b - .15, 2.85, 3.52, .02, .16, 'dark', .02); s.pic('shops', a + .2, b - .2, 2.88, 3.49, .165, ((k % 2) * .5, 1 - (k // 2 + 1) / 6, (k % 2) * .5 + .5, 1 - (k // 2) / 6))
                if q.random() < .7:
                    p = [s.pt(a, 2.80, .10), s.pt(b, 2.80, .10), s.pt(b, 2.35, 1.35), s.pt(a, 2.35, 1.35)]; am = 'aw%d' % q.integers(5); S.quad(*(p if f in 'WN' else p[::-1]), am); p2 = [p[3], p[2], tuple(np.array(p[2]) - (0, 0, .22)), tuple(np.array(p[3]) - (0, 0, .22))]; S.quad(*(p2 if f in 'WN' else p2[::-1]), am)
    for _ in range(int((x1 - x0) * (y1 - y0) / 160) + 1): a, b = q.uniform(x0 + 2, max(x0 + 2.1, x1 - 4)), q.uniform(y0 + 2, max(y0 + 2.1, y1 - 4)); S.box(a, a + q.uniform(1, 2.6), b, b + q.uniform(1, 2.2), h, h + q.uniform(.8, 1.7), 'metal', .04)
AW = [('red', (.55, .03, .03)), ('teal', (.03, .33, .34)), ('navy', (.03, .06, .22)), ('pink', (.76, .16, .34)), ('green', (.05, .28, .12))]
def gm(n): return awning_mat(*AW[int(n[2:])]) if n.startswith('aw') and n[2:].isdigit() else getm(n)
def letters(s, size, depth, mat, name, bevel=.012):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s
    try: cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception: pass
    cu.size = size; cu.extrude = depth; cu.bevel_depth = bevel; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(mat); return me
def ball(r, n=20): return lathe([(r * np.sin(a) + 1e-4, -r * np.cos(a)) for a in np.linspace(0, np.pi, n // 2 + 1)], n, False)

# ------------------------------------------------------------------ people
def person_mat(kind):
    """Clothes by body region; every copy draws its own colours."""
    m, t = material('pp_' + kind)
    if not t: return m
    r = t.attr('reg'); n = t.rand(); u = lambda k: t.m('FRACT', t.add(t.mul(n, k), .137 * k)); pal = lambda k, cs: t.ramp(u(k), [(i / len(cs), c) for i, c in enumerate(cs)], 'CONSTANT'); sk = pal(7.13, [(.55, .31, .20), (.25, .125, .07), (.62, .38, .26), (.40, .22, .13), (.13, .065, .04)]); tp = pal(13.7, [(.74, .72, .68), (.50, .03, .04), (.03, .16, .34), (.74, .50, .06), (.05, .05, .06), (.06, .34, .30), (.70, .22, .34), (.30, .32, .34)]); pt = pal(23.3, [(.05, .09, .19), (.42, .35, .25), (.035, .035, .04), (.16, .22, .30), (.52, .50, .46)]); sh = pal(31.1, [(.72, .71, .69), (.03, .03, .032), (.45, .06, .06), (.10, .20, .42)]); hr = pal(41.9, [(.018, .012, .009), (.07, .035, .016), (.26, .16, .07), (.015, .012, .012), (.36, .34, .32)]); bg = pal(17.9, [(.20, .12, .07), (.03, .03, .035), (.46, .10, .14)])
    if kind == 'surfer': pt = tp
    if kind == 'bikini': pt = tp
    c = sk
    for k, q in ((1, tp), (2, pt), (3, sh), (4, hr), (5, bg)): c = t.mix(near_(t, r, k), c, q)
    c = t.mix(t.mul(t.attr('eye'), .85), c, (.02, .015, .012, 1)); c = t.mix(t.mul(t.attr('lip'), .6), c, (.42, .12, .11, 1)); ob = t.ob(); b = t.bump(t.noise(ob, 24, 3), .012, .5); t.out(t.pbr(c, .72, Normal=b, **{'Specular IOR Level': .3})); return m
def near_(t, v, a): return t.m('LESS_THAN', t.m('ABSOLUTE', t.m('SUBTRACT', v, float(a))), .5)
class Crowd:
    def __init__(s, T):
        d = np.load(GEO + 'people.npz'); s.me = {}
        for n in d['names']: k = n.split('_')[0]; s.me[n] = mesh('pp_' + n, d[n + '_v'], d[n + '_f'], attrs=dict(reg=d[n + '_r'], eye=d[n + '_e'], lip=d[n + '_l']), mats=person_mat({'surfer': 'surfer', 'bikini': 'bikini'}.get(k, 'std')))
        s.walk = []; r = np.random.default_rng(5); hot = np.concatenate([T['root'][::4, :2], T['cam'][::4, 1, :2][T['cam'][::4, 1, 2] < 3.2]]); hott = np.concatenate([np.arange(0, C.NF, 4), np.arange(0, C.NF, 4)[T['cam'][::4, 1, 2] < 3.2]]) / C.FPS
        def clear(x, y, vy=0., vx=0., keep=1.9): return np.hypot(hot[:, 0] - x - vx * hott, hot[:, 1] - y - vy * hott).min() > keep
        def place(names, n, x0, x1, y0, y1, z, keep=2.0, face=None):
            made = 0
            for _ in range(n * 30):
                if made >= n: break
                x, y = r.uniform(x0, x1), r.uniform(y0, y1)
                if clear(x, y, keep=keep): s.stand(str(r.choice(names)), x, y, z, r.uniform(0, 6.28) if face is None else face + r.normal(0, .5)); made += 1
        def walkers(n, x0, x1, y0, y1, z, kinds, sp=(1.05, 1.5), keep=1.7):
            made = 0
            for _ in range(n * 40):
                if made >= n: break
                x, y, v = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(*sp) * r.choice((-1, 1))
                if clear(x, y, v, keep=keep): k = str(r.choice(kinds)); s.walk.append((obj(s.me[k + '_w00'], 'walker', loc=(x, y, z), rot=(0, 0, 0 if v > 0 else math.pi), scl=r.uniform(.95, 1.05)), k, (x, y, z), (0, v), r.random())); made += 1
        W = ['dude', 'girl', 'tourist', 'lady', 'surfer', 'girl']; walkers(58, -7.0, 5.2, -24, 104, G, W, keep=1.45); walkers(5, -7, 5, -10, 90, G, ['run'], (2.6, 3.2)); walkers(26, 20.8, 24.2, -30, 170, .06, W); walkers(9, -18, -12.5, 0, 90, .08, ['surfer', 'girl'])
        place(['dude_phone', 'girl_phone', 'tourist_stand', 'lady_stand', 'surfer_stand', 'dude_cheer', 'girl_cheer', 'girl_talk', 'tourist_talk'], 34, -7.2, 5.2, -14, 96, G, keep=1.6); place(['bikini_stand', 'surfer_stand', 'bikini_cheer', 'girl_phone'], 34, -19, -12.4, -40, 140, .08)
        for x, y in ((-3.5, 5), (3.6, 13.5), (-6.2, 24), (3.9, 31), (-5.6, 39), (-1.5, 58), (21.8, 66), (23.4, 90), (56, 76.2), (62, 84.4), (36.2, 75.2)): 
            if clear(x, y, keep=1.8): a = r.uniform(0, 6.28); s.stand('girl_talk', x, y, G if x < 6 else .04, a); s.stand('tourist_talk' if r.random() < .5 else 'lady_talk', x - math.sin(a) * .95, y + math.cos(a) * .95, G if x < 6 else .04, a + math.pi)
        for x, y, n, a in ((-16, 27.5, 'surfer_shoot', 0), (-14.6, 29.4, 'dude_guard', 3.0), (-17.4, 30.2, 'surfer_guard', 2.6), (-15.2, 33, 'dude_guard', 3.3), (-17.6, 35, 'surfer_guard', 3.5), (-13.9, 24, 'dude_guard', 5.9), (-16.8, 22, 'dude_guard', .4)): s.stand(n, x, y, .09, a)
        for x, y, n, a in ((41.6, 60, 'lady_push', 0), (45.6, 50.5, 'lady_scan', 1.57), (45.6, 41, 'dude_push', 3.14), (54.3, 48, 'lady_push', 3.14), (54.2, 58, 'tourist_push', 0), (58.4, 45, 'girl_scan', 1.57), (54.4, 39, 'girl_phone', 1.4), (62.6, 55, 'tourist_push', 3.14), (41.5, 46, 'girl_scan', -1.57), (39.4, 71.6, 'lady_scan', 3.14), (44.4, 71.6, 'dude_phone', 3.0), (55.4, 71.6, 'girl_scan', 3.14), (60.4, 71.6, 'lady_scan', 3.2), (47.0, 68.2, 'tourist_stand', -1.2), (54.6, 68.6, 'girl_cheer', 1.5), (45.8, 66.9, 'lady_stand', -1.9), (63.4, 8.2, 'dude_cheer', 1.7), (65.6, 21.4, 'tourist_stand', 1.9), (61.5, 24, 'surfer_stand', 2.0), (21.9, 41.8, 'girl_phone', 1.57), (21.8, 42.7, 'tourist_stand', 1.57), (22.0, 43.7, 'dude_phone', 1.4), (21.9, 44.8, 'lady_stand', 1.7), (33, 27.6, 'dude_phone', 2.8), (52.9, 75.4, 'girl_cheer', .9), (46.4, 75.6, 'tourist_stand', .6)): s.stand(n, x, y, .04 if x > 20 else G, a)
    def stand(s, n, x, y, z, a): return obj(s.me[n], 'pp', loc=(x, y, z), rot=(0, 0, a), scl=float(np.random.default_rng(int(abs(x * 97 + y * 131)) + 1).uniform(.94, 1.05)))
    def bake(s):
        fr = np.arange(C.NF) / C.FPS
        for o, k, p, v, ph in s.walk: bake(o, 'location', np.stack([p[0] + v[0] * fr, p[1] + v[1] * fr, 0 * fr + p[2]], 1))
    def set(s, i):
        for o, k, p, v, ph in s.walk: q = s.me[f"{k}_w{int((ph + abs(v[1]) / (1.32 if k != 'run' else 2.3) * i / C.FPS) * 16) % 16:02d}"]; o.data = q if o.data != q else o.data

# ------------------------------------------------------------------ groceries
def uvquad(k, inset=.0): x, y = k % 8, k // 8; a = 1 / 8; return x * a + inset, 1 - (y + 1) * a + inset, (x + 1) * a - inset, 1 - y * a - inset
def labels():
    m, t = material('labels')
    if t: c = t.img('labels.png', t.uv()); t.out(t.pbr(c, .32, **{'Specular IOR Level': .5}))
    return m
def carton(w, d, h, k, name):
    v = np.array([[x, y, z] for z in (0, h) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]); f = np.array([[0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]]); a, b, c, e = uvquad(k); full = [(a, b), (c, b), (c, e), (a, e)]; q = (e - b) * .16; edge = [(a, e - q), (c, e - q), (c, e), (a, e)]; sd = [(a + .01, b + .01), (a + .03, b + .01), (a + .03, b + .03), (a + .01, b + .03)]; return mesh(name, v, f, uv=np.array(full + full + sd + sd + sd + sd), mats=labels(), smooth=False)
def can_mesh(r, h, k, name, top='steel', prof=None, cap=None):
    prof = prof or [(r * .92, 0), (r, .006), (r, h - .006), (r * .92, h)]; n = 20; v, f = lathe(prof, n); a, b, c, e = uvquad(k); th = np.arange(n) / n; z = np.array([p[1] for p in prof]) / prof[-1][1]; UV = np.stack([np.tile(a + (c - a) * np.abs(((th * 2 + .5) % 1.)), len(prof)), np.repeat(b + (e - b) * np.clip(z, 0, 1), n)], 1); mi = [0] * len(f[0]) + [1, 1]; F = [f[0], f[1]]; vv, UVv = v, UV
    if cap: w, g_ = lathe([(cap[0], prof[-1][1]), (cap[0], prof[-1][1] + cap[1]), (.001, prof[-1][1] + cap[1])], 12, False); F = [np.concatenate([f[0], g_[0] + len(v)]), f[1]]; mi = [0] * len(f[0]) + [1] * len(g_[0]) + [1, 1]; vv = np.concatenate([v, w]); UVv = np.concatenate([UV, np.zeros((len(w), 2))])
    return mesh(name, vv, F, uv=UVv, mats=[labels(), getm(top)], mi=mi)
def pouch(w, h, d, k, name):
    nx, nz = 7, 9; X, Z = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(0, 1, nz)); b_ = d * (1 - X ** 4) ** .5 * np.sin(np.pi * np.clip(Z, .02, .98)) ** .5; a, b, c, e = uvquad(k); V = []; UV = []; Fs = []
    for s in (-1, 1): i0 = sum(len(q) for q in V); V.append(np.stack([X * w / 2, s * b_ / 2, Z * h], -1).reshape(-1, 3)); UV.append(np.stack([a + (c - a) * (X * -s + 1) / 2 if s > 0 else a + (c - a) * (X + 1) / 2, b + (e - b) * Z], -1).reshape(-1, 2)); i = np.arange(nz - 1)[:, None] * nx; j = np.arange(nx - 1); q = np.stack([i + j, i + j + 1, i + nx + j + 1, i + nx + j], -1).reshape(-1, 4); Fs.append((q if s < 0 else q[:, ::-1]) + i0)
    return mesh(name, np.concatenate(V), np.concatenate(Fs), uv=np.concatenate(UV), mats=labels())
def products():
    """(mesh, width, depth, height) by the shelf they belong on."""
    A = dict(low=[], mid=[], high=[])
    for k in range(56, 64): A['high'].append((carton(.20, .065, .30, k, f'cer{k}'), .205, .07, .30))
    for k in range(0, 8): A['high'].append((carton(.19, .06, .28, k, f'cerb{k}'), .195, .065, .28))
    for k in range(8, 16): A['mid'].append((can_mesh(.038, .11, k, f'tin{k}'), .080, .08, .11))
    for k in range(16, 24): A['mid'].append((pouch(.19, .27, .085, k, f'bag{k}'), .19, .10, .27))
    for k in range(24, 32): A['low'].append((can_mesh(.045, .28, k, f'bot{k}', 'red', [(.042, 0), (.045, .01), (.045, .19), (.030, .235), (.015, .262), (.015, .28)], (.018, .022)), .095, .10, .30))
    for k in range(32, 40): A['low'].append((can_mesh(.055, .24, k, f'det{k}', 'white', [(.052, 0), (.055, .01), (.055, .17), (.035, .21), (.022, .22), (.022, .24)], (.028, .035)), .115, .12, .275))
    for k in range(40, 56): A['mid'].append((can_mesh(.035, .13, k, f'jar{k}', 'yellow' if k % 2 else 'white', [(.034, 0), (.036, .008), (.036, .10), (.030, .115), (.030, .13)], (.033, .014)), .078, .08, .145))
    return A
SHELF = [(38.8, 40.0), (43.0, 44.2), (47.2, 48.4), (51.6, 52.8), (55.8, 57.0), (60.0, 61.2), (64.2, 65.4)]
class World:
    def __init__(s, F):
        s.F, s.sc = F, F.sc; T = F.T; s.fr = np.arange(C.NF) / C.FPS; s.sky = GR.Sky(T, s.sc); s.land(); s.town(); s.street(); s.market(T); s.garage(); s.traffic(T); s.can(T); s.crowd = Crowd(T); s.crowd.bake()
    def land(s):
        g_ = GR; p = g_.plane; p('road', 6, 20, -900, 1500, 0, g_.asphalt()); p('lot', 20, 700, -900, 1500, -.012, g_.asphalt()); s.sea = g_.Sea(); p('walk_e', 20, 25, -900, 1500, .06, g_.slabs('sidewalk', (1.6, 1.6), (.38, .36, .33), (.52, .50, .46), False)); g_.hills(); p('far_ground', 700, 60000, -60000, 60000, -.3, P('farg', (.16, .15, .10), .95, var=.3)); p('far_n', -20, 700, 1500, 60000, -.3, P('farg', (.16, .15, .10), .95)); p('far_s', -20, 700, -60000, -900, -.3, P('farg', (.16, .15, .10), .95))
        obj(mesh('prom', [(-8, -900, G), (5.95, -900, G), (5.95, 1500, G), (-8, 1500, G)], np.array([[0, 1, 2, 3]]), mats=g_.slabs()), 'prom'); xs = np.concatenate([[-20.4, -19.6, -18.8, -18], np.arange(-17, -7.9, .75)]); ys = np.concatenate([[-900, -300], np.arange(-90, 200, .9), [300, 700, 1500]]); X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = .10 + .05 * np.sin(X * 1.3 + 1) * np.sin(Y * .7) + .03 * np.sin(X * 3.1 + Y * 1.9) - .32 * st(-17.6, -20.4, X); Z = np.where(X > -8.5, .13, Z); n, k = X.shape; i = np.arange(n - 1)[:, None] * k; j = np.arange(k - 1); obj(mesh('beach', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([i + j, i + k + j, i + k + j + 1, i + j + 1], -1).reshape(-1, 4), mats=g_.sand()), 'beach')
        S = Soup(); S.box(5.95, 6.14, -900, 1500, -.05, G, 'concrete'); S.box(19.86, 20.02, -900, 1500, -.05, .062, 'concrete')
        for a, b in ((-40, -22), (44, 56), (96, 110)): S.box(5.93, 6.15, a, b, .0, G + .004, 'red')
        for y in np.arange(-120, 230, 6.0): S.box(-8.35, -7.95, y, y + 5.4, 0, .56, 'concrete', .03)
        S.box(-11.7, -9.3, -300, 600, .09, .125, 'bikep'); S.box(-10.55, -10.45, -300, 600, .124, .127, 'yellow'); S.build('curbs', lambda n: P('bikep', (.30, .29, .27), .8, var=.2) if n == 'bikep' else gm(n))
    def town(s):
        S = Soup(); house(S, 25, 34, 32, 74, 11.6, 'cream', 'WN', 'WN', seed=1); house(S, 25, 41, 86, 104, 14.8, 'coral', 'WS', 'WS', seed=2); house(S, 41, 58, 86, 104, 11.4, 'white', 'S', 'S', seed=3); house(S, 25, 58, 104, 122, 11.4, 'sky', 'W', 'W', seed=4); house(S, 58, 76, 86, 118, 14.8, 'brick', 'S', 'S', seed=5); house(S, 68.4, 92, 31, 73.6, 11.4, 'sun', 'NW', 'N', seed=6); house(S, 76, 110, 86, 118, 11.4, 'mint', 'S', 'S', seed=16)
        house(S, 25, 44, -24, 2.6, 14.8, 'pink', 'WN', 'WN', seed=7); house(S, 44, 70, -24, 2.6, 11.4, 'white', 'N', '', seed=8); house(S, 25, 60, -48, -24, 8.4, 'mint', 'W', 'W', seed=9); house(S, 86, 112, 0, 30, 14.8, 'grey', 'W', '', seed=10)
        q = np.random.default_rng(31); y = 124.; tl = list(TINT)
        while y < 470: d = q.uniform(14, 30); house(S, 25, 25 + q.uniform(24, 40), y, y + d - .6, float(q.choice([8.4, 11.4, 11.6, 14.8, 18.2])), str(q.choice(tl)), 'W' + ('S' if y < 126 else ''), 'W' if y < 330 else '', seed=int(y)); y += d
        y = -50.
        while y > -330: d = q.uniform(16, 30); house(S, 25, 25 + q.uniform(24, 40), y - d + .6, y, float(q.choice([8.4, 11.4, 14.8])), str(q.choice(tl)), 'W', 'W' if y > -160 else '', seed=int(-y)); y -= d
        w = Side(S, 'N', 25, 34, 32, 74); S.build('town', gm); H = Soup()                                        # everything behind the first row, for the view from above
        for x0 in np.arange(70, 700, 34.):
            for y0 in np.arange(-400, 900, 27.):
                if x0 < 116 and -60 < y0 < 126: continue
                if q.random() < .12: continue
                a, b, h = q.uniform(20, 29), q.uniform(17, 24), float(q.choice([4, 4.5, 7, 7.5, 10.5, 14])); m = str(q.choice(['bk0', 'bk1', 'bk2', 'bk3', 'bk4', 'bk5'])); H.box(x0, x0 + a, y0, y0 + b, 0, h, m); H.box(x0 + .5, x0 + a - .5, y0 + .5, y0 + b - .5, h, h + .02, 'roof'); [H.box(x0 + u, x0 + u + 1.8, y0 + v, y0 + v + 1.5, h, h + 1.1, 'metal') for u, v in q.uniform(2, 15, (3, 2))]
        cb = [(.50, .44, .35), (.60, .57, .52), (.44, .24, .18), (.38, .44, .42), (.55, .43, .26), (.34, .33, .33)]; H.build('blocks', lambda n: P(n, cb[int(n[2])], .85, var=.15) if n.startswith('bk') else gm(n))
        for tx, lo, w_, h_, nor, z in (('dinerface', (24.80, 50, 9.35), 8.6, 2.7, 'W', 0), ('mural', (34.5, 53, 0), 0, 0, '', 0)):
            if nor == 'W': S = Soup(); x, y, zc = lo; S.box(x - .28, x + .12, y - w_ / 2 - .15, y + w_ / 2 + .15, zc - h_ / 2 - .15, zc + h_ / 2 + .15, 'dark', .04); S.quad((x - .285, y + w_ / 2, zc - h_ / 2), (x - .285, y - w_ / 2, zc - h_ / 2), (x - .285, y - w_ / 2, zc + h_ / 2), (x - .285, y + w_ / 2, zc + h_ / 2), 'pdiner', uv=np.array([(0, 0), (1, 0), (1, 1), (0, 1)])); S.build('dinersign', lambda n: picmat('dinerface', .3, .35) if n == 'pdiner' else gm(n))
        S = Soup(); S.quad((43.9, 2.66, 3.4), (26.2, 2.66, 3.4), (26.2, 2.66, 14.2), (43.9, 2.66, 14.2), 'mural', uv=np.array([(0, 0), (1, 0), (1, 1), (0, 1)])) if False else S.quad((68.36, 33, 4.5), (68.36, 33, 4.5), (68.36, 33, 4.5), (68.36, 33, 4.5), 'dark'); S = Soup(); S.quad((67.9, 2.66, 3.2), (46., 2.66, 3.2), (46., 2.66, 11.0), (67.9, 2.66, 11.0), 'mural', uv=np.array([(0, .1), (1, .1), (1, .95), (0, .95)])); S.build('mural', gm)
    def street(s):
        q = np.random.default_rng(8); pal = [PL.palm(i, 9.2, 26, 40) for i in (1, 2, 3)]; tall = [PL.palm(i + 20, 17., 30, 26, .03) for i in (1, 2)]; lm = bpy.data.materials.get('palmleaf'); pos = []; idx = []; sc = []
        for y in np.arange(-140, 420, 15.): pos += [(-7.3, y + 4, G), (5.35, y - 3, G)]; idx += [int(q.integers(3)), int(q.integers(3))]; sc += [q.uniform(.86, 1.08), q.uniform(.84, 1.02)]
        for x, y in ((70.6, 27.4), (62, 82), (30, 29.4), (66.5, 5), (47, 82.9) if False else (90, 80)): pos.append((x, y, 0)); idx.append(int(q.integers(3))); sc.append(.9)
        scatter('palms', pal, pos, np.stack([0 * np.array(sc), 0 * np.array(sc), q.uniform(0, 6.28, len(sc))], 1), sc, idx); pos = [(22.4, y + 6, 0) for y in np.arange(-140, 420, 18.) if not (70 < y + 6 < 90 or 2.7 < y + 6 < 31)]; n = len(pos); scatter('tallpalms', tall, pos, np.stack([0 * np.arange(n), 0 * np.arange(n), q.uniform(0, 6.28, n)], 1), q.uniform(.82, 1.06, n), q.integers(0, 2, n))
        n = 520; x = q.uniform(72, 640, n); y = q.uniform(-380, 880, n); k = ~((x < 116) & (y > -60) & (y < 126)); tr = [PL.tree(i, 8., 2600, .42) for i in (1, 2)]; x, y = x[k], y[k]; n = len(x); scatter('towntrees', tr + tall, np.stack([x, y, 0 * x], 1), np.stack([0 * x, 0 * x, q.uniform(0, 6.28, n)], 1), q.uniform(.7, 1.1, n), q.choice([0, 1, 2, 3], n)); bush = PL.tree(7, 1.5, 2200, .085, None, .5); S = Soup()
        for x, y in ((37., 80.), (40.1, 80.4), (43.2, 79.9), (46.3, 80.4)): v, f = lathe([(.36, 0), (.40, .02), (.50, .62), (.52, .70), (.46, .70), (.43, .60)], 28, False); S.add(v + (x, y, 0), f, 'whitepot', True); obj(bush, 'bush', loc=(x, y, .30), rot=(0, 0, x), scl=(.9, .9, .78))
        for x in (29.6, 32.9, 36.2, 39.5, 42.8, 46.1, 52, 55.4):                                        # cafe tables along the kerb
            y = 84.3; S.tube((x, y, 0), (x, y, .72), .03, 'dark'); v, f = lathe([(.001, .72), (.38, .72), (.38, .745), (.001, .745)], 24, False); S.add(v + (x, y, 0), f, 'wood', True); v, f = lathe([(.22, 0), (.20, .02), (.03, .03)], 18, False); S.add(v + (x, y, 0), f, 'dark', True)
            for a in (.9, -.9): S.box(x + a - .21, x + a + .21, y - .21, y + .21, .44, .47, 'teal', .01); S.box(x + a * 1.22 - .015, x + a * 1.22 + .015, y - .21, y + .21, .5, .88, 'teal', .01); [S.tube((x + a + u, y + v_, 0), (x + a + u, y + v_, .45), .012, 'dark', 6) for u in (-.18, .18) for v_ in (-.18, .18)]
            v, f = lathe([(.030, 0), (.038, .11), (.001, .11)], 14, False); S.add(v + (x + .1, y - .1, .745), f, 'white', True)
        for y in np.arange(-130, 330, 22.):                                                                # lamps and power poles
            S.tube((-6.6, y + 11, G), (-6.6, y + 11, 6.6), .07, 'dark', 10, .05); v, f = ball(.21, 16); S.add(v + (-6.6, y + 11, 6.8), f, 'lampw', True)
            if not (70 < y < 90 or 6 < y < 40): S.tube((20.7, y + 2, 0), (20.7, y + 2, 9.6), .13, 'wood', 10, .10); S.box(19.6, 21.8, y + 1.95, y + 2.05, 8.9, 9.02, 'wood'); [S.tube((u, y + 2, 9.02), (u, y + 2, 9.18), .035, 'white', 8) for u in (19.7, 20.3, 21.1, 21.7)]
        for u in (19.7, 20.3, 21.1, 21.7):
            for y in np.arange(-130, 330, 22.): p = [np.array([u, y + 2 + 22 * a, 9.18 - 2.2 * a * (1 - a)]) for a in np.linspace(0, 1, 7)]; [S.tube(a, b, .011, 'dark', 4) for a, b in zip(p, p[1:])]
        for y in np.arange(-30, 130, 22.):                                                                    # benches on the walk
            S.box(-7.7, -7.2, y, y + 1.8, G + .40, G + .46, 'wood', .01); S.box(-7.76, -7.70, y, y + 1.8, G + .50, G + .85, 'wood', .01); [S.box(-7.66, -7.26, y + a, y + a + .06, G, G + .4, 'dark') for a in (.2, 1.5)]; v, f = lathe([(.24, 0), (.27, .85), (.29, .86), (.29, .92), (.20, .98), (.001, .99)], 18, False); S.add(v + (-7.2, y + 9, G), f, 'green', True)
        for x, y in ((20.6, 68), (20.6, -4), (20.6, 112), (35.2, 82.9)): v, f = lathe([(.17, 0), (.17, .05), (.11, .06), (.11, .52), (.15, .53), (.15, .58), (.11, .62), (.06, .72), (.001, .76)], 18, False); S.add(v + (x, y, 0), f, 'yellow', True); S.tube((x - .19, y, .42), (x + .19, y, .42), .055, 'yellow')
        S.box(20.5, 21.1, 91.6, 92.4, .12, 1.15, 'blue', .05); S.tube((20.8, 91.6, 1.12), (20.8, 92.4, 1.12), .30, 'blue', 18); [S.box(20.55, 21.0, y, y + .45, .1, 1.05, m, .03) for y, m in ((94.2, 'red'), (94.8, 'yellow'), (95.4, 'white'))]
        S.tube((24.3, 86.6, 0), (24.3, 86.6, 2.5), .035, 'metal'); v, f = lathe([(.36, -.012), (.36, .012)], 8); S.add(v[:, [2, 1, 0]] @ np.eye(3) + (24.28, 86.6, 2.5), f, 'red'); [S.tube((20.4, y, 0), (20.4, y, 6.4), .09, 'metal', 12) for y in (73.4, 87.2)]; [S.tube((20.4, y, 6.1), (12.6, y, 6.5), .06, 'metal', 10) for y in (73.4, 87.2)]
        for y in (73.4, 87.2):
            for x in (16.2, 13.6): S.box(x - .20, x + .20, y - .16, y + .16, 5.25, 6.30, 'yellow', .03); [S.add(ball(.10, 14)[0] * (1, .5, 1) + (x, y + (.16 if y > 80 else -.16), z), ball(.10, 14)[1], m, True) for z, m in ((6.08, 'dark'), (5.78, 'dark'), (5.47, 'sigG'))]
        for yb in range(6): v, f = ball(1., 20); S.add(v * (.24, .035, 1.05) + (-8.55, 61 + yb * .62, 1.15), f, ('red', 'teal', 'white', 'yellow', 'pink', 'blue')[yb], True)
        S.tube((-8.7, 60.6, .6), (-8.7, 64.8, .6), .03, 'wood'); S.tube((-8.7, 60.6, 1.3), (-8.7, 64.8, 1.3), .03, 'wood')
        S.box(-16.6, -13.4, 57.4, 60.6, 2.2, 2.34, 'wood'); S.box(-16.2, -13.8, 57.9, 60.3, 2.34, 4.4, 'sky', .03); S.box(-16.7, -13.3, 57.3, 60.9, 4.4, 4.52, 'white', .03); [S.tube((x, y, 0), (x, y, 2.2), .08, 'wood') for x in (-16.4, -13.6) for y in (57.6, 60.4)]; S.box(-13.79, -13.76, 58.5, 59.7, 2.9, 3.9, 'dark'); [S.tube((-13.45, y, 2.34), (-13.45, y, 3.2), .025, 'white', 6) for y in np.arange(57.4, 60.7, .8)]; S.tube((-13.45, 57.4, 3.2), (-13.45, 60.6, 3.2), .025, 'white', 6); [S.tube((-13.3 + 1.6 * a, 59, 2.3 - 2.2 * a), (-13.3 + 1.6 * a + .001, 60.1, 2.3 - 2.2 * a), .03, 'wood', 6) for a in np.linspace(.1, 1, 8)]
        S.box(3.0, 5.0, 28.2, 30.8, G, G + 1.05, 'pink', .04); S.box(2.9, 5.1, 28.1, 30.9, G + 1.05, G + 1.10, 'white', .01); [S.tube((x, y, G + 1.1), (x, y, G + 2.3), .025, 'white', 8) for x in (3.1, 4.9) for y in (28.3, 30.7)]; S.quad((2.7, 27.9, G + 2.3), (5.3, 27.9, G + 2.3), (5.3, 29.5, G + 2.85), (2.7, 29.5, G + 2.85), 'aw3'); S.quad((2.7, 29.5, G + 2.85), (5.3, 29.5, G + 2.85), (5.3, 31.1, G + 2.3), (2.7, 31.1, G + 2.3), 'aw3')
        for x, y, h in ((-13.2, 60.8, 8.), (5.3, 21.6, 7.5), (5.3, 87.6, 7.5), (69.0, 6.4, 9.5), (35.6, 73.4, 15.0)):
            S.tube((x, y, 0), (x, y, h), .045, 'metal', 8, .03); a = np.linspace(0, 1, 14); u = np.stack([x + .16 * np.sin(a * 8) * a, y - .04 - 2.3 * a, h - .10 - .12 * a ** 2], 1); V = np.concatenate([u - (0, 0, 1.35), u]); j = np.arange(13); S.add(V, np.stack([j, j + 1, j + 15, j + 14], 1), 'flag', True, np.stack([np.tile(a, 2), np.repeat([0, 1], 14)], 1))
        S.build('dressing', lambda n: P('whitepot', (.72, .69, .63), .75, var=.12) if n == 'whitepot' else emit('sigG', (.05, 1., .45), 5.) if n == 'sigG' else flagm() if n == 'flag' else gm(n))
        for cx, cy in ((-16, 29),): S = Soup(); S.box(-19.7, -12.3, 15, 43, .08, .115, 'blue'); [S.box(-19.7 + a, -19.7 + a + .06, 15, 43, .113, .118, 'white') for a in (.1, 7.24)]; [S.box(-17.8, -14.2, a, b, .114, .119, 'court') for a, b in ((15, 20.8), (37.2, 43))]; [(S.tube((-16, y, .1), (-16, y, 3.4), .07, 'metal'), S.box(-16.9, -15.1, y + d * .55, y + d * .60, 2.85, 3.95, 'white', .02), S.tube((-16, y, 3.3), (-16, y + d * .56, 3.3), .05, 'metal')) for y, d in ((14.6, 1), (43.4, -1))]; [S.add(tr[0] + (-16, y, 3.05), tr[1], 'red', True) for y in (15.55, 42.45) for tr in [torus(.23, .012)]]; S.build('court', lambda n: P('court', (.62, .22, .06), .6) if n == 'court' else gm(n))
        # beach life
        U = [umbrella(i, c) for i, c in enumerate([(.75, .04, .05), (.80, .50, .03), (.03, .24, .52), (.80, .78, .72), (.03, .38, .34), (.76, .16, .34)])]; n = 60; x = q.uniform(-18.6, -12.6, n); y = q.uniform(-120, 260, n); k = ~((x > -20) & (y > 12) & (y < 63) & (y < 46) | ((y > 55) & (y < 63))); x, y = x[k], y[k]; n = len(x); scatter('umbrellas', U, np.stack([x, y, 0 * x + .08], 1), np.stack([0 * x, 0 * x, q.uniform(0, 6.28, n)], 1), np.ones(n), q.integers(0, 6, n))
        S = Soup(); S.box(-175, -20, -78, -66, 3.2, 3.6, 'wood'); [S.tube((x, y, -1), (x, y, 3.2), .2, 'wood') for x in range(-170, -20, 9) for y in (-77, -67)]; [S.box(-150 + i * 13, -141 + i * 13, -76, -69, 3.6, q.uniform(6, 9), str(q.choice(['coral', 'sun', 'white', 'sky'])), .05) for i in range(9) if i not in (2, 3)]; S.build('pier', gm); S = Soup(); N_ = 24; R = 15.
        for k in range(N_): a0, a1 = 2 * np.pi * k / N_, 2 * np.pi * (k + 1) / N_; p = lambda a, r, x: np.array([x, r * np.cos(a), r * np.sin(a)]); [S.tube(p(a0, R, x), p(a1, R, x), .10, 'white', 6) for x in (-.8, .8)]; [S.tube((x, 0, 0), p(a0, R, x), .05, 'white', 5) for x in (-.8, .8)]; c = p(a0, R, 0); S.box(-.7, .7, c[1] - .7, c[1] + .7, c[2] - 1.7, c[2] - .3, ('red', 'yellow', 'teal', 'pink')[k % 4], .1)
        o = S.build('ferris', gm, loc=(-118, -72, 20.6)); bake(o, 'rotation_euler', np.stack([s.fr * .10, 0 * s.fr, 0 * s.fr], 1)); S = Soup(); [S.tube((-118 + dx, -72 + dy, 3.5), (-118 + dx, -72, 20.6), .3, 'white', 8) for dx in (-1.4, 1.4) for dy in (-7, 7)]; S.build('ferrislegs', gm); s.gulls(q)
    def gulls(s, q):
        v, f = ball(1., 14); V = [v * (.09, .24, .08)]; F = [f[0]]; n0 = len(v); a = np.linspace(-1, 1, 15); up = .13 * np.sin(np.abs(a) * 2.6) - .05 * a ** 2; w = .15 * (1 - np.abs(a) ** 2.2) + .012; W = np.concatenate([np.stack([a * .62, w * .6 - .10 * np.abs(a), up], 1), np.stack([a * .62, -w - .10 * np.abs(a), up - .01], 1)]); j = np.arange(14); V.append(W); F.append(np.stack([j, j + 1, j + 16, j + 15], 1) + n0); m, t = material('gull'); 
        if t: x = t.sep(t.ob())[0]; t.out(t.pbr(t.mix(t.rng(t.m('ABSOLUTE', x), .34, .5), (.80, .79, .77, 1), (.10, .10, .11, 1)), .7))
        me = mesh('gull', np.concatenate(V), np.concatenate(F), mats=m)
        for k in range(9): cx, cy, r, w_, ph, z = q.uniform(-9, 5), q.uniform(-6, 48), q.uniform(3, 8), q.choice((-1, 1)) * q.uniform(.5, .9), q.uniform(0, 6.28), q.uniform(4.6, 7.6); a = w_ * s.fr + ph; o = obj(me, 'gull'); bake(o, 'location', np.stack([cx + r * np.cos(a), cy + r * np.sin(a), z + .3 * np.sin(2 * s.fr + ph)], 1)); bake(o, 'rotation_euler', np.stack([0 * a, 0 * a - np.sign(w_) * .35, a if w_ > 0 else a + math.pi], 1))
    def market(s, T):
        H = 4.6; S = Soup(); m = 'white2'
        for x0, x1, y0, y1, z0, z1 in ((34.2, 48.5, 73.7, 74.1, 3.3, 7.4), (51.5, 68, 73.7, 74.1, 3.3, 7.4), (48.5, 51.5, 73.7, 74.1, 3.0, 7.4), (34.2, 35, 73.7, 74.1, 0, 3.3), (67, 68, 73.7, 74.1, 0, 3.3), (34.2, 48, 29.8, 30.2, 0, 7), (52, 68, 29.8, 30.2, 0, 7), (48, 52, 29.8, 30.2, 3.4, 7), (34.05, 34.35, 30, 74, 0, 7), (67.9, 68.2, 30, 74, 0, 7)): S.box(x0, x1, y0, y1, z0, z1, m)
        S.box(34, 68.2, 29.7, 74.2, 7.0, 7.2, 'roof'); S.box(35, 48.5, 73.75, 74.0, 0, .4, 'dark'); S.box(51.5, 67, 73.75, 74.0, 0, .4, 'dark'); [S.box(x - .04, x + .04, 73.8, 74.02, .4, 3.3, 'metal') for x in list(np.arange(35, 48.6, 2.25)) + list(np.arange(51.5, 67.1, 2.21))]; S.box(35, 48.5, 73.88, 73.91, .4, 3.3, 'glassd'); S.box(51.5, 67, 73.88, 73.91, .4, 3.3, 'glassd'); S.box(34.2, 68, 74.1, 74.22, 3.6, 3.75, 'red'); S.box(47.6, 52.4, 74.1, 76.0, 3.05, 3.22, 'red', .02); [S.box(x, x + .12, 73.6, 74.12, 0, 3.0, 'metal') for x in (48.4, 51.48)]
        S.box(34.3, 68, 30.1, 73.8, H, H + .05, 'ceil'); S.box(48.0, 52.0, 29.92, 30.02, 1.5, 3.4, 'shutter'); S.box(47.9, 52.1, 29.75, 30.25, 3.35, 3.75, 'metal', .03); [S.box(x, x + .1, 29.7, 30.3, 0, 3.4, 'metal') for x in (47.92, 51.98)]; S.box(47.9, 52.1, 29.90, 30.04, 1.44, 1.52, 'dark')
        for x in (41.6, 45.7, 50., 54.3, 58.4, 62.7): [S.box(x - .30, x + .30, y, y + 1.18, H - .012, H - .004, 'tubew') for y in np.arange(33, 73, 2.44)]
        for i, (xa, xb) in enumerate(SHELF):
            c = (xa + xb) / 2; S.box(c - .02, c + .02, 36, 66, .1, 2.12, 'peg'); S.box(xa, xb, 36, 66, .03, .14, 'dark'); [S.box(xa, xb, y - .02, y + .02, .1, 2.12, 'white') for y in np.arange(36, 66.1, 3.)]
            for z in (.16, .58, .98, 1.36, 1.72): S.box(xa + .02, xb - .02, 36, 66, z - .025, z, 'white'); [S.box(x - .008, x + .008, 36, 66, z - .035, z + .012, 'price') for x in (xa + .01, xb - .01)]
            for y in (35.6, 66.02): S.box(xa, xb, y, y + .38, .03, 2.1, 'white', .01)
            S.box(c - .45, c + .45, 66.42, 66.46, 2.5, 3.3, 'aisleb'); S.quad((c + .44, 66.465, 2.52), (c - .44, 66.465, 2.52), (c - .44, 66.465, 3.28), (c + .44, 66.465, 3.28), 'aisle', uv=np.array([(0, 0), (1, 0), (1, 1), (0, 1)])); [S.tube((c + a, 66.44, 3.3), (c + a, 66.44, H), .006, 'metal', 4) for a in (-.35, .35)]
        for xa, xb in ((37.6, 41), (43, 46.4), (54, 57.4), (59, 62.4)): S.box(xa, xb, 69.6, 70.5, .03, .90, 'white', .02); S.box(xa, xb, 69.55, 70.55, .90, .95, 'dark', .01); S.box(xb - .5, xb - .1, 69.9, 70.2, .95, 1.35, 'dark', .02); S.tube((xa + .2, 70.4, .95), (xa + .2, 70.4, 2.3), .02, 'metal', 6); S.box(xa, xa + .4, 70.3, 70.5, 2.2, 2.5, 'lampw', .02)
        S.box(51.14, 52.5, 65.94, 67.06, .03, .62, 'wood', .02); S.box(51.10, 52.54, 65.90, 67.10, .62, .80, 'wood', .01); S.box(51.16, 52.48, 65.96, 67.04, .70, .805, 'green')
        for (x, y) in ((44.6, 67.8), (56.6, 67.7), (60.8, 67.8), (47.3, 68.6) if False else (40.4, 67.8)): S.box(x - .8, x + .8, y - .6, y + .6, .03, .66, 'wood', .02); S.box(x - .84, x + .84, y - .64, y + .64, .66, .82, 'wood', .01)
        for x in np.arange(35.2, 46, 2.4): S.box(x, x + 2.3, 30.3, 31.1, .05, 2.2, 'white', .03); S.box(x + .1, x + 2.2, 31.1, 31.13, .3, 2.0, 'coolg')
        S.build('market', s.mk); GR.plane('mfloor', 34.2, 68, 30, 74, .035, s.mk('floor')); GR.plane('ramp', 47.8, 52.2, 28.6, 30.1, .02, getm('concrete')); s.mlights = []
        for x, w, e in ((50., 1.6, 400), (41.6, 3., 480), (45.7, 2., 380), (54.3, 2., 380), (58.4, 3., 480)):
            for y in (42.5, 60.5): L = bpy.data.lights.new('ml', 'AREA'); L.shape = 'RECTANGLE'; L.size, L.size_y = w, 17.; L.energy = e; L.color = (.93, 1., .93); o = obj(L, 'ml', loc=(x, y, H - .03)); o.visible_camera = False; o.visible_glossy = False; s.mlights.append(o)
        A = products(); q = np.random.default_rng(12); M = [p for k in ('low', 'mid', 'high') for p in A[k]]; ix = {id(p[0]): i for i, p in enumerate(M)}; pos, rz, id_ = [], [], []
        for si, (xa, xb) in enumerate(SHELF):
            for sd, x in ((-1, xa), (1, xb)):
                hero = (si == 2 and sd == 1) or (si == 3 and sd == -1)
                for z, kind, hmax in ((.16, 'low', .38), (.58, 'low', .36), (.98, 'mid', .34), (1.36, 'mid', .32), (1.72, 'high', .4)):
                    y = 36.1
                    while y < 65.8:
                        p = A[kind][int(q.integers(len(A[kind])))]; nf = int(q.integers(2, 6))
                        for _ in range(nf):
                            if y + p[1] > 65.9: break
                            if q.random() > .03: [((pos.append((x - sd * (.055 + p[2] / 2 + r_ * p[2] * 1.05), y + p[1] / 2, z)), rz.append((0, 0, sd * math.pi / 2 + q.normal(0, .03))), id_.append(ix[id(p[0])]))) for r_ in range(2 if hero else 1)]
                            y += p[1] * 1.03
                        y += .015
        scatter('goods', [p[0] for p in M], pos, rz, None, id_); s.O, s.B = C.groceries(); big = [carton(.30, .11, .42, k, f'big{k}') for k in (56, 1, 2, 60, 6, 62, 3, 9, 57, 0, 4, 61)]
        for b in s.B: tr = [C.faller(b, t) for t in s.fr]; o = obj(big[b[4]], 'fall'); p = np.array([a for a, _ in tr]); r = np.array([e for _, e in tr]); r[:, 2] += -np.sign(b[1][0]) * math.pi / 2 * -1; bake(o, 'location', p - (0, 0, .0)); bake(o, 'rotation_euler', r)
        v, f = ball(.044, 22); th = np.arctan2(v[:, 1], v[:, 0]); om, t = material('orange')
        if t: ob = t.ob(); n = t.voro(ob, 340.); t.out(t.pbr(t.mix(t.noise(ob, 30, 3), (.80, .24, .010, 1), (.90, .36, .022, 1)), .36, **{'Normal': t.bump(n, .0009, .5), 'Subsurface Weight': .12, 'Subsurface Scale': .01}))
        me = mesh('orange', v * (1, 1, .95), f[0], mats=om)
        for o_ in s.O: tr = [C.orange(o_, t) for t in s.fr]; o = obj(me, 'orange'); bake(o, 'location', np.array([a for a, _ in tr])); bake(o, 'rotation_euler', np.array([(-e, 0, 0) for _, e in tr]))
        for (x, y), c in zip(((44.6, 67.8), (56.6, 67.7), (60.8, 67.8), (40.4, 67.8)), ((.45, .02, .02), (.20, .38, .04), (.78, .62, .05), (.32, .05, .20))): n = 170; fr_ = mesh(f'fruit{x}', v * .95, f[0], mats=P(f'fruit{x}', c, .3)); a, b = q.uniform(-.78, .78, n), q.uniform(-.56, .56, n); scatter(f'fr{x}', [fr_], np.stack([x + a, y + b, .84 + .20 * (1 - (a / .8) ** 2) * (1 - (b / .6) ** 2) * q.random(n)], 1), q.uniform(0, 6.28, (n, 3)))
        D = Soup(); D.box(-.75, .75, -.02, .02, .06, 3.0, 'glassd'); [D.box(a, a + .05, -.03, .03, .04, 3.0, 'metal') for a in (-.75, .70)]; [D.box(-.75, .75, -.03, .03, z, z + .06, 'metal') for z in (.04, 2.95)]; D.box(.60, .64, -.06, .06, .9, 1.4, 'steel'); op = C.bump(s.fr, 13.35, 13.95, 15.3, 15.9) * 1.42
        for sg in (-1, 1): o = D.build(f'door{sg}', gm); bake(o, 'location', np.stack([50 + sg * (.75 + op), 0 * op + (73.98 if sg < 0 else 73.93), 0 * op], 1))
        me = letters('SUPERMARKET', 1.55, .09, s.mk('letter'), 'supersign'); obj(me, 'supersign', loc=(50.6, 74.22, 5.45), rot=(rad(90), 0, math.pi)); cw = cartmesh(); [obj(cw, 'cart', loc=(x, y, 0), rot=(0, 0, a)) for x, y, a in ((41.6, 60.75, 0), (45.6, 40.2, 3.14), (54.3, 47.2, 3.14), (54.2, 58.8, 0), (62.6, 54.2, 3.14), (47.2, 72.2, 1.2), (47.2, 72.7, 1.2), (47.2, 73.2, 1.2), (37.2, 27.8, .4))]
    def mk(s, n):
        d = dict(white2=lambda: stucco('mk', (.74, .72, .67), .35), ceil=lambda: ceilm(), shutter=lambda: shutterm(), peg=lambda: P('peg', (.62, .61, .58), .6, **{'Emission Color': (.62, .61, .58, 1), 'Emission Strength': .22}), price=lambda: pricem(), aisleb=lambda: P('aisleb', (.02, .25, .12), .5), coolg=lambda: emit('coolg', (.75, .92, 1.), .8, (.1, .12, .13), .06), floor=lambda: floorm(), letter=lambda: emit('letter', (1., .05, .04), .30, (.66, .02, .025), .3)); return d[n]() if n in d else gm(n)
    def garage(s):
        S = Soup(); W = lambda x0, x1, y0, y1, z0, z1, m='gwall', b=0.: S.box(x0, x1, y0, y1, z0, z1, m, b); W(83.7, 84.1, 6, 24, 0, 5.5); W(68, 84, 5.8, 6.2, 0, 5.5); W(68, 84, 23.8, 24.2, 0, 5.5); W(67.8, 68.2, 5.8, 9.5, 0, 5.5); W(67.8, 68.2, 20.5, 24.2, 0, 5.5); W(67.8, 68.2, 9.5, 20.5, 3.75, 5.5); W(67.7, 84.2, 5.7, 24.3, 5.5, 5.72, 'roof'); W(67.68, 68.0, 5.7, 24.3, 5.45, 5.85, 'trimw', .03); W(68.1, 84, 6, 24, 0, .015, 'gfloor'); W(67.72, 68.1, 9.4, 20.6, 3.45, 3.95, 'shutter', .03)
        [W(67.9, 68.0, y, y + .09, 0, 3.6, 'metal') for y in (9.45, 20.46)]; W(67.45, 67.8, 9.9, 20.1, 4.02, 5.38, 'dark', .04); S.quad((67.44, 20.0, 4.10), (67.44, 10.0, 4.10), (67.44, 10.0, 5.30), (67.44, 20.0, 5.30), 'shotc', uv=np.array([(0, 0), (1, 0), (1, 1), (0, 1)])); W(82.4, 83.6, 8.6, 21.4, .02, .92, 'red', .03); W(82.3, 83.6, 8.5, 21.5, .92, .98, 'wood', .01); [W(82.38, 82.40, y, y + 1.3, z, z + .24, 'steel', .01) for y in np.arange(8.9, 20.5, 1.5) for z in (.12, .40, .66)]; W(83.62, 83.7, 9.4, 20.6, 1.3, 3.1, 'pegd'); q = np.random.default_rng(6)
        for y in np.arange(9.6, 20.4, .26): L = q.uniform(.18, .42); z = q.choice([1.75, 2.35, 2.95]); S.tube((83.58, y, z), (83.58, y, z - L), .012 + .01 * q.random(), 'steel', 6); S.box(83.55, 83.61, y - .03, y + .03, z - .02, z + .05, 'steel')
        S.box(82.6, 83.1, 14.2, 15.7, .98, 1.38, 'silverp', .03); [S.add(lathe([(.001, 0), (.10, .01), (.14, .0), (.15, .02)], 20, False)[0][:, [2, 0, 1]] * (-1, 1, 1) + (82.59, y, 1.17), lathe([(.001, 0), (.10, .01), (.14, .0), (.15, .02)], 20, False)[1], 'dark', True) for y in (14.48, 15.42)]; S.tube((82.85, 14.3, 1.38), (82.85, 14.3, 1.55), .015, 'steel'); S.tube((82.85, 14.3, 1.55), (82.85, 15.6, 1.55), .015, 'steel'); S.tube((82.85, 15.6, 1.55), (82.85, 15.6, 1.38), .015, 'steel')
        [S.tube((x, 8.5, 5.2), (x, 21.5, 5.2), .035, 'tubep', 10) for x in (71.5, 77.)]; S.tube((80.5, 8.5, 5.0), (80.5, 21.5, 5.0), .03, 'tubew', 10); S.tube((67.7, 15, 5.7), (67.2, 15, 6.15), .03, 'dark'); S.tube((67.2, 15, 6.15), (66.6, 15, 6.05), .03, 'dark'); v, f = lathe([(.05, .22), (.10, .18), (.36, 0), (.35, .0)], 24, False); S.add(v + (66.55, 15, 5.82), f, 'dark', True); S.add(ball(.07)[0] + (66.55, 15, 5.86), ball(.07)[1], 'lampw', True); W(67.2, 67.8, 21.4, 22.6, 2.7, 3.5, 'metal', .04); W(67.76, 67.8, 6.7, 8.6, 1.4, 2.9, 'win'); [S.tube((67.72, y, 1.4), (67.72, y, 2.9), .015, 'dark', 6) for y in np.arange(6.8, 8.7, .2)]
        for x, y, z in ((65.2, 7.6, .12), (65.2, 7.6, .36), (65.25, 7.55, .60), (66.1, 8.3, .12), (66.1, 8.3, .36)): t_ = torus(.24, .10); S.add(t_[0] * (1, 1, 1.1) + (x, y, z), t_[1], 'rubber', True)
        for x, y, m in ((66.4, 22.6, 'teal'), (65.7, 23.2, 'red')): v, f = lathe([(.001, 0), (.28, 0), (.29, .02), (.28, .30), (.295, .31), (.28, .32), (.28, .58), (.295, .59), (.28, .60), (.28, .86), (.29, .88), (.001, .87)], 24, False); S.add(v + (x, y, 0), f, m, True)
        for y in np.arange(4.2, 5.4, .3): pass
        S.box(56.5, 58.6, 28.0, 29.5, .2, 1.45, 'green', .04); S.box(56.45, 58.65, 27.95, 29.55, 1.45, 1.52, 'dark', .02); [S.box(60.2 + i % 2 * .02, 61.4, 28.2, 29.4, .02 + i * .15, .13 + i * .15, 'wood', .005) for i in range(6)]; [S.box(44 + a, 44.6 + a, 28.6, 29.2, .02 + b, .5 + b, 'card', .01) for a, b in ((0, 0), (.7, 0), (.3, .5), (-1.4, 0))]
        S.build('garage', lambda n: stucco('gw', (.40, .37, .35), .8) if n == 'gwall' else P('gfloor', (.20, .19, .185), .30, var=.35) if n == 'gfloor' else shutterm() if n == 'shutter' else picmat('shotcaller', .35, .42) if n == 'shotc' else P('pegd', (.05, .05, .06), .7) if n == 'pegd' else P('silverp', (.42, .43, .45), .3, .6) if n == 'silverp' else gm(n)); s.glights = []
        for x, col, e, sz in ((75., (.66, .22, 1.), 420., 9.), (80.5, (.95, .9, 1.), 150., 6.)): L = bpy.data.lights.new('gl', 'AREA'); L.shape = 'RECTANGLE'; L.size, L.size_y = 1., sz; L.energy = e; L.color = col; o = obj(L, 'gl', loc=(x, 15, 5.0)); o.visible_camera = False; s.glights.append(o)
        L = bpy.data.lights.new('gs', 'SPOT'); L.energy = 260.; L.color = (1., .72, .40); L.spot_size = 1.9; L.spot_blend = .6; L.shadow_soft_size = .1; s.glights.append(obj(L, 'gs', loc=(66.55, 15, 5.8)))
    def traffic(s, T):
        q = np.random.default_rng(14); ev = K.everyday(); pk = {c: K.build('pickup', c) for c in ('red', 'white', 'blue')}; cop = K.build('cruiser', 'black'); E = -math.pi / 2; put = lambda m, x, y, a: obj(m, 'car', loc=(x, y, 0), rot=(0, 0, a))
        for y in np.arange(-150, 420, 6.4):
            if not (8 < y < 34 or 38 < y < 50 or 54 < y < 66 or 70 < y < 90 or 90 < y < 105) and q.random() > .16: put(ev[int(q.integers(5))] if q.random() < .8 else pk[str(q.choice(list(pk)))], 18.85, y, 0)
            if not (44 < y < 66 or 8 < y < 17) and q.random() > .2: put(ev[int(q.integers(5))] if q.random() < .8 else pk[str(q.choice(list(pk)))], 7.2, y, math.pi)
        put(K.build('bus', 'white'), 18.6, 97.5, 0); put(K.build('taco', 'white'), 18.6, 43.6, 0); put(cop, 35.2, 75.9 - .4, E); put(pk['blue'], 41.6, 75.5, E); put(ev[4], 58.5, 75.5, E); put(ev[1], 64, 75.5, E); put(ev[3], 39.8, 27.2, 0); put(pk['white'], 62.4 - .2, 6.6, 1.4); put(ev[2], 31., 27.2, 0)
        for x, y0, ta, v, m in ((9.7, 70, 4, -9.5, ev[1]), (9.7, 120, 8, -9, pk['red']), (9.7, 150, 20, -9, ev[3]), (9.7, 215, 14, -9, ev[4]), (9.7, 78, 25.5, -9.5, ev[1]), (9.7, 120, 26.5, -10, ev[2]), (9.7, 150, 27.5, -9, pk['white']), (16.3, 40, 7, 9, ev[4]), (16.3, 90, 2, 9, ev[0]), (16.3, 85, 17, 9.5, ev[2]), (16.3, 128, 24, 12, ev[1]), (16.3, -6, 9.0, 0, ev[3]) if False else (16.3, 160, 24, 13, ev[4])):
            o = obj(m, 'mover', rot=(0, 0, 0 if v > 0 else math.pi)); y = y0 + v * (s.fr - ta); hide = np.zeros(C.NF, bool); bake(o, 'location', np.stack([0 * y + x, y, 0 * y], 1))
            if x > 13: c = np.array([C.CR(t) for t in s.fr]); near = (s.fr > 24.4) & (np.abs(c[:, 1] - y) < 9); assert not near.any(), ('car in the cruiser lane', y0, s.fr[near][:3])
        pc = obj(K.build('sedan80', 'purple'), 'purple', rot=(0, 0, math.pi / 2)); bake(pc, 'location', np.array([(C.car_x(t), 15., 0) for t in s.fr])); s.cop = obj(cop.copy(), 'towcar'); M = np.tile(np.eye(4), (C.NF, 1, 1))
        for i, t in enumerate(s.fr): c, h = C.CR(t), C.cr_heading(t); M[i, :3, :3] = C.Rz(math.atan2(-h[0], h[1])) @ C.Rx(.004 * math.sin(6 * t)); M[i, :3, 3] = (c[0], c[1], .006 * math.sin(9 * t))
        import film as FM; FM.key(s.cop, M); on = s.fr > 21.3
        for n, ph in (('barR', 0), ('barB', .5)): nd = [k for k in K.mats(n).node_tree.nodes if k.type == 'BSDF_PRINCIPLED'][0]; u = (s.fr * 3.2 + ph) % 1.; v = np.where(on, 1.5 + 55. * ((u < .16) | ((u > .24) & (u < .38))), .6); bake(K.mats(n).node_tree, f'nodes["{nd.name}"].inputs["Emission Strength"].default_value', v)
        s.bl = []
        for n, x, col, ph in (('br', -.35, (1., .03, .03), 0), ('bb', .35, (.05, .14, 1.), .5)): L = bpy.data.lights.new(n, 'POINT'); L.color = col; L.shadow_soft_size = .15; o = obj(L, n, loc=(x, -.45, 1.85), parent=s.cop); u = (s.fr * 3.2 + ph) % 1.; bake(L, 'energy', np.where(on, 260. * ((u < .16) | ((u > .24) & (u < .38))), 0)); s.bl.append(o)
        L = bpy.data.lights.new('eye', 'AREA'); L.size = .55; L.color = (1., .95, .90); bake(L, 'energy', 2.6 * C.bump(s.fr, 15.9, 16.4, 18.1, 18.5) + .001); s.eye = obj(L, 'eye', loc=(-.28, .34, .05), rot=(rad(-18), rad(-16), 0), parent=s.F.cam); s.eye.visible_camera = False; s.eye.visible_glossy = True                 # a soft panel carried by the camera for the close-ups
        for sx in (-.62, .62): L = bpy.data.lights.new('hl', 'SPOT'); L.energy = 900; L.color = (1., .88, .68); L.spot_size = 1.1; L.spot_blend = .5; o = obj(L, 'hl', loc=(sx, 2.5, .7), rot=(rad(84), 0, 0), parent=s.cop); s.bl.append(o)
    def can(s, T):
        m, t = material('zero')
        if t: c = t.img('can.png', t.uv()); t.out(t.pbr(c, .22, .55, **{'Coat Weight': .5, 'Coat Roughness': .06}))
        pr = [(.001, -.052), (.023, -.056), (.024, -.061), (.0325, -.050), (.033, -.046), (.033, .046), (.0265, .058), (.0265, .061), (.024, .0605), (.0235, .056), (.001, .056)]; n = 40; v, f = lathe(pr, n, False); u = np.arange(n) / n; j = np.arange(n); L = []; mi = []; q = f[0]; z = np.array([p[1] for p in pr]); 
        UV = []
        for a in q: r0, c0 = divmod(int(a[0]), n); u0, u1 = c0 / n, (c0 + 1) / n; v0, v1 = [(z[k] + .05) / .10 for k in (r0, r0 + 1)]; UV += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; mi.append(0 if 2 < r0 < 6 else 1)
        o = obj(mesh('can', v, q, uv=np.clip(np.array(UV), 0, 1), mats=[m, getm('steel')], mi=mi), 'can'); import film as FM; FM.key(o, T['can'][:, 1]); s.canobj = o
        q = np.random.default_rng(3); v, f = ball(1., 10); me = mesh('drop', v, f[0], mats=dropm()); top = T['can'][:, 1, :3, 3] + T['can'][:, 1, :3, 2] * .062
        rts = np.array([C.root(t)[0] for t in s.fr])
        for k in range(420):
            t0 = C.T_CRACK + (q.random() ** 2.2) * .46; r = q.uniform(.0006, .0021) * (1.7 if k % 8 == 0 else 1); f0 = t0 * C.FPS; at = lambda A, f: np.stack([np.interp(f, np.arange(C.NF), A[:, j]) for j in range(A.shape[1])], -1); p0 = at(top, f0) + q.normal(0, .006, 3); u = s.fr - t0; go = rts - at(rts, f0); a_ = q.uniform(0, 6.28); sp_ = q.uniform(.12, .75); up = q.uniform(.9, 2.6); vel = np.array([math.cos(a_) * sp_, math.sin(a_) * sp_ + .25, up]); dr = (1 - np.exp(-3.2 * np.maximum(u, 0))) / 3.2; p = p0 + go * np.exp(-.9 * np.maximum(u, 0))[:, None] + vel * dr[:, None] + np.array([0, 0, -3.6]) * (u ** 2)[:, None]; on = (u >= -.02) & (u < .75); p[~on] = (0, 0, -9); o = obj(me, 'drop', scl=r); bake(o, 'location', p); FM.show(o, on)
        fm = mesh('foam', v, f[0], mats=P('foam', (.88, .80, .70), .45, **{'Subsurface Weight': .3, 'Subsurface Scale': .004}))
        for k in range(46):                                                                       # foam climbs out of the opening and slides down the side
            t0 = C.T_CRACK - .01 + .16 * q.random(); a = q.uniform(0, 6.28); d = .021 * q.random() ** .6; r = q.uniform(.0040, .0085); u = np.clip((s.fr - t0) / .12, 0, 1); sl = np.clip(s.fr - t0 - .25, 0, .5) * (k % 3 == 0) * .09; M = T['can'][:, 1]; loc = np.stack([np.cos(a) * (d + (.0335 - d) * (sl > 0)) + 0 * u, np.sin(a) * (d + (.0335 - d) * (sl > 0)) + 0 * u, .057 + (.006 + .012 * q.random()) * u - sl], 1); o = obj(fm, 'foam'); bake(o, 'location', np.einsum('nij,nj->ni', M[:, :3, :3], loc) + M[:, :3, 3]); bake(o, 'scale', np.repeat((r * np.maximum(u, .01))[:, None], 3, 1)); FM.show(o, (s.fr >= t0) & (s.fr < 17.6))
    def set(s, i):
        t = i / C.FPS; s.sky.set(i); s.crowd.set(i)
        if i < 480 or i > 620: s.sea.set(t)
        inn = 13.0 < t < 20.6
        for o in s.mlights: o.hide_render = not inn
        s.eye.hide_render = not 15.9 < t < 18.5
        for o in s.glights: o.hide_render = not 19.4 < t < 27
        for o in s.bl: o.hide_render = not t > 21.2
def flagm():
    m, t = material('flagm')
    if t: c = t.img('flag.png', t.uv()); t.out(t.n('ShaderNodeMixShader', {0: .45, 1: t.pbr(c, .8), 2: t.n('ShaderNodeBsdfTranslucent', {0: c})}))
    return m
def dropm():
    m, t = material('drop')
    if t: t.out(t.pbr((.95, .92, .88, 1), .05, **{'Transmission Weight': .6, 'IOR': 1.33, 'Emission Color': (1, 1, 1, 1), 'Emission Strength': .30}))
    return m
def ceilm():
    m, t = material('ceil')
    if t: x, y, z = t.sep(t.pos())[:]; jx, jy = t.m('PINGPONG', x, .305), t.m('PINGPONG', y, .61); j = t.m('LESS_THAN', t.m('MINIMUM', jx, jy), .012); n = t.noise(t.pos(), 90, 3, .7); c = t.mix(j, t.mix(t.rng(n, .4, .6), (.60, .60, .57, 1), (.72, .72, .69, 1)), (.34, .34, .33, 1)); t.out(t.pbr(c, .9, **{'Emission Color': c, 'Emission Strength': .62}))          # light bounced up from the pale floor, painted in instead of traced
    return m
def floorm():
    """Waxed vinyl tile under strip light: long soft reflections, scuffs, a red guide line."""
    m, t = material('mfloor')
    if t: p = t.pos(); x, y, z = t.sep(p)[:]; k = t.n('ShaderNodeTexWhiteNoise', {0: t.n('ShaderNodeCombineXYZ', {0: t.m('FLOOR', t.m('DIVIDE', x, .46)), 1: t.m('FLOOR', t.m('DIVIDE', y, .46))}).outputs[0]}, noise_dimensions='3D').outputs[0]; ch = t.m('MODULO', t.m('ABSOLUTE', t.add(t.m('FLOOR', t.m('DIVIDE', x, .46)), t.m('FLOOR', t.m('DIVIDE', y, .46)))), 2.); c = t.mix(ch, (.66, .65, .61, 1), (.52, .53, .50, 1)); c = t.hsv(c, .5, 1, t.rng(k, 0, 1, .92, 1.06)); sp = t.noise(p, 70, 3, .7); c = t.mix(t.rng(sp, .56, .66, 0, .35), c, (.32, .31, .29, 1)); n = t.noise(p, 1.6, 5, .65); j = t.m('LESS_THAN', t.m('MINIMUM', t.m('PINGPONG', x, .23), t.m('PINGPONG', y, .23)), .0025); c = t.mix(t.mul(j, .6), c, (.2, .19, .18, 1)); t.out(t.pbr(c, t.rng(n, .3, .75, .10, .34), **{'Normal': t.bump(n, .004, .3), 'Coat Weight': .4, 'Coat Roughness': .07}))
    return m
def shutterm():
    m, t = material('shutter')
    if t: p = t.pos(); z = t.sep(p)[2]; w = t.m('SINE', t.mul(z, 78.)); n = t.noise(p, 3, 5, .7); t.out(t.pbr(t.mix(t.rng(n, .4, .7), (.46, .46, .45, 1), (.26, .22, .19, 1)), t.rng(n, .3, .7, .34, .6), .75, Normal=t.bump(w, .014, .9)))
    return m
def pricem():
    m, t = material('price')
    if t: x, y, z = t.sep(t.pos())[:]; f = t.m('FRACT', t.m('DIVIDE', y, .21)); tag = t.m('LESS_THAN', f, .36); t.out(t.pbr(t.mix(tag, (.66, .64, .58, 1), t.mix(t.m('GREATER_THAN', t.m('FRACT', t.mul(y, 1.27)), .72), (.90, .88, .82, 1), (.86, .66, .04, 1))), .5))
    return m
def torus(R, r, n=28, k=12): a = np.arange(n) * 2 * np.pi / n; b = np.arange(k) * 2 * np.pi / k; v = np.stack([(R + r * np.cos(b))[None] * np.cos(a)[:, None], (R + r * np.cos(b))[None] * np.sin(a)[:, None], np.tile(r * np.sin(b), (n, 1))], -1).reshape(-1, 3); i = np.arange(n)[:, None]; j = np.arange(k); return v, [np.stack([i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k], -1).reshape(-1, 4)]
def umbrella(i, c):
    S = Soup(); S.tube((0, 0, 0), (0, 0, 2.2), .022, 'white', 8); a = np.arange(17) / 16 * 2 * np.pi; r = np.array([0, .5, 1., 1.30, 1.32]); z = np.array([2.30, 2.24, 2.04, 1.84, 1.70]); V = np.stack([r[:, None] * np.cos(a), r[:, None] * np.sin(a), z[:, None] - .04 * (np.arange(17) % 2)[None] * r[:, None]], -1).reshape(-1, 3); ii = np.arange(4)[:, None] * 17; j = np.arange(16); Fq = np.stack([ii + j, ii + 17 + j, ii + 18 + j, ii + 1 + j], -1); S.add(V, Fq[:, ::2].reshape(-1, 4), 'a', True); S.add(V, Fq[:, 1::2].reshape(-1, 4), 'b', True); S.box(.4, 1.0, -.95, .85, .16, .24, 'white', .02); S.box(-1.1, -.35, -1., .8, .012, .03, 'a')
    def mt(n):
        if n == 'white': return getm('white')
        m, t = material(f'umb{i}{n}'); 
        if t: q = c if n == 'a' else (.80, .78, .72); t.out(t.n('ShaderNodeMixShader', {0: .4, 1: t.pbr((*q, 1), .85), 2: t.n('ShaderNodeBsdfTranslucent', {0: (*q, 1)})}))
        return m
    o = S.build(f'umb{i}', mt); me = o.data; bpy.data.objects.remove(o); return me
def cartmesh():
    S = Soup(); L = lambda a, b, r=.006: S.tube(a, b, r, 'steel', 6)
    for z, w, y0, y1 in ((.98, .27, -.45, .42), (.56, .21, -.36, .34)): [L(a, b, .009) for a, b in (((-w, y0, z), (w, y0, z)), ((w, y0, z), (w * .9, y1, z)), ((w * .9, y1, z), (-w * .9, y1, z)), ((-w * .9, y1, z), (-w, y0, z)))]
    for u in np.linspace(-1, 1, 9): L((.27 * u, -.45, .98), (.21 * u, -.36, .56)); L((.243 * u, .42, .98), (.19 * u, .34, .56)); L((.21 * u, -.36, .56), (.19 * u, .34, .56))
    for v in np.linspace(0, 1, 13): [L((sx * (.27 - .027 * v), -.45 + .87 * v, .98), (sx * (.21 - .02 * v), -.36 + .70 * v, .56)) for sx in (-1, 1)]
    L((-.27, -.52, 1.02), (.27, -.52, 1.02), .014); [L((sx * .25, -.50, 1.02), (sx * .22, -.40, .16), .011) for sx in (-1, 1)]; [L((sx * .22, -.40, .16), (sx * .18, .40, .16), .011) for sx in (-1, 1)]; [S.tube((sx * .20 - .012, y, .06), (sx * .20 + .012, y, .06), .055, 'rubber', 14) for sx in (-1, 1) for y in (-.38, .38)]; o = S.build('cart', getm); me = o.data; bpy.data.objects.remove(o); return me
