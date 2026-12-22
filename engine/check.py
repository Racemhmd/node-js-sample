import cv2,numpy as np
c=cv2.VideoCapture(__import__('sys').argv[1]);n=0;p=None;fr=[];dk=[];I=[]
while 1:
    ok,f=c.read()
    if not ok:break
    s=cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA)
    if p is not None and np.abs(s.astype(int)-p).mean()<.05: fr.append(n)
    if s.mean()<15: dk.append(n)
    if n%36==20:
        q=cv2.resize(f,(198,352),interpolation=cv2.INTER_AREA);cv2.putText(q,str(n),(4,16),0,.5,(255,255,255),1);I.append(q)
    p=s.astype(int);n+=1
print(n,'frozen',fr,'dark',dk)
while len(I)%10:I.append(np.zeros_like(I[0]))
cv2.imwrite('ov.jpg',np.vstack([np.hstack(I[k:k+10]) for k in range(0,len(I),10)]))
