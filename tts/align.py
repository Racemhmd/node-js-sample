# usage: python3 align.py <project_dir>  (word times by pocketsphinx; prints 'oov' for words it does not know: respell or time by hand)
import sys
D=sys.argv[1]
import json,re,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from pocketsphinx import Decoder
y,_=sf.read(D+"/voice.wav"); m=json.load(open(D+"/voice.json")); W=[]
from pocketsphinx import get_model_path
for s in m:
    a=resample_poly(y[int(s["t0"]*24000):int(s["t1"]*24000)],2,3); a=(a/abs(a).max()*28000).astype(np.int16)
    t=re.sub(r"[^a-z' ]","",s["text"].lower().replace("'d just","'d just"))
    try:
        d=Decoder(lm=None,loglevel="FATAL"); 
        for w in t.split():
            if d.lookup_word(w) is None: print("oov",w)
        d.set_align_text(t); d.start_utt(); d.process_raw(a.tobytes(),full_utt=True); d.end_utt()
        for g in d.seg():
            if g.word[0] not in "<[": W.append([s["id"],re.sub(r"\(\d\)","",g.word),round(s["t0"]+g.start_frame/100,2),round(s["t0"]+g.end_frame/100,2)])
    except Exception as e: print("ERR",s["id"],e)
json.dump(W,open(D+"/words.json","w"))
for s in m: print(s["id"],s["t0"],s["t1"],"|"," ".join(f"{w[1]}@{w[2]}" for w in W if w[0]==s["id"]))
