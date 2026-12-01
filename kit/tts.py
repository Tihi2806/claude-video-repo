"""Voice for a chat-kit film. usage (in the film folder): python3 $KIT/tts.py script.json
script.json = [["s1", "sentence"], ...]; figures are spelled as words. Writes voice_raw.wav + cues_raw.json (cue and word times).
Locked settings: VOICE=am_echo, SPEED=1.2, 0.05 s lead-in, 0.05 s between sentences, 0.7 s tail, MINSIL=0.08. Then run fit.py."""
import json, numpy as np, soundfile as sf, re, sys, os
from kokoro_onnx import Kokoro
_here = os.path.dirname(os.path.abspath(__file__))
KD = next((d for d in (os.environ.get("KOKORO_DIR", ""), os.path.join(_here, "kokoro"), "/home/claude/kokoro", "/home/claude/bbd/kokoro") if d and os.path.exists(os.path.join(d, "kokoro-v1.0.onnx"))), None)
if KD is None: raise SystemExit("Kokoro model files not found; see README (ask the CEO before the 350 MB download)")
k = Kokoro(os.path.join(KD, "kokoro-v1.0.onnx"), os.path.join(KD, "voices-v1.0.bin"))
SPEED=float(os.environ.get("SPEED","1.2"))
STYLE=k.get_voice_style(os.environ.get("VOICE","am_echo"))
LINES = [tuple(x) for x in json.load(open(sys.argv[1] if len(sys.argv) > 1 else "script.json"))]
SR=24000; GAP=int(0.05*SR); LEAD=int(0.05*SR)
out=[np.zeros(LEAD,np.float32)]; t=LEAD; cues=[]
def phon_len(w):
    try: return max(1,len(k.tokenizer.phonemize(w)))
    except Exception: return max(1,len(w))
for sid,text in LINES:
    a,sr=k.create(text,voice=STYLE,speed=SPEED,lang="en-us"); assert sr==SR
    a=a.astype(np.float32)
    env=np.abs(a); win=int(0.01*SR); e=np.convolve(env,np.ones(win)/win,'same'); thr=0.02*e.max()
    idx=np.where(e>thr)[0]; a=a[max(0,idx[0]-int(.02*SR)):idx[-1]+int(.05*SR)]; e=e[max(0,idx[0]-int(.02*SR)):idx[-1]+int(.05*SR)]
    # silences >= 110 ms inside
    quiet=e<thr; sil=[]; i=0
    while i<len(quiet):
        if quiet[i]:
            j=i
            while j<len(quiet) and quiet[j]: j+=1
            if j-i>=int(float(os.environ.get("MINSIL","0.08"))*SR) and i>int(.05*SR) and j<len(quiet)-int(.05*SR): sil.append((i,j))
            i=j
        else: i+=1
    words=text.split()
    # segments by punctuation
    segs=[[]]
    for w in words:
        segs[-1].append(w)
        if re.search(r"[,.:?!]$",w): segs.append([])
    segs=[s for s in segs if s]
    if len(sil)>len(segs)-1: sil=sorted(sorted(sil,key=lambda s:s[0]-s[1])[:len(segs)-1])
    bounds=[]
    if 0<len(sil)<=len(segs)-1:
        import itertools
        voiced=[]; st=0
        for (i,j) in sil: voiced.append(i-st); st=j
        voiced.append(len(a)-st); tv=sum(voiced)
        best=None
        for keep in itertools.combinations(range(len(segs)-1),len(sil)):
            merged=[]; cur=[]
            for i,sg in enumerate(segs):
                cur=cur+sg
                if i in keep: merged.append(cur); cur=[]
            merged.append(cur)
            ph=[sum(phon_len(w) for w in m) for m in merged]; tp=sum(ph)
            cost=sum((v/tv-p/tp)**2 for v,p in zip(voiced,ph))
            if best is None or cost<best[0]: best=(cost,merged)
        segs=best[1]
    if len(sil)==len(segs)-1:
        st=0
        for (i,j) in sil: bounds.append((st,i)); st=j
        bounds.append((st,len(a)))
    else:
        tot=sum(sum(phon_len(w) for w in s) for s in segs); st=0
        for s in segs:
            n=int(len(a)*sum(phon_len(w) for w in s)/tot); bounds.append((st,st+n)); st+=n
    ws=[]
    for s,(b0,b1) in zip(segs,bounds):
        L=[phon_len(w) for w in s]; c=b0
        for w,l in zip(s,L):
            d=(b1-b0)*l/sum(L); ws.append({"text":w,"start":round((t+c)/SR,3),"end":round((t+c+d)/SR,3)}); c+=d
    cues.append({"id":sid,"text":text,"start":round(t/SR,3),"end":round((t+len(a))/SR,3),"words":ws,"matched":len(sil)==len(segs)-1})
    out.append(a); out.append(np.zeros(GAP,np.float32)); t+=len(a)+GAP
out.append(np.zeros(int(0.7*SR),np.float32))
au=np.concatenate(out); sf.write("voice_raw.wav",au,SR)
json.dump({"duration":len(au)/SR,"cues":cues},open("cues_raw.json","w"),indent=1)
print("total",round(len(au)/SR,2))
for c in cues: print(c["id"],c["start"],c["end"],c["matched"])

W=[w for c in cues for w in c["words"]]; span=cues[-1]["end"]-cues[0]["start"]
print("words",len(W),"span %.2f"%span,"-> %.2f words/s"%(len(W)/span),"| unmatched cues:",[c["id"] for c in cues if not c["matched"]])
