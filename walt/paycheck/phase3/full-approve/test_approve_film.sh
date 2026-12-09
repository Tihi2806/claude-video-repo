#!/bin/bash
# walt approve <episode> for the joined film of a new episode (nalaz 1 of claude/waltkit-approve-new-episode-2026-12-09.md), tried on a test
# episode outside ~/walt. Copies the kit, the walt script, the models and syslibs of <walt root> into <test folder> (no links back), makes
# episode "demo" (ch1, ch2 in its join) with walt new and goes through every case; each step says PASS or FAIL. ~/walt is only read.
# usage: bash test_approve_film.sh <walt root> <test folder, must not exist>      e.g. bash test_approve_film.sh ~/mnt/walt /tmp/t
W="$1"; T="$2"; [ -d "$W/waltkit" ] && [ ! -e "$T" ] || { echo "usage: test_approve_film.sh <walt root> <new test folder>"; exit 2; }
mkdir -p "$T/episodes" && cp -r "$W/waltkit" "$W/models" "$T/" && cp "$W/walt" "$T/walt" && cp "$W/episodes/__init__.py" "$T/episodes/" || exit 2
cp -r "$W/syslibs" "$T/" 2>/dev/null; [ -e "$T/syslibs/root/usr/lib/aarch64-linux-gnu/libEGL.so.1" ] || [ ! -d "$W/syslibs" ] || exit 2   # syslibs has one dangling doc link
find "$T" -name __pycache__ -prune -exec rm -rf {} +
cd "$T" && export WALT_BUDGET="${WALT_BUDGET:-170}"; fails=0; t0=$(date +%s)
ok(){ if eval "$2"; then echo "PASS  $1"; else echo "FAIL  $1"; fails=$((fails + 1)); fi; }
env_=$(./walt py waltkit.env | python3 -c "import json,sys;print(json.load(sys.stdin)['name'])"); ref=episodes/demo/reference/$env_.json; F=build/demo/final
snap(){ md5sum $ref build/demo/ch1/build.json build/demo/ch2/build.json 2>/dev/null; }
show(){ echo "$1" | sed 's/^/      /'; }
try(){ s=$(snap); out=$(./walt approve demo "$1" 2>&1); rc=$?; show "$out"; }       # out, rc; s = the snapshot before
refused(){ [ $rc = 1 ] && grep -q "$1" <<< "$out" && grep -q "Nothing approved" <<< "$out" && [ "$(snap)" = "$s" ] && ! grep -q '"join"' $ref 2>/dev/null; }
pyj(){ python3 -c "import json;p='$1';J=json.load(open(p));$2;json.dump(J,open(p,'w'),indent=1)"; }

./walt new demo ch1 "Walt opens the demo" >/dev/null && ./walt new demo ch2 "Walt does the second thing" >/dev/null
pyj episodes/demo/episode.json "J['join']=[['Part one','ch1'],['Part two','ch2']]"
try "x"; ok "1 no reference: refused, nothing made" "refused 'not in episodes/demo/reference' && [ ! -e episodes/demo/reference ]"
./walt build demo/ch1 >/dev/null 2>&1 && ./walt build demo/ch2 >/dev/null 2>&1 && ./walt approve demo/ch1 "Prvi deo je ok" >/dev/null
try "x"; ok "2 ch2 built, not approved: refused (ch2 not in the reference)" "refused 'ch2 not in'"
./walt approve demo/ch2 "Drugi deo je ok" >/dev/null
try "x"; ok "3 both parts approved, not joined: refused (walt join would run: not joined)" "refused 'would run: not joined'"
./walt join demo > join1.txt 2>&1; ok "4 walt join: join.json keeps its inputs (pic and mix of both parts, code, env)" "python3 -c \"
import json;J=json.load(open('$F/join.json'));i=J['inputs']
assert {'ch1/out/pic.mp4','ch1/out/mix.wav','ch2/out/pic.mp4','ch2/out/mix.wav','waltkit/join.py','waltkit/checks/frames.py','env.ffmpeg','env:FPS'}<=set(i) and i['join']==[['Part one','ch1'],['Part two','ch2']] and None not in i.values()\""
cp $F/join.json join.keep; film=$(python3 -c "import json;print(json.load(open('$F/join.json'))['film'])"); fm=$(md5sum < $F/$film)
pyj $F/join.json "del J['inputs']"; try "x"; ok "5 join.json without inputs (an old join): refused" "refused 'no record of its inputs'"
cp join.keep $F/join.json; pyj $F/join.json "J['inputs']['ch2/out/mix.wav']='0'*32"; try "x"; ok "6 the sound of ch2 not what the film was joined from: refused" "refused 'inputs changed: ch2/out/mix.wav'"
cp join.keep $F/join.json; python3 -c "p='$F/$film';b=bytearray(open(p,'rb').read());b[-1]^=1;open(p,'wb').write(b)"
try "x"; ok "7 one byte of the film changed: refused" "refused 'output missing or changed: $film'"
./walt join demo > join2.txt 2>&1; ok "7b joined again: the same film bytes" "[ \"\$(md5sum < $F/$film)\" = '$fm' ]"
cp episodes/demo/ch1/script.json script.keep; pyj episodes/demo/ch1/script.json "J['cues'][1]['text']='TODO: the second line, changed but not built.'"
try "x"; ok "8 ch1 script changed, not built (files still as approved): refused (--dry would run)" "refused 'demo/ch1 \[voice\] would run'"
cp script.keep episodes/demo/ch1/script.json; ok "8b script back: --dry 7/7 unchanged" "[ \$(./walt build demo/ch1 --dry | grep -c '] unchanged$') = 7 ]"
pyj episodes/demo/ch2/script.json "J['cues'][0]['text']='TODO: the first line, changed for the test.'"; ./walt build demo/ch2 >/dev/null 2>&1
try "x"; ok "9a ch2 changed and built, not approved again: refused (verify)" "refused 'files not the same'"
./walt approve demo/ch2 "Drugi deo izmenjen, ok" >/dev/null
try "x"; ok "9b ch2 approved again, film joined from the old ch2: refused (walt join would run)" "refused 'inputs changed: ch2/out/mix.wav, ch2/out/pic.mp4'"
./walt join demo > join3.txt 2>&1; try "Ceo film je ok"
ok "10 joined again: the film goes into the reference (3 files = join.json, history null -> new, approval in the reference and both build.json)" "[ $rc = 0 ] && python3 -c \"
import json;R=json.load(open('$ref'));J=json.load(open('$F/join.json'));j=R['join'];h=R['history'][-1];a=R['approved'][-1]
files={'final/'+J['film']:J['md5'],'final/pic_all.mp4':J['pic_all'],'final/mix_all.wav':J['mix_all']}
assert {k:v for k,v in j.items() if k.startswith('final/')}==files and j['frames']==J['frames'] and j['starts']=={'ch1':0.0,'ch2':J['parts'][1]['start']}
assert h['changed']=={'join':{f:[None,m] for f,m in files.items()}} and h['sentence']=='Ceo film je ok' and a['what']=='demo' and a['md5']==files
for p in ('ch1','ch2'): assert json.load(open(f'build/demo/{p}/build.json'))['approved'][-1]==a\""
ok "11 walt verify demo: all the same, the film 3/3" "./walt verify demo | grep -q 'join    3/3 same' && ./walt verify demo >/dev/null"
out=$(./walt approve demo "Još jednom isto" --date "2026-12-09 21:00" 2>&1); rc=$?
ok "12 again (the reference has the film now): approval only, with the film's MD5 (not empty)" "[ $rc = 0 ] && python3 -c \"
import json;R=json.load(open('$ref'));a=R['approved'][-1];assert a['date']=='2026-12-09 21:00' and a['md5']=={k:v for k,v in R['join'].items() if k.startswith('final/')} and len(a['md5'])==3\""
ok "13 both parts: --dry 7/7 unchanged, walt check verify ok" "[ \$(./walt build demo/ch1 --dry | grep -c '] unchanged$') = 7 ] && [ \$(./walt build demo/ch2 --dry | grep -c '] unchanged$') = 7 ] && ./walt check demo/ch2 2>&1 | grep -qE 'verify +ok +8/8'"
echo "$fails failed, $(( $(date +%s) - t0 )) s"; exit $((fails > 0))
