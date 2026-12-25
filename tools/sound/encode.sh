#!/bin/bash
# encode.sh <narration wav dir> <music dir> <foley dir> <out dir> — final audio for the app
set -e; N=$1; M=$2; F=$3; O=$4; mkdir -p "$O"
for f in "$N"/*.wav; do b=$(basename "$f" .wav); ffmpeg -v error -y -i "$f" -ac 1 -ar 44100 -c:a libmp3lame -b:a 72k -write_xing 0 "$O/voice-$b.mp3"; done
for f in "$M"/*.wav; do b=$(basename "$f" .wav); [ "$b" = street ] && b=carol; ffmpeg -v error -y -i "$f" -ar 44100 -c:a libmp3lame -b:a 112k "$O/$b.mp3"; done
# the broad ambiences are laid under a voice at about -22 LUFS, so they sit lower than the rest
for f in "$F"/*.wav; do b=$(basename "$f" .wav); case $b in wind) V=-9;; night) V=-8;; street) V=-7;; *) V=0;; esac; ffmpeg -v error -y -i "$f" -af "volume=${V}dB" -ar 44100 -c:a libmp3lame -b:a 80k "$O/$b.mp3"; done
