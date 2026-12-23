"""The skater as Blender objects: one armature of free bones (each driven by its own rest-to-pose matrix), skinned meshes, strands, materials."""
from bl import *; import geo_head as GH
B = None
def data():
    global B
    if B is None: B = dict(np.load(GEO + 'body.npz'))
    return B
def st(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
SIDES = (('L', -1), ('R', 1)); NH = 7; HX = (-.055, 0., .055)
def joints():
    b = data(); J = {k[2:]: b[k] for k in b if k.startswith('J_')}; o = {k: J[k] for k in ('pelvis', 'spine', 'chest', 'neck', 'head')}
    for s, sx in SIDES:
        for a, q in (('cla', 'cla'), ('uarm', 'sho'), ('farm', 'elb'), ('hand', 'wri'), ('thigh', 'hip'), ('shin', 'knee'), ('foot', 'ank')): o[a + s] = J[q] * (sx, 1, 1)
        for i, y in enumerate(b['wheels']): o[f'wh{i}{s}'] = np.array([J['ank'][0] * sx, y, .038])
    for c in range(3):
        for k in range(NH): o[f'h{c}{k}'] = np.array([HX[c], -.098 - .012 * k ** .6, 1.609 - .078 * k])
    return o

# ------------------------------------------------------------------ materials
def skin():
    m, t = material('skin')
    if not t: return m
    ob = t.ob(); n = t.noise(ob, 38, 4, .6); p = t.noise(ob, 1100, 2, .6); f = t.voro(ob, 420, rnd=1.)
    c = t.mix(t.rng(n, .3, .7), (.52, .270, .165, 1), (.62, .345, .225, 1)); c = t.mix(t.mul(t.attr('blush'), .42), c, (.72, .20, .15, 1)); c = t.mix(t.mul(t.attr('shade'), .44), c, (.30, .125, .125, 1))
    c = t.mix(t.mul(t.rng(f, .13, .05), t.rng(t.noise(ob, 60, 2), .52, .66, 0, .35)), c, (.36, .17, .09, 1)); c = t.mix(t.mul(t.attr('lip'), .92), c, (.60, .070, .125, 1)); c = t.mix(t.mul(t.attr('line'), .9), c, (.030, .014, .012, 1)); c = t.mix(t.attr('cap'), c, (.040, .020, .011, 1)); c = t.mix(t.attr('nail'), c, (.80, .05, .22, 1))
    r = t.mix(t.attr('lip'), t.rng(n, .3, .7, .40, .54), .30); r = t.mix(t.attr('nail'), r, .10); b = t.bump(p, .00035, .55); b = t.bump(f, .0004, .25, b)
    t.out(t.pbr(c, r, **{'Normal': b, 'Subsurface Weight': .16, 'Subsurface Radius': (1., .32, .16), 'Subsurface Scale': .0075, 'Specular IOR Level': .45, 'Sheen Weight': .06, 'Coat Weight': t.mul(t.attr('nail'), .8)})); return m
def holo():
    """Metallised foil cloth with a thin interference film: silver-lilac that turns teal, pink and gold with the angle."""
    m, t = material('holo')
    if not t: return m
    ob = t.ob(); n = t.noise(ob, 5.5, 4, .6, .8); cr = t.noise(ob, 34, 3, .55, .5); wv = t.noise(t.scl(ob, (1, 1, 1)), 900, 1)
    lw = t.n('ShaderNodeLayerWeight', {'Blend': .5}).outputs['Facing']; h = t.m('FRACT', t.add(t.mul(lw, 1.3), t.mul(n, 1.5)))
    irid = t.ramp(h, [(0, (.80, .62, .86)), (.18, (.60, .55, .93)), (.34, (.36, .78, .88)), (.48, (.56, .93, .80)), (.62, (.93, .88, .74)), (.80, (.95, .56, .78)), (1, (.80, .62, .86))]); col = t.mix(t.rng(t.noise(ob, 9, 3), .35, .65, .45, .92), (.74, .70, .76, 1), irid)
    b = t.bump(cr, .005, .35); b = t.bump(wv, .0004, .3, b); t.out(t.pbr(col, t.rng(cr, .3, .7, .20, .30), .90, **{'Normal': b, 'Coat Weight': .35, 'Coat Roughness': .14, 'Thin Film Thickness': t.rng(n, .3, .7, 280, 560), 'Thin Film IOR': 1.42})); return m
def rib():
    m, t = material('rib')
    if not t: return m
    a = t.attr('ang'); s = t.m('SINE', t.mul(a, 118.)); ob = t.ob(); k = t.noise(ob, 1600, 2); c = t.mix(t.rng(s, -1, .6), (.36, .006, .065, 1), (.80, .022, .175, 1)); c = t.hsv(c, .5, 1, t.rng(k, .3, .7, .82, 1.12))
    b = t.bump(s, .0011, .9); b = t.bump(k, .0004, .6, b); t.out(t.pbr(c, .72, **{'Normal': b, 'Sheen Weight': .35, 'Sheen Roughness': .35, 'Sheen Tint': (1., .5, .7, 1), 'Specular IOR Level': .3})); return m
def hairmat(name='hair', mel=.70, red=.55):
    m, t = material(name)
    if not t: return m
    h = t.n('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'MELANIN'
    for k, v in (('Melanin', mel), ('Melanin Redness', red), ('Roughness', .30), ('Radial Roughness', .45), ('Coat', .0), ('Random Color', .35), ('Random Roughness', .2)):
        if k in h.inputs: h.inputs[k].default_value = v
    t.out(h); return m
def plain(name, col, rough=.5, metal=0., bump=0., scale=200., **k):
    m, t = material(name)
    if not t: return m
    if bump: k['Normal'] = t.bump(t.noise(t.ob(), scale, 3), bump, .6)
    t.out(t.pbr(col, rough, metal, **k)); return m
def eyemat():
    """One sphere: white, veined towards the corners, hazel-green iris with a dark ring, pupil; a wet coat. Local +y looks out."""
    m, t = material('eye')
    if not t: return m
    o = t.ob(); x, y, z = t.sep(o)[:]; r = t.m('SQRT', t.add(t.mul(x, x), t.mul(z, z))); a = t.m('ARCTAN2', z, x); fib = t.noise(t.n('ShaderNodeCombineXYZ', {0: t.mul(a, 6.), 1: t.mul(r, 2.)}).outputs[0], 3., 3); ir = t.ramp(t.add(t.rng(r, .10, .585), t.mul(t.m('SUBTRACT', fib, .5), .5)), [(0, (.20, .10, .025)), (.35, (.17, .13, .035)), (.7, (.085, .13, .070)), (.92, (.030, .045, .035)), (1, (.012, .016, .016))])
    w = t.mix(t.rng(r, .5, 1.), (.68, .64, .61, 1), (.60, .42, .37, 1)); c = t.mix(t.rng(r, .615, .57, 0, 1, True), w, ir); c = t.mix(t.rng(r, .245, .215, 0, 1, True), c, (.002, .002, .002, 1)); front = t.m('GREATER_THAN', y, 0.); c = t.mix(front, (.7, .6, .55, 1), c); t.out(t.pbr(c, .35, **{'Coat Weight': 1., 'Coat Roughness': .02, 'Coat IOR': 1.38, 'Specular IOR Level': .3})); return m
def gold(): return plain('gold', (.95, .62, .22), .22, 1.)

# ------------------------------------------------------------------ building
class Skater:
    def __init__(s, hair=True):
        b = data(); s.J = joints(); s.names = list(s.J); ar = bpy.data.armatures.new('rig'); s.arm = obj(ar, 'rig'); bpy.context.view_layer.objects.active = s.arm; bpy.ops.object.mode_set(mode='EDIT')
        for n in s.names: e = ar.edit_bones.new(n); e.head = s.J[n]; e.tail = Vector(s.J[n]) + Vector((0, 0, .05)); e.roll = 0
        bpy.ops.object.mode_set(mode='OBJECT'); s.rest = {n: np.array(ar.bones[n].matrix_local) for n in s.names}; s.parts = {}
        for p in s.arm.pose.bones: p.rotation_mode = 'QUATERNION'
        v = b['head_v']; z = v[:, 2]; k = st(1.490, 1.558, z); h = st(1.462, 1.505, z); s.skin('head', skin(), dict(head=k * h, neck=(1 - k) * h, chest=1 - h), {q: b['head_' + q] for q in ('lip', 'line', 'blush', 'shade', 'cap')})
        h_ = s.parts['head']; h_.shape_key_add(name='Basis'); kb = h_.shape_key_add(name='lid'); kb.data.foreach_set('co', GH.lids(v, 1.).astype(np.float32).ravel()); s.lid = h_.data.shape_keys
        o = s.skin('skin', skin(), s.w_body(b['skin_v']))
        s.skin('top', rib(), s.w_body(b['top_v'], arms=False), dict(ang=b['top_ang'])); s.skin('pants', holo(), s.w_pants(b['pants_v']))
        for i, p in enumerate(b['straps']): v, f = tube_along(p, .0026, 8, (2.1, .8)); s.mesh(f'strap{i}', v, f, plain('strap', (.72, .018, .15), .7), s.w_body(v, arms=False))
        v, f = tube_along(b['chain'], .00075, 4); s.mesh('chain', v, f, gold(), dict(neck=st(1.49, 1.53, v[:, 2]), chest=1 - st(1.49, 1.53, v[:, 2])))
        c, n = b['pend']; v, f = bevel_box(.017, .0022, .021, .0008); up = np.array([0, 0, 1.]); y = n; x = np.cross(y, up); x /= np.linalg.norm(x); zz = np.cross(x, y); v = v @ np.stack([x, y, zz]) + c + n * .0035 - zz * .012; s.mesh('pendant', v, f, plain('goldhammer', (.95, .62, .22), .3, 1., .0012, 420), dict(chest=np.ones(len(v))))
        v, f = np.zeros((0, 3)), []; S = Soup()
        for q in b['snaps']: d = np.array([np.sign(q[0]), 0, 0]) if abs(q[0]) > .1 else np.array([0, 1., 0]); S.tube(q - d * .004, q + d * .0025, .0062, 'x', 14)
        vv = np.concatenate(S.v); s.mesh('snaps', vv, S.f, plain('snap', (.62, .56, .50), .25, 1.), s.w_pants(vv))
        for sd, sx in SIDES:
            off = np.array([s.J['foot' + sd][0], 0, 0]); w = lambda q: {'foot' + sd: np.ones(len(q))}
            for k, mt in (('boot', plain('boot', (.86, .86, .87), .30, 0., .0006, 90, **{'Coat Weight': .4, 'Coat Roughness': .12})), ('frame', plain('frame', (.78, .79, .82), .26, .9))): s.skin(k, mt, w(b[k + '_v']), M=(sx, off), name=k + sd)
            S = Soup()
            for zc, hw, ys in ((.300, .058, -.016), (.238, .052, -.012)): a = np.linspace(-2.5, 2.5, 26); p = np.stack([hw * np.sin(a), ys + (hw + .010) * np.cos(a), zc + .004 * np.cos(a)], 1); q, f = tube_along(p, .0052, 6, (1, 2.4)); S.add(q, f, 'x', True)
            p = np.array([[.047 * np.cos(a), .062 + .012 * np.sin(a), .150 + .046 * np.sin(a)] for a in np.linspace(.15, np.pi - .15, 18)]); q, f = tube_along(p, .0048, 6, (1, 2.2)); S.add(q, f, 'x', True); S.box(.050, .064, -.016 - .012, -.016 + .020, .290, .311, 'x', .003); vv = np.concatenate(S.v) * (sx, 1, 1) + off; s.mesh('strapB' + sd, vv, S.f, plain('strapb', (.88, .06, .28), .35), w(vv))
            for i in range(4): v, f = lathe([(.006, -.0125), (.026, -.0125), (.034, -.0095), (.0375, -.004), (.038, 0), (.0375, .004), (.034, .0095), (.026, .0125), (.006, .0125)], 36); v = v[:, [2, 1, 0]] + s.J[f'wh{i}{sd}']; s.mesh(f'wheel{i}{sd}', v, [f[0][:, ::-1], f[1][:, ::-1]], wheelmat(), {f'wh{i}{sd}': np.ones(len(v))})
            H = np.stack([[np.cos(rad(35)), 0, np.sin(rad(35))], [0, 1, 0], -(np.array([np.sin(rad(35)), 0, -np.cos(rad(35))]))])
            for k in ('relax', 'open', 'grip', 'hook'):
                v = b[f'hand_{k}_v'] @ H + b['J_wri']; n = b[f'hand_{k}_n'] @ H; f = b[f'hand_{k}_f']; v, n = v * (sx, 1, 1), n * (sx, 1, 1); f = f if sx > 0 else f[:, ::-1]; a = st(.012, -.018, (v - b['J_wri'] * (sx, 1, 1)) @ np.array([-np.sin(rad(35)) * sx, 0, np.cos(rad(35))])); s.mesh(f'hand_{k}{sd}', v, f, skin(), {'hand' + sd: a, 'farm' + sd: 1 - a}, dict(nail=b[f'hand_{k}_nail']), n)
        s.eyes = []
        for i, c in enumerate(b['eye']):
            v, f = lathe([(1.0 * np.sin(a), 1.0 * np.cos(a)) for a in np.linspace(.001, np.pi - .001, 26)], 40, False); v = v[:, [0, 2, 1]]; s.eyes.append(obj(mesh(f'eye{i}', v, [f[0]], mats=eyemat()), f'eye{i}'))
        s.brow = curves_obj('brow', b['brow'], (.00025, .00008), plain('browm', (.060, .030, .016), .6)); s.lash = curves_obj('lash', b['lash'], (.00026, .00006), plain('lashm', (.006, .004, .004), .5)); s.hair = None
        if hair: s.H0 = b['hair'].astype(np.float32); s.hair = curves_obj('hair', s.H0, (.00066, .00020), hairmat()); s.hair_weights(s.H0, b['hair_front'])
        s.onhead = [s.brow, s.lash] + ([s.hair] if hair else [])
    def set_lids(s, a):
        """Upper lids down by a (1 = shut); the lashes ride on them."""
        L = data()['lash']; s.lash.data.points.foreach_set('position', GH.lids(L.reshape(-1, 3), a).astype(np.float32).ravel()); s.lash.data.update_tag()
    def w_body(s, v, arms=True):
        z = v[:, 2]; x = np.abs(v[:, 0]); J = s.J; W = {}; ar = np.zeros(len(v)); d = np.array([np.sin(rad(35)), 0, -np.cos(rad(35))]); Q = np.stack([x, v[:, 1], z], 1); sh = J['uarmR']; pr = (Q - sh) @ d; pe = (Q - J['farmR']) @ d; pw = (Q - J['handR']) @ d
        lat = st(.108, .182, x + .30 * (z - 1.40)) * st(1.24, 1.33, z + (x - .13) * 3 * (x > .17)); ar = lat * np.maximum(st(-.075, .060, pr), st(.185, .245, x)) if arms else 0 * z; cl = st(.07, .15, x) * st(1.36, 1.45, z) * (1 - ar) * .85; b = 1 - ar - cl
        hd = st(1.490, 1.558, z) * st(1.462, 1.505, z) * b; n = st(1.462, 1.505, z) * b - hd; c = st(1.17, 1.26, z) * b - n - hd; p = (1 - st(1.055, 1.16, z)) * b; W.update(head=hd, neck=n, chest=np.maximum(c, 0), pelvis=p, spine=np.maximum(b - n - hd - np.maximum(c, 0) - p, 0)); fa = st(-.030, .030, pe); ha = st(-.012, .012, pw)
        for sd, sx in SIDES: on = (np.sign(v[:, 0]) == sx) | ((v[:, 0] == 0) & (sx > 0)); W['uarm' + sd] = ar * (1 - fa) * on; W['farm' + sd] = ar * fa * (1 - ha) * on; W['hand' + sd] = ar * ha * on; W['cla' + sd] = cl * on
        return W
    def w_pants(s, v):
        z = v[:, 2]; W = {}; p = st(.875, 1.015, z + .10 * (np.abs(v[:, 0]) - .1) * 0); r = st(-.022, .022, v[:, 0]); k = st(.665, .520, z); W['pelvis'] = p
        for sd, w in (('L', 1 - r), ('R', r)): W['thigh' + sd] = (1 - p) * w * (1 - k); W['shin' + sd] = (1 - p) * w * k
        return W
    def skin(s, key, mat, W, attrs=None, M=None, name=None):
        b = data(); v, f, n = b[key + '_v'], b[key + '_f'], b[key + '_n']
        if M: sx, off = M; v = v * (sx, 1, 1) + off; n = n * (sx, 1, 1); f = f if sx > 0 else f[:, ::-1]
        return s.mesh(name or key, v, f, mat, W, attrs, n)
    def mesh(s, name, v, f, mat, W, attrs=None, n=None): o = obj(mesh('sk_' + name, v, f, attrs=attrs, mats=mat, normals=n), 'sk_' + name); s.bind(o, W, len(v)); s.parts[name] = o; return o
    def bind(s, o, W, n):
        T = sum(W.values()) if len(W) else 1
        for k, w in W.items():
            w = np.broadcast_to(np.asarray(w, float), (n,)) / np.maximum(T, 1e-6); g = o.vertex_groups.new(name=k); q = np.round(w * 400).astype(int)
            for l in np.unique(q[q > 0]):
                i = np.flatnonzero(q == l)
                if len(i): g.add(i.tolist(), float(l) / 400, 'REPLACE')
        m = o.modifiers.new('arm', 'ARMATURE'); m.object = s.arm
    def hair_weights(s, H, front):
        """Strands leave the head at ear height and are handed over to three swinging chains (left, middle, right)."""
        n, k, _ = H.shape; P = H.reshape(-1, 3); u = np.clip((1.640 - P[:, 2]) / .078, 0, NH - 1 - 1e-4); u = np.where(np.tile(np.arange(k), n) < 3, 0, u); on = st(.0, .9, u); i = np.floor(u).astype(int); f = u - i; x = P[:, 0]; cw = [st(.005, -.055, x), None, st(-.005, .055, x)]; cw[1] = 1 - cw[0] - cw[2]; W = np.zeros((len(P), 1 + 3 * NH), np.float32); W[:, 0] = 1 - on; r = np.arange(len(P))
        for c in range(3): np.add.at(W, (r, 1 + c * NH + i), on * cw[c] * (1 - f)); np.add.at(W, (r, 1 + c * NH + i + 1), on * cw[c] * f)
        fr = np.repeat(front, k) > .5; c = st(1.545, 1.440, P[:, 2]); W = np.concatenate([W, np.zeros((len(P), 1), np.float32)], 1); W[fr] = 0; W[fr, 0] = 1 - c[fr]; W[fr, -1] = c[fr]; s.HW = W; s.HN = ['head'] + [f'h{c}{k}' for c in range(3) for k in range(NH)] + ['chest']
    def set_hair(s, D):
        """D: name -> 4x4 rest-to-pose at mid shutter. Points are kept in the head's frame, so the object carries the head's own motion."""
        if s.hair is None: return
        A = np.stack([np.linalg.inv(D['head']) @ D[n] for n in s.HN]); P = s.H0.reshape(-1, 3); q = np.einsum('kij,nj->nki', A[:, :3, :3], P) + A[None, :, :3, 3]; q = (s.HW[..., None] * q).sum(1); a = s.hair.data.attributes['position']; a.data.foreach_set('vector', q.astype(np.float32).ravel()); s.hair.data.update_tag()
    def pose_matrices(s, D):
        """D: name -> 4x4 rest-to-pose matrix in armature space, for one still."""
        for n in s.names:
            if n in D: q = s.rest[n]; m = Matrix(np.linalg.inv(q) @ D[n] @ q); p = s.arm.pose.bones[n]; p.location = m.to_translation(); p.rotation_quaternion = m.to_quaternion()
    def bake(s, T):
        """T: name -> frames x 4 x 4."""
        for n in s.names:
            q = s.rest[n]; M = np.linalg.inv(q) @ T[n] @ q; Q = np.array([Matrix(a).to_quaternion()[:] for a in M])
            for i in range(1, len(Q)):
                if Q[i] @ Q[i - 1] < 0: Q[i] = -Q[i]
            bake(s.arm, f'pose.bones["{n}"].location', M[:, :3, 3]); bake(s.arm, f'pose.bones["{n}"].rotation_quaternion', Q)
def curves_obj(name, P, r, mat):
    """P: strands x points x 3; r: root and tip radius."""
    n, k, _ = P.shape; cu = bpy.data.hair_curves.new('sk_' + name); cu.add_curves([k] * n); u = np.linspace(0, 1, k); R = np.tile(r[0] + (r[1] - r[0]) * u ** 2.5, n); a = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', R.astype(np.float32)); cu.attributes['position'].data.foreach_set('vector', np.asarray(P, np.float32).ravel()); cu.materials.append(mat); cu.update_tag(); return obj(cu, 'sk_' + name)
def wheelmat():
    m, t = material('wheel')
    if not t: return m
    x, y, z = t.sep(t.ob())[:]; t.out(t.pbr((.86, .10, .36, 1), .28, **{'Subsurface Weight': .3, 'Subsurface Scale': .02, 'Coat Weight': .3})); return m
def tube_along(p, r, n=6, sq=(1, 1)):
    p = np.asarray(p, float); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; N = np.cross(T, (0, 0, 1.)); bad = np.linalg.norm(N, axis=1) < .05; N[bad] = np.cross(T[bad], (1., 0, 0)); N /= np.linalg.norm(N, axis=1, keepdims=True)
    for i in range(1, len(N)):
        if N[i] @ N[i - 1] < 0: N[i] = -N[i]
    Bn = np.cross(T, N); a = np.arange(n) * 2 * np.pi / n; r = np.broadcast_to(r, (len(p),)); v = p[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * N[:, None] * sq[0] + np.sin(a)[None, :, None] * Bn[:, None] * sq[1]); i = np.arange(len(p) - 1)[:, None] * n; j = np.arange(n); return v.reshape(-1, 3), [np.stack([i + j, i + (j + 1) % n, i + n + (j + 1) % n, i + n + j], -1).reshape(-1, 4), np.array([np.arange(n)[::-1], (len(p) - 1) * n + np.arange(n)])]
