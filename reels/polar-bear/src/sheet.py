"""python sheet.py OUT.jpg front|side|q frames [WxH] [keep]    The jump in a plain studio, tiled, to judge the acting."""
import time; from puppet import *; import cv2
A = sys.argv[1:]; OUT, V_ = A[0], A[1]; ids = [int(v) for v in A[2].split(',')]; W_, H_ = map(int, (A[3] if len(A) > 3 else '270x330').split('x')); keep = float(A[4]) if len(A) > 4 else .10
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; B = MO.Bear(keep=keep); P = Puppet(B)
obj(mesh('g', [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], np.array([[0, 1, 2, 3]]), mats=simple('floor', (.20, .19, .19), .5)))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = NT(w.node_tree); t.n('ShaderNodeOutputWorld', {0: t.n('ShaderNodeBackground', {0: (.30, .33, .42, 1), 1: 1.})}); L = bpy.data.lights.new('s', 'SUN'); L.energy = 2.6; L.angle = .05; obj(L, 's', rot=(rad(48), 0, rad(130)))
cd = bpy.data.cameras.new('c'); cam = obj(cd, 'cam'); sc.camera = cam; cd.lens = 60; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 6; c.transmission_bounces = 5; sc.cycles_curves.shape = 'RIBBONS'; r.resolution_x, r.resolution_y = W_, H_; r.use_persistent_data = True; sc.view_settings.view_transform = 'AgX'; r.image_settings.file_format = 'PNG'; ims = []; t0 = time.time()
D = dict(front=(.0, 7., .1), side=(7., 0., .1), q=(4.4, 5.4, .1), back=(-3., -6.4, .5), top=(.01, .0, 7.))
for i in ids:
    sc.frame_set(i); P.frame(i); y = float(B.o['pos'][i][1]); z = 1.35 + .55 * max(0, float(B.o['pos'][i][2]) - 1.2); a = Vector((0, y, z)); cam.location = a + Vector(D[V_]); cam.rotation_euler = (a - cam.location).to_track_quat('-Z', 'Y').to_euler(); r.filepath = OUT + '.png'; bpy.ops.render.render(write_still=True); q = cv2.imread(OUT + '.png'); cv2.putText(q, f'{i}  {i / MO.FPS:.2f}s', (6, 18), 0, .5, (0, 0, 255), 1); ims.append(q)
n = 6 if len(ids) > 5 else len(ids); ims += [np.zeros_like(ims[0])] * (-len(ims) % n); cv2.imwrite(OUT, np.vstack([np.hstack(ims[k:k + n]) for k in range(0, len(ims), n)])); os.remove(OUT + '.png'); print('@@ %.1fs each' % ((time.time() - t0) / len(ids)))
