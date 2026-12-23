# Roller 3D

A thirty-second, one-take film made entirely by code. A skater drops out of the morning over a Californian boardwalk, jumps a kerb,
crosses the coast road, clears out a supermarket, catches a zero-sugar cola, ducks under a shutter into the sunset, and leaves town
holding the boot of a police cruiser.

There is no footage, no photo, no downloaded texture or sound, and no generative video in it. The world, the clothes, the hair and the
skin colours are formulas in Python, the light is Blender Cycles on a CPU, and every sound is an oscillator or filtered noise placed by the
same track that moves the picture. One thing is not ours: the skater's anatomy starts from the open MakeHuman body (CC0), which
`make.sh` fetches from PyPI; it is then reshaped, fitted to this film's skeleton, dressed and animated here.

| Step | File | What it does |
| --- | --- | --- |
| Anatomy | `src/anatomy.py` | The open body on our skeleton: twist bones, a can grip solved finger by finger, face sliders, lips that seal |
| Clothes, hair, face paint | `src/geo_body.py`, `src/geo_head.py` | Signed-distance cloth lying on that body; brows, lashes, 13,000 strands of hair |
| Performance and camera | `src/choreo.py` | One function of time for her joints, the can, the oranges, the cars and the lens |
| World | `src/world.py`, `src/ground.py`, `src/cars.py`, `src/people.py`, `src/tex.py` | Beach, street, crowd, shop, garage, traffic, sea, moving sky |
| Rig and film | `src/rig.py`, `src/film.py` | Skinning, hair that lags, eyes that look at things, one call per frame |
| Render | `src/render.py` | Linear light and distance for each frame, coarse to fine, resumable |
| Finish | `src/post.py`, `src/lut.py` | Temporal clean-up, haze, shafts, glare, lens ghosts, dusk grade, AgX, grain, 1080p |
| Sound | `src/audio.py` | Wheels over slabs, sea, gulls, crowd, falling groceries, the can, siren, engine, a 120 bpm track |
| Check | `src/scan.py` | Length, black or frozen frames, unwanted jumps, loudness |

```bash
pip install -r requirements.txt     # Python 3.13, plus ffmpeg on the path
./make.sh                           # 1152x648 at 6 samples, finished at 1080p; four to five hours on four cores
./make.sh 640 360 4                 # a quick look
```

A private likeness can be kept in `build/face.json` (never committed); without it she has a generic face.

Set `PY=/path/to/python` to use another interpreter. Frames already on disk are skipped.

Method and parts of the code come from [squirrel-view](https://github.com/Zambrini/squirrel-view-opus-5-6) and
[logan-view](https://github.com/hoodini/logan-view), both MIT. See `NOTICE` and `vendor/`.
