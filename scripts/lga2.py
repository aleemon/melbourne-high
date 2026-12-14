import json,gzip,numpy as np,cv2,math
raw=json.load(open('/home/claude/data/lga_raw.json'))
r=json.load(gzip.open('/mnt/user-data/uploads/Downloads/melb_vicmap_roads.json.gz'))
names=r['names']
def simp(a,tol=0.0004):
    s=cv2.approxPolyDP(np.ascontiguousarray(np.array(a,np.float32)[:,None,:]),tol,True)[:,0,:]
    return s if len(s)>=3 else None
kx=111320*math.cos(math.radians(37.8));ky=110570
segsA=[];segsB=[];segN=[];segC=[]
for cls,typ,ni,seal,a in r['lines']:
    n=names[ni] if ni is not None and ni>=0 else ''
    if not n or n=='Unnamed' or cls>9 or len(a)<4: continue
    p=np.cumsum(np.array(a,np.int64).reshape(-1,2),axis=0)/1e5
    segsA.append(p[:-1]);segsB.append(p[1:]);segN+=[n]*(len(p)-1);segC+=[cls]*(len(p)-1)
A=np.vstack(segsA);B=np.vstack(segsB);N=np.array(segN,dtype=object);C=np.array(segC)
out=[]
for L in raw:
    rings=[]
    for poly in L['geom']:
        for ri,ring in enumerate(poly):
            s=simp(ring)
            if s is None: continue
            if abs(cv2.contourArea(s))<1e-6 and ri==0: continue
            rings.append([[round(float(x),5),round(float(y),5)] for x,y in s])
    p=np.array([L['x'],L['y']]);d={k:L[k] for k in ('c','n','e','lo','mean','a','x','y')};d['r']=rings
    m=(np.minimum(A[:,0],B[:,0])<p[0]+.03)&(np.maximum(A[:,0],B[:,0])>p[0]-.03)&(np.minimum(A[:,1],B[:,1])<p[1]+.03)&(np.maximum(A[:,1],B[:,1])>p[1]-.03)
    for kind,cm in (('road',C[m]<=8),('path',C[m]==9)):
        a=A[m][cm];b=B[m][cm];nn=N[m][cm]
        if not len(a): continue
        a2=(a-p)*[kx,ky];b2=(b-p)*[kx,ky];dd=b2-a2
        t=np.clip(-(a2*dd).sum(1)/np.maximum((dd*dd).sum(1),1e-9),0,1);q=a2+dd*t[:,None];dist=np.hypot(q[:,0],q[:,1]);k=int(np.argmin(dist))
        if kind=='road': d['st'],d['sd']=nn[k],int(round(dist[k]))
        elif dist[k]<d.get('sd',1e9): d['pt'],d['pd']=nn[k],int(round(dist[k]))
    out.append(d)
json.dump(out,open('/home/claude/site/councils.json','w'),separators=(',',':'))
for d in sorted(out,key=lambda d:-d['e']): print(d['n'],d['e'],d['y'],d['x'],d.get('st'),d.get('sd'),sum(len(r) for r in d['r']))
