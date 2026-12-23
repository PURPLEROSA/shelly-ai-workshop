#!/usr/bin/env bash
# The whole film from nothing: ./make.sh [WIDTH HEIGHT SAMPLES]. Every step skips what is already on disk, so it can be stopped and resumed.
set -euo pipefail
cd "$(dirname "$0")/src"; PY=${PY:-python3}; B=../build; W=${1:-1152}; H=${2:-648}; SPP=${3:-6}; mkdir -p $B/geo $B/tex $B/exr $B/png
[ -d $B/anny ] || { $PY -m pip download -q --no-deps -d $B anny==0.6.2 && $PY -m zipfile -e $B/anny-0.6.2-py3-none-any.whl $B/anny; }      # the open MakeHuman body, CC0
[ -f $B/geo/body.npz ] || $PY geo_body.py $B/geo/body.npz
[ -f $B/agx.npz ] || $PY lut.py
$PY render.py $B/exr $W $H $SPP
$PY post.py $B/exr $B/png
$PY audio.py $B/sound.wav
ffmpeg -y -v error -framerate 30 -i $B/png/p%04d.png -i $B/sound.wav -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af aresample=192000,volume=-1.2dB,alimiter=limit=0.76:attack=2:release=60:level=0,aresample=48000 -c:a aac -b:a 256k -shortest -movflags +faststart ../roller-3d.mp4
$PY scan.py ../roller-3d.mp4
