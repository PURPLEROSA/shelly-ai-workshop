"""python shots.py OUTDIR WxH SPP cams frames [keep] [jpg]    Render the jump: for each frame the bear and the beach are posed once, then every camera takes its picture.
cams: 1,2,..12 or 'all'; 0 is the opening close-up, a different performance, so it runs on its own. frames: 0-47, 0-47/6 or a list. EXR frames already on disk are skipped, so the job can be stopped and resumed."""
import time; t00 = time.time(); from puppet import *; import film as FM, cams as CM
A = sys.argv[1:]; OUT = A[0]; W_, H_ = map(int, A[1].split('x')); SPP = int(A[2]); keep = float(A[5]) if len(A) > 5 else 1.; JPG = 'jpg' in A
def span(s): return [i for p in s.split(',') for i in (range(int(p.split('/')[0].split('-')[0]), int(p.split('/')[0].split('-')[1]) + 1, int(p.split('/')[1]) if '/' in p else 1) if '-' in p else [int(p)])]
CS = list(range(1, 13)) if A[3] == 'all' else span(A[3]); FR = span(A[4]); I0 = 676; G_ = .15; os.makedirs(OUT, exist_ok=True)
ext = 'jpg' if JPG else 'exr'; name = lambda c, i: f'{OUT}/c{c:02d}/f{i:04d}.{ext}'; todo = [(i, [c for c in CS if not os.path.exists(name(c, i))]) for i in FR]; todo = [q for q in todo if q[1]]; print('@@ pictures to make:', sum(len(q[1]) for q in todo), flush=True)
if not todo: sys.exit()
F_ = FM.Film(SPP, W_, H_); sc = F_.sc; print("@@ film %.0fs" % (time.time() - t00), flush=True)
her = list(F_.k.eyes)
for o in list(bpy.data.objects):                                                          # she has the day off
    if o.name.startswith(('sk_', 'fill')) or o in her: bpy.data.objects.remove(o, do_unlink=True)
BX = np.array([-1.35, 63.5, G_]); YAW = math.radians(162.5); PL_ = np.eye(4); PL_[:3, :3] = MO.Rz(YAW); PL_[:3, 3] = BX; w3 = lambda p: PL_[:3, :3] @ np.asarray(p, float) + BX
FACE = CS == [0]; B = MO.Bear(perf_=MO.face_idle if FACE else MO.perf, keep=keep); P = Puppet(B, PL_, I0); co = bpy.data.collections.new('pb'); [co.objects.link(o) for o in P.obs]; ec = bpy.data.collections.new('eyes'); [ec.objects.link(o) for o in P.obs if o.name.startswith(('bear_eye', 'bear_nose'))]
import props; props.place(PL_, CM.COOL); 
for o in bpy.data.objects:                                                                # nobody stands on the track or in front of a lens
    n = o.name.split('.')[0]
    if n in ('pp', 'walker'):
        q = np.array([o.matrix_world.translation[:]]); 
        if n == 'walker' and o.animation_data: sc.frame_set(I0 + 24); q = np.array([o.matrix_world.translation[:]])
        l = PL_[:3, :3].T @ (q[0] - BX)
        if (abs(l[1]) < 14 and -13 < l[0] < 5.5) and q[0][0] > -11.5: o.hide_render = True; o.animation_data_clear() if o.animation_data else None; o.hide_render = True
    if o.name.startswith(('car', 'van', 'bus', 'suv', 'truck')) and -9 < (PL_[:3, :3].T @ (np.array(o.matrix_world.translation[:]) - BX))[1] < 9: pass
for o in bpy.data.objects:                                                                # the sun reaches the track: palms and lamps throw no shadow on it
    if o.name.startswith(('palm', 'tallpalm', 'street', 'lamp')): o.visible_shadow = False
for i, o in enumerate([o for o in bpy.data.objects if o.name.startswith('pp') and o.type == 'MESH' and o.data.name.startswith('pp_surfer_stand')]): o.data = F_.W.crowd.me[('girl_phone', 'dude_phone', 'girl_talk')[i % 3]]     # the wetsuits stand too stiffly for this many lenses
for n, l, a in props.CROWD: q = w3((l[0], l[1], 0)); F_.W.crowd.stand(n, q[0], q[1], G_, YAW + math.radians(a))
ts = np.arange(-1, 50) / MO.FPS; C_ = CM.face_camera(ts) if FACE else CM.cameras(ts); cam = {}
for c in CS:
    d = C_[c]; cd = bpy.data.cameras.new(f'k{c}'); o = obj(cd, f'k{c}'); M = np.tile(np.eye(4), (len(ts), 1, 1)); M[:, :3, :3] = PL_[:3, :3] @ d['R']; M[:, :3, 3] = d['p'] @ PL_[:3, :3].T + BX; P.key.__func__(type('q', (), dict(f0=I0, fr=np.arange(-1, 50)))(), o, M); cd.sensor_width = 36; cd.sensor_fit = 'HORIZONTAL'; cd.clip_start = .012; cd.clip_end = 30000; bake(cd, 'lens', d['lens'], I0 + np.arange(-1, 50)); cd.dof.use_dof = True; cd.dof.aperture_fstop = d['fst']; bake(cd, 'dof.focus_distance', d['foc'], I0 + np.arange(-1, 50)); cam[c] = (o, M, d)
def full(d): M = np.tile(np.eye(4), (len(ts), 1, 1)); M[:, :3, :3] = PL_[:3, :3] @ d['R']; M[:, :3, 3] = d['p'] @ PL_[:3, :3].T + BX; return M
def seen(d): q = np.einsum('nji,nj->ni', d['R'], (Q_.at('hip', ts) + np.array([0, 0, .28])) - d['p']); z = np.maximum(-q[:, 2], .05); return np.stack([.5 + q[:, 0] / z * d['lens'] / 36, .5 - q[:, 1] / z * d['lens'] / 36 * W_ / H_], 1)[1:]                 # where the bear stands in the picture
Q_ = CM.Act(MO.face_idle) if FACE else CM.Act()
np.savez(f'{OUT}/cams%s.npz' % ('0' if FACE else ''), I0=I0, **{f'box{c}': seen(d) for c, d in C_.items()}, **{f'{k}{c}': v for c, d in C_.items() for k, v in (('M', full(d)[1:]), ('L', d['lens'][1:]), ('ev', d['ev']))})
def lamp(n, size, col, coll): L = bpy.data.lights.new(n, 'AREA'); L.size = size; L.color = col; o = obj(L, n); o.visible_camera = False; o.light_linking.receiver_collection = coll; return o
KEY, FILL, SPARK = lamp('key', 1.8, (1., .96, .92), co), lamp('fil', 1.6, (.80, .84, 1.), co), lamp('spark', .8, (1., .95, .88), ec)
def light(c, i):
    """Two cards and a spark for the eyes ride with each camera; they touch only the bear."""
    o, M, d = cam[c]; Q = M[i + 1]; tg = w3(B.o['pos'][i] + [0, 0, .3]) if False else w3(np.array([0, B.o['pos'][i][1], B.o['pos'][i][2] + .3])); D = max(np.linalg.norm(Q[:3, 3] - tg), 1.6); u = (tg - Q[:3, 3]) / D; D0 = min(D, 4.2); base = tg - u * D0; k = (D0 / 5.4) ** 2
    for L, off, e in ((KEY, (-2.4, 1.7), 78 * d['card']), (FILL, (2.8, .6), 14 * d['card'])): p = base + Q[:3, 0] * off[0] * D0 / 4 + np.array([0, 0, 1.]) * off[1] * D0 / 4; p[2] = max(p[2], .7); L.location = p; L.rotation_euler = (Vector(tg) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); L.data.energy = e * k + 1e-4; L.hide_render = e == 0
    h = w3(np.asarray(CACHE.at('head', np.array([i / MO.FPS])))[0]); u = h - Q[:3, 3]; D = np.linalg.norm(u); u /= D; p = h - u * min(D, 2.2) + Q[:3, 0] * -.35 + np.array([0, 0, .5]); SPARK.location = p; SPARK.rotation_euler = (Vector(h) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); SPARK.data.energy = 9. * d['eye'] + 1e-4
def tint():
    """The film colours its sky while grading. Here fast blur mixes sky and subject inside a pixel, so the same colouring happens at the source, for camera rays only."""
    nt = sc.world.node_tree; t = NT(nt, False); bg = [n for n in nt.nodes if n.type == 'BACKGROUND'][0]; src = bg.inputs[0].links[0].from_socket; z = t.sep(t.n('ShaderNodeTexCoord').outputs['Generated'])[2]; r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; nt.links.new(t.m('DIVIDE', z, .7), r.inputs[0]); [e.new(.5) for _ in range(2)]
    for q_, x, c in zip(e, (0, .10 / .7, .4, 1.), ((1.02, .60, .34), (.96, .50, .52), (.74, .40, .72), (.50, .36, .86))): q_.position = x; q_.color = (*c, 1)
    mul = t.n('ShaderNodeVectorMath', {0: src, 1: r.outputs[0]}, operation='MULTIPLY').outputs[0]; nt.links.new(t.mix(t.n('ShaderNodeLightPath').outputs['Is Camera Ray'], src, mul), bg.inputs[0])
tint(); CACHE = CM.Act(B.perf); k = sc.cycles; k.use_fast_gi = False; k.max_bounces = 14; k.transmission_bounces = 12; k.glossy_bounces = 4; k.diffuse_bounces = 2; k.transparent_max_bounces = 10; k.sample_clamp_indirect = 6; k.use_adaptive_sampling = False; k.samples = SPP; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .34
if JPG: sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.view_settings.look = 'AgX - Medium High Contrast'; k.max_bounces = 7; k.transmission_bounces = 6
else:
    sc.view_layers[0].use_pass_mist = True; m = sc.world.mist_settings; m.start, m.depth, m.falloff = 0., 20000., 'LINEAR'; f = sc.render.image_settings
    if hasattr(f, 'media_type'): f.media_type = 'MULTI_LAYER_IMAGE'
    f.file_format, f.color_depth, f.exr_codec = 'OPEN_EXR_MULTILAYER', '16', 'DWAA'
sc.render.use_file_extension = False; print('@@ built %.0fs' % (time.time() - t00), flush=True); t0 = time.time(); n = 0; tot = sum(len(q[1]) for q in todo)
for i, cs in todo:
    sc.frame_set(I0 + i); F_.W.set(I0 + i); sc.cycles.seed = i * 7 + 1; P.frame(i)
    for c in cs:
        t1 = time.time(); sc.camera = cam[c][0]; light(c, i); sc.view_settings.exposure = 1. + cam[c][2]['ev'] - .4; p = name(c, i); os.makedirs(os.path.dirname(p), exist_ok=True); sc.render.filepath = p + '.part'; bpy.ops.render.render(write_still=True); os.replace(p + '.part', p); n += 1; print('@@ c%02d f%02d %.1fs   %d/%d, %.0f min left' % (c, i, time.time() - t1, n, tot, (tot - n) * (time.time() - t0) / n / 60), flush=True)
