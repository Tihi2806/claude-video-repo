#!/bin/bash
# Phase 2a on the Mac: concat + mux with the "duration" lines, then per part: MD5 of c0, c1, pic.mp4, the film against paycheck/ref/<part>.md5,
# the frame spacing of pic.mp4, and when pic.mp4 changed: packet data and decoded frames against the reference pic.mp4 (paycheck/b/<part>/out).
#   phase2_2a.sh <part> ...     report lines -> paycheck/phase2/2a.txt
set -e; W=$HOME/mnt/walt; cd $W
for p in "$@"; do
  ./walt build paycheck/$p concat mux --force > /tmp/2a-$p.log 2>&1 || { tail -5 /tmp/2a-$p.log; exit 1; }
  n=$(python3 -c "import json;print(json.load(open('episodes/paycheck/$p/part.json'))['out'])"); line="$p"
  for f in out/c0.mp4 out/c1.mp4 out/pic.mp4 out/$n.mp4; do r=$(grep " $f\$" paycheck/ref/$p.md5 | cut -c1-32); m=$(md5sum < build/paycheck/$p/$f | cut -c1-32); [ "$r" = "$m" ] && line="$line | $(basename $f) isto" || line="$line | $(basename $f) NOVO $m"; done
  line="$line | $(PYTHONPATH=$W python3 -c "
from waltkit.checks import frames as F; k,mx,e=F.spacing('build/paycheck/$p/out/pic.mp4'); print(f'korak {mx:.4f}, kraj {e:+.4f} kadra')")"
  old=paycheck/b/$p/out/pic.mp4; r=$(grep " out/pic.mp4\$" paycheck/ref/$p.md5 | cut -c1-32); [ "$(md5sum < $old | cut -c1-32)" = "$r" ] || { echo "stari pic.mp4 nije referenca"; exit 1; }
  if [ "$(md5sum < $old | cut -c1-32)" != "$(md5sum < build/paycheck/$p/out/pic.mp4 | cut -c1-32)" ]; then
    line="$line | $(PYTHONPATH=$W python3 -c "
from waltkit.checks import frames as F; a,b='$old','build/paycheck/$p/out/pic.mp4'
pa,pb=F.packet_md5(a),F.packet_md5(b); fa,fb=F.frame_md5(a),F.frame_md5(b)
print(f'paketi {sum(x==y for x,y in zip(pa,pb))}/{len(pa)} isti ({len(pb)}), dekodirani kadrovi {sum(x==y for x,y in zip(fa,fb))}/{len(fa)} isti ({len(fb)})')")"
  fi
  echo "$line" | tee -a paycheck/phase2/2a.txt
done
