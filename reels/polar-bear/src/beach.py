"""A real beach at sunrise: Salt Rock Beach Sunrise, photographed by Dario Barresi, processed by Jarod Guest (Poly Haven, CC0), photographed all the way round with its true light, and a concrete skate path across the sand.
Track space: +y is the way the bear goes, +x is the sea and the sun. The sun's own light is taken out of the picture and given to a lamp, so few samples are enough."""
from bearrig import *; from mathutils import Euler
PH = os.environ.get('PH', os.path.join(BB, '../ph')); HDR = os.environ.get('HDR', PH + '/hdr/salt_16k.hdr'); C0 = (-.35, 0., 1.62)                          # where the photographer stood
SUN_RAW, SUN_TRK, SUN_EL = math.radians(-36.156), math.atan2(-.158, .98), math.radians(4.34); BEAM = np.array([7.77, 2.83, .31]); SKYG = np.array([1.518, 1.708, 2.153]); CAP = 30.
XL, XR = -3.55, 2.55                                                                       # the path's edges
def tex(t, f, vec, col=True, proj='FLAT'):
    im = bpy.data.images.get(os.path.basename(f)) or bpy.data.images.load(f); im.colorspace_settings.name = 'sRGB' if col else 'Non-Color'; n = t.nt.nodes.new('ShaderNodeTexImage'); n.image = im; t.nt.links.new(vec, n.inputs[0]); return n.outputs[0]
def photo(t, vec):
    """The photograph in the direction vec."""
    r = t.nt.nodes.new('ShaderNodeVectorRotate'); r.rotation_type = 'Z_AXIS'; r.inputs['Angle'].default_value = SUN_RAW - SUN_TRK; t.nt.links.new(vec, r.inputs['Vector']); im = bpy.data.images.get(os.path.basename(HDR)) or bpy.data.images.load(HDR); im.colorspace_settings.name = 'Linear Rec.709'; e = t.nt.nodes.new('ShaderNodeTexEnvironment'); e.image = im; e.interpolation = 'Linear'; t.nt.links.new(r.outputs[0], e.inputs[0]); return e.outputs[0]
def vm(t, op, a, b=None, k=0): n = t.nt.nodes.new('ShaderNodeVectorMath'); n.operation = op; [t.nt.links.new(q, n.inputs[i]) if hasattr(q, 'links') else setattr(n.inputs[i], 'default_value', q) for i, q in enumerate((a, b)) if q is not None]; return n.outputs[k]
def world(sc, sun=1., warm=1.):
    w = bpy.data.worlds.new('beach'); sc.world = w; w.use_nodes = True; t = NT(w.node_tree); L = photo(t, t.n('ShaderNodeTexCoord').outputs['Generated']); lit = vm(t, 'MINIMUM', L, (CAP,) * 3); c = t.mix(t.n('ShaderNodeLightPath').outputs['Is Camera Ray'], lit, vm(t, 'MINIMUM', L, (4000.,) * 3)); t.n('ShaderNodeOutputWorld', {0: t.n('ShaderNodeBackground', {0: c, 1: 1.})})
    w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 2048; l = bpy.data.lights.new('sun', 'SUN'); l.angle = math.radians(1.3); E = BEAM * sun; m = E.max(); l.color = (E / m).tolist(); l.energy = float(m); d = Vector((math.cos(SUN_EL) * math.cos(SUN_TRK), math.cos(SUN_EL) * math.sin(SUN_TRK), math.sin(SUN_EL))); o = obj(l, 'sun'); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o
def bend(y):
    """The path keeps to the beach: far from the jump it swings away from the water."""
    d = np.maximum(np.abs(np.asarray(y, float)) - 9., 0); return -.030 * d ** 2 / (1 + .012 * d)
def fbm(x, y, f, s=0., n=4):
    from sdf import noise
    P = np.stack([x, y, np.full_like(x, s)], -1).astype(np.float32); return sum(noise(P, f * 2 ** k, 7. * k + s) * .5 ** k for k in range(n))
def drift(x, y):
    """Height of the sand: a little higher than the path beside it, thin tongues blown over its edges."""
    n = fbm(x, y, .55, 3.) * .34 + fbm(x, y, 2.6, 5.) * .12 + fbm(x, y, 9., 11., 3) * .075; x_ = x; x = x - bend(y); d = np.where(x < (XL + XR) / 2, XL - x, x - XR) + n; x = x_; k = np.clip((d + .38) / .92, 0, 1); k = k * k * (3 - 2 * k); far = np.clip((d - .6) / 3., 0, 1); return -.030 + .072 * k - .030 * far + .009 * fbm(x, y, 1.6, 9.) * k + .0016 * fbm(x, y, 9., 2., 3) * k
def scaled(t, v, k): n = t.nt.nodes.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; t.nt.links.new(v, n.inputs[0]); t.nt.links.new(k, n.inputs['Scale']); return n.outputs[0]
def sand(R=46.):
    xs = np.unique(np.concatenate([np.linspace(-R, XL - 2.2, 60), np.arange(XL - 2.2, XL + 1., .026), np.linspace(XL + 1., XR - 1., 8), np.arange(XR - 1., XR + 2.2, .026), np.linspace(XR + 2.2, R, 60)])); ys = np.unique(np.concatenate([np.linspace(-R, -13, 60), np.arange(-13, 13, .034), np.linspace(13, R, 60)])); X, Y = np.meshgrid(xs, ys); Z = drift(X.ravel(), Y.ravel()); nx, ny = len(xs), len(ys); i = np.arange(nx * ny).reshape(ny, nx); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    m, t = material('sand')
    if t:
        P = t.n('ShaderNodeNewGeometry').outputs['Position']; flat = vm(t, 'MULTIPLY', P, (1, 1, 0)); L = photo(t, vm(t, 'SUBTRACT', flat, C0)); gl = t.n('ShaderNodeValue'); gl.name = 'glint'; gl.outputs[0].default_value = 1e5; dim = t.m('MINIMUM', 1., t.m('DIVIDE', gl.outputs[0], t.m('MAXIMUM', t.sep(L)[0], 1e-4))); L = t.mix(dim, (.70, .52, .39, 1), scaled(t, L, dim)); Et = SKYG + BEAM * math.sin(SUN_EL); A = vm(t, 'MULTIPLY', L, tuple(np.pi / Et)); a = vm(t, 'MINIMUM', A, (.85,) * 3); em = vm(t, 'MAXIMUM', vm(t, 'SUBTRACT', L, tuple(.85 * Et / np.pi)), (0, 0, 0))
        r = vm(t, 'LENGTH', vm(t, 'SUBTRACT', flat, (C0[0], C0[1], 0)), k=1); near = t.rng(r, 10.5, 5.5); uv = vm(t, 'MULTIPLY', P, (.5, .5, .5)); d = tex(t, PH + '/maps/sand_03_Diffuse.jpg', uv); own = vm(t, 'MULTIPLY', d, (3.65, 2.90, 2.35)); a = t.mix(near, a, own)               # under the tripod the photograph is patched: real scanned sand there
        nm = t.nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = .30; t.nt.links.new(tex(t, PH + '/maps/sand_03_nor_gl.jpg', uv, False), nm.inputs['Color']); grain = nm.outputs[0]
        b = t.n('ShaderNodeBsdfPrincipled', {'Base Color': a, 'Roughness': .95, 'Normal': t.mix(near, t.n('ShaderNodeNewGeometry').outputs['Normal'], grain), 'Emission Color': em, 'Emission Strength': 1., 'Specular IOR Level': .15}); t.out(b.outputs[0]); m.cycles.emission_sampling = 'NONE'
    return obj(mesh('sand', np.stack([X.ravel(), Y.ravel(), Z], -1), f, mats=m), 'sand')
def path(R=46., slab=3.05):
    """Broom-finished slabs, a joint every ten feet, a worn yellow line, sand blown over it."""
    m, t = material('path')
    if t:
        P = t.n('ShaderNodeNewGeometry').outputs['Position']; y = t.sep(P)[1]; x = t.attr('across'); uv = vm(t, 'MULTIPLY', P, (1 / 2.4,) * 3); uv2 = vm(t, 'MULTIPLY', P, (1 / 2.23, 1 / 2.23, 0)); g = tex(t, PH + '/maps/granular_concrete_Diffuse.jpg', uv); c2 = tex(t, PH + '/maps/cracked_concrete_02_Diffuse.jpg', uv2); base = t.mix(.35, vm(t, 'MULTIPLY', g, (2.22, 2.45, 3.0)), vm(t, 'MULTIPLY', c2, (2.88, 3.53, 4.42)))
        k = t.m('FLOOR', t.m('DIVIDE', y, slab)); tone = t.n('ShaderNodeTexWhiteNoise', {1: k}, noise_dimensions='1D').outputs['Value']; big = t.rng(t.noise(P, .45, 5), .30, .70); stain = t.rng(t.noise(P, 1.7, 6, .65), .52, .72); base = t.mix(t.mul(tone, .16), base, (.42, .40, .37, 1)); base = t.mix(t.mul(big, .22), base, (.30, .28, .26, 1)); base = t.mix(t.mul(stain, .20), base, (.22, .20, .18, 1))
        fr = t.m('ABSOLUTE', t.m('SUBTRACT', t.m('FRACT', t.m('DIVIDE', t.add(y, t.mul(t.m('SUBTRACT', t.noise(P, 8., 3), .5), .010)), slab)), .5)); joint = t.rng(fr, .5 - .009 / slab, .5 - .004 / slab); edge = t.rng(fr, .5 - .06 / slab, .5 - .01 / slab)
        lx = t.m('ABSOLUTE', t.m('SUBTRACT', x, (XL + XR) / 2)); dash = t.m('LESS_THAN', t.m('FRACT', t.m('DIVIDE', t.add(y, 1.1), 3.66)), .42); wear = t.rng(t.add(t.noise(P, 34., 6, .7), t.mul(t.noise(P, 2.1, 3), .5)), .74, .92, 1., 0.); line = t.mul(t.mul(t.rng(lx, .056, .050), dash), t.mul(wear, .86)); base = t.mix(line, base, (.66, .43, .075, 1))
        ex = t.m('MINIMUM', t.m('SUBTRACT', x, XL), t.m('SUBTRACT', XR, x)); dust = t.mul(t.rng(ex, 2.1, .0), t.rng(t.noise(t.scl(P, (1, .6, 1)), 1.3, 7, .68), .40, .66)); dust = t.m('MAXIMUM', dust, t.mul(edge, t.rng(t.noise(P, 5., 4), .45, .6, 0, .55))); fine = t.rng(t.noise(P, 220., 3, .7), .35, .65, .35, 1.); dust = t.m('MAXIMUM', dust, t.mul(t.rng(ex, .85, .15), t.rng(t.noise(P, 7., 6, .7), .34, .52))); grit = vm(t, 'MULTIPLY', tex(t, PH + '/maps/sand_03_Diffuse.jpg', vm(t, 'MULTIPLY', P, (.5,) * 3)), (3.5, 2.8, 2.25)); base = t.mix(t.mul(t.mul(dust, fine), .92), base, grit); base = t.mix(t.mul(joint, .85), base, (.035, .030, .026, 1))
        nm = t.nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = .75; t.nt.links.new(tex(t, PH + '/maps/granular_concrete_nor_gl.jpg', uv, False), nm.inputs['Color']); br = t.noise(t.scl(P, (6., 420., 1.)), 1., 3, .6); n = t.n('ShaderNodeBump', {'Height': t.add(t.mul(br, .00035), t.mul(joint, -.004)), 'Distance': 1., 'Strength': .7, 'Normal': nm.outputs[0]}).outputs[0]
        t.out(t.pbr(base, t.mix(line, t.rng(tex(t, PH + '/maps/granular_concrete_Rough.jpg', uv, False), 0, 1, .55, .95), .5), 0., Normal=n, **{'Specular IOR Level': .4}))
    ys = np.concatenate([np.linspace(-R, -9, 60), np.linspace(-9, 9, 5)[1:-1], np.linspace(9, R, 60)]); n = len(ys); b = bend(ys); v = np.concatenate([np.stack([b + XL - .6, ys, 0 * ys], 1), np.stack([b + XR + .6, ys, 0 * ys], 1)]); i = np.arange(n - 1); return obj(mesh('path', v, np.stack([i, i + n, i + n + 1, i + 1], 1), attrs=dict(across=np.repeat([XL - .6, XR + .6], n)), mats=m), 'path')
def build(sc, **k): return world(sc, **k), sand(), path()
