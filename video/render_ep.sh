#!/bin/bash
# usage: ./render_ep.sh EP TOTAL OUT.mp4 VOICE.mp3
set -e
EP=$1; T=$2; OUT=$3; VO=$4; export EP
A=$(python3 -c "print(round($T/3,2))"); B=$(python3 -c "print(round(2*$T/3,2))")
rm -f out/ep${EP}_s*.mp4
node render.js video out/ep${EP}_s1.mp4 0 $A 30 > out/ep${EP}_1.log 2>&1 &
node render.js video out/ep${EP}_s2.mp4 $A $B 30 > out/ep${EP}_2.log 2>&1 &
node render.js video out/ep${EP}_s3.mp4 $B $T 30 > out/ep${EP}_3.log 2>&1 &
wait
printf "file 'ep${EP}_s1.mp4'\nfile 'ep${EP}_s2.mp4'\nfile 'ep${EP}_s3.mp4'\n" > out/ep${EP}_list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/ep${EP}_list.txt -c copy out/ep${EP}_silent.mp4
FO=$(python3 -c "print(round($T-2.8,2))")
ffmpeg -v error -y -i $VO -i assets/music.mp3 -filter_complex "[1:a]atrim=0:$T,asetpts=PTS-STARTPTS,loudnorm=I=-26:TP=-3,afade=t=in:d=0.3,afade=t=out:st=$FO:d=2.8,aformat=channel_layouts=stereo[m];[0:a]aformat=channel_layouts=stereo,apad=whole_dur=$T,asplit=2[v][vsc];[m][vsc]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=350[md];[v][md]amix=inputs=2:normalize=0,alimiter=limit=0.89,loudnorm=I=-12:TP=-1,atrim=0:$T[a]" -map "[a]" -ar 44100 -b:a 192k out/ep${EP}_mix.m4a
ffmpeg -v error -y -i out/ep${EP}_silent.mp4 -i out/ep${EP}_mix.m4a -map 0:v -map 1:a -c copy -movflags +faststart $OUT
ffprobe -v error -show_entries format=duration,size -of compact $OUT
