"""python venice.py OUT.exr VIEW SPP WxH    The bear in the film's own Venice Beach, low sun behind it. Linear light plus distance; grade.py finishes the picture."""
import time; from bearrig import *; import film as FM; from mathutils import Euler
A = sys.argv[1:]; OUT, VIEW, SPP = A[0], A[1], int(A[2]); W_, H_ = map(int, A[3].split('x')); t0 = time.time()
TM = float(os.environ.get('TM', 23.2)); I = int(TM * 30); F_ = FM.Film(SPP, W_, H_); sc = F_.sc; F_.set(I)
for o in list(bpy.data.objects):
    if o.name.startswith(('sk_', 'eye', 'fill')): o.hide_render = True; o.animation_data_clear() if o.animation_data else None; o.hide_render = True
G_ = .15; sun = F_.T['sun'][I]; az = math.atan2(sun[1], sun[0]); BX = np.array([-1.2, 63.5, G_])                              # on the boardwalk, sea and sun beyond
V = dict(hero=(float(os.environ.get('OFF', 7)), 2.75, .42, 1.17, 35, 4.5, -13), wide=(12, 5.4, .50, 1.18, 50, 2.8, -14), face=(float(os.environ.get('OFF', 7)), 1.9, 1.50, 1.98, 82, 8., -30), foot=(float(os.environ.get('OFF', 7)), 1.35, .20, .27, 62, 8., -38))
off, dist, hz, look, lens, fst, turn = V[VIEW]; a = az + math.pi + rad(off); cam_p = BX + np.array([math.cos(a) * dist, math.sin(a) * dist, hz]); RZ = lambda q: np.array([[math.cos(q), -math.sin(q), 0], [math.sin(q), math.cos(q), 0], [0, 0, 1]]); aim = {'face': (.055, .47, 0), 'foot': (.13, .13, 0)}.get(VIEW, (0, 0, 0)); BXY = BX + RZ(a - math.pi / 2 + rad(turn)) @ np.array(aim); cam_p = cam_p + (BXY - BX); tgt = BXY + np.array([0, 0, look])
root = obj(None, 'bear_root', loc=BX, rot=(0, 0, a - math.pi / 2 + rad(turn))); names = bear(); bpy.context.view_layer.update()
for o in names: m = o.matrix_world.copy(); o.parent = root; o.matrix_parent_inverse = Matrix(); o.matrix_world = root.matrix_world @ m
c = F_.cam; c.animation_data_clear(); cd = c.data; cd.animation_data_clear(); c.rotation_mode = 'XYZ'; R = (Vector(tgt) - Vector(cam_p)).to_track_quat('-Z', 'Y'); roll = Matrix.Rotation(rad(-3.5 if VIEW in ('hero', 'wide') else 0), 3, 'Z'); RM = R.to_matrix() @ roll; c.matrix_world = Matrix.Translation(cam_p) @ RM.to_4x4(); cd.lens = lens; cd.sensor_fit = 'HORIZONTAL'; cd.dof.focus_distance = dist - .10; cd.dof.aperture_fstop = fst
co = bpy.data.collections.new('pb'); [co.objects.link(o) for o in names]
def card(side, up, back, size, e, col): L = bpy.data.lights.new('card', 'AREA'); L.size = size; L.energy = e; L.color = col; p = Vector(cam_p) + RM @ Vector((side, up, back)); o = obj(L, 'card', loc=p); o.rotation_euler = (Vector(BX) + Vector((0, 0, 1.3)) - p).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.light_linking.receiver_collection = co; return o
E0 = float(os.environ.get('CARD', 1.)); kd = (dist / 5.4) ** 2; card(-2.6, 1.9, 0., 1.8, 60 * E0 * max(kd, .35), (1., .96, .92)); card(3., .6, -.5, 1.6, 10 * E0 * max(kd, .35), (.80, .84, 1.))
keep = float(os.environ.get('CLEAR', 11.))                                                # passers-by who would crowd the bear step out of the picture
for o in bpy.data.objects:
    if o.name.split('.')[0] in ('pp', 'walker') and (o.matrix_world.translation - Vector(BX)).length < keep: o.hide_render = True
EL = bpy.data.lights.new('eyelight', 'AREA'); EL.size = .8; EL.energy = 26. * max(kd, .2); EL.color = (1., .95, .88); q = Vector(cam_p) + RM @ Vector((-.42, .55, 0.)); eo = obj(EL, 'eyelight', loc=q); eo.rotation_euler = (Vector(BX) + Vector((0, 0, 2.)) - q).to_track_quat('-Z', 'Y').to_euler(); eo.visible_camera = False; ec = bpy.data.collections.new('eyes'); [ec.objects.link(o) for o in names if o.name.startswith(('bear_eye', 'bear_nose'))]; eo.light_linking.receiver_collection = ec          # a spark in the eyes
k = sc.cycles; k.use_fast_gi = False; k.max_bounces = 16; k.transmission_bounces = 14; k.glossy_bounces = 5; k.diffuse_bounces = 3; k.transparent_max_bounces = 10; k.sample_clamp_indirect = 8; k.use_adaptive_sampling = True; k.adaptive_threshold = .02; sc.render.use_motion_blur = False
sc.frame_set(I); vl = sc.view_layers[0]; vl.use_pass_mist = True; m = sc.world.mist_settings; m.start, m.depth, m.falloff = 0., 20000., 'LINEAR'; f = sc.render.image_settings
if hasattr(f, 'media_type'): f.media_type = 'MULTI_LAYER_IMAGE'
f.file_format, f.color_depth, f.exr_codec = 'OPEN_EXR_MULTILAYER', '16', 'DWAA'; sc.render.use_file_extension = False; sc.render.filepath = OUT; print('@@ built', round(time.time() - t0, 1), flush=True); t0 = time.time()
np.savez(OUT + '.npz', eye=cam_p, rot=np.array(RM), lens=lens, i=I); bpy.ops.render.render(write_still=True); print('@@ rendered', round(time.time() - t0, 1), flush=True)
