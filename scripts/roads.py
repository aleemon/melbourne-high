import gzip,json,os,numpy as np,math,collections
r=json.load(gzip.open('/mnt/user-data/uploads/Downloads/melb_vicmap_roads.json.gz'))
names=r['names']; L=r['lines']
os.makedirs('/home/claude/site/roads',exist_ok=True)
for f in os.listdir('/home/claude/site/roads'): os.remove('/home/claude/site/roads/'+f)
def nm(i):
    n=names[i] if i is not None and i>=0 else ''
    return '' if n in ('Unnamed','',None) else n
major=[];cells=collections.defaultdict(list)
segs=[]  # for nearest street
for cls,typ,ni,seal,a in L:
    if cls in (13,14) or len(a)<4: continue
    a=np.cumsum(np.array(a,dtype=np.int64).reshape(-1,2),axis=0)
    rec=[int(cls),1 if seal==2 else 0,nm(ni),a]
    if cls<=3: major.append(rec)
    else:
        x0,y0=a[0]/1e5
        key=(math.floor(x0*5),math.floor(y0*5)); cells[key].append(rec)
    if nm(ni): segs.append((a/1e5,nm(ni),cls))
def enc(recs):
    nl=[];ni={}
    out=[]
    for cls,uns,n,a in recs:
        if n not in ni: ni[n]=len(nl); nl.append(n)
        d=np.diff(np.vstack([[0,0],a]),axis=0).ravel().tolist()
        out.append([cls,uns,ni[n],d])
    return {'names':nl,'lines':out}
json.dump(enc(major),open('/home/claude/site/roads/major.json','w'),separators=(',',':'))
idx=[]
for (cx,cy),recs in cells.items():
    fn=f'c{cx}_{cy}.json'; json.dump(enc(recs),open('/home/claude/site/roads/'+fn,'w'),separators=(',',':'))
    idx.append([cx,cy,len(recs)])
json.dump(idx,open('/home/claude/site/roads/index.json','w'))
print('major',len(major),'cells',len(cells),'lines',sum(len(v) for v in cells.values()))
# nearest named street / path for each peak
P=np.array([[x[0],x[1]] for x,_,_ in [(s[0][0],0,0) for s in segs]])
A=[];B=[];N=[];C=[]
for pts,n,cls in segs:
    A.append(pts[:-1]);B.append(pts[1:]);N+= [n]*(len(pts)-1);C+=[cls]*(len(pts)-1)
A=np.vstack(A);B=np.vstack(B);N=np.array(N,dtype=object);C=np.array(C)
sub=json.load(open('/home/claude/site/suburbs.json'))
kx=111320*math.cos(math.radians(37.8));ky=110570
for s in sub:
    p=np.array([s['x'],s['y']])
    m=(np.minimum(A[:,0],B[:,0])<p[0]+0.02)&(np.maximum(A[:,0],B[:,0])>p[0]-0.02)&(np.minimum(A[:,1],B[:,1])<p[1]+0.02)&(np.maximum(A[:,1],B[:,1])>p[1]-0.02)
    res={}
    for kind,cm in (('road',C[m]<=8),('path',C[m]==9)):
        a=A[m][cm];b=B[m][cm];nn=N[m][cm]
        if len(a)==0: continue
        a2=(a-p)*[kx,ky];b2=(b-p)*[kx,ky];d=b2-a2
        t=np.clip(-(a2*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1)
        q=a2+d*t[:,None];dist=np.hypot(q[:,0],q[:,1]);k=int(np.argmin(dist))
        res[kind]=(nn[k],int(round(dist[k])))
    if 'road' in res: s['st'],s['sd']=res['road']
    if 'path' in res and res['path'][1]<res.get('road',('',1e9))[1]: s['pt'],s['pd']=res['path']
json.dump(sub,open('/home/claude/site/suburbs.json','w'),separators=(',',':'))
d=[s.get('sd',99999) for s in sub];print('road dist median',np.median(d),'p90',np.percentile(d,90),'max',max(d))
for s in sorted(sub,key=lambda s:-s.get('sd',0))[:5]: print(s['n'],s.get('st'),s.get('sd'),s.get('pt'),s.get('pd'))
