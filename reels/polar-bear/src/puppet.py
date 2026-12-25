"""The moving bear as Blender objects. Skin, coat and claws are refreshed every frame; everything rigid is keyed, and the soft parts hang on a keyed root, so motion blur follows the true path."""
from bearrig import *; import bearrig as BR, motion as MO
class Puppet:
    def __init__(s, B, place=np.eye(4), f0=0):
        """place: 4x4 from the track (y forward) to the world. f0: the scene's frame at the start of the performance."""
        s.B, s.place, s.f0 = B, np.asarray(place, float), f0; s.obs = BR.bear(B.b); s.body, s.head, s.nose, s.e0, s.e1, s.claws, s.fur = s.obs[:7]; s.skates = s.obs[7:]; s.fr = np.arange(-1, len(B.S_) + 1); t = s.fr / MO.FPS; S, R, o = B.bones(t); s.root = obj(None, 'bear_root'); M = np.tile(np.eye(4), (len(t), 1, 1)); M[:, :3, 3] = R; bpy.context.view_layer.update()
        for q in (s.body, s.head, s.claws, s.fur): q.parent = s.root
        s.key(s.root, s.place @ M); on = lambda n: np.einsum('ij,njk,nkl->nil', s.place, M, S[:, MO.BI[n]]); H = on('head'); [s.key(q, H @ np.array(q.matrix_world)) for q in (s.nose, s.e0, s.e1)]; ft = {k: on('foot' + k) for k in 'RL'}; rx = np.stack([np.array(Matrix.Rotation(-a, 4, 'X')) for a in o['spin']])
        for q in s.skates:
            n = q.name.split('.')[0][4:]; wheel = n.startswith(('tyre', 'hub', 'bearing', 'seal', 'bolt')); sd = n.rstrip('-0123456789')[-1]; F_ = ft[sd] @ np.array(q.matrix_world); s.key(q, F_ @ rx if wheel else F_)
        n = len(s.claws.data.vertices); a = np.empty(n * 3, np.float32); s.claws.data.vertices.foreach_get('co', a); s.c0 = a.reshape(-1, 3); ci = np.where(s.c0[:, 0] > 0, MO.BI['pawR'], MO.BI['pawL']).astype(np.int32); s.ci = np.stack([ci] * 4, 1); s.cw = np.tile(np.float32([1, 0, 0, 0]), (n, 1))
    def key(s, o, M):
        c = np.linalg.norm(M[0, :3, :3], axis=0) * ((-1 if np.linalg.det(M[0, :3, :3]) < 0 else 1), 1, 1); o.scale = c.tolist(); q = np.array([Matrix((m[:3, :3] / c).tolist()).to_quaternion()[:] for m in M])
        for i in range(1, len(q)):
            if q[i] @ q[i - 1] < 0: q[i] = -q[i]
        o.rotation_mode = 'QUATERNION'; bake(o, 'location', M[:, :3, 3], s.f0 + s.fr); bake(o, 'rotation_quaternion', q, s.f0 + s.fr)
    def frame(s, i):
        d = s.B.frame(i); d['claws'] = MO.move(MO.blend(MO.dq(s.B.S_[i]), s.ci, s.cw), s.c0)
        for o, k in ((s.body, 'body'), (s.head, 'head'), (s.claws, 'claws')): o.data.vertices.foreach_set('co', d[k].astype(np.float32).ravel()); o.data.update()
        h = s.fur.data; h.attributes['position'].data.foreach_set('vector', d['fur'].ravel()); h.update_tag(); return d
