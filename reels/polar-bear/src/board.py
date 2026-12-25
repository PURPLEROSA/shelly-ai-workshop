"""python board.py DIR OUT.jpg frames [cams]    Contact sheet: one row per camera."""
import sys, cv2, numpy as np, os
d, out, fr = sys.argv[1:4]; cs = [int(c) for c in sys.argv[4].split(',')] if len(sys.argv) > 4 else range(1, 13); fr = [int(f) for f in fr.split(',')]; R = []
for c in cs: q = [cv2.imread(f'{d}/c{c:02d}/f{f:04d}.jpg') for f in fr]; s = next((x for x in q if x is not None), None); R.append(np.hstack([np.zeros_like(s) if x is None else x for x in q])) if s is not None else None; cv2.putText(R[-1], str(c), (6, 26), 0, .9, (0, 0, 255), 2) if R else None
n = (len(R) + 1) // 2; R += [np.zeros_like(R[0])] * (2 * n - len(R)); cv2.imwrite(out, np.vstack([np.hstack([R[2 * i], R[2 * i + 1]]) for i in range(n)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
