#!/bin/bash
# Rung 4 in the cloud: walt build of every moved part (render, concat, mux) against the MD5 of the approved cloud files (paycheck-join-notes.md, 6.12.2026).
cd "$(dirname "$0")/.."; L=paycheck/rung4-cloud.log; : > $L
declare -A REF=([co]=ab67e5690895468d33262077c85da333 [ch1]=48d0dc146c65f923d93a73f6af1965c4 [ch2]=7a4241043a3d47884f4975a2bb0b776c [ch3]=14b586474d4cbb40dd85b0ea3f40fbb4
  [ch4]=f6ef3f42e4524ae4dee72f49fb1c8b21 [ch5]=9089cf5a4beeece9c3112c91208576b3 [ch6]=86a030380a6fb25286b2e921ded3316c [ch7]=cbb78fa16f5b041d1ba9b60a70008656
  [ch8]=94325677ad6dd1d22272dca5801d1956 [short1]=6d61a68eb75c6dd4f7f14184d9352541)
for p in co ch1 ch2 ch3 ch4 ch5 ch6 ch7 ch8 short1; do
  t=$(date +%s); ./walt build paycheck/$p > paycheck/rung4-$p.log 2>&1 || { echo "$p BUILD FAILED" >> $L; continue; }
  out=$(python3 -c "import json;print(json.load(open('episodes/paycheck/$p/part.json'))['out'])"); m=$(md5sum < build/paycheck/$p/out/$out.mp4 | cut -c1-32)
  [ "$m" = "${REF[$p]}" ] && v=isto || v="NIJE ISTO"; echo "$p $v $m approved ${REF[$p]} $(( $(date +%s)-t )) s" >> $L
done; echo ALLDONE >> $L
