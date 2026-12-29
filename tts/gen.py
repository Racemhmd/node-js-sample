# usage: python3 gen.py <project_dir> [voice]   reads <project_dir>/script.json = [[id,text,pause_seconds,voice(optional),pitch(optional),speed(optional)],...]
import numpy as np,soundfile as sf,json,sys,os,onnxruntime as ort
from kokoro_onnx.tokenizer import Tokenizer
H=os.path.dirname(os.path.abspath(__file__)); D=sys.argv[1]; v=sys.argv[2] if len(sys.argv)>2 else "am_fenrir"; L=json.load(open(D+"/script.json"))
tk=Tokenizer(); S=ort.InferenceSession(H+"/m.onnx")
def say(t,v,sp):
    ids=tk.tokenize(tk.phonemize(t,"en-us")); V=np.fromfile(f"{H}/package/voices/{v}.bin",np.float32).reshape(-1,1,256)
    a=S.run(None,{"input_ids":np.array([[0,*ids,0]],np.int64),"style":V[len(ids)],"speed":np.array([sp],np.float32)})[0].ravel()
    k=np.where(abs(a)>.012)[0]; return a[max(0,k[0]-500):k[-1]+1800]
out=[np.zeros(1200)];t=.05;m=[]
for i,x,p,*o in L:
    a=say(x,o[0] if o else v,o[2] if len(o)>2 else 1.12); q=o[1] if len(o)>1 else 1
    if q!=1: a=np.interp(np.arange(0,len(a)-1,q),np.arange(len(a)),a).astype(np.float32); a=a/abs(a).max()*.8
    m.append(dict(id=i,text=x,t0=round(t,3),t1=round(t+len(a)/24000,3))); out+=[a,np.zeros(int(p*24000))]; t+=len(a)/24000+p
y=np.concatenate(out); y/=abs(y).max()/.9; sf.write(D+"/voice.wav",y,24000); json.dump(m,open(D+"/voice.json","w"),indent=0); json.dump(m,open(D+"/capvoice.json","w"),indent=0)
print("seconds",len(y)/24000,"-> TOTAL frames",round(len(y)/24000*30))
