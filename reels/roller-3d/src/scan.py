"""python scan.py FILM.mp4 [SHEET.jpg]    Is the file whole? Length, size, sound level, black or frozen frames, and cuts where there should be none."""
import sys, json, subprocess as sp, numpy as np
f = sys.argv[1]; J = json.loads(sp.run(['ffprobe', '-v', 'error', '-count_packets', '-show_streams', '-show_format', '-of', 'json', f], capture_output=True, text=True).stdout)
for s in J['streams']: print(s['codec_type'], s['codec_name'], s.get('width', ''), s.get('height', ''), s.get('r_frame_rate', ''), 'packets', s['nb_read_packets'], 'seconds', s.get('duration'))
print('size %.1f MB' % (int(J['format']['size']) / 1e6)); W, H = 160, 90; x = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout, np.uint8).reshape(-1, H, W).astype(np.float32)
m = x.mean((1, 2)); d = np.abs(np.diff(x, axis=0)).mean((1, 2)); n = np.array([d[max(0, k - 4):k + 5][np.arange(max(0, k - 4), min(len(d), k + 5)) != k].max() for k in range(len(d))]); r = d / np.maximum(n, .6)
print('frames', len(x), 'black', int((m[:-15] < 6).sum()), 'frozen', int((d[:-12] < .05).sum())); print('largest single-frame jumps (ratio to neighbours, second)', [(round(float(r[k]), 2), round((k + 1) / 30, 2)) for k in np.argsort(-r)[:8]])
a = sp.run(['ffmpeg', '-v', 'info', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary:')[-1]; print(' '.join(a.split()))
if len(sys.argv) > 2: sp.run(['ffmpeg', '-y', '-v', 'error', '-i', f, '-vf', 'fps=1,scale=480:-1,tile=6x5', '-frames:v', '1', sys.argv[2]])
