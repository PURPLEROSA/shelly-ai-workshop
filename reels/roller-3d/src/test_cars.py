import sys, time; from cars import *
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; t0 = time.time()
M = [build('cruiser', 'black'), build('sedan80', 'purple'), build('pickup', 'red')] + everyday()[1:2] + [build('bus', 'white'), build('taco', 'white')]; print('@@ built', round(time.time() - t0, 1), [len(m.polygons) for m in M])
for i, me in enumerate(M): obj(me, f'v{i}', loc=((i % 3) * 3.4 - 3.4, -(i // 3) * 8., 0), rot=(0, 0, rad(200 if i in (0,) else -28)))
obj(mesh('g', [(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], np.array([[0, 1, 2, 3]]), mats=P('gr', (.08, .08, .085), .6)))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = NT(w.node_tree); sk = t.n('ShaderNodeTexSky', sky_type='SINGLE_SCATTERING', sun_disc=False); sk.sun_elevation = rad(14); sk.sun_rotation = rad(60); t.n('ShaderNodeOutputWorld', {0: t.n('ShaderNodeBackground', {0: sk, 1: .15})}); L = bpy.data.lights.new('s', 'SUN'); L.energy = 4; L.color = (1, .78, .55); obj(L, 'sun', rot=(rad(76), 0, rad(-60 + 180)))
cd = bpy.data.cameras.new('c'); cam = obj(cd, 'cam'); sc.camera = cam; p, q = (.6, 9.0, 3.0), (0, -3., .6); cam.location = p; cam.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = 30
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; r.resolution_x, r.resolution_y = 1100, 620; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; r.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
