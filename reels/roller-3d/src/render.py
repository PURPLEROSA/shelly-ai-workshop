"""python render.py EXRDIR W H SPP [first last | i,j,k]    Every frame as linear light plus distance, half floats. Frames already on disk are skipped, and the
order is coarse to fine (every 16th, 8th, ...), so a render can be stopped, resumed and judged at any moment."""
import sys, time; from film import *
A = sys.argv[1:]; out, w, h, spp = A[0], int(A[1]), int(A[2]), int(A[3]); lo, hi = (int(A[4]), int(A[5])) if len(A) > 5 else (0, NF - 1); only = [int(v) for v in A[4].split(',')] if len(A) == 5 else None; os.makedirs(out, exist_ok=True)
ids = []; [ids.append(i) for s in (32, 16, 8, 4, 2, 1) for i in range(0, NF, s) if i not in ids]; ids = [i for i in (only or ids) if lo <= i <= hi and not os.path.exists(f'{out}/f{i:04d}.exr')]; print('@@', len(ids), 'frames to do', flush=True)
if ids:
    t0 = time.time(); F = Film(spp, w, h); sc = F.sc; sc.view_layers[0].use_pass_mist = True; m = sc.world.mist_settings; m.start, m.depth, m.falloff = 0., 20000., 'LINEAR'; f = sc.render.image_settings
    if hasattr(f, 'media_type'): f.media_type = 'MULTI_LAYER_IMAGE'
    f.file_format, f.color_depth, f.exr_codec = 'OPEN_EXR_MULTILAYER', '16', 'DWAA'; sc.render.use_file_extension = False; print('@@ built', round(time.time() - t0, 1), flush=True); n = 0; t0 = time.time()
    for i in ids:
        p = f'{out}/f{i:04d}.exr'
        if os.path.exists(p): continue
        F.set(i); sc.render.filepath = p + '.part'; bpy.ops.render.render(write_still=True); os.replace(p + '.part', p); n += 1
        if n % 10 == 0 or n == 1: print('@@ %d done, frame %d, %.1f s each, %.0f min left' % (n, i, (time.time() - t0) / n, (len(ids) - n) * (time.time() - t0) / n / 60), flush=True)
