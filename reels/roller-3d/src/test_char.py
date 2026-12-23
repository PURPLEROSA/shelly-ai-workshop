import sys, time; from rig import *
A = sys.argv[1:]; OUT = A[0]; views = A[1].split(','); W_, H_, SPP = 480, 640, int(A[2]) if len(A) > 2 else 24
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; t0 = time.time(); k = Skater(); print('built', round(time.time() - t0, 1))
for i, c in enumerate(data()['eye']): k.eyes[i].location = c; k.eyes[i].scale = (float(data()['eye_r']),) * 3; k.eyes[i].rotation_euler = (rad(1), 0, rad(-9 if i == 0 else 3))
for n, o in k.parts.items():
    if n.startswith('hand_') and not n.startswith('hand_relax'): o.hide_render = True
g = obj(mesh('g', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], np.array([[0, 1, 2, 3]]), mats=plain('gr', (.35, .34, .33), .7)))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = NT(w.node_tree); sk = t.n('ShaderNodeTexSky', sky_type='SINGLE_SCATTERING', sun_disc=False); sk.sun_elevation = rad(24); sk.sun_rotation = rad(140); t.n('ShaderNodeOutputWorld', {0: t.n('ShaderNodeBackground', {0: sk, 1: .14})})
L = bpy.data.lights.new('s', 'SUN'); L.energy = 3.2; L.angle = .02; L.color = (1, .92, .82); obj(L, 'sun', rot=(rad(52), 0, rad(150)))
cd = bpy.data.cameras.new('c'); cam = obj(cd, 'cam'); sc.camera = cam
r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = SPP; c.use_adaptive_sampling = False; c.use_denoising = True; c.max_bounces = 6; c.transmission_bounces = 6; sc.cycles_curves.shape = 'RIBBONS'; sc.cycles_curves.subdivisions = 2; r.resolution_x, r.resolution_y = W_, H_; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; r.use_persistent_data = True
V = dict(front=((0, 4.2, 1.15), (0, 0, .93), 50), back=((-.9, -4.0, 1.2), (0, 0, .93), 50), side=((3.6, 1.9, 1.1), (0, 0, .93), 50), face=((.16, 1.06, 1.70), (0, .02, 1.665), 75), face34=((-.72, .86, 1.72), (0, .02, 1.66), 75), wide=((.05, .70, 1.76), (0, .02, 1.60), 15), bust=((.5, 1.5, 1.45), (0, 0, 1.38), 60), skate=((.75, .75, .42), (.05, .02, .25), 50))
for n in views:
    p, q, l = V[n]; cam.location = p; cam.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = l; r.filepath = f'{OUT}/c_{n}.png'; t0 = time.time(); bpy.ops.render.render(write_still=True); print('@@', n, round(time.time() - t0, 1), flush=True)
