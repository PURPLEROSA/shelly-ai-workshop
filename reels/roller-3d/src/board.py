import sys, glob, os; from PIL import Image, ImageDraw
d, o, c, w = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); F = sorted(glob.glob(d + '/*.jpg') + glob.glob(d + '/*.png')); F = [f for f in F if os.path.abspath(f) != os.path.abspath(o)]; I = [Image.open(f).convert('RGB') for f in F]; h = round(w * I[0].height / I[0].width); r = (len(I) + c - 1) // c; S = Image.new('RGB', (c * w, r * h)); D = ImageDraw.Draw(S)
for i, (f, im) in enumerate(zip(F, I)): x, y = i % c * w, i // c * h; S.paste(im.resize((w, h), Image.LANCZOS), (x, y)); D.rectangle((x, y, x + 44, y + 13), fill='black'); D.text((x + 3, y + 1), os.path.basename(f).split('_')[-1].rsplit('.', 1)[0], fill='yellow')
S.save(o, quality=91)
