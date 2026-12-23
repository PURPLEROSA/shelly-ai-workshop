"""Thin Blender layer: numpy -> mesh, shader-node helper, instancer, baked animation curves.
The NT node helper and the scatter() instancer are adapted from squirrel-view-opus-5-6 (c) Zambrini, MIT License - see ../NOTICE."""
import bpy, numpy as np, math, os
from mathutils import Matrix, Vector, Quaternion
SRC = os.path.dirname(os.path.abspath(__file__))
BUILD = os.environ.get('BUILD', os.path.join(os.path.dirname(SRC), 'build'))
TEX, GEO = BUILD + '/tex/', BUILD + '/geo/'
rad = math.radians

def mesh(name, v, f, uv=None, attrs=None, mats=None, mi=None, smooth=True, normals=None):
    """v n x 3, f m x k (or a list of such arrays with different k); uv per vertex or per loop; attrs per vertex."""
    F = [np.asarray(a, np.int32) for a in (f if isinstance(f, (list, tuple)) else [f]) if len(a)]
    v = np.asarray(v, np.float32); me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
    loops = np.concatenate([a.ravel() for a in F]); sizes = np.concatenate([np.full(len(a), a.shape[1], np.int32) for a in F]); start = np.concatenate([[0], np.cumsum(sizes)[:-1]]).astype(np.int32)
    me.loops.add(len(loops)); me.loops.foreach_set('vertex_index', loops); me.polygons.add(len(sizes)); me.polygons.foreach_set('loop_start', start)
    if uv is not None:
        uv = np.asarray(uv, np.float32); q = uv if len(uv) == len(loops) and len(uv) != len(v) else uv[loops]; me.uv_layers.new(name='UVMap').uv.foreach_set('vector', q.ravel())
    for k, a in (attrs or {}).items():
        a = np.asarray(a, np.float32); at = me.attributes.new(k, 'FLOAT' if a.ndim == 1 else 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('value' if a.ndim == 1 else 'vector', a.ravel())
    me.polygons.foreach_set('use_smooth', np.full(len(sizes), smooth, bool) if np.isscalar(smooth) else np.asarray(smooth, bool))
    for m in (mats if isinstance(mats, (list, tuple)) else [mats] if mats else []): me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    me.update(); me.validate()
    if normals is not None: me.normals_split_custom_set_from_vertices(np.asarray(normals, np.float32))
    return me

def obj(me, name=None, loc=None, rot=None, scl=None, parent=None, coll=None):
    o = bpy.data.objects.new(name or (me.name if me else 'empty'), me); (coll or bpy.context.scene.collection).objects.link(o)
    if loc is not None: o.location = loc
    if rot is not None: o.rotation_euler = rot
    if scl is not None: o.scale = scl if hasattr(scl, '__len__') else (scl,) * 3
    if parent is not None: o.parent = parent
    return o

class NT:
    def __init__(s, nt, clear=True):
        s.nt = nt
        if clear: nt.nodes.clear()
    def n(s, t, i=None, **p):
        d = s.nt.nodes.new(t)
        for k, v in p.items(): setattr(d, k, v)
        for k, v in (i or {}).items(): s.put(d.inputs[k], v)
        return d
    def put(s, sock, v):
        if isinstance(v, bpy.types.Node): v = v.outputs[0]
        if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, sock)
        elif sock.type == 'RGBA': sock.default_value = (v, v, v, 1) if not hasattr(v, '__len__') else (*v, 1) if len(v) == 3 else v
        else: sock.default_value = v
    def m(s, op, a, b=0., c=0., clamp=False): return s.n('ShaderNodeMath', {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]
    def mul(s, a, b): return s.m('MULTIPLY', a, b)
    def add(s, a, b): return s.m('ADD', a, b)
    def mix(s, f, a, b, t='MIX'):
        d = s.nt.nodes.new('ShaderNodeMix'); d.data_type = 'RGBA'; d.blend_type = t; s.put(d.inputs[0], f); s.put(d.inputs[6], a); s.put(d.inputs[7], b); return d.outputs[2]
    def ramp(s, v, stops, interp='LINEAR'):
        d = s.n('ShaderNodeValToRGB', {0: v}); e = d.color_ramp; e.interpolation = interp
        while len(e.elements) < len(stops): e.elements.new(.5)
        for q, (p, c) in zip(e.elements, stops): q.position = p; q.color = (*c, 1) if len(c) == 3 else c
        return d.outputs[0]
    def rng(s, v, a, b, c=0., d=1., smooth=False): return s.n('ShaderNodeMapRange', {0: v, 1: a, 2: b, 3: c, 4: d}, interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR').outputs[0]
    def attr(s, k, out='Fac'): return s.n('ShaderNodeAttribute', attribute_name=k).outputs[out]
    def img(s, f, uv, cs='sRGB', interp='Linear', ext='REPEAT', alpha=False):
        im = bpy.data.images.get(f) or bpy.data.images.load(TEX + f); im.colorspace_settings.name = cs; d = s.n('ShaderNodeTexImage', {0: uv}, image=im, interpolation=interp, extension=ext); return (d.outputs[0], d.outputs[1]) if alpha else d.outputs[0]
    def noise(s, uv, scale, detail=3., rough=.55, dist=0., dim='3D'): return s.n('ShaderNodeTexNoise', {'Vector': uv, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}, noise_dimensions=dim).outputs[0]
    def voro(s, uv, scale, feature='F1', out='Distance', rnd=1., dim='3D'): return s.n('ShaderNodeTexVoronoi', {'Vector': uv, 'Scale': scale, 'Randomness': rnd}, feature=feature, voronoi_dimensions=dim).outputs[out]
    def scl(s, uv, k): return s.n('ShaderNodeVectorMath', {0: uv, 1: k}, operation='MULTIPLY').outputs[0]
    def vadd(s, uv, k): return s.n('ShaderNodeVectorMath', {0: uv, 1: k}, operation='ADD').outputs[0]
    def sep(s, v): return s.n('ShaderNodeSeparateXYZ', {0: v}).outputs
    def hsv(s, c, h=.5, sa=1., v=1.): return s.n('ShaderNodeHueSaturation', {'Hue': h, 'Saturation': sa, 'Value': v, 'Color': c}).outputs[0]
    def bump(s, h, dist, strength=1., normal=None):
        i = {'Height': h, 'Distance': dist, 'Strength': strength}
        if normal: i['Normal'] = normal
        return s.n('ShaderNodeBump', i).outputs[0]
    def pos(s): return s.n('ShaderNodeNewGeometry').outputs['Position']
    def ob(s): return s.n('ShaderNodeTexCoord').outputs['Object']
    def rand(s): return s.n('ShaderNodeObjectInfo').outputs['Random']
    def uv(s): return s.n('ShaderNodeUVMap').outputs[0]
    def pbr(s, col, rough=.5, metal=0., **k):
        i = {'Base Color': col, 'Roughness': rough, 'Metallic': metal}; i.update(k); return s.n('ShaderNodeBsdfPrincipled', i)
    def out(s, sh): return s.n('ShaderNodeOutputMaterial', {0: sh})

def material(name):
    m = bpy.data.materials.get(name)
    if m: return m, None
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    return m, NT(m.node_tree)

_gn = None
def _inst_tree():
    global _gn
    if _gn: return _gn
    g = bpy.data.node_groups.new('scatter', 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Set', in_out='INPUT', socket_type='NodeSocketCollection'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    t = NT(g, False); gi = t.n('NodeGroupInput'); go = t.n('NodeGroupOutput')
    ci = t.n('GeometryNodeCollectionInfo', {'Collection': gi.outputs[1]}); ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    na = lambda k, ty: t.n('GeometryNodeInputNamedAttribute', {'Name': k}, data_type=ty).outputs[0]
    e = t.n('FunctionNodeEulerToRotation', {0: na('rot', 'FLOAT_VECTOR')}); ip = t.n('GeometryNodeInstanceOnPoints', {'Points': gi.outputs[0], 'Instance': ci.outputs[0], 'Pick Instance': True, 'Instance Index': na('idx', 'INT'), 'Rotation': e.outputs[0], 'Scale': na('scl', 'FLOAT_VECTOR')})
    t.put(go.inputs[0], ip.outputs[0]); _gn = g; return g

def scatter(name, meshes, pos, eul=None, scl=None, idx=None):
    co = bpy.data.collections.new(name + '_set')
    for i, me in enumerate(meshes): co.objects.link(bpy.data.objects.new(f'{name}_{i:03d}', me))
    pos = np.asarray(pos, np.float32); n = len(pos); eul = np.zeros((n, 3)) if eul is None else eul; scl = np.ones(n) if scl is None else np.asarray(scl, np.float32); scl = np.repeat(np.asarray(scl)[:, None], 3, 1) if np.ndim(scl) == 1 else scl; idx = np.zeros(n, int) if idx is None else idx
    me = bpy.data.meshes.new(name + '_pts'); me.vertices.add(n); me.vertices.foreach_set('co', pos.ravel())
    for k, a in (('rot', eul), ('scl', scl)): at = me.attributes.new(k, 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', np.asarray(a, np.float32).ravel())
    at = me.attributes.new('idx', 'INT', 'POINT'); at.data.foreach_set('value', np.asarray(idx, np.int32)); me.update(); o = obj(me, name)
    m = o.modifiers.new('s', 'NODES'); m.node_group = _inst_tree(); sid = [s for s in m.node_group.interface.items_tree if s.name == 'Set'][0].identifier
    if hasattr(m, 'properties'): getattr(m.properties.inputs, sid).value = co          # Blender 5.2 and later
    else: m[sid] = co
    return o

# ------------------------------------------------------------------ baked animation: one key per frame, linear in between
def _bag(idb):
    from bpy_extras import anim_utils
    ad = idb.animation_data or idb.animation_data_create()
    if ad.action is None:
        a = bpy.data.actions.new(idb.name + '_act'); s = a.slots.new(id_type=idb.id_type, name=idb.name); ad.action = a; ad.action_slot = s
    return anim_utils.action_ensure_channelbag_for_slot(ad.action, ad.action_slot)
def bake(idb, path, vals, frames=None, const=False):
    """vals: frames x channels (or frames). Keys that never change are written once."""
    vals = np.asarray(vals, np.float64); vals = vals[:, None] if vals.ndim == 1 else vals; n = len(vals); fr = np.arange(n) if frames is None else np.asarray(frames); bag = _bag(idb); scalar = vals.shape[1] == 1
    for c in range(vals.shape[1]):
        y = vals[:, c]; fc = bag.fcurves.new(path, index=0 if scalar else c); k = np.arange(n)
        if np.ptp(y) < 1e-9: k = k[:1]
        else:                                                    # drop keys inside constant runs
            keep = np.ones(n, bool); keep[1:-1] = ~((np.abs(y[1:-1] - y[:-2]) < 1e-9) & (np.abs(y[1:-1] - y[2:]) < 1e-9)); k = k[keep]
        fc.keyframe_points.add(len(k)); co = np.stack([fr[k], y[k]], 1).astype(np.float32); fc.keyframe_points.foreach_set('co', co.ravel()); fc.keyframe_points.foreach_set('interpolation', np.full(len(k), 0 if const else 1, np.int32)); fc.update()

def bevel_box(sx, sy, sz, r=.01, seg=2):
    """Box centred on the origin with rounded edges, as numpy arrays."""
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.); bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if r > 0: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(r, .49 * min(sx, sy, sz)), segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    return _bm(bm)
def _bm(bm):
    bm.verts.ensure_lookup_table(); v = np.array([q.co[:] for q in bm.verts]); fs = {}
    for f in bm.faces: fs.setdefault(len(f.verts), []).append([q.index for q in f.verts])
    bm.free(); return v, [np.array(a, np.int32) for a in fs.values()]
def lathe(prof, n=32, cap=True):
    """prof: k x 2 (radius, z)."""
    prof = np.asarray(prof, float); a = np.arange(n) * 2 * np.pi / n; k = len(prof); v = np.stack([prof[:, 0, None] * np.cos(a), prof[:, 0, None] * np.sin(a), np.repeat(prof[:, 1, None], n, 1)], -1).reshape(-1, 3)
    i = np.arange(k - 1)[:, None] * n; j = np.arange(n); q = np.stack([i + j, i + (j + 1) % n, i + n + (j + 1) % n, i + n + j], -1).reshape(-1, 4); fs = [q]
    if cap: fs.append(np.array([np.arange(n)[::-1], (k - 1) * n + np.arange(n)]))
    return v, fs

class Soup:
    """Collects quads / n-gons with material names and makes one object of them."""
    def __init__(s): s.v, s.f, s.m, s.sm, s.uv, s.n = [], [], [], [], [], 0
    def add(s, v, f, mat, smooth=False, uv=None):
        v = np.asarray(v, float); s.v.append(v)
        for a in (f if isinstance(f, (list, tuple)) else [f]):
            a = np.asarray(a, np.int32); s.f.append(a + s.n); s.m.append((mat, len(a))); s.sm.append(np.full(len(a), smooth)); s.uv.append(None if uv is None else np.asarray(uv, float)[a].reshape(-1, 2))
        s.n += len(v)
    def quad(s, a, b, c, d, mat, uv=None): s.add([a, b, c, d], np.array([[0, 1, 2, 3]]), mat, uv=uv)
    def box(s, x0, x1, y0, y1, z0, z1, mat, bevel=0., M=None):
        v, f = bevel_box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), bevel) if bevel else (np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]) * (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), [np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])])
        v = v + ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        if M is not None: v = v @ np.asarray(M)[:3, :3].T + np.asarray(M)[:3, 3]
        s.add(v, f, mat)
    def tube(s, p0, p1, r, mat, n=10, r1=None):
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); z = p1 - p0; L = np.linalg.norm(z); z /= L; x = np.cross(z, (0, 0, 1) if abs(z[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(z, x)
        v, f = lathe([(r, 0), (r if r1 is None else r1, L)], n); s.add(v @ np.stack([x, y, z]) + p0, [f[0]], mat, True); s.add(v @ np.stack([x, y, z]) + p0, [f[1]], mat)
    def build(s, name, get, **k):
        names = []; [names.append(m) for m, _ in s.m if m not in names]; order = np.argsort([a.shape[1] for a in s.f], kind='stable')
        F = []; mi = []; sm = []; uv = []; has = any(u is not None for u in s.uv)
        for i in order: F.append(s.f[i]); mi.append(np.full(len(s.f[i]), names.index(s.m[i][0]))); sm.append(s.sm[i]); uv.append(s.uv[i] if s.uv[i] is not None else np.zeros((s.f[i].size, 2)))
        me = mesh(name, np.concatenate(s.v), F, mats=[get(n) for n in names], mi=np.concatenate(mi), smooth=np.concatenate(sm), uv=np.concatenate(uv) if has else None); return obj(me, name, **k)
