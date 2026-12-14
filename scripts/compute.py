import sys, json, struct, io, numpy as np, cv2
sys.path.insert(0,'/home/claude/scripts')
from shp import read_dbf, read_shp
DEM_BIN, GCC_DIR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
# --- DEM mosaic
d=open(DEM_BIN,'rb').read()
hl=struct.unpack('<I',d[:4])[0]; idx=json.loads(d[4:4+hl]); o=4+hl
def dec(b):
    try:
        import tifffile; return tifffile.imread(io.BytesIO(b))
    except Exception as e:
        from PIL import Image; return np.array(Image.open(io.BytesIO(b)))
tiles=[]
for t in idx:
    a=dec(d[o:o+t['bytes']]).astype(np.float32); o+=t['bytes']; tiles.append((t,a))
minx=min(t['minx'] for t,_ in tiles); maxy=max(t['maxy'] for t,_ in tiles)
maxx=max(t['maxx'] for t,_ in tiles); miny=min(t['miny'] for t,_ in tiles)
res=1/3600; W=round((maxx-minx)/res); H=round((maxy-miny)/res)
dem=np.full((H,W),np.nan,np.float32)
for t,a in tiles:
    c=round((t['minx']-minx)/res); r=round((maxy-t['maxy'])/res); dem[r:r+a.shape[0],c:c+a.shape[1]]=a
dem[(dem<-1000)|(dem>3000)]=np.nan
print('DEM',dem.shape,np.nanmin(dem),np.nanmax(dem),'nan',np.isnan(dem).mean())
def ring_px(pts):
    return np.round(np.c_[(pts[:,0]-minx)/res-0.5,(maxy-pts[:,1])/res-0.5]*16).astype(np.int32)
def area(p): x,y=p[:,0],p[:,1]; return 0.5*np.sum(x*np.roll(y,-1)-np.roll(x,-1)*y)
def mask_for(parts,r0,r1,c0,c1):
    m=np.zeros((r1-r0,c1-c0),np.uint8)
    outers=[p for p in parts if area(p)<0]; holes=[p for p in parts if area(p)>=0]  # shapefile outer = clockwise (neg area in xy)
    off=np.array([c0,r0])*16
    if outers: cv2.fillPoly(m,[ring_px(p)-off for p in outers],1,lineType=cv2.LINE_8,shift=4)
    if holes: cv2.fillPoly(m,[ring_px(p)-off for p in holes],0,lineType=cv2.LINE_8,shift=4)
    return m
def window(bb):
    c0=max(0,int((bb[0]-minx)/res)-2); c1=min(W,int((bb[2]-minx)/res)+3)
    r0=max(0,int((maxy-bb[3])/res)-2); r1=min(H,int((maxy-bb[1])/res)+3)
    return r0,r1,c0,c1
# --- Greater Melbourne mask
ring=np.array(json.load(open(GCC_DIR)),float)
gm=np.zeros((H,W),np.uint8); cv2.fillPoly(gm,[ring_px(ring)],1,shift=4)
# --- suburbs
fl,recs=read_dbf('/home/claude/data/sal/SAL_2026_AUST_GDA2020.dbf')
vic={i for i,r in enumerate(recs) if r['STE_CODE26']=='2'}
geoms=read_shp('/home/claude/data/sal/SAL_2026_AUST_GDA2020.shp',keep=vic)
out=[]
for i in sorted(vic):
    g=geoms[i]
    if g is None: continue
    bb,parts=g
    if bb[2]<minx or bb[0]>maxx or bb[3]<miny or bb[1]>maxy: continue
    r0,r1,c0,c1=window(bb)
    if r1<=r0 or c1<=c0: continue
    m=mask_for(parts,r0,r1,c0,c1).astype(bool)
    if m.sum()==0: continue
    frac=gm[r0:r1,c0:c1][m].mean()
    if frac<0.5: continue
    if bb[0]<minx or bb[2]>maxx or bb[1]<miny or bb[3]>maxy: print('WARN clipped',recs[i]['SAL_NAME26'])
    sub=np.where(m,dem[r0:r1,c0:c1],np.nan)
    if np.all(np.isnan(sub)): continue
    k=np.nanargmax(sub); rr,cc=divmod(k,sub.shape[1])
    lon=minx+(c0+cc+0.5)*res; lat=maxy-(r0+rr+0.5)*res
    out.append(dict(code=recs[i]['SAL_CODE26'],name=recs[i]['SAL_NAME26'],area=float(recs[i]['AREASQKM26']),
        elev=round(float(sub.flat[k]),1),lon=round(lon,6),lat=round(lat,6),
        min=round(float(np.nanmin(sub)),1),mean=round(float(np.nanmean(sub)),1),px=int(m.sum()),idx=i))
json.dump(out,open(OUT,'w'))
print(len(out),'suburbs')
