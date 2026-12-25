# Same jump, 12 cameras: a polar bear on inline skates

A bear and a pair of skates written as code and rendered in Blender Cycles, standing in the Venice Beach set of `../roller-3d`. No AI video, no photographs, no downloaded models.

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
| `src/motion.py` | the jump and the opening look, IK, skin weights, dual-quaternion skinning, coat and fat on springs, eyelids, ears |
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

`build` holds generated data and is not stored. The `roller-3d` build (geometry, textures, track, `agx.npz`) has to exist first.
