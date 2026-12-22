import json
W=[[a,b.upper(),c,d] for a,b,c,d in json.load(open('words.json'))]
V={v['id']:v['text'].split() for v in json.load(open('capvoice.json'))}
cnt={}
for w in W:
    k=cnt.get(w[0],0); tok=V[w[0]][k]; cnt[w[0]]=k+1; assert tok.lower().strip('.,?:!')==w[1].lower(),(tok,w); w.append(tok[-1] in '.,?!')
def merge(seq,to):
    i=0
    while i<=len(W)-len(seq):
        if [w[1] for w in W[i:i+len(seq)]]==seq: W[i:i+len(seq)]=[[W[i][0],to,W[i][2],W[i+len(seq)-1][3],W[i+len(seq)-1][4]]]
        i+=1
# MERGES: e.g. merge(["NINETEEN","FORTY","EIGHT"],"1948") for numbers said in words
def capy(t): return 1500
KEY={"XX":"&H2BB5FF&","1969":"&H2BB5FF&","250":"&H2BB5FF&","CHRISTIAN":"&H2BB5FF&"}
T=lambda t:"%d:%02d:%05.2f"%(t//3600,t//60%60,t%60)
G=[];cur=[]
for i,w in enumerate(W):
    if cur and (cur[-1][0]!=w[0] or cur[-1][4] or len(cur)>=3 or sum(len(x[1])+1 for x in cur)+len(w[1])>14 or w[2]-cur[-1][3]>.35): G.append(cur);cur=[]
    cur.append(w)
G.append(cur); E=[]
for gi,g in enumerate(G):
    nxt=G[gi+1][0][2] if gi+1<len(G) else 1e9; end=min(g[-1][3]+.35,nxt)
    for k,w in enumerate(g):
        a=w[2]; b=g[k+1][2] if k+1<len(g) else end
        if b-a<.03: continue
        t=[]
        for j,x in enumerate(g):
            on=j==k; c="&H2EB5FF&" if on else "&HFFFFFF&"
            t.append((r"{\1c%s"%c)+((r"\fscx100\fscy100\t(0,70,\fscx108\fscy108)\t(70,150,\fscx103\fscy103)}") if on else r"\fscx100\fscy100}")+x[1])
        pop=r"{\an5\pos(540,%d)"%capy(g[0][2])+(r"\alpha&HA0&\t(0,110,\alpha&H00&)" if k==0 else "")+"}"
        E.append(f"Dialogue: 0,{T(a)},{T(b)},C,,0,0,0,,{pop}{' '.join(t)}")
open('caps.ass','w').write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Montserrat Black,118,&H00FFFFFF,&H00FFFFFF,&H00180E1C,&H64000000,0,0,0,0,100,100,2,0,1,11,5,5,30,30,30,1
Style: B,Montserrat Black,46,&H00FFFFFF,&H00FFFFFF,&H00180E1C,&H64000000,0,0,0,0,100,100,1,0,1,6,3,7,30,30,30,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+"\n".join(E)+"\n")
print(len(G),[" ".join(x[1] for x in g) for g in G])
