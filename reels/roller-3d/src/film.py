"""Puts the performance and the set together: keys every object, then renders single frames on request."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *; import choreo as C
FPS, NF = C.FPS, C.NF
def track(force=False):
    """The baked performance, cached; rebuilt when the choreography or the body changes."""
    p = BUILD + '/track.pkl'; src = [os.path.join(SRC, 'choreo.py'), GEO + 'body.npz']
    import pickle
    if not force and os.path.exists(p) and os.path.getmtime(p) > max(os.path.getmtime(q) for q in src): return pickle.load(open(p, 'rb'))
    T = C.bake(joints()); pickle.dump(T, open(p, 'wb')); np.savez(BUILD + '/track.npz', **{k: v for k, v in T.items() if k != 'bones'}, foot=np.stack([(T['bones']['foot' + k][:, 1, :3, :3] @ joints()['foot' + k] + T['bones']['foot' + k][:, 1, :3, 3]) for k in 'RL'], 1)); return T
def quats(R):
    q = np.array([Matrix(m).to_quaternion()[:] for m in R])
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    return q
def key(o, M):
    """M: frames x 4 x 4 world matrices."""
    o.rotation_mode = 'QUATERNION'; bake(o, 'location', M[:, :3, 3]); bake(o, 'rotation_quaternion', quats(M[:, :3, :3]))
def show(o, on): bake(o, 'hide_render', (~np.asarray(on, bool)).astype(float), const=True)
HANDS = {'R': [(0, 'relax'), (.62, 'open'), (2.35, 'relax'), (4.75, 'open'), (5.6, 'relax'), (6.9, 'open'), (8.1, 'relax'), (10.6, 'open'), (12.0, 'relax'), (15.9, 'open'), (16.22, 'grip'), (20.33, 'relax'), (21.35, 'hook'), (25.55, 'grip')],
         'L': [(0, 'relax'), (4.75, 'open'), (5.6, 'relax'), (6.9, 'open'), (8.1, 'relax'), (10.6, 'open'), (12.0, 'relax'), (14.5, 'open'), (15.3, 'relax'), (16.4, 'hook'), (16.93, 'open'), (17.15, 'relax'), (18.5, 'open'), (20.2, 'relax'), (21.35, 'hook'), (22.4, 'open'), (24.55, 'hook')]}
class Film:
    def __init__(s, spp=16, w=1280, h=720, world=True, look=None):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = sc = bpy.context.scene; s.T = T = track(); B_ = T['bones']; fr = np.arange(NF); tt = fr / FPS
        s.k = k = Skater(); k.bake({n: M[:, 1] for n, M in B_.items()})
        for sd, L in HANDS.items():
            on = np.array([[p for a, p in L if a <= t][-1] for t in tt])
            for p in ('relax', 'open', 'grip', 'hook'): show(k.parts[f'hand_{p}{sd}'], on == p)
        H = B_['head'][:, 1]
        for o in k.onhead: key(o, H)
        lid = np.zeros(NF)
        for i, c in enumerate(data()['eye']):
            g = np.empty((NF, 4, 4)); er = float(data()['eye_r'])
            for f in range(NF):
                t = tt[f]; p = H[f, :3, :3] @ c + H[f, :3, 3]; cam = H[f, :3, :3].T @ (T['cam'][f, 1] - p); can = H[f, :3, :3].T @ (T['can'][f, 1, :3, 3] - p); u = float(C.bump(t, .7, 1., 2.0, 2.4) + C.bump(t, 16.34, 16.44, 16.66, 16.74) + C.bump(t, 17.0, 17.15, 18.3, 18.7) + C.bump(t, 22.7, 22.9, 24.1, 24.4)); w_ = float(C.bump(t, 15.8, 16., 16.32, 16.42) + C.bump(t, 16.68, 16.78, 16.92, 17.02)); d = C.unit(cam) * u + C.unit(can) * w_ + np.array([0, 1., -.06 + .05 * np.sin(t * 1.7)]) * max(0, 1 - u - w_); d = C.unit(d); yw = np.clip(math.atan2(-d[0], d[1]), -.55, .55); pt = np.clip(math.asin(d[2]), -.38, .28); lid[f] += (.08 + max(0, -pt) * 1.0 - max(0, pt) * .25) / 2; M = np.eye(4); M[:3, :3] = H[f, :3, :3] @ C.Rz(yw) @ C.Rx(pt); M[:3, 3] = p; g[f] = M
            key(k.eyes[i], g); k.eyes[i].scale = (er,) * 3
        for b_ in (.35, 3.1, 5.75, 9.0, 11.1, 13.3, 15.5, 16.34, 17.0, 18.65, 20.5, 22.6, 24.35, 26.): lid = np.maximum(lid, C.bump(tt, b_ - .07, b_, b_ + .03, b_ + .15))                              # blinks, most of them as the eyes jump
        lid = .10 + .90 * lid; s.lid = lid; bake(k.lid, 'key_blocks["lid"].value', lid)
        cd = s.cd = bpy.data.cameras.new('cam'); cam = s.cam = obj(cd, 'cam'); sc.camera = cam; M = np.tile(np.eye(4), (NF, 1, 1)); M[:, :3, :3] = T['crot'][:, 1]; M[:, :3, 3] = T['cam'][:, 1]; key(cam, M); cd.sensor_width = 36; cd.clip_start = .03; cd.clip_end = 30000; bake(cd, 'lens', T['lens']); cd.dof.use_dof = True; cd.dof.aperture_fstop = 5.6; bake(cd.dof, 'focus_distance', T['foc']) if False else bake(cd, 'dof.focus_distance', T['foc'])
        if world: import world as W; s.W = W.World(s)
        else: s.stage()
        r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = os.environ.get('PRE', 'ACCURATE'); c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 4; c.transparent_max_bounces = 6; c.use_fast_gi = True; c.fast_gi_method = 'REPLACE'; c.ao_bounces_render = 1; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 5; c.blur_glossy = .6; c.use_light_tree = False
        sc.cycles_curves.shape = 'RIBBONS'; sc.cycles_curves.subdivisions = 2; r.use_motion_blur = True; r.motion_blur_shutter = .30; r.motion_blur_position = 'CENTER'; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.use_persistent_data = True; r.fps = FPS; sc.frame_start, sc.frame_end = 0, NF - 1; r.threads_mode = 'FIXED'; r.threads = os.cpu_count(); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    def stage(s):
        obj(mesh('g', [(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], np.array([[0, 1, 2, 3]]), mats=grid())); w = bpy.data.worlds.new('w'); s.sc.world = w; w.use_nodes = True; t = NT(w.node_tree); sk = t.n('ShaderNodeTexSky', sky_type='SINGLE_SCATTERING', sun_disc=False); sk.sun_elevation = rad(30); t.n('ShaderNodeOutputWorld', {0: t.n('ShaderNodeBackground', {0: sk, 1: .14})}); L = bpy.data.lights.new('s', 'SUN'); L.energy = 3.2; L.angle = .02; obj(L, 'sun', rot=(rad(50), 0, rad(150)))
        s.set_extra = lambda i: None
    def set(s, i):
        s.sc.frame_set(i); s.k.set_hair({n: s.T['bones'][n][i, 1] for n in s.k.HN}); s.k.set_lids(float(s.lid[i])); s.sc.cycles.seed = i * 7 + 1
        if hasattr(s, 'W'): s.W.set(i)
        if hasattr(s, 'W') is False: s.sc.view_settings.exposure = 0
    def still(s, i, path, spp=None):
        s.set(i); s.sc.view_settings.exposure = float(s.T['ev'][i]) if hasattr(s, 'W') else 0.; f = s.sc.render.image_settings; f.file_format = 'JPEG'; f.quality = 92; s.sc.render.filepath = path; s.sc.cycles.samples = spp or s.sc.cycles.samples; bpy.ops.render.render(write_still=True)
def grid():
    m, t = material('grid')
    if t: x, y, z = t.sep(t.pos())[:]; a = t.m('LESS_THAN', t.m('FRACT', x), .03); b = t.m('LESS_THAN', t.m('FRACT', y), .03); t.out(t.pbr(t.mix(t.m('MAXIMUM', a, b), (.30, .29, .28, 1), (.08, .08, .08, 1)), .7))
    return m
if __name__ == '__main__':
    A = sys.argv[1:]; out = A[0]; ts = [float(v) for v in A[1].split(',')]; w, h = map(int, A[2].split('x')); spp = int(A[3]); os.makedirs(out, exist_ok=True); t0 = time.time(); F = Film(spp, w, h, world='stage' not in A); print('@@ built %.1fs' % (time.time() - t0), flush=True)
    for t in ts: t0 = time.time(); F.still(int(round(t * FPS)), f'{out}/s_{t:05.2f}.jpg'); print('@@ %.2f  %.1fs' % (t, time.time() - t0), flush=True)
