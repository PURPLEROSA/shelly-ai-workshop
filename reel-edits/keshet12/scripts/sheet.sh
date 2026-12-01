#!/bin/bash
# sheet.sh <dir> <cols> <out>  -> contact sheet of the jpgs in a folder
n=$(ls "$1"/*.jpg | wc -l); cols=${2:-5}; rows=$(( (n + cols - 1) / cols ))
ffmpeg -v error -y -pattern_type glob -i "$1/*.jpg" -vf "scale=360:-1,tile=${cols}x${rows}:padding=6:color=0x222222" -frames:v 1 "$3"
