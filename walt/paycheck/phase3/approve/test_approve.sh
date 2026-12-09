#!/bin/bash
# walt approve for a part of a new episode (nalaz 1 of claude/waltkit-phase3de-2026-12-09.md), tried on a test episode outside ~/walt.
# Copies the kit, the walt script, the models and syslibs of <walt root> into <test folder> (no links back), makes episode "demo" with
# walt new, and goes through every case; each step says PASS or FAIL. ~/walt is only read.
# usage: bash test_approve.sh <walt root> <test folder, must not exist>      e.g. bash test_approve.sh ~/mnt/walt ~/t2
W="$1"; T="$2"; [ -d "$W/waltkit" ] && [ ! -e "$T" ] || { echo "usage: test_approve.sh <walt root> <new test folder>"; exit 2; }
mkdir -p "$T/episodes" && cp -r "$W/waltkit" "$W/models" "$T/" && cp "$W/walt" "$T/walt" && cp "$W/episodes/__init__.py" "$T/episodes/" || exit 2
cp -r "$W/syslibs" "$T/" 2>/dev/null; [ -e "$T/syslibs/root/usr/lib/aarch64-linux-gnu/libEGL.so.1" ] || [ ! -d "$W/syslibs" ] || exit 2   # syslibs has one dangling doc link
find "$T" -name __pycache__ -prune -exec rm -rf {} +
cd "$T" && export WALT_BUDGET="${WALT_BUDGET:-170}"; fails=0
ok(){ if eval "$2"; then echo "PASS  $1"; else echo "FAIL  $1"; fails=$((fails + 1)); fi; }
ref=episodes/demo/reference/mac.json; env_=$(./walt py waltkit.env | python3 -c "import json,sys;print(json.load(sys.stdin)['name'])"); ref=episodes/demo/reference/$env_.json
n(){ python3 -c "import json;R=json.load(open('$ref'));print(len(R['history']),len(R['approved']))"; }
snap(){ md5sum $ref build/demo/ch1/build.json build/demo/ch2/build.json 2>/dev/null; }
edit(){ python3 -c "import json;p='episodes/demo/$1/script.json';S=json.load(open(p));S['cues'][$2]['text']='$3';json.dump(S,open(p,'w'),indent=1)"; }

./walt new demo ch1 "Walt opens the demo" >/dev/null && ./walt new demo ch2 "Walt does the second thing" >/dev/null
out=$(./walt approve demo/chx "x" 2>&1); rc=$?; ok "1a no such part: refused" "[ $rc = 1 ] && grep -q 'no part chx' <<< \"\$out\""
out=$(./walt approve demo/ch1 "x" 2>&1); rc=$?; ok "1b not built: refused, nothing made" "[ $rc = 1 ] && grep -q 'not built' <<< \"\$out\" && [ ! -e episodes/demo/reference ] && [ ! -e build/demo/ch1 ]"
./walt build demo/ch1 >/dev/null 2>&1; ok "2 ch1 built, --dry 7/7 unchanged" "[ \$(./walt build demo/ch1 --dry | grep -c '] unchanged$') = 7 ]"
out=$(./walt approve demo/ch1 "Prvi deo test epizode je ok" 2>&1); rc=$?; echo "$out" | sed 's/^/      /'
ok "3 no reference file: made, ch1 in it, approval in reference and build.json" "[ $rc = 0 ] && grep -q 'new reference' <<< \"\$out\" && [ \"\$(n)\" = '2 1' ] && ./walt verify demo >/dev/null && python3 -c \"import json;R=json.load(open('$ref'));B=json.load(open('build/demo/ch1/build.json'));assert B['approved'][-1]['md5']==R['parts']['ch1'] and len(R['parts']['ch1'])==8\""
out=$(./walt approve demo/ch2 "x" 2>&1); rc=$?; ok "4a ch2 not built (reference exists): refused" "[ $rc = 1 ] && grep -q 'not built' <<< \"\$out\""
./walt build demo/ch2 >/dev/null 2>&1; out=$(./walt approve demo/ch2 "Drugi deo test epizode, odobren" 2>&1); rc=$?
ok "4b ch2 not in the reference: added" "[ $rc = 0 ] && grep -q 'ch2: into' <<< \"\$out\" && [ \"\$(n)\" = '3 2' ] && ./walt verify demo ch1 ch2 >/dev/null"
edit ch1 1 "TODO: the second line, a little longer now."; s=$(snap); out=$(./walt approve demo/ch1 "x" 2>&1); rc=$?; echo "$out" | sed 's/^/      /'
ok "5 ch1 script changed, not built: refused, reference and build.json not touched" "[ $rc = 1 ] && grep -q 'would run' <<< \"\$out\" && [ \"\$(snap)\" = \"\$s\" ]"
python3 -c "import json;p='$ref';R=json.load(open(p));R['parts']['ch1'].update(frames=424,raw_every_10th='test only');json.dump(R,open(p,'w'),indent=1)"
./walt build demo/ch1 >/dev/null 2>&1; ok "6a ch1 rebuilt: verify says NOT the same" "! ./walt verify demo ch1 >/dev/null"
out=$(./walt approve demo/ch1 "Izmenjen drugi red, ok je" --date "2026-12-09 20:20" 2>&1); rc=$?; echo "$out" | sed 's/^/      /'
ok "6b changed part: new MD5, history (what, old, new, sentence), measured keys dropped" "[ $rc = 0 ] && [ \"\$(n)\" = '4 3' ] && ./walt verify demo >/dev/null && python3 -c \"
import json;R=json.load(open('$ref'));h=R['history'][-1];c=h['changed']['ch1']
assert h['sentence']=='Izmenjen drugi red, ok je' and h['date']=='2026-12-09 20:20' and 'files changed' in h['what']
assert all(o and nw and o!=nw for o,nw in c.values()) and all(R['parts']['ch1'][f]==nw for f,(o,nw) in c.items())
assert h['dropped']['ch1']=={'frames':424,'raw_every_10th':'test only'} and set(R['parts']['ch1'])==set(R['approved'][-1]['md5'])\""
out=$(./walt approve demo/ch1 "Još jednom isto" 2>&1); rc=$?; ok "7 same part again: approval only, no history entry" "[ $rc = 0 ] && [ \"\$(n)\" = '4 4' ] && grep -q '8/8 files as in' <<< \"\$out\""
cp build/demo/ch1/out/mix.wav "$T/mix.keep"; python3 -c "p='build/demo/ch1/out/mix.wav';b=bytearray(open(p,'rb').read());b[-1]^=1;open(p,'wb').write(b)"
s=$(snap); out=$(./walt approve demo/ch1 "x" 2>&1); rc=$?; echo "$out" | sed 's/^/      /'
ok "8 an output changed on disk: refused, nothing touched" "[ $rc = 1 ] && grep -q 'output missing or changed: out/mix.wav' <<< \"\$out\" && [ \"\$(snap)\" = \"\$s\" ]"
./walt build demo/ch1 >/dev/null 2>&1; ok "8b rebuilt: mix.wav the same bytes, verify same" "cmp -s build/demo/ch1/out/mix.wav $T/mix.keep && ./walt verify demo >/dev/null"
python3 -c "import json;p='$ref';R=json.load(open(p));R['join']={'final/walt-demo.mp4':'0'*32};json.dump(R,open(p,'w'),indent=1)"
edit ch2 0 "TODO: the first line, changed for the test."; ./walt build demo/ch2 >/dev/null 2>&1; out=$(./walt approve demo/ch2 "Drugi deo izmenjen" 2>&1); rc=$?
ok "9 reference with a joined film: the history entry says the join was made with the old files" "[ $rc = 0 ] && python3 -c \"import json;R=json.load(open('$ref'));assert 'joined film' in R['history'][-1]['note']\""
python3 -c "import json;p='$ref';R=json.load(open(p));del R['join'];json.dump(R,open(p,'w'),indent=1)"
ok "10 walt check: verify row ok for an approved part" "./walt check demo/ch1 2>&1 | grep -qE 'verify +ok +8/8'"
ok "11 every part of the test episode: --dry 7/7 unchanged, verify same" "[ \$(./walt build demo/ch1 --dry | grep -c '] unchanged$') = 7 ] && [ \$(./walt build demo/ch2 --dry | grep -c '] unchanged$') = 7 ] && ./walt verify demo >/dev/null"
echo "$fails failed"; exit $((fails > 0))
