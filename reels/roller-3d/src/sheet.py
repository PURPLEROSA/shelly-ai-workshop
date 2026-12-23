import sys; from PIL import Image
o, h, *n = sys.argv[1:]; I = [Image.open(p).convert('RGB') for p in n]; I = [i.resize((round(i.width * int(h) / i.height), int(h))) for i in I]; W = sum(i.width for i in I); s = Image.new('RGB', (W, int(h))); x = 0
for i in I: s.paste(i, (x, 0)); x += i.width
s.save(o, quality=92)
