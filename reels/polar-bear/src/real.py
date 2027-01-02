"""python real.py OUTDIR WxH SPP cams frames [keep]    The jump on the photographed beach (beach.py). For each frame the bear is posed once, then every camera takes its picture.
cams: 1,2,..12 or 'all'; 0 is the opening close-up. frames: 0-47, 0-47/6 or a list. EXR frames already on disk are skipped, so the job can be stopped and resumed."""
import time; t00 = time.time(); from puppet import *; import cams as CM, beach as BE, props
A = sys.argv[1:]; OUT = A[0]; W_, H_ = map(int, A[1].split('x')); SPP = int(A[2]); keep = float(A[5]) if len(A) > 5 else 1.; E = lambda k, d: float(os.environ.get(k, d))
def span(s): return [i for p in s.split(',') for i in (range(int(p.split('/')[0].split('-')[0]), int(p.split('/')[0].split('-')[1]) + 1, int(p.split('/')[1]) if '/' in p else 1) if '-' in p else [int(p)])]
CS = list(range(1, 13)) if A[3] == 'all' else span(A[3]); FR = span(A[4]); I0 = 3; os.makedirs(OUT, exist_ok=True); name = lambda c, i: f'{OUT}/c{c:02d}/f{i:04d}.exr'; BIG = {0: .8, 7: .88, 12: .88}; sized = lambda c: (int(round(W_ * BIG.get(c, 1) / 8) * 8), int(round(H_ * BIG.get(c, 1) / 8) * 8)) if W_ >= 900 else (W_, H_)                     # fur that fills the frame costs four times as much and is soft with focus anyway
todo = [(i, [c for c in CS if not os.path.exists(name(c, i))]) for i in FR]; todo = [q for q in todo if q[1]]; print('@@ pictures to make:', sum(len(q[1]) for q in todo), flush=True)
if not todo: sys.exit()
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 24; BE.build(sc, sun=E('SUN', 1.))
FACE = CS == [0]; B = MO.Bear(npz=os.environ.get('BEAR'), perf_=MO.face_idle if FACE else MO.perf, keep=keep); P = Puppet(B, np.eye(4), I0); co = bpy.data.collections.new('pb'); [co.objects.link(o) for o in P.obs]; ec = bpy.data.collections.new('eyes'); [ec.objects.link(o) for o in P.obs if o.name.startswith(('bear_eye', 'bear_nose'))]
if not FACE: props.place(np.eye(4), CM.COOL)
ts = np.arange(-1, 50) / MO.FPS; C_ = CM.face_camera(ts) if FACE else CM.cameras(ts); cam = {}
def full(d): M = np.tile(np.eye(4), (len(ts), 1, 1)); M[:, :3, :3] = d['R']; M[:, :3, 3] = d['p']; return M
for c in CS:
    d = C_[c]; cd = bpy.data.cameras.new(f'k{c}'); o = obj(cd, f'k{c}'); M = full(d); P.key.__func__(type('q', (), dict(f0=I0, fr=np.arange(-1, 50)))(), o, M); cd.sensor_width = 36; cd.sensor_fit = 'HORIZONTAL'; cd.clip_start = .012; cd.clip_end = 30000; bake(cd, 'lens', d['lens'], I0 + np.arange(-1, 50)); cd.dof.use_dof = True; cd.dof.aperture_fstop = d['fst']; bake(cd, 'dof.focus_distance', d['foc'], I0 + np.arange(-1, 50)); cam[c] = (o, M, d)
Q_ = CM.Act(MO.face_idle) if FACE else CM.Act()
def seen(d): q = np.einsum('nji,nj->ni', d['R'], (Q_.at('hip', ts) + np.array([0, 0, .28])) - d['p']); z = np.maximum(-q[:, 2], .05); return np.stack([.5 + q[:, 0] / z * d['lens'] / 36, .5 - q[:, 1] / z * d['lens'] / 36 * W_ / H_], 1)[1:]                 # where the bear stands in the picture
np.savez(f'{OUT}/cams%s.npz' % ('0' if FACE else ''), I0=I0, **{f'box{c}': seen(d) for c, d in C_.items()}, **{f'{k}{c}': v for c, d in C_.items() for k, v in (('M', full(d)[1:]), ('L', d['lens'][1:]), ('ev', d['ev']))})
if os.environ.get('MATTE'):                                                                     # one more channel: how much of each pixel is the animal or the props, for lettering that stands behind them
    av = sc.view_layers[0].aovs.add(); av.name = 'matte'; av.type = 'VALUE'
    for m in {s.material for o in sc.objects if o.type in ('MESH', 'CURVES') and o.name.split('.')[0] not in ('sand', 'path') for s in o.material_slots if s.material}: q = m.node_tree.nodes.new('ShaderNodeOutputAOV'); q.aov_name = 'matte'; q.inputs['Value'].default_value = 1.
def lamp(n, size, col, coll): L = bpy.data.lights.new(n, 'AREA'); L.size = size; L.color = col; o = obj(L, n); o.visible_camera = False; o.light_linking.receiver_collection = coll; return o
KEY, SPARK = lamp('key', 2.2, (1., .97, .93), co), lamp('spark', .5, (1., .97, .92), ec); CARD, EYE_ = E('CARD', .30), E('EYE', .6)
def light(c, i):
    """A white board beside the lens and a small spark for the eyes, as a film crew would have on a beach. They touch only the bear."""
    o, M, d = cam[c]; Q = M[i + 1]; tg = np.array([0, B.o['pos'][i][1], B.o['pos'][i][2] + .3]); D = max(np.linalg.norm(Q[:3, 3] - tg), 1.6); u = (tg - Q[:3, 3]) / D; D0 = min(D, 4.2); p = tg - u * D0 + Q[:3, 0] * -2.4 * D0 / 4 + np.array([0, 0, 1.7]) * D0 / 4; p[2] = max(p[2], .7); KEY.location = p; KEY.rotation_euler = (Vector(tg) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); KEY.data.energy = 78 * d['card'] * CARD * (D0 / 5.4) ** 2 + 1e-4; KEY.hide_render = d['card'] == 0
    h = np.asarray(Q_.at('head', np.array([i / MO.FPS])))[0]; u = h - Q[:3, 3]; D = np.linalg.norm(u); u /= D; p = h - u * min(D, 2.2) + Q[:3, 0] * -.35 + np.array([0, 0, .5]); SPARK.location = p; SPARK.rotation_euler = (Vector(h) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); SPARK.data.energy = 9. * d['eye'] * EYE_ + 1e-4
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = W_, H_; r.use_persistent_data = True; k = sc.cycles; k.device = 'CPU'; k.samples = SPP; k.use_adaptive_sampling = False; k.use_denoising = True; k.denoiser = 'OPENIMAGEDENOISE'; k.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; k.max_bounces = 14; k.transmission_bounces = 12; k.glossy_bounces = 4; k.diffuse_bounces = 2; k.transparent_max_bounces = 10; k.sample_clamp_indirect = 6; k.caustics_reflective = k.caustics_refractive = False; sc.cycles_curves.shape = 'RIBBONS'; sc.cycles_curves.subdivisions = 2; r.use_motion_blur = True; r.motion_blur_shutter = .40; sc.view_layers[0].use_pass_mist = True; m = sc.world.mist_settings; m.start, m.depth, m.falloff = 0., 20000., 'LINEAR'; f = r.image_settings
if hasattr(f, 'media_type'): f.media_type = 'MULTI_LAYER_IMAGE'
f.file_format, f.color_depth, f.exr_codec = 'OPEN_EXR_MULTILAYER', '16', 'DWAA'; r.use_file_extension = False; print('@@ built %.0fs' % (time.time() - t00), flush=True); GL = bpy.data.materials['sand'].node_tree.nodes['glint']; t0 = time.time(); n = 0; tot = sum(len(q[1]) for q in todo)
for i, cs in todo:
    sc.frame_set(I0 + i); sc.cycles.seed = i * 7 + 1; P.frame(i)
    for c in cs:
        t1 = time.time(); GL.outputs[0].default_value = .72 if c == 11 else 1e5;                                                                              # the photographed glint on the wet sand lies wrong when seen from the side
        sc.camera = cam[c][0]; r.resolution_x, r.resolution_y = sized(c); light(c, i); p = name(c, i); os.makedirs(os.path.dirname(p), exist_ok=True); r.filepath = p + '.part'; bpy.ops.render.render(write_still=True); os.replace(p + '.part', p); n += 1; print('@@ c%02d f%02d %.1fs   %d/%d, %.0f min left' % (c, i, time.time() - t1, n, tot, (tot - n) * (time.time() - t0) / n / 60), flush=True)
