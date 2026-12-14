import cv2,sys
c=cv2.VideoCapture(sys.argv[1]); i=0; bad=[]
while True:
    ok,f=c.read()
    if not ok: break
    for nm,e,n in (('L',f[:,:2],f[:,12:16]),('R',f[:,-2:],f[:,-16:-12]),('T',f[:2],f[12:16]),('B',f[-2:],f[-16:-12])):
        if e.mean()<n.mean()*0.45 and n.mean()>25: bad.append((round(i/30,2),nm))
    i+=1
print(i,'frames; dark edges:',bad)
