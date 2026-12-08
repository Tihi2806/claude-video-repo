#!/bin/bash
# MD5 of c0, c1, pic.mp4 and the film of a part against the Mac reference (paycheck/ref) and the Phase 2a values (paycheck/phase2/2a.txt)
W=$HOME/mnt/walt; cd $W; p=$1; n=$(python3 -c "import json;print(json.load(open('episodes/paycheck/$p/part.json'))['out'])"); line="$p"
for f in out/c0.mp4 out/c1.mp4 out/pic.mp4 out/$n.mp4; do r=$(grep " $f\$" paycheck/ref/$p.md5 | cut -c1-32); m=$(md5sum < build/paycheck/$p/$f | cut -c1-32)
  if [ "$r" = "$m" ]; then line="$line | $(basename $f) = ref"; elif grep -q "$m" paycheck/phase2/2a.txt; then line="$line | $(basename $f) = 2a"; else line="$line | $(basename $f) NOVO $m"; fi; done
echo "$line"
