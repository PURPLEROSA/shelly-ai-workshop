"""What the bear jumps over, and who is watching."""
from bearrig import *; import world as W
CROWD = [('dude_phone', (4.6, 1.6), 97), ('girl_cheer', (5.3, -.6), 85), ('girl_phone', (4.9, 4.4), 120), ('dude_cheer', (5.4, -3.2), 60), ('dude_cheer', (-6.2, -5.2), -60), ('girl_phone', (-5.6, -7.5), -40), ('tourist_stand', (5.2, 8.6), 140), ('lady_stand', (-6.4, 8.2), -130)]              # track space, and which way they face
def plastic(name, col):
    """Moulded polyethylene that has been to the beach before: orange-peel skin, rubbed edges, salt and sand low down."""
    m, t = material(name)
    if t:
        o = t.n('ShaderNodeTexCoord').outputs['Object']; g = t.n('ShaderNodeNewGeometry'); z = t.sep(g.outputs['Position'])[2]; c = np.array(col); fade = t.rng(t.noise(o, 5., 5, .6), .35, .7); base = t.mix(t.mul(fade, .45), (*c, 1), (*(c * .82 + .10), 1)); scr = t.rng(t.noise(t.scl(o, (3., 40., 26.)), 6., 5, .72), .63, .70); base = t.mix(t.mul(scr, .30), base, (*(c * .5 + .42), 1))
        low = t.mul(t.rng(z, .11, .0), t.rng(t.noise(o, 22., 6, .7), .40, .66)); base = t.mix(t.mul(low, .75), base, (.46, .33, .22, 1)); pt = t.rng(g.outputs['Pointiness'], .52, .60); base = t.mix(t.mul(pt, .22), base, (*(c * .4 + .50), 1))
        n = t.bump(t.noise(o, 1100., 2, .5), .00016, .55, t.bump(t.noise(o, 7., 3), .0018, .35)); t.out(t.pbr(base, t.add(t.rng(t.noise(o, 16., 5, .65), .3, .7, .40, .54), t.mul(low, .3)), 0., Normal=n, **{'Specular IOR Level': .45, 'Subsurface Weight': .10, 'Subsurface Scale': .006}))
    return m
def ice():
    m, t = material('ice')
    if t: o = t.n('ShaderNodeTexCoord').outputs['Object']; n = t.noise(o, 60., 4, .6); fr = t.rng(t.noise(o, 26., 3, .55), .42, .66); t.out(t.pbr((.93, .97, 1.), t.rng(n, .35, .7, .03, .16), 0., Normal=t.bump(t.noise(o, 38., 3), .0030, .6), **{'Transmission Weight': t.rng(fr, 0, 1, .94, .45), 'IOR': 1.31, 'Subsurface Weight': .5, 'Subsurface Scale': .02}))
    return m
def pop(col, name):
    m, t = material(name)
    if t: o = t.n('ShaderNodeTexCoord').outputs['Object']; n = t.noise(o, 90., 4, .6); t.out(t.pbr(t.mix(t.rng(n, .42, .75, 0, .42), (*col, 1), (*(np.array(col) * .4 + .55), 1)), t.rng(n, .35, .7, .12, .38), 0., Normal=t.bump(t.noise(o, 160., 4), .0009, .7), **{'Subsurface Weight': .6, 'Subsurface Radius': (1., .35, .4), 'Subsurface Scale': .012, 'Coat Weight': .5, 'Coat Roughness': .12}))
    return m
def cooler(name, body, lid, open_=False, hinge=True):
    """A picnic cooler 62 x 40 x 38 cm, long side across the track."""
    out = []; add = lambda me, loc=(0, 0, 0), rot=(0, 0, 0): out.append(obj(me, 'cooler', loc=loc, rot=rot)); bb = lambda n, d, r, mt, sg=3: bpy.data.meshes.get(n) or mesh(n, *bevel_box(*d, r, sg), mats=mt); b, l = plastic('pc_' + name, body), plastic('pl_' + name, lid); dark = simple('pc_dark', (.03, .03, .035), .5)
    if open_: S = Soup(); th = .028; X, Y, Z = .31, .20, .33; [S.box(a, b_, c, d, e, f, 'w', .008) for a, b_, c, d, e, f in ((-X, X, -Y, -Y + th, .02, Z), (-X, X, Y - th, Y, .02, Z), (-X, -X + th, -Y + .01, Y - .01, .02, Z), (X - th, X, -Y + .01, Y - .01, .02, Z), (-X + .01, X - .01, -Y + .01, Y - .01, .02, .06))]; o = S.build('cl_' + name, lambda n: b); out.append(o)
    else: add(bb('cb_' + name, (.62, .40, .31), .022, b), (0, 0, .175)); add(bb('ct_' + name, (.64, .42, .065), .024, l), (0, 0, .3625))
    if open_ and hinge: add(bb('ct_' + name, (.64, .42, .055), .022, l), (0, -.255, .47), (rad(-104), 0, 0))
    if not open_ or hinge: add(bb('cr_' + name, (.632, .412, .020), .007, b), (0, 0, .314 if not open_ else .305)) if not open_ else None
    for s in (-1, 1): add(bb('cl2', (.050, .016, .062), .005, dark), (s * .17, .214, .335)) if not open_ else None; add(bb('ck', (.040, .010, .040), .004, dark), (s * .17, -.214, .335)) if not open_ else None
    for s in (-1, 1): add(bb('ch', (.022, .16, .030), .009, dark), (s * .325, 0, .25)); [add(bb('cf', (.05, .05, .02), .006, dark), (s * .25, q * .14, .010)) for q in (-1, 1)]
    add(bpy.data.meshes.get('cbrand') or W.letters('SHOTCALLER', .062, .0016, simple('pb_ink2', (.80, .03, .20) if name != 'pink' else (.92, .92, .92), .3), 'cbrand', .0003), (0, .2015, .17), (rad(90), 0, math.pi)) if name != 'pink' else None; return out
def filling(seed, pops):
    g = np.random.default_rng(seed); me = bpy.data.meshes.get('icecube') or mesh('icecube', *bevel_box(.042, .040, .036, .008, 3), mats=ice()); out = []
    for _ in range(130): r = g.uniform(.8, 1.12); out.append(obj(me, 'cube', loc=(g.uniform(-.255, .255), g.uniform(-.15, .15), g.uniform(.225, .335) + .02 * g.random()), rot=g.uniform(0, 6.28, 3), scl=(r, r, r)))
    v, f = bevel_box(.062, .026, .125, .0125, 4); v = np.array(v); f_ = f; k = np.clip(v[:, 2] / .0625, 0, 1); v[:, 0] *= 1 - .22 * k ** 4; sv = bevel_box(.0105, .0026, .070, .0012, 2); wood = simple('stick', (.62, .44, .26), .6)
    for x, y, z, rx, ry, rz, c in pops: M = Matrix.Translation((x, y, z)) @ Euler((rx, ry, rz)).to_matrix().to_4x4(); nm = 'pop%d' % c; o = obj(bpy.data.meshes.get(nm) or mesh(nm, v, f_, mats=pop([(.95, .10, .30), (.98, .42, .05), (.30, .62, .10)][c], nm)), 'pop'); o.matrix_world = M; s = obj(bpy.data.meshes.get('stick') or mesh('stick', *sv, mats=wood), 'stick'); s.matrix_world = M @ Matrix.Translation((0, 0, .092)); out += [o, s]
    return out
def place(PL_, C):
    from mathutils import Euler as E_; globals()['Euler'] = E_; PLM = Matrix(np.asarray(PL_).tolist())
    def put(obs, x, y, a):
        T = PLM @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z'); bpy.context.view_layer.update()
        for o in obs: o.matrix_world = T @ o.matrix_world
    r = C['row']; put(cooler('pink', (.86, .16, .36), (.90, .88, .86)), *r[0]); put(cooler('white', (.86, .85, .83), (.86, .16, .36), True) + filling(3, [(-.10, .02, .372, .16, .2, .4, 0), (.08, -.03, .375, -.1, -.22, -.3, 1), (.19, .06, .365, .2, .1, .9, 2)]), *r[1]); put(cooler('blue', (.10, .42, .62), (.90, .88, .86)), *r[2])
    put(cooler('white', (.86, .85, .83), (.86, .16, .36), True, False) + filling(5, [(.02, -.04, .390, .10, .16, .35, 0), (.13, .05, .372, -.15, -.25, .1, 1), (-.13, .06, .368, .1, .3, 1.1, 2)]), *C['near'])
