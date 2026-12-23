"""python tex.py OUTDIR    Every printed thing in the film: product labels, signs, a mural, the flag, a number plate, the can. Drawn with PIL; all names are invented."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
O = sys.argv[1]; g = np.random.default_rng(4); FD = '/usr/share/fonts/opentype/inter/Inter-'
def F(sz, w='Black'):
    try: return ImageFont.truetype(FD + w + '.otf', int(sz))
    except OSError: return ImageFont.load_default(int(sz))
def fit(d, s, w, h, wt='Black'):
    z = int(h)
    while z > 8 and (d.textbbox((0, 0), s, font=F(z, wt))[2] > w): z -= 2
    return F(z, wt)
def mid(d, s, cx, cy, w, h, col, wt='Black', **k): f = fit(d, s, w, h, wt); b = d.textbbox((0, 0), s, font=f); d.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), s, font=f, fill=col, **k)
PAL = [((214, 32, 38), (255, 222, 60)), ((22, 92, 182), (255, 255, 255)), ((250, 196, 24), (190, 26, 30)), ((36, 140, 70), (255, 246, 214)), ((238, 98, 160), (255, 255, 255)), ((250, 246, 236), (206, 34, 40)), ((246, 130, 24), (60, 24, 10)), ((104, 48, 150), (255, 214, 70)), ((18, 26, 48), (236, 190, 90)), ((40, 176, 190), (255, 255, 255)), ((120, 66, 34), (255, 232, 190)), ((236, 236, 232), (28, 110, 70))]
WORD = 'CRUNCH|OATIES|GOLDEN|PUFFS|MORNING|HONEY-O|SUNNY|FLAKES|PASTA|TOMATO|BEANS|SOUP|RICE|SALSA|CHILI|CORN|COOKIES|CHIPS|NACHO|PRETZEL|CRISPS|POPS|SNAX|SALTY|SODA|LEMON|COLA|GRAPE|TONIC|FIZZ|JUICE|ICE TEA|CLEAN|WASH|BRIGHT|FRESH|SPARK|SUDS|SOFT|PURE|MILK|OAT|CREAM|BUTTER|COCOA|COFFEE|ROAST|MOKA|JAM|PICKLE|MUSTARD|MAYO|OLIVE|HONEY|PEANUT|SPREAD|WATER|SPRING|CEREAL|GRANOLA|MUESLI|RAISIN|BRAN|WHEAT'.split('|')
A = Image.new('RGB', (2048, 2048)); C = 256
for k in range(64):
    a, b = PAL[int(g.integers(len(PAL)))]; im = Image.new('RGB', (C, C), a); d = ImageDraw.Draw(im); s = int(g.integers(5)); c3 = PAL[int(g.integers(len(PAL)))][0]
    if s == 0: d.ellipse((38, 104, 218, 262), fill=b); d.ellipse((70, 136, 186, 250), fill=c3)
    elif s == 1: [d.polygon([(x, 0), (x + 22, 0), (x - 60, C), (x - 82, C)], fill=tuple(min(255, int(v * 1.18 + 14)) for v in a)) for x in range(-20, 360, 44)]; d.rectangle((0, 150, C, 236), fill=b)
    elif s == 2: [d.polygon([(128, 190), (128 + 200 * np.cos(t), 190 + 200 * np.sin(t)), (128 + 200 * np.cos(t + .14), 190 + 200 * np.sin(t + .14))], fill=b) for t in np.arange(0, 6.28, .30)]; d.ellipse((80, 142, 176, 238), fill=c3)
    elif s == 3: d.rectangle((0, 0, C, 40), fill=b); d.rectangle((0, 216, C, C), fill=b); [d.ellipse((x, y, x + 34, y + 34), fill=c3) for x, y in g.integers(20, 200, (9, 2))]
    else: d.polygon([(0, C), (0, 150), (128, 96), (C, 150), (C, C)], fill=b); d.ellipse((92, 150, 164, 222), fill=a)
    d.rounded_rectangle((16, 46, 240, 116), 14, fill=b if s in (1, 3) else a, outline=b, width=5); mid(d, WORD[k], 128, 80, 200, 58, a if s in (1, 3) else b); mid(d, 'NET WT 12 OZ', 128, 243, 110, 13, (250, 250, 250), 'Bold'); A.paste(im, (k % 8 * C, k // 8 * C))
A.save(O + '/labels.png')
def sign(n, size, bg, s, col, sub=None, frame=None, grad=None, w=.86, h=.62):
    im = Image.new('RGB', size, bg)
    if grad: t = np.linspace(0, 1, size[0])[None, :, None]; u = np.linspace(0, 1, size[1])[:, None, None]; q = np.clip(t * .55 + u * .55, 0, 1); im = Image.fromarray((np.array(grad[0]) * (1 - q) + np.array(grad[1]) * q).astype(np.uint8))
    d = ImageDraw.Draw(im)
    if frame: d.rectangle((6, 6, size[0] - 7, size[1] - 7), outline=frame, width=max(4, size[1] // 28))
    mid(d, s, size[0] / 2, size[1] * (.5 if not sub else .42), size[0] * w, size[1] * h * (1 if not sub else .82), col)
    if sub: mid(d, sub, size[0] / 2, size[1] * .83, size[0] * .6, size[1] * .15, col, 'Bold')
    im.save(f'{O}/{n}.png')
sign('shotcaller', (1920, 300), (252, 240, 222), 'SHOTCALLER', (84, 38, 112), grad=((255, 238, 196), (226, 130, 214)), w=.90, h=.66)
sign('police', (1024, 200), (246, 246, 246), 'POLICE', (10, 12, 20), h=.86); sign('tacos', (1380, 400), (250, 200, 36), 'TACOS', (196, 24, 30), 'CARNE ASADA   AL PASTOR   POLLO')
SH = [('SUNSET SURF', (16, 120, 150), (255, 232, 120)), ('INK TATTOO', (18, 18, 20), (240, 60, 70)), ('SMOOTHIES', (246, 120, 160), (255, 255, 255)), ('SKATE SHOP', (250, 206, 40), (20, 20, 20)), ('ICE CREAM', (250, 240, 226), (236, 80, 130)), ('PIZZA SLICE', (196, 30, 34), (255, 240, 200)), ('VINTAGE', (70, 44, 96), (250, 210, 120)), ('BEACH CAFE', (240, 236, 224), (24, 96, 120)), ('SUNGLASSES', (30, 34, 40), (250, 170, 40)), ('JUICE BAR', (60, 160, 80), (255, 250, 220)), ('BIKE RENTAL', (24, 92, 170), (255, 255, 255)), ('DONUTS', (250, 130, 176), (255, 250, 240))]
im = Image.new('RGB', (2048, 6 * 200))
for i, (s, a, b) in enumerate(SH): q = Image.new('RGB', (1024, 200), a); d = ImageDraw.Draw(q); d.rectangle((8, 8, 1015, 191), outline=b, width=5); mid(d, s, 512, 98, 900, 130, b); im.paste(q, (i % 2 * 1024, i // 2 * 200))
im.save(O + '/shops.png')
sign('dinerface', (1320, 400), (186, 22, 30), 'DINER', (255, 244, 224), 'OPEN 24 HOURS', (255, 226, 170)); sign('plate', (512, 256), (244, 246, 250), 'SHOT 01', (26, 44, 120), 'CALIFORNIA', w=.84, h=.50); sign('openneon', (512, 256), (8, 6, 12), 'OPEN', (255, 70, 90), frame=(60, 160, 255)); sign('exit', (512, 200), (10, 60, 26), 'EXIT', (210, 255, 220))
for n, s, sub in (('aisle', '7', 'CEREAL   SODA   SNACKS'),): sign(n, (512, 512), (20, 120, 70), s, (255, 255, 255), sub)
im = Image.new('RGB', (760, 400), (252, 252, 252)); d = ImageDraw.Draw(im); [d.rectangle((0, i * 400 / 13, 760, (i + 1) * 400 / 13), fill=(178, 34, 52)) for i in range(0, 13, 2)]; d.rectangle((0, 0, 304, 2800 / 13), fill=(46, 48, 104))
def star(cx, cy, r): d.polygon([(cx + r * (1 if k % 2 == 0 else .4) * np.sin(k * np.pi / 5), cy - r * (1 if k % 2 == 0 else .4) * np.cos(k * np.pi / 5)) for k in range(10)], fill=(255, 255, 255))
[star(25 + 25.3 * c * 2 + (0 if r % 2 == 0 else 25.3), 21.5 + 21.5 * r, 9) for r in range(9) for c in range(6 if r % 2 == 0 else 5)]; im.save(O + '/flag.png')
im = Image.new('RGB', (1024, 512), (12, 12, 14)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1024, 46), fill=(196, 20, 34)); d.rectangle((0, 466, 1024, 512), fill=(196, 20, 34))
for x in (256, 768): mid(d, 'ZERO', x, 236, 400, 190, (240, 26, 44)); mid(d, 'SUGAR   COLA', x, 372, 300, 40, (240, 240, 240), 'Bold'); d.line((x - 180, 330, x + 180, 330), fill=(240, 240, 240), width=5)
im.save(O + '/can.png')
W, H = 1536, 1024; y, x = np.mgrid[0:H, 0:W] / H; sky = np.array([255, 196, 84]) * (1 - y[..., None]) ** 0 * np.clip(1 - y * .9, 0, 1)[..., None] + np.array([236, 60, 130]) * np.clip(y * .9, 0, 1)[..., None]; im = Image.fromarray(sky.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.ellipse((520, 250, 1010, 740), fill=(255, 236, 150)); [d.rectangle((480, yy, 1060, yy + 7 + (yy - 480) // 16), fill=(240, 96, 120)) for yy in range(500, 740, 32)]
for i, c in enumerate(((24, 120, 160), (18, 88, 140), (12, 58, 110))): d.polygon([(0, H)] + [(xx, 730 + i * 80 + 26 * np.sin(xx / 90 + i * 2)) for xx in range(0, W + 30, 30)] + [(W, H)], fill=c)
for px, ph in ((210, 330), (1310, 240)):
    d.line([(px, H), (px + 26, ph)], fill=(30, 14, 44), width=26)
    for a in np.linspace(-.3, 3.45, 9): d.polygon([(px + 26, ph), (px + 26 + 120 * np.cos(a), ph - 100 * np.sin(a) - 20), (px + 26 + 240 * np.cos(a), ph - 120 * np.sin(a) + 90)], fill=(30, 14, 44))
im.save(O + '/mural.png'); print('textures done')
