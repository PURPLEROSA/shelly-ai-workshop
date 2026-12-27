# Same jump, 12 cameras: a polar bear on inline skates

A bear and a pair of skates written as code and rendered in Blender Cycles. No AI video, no downloaded models. The first version stands in the Venice Beach set of `../roller-3d`, which is code too; the second stands on a photographed beach (see below).

| file | what it does |
|---|---|
| `src/sdf.py` | signed-distance helpers and marching cubes |
| `src/bear.py OUT.npz [hairs]` | anatomy in one pose, then the coat: every strand follows the limb, hangs, and clumps with its neighbours |
| `src/skate.py OUT.npz` | liner, moulded shell, cuff, laces, strap, ratchet buckle, brushed frame, wheels with hubs, bearings and bolts |
| `src/bearrig.py` | materials and Blender objects |
| `src/look.py DIR view,view SPP [WxH]` | studio stills (`full`, `face`, `prof`, `sk`, `skside` ...) |
| `src/venice.py OUT.exr VIEW SPP WxH` | the bear at sunset (`hero`, `face`, `foot`); environment: `TM` second of the film, `OFF` camera angle from the sun, `CARD` fill |
| `src/grade.py IN.exr OUT.jpg WxH [EV]` | air, sun, glare, AgX and grain, the same chain as the film |

## The reel

Thirty seconds, 9:16, 24 fps, 120 beats a minute. One performance (`motion.py`) is filmed by twelve cameras; every jump is one bar: take-off on the second beat, top of the arc on the third, landing on the fourth.

| file | what it does |
|---|---|
| `src/pose.py` | proportions and joints of the bind pose |
| `src/motion.py` | the jump and the opening look, IK, skin weights, dual-quaternion skinning, skin relaxed round neck and shoulders, coat and fat on springs, eyelids, ears |
| `src/puppet.py` | the posed bear as Blender objects, frame by frame |
| `src/cams.py` | the twelve cameras and the opening close-up |
| `src/props.py` | coolers, ice, ice pops, the people who watch |
| `src/shots.py OUTDIR WxH SPP cams frames` | renders; one pose serves all cameras; skips pictures already on disk |
| `src/develop.py EXRDIR OUTDIR cams` | grading and enlargement to 1080x1920 |
| `src/score.py OUT.wav` | music and sound from oscillators and noise |
| `src/titles.js OUTDIR [he, en]` | numbers, names, hook and closing question (Rubik, SIL OFL, from `build/fonts`) |
| `src/edit.py GRADED EXRDIR TITLES SCORE.wav OUT.mp4` | the cut, the final 3x4 grid, encoding |
| `src/sheet.py`, `src/board.py` | contact sheets for checking motion and framing |

```
python shots.py EXR 720x1280 10 all 0-47 && python shots.py EXR 720x1280 10 0 0-47
python develop.py EXR PNG all && python develop.py EXR PNG 0
python score.py score.wav && node titles.js titles he && python edit.py PNG EXR titles score.wav reel.mp4
```

## The beach version

Same performance, same twelve cameras, English captions, real light. The surroundings are a 360° photograph with its measured light; the bear, the skates, the coolers, the ice and the path are 3D.

| file | what it does |
|---|---|
| `src/beach.py` | the photograph as sky and light, its sun handed to a lamp, the concrete path, sand that takes the bear's shadow |
| `src/real.py OUTDIR WxH SPP cams frames` | renders; skips pictures already on disk |
| `src/finish.py EXRDIR OUTDIR cams` | photographic finish: clean-up along the camera path, lens bloom, AgX, print curve, fine grain |
| `src/retouch.py CAMS.npz PNGDIR OUTDIR cams` | opens the small dark fold in each armpit while the bear crouches; its place is known in 3D and projected into every camera |
| `src/titles_fine.js OUTDIR [cameras in dark ink]` | quiet captions (Fraunces in its hairline cut and Hanken Grotesk, SIL OFL, from `build/fonts`) |

```
export PH=/path/to/polyhaven BEAR=bear.npz
python real.py EXR 900x1600 8 all 0-47 && python real.py EXR 900x1600 8 0 0-47
python finish.py EXR PNG all && python finish.py EXR PNG 0
python retouch.py EXR/cams.npz PNG PNG 1,2,4-6,8-11
node titles_fine.js titles 1,2,4,5,6,7,8,9,10,11,12 && FINE=1 python edit.py PNG EXR titles score.wav reel.mp4
```

From Poly Haven, all CC0: `salt_rock_beach_sunrise` by Dario Barresi and Jarod Guest (16k, saved as `hdr/salt_16k.hdr`), and the 4k maps of `granular_concrete`, `cracked_concrete_02` and `sand_03` (in `maps/`).

`build` holds generated data and is not stored. The `roller-3d` build (geometry, textures, track, `agx.npz`) has to exist first.
