# Polar bear on inline skates (look test)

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

`build` holds generated data and is not stored. The `roller-3d` build (geometry, textures, track, `agx.npz`) has to exist first.
