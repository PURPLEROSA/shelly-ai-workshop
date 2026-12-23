"""Ground, sea, sky and the materials that are painted in world metres."""
from bl import *
def st(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def near(t, v, a, w): return t.m('LESS_THAN', t.m('ABSOLUTE', t.m('SUBTRACT', v, a)), w)
def plane(name, x0, x1, y0, y1, z, mat): return obj(mesh(name, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], np.array([[0, 1, 2, 3]]), mats=mat), name)
def asphalt():
    """Coast road and side street: polished wheel tracks, seams of tar, oil, worn paint."""
    m, t = material('asphalt')
    if not t: return m
    p = t.pos(); x, y, z = t.sep(p)[:]; n = t.noise(p, .35, 6, .68); f = t.noise(p, 60, 3, .7); g = t.voro(p, 95.)
    c = t.mix(n, (.058, .056, .055, 1), (.130, .125, .118, 1)); c = t.mix(t.mul(t.rng(g, .1, .5), .45), c, (.19, .183, .172, 1)); lane = t.m('PINGPONG', t.m('SUBTRACT', x, 6.), 3.5); tr = t.mul(t.rng(t.m('ABSOLUTE', t.m('SUBTRACT', t.m('ABSOLUTE', t.m('SUBTRACT', lane, 1.75)), .78)), .5, .1), t.rng(n, .3, .6)); c = t.mix(t.mul(tr, .40), c, (.062, .060, .060, 1))
    w = t.n('ShaderNodeVectorMath', {0: p, 1: t.scl(t.n('ShaderNodeTexNoise', {'Vector': p, 'Scale': .9, 'Detail': 4.}).outputs[1], (1.6, 1.6, 0))}, operation='ADD').outputs[0]; cr = t.voro(w, .21, 'DISTANCE_TO_EDGE'); crk = t.mul(t.rng(cr, .010, .003), t.rng(t.noise(p, .11, 2), .46, .54)); c = t.mix(t.mul(crk, .85), c, (.012, .012, .013, 1))
    oil = t.mul(t.rng(t.noise(p, 1.3, 4, .6), .62, .72), .55); c = t.mix(oil, c, (.018, .017, .017, 1)); wear = t.mul(t.rng(t.noise(p, 2.2, 5, .7), .36, .52), t.rng(f, .30, .45))
    on = t.m('MULTIPLY', t.m('GREATER_THAN', x, 6.1), t.m('LESS_THAN', x, 20.)); yl = t.m('MAXIMUM', near(t, x, 12.88, .055), near(t, x, 13.12, .055))
    zb = lambda a: t.mul(near(t, y, a, 1.9), t.m('LESS_THAN', t.m('FRACT', t.m('DIVIDE', t.m('SUBTRACT', x, 6.6), 1.2)), .5)); z_ = t.mul(on, t.m('MAXIMUM', zb(60.), zb(12.5))); cl = t.m('MULTIPLY', t.m('SUBTRACT', 1., t.m('MAXIMUM', near(t, y, 60., 3.2), near(t, y, 12.5, 3.2))), on); side = t.mul(t.m('MAXIMUM', near(t, x, 8.25, .05), near(t, x, 17.75, .05)), t.m('GREATER_THAN', t.m('FRACT', t.m('DIVIDE', y, 6.5)), .1)); stop = t.mul(on, t.mul(t.m('MAXIMUM', near(t, y, 64., .2), near(t, y, 8.6, .2)), 1.))
    c = t.mix(t.mul(t.mul(t.mul(yl, cl), wear), .92), c, (.62, .36, .03, 1)); c = t.mix(t.mul(t.mul(t.m('MAXIMUM', z_, t.m('MAXIMUM', t.mul(side, cl), stop)), wear), .88), c, (.66, .65, .60, 1))
    lot = t.m('MULTIPLY', t.m('GREATER_THAN', x, 27.), t.m('LESS_THAN', y, 29.5)); bay = t.mul(lot, t.mul(t.m('LESS_THAN', t.m('FRACT', t.m('DIVIDE', x, 2.8)), .04), t.m('GREATER_THAN', y, 24.6))); c = t.mix(t.mul(t.mul(bay, wear), .8), c, (.62, .61, .56, 1))
    b = t.bump(g, .010, .5); b = t.bump(crk, -.02, .8, b); t.out(t.pbr(c, t.m('SUBTRACT', t.rng(n, .3, .7, .86, .66), t.add(t.mul(oil, .5), t.mul(tr, .12))), **{'Normal': b, 'Specular IOR Level': .38})); return m
def slabs(name='boardwalk', size=(2.4, 1.8), a=(.36, .33, .29), b=(.50, .47, .42), sandy=True):
    """Poured concrete in bays: joints, water stains, gum, rust, sand blown in from the beach."""
    m, t = material(name)
    if not t: return m
    p = t.pos(); x, y, z = t.sep(p)[:]; n = t.noise(p, .55, 6, .66); f = t.noise(p, 45, 4, .7); ix, iy = t.m('FLOOR', t.m('DIVIDE', x, size[0])), t.m('FLOOR', t.m('DIVIDE', y, size[1])); r = t.n('ShaderNodeTexWhiteNoise', {0: t.n('ShaderNodeCombineXYZ', {0: ix, 1: iy}).outputs[0]}, noise_dimensions='3D').outputs[0]
    jx, jy = t.mul(t.m('PINGPONG', x, size[0] / 2), 1.), t.m('PINGPONG', y, size[1] / 2); jt = t.m('SUBTRACT', 1., t.rng(t.m('MINIMUM', jx, jy), .006, .018)); c = t.mix(n, (*a, 1), (*b, 1)); c = t.hsv(c, .5, 1, t.rng(r, 0, 1, .86, 1.10)); c = t.mix(t.rng(f, .35, .7, 0, .35), c, (.24, .22, .19, 1)); stn = t.rng(t.noise(t.scl(p, (1, .35, 1)), .9, 5, .7, .4), .56, .70, 0, .42); c = t.mix(stn, c, (.17, .15, .13, 1))
    gum = t.rng(t.voro(p, 1.9), .060, .045); c = t.mix(t.mul(gum, .6), c, (.055, .050, .048, 1)); c = t.mix(t.mul(jt, .75), c, (.075, .068, .06, 1))
    if sandy: sd = t.mul(t.rng(x, -2.5, -8., 0, 1), t.rng(t.noise(p, .8, 5, .65), .40, .60)); c = t.mix(t.mul(sd, .85), c, (.60, .48, .33, 1))
    h = t.add(t.mul(f, .25), t.mul(jt, -1.)); t.out(t.pbr(c, t.rng(n, .3, .7, .80, .62), **{'Normal': t.bump(h, .010, .55), 'Specular IOR Level': .32})); return m
def sand():
    m, t = material('sand')
    if not t: return m
    p = t.pos(); n = t.noise(p, .22, 5, .6); f = t.noise(p, 160, 2, .7); d = t.noise(p, 2.6, 5, .62, .5); k = t.voro(p, 1.35, rnd=1.); c = t.mix(n, (.47, .36, .235, 1), (.62, .505, .355, 1)); c = t.hsv(c, .5, 1, t.rng(f, .3, .7, .80, 1.16)); x = t.sep(p)[0]; wet = t.rng(x, -17.4, -19.6); c = t.mix(t.mul(wet, .72), c, (.20, .145, .092, 1)); b = t.bump(d, .11, .8); b = t.bump(t.rng(k, .05, .35), .035, .5, b); b = t.bump(f, .004, .5, b); t.out(t.pbr(c, t.rng(wet, 0, 1, .92, .30), **{'Normal': b, 'Specular IOR Level': .25})); return m
def water():
    m, t = material('sea')
    if not t: return m
    p = t.pos(); dep, foam = t.attr('depth'), t.attr('foam'); tm = t.n('ShaderNodeValue'); tm.name = 'time'; k = lambda a: t.m('EXPONENT', t.mul(dep, -a)); thru = t.n('ShaderNodeCombineColor', {0: k(.62), 1: k(.14), 2: k(.12)}).outputs[0]; body = t.mix(t.rng(dep, 1, 14), (.022, .150, .150, 1), (.006, .042, .078, 1)); c = t.mix(1., (.50, .42, .29, 1), thru, 'MULTIPLY'); c = t.mix(t.rng(dep, 0, 6), c, body); P = t.vadd(p, t.n('ShaderNodeCombineXYZ', {2: tm.outputs[0]}).outputs[0])
    h = t.add(t.mul(t.noise(t.scl(P, (1.5, .8, 1)), .50, 6, .62), .34), t.mul(t.noise(t.scl(P, (1.9, 1, 1)), 2.9, 5, .62), .055)); w = t.n('ShaderNodeVectorMath', {0: p, 1: t.scl(t.n('ShaderNodeTexNoise', {'Vector': p, 'Scale': .8, 'Detail': 4.}).outputs[1], (3.2, 3.2, 0))}, operation='ADD').outputs[0]; lace = t.voro(w, .62, 'DISTANCE_TO_EDGE'); lace = t.add(t.rng(lace, .16, 0), t.mul(t.noise(p, 5, 5, .75), .8)); f = t.rng(t.add(foam, t.mul(t.m('SUBTRACT', lace, .8), .62)), .34, .62); f = t.mul(f, t.rng(foam, .02, .14))
    s = t.pbr(c, .09, IOR=1.333, Normal=t.bump(h, 1., .8)); v = t.pbr((.84, .86, .86, 1), .8, Normal=t.bump(t.noise(p, 9, 5, .7), .08, .8)); t.out(t.n('ShaderNodeMixShader', {0: f, 1: s, 2: v})); return m
_wn = np.random.default_rng(3)
def _vn(x, seed): g = np.random.default_rng(seed).normal(size=512); i = np.floor(x).astype(int); f = x - i; f = f * f * (3 - 2 * f); return (g[i % 512] * (1 - f) + g[(i + 1) % 512] * f) * .6
def swell(x, y, tm, shore=-19.2):
    """Adapted from logan-view's beach: swell feels the bottom, steepens, breaks and runs up the sand."""
    off = shore - x; z = np.zeros_like(x); g = np.random.default_rng(4)
    for _ in range(12): L = g.uniform(5, 24); a = g.normal(0, .5); k = 2 * np.pi / L; z += .006 * L ** .9 * np.sin(k * (x * np.cos(a) + y * np.sin(a)) - np.sqrt(9.81 * k) * tm + g.uniform(0, 6.28))
    z = z * st(2, 50, off) * .8 + .05; wob = 9 * _vn(y / 60, 41) + 3 * _vn(y / 17, 42); ph = (off + wob) / 26. + tm / 6.5; u = ph - np.floor(ph); n = np.floor(ph); amp = 1.0 * np.exp(-((off - 46) / 26) ** 2) * (.75 + .5 * _vn(y / 45 + n * 7.7, 43)); cr = np.where(u < .5, np.exp(-(u / .16) ** 1.4), np.exp(-((1 - u) / .06) ** 1.5)); z += amp * cr
    brk = st(.30, .62, amp) * st(62, 40, off); foam = brk * np.maximum(np.where(u < .5, np.exp(-u / .22), 0), np.exp(-((1 - u) / .06) ** 2)) * 1.15; foam = np.maximum(foam, .40 * st(46, 22, off) * np.exp(-u / .30) * st(-3, 5, off)); run = off - 1.6 * np.sin(tm * .8 + y / 23); foam = np.maximum(foam, .95 * np.exp(-((run - 1.0) / 1.1) ** 2)); return z, np.clip(foam, 0, 1.2)
class Sea:
    def __init__(s):
        s.x, s.y = np.arange(-118, -17.4, .9), np.arange(-130, 330, 1.4); s.X, s.Y = np.meshgrid(s.x, s.y, indexing='ij'); n, k = s.X.shape; i = np.arange(n - 1)[:, None] * k; j = np.arange(k - 1); f = np.stack([i + j, i + k + j, i + k + j + 1, i + j + 1], -1).reshape(-1, 4); dp = np.maximum((-19.2 - s.X) * .075, .02).ravel(); s.o = obj(mesh('sea_near', np.stack([s.X, s.Y, 0 * s.X], -1).reshape(-1, 3), f, attrs=dict(depth=dp, foam=0 * dp), mats=water()), 'sea_near'); s.edge = st(-118, -108, s.X)
        q = [(-60000, -60000), (-117, -60000), (-117, 60000), (-60000, 60000), (-117, -130), (-60000, -130), (-117, 330), (-60000, 330), (-20, -60000), (-20, -130), (-20, 330), (-20, 60000)]; v = [(a, b, -.05) for a, b in q]; obj(mesh('sea_far', v, np.array([[0, 1, 4, 5], [5, 4, 6, 7], [7, 6, 2, 3], [1, 8, 9, 4], [6, 10, 11, 2]]), attrs=dict(depth=np.full(12, 30.), foam=np.zeros(12)), mats=water()), 'sea_far')
    def set(s, tm): z, f = swell(s.X, s.Y, tm); me = s.o.data; me.vertices.foreach_set('co', np.stack([s.X, s.Y, z * s.edge], -1).astype(np.float32).ravel()); me.attributes['foam'].data.foreach_set('value', f.astype(np.float32).ravel()); me.update(); water().node_tree.nodes['time'].outputs[0].default_value = tm * .5
def hills():
    """The Santa Monica mountains: ridges along the northern horizon and behind the town."""
    m, t = material('hills')
    if t: p = t.pos(); n = t.noise(p, .0016, 6, .62); c = t.mix(t.rng(n, .4, .62), (.060, .062, .030, 1), (.155, .125, .075, 1)); t.out(t.pbr(c, .95))
    g = np.random.default_rng(9); a = np.linspace(rad(-58), rad(96), 420); r = np.array([0, .10, .22, .38, .55, .75, 1.]); H = sum(g.uniform(.4, 1) / (k ** .85) * np.sin(k * a * 5.3 + g.uniform(0, 6.28)) for k in range(1, 26)); H = 330 + 190 * H / np.abs(H).max(); H = H * st(rad(-58), rad(-42), a) * (.65 + .35 * np.cos(a * .9)); V = []
    for i, q in enumerate(r): R = 7600 + 3200 * q + 420 * np.sin(a * 23 + i); z = H * np.sin(q * np.pi / 2) ** .8 * (1 + .10 * np.sin(a * 61 + i * 2.1) + .06 * np.sin(a * 133 + i)) - 4; V.append(np.stack([R * np.sin(a), R * np.cos(a), z], 1))
    V = np.concatenate(V); k = len(a); i = np.arange(len(r) - 1)[:, None] * k; j = np.arange(k - 1); obj(mesh('hills', V, np.stack([i + j + 1, i + j, i + k + j, i + k + j + 1], -1).reshape(-1, 4), mats=m), 'hills')

class Sky:
    """Physical sky with the sun as a separate lamp, plus streaks of high cloud that catch the colours of the hour."""
    def __init__(s, T, sc):
        from choreo import NF, FPS
        S = T['sun']; el = np.arcsin(S[:, 2]); az = np.arctan2(S[:, 0], S[:, 1]); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = NT(w.node_tree); sk = t.n('ShaderNodeTexSky', sky_type='SINGLE_SCATTERING', sun_disc=False); sk.name = 'sky'; sk.air_density = 1.0
        for k, v in (('aerosol_density', 1.4), ('dust_density', 1.4), ('ozone_density', 1.6)):
            if hasattr(sk, k): setattr(sk, k, v)
        d = t.n('ShaderNodeTexCoord').outputs['Generated']; x, y, z = t.sep(d)[:]; val = lambda n: t.n('ShaderNodeValue', name=n) if False else s._v(t, n); dusk, sx, sy = val('dusk'), val('sx'), val('sy'); zz = t.m('MAXIMUM', z, .02); u = t.n('ShaderNodeCombineXYZ', {0: t.m('DIVIDE', x, t.add(zz, .10)), 1: t.m('DIVIDE', y, t.add(zz, .10)), 2: val('drift')}).outputs[0]
        a = t.noise(t.scl(u, (.55, .20, 1)), 1.5, 8, .62, .7); b = t.noise(t.scl(u, (.30, .13, 1)), .9, 3, .5); cov = t.mul(t.rng(t.add(a, t.mul(b, .55)), .70, .98, 0, 1, True), t.rng(z, .012, .10, 0, 1, True)); toS = t.m('MAXIMUM', t.add(t.mul(x, sx), t.mul(y, sy)), 0.); warm = t.mix(t.m('POWER', toS, 2.2), (1., .24, .36, 1), (1., .50, .16, 1)); warm = t.mix(t.rng(z, .15, .75), warm, (.66, .22, .58, 1)); cc = t.mix(dusk, (.95, .97, 1., 1), warm); lum = t.add(t.mul(t.m('SUBTRACT', 1., dusk), 5.2), t.mul(dusk, t.add(1.5, t.mul(t.m('POWER', toS, 4.), 3.4))))
        glow = t.mix(t.rng(z, 0, .9), (1., .30, .30, 1), (.46, .16, .62, 1)); base = t.n('ShaderNodeVectorMath', {0: sk, 1: t.scl(glow, t.n('ShaderNodeCombineXYZ', {0: t.mul(dusk, 1.7), 1: t.mul(dusk, 1.7), 2: t.mul(dusk, 1.7)}).outputs[0])}, operation='ADD').outputs[0]; cl = t.n('ShaderNodeVectorMath', {0: cc, 1: t.n('ShaderNodeCombineXYZ', {0: lum, 1: lum, 2: lum}).outputs[0]}, operation='MULTIPLY').outputs[0]; col = t.mix(t.mul(cov, .80), base, cl); t.n('ShaderNodeOutputWorld', {0: t.n('ShaderNodeBackground', {0: col, 1: s._v(t, 'gain')})}); s.nt = w.node_tree
        deg = np.degrees(el); dk = st(17, 5.5, deg) * st(-5, .5, deg); s.nodes = {n: s.nt.nodes[n] for n in ('sky', 'dusk', 'sx', 'sy', 'drift', 'gain')}; s.deg, s.az, s.dk = deg, az, dk; w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 256
        L = bpy.data.lights.new('sun', 'SUN'); L.angle = rad(.6); o = obj(L, 'sun'); o.rotation_mode = 'QUATERNION'; q = np.array([Vector(v).to_track_quat('Z', 'Y')[:] for v in S])
        for i in range(1, len(q)):
            if q[i] @ q[i - 1] < 0: q[i] = -q[i]
        bake(o, 'rotation_quaternion', q); K = np.array([(0, 1., .30, .08, .9), (2, 1., .40, .14, 2.0), (4, 1., .50, .22, 2.9), (8, 1., .64, .37, 3.7), (16, 1., .80, .60, 4.5), (28, 1., .89, .76, 4.9), (60, 1., .95, .88, 5.2)]); bake(L, 'energy', np.interp(deg, K[:, 0], K[:, 4])); bake(L, 'color', np.stack([np.interp(deg, K[:, 0], K[:, k]) for k in (1, 2, 3)], 1))
    def _v(s, t, n): d = t.n('ShaderNodeValue'); d.name = n; return d.outputs[0]
    def set(s, i):
        n = s.nodes; q = int(round(i / 6)) * 6; q = min(q, len(s.deg) - 1); n['sky'].sun_elevation = rad(max(float(s.deg[q]), .5)); n['sky'].sun_rotation = float(s.az[q]); n['dusk'].outputs[0].default_value = float(s.dk[i]); n['sx'].outputs[0].default_value = math.sin(s.az[i]); n['sy'].outputs[0].default_value = math.cos(s.az[i]); n['drift'].outputs[0].default_value = i * .0009; n['gain'].outputs[0].default_value = .15
