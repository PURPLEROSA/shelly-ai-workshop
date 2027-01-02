"""The balloon captions in motion: the letters of balloon.py blow up one after the other, press against each other, float, and jump when the panda lands.
python captions.py SPRITES captions.json OUTDIR name frames      writes pictures with transparency, to look at; film.py calls Captions.at directly."""
import os, sys, json, math, zlib, numpy as np, cv2; from letters import layout, width; F = np.float32; W, H, TALL = 1080, 1920, 1.13
def key(t, k): return k + '_' + ''.join(c if c.isascii() and c.isalnum() else '-%x-' % ord(c) for c in t)
def lines(q):
    """Letters, scale and place of every line; units of a tenth of the width, y up from the middle."""
    o = []; n = len(q['lines'])
    for j, (text, y, h) in enumerate(q['lines']):
        lay, w = layout(text, q.get('gap', -.030), seed=j + 3); k = h * H / 1000 / W * 10 / TALL if h else q.get('fit', 9.72) / (w + .32); x0 = -w / 2 * k + (q['at'][j] / 100 - 5 if 'at' in q else 0); yc = (H / 2 - y * H / 1000) / W * 10 - k * TALL / 2; o.append(dict(text=text, lay=lay, w=w, k=k, x=x0 + w / 2 * k, y=yc, letters=[(c, 'p' if j == n - 1 and c in q.get('pink', '') else 'y', x0 + (x + width(c) / 2) * k, g) for c, x, b, g in lay]))
    return o
def whole(x, notch=()):
    """A cushion has no holes: where its rolls do not quite meet inside the outline, the sky would show through like a fault. notch: columns where a slit that opens to the outside is closed too."""
    n, l, st, _ = cv2.connectedComponentsWithStats((x[..., 3] < 128).astype(np.uint8), connectivity=4); h, w = l.shape; d = np.zeros((h, w), np.uint8)
    for i in range(1, n): d[l == i] = 255 * (st[i][0] > 0 and st[i][1] > 0 and st[i][0] + st[i][2] < w and st[i][1] + st[i][3] < h)
    x = x.copy()
    if len(notch):
        a = cv2.copyMakeBorder((x[..., 3] > 127).astype(np.uint8), 160, 160, 160, 160, cv2.BORDER_CONSTANT); z = (cv2.morphologyEx(a, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (241, 241))) - a)[160:-160, 160:-160]; _, c = cv2.connectedComponents(z); z = np.isin(c, np.unique(c[:, list(notch)])[1:]).astype(np.uint8)
        g = cv2.GaussianBlur(cv2.dilate(z, np.ones((5, 5), np.uint8)) * F(1), (0, 0), 1.6)[..., None]; e = np.clip(cv2.distanceTransform(cv2.copyMakeBorder((x[..., 3] > 127).astype(np.uint8) | z, 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.DIST_L2, 5)[1:-1, 1:-1] / 26, 0, 1)[..., None]; tone = np.median(x[h // 3:h // 2, w // 4:w // 3, :3].reshape(-1, 3), 0) * (.35 + .6 * np.sin(np.pi * np.minimum(e * .62, 1)))
        x[..., :3] = x[..., :3] * (1 - g) + tone * g; x[..., 3] = np.maximum(x[..., 3], np.clip(g[..., 0] * 1.6, 0, 1) * 255 * (e[..., 0] > 0))
    if d.any(): d = cv2.dilate(d, np.ones((7, 7), np.uint8)); x[..., :3] = cv2.inpaint(x[..., :3], d, 5, cv2.INPAINT_TELEA); x[..., 3] = np.maximum(x[..., 3], d)
    return x
class Captions:
    def __init__(s, spr, spec): s.dir, s.D, s.im, s.L = spr, json.load(open(spec)), {}, {}; s.notch = {key(l[0], 'c'): q['notch'] for q in s.D.values() if 'notch' in q for l in q['lines'][-1:]}
    def sprite(s, k, scale):
        """Premultiplied picture, halved until it is less than twice too large."""
        m = 0
        while scale < .5: scale *= 2; m += 1
        if (k, m) not in s.im:
            if m == 0: x = cv2.imread(f'{s.dir}/{k}.png', -1); x = (whole(x, s.notch.get(k, ())) if k.startswith('c_') else x).astype(F) / 255; x[..., :3] *= x[..., 3:]; s.im[k, 0] = x
            else: y = s.sprite(k, 2. ** -(m - 1) * .99 if m > 1 else 1.)[0]; s.im[k, m] = cv2.resize(y, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        return s.im[k, m], scale
    def put(s, I, k, ppu, x, y, sx, sy, rot, size, shade=0.):
        """Lays one balloon on the caption; it darkens what it presses on."""
        h, w = I.shape[:2]; u = w / 10.; S, z = s.sprite(k, max(sx, sy) * u / ppu); r = S.shape[0] / s.im[k, 0].shape[0]; ax, ay = sx * u / ppu / r, sy * u / ppu / r; c, d = math.cos(rot), math.sin(rot); cx, cy = S.shape[1] / 2, S.shape[0] / 2; X, Y = w / 2 + x * u, h / 2 - y * u; A = np.array([[c * ax, d * ay], [-d * ax, c * ay]]); R = math.hypot(cx * ax, cy * ay) + 6 + size * u; x0, x1, y0, y1 = max(int(X - R), 0), min(int(X + R) + 1, w), max(int(Y - R), 0), min(int(Y + R) + 1, h)
        if x1 <= x0 or y1 <= y0: return
        M = F([[A[0, 0], A[0, 1], X - x0 - A[0] @ (cx - .5, cy - .5) - .5], [A[1, 0], A[1, 1], Y - y0 - A[1] @ (cx - .5, cy - .5) - .5]]); T = cv2.warpAffine(S, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR); J = I[y0:y1, x0:x1]
        if shade: a = cv2.GaussianBlur(T[..., 3], (0, 0), max(size * u * .5, .6)); a = np.roll(a, int(size * u * .35), 0); J[..., :3] *= 1 - shade * a[..., None]
        J *= 1 - T[..., 3:]; J += T
    def at(s, n, f, w=W, h=H, parts='lp'):
        """The caption n at frame f, premultiplied, colours 0 to 1. parts: l the lettering, p the pill."""
        q = s.D[n]; L = s.L[n] = s.L.get(n) or lines(q); I = np.zeros((h, w, 4), F); T = f / 24; t0, step = q.get('start', 0), q.get('step', .62); i = 0; hit = sum(math.exp(-(T - a / 24) * 8) * math.sin((T - a / 24) * 34) * (T > a / 24) for a in q.get('hits', [])); grow = lambda t: (lambda a: 0. if a <= 0 else 1 - math.exp(-a * 15) * math.cos(a * 27))((f - t) / 24 + .03); todo = []
        for j, l in enumerate(L):
            k = l['k']; ck = key(l['text'], 'c'); s.sprite(ck, 1.); p = s.im[ck, 0].shape[1] / (l['w'] + .52)
            if 'l' in parts:                                                                    # the cushion of a line blows up first, its letters follow on top of it
                v = (f - (t0 + i * step - (2 if j else 1))) / 24 + .03; e = 0. if v <= 0 else 1 - math.exp(-v * 14) * math.cos(v * 16)
                if e > .02: s.put(I, ck, p, l['x'], l['y'], k * min(e, 1 + (e - 1) * .3) * (1 - .02 * hit), k * e * (1 + .03 * hit), 0., .05 * k)
            for c, col, x, g in l['letters']: todo.append((c, col, x, g, l, i)); i += 1
        if 'l' in parts:
            for c, col, x, g, l, i_ in todo:
                e, k, ph = grow(t0 + i_ * step), l['k'], i_ * .9
                if e > .02: s.put(I, key(c, col), 400, x, l['y'] + .018 * math.sin(T * 2.6 + ph) * k / 1.8 + .05 * hit * k, k * e * (1 - .07 * hit), k * e * (1 + .10 * hit), -math.radians(2.2 * g + 1.1 * math.sin(T * 2.4 + ph * 1.7) + 5 * hit * g), .085 * k, .62)
        if 'p' in parts and q.get('pill'):
            e = grow(t0 + i * step + 1); ht = q.get('pillh', 34) * H / 1000 / W * 10
            if e > .02: s.put(I, key(q['pill'], 'l'), 160, 0, (H / 2 - q['pilly'] * H / 1000) / W * 10 + .03 * hit, ht * e, ht * e, 0., .1)
        return I
if __name__ == '__main__':
    C = Captions(*sys.argv[1:3]); os.makedirs(sys.argv[3], exist_ok=True)
    for f in [int(x) for x in sys.argv[5].split(',')]: x = C.at(sys.argv[4], f); x[..., :3] /= np.maximum(x[..., 3:], 1e-4); cv2.imwrite(f'{sys.argv[3]}/{sys.argv[4]}_{f:04d}.png', (x.clip(0, 1) * 255 + .5).astype(np.uint8))
