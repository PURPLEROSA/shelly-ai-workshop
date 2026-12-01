#!/bin/bash
# finish.sh <id> <version>  -> renders/<slug>-vN.mp4 (full) + renders/<slug>-vN-phone.mp4 (720p)
set -e
id=$1; v=$2
slug=$(python3 -c "import json;print(json.load(open('work/$id/data.json'))['slug'])")
n=$(ls work/$id/out/*.jpg | wc -l)
ffmpeg -v error -y -framerate 30 -i work/$id/out/%05d.jpg -i work/$id/mix.wav -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "scale=in_range=full:out_range=tv:out_color_matrix=bt709" \
  -r 30 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest renders/$slug-v$v.mp4
ffmpeg -v error -y -i renders/$slug-v$v.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -crf 25 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart renders/$slug-v$v-phone.mp4
echo "$id frames=$n -> renders/$slug-v$v.mp4"
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,nb_frames -of default=nw=1 renders/$slug-v$v.mp4 | tr '\n' ' '; echo
