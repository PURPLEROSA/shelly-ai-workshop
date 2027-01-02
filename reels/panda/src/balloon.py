"""python balloon.py OUTDIR SPEC.json name,name SPP [frames]    The balloon captions, as pictures with transparency (1080 x 1920). Yellow rubber letters that blow up one after the other, a pink number, a stitched black cushion behind them, a soft pink pill for the small line.
SPEC: {"name": {"lines": [["TRACKING", y, height], ...], "pink": "characters drawn in pink in the last line", "pill": "small line", "pilly": y, "hits": [frames when the ground shakes]}}; y (top) and height in thousandths of the picture's height; a height of 0 fits the line to the width."""
import sys, os, json, math, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../roller-3d/src')]; from bl import *; from letters import *; from mathutils import Euler
W_, H_ = 1080, 1920; TALL = 1.13
YEL, PNK, BLK, PILL = (1., .615, .001), (.96, .345, .505), (.0055, .005, .0065), (1., .70, .79)
def rubber(name, col, rough=.17, sss=.0, coat=.55, spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = NT(m.node_tree); o = t.ob(); n = t.bump(t.noise(o, 7., 2), .010, .35, t.bump(t.noise(o, 160., 2), .0006, .25)); t.out(t.pbr((*col, 1), rough, 0., Normal=n, **{'Subsurface Weight': sss, 'Subsurface Radius': (.5, .3, .1), 'Subsurface Scale': .10, 'Coat Weight': coat, 'Coat Roughness': .07, 'Specular IOR Level': spec})); return m
def setup(spp, cy=0.):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 24; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = NT(w.node_tree); d = t.sep(t.n('ShaderNodeTexCoord').outputs['Generated']); g = t.rng(d[1], -1., 1., .30, 1.05); t.n('ShaderNodeOutputWorld', {0: t.n('ShaderNodeBackground', {0: t.mix(g, (.50, .46, .44, 1), (.92, .97, 1.05, 1)), 1: .62})})
    def area(loc, size, e, col=(1, 1, 1), to=(0, 0, 0)): l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = e; l.color = col; o = obj(l, 'a', loc=loc); o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
    K = 3.; up = lambda a: tuple(K * v for v in a); far = lambda loc, size, e, col=(1, 1, 1): area((up(loc)[0], up(loc)[1] + cy, up(loc)[2]), up(size), e * K * K, col, (0, cy, 0))                                             # far away, so that every letter has its highlight in the same place
    far((-3.4, 6.0, 5.2), (5.0, 2.2), 560); far((5.6, 1.2, 3.2), (1.0, 4.5), 120, (1., .95, .88)); far((-.5, -5.8, 3.), (7., 1.2), 90, (1., .90, .86)); far((0, 0, 9.), (8., 8.), 190).visible_glossy = False                     # the last one fills the shadows without a reflection
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 10.; c.sensor_fit = 'HORIZONTAL'; cam = obj(c, 'c', loc=(0, 0, 12)); sc.camera = cam; r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = W_, H_; r.film_transparent = True; r.use_persistent_data = True; k = sc.cycles; k.samples = spp; k.use_adaptive_sampling = True; k.adaptive_threshold = .02; k.use_denoising = True; k.max_bounces = 5; k.glossy_bounces = 3; k.diffuse_bounces = 3; sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.compression = 20; r.use_border = True; r.use_crop_to_border = False; return sc
_m = {}
def glyph(c, mat): k = c + mat.name; _m[k] = _m.get(k) or mesh(k, *(lambda v, f, n: (v - F((width(c) / 2, .5, 0)), f))(*letter(c)), mats=mat); return _m[k]
def font(t, size, mat, w='700'):
    from fontTools.ttLib import TTFont; he = any('\u0590' <= q <= '\u05ff' for q in t); f = os.path.join(HERE, '../../polar-bear/build/fonts/rubik-%s-%s-normal.woff2' % ('hebrew' if he else 'latin', w)); o = '/tmp/_%s%s.ttf' % (he, w)
    if not os.path.exists(o):
        q = TTFont(f); q.flavor = None; q.save(o)
        if he:                                                                                  # the Hebrew file has no commas or question marks: borrow them
            l = TTFont(f.replace('hebrew', 'latin')); l.flavor = None; g, h_ = q['glyf'], l['glyf']
            for ch in ',.?!':
                a = l.getBestCmap()[ord(ch)]; n = 'x_' + a; g[n] = h_[a]; q['hmtx'][n] = l['hmtx'][a]; [t_.cmap.__setitem__(ord(ch), n) for t_ in q['cmap'].tables if t_.isUnicode()]
            [q.__delitem__(k) for k in ('GSUB', 'GPOS', 'GDEF') if k in q]; q.save(o)
    c = bpy.data.curves.new('t', 'FONT'); c.font = bpy.data.fonts.load(o, check_existing=True); c.body = t[::-1] if he else t; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .004; c.materials.append(mat); return c
def pill(w, h, d):
    from sdf import ln
    def fn(P): q = np.abs(P) - F((w / 2 - h / 2, 0, 0)); x = np.maximum(q[..., 0], 0); return np.sqrt(x * x + P[..., 1] ** 2 + (P[..., 2] * h / 2 / d) ** 2) - h / 2
    v, f, n = surf(fn, (-w / 2 - .05, -h / 2 - .05, -d - .05), (w / 2 + .05, h / 2 + .05, d + .05), .022); return mesh('pill', v, f)
class Caption:
    """Everything of one caption, and where each part is at a given frame."""
    def __init__(s, sc, spec, M):
        s.sc, s.q, s.parts = sc, spec, []; i = 0; t0, step = spec.get('start', 0), spec.get('step', .62); top = lambda y: (H_ / 2 - y * H_ / 1000) / W_ * 10; lines = spec['lines']
        for j, (text, y, h) in enumerate(lines):
            lay, w = layout(text, spec.get('gap', -.030), seed=j + 3); k = h * H_ / 1000 / W_ * 10 / TALL if h else spec.get('fit', 9.72) / (w + .32); lines[j] = (text, y, k * TALL / 10 * W_ / H_ * 1000); x0 = -w / 2 * k + (spec['at'][j] / 100 - 5 if 'at' in spec else 0); y0 = top(y) - k * TALL / 2; z = -.45 * k * j * .6
            v, f, n = cushion(text, lay); o = obj(mesh('cushion', (v - F((w / 2, .5, 0))) * F((k, k * TALL, k)), f, mats=M['blk']), 'cushion', loc=(x0 + w / 2 * k, y0, z)); s.parts.append(dict(o=o, t=t0 - 1 + (step * j if 'at' in spec else 2 * j), kind='c', loc=o.location.copy(), k=1., w=w * k, ph=j))
            for c, x, b, g in lay: o = obj(glyph(c, M['pnk'] if j == len(lines) - 1 and c in spec.get('pink', '') else M['yel']), c, loc=(x0 + (x + width(c) / 2) * k, y0, z + .05 * k)); s.parts.append(dict(o=o, t=t0 + i * step, kind='l', loc=o.location.copy(), k=k, g=g, ph=i)); i += 1
        if spec.get('pill'):
            y = top(spec['pilly']); ht = spec.get('pillh', 34) * H_ / 1000 / W_ * 10; c = font(spec['pill'], ht * .56, M['ink']); o = obj(c, 'pt', loc=(0, y, .9)); bpy.context.view_layer.update(); w = o.dimensions.x + ht * 1.25; p = pill(w, ht, ht * .30); p.materials.append(M['pil']); q = obj(p, 'pill', loc=(0, y, .9 - ht * .30)); s.parts += [dict(o=q, t=i * .62 + 1, kind='p', loc=q.location.copy(), k=1., ph=0), dict(o=o, t=i * .62 + 1, kind='p', loc=o.location.copy(), k=1., ph=0)]
    def at(s, f):
        """Blow up with a wobble; afterwards float; jump when the animal lands."""
        T = f / 24
        for p in s.parts:
            a = (f - p['t']) / 24 + .03; e = 0. if a <= 0 else 1 - math.exp(-a * 15) * math.cos(a * 27); q = sum(math.exp(-(T - h / 24) * 8) * math.sin((T - h / 24) * 34) * (T > h / 24) for h in s.q.get('hits', [])); o = p['o']; o.hide_render = e < .02; ph = p['ph'] * .9
            if p['kind'] == 'l': k = p['k'] * e; o.scale = (k * (1 - .07 * q), k * TALL * (1 + .10 * q), k * (1 + .05 * q)); o.location = p['loc'] + Vector((0, .018 * math.sin(T * 2.6 + ph) + .05 * q * p['k'], 0)); o.rotation_euler = Euler((.03 * math.sin(T * 2.1 + ph * 1.3), .07 * math.sin(T * 2.3 + ph), rad(2.2 * p['g'] + 1.1 * math.sin(T * 2.4 + ph * 1.7) + 5 * q * p['g'])))
            elif p['kind'] == 'c': e = min(1., .55 + .45 * e) if a > 0 else 0; o.hide_render = a <= 0; o.scale = (e * (1 - .02 * q), e * (1 + .03 * q), 1); o.location = p['loc']
            else: o.scale = (e, e, e); o.location = p['loc'] + Vector((0, .03 * q, 0))
if __name__ == '__main__':
    A = sys.argv[1:]; OUT, SP, names, spp = A[0], json.load(open(A[1])), A[2].split(','), int(A[3]); fr = [int(x) for x in A[4].split(',')] if len(A) > 4 and '-' not in A[4] else range(*(lambda a, b: (a, b + 1))(*map(int, (A[4] if len(A) > 4 else '0-47').split('-'))))
    for n in names:
        fs = [f for f in fr if not os.path.exists(f'{OUT}/{n}/t{f:04d}.png')]
        if not fs: continue
        q = SP[n]; my = [y + (h or 90) / 2 for _, y, h in q['lines']]; sc = setup(spp, (.5 - (min(my) + max(my)) / 2000) * 10 * H_ / W_); _m.clear(); M = dict(yel=rubber('yel', YEL), pnk=rubber('pnk', PNK), blk=rubber('blk', BLK, .36, 0., .10, .35), pil=rubber('pil', PILL, .38, .0, .12), ink=rubber('ink', (.004, .004, .005), .6, 0., 0., .2)); C = Caption(sc, q, M)
        ys = [y for _, y, h in q['lines']] + [y + h for _, y, h in q['lines']] + ([q['pilly'] - 30, q['pilly'] + 30] if q.get('pill') else []); r = sc.render; r.border_min_x, r.border_max_x = 0, 1; r.border_max_y, r.border_min_y = min(1, 1 - (min(ys) - 45) / 1000), max(0, 1 - (max(ys) + 45) / 1000)
        for f in fs: t = time.time(); C.at(f); os.makedirs(f'{OUT}/{n}', exist_ok=True); r.filepath = f'{OUT}/{n}/t{f:04d}.png'; bpy.ops.render.render(write_still=True); print('@@', n, f, '%.1fs' % (time.time() - t), flush=True)
