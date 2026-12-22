# usage: python3 make_data.py <project_dir>  -> data.js (lip-sync + word times), total.json, sets TOTAL in base.js
import json,re,sys,soundfile as sf,numpy as np
D=sys.argv[1]; y,sr=sf.read(D+'/voice.wav'); n=round(len(y)/sr*30)+15; e=[]
for k in range(n+10):
    a=int(k/30*sr); e.append(float(np.sqrt((y[max(0,a-300):a+700]**2).mean()+1e-12)) if a<len(y) else 0)
e=np.array(e); e/=np.percentile(e,96); W=json.load(open(D+'/words.json')); V={v['id']:[v['t0'],v['t1']] for v in json.load(open(D+'/voice.json'))}
open(D+'/data.js','w').write('const VOX=%s,VO=%s,WD=%s;'%(json.dumps([round(min(1,x),3) for x in e]),json.dumps(V),json.dumps(W))); json.dump(n,open(D+'/total.json','w'))
b=open(D+'/base.js').read(); open(D+'/base.js','w').write(re.sub(r'TOTAL=\d+','TOTAL=%d'%n,b,1)); print('TOTAL',n)
