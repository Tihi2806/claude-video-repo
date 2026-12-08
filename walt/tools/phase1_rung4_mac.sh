#!/bin/bash
# Rung 4 on the Mac with commands of at most 45 s (the Mac tool's limit; nothing survives the end of a command):
# the frames of a picture part are drawn in a step (4 workers, raw RGBA compressed with zstd in /tmp), then ONE ffmpeg run with exactly the
# chunk command of film.py (build_part.sh) encodes them. Same frames + same x264 command = the same bytes (checked on the cold open: c0, c1 = reference).
#   draw <part> <i>     frames of picture part i (0 or 1) -> /tmp/w/<part>/c<i>-<j>.zst
#   enc <part> <i>      zstd -> ffmpeg -> build/paycheck/<part>/out/c<i>.mp4, then the segments are removed from /tmp
#   fin <part>          walt build concat mux; MD5 of c0, c1, pic.mp4 and the film against paycheck/ref/<part>.md5
set -e; W=$HOME/mnt/walt; cd $W; export PATH=$HOME/waltenv/bin:$PATH PYTHONPATH=$W LD_LIBRARY_PATH=$W/syslibs/root/usr/lib/aarch64-linux-gnu FPS=60 HANDS=mitt
p=$2; i=$3; M=episodes.paycheck.$p.scenes; T=/tmp/w/$p; O=$W/build/paycheck/$p/out; mkdir -p $T $O
case $p in short1) S=1080x1920;; *) S=1920x1080;; esac
case $1 in
draw) N=$(python -m $M n); a=$((N*i/2)); b=$((N*(i+1)/2)); t=$(date +%s)
      for j in 0 1 2 3; do x=$((a+(b-a)*j/4)); y=$((a+(b-a)*(j+1)/4)); (cd $W/build/paycheck/$p && python -m $M raw $x $y | zstd -1 -q -f -o $T/c$i-$j.zst) & done; wait
      echo "$p c$i frames $a..$b drawn in $(( $(date +%s)-t )) s, $(du -sh $T | cut -f1) in /tmp" ;;
enc)  t=$(date +%s); zstd -dcq $T/c$i-0.zst $T/c$i-1.zst $T/c$i-2.zst $T/c$i-3.zst | ffmpeg -v error -y -f rawvideo -pix_fmt rgba -s $S -r 60 -i - -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p $O/c$i.mp4
      rm -f $T/c$i-?.zst; echo "$p c$i encoded in $(( $(date +%s)-t )) s" ;;
fin)  ./walt build paycheck/$p concat mux > /tmp/fin-$p.log 2>&1 || { tail -5 /tmp/fin-$p.log; exit 1; }
      n=$(python3 -c "import json;print(json.load(open('episodes/paycheck/$p/part.json'))['out'])"); ok=0; bad=""
      for f in out/c0.mp4 out/c1.mp4 out/pic.mp4 out/$n.mp4; do r=$(grep " $f\$" paycheck/ref/$p.md5 | cut -c1-32); m=$(md5sum < build/paycheck/$p/$f | cut -c1-32); [ "$r" = "$m" ] && ok=$((ok+1)) || bad="$bad $f($m≠$r)"; done
      echo "$p rung4: $ok/4 isto$bad" | tee -a $W/paycheck/ladder/mac-rung4.txt ;;
esac
