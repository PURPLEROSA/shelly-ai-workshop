"""Frame-accurate cut check on a FINAL render: for every shot boundary, the last frame before and the first two after.
Usage: check_cuts.py <id> <render.mp4>  -> work/<id>/cut_check.jpg"""
import json, os, subprocess, sys
rid, mp4 = sys.argv[1], sys.argv[2]
D = json.load(open(f'work/{rid}/data.json', encoding='utf-8'))
cuts = [round(s['t0'] * D['fps']) for s in D['shots'][1:]] + [round(D['speech_end'] * D['fps'])]
tmp = f'work/{rid}/cutframes'; os.makedirs(tmp, exist_ok=True)
for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
k = 0
for c in cuts:
    for f in (c - 1, c, c + 1):
        sel = f"select='eq(n\\,{f})',scale=300:-1,drawtext=text='f{f}  {f / D['fps']:.2f}s':x=8:y=8:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.7"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-vf', sel, '-frames:v', '1', f'{tmp}/{k:03d}.jpg'], check=True); k += 1
rows = len(cuts)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-pattern_type', 'glob', '-i', f'{tmp}/*.jpg', '-vf', f'tile=3x{rows}:padding=4:color=0x333333', '-frames:v', '1', f'work/{rid}/cut_check.jpg'], check=True)
print('cuts at frames', cuts, '->', f'work/{rid}/cut_check.jpg')
