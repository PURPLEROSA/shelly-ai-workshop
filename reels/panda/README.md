# Same jump, 12 films: the panda

A fat, fluffy giant panda on inline skates, one jump, twelve cameras. Everything is built and rendered in Blender (Cycles); no generated video. The lettering is a set of balloons that stands behind the animal, right across the picture.

It uses the rig, the performance, the beach and the cameras of [`../polar-bear`](../polar-bear); `WHO=panda` swaps the animal.

| file | what it does |
|---|---|
| `src/pose_panda.py` | proportions: joints, trunk, limbs, head size, eyes, where the fat sits and how much it wobbles |
| `src/panda.py OUT.npz [hairs]` | flesh as distance formulas, 1.3 million strands, black and white by where they grow |
| `src/letters.py` | an alphabet of balloons made of round tubes, and the stitched black cushion behind a line |
| `src/balloon.py SPRITES captions.json [names]` | renders every balloon once, large and cut out: letters, cushions, pink pills |
| `src/captions.py` | plays with those pictures: they blow up letter by letter, press on each other, float, and jump when the panda lands |
| `src/captions.json` | the words, their size and place; `alone`: boxes do not cover the letters; `notch`: a slit in a cushion to close |
| `src/film.py mattes ...` / `cut ...` | slides the lettering between the fur and the sky, takes the rust out of black fur in low sun, then cuts the reel on the beat |
| `src/hero.py` | one pose, cut out, for posters |
| `src/band.js` | the pink band at the end |

## Make it

```sh
cd reels/polar-bear/src
WHO=panda python ../../panda/src/panda.py panda.npz
WHO=panda MATTE=1 BEAR=panda.npz PH=<poly haven assets> python real.py EXR 900x1600 8 all 0-47
WHO=panda MATTE=1 BEAR=panda.npz PH=<poly haven assets> python real.py EXR 900x1600 8 0 0-47
HALO6=.07 python finish.py EXR PNG 0-12        # camera 6 looks into the sun: less lens halo, or the black fur turns brown
cd ../../panda/src
python film.py mattes EXR PNG MATTES 0-12
python balloon.py SPRITES captions.json
node band.js TITLES
python film.py cut PNG MATTES SPRITES TITLES EXR/cams.npz score.wav OUT.mp4
```

Rendered frames, films and fonts stay out of the repository. Beach photograph and materials: Poly Haven (CC0). Small type: Rubik (SIL OFL).
