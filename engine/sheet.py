import sys,cv2,numpy as np
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);I=[]
for p in sys.argv[4:]:
    i=cv2.imread(p); i=cv2.resize(i,(w,w*16//9),interpolation=cv2.INTER_AREA); cv2.putText(i,p[-8:-4],(6,24),0,.7,(0,0,0),4);cv2.putText(i,p[-8:-4],(6,24),0,.7,(255,255,255),2);I.append(i)
while len(I)%c:I.append(np.zeros_like(I[0]))
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]))
