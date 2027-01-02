"""The bear and its skates as Blender objects, with their materials."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); BB = os.path.join(os.path.dirname(HERE), 'build'); sys.path.insert(0, os.path.join(HERE, '../../roller-3d/src'))
from bl import *; from pose import EYT, CLAW
def simple(name, col, rough=.4, metal=0., bump=0., scale=400., tint=0., **k):
    m, t = material(name)
    if t:
        c = t.mix(t.rng(t.noise(t.ob(), 14., 4), .35, .65), tuple(np.clip(np.array(col) * (1 - tint), 0, 1)) + (1,), (*col, 1)) if tint else col
        if bump: k['Normal'] = t.bump(t.noise(t.ob(), scale, 4), bump, .7)
        r = t.rng(t.noise(t.ob(), 55., 5), .3, .7, max(rough - .08, .02), rough + .10); t.out(t.pbr(c, r, metal, **k))
    return m
def shellmat():
    """Glossy moulded polyurethane with fine scuffs near the sole."""
    m, t = material('pb_shell')
    if t: o = t.ob(); z = t.sep(o)[2]; sc = t.rng(t.noise(t.scl(o, (30, 160, 60)), 9., 6, .7), .60, .68); low = t.rng(z, .150, .100); s = t.mul(sc, low); col = t.mix(s, (.80, .80, .81, 1), (.34, .33, .32, 1)); t.out(t.pbr(col, t.add(.20, t.mul(s, .4)), 0., **{'Coat Weight': .6, 'Coat Roughness': .06, 'Subsurface Weight': .12, 'Subsurface Scale': .006, 'Normal': t.bump(t.noise(o, 60., 3), .00025, .5)}))
    return m
def alu():
    """Brushed, anodised, a little road-worn."""
    m, t = material('pb_alu')
    if t: o = t.ob(); b = t.noise(t.scl(o, (900, 12, 900)), 1., 5, .7); t.out(t.pbr((.80, .81, .84), t.rng(b, .3, .7, .20, .36), 1., Normal=t.bump(b, .00006, .5)))
    return m
def urethane():
    m, t = material('pb_ure')
    if t: x, y, z = t.sep(t.ob())[:]; r = t.m('SQRT', t.add(t.mul(y, y), t.mul(z, z))); worn = t.mul(t.rng(r, .0388, .0399), t.rng(t.noise(t.ob(), 420., 4), .35, .6)); t.out(t.pbr(t.mix(worn, (.90, .075, .30, 1), (.42, .12, .19, 1)), t.add(.16, t.mul(worn, .5)), 0., **{'Subsurface Weight': .55, 'Subsurface Radius': (1., .25, .35), 'Subsurface Scale': .012, 'Transmission Weight': .10, 'Coat Weight': .35, 'Coat Roughness': .08}))
    return m
def fabric(name, col, sheen=.5):
    m, t = material(name)
    if t: o = t.ob(); w = t.add(t.m('SINE', t.mul(t.sep(o)[0], 5200.)), t.m('SINE', t.mul(t.add(t.sep(o)[1], t.sep(o)[2]), 5200.))); t.out(t.pbr(t.mix(t.rng(w, -2., 2.), tuple(np.array(col) * .55) + (1,), (*col, 1)), .82, 0., Normal=t.bump(w, .00022, .7), **{'Sheen Weight': sheen, 'Sheen Roughness': .4}))
    return m
MATS = dict(shell=shellmat, cuff=shellmat, liner=lambda: fabric('pb_liner', (.80, .10, .32)), tongue=lambda: fabric('pb_tongue', (.80, .10, .32)), sole=lambda: simple('pb_sole', (.030, .030, .034), .45, bump=.0002), frame=alu, tyre=urethane, hub=lambda: simple('pb_hub', (.82, .82, .83), .25, **{'Coat Weight': .3}), bearing=lambda: simple('pb_steel', (.62, .62, .64), .16, 1.), seal=lambda: simple('pb_seal', (.012, .012, .013), .35), bolt=lambda: simple('pb_bolt', (.50, .51, .54), .22, 1.), laces=lambda: fabric('pb_lace', (.86, .86, .84), .3), eyelets=lambda: simple('pb_eye', (.66, .66, .68), .2, 1.), strap=lambda: simple('pb_strap', (.045, .045, .05), .38, bump=.0002), teeth=lambda: simple('pb_strap', (.045, .045, .05), .38), buckle=lambda: simple('pb_buckle', (.72, .73, .76), .17, 1.), velcro=lambda: fabric('pb_velcro', (.035, .035, .04), .3), pivot=lambda: simple('pb_steel', (.62, .62, .64), .16, 1.))
def skate(M, tag, spin=0.):
    b = np.load(BB + '/skate.npz'); M0 = M; M = Matrix(np.asarray(M, float).tolist()); out = []; wheel = ('tyre', 'hub', 'bearing', 'seal', 'bolt'); left = Matrix.Scale(-1 if tag == 'L' else 1, 4, (1, 0, 0))
    for k, mt in MATS.items():
        me = bpy.data.meshes.get('sk8_' + k) or mesh('sk8_' + k, b[k + '_v'], b[k + '_f'], mats=mt(), normals=b[k + '_n'] if k not in ('strap', 'teeth', 'buckle', 'velcro', 'bearing', 'seal') else None)
        if k in ('strap', 'teeth', 'buckle', 'velcro') : me.set_sharp_from_angle(angle=rad(35))
        if k in wheel:
            for i, y in enumerate(b['wy']): o = obj(me, f'sk8_{k}{tag}{i}'); o.matrix_world = M @ Matrix.Translation((0, float(y), float(b['axle']))) @ Matrix.Rotation(spin + i * .4, 4, 'X'); out.append(o)
        else: o = obj(me, f'sk8_{k}{tag}'); o.matrix_world = M @ left; out.append(o)
    return out + brand(M0, tag)
def brand(M, tag):
    """The maker's name, sunk into both sides of the frame."""
    import world as W; me = bpy.data.meshes.get('sk8_brand') or W.letters('SHOTCALLER', .0165, .0006, simple('pb_ink', (.80, .03, .20), .3, **{'Coat Weight': .3}), 'sk8_brand', .0001); out = []
    for s in (-1, 1): o = obj(me, f'sk8_brand{tag}{s}'); o.matrix_world = Matrix(np.asarray(M, float).tolist()) @ Matrix.Translation((s * .0164, .005, .0690)) @ Matrix.Rotation(rad(90 * s), 4, 'Z') @ Matrix.Rotation(rad(90), 4, 'X'); out.append(o)
    return out
def furmat(name, inked=False):
    """White fur has no pigment: it is clear, hollow hair that scatters light. Slightly cream at the root, clean at the tip."""
    m, t = material(name)
    if t:
        h = t.n('ShaderNodeBsdfHairPrincipled'); h.model = 'CHIANG'; h.parametrization = 'COLOR'; hi_ = t.n('ShaderNodeHairInfo'); u, rn = hi_.outputs['Intercept'], hi_.outputs['Random']
        c = t.mix(t.rng(u, .05, .70), (.86, .80, .69, 1), (.965, .952, .925, 1)); c = t.mix(t.mul(t.m('GREATER_THAN', rn, .84), .35), c, (.93, .875, .77, 1))
        if inked: k = t.mix(t.rng(u, .30, 1.), (.0036, .0036, .0039, 1), (.0060, .0055, .0055, 1)); k = t.mix(t.mul(t.m('GREATER_THAN', rn, .90), .5), k, (.012, .0098, .0088, 1)); c = t.mix(t.attr('ink'), c, k)                    # black hair is a very dark brown, paler where the sun has been at the tips
        t.put(h.inputs['Color'], c)
        for k, v in (('Roughness', .38), ('Radial Roughness', .55), ('Coat', .12), ('IOR', 1.50), ('Random Roughness', .25)):
            if k in h.inputs: h.inputs[k].default_value = v
        if inked: t.put(h.inputs['IOR'], t.rng(t.attr('ink'), 0., 1., 1.50, 1.37))                     # or a low orange sun paints its gloss brown
        t.out(h)
    return m
def skinmat():
    m, t = material('pb_skin')
    if t:
        b = t.rng(t.attr('bare'), .35, .75); mo = t.attr('mouth'); o = t.n('ShaderNodeAttribute', attribute_name='rest').outputs['Vector']; c = t.mix(b, t.mix(t.attr('ink'), (.60, .54, .46, 1), (.022, .018, .017, 1)), (.016, .014, .015, 1)); t.out(t.pbr(c, t.mix(b, (.8,) * 3 + (1,), t.mix(t.m('MAXIMUM', mo, t.attr('ink')), (.32,) * 3 + (1,), (.58,) * 3 + (1,))), 0., Normal=t.bump(t.noise(o, 520., 4), .0006, .6), **{'Coat Weight': t.mul(b, t.m('SUBTRACT', .35, t.mul(t.m('MAXIMUM', mo, t.attr('ink')), .27))), 'Coat Roughness': .22}))
    return m
def bear(b=None):
    b = np.load(os.environ.get('BEAR') or BB + '/bear.npz') if b is None else b; O = []; add = O.append; inked = 'fur_ink' in b; ink_ = lambda k: b[k + '_ink'] if inked else np.zeros(len(b[k + '_v']))
    add(obj(mesh('bear_body', b['body_v'], b['body_f'], mats=skinmat(), attrs=dict(bare=np.zeros(len(b['body_v'])), mouth=np.zeros(len(b['body_v'])), rest=b['body_v'], ink=ink_('body'))))); add(obj(mesh('bear_head', b['head_v'], b['head_f'], mats=skinmat(), attrs=dict(bare=b['head_bare'], mouth=b['head_mouth'], rest=b['head_v'], ink=ink_('head')))))
    m, t = material('pb_nose')
    if t: o = t.ob(); v = t.voro(o, 520., 'DISTANCE_TO_EDGE'); t.out(t.pbr((.012, .011, .012), t.rng(v, 0, .3, .42, .24), 0., Normal=t.bump(t.rng(v, 0, .22), .00035, .6), **{'Coat Weight': .35, 'Coat Roughness': .28}))
    add(obj(mesh('bear_nose', b['nose_v'], b['nose_f'], mats=m, normals=b['nose_n'])));
    m, t = material('pb_eyeb')
    if t: o = t.ob(); y = t.sep(o)[1]; r = t.m('ARCCOSINE', y); c = t.mix(t.rng(r, .30, .34, 0, 1, True), (.001, .001, .001, 1), t.mix(t.rng(r, .34, .78), (.034, .015, .007, 1), (.008, .004, .003, 1))); c = t.mix(t.rng(r, .95, 1.25), c, (.045, .030, .026, 1)); t.out(t.pbr(c, .25, 0., **{'Coat Weight': 1., 'Coat Roughness': .01, 'Coat IOR': 1.45}))
    a = np.linspace(0, np.pi, 40); v, f = lathe([(np.sin(q) + 1e-5, -np.cos(q)) for q in a], 48, False); v = v[:, [0, 2, 1]]; em = mesh('eye', v, [f[0][:, ::-1]], mats=m)
    for k, c in enumerate(b['eyes']): R = b['head_R'] @ np.array(Matrix.Rotation(rad(-EYT if k else EYT), 3, 'Z')); M = np.eye(4); M[:3, :3] = R * b['eye_r']; M[:3, 3] = c; o = obj(em, f'bear_eye{k}'); o.matrix_world = Matrix(M.tolist()); add(o)
    S = Soup(); 
    for q in b['claws']:
        w = (.0062, .0056, .0040, .0008); [S.tube(q[i], q[i + 1], w[i], 'claw', 14, w[i + 1]) for i in range(3)]
    add(S.build('bear_claws', lambda n: simple('pb_claw', CLAW, .28, **{'Coat Weight': .4})))
    P, r, H = b['fur'], b['fur_r'], b['fur_h']; n, k, _ = P.shape; cu = bpy.data.hair_curves.new('bear_fur'); cu.add_curves([k] * n); u = np.linspace(0, 1, k); taper = 1 - .82 * u ** 2.2; W = float(os.environ.get('THICK', 1.)); at = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); at.data.foreach_set('value', (r[:, None] * taper[None] * W).astype(np.float32).ravel()); cu.attributes['position'].data.foreach_set('vector', P.astype(np.float32).ravel()); (at2 := cu.attributes.new('ink', 'FLOAT', 'CURVE')).data.foreach_set('value', b['fur_ink'].astype(np.float32)) if inked else None; cu.materials.append(furmat('pb_fur', inked)); cu.update_tag(); add(obj(cu, 'bear_fur'))
    for s in 'RL': O.extend(skate(b['foot' + s], s, .3 if s == 'R' else .9))
    return O
