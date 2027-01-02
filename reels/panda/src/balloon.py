"""python balloon.py SPRITES captions.json [name,name]    Renders every balloon once in Blender, large and cut out: each letter in yellow and pink, the stitched black cushion of each line, the pink pills. captions.py then plays with them.
captions.json: {"name": {"lines": [["TRACKING", y, height], ...], "pink": characters drawn in pink in the last line, "pill": small line, "pilly": y, "hits": [frames when the ground shakes]}}; y (top) and height in thousandths of the picture's height."""
import sys, os, json, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../roller-3d/src')]; from bl import *; from letters import *; import captions as CP
TALL, PPU = CP.TALL, 400; YEL, PNK, BLK, PILL = (1., .615, .001), (.96, .345, .505), (.0055, .005, .0065), (1., .70, .79)
def rubber(name, col, rough=.17, coat=.55, spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = NT(m.node_tree); o = t.ob(); n = t.bump(t.noise(o, 7., 2), .010, .35, t.bump(t.noise(o, 160., 2), .0006, .25)); t.out(t.pbr((*col, 1), rough, 0., Normal=n, **{'Coat Weight': coat, 'Coat Roughness': .07, 'Specular IOR Level': spec})); return m
def setup(spp):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = NT(w.node_tree); d = t.sep(t.n('ShaderNodeTexCoord').outputs['Generated']); g = t.rng(d[1], -1., 1., .30, 1.05); t.n('ShaderNodeOutputWorld', {0: t.n('ShaderNodeBackground', {0: t.mix(g, (.50, .46, .44, 1), (.92, .97, 1.05, 1)), 1: .62})})
    def far(loc, size, e, col=(1, 1, 1)): l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = [3 * v for v in size]; l.energy = e * 9; l.color = col; o = obj(l, 'a', loc=[3 * v for v in loc]); o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
    far((-3.4, 6.0, 5.2), (5.0, 2.2), 560); far((5.6, 1.2, 3.2), (1.0, 4.5), 120, (1., .95, .88)); far((-.5, -5.8, 3.), (7., 1.2), 90, (1., .90, .86)); far((0, 0, 9.), (8., 8.), 190).visible_glossy = False                     # far away, so that every letter has its highlight in the same place; the last one fills the shadows without a reflection
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; sc.camera = obj(c, 'c', loc=(0, 0, 12)); r = sc.render; r.engine = 'CYCLES'; r.film_transparent = True; k = sc.cycles; k.samples = spp; k.use_adaptive_sampling = True; k.adaptive_threshold = .02; k.use_denoising = True; k.max_bounces = 5; k.glossy_bounces = 3; k.diffuse_bounces = 3; sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.compression = 20; return sc
def font(t, size, mat, w='700'):
    from fontTools.ttLib import TTFont; he = any('\u0590' <= q <= '\u05ff' for q in t); f = os.path.join(HERE, '../../polar-bear/build/fonts/rubik-%s-%s-normal.woff2' % ('hebrew' if he else 'latin', w)); o = os.path.join(OUT, '_%s%s.ttf' % (he, w))
    if not os.path.exists(o):
        q = TTFont(f); q.flavor = None; q.save(o)
        if he:                                                                                  # the Hebrew file has no commas or question marks: borrow them
            l = TTFont(f.replace('hebrew', 'latin')); l.flavor = None; g, h_ = q['glyf'], l['glyf']
            for ch in ',.?!':
                a = l.getBestCmap()[ord(ch)]; n = 'x_' + a; g[n] = h_[a]; q['hmtx'][n] = l['hmtx'][a]; [t_.cmap.__setitem__(ord(ch), n) for t_ in q['cmap'].tables if t_.isUnicode()]
            [q.__delitem__(k) for k in ('GSUB', 'GPOS', 'GDEF') if k in q]; q.save(o)
    c = bpy.data.curves.new('t', 'FONT'); c.font = bpy.data.fonts.load(o, check_existing=True); c.body = t[::-1] if he else t; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .004; c.materials.append(mat); return c
def pill(w, h, d):
    def fn(P): q = np.abs(P) - F((w / 2 - h / 2, 0, 0)); x = np.maximum(q[..., 0], 0); return np.sqrt(x * x + P[..., 1] ** 2 + (P[..., 2] * h / 2 / d) ** 2) - h / 2
    v, f, n = surf(fn, (-w / 2 - .05, -h / 2 - .05, -d - .05), (w / 2 + .05, h / 2 + .05, d + .05), .012 + .008 * (w > 3)); return mesh('pill', v, f)
def shoot(obs, w, h, ppu, name):
    """One cut-out picture, w by h units round the origin."""
    r = sc.render; r.resolution_x, r.resolution_y = int(np.ceil(w * ppu / 2) * 2), int(np.ceil(h * ppu / 2) * 2); sc.camera.data.ortho_scale = r.resolution_x / ppu; r.filepath = name; t = time.time(); bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(o) for o in obs]; print('@@', os.path.basename(name), '%.1fs' % (time.time() - t), flush=True)
if __name__ == '__main__':
    OUT, D = sys.argv[1], json.load(open(sys.argv[2])); names = sys.argv[3].split(',') if len(sys.argv) > 3 else list(D); os.makedirs(OUT, exist_ok=True); sc = setup(40); M = dict(y=rubber('yel', YEL), p=rubber('pnk', PNK), b=rubber('blk', BLK, .36, .10, .35), l=rubber('pil', PILL, .38, .12), i=rubber('ink', (.004, .004, .005), .6, 0., .2))
    for n in names:
        for j, L in enumerate(CP.lines(D[n])):
            for c, col, *_ in L['letters']:
                p = f"{OUT}/{CP.key(c, col)}.png"
                if os.path.exists(p): continue
                v, f, _n = letter(c, .009); shoot([obj(mesh('g', (v - F((width(c) / 2, .5, 0))) * F((1, TALL, 1)), f, mats=M[col]))], width(c) + .24, 1.16 * TALL, PPU, p)
            p = f"{OUT}/{CP.key(L['text'], 'c')}.png"
            if not os.path.exists(p): v, f, _n = cushion(L['text'], L['lay'], h=.011); q = min(400, max(130, L['k'] * 108 * 1.35)); shoot([obj(mesh('c', (v - F((L['w'] / 2, .5, 0))) * F((1, TALL, 1)), f, mats=M['b']))], L['w'] + .52, 1.5 * TALL, q, p)
        if D[n].get('pill'):
            p = f"{OUT}/{CP.key(D[n]['pill'], 'l')}.png"
            if os.path.exists(p): continue
            o = obj(font(D[n]['pill'], .56, M['i']), 'pt', loc=(0, 0, .32)); bpy.context.view_layer.update(); w = o.dimensions.x + 1.25; q = pill(w, 1., .30); q.materials.append(M['l']); shoot([o, obj(q)], w + .1, 1.1, 160, p)
    print('@@ all there')
