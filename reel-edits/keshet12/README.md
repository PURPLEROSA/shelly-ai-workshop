# Keshet 12 interview reels

Vertical reels cut from the "חדשות הבוקר" interview. Round 1: a15, b20, c30. Round 2: q20, q23 (name only, question, full answer). Round 3: n30, n20a, n20b, n20c (new samples, fluent stretches only).

- `reels.py`: the edit itself. Source in/out points, shots, titles, captions.
- `template/`: the look (layout, palette, motion). `scripts/`: prep, audio, render, checks.
- `work/tr/clips.json`: word timings used for the captions.

## Re-render

Put the interview at `source/interview.mp4`, then from this folder:

```bash
python3 -m venv .venv && .venv/bin/pip install "faster-whisper==1.2.1" "av>=11,<19" numpy pillow
npm install
for r in a15 b20 c30; do
  .venv/bin/python scripts/prep.py $r && .venv/bin/python scripts/audio.py $r
  node scripts/render.mjs $r --frames && scripts/finish.sh $r 3
  .venv/bin/python scripts/check_cuts.py $r renders/*-v3.mp4
done
```

Needs ffmpeg, Node 22+ with Playwright/Chromium, Python 3.10+. Preview single frames with
`node scripts/render.mjs a15 --snap 0,2.3,11.5 [--safe]`.
