import gzip,json,struct,io,math,numpy as np,cv2,tifffile
d=open('/mnt/user-data/uploads/Downloads/melb_dem_1sec_tiles.bin','rb').read()
hl=struct.unpack('<I',d[:4])[0];idx=json.loads(d[4:4+hl]);o=4+hl
res=1/3600;minx,maxy=144.3,-37.15;W,H=7020,5040;maxx,miny=minx+W*res,maxy-H*res
dem=np.zeros((H,W),np.float32)
for t in idx:
    a=tifffile.imread(io.BytesIO(d[o:o+t['bytes']]));o+=t['bytes']
    c=round((t['minx']-minx)/res);r=round((maxy-t['maxy'])/res);dem[r:r+a.shape[0],c:c+a.shape[1]]=a
def px(pts): return np.round(np.c_[(pts[:,0]-minx)/res-0.5,(maxy-pts[:,1])/res-0.5]*16).astype(np.int32)
def area(p): x,y=p[:,0],p[:,1]; return 0.5*np.sum(x*np.roll(y,-1)-np.roll(x,-1)*y)
ring=np.array(json.load(open('/home/claude/data/gmel.json')),float)
gm=np.zeros((H,W),np.uint8);cv2.fillPoly(gm,[px(ring)],1,shift=4)
fc=json.load(gzip.open('/mnt/user-data/uploads/Downloads/melb_lga_2026.geojson.gz'))
out=[]
for f in fc['features']:
    p=f['properties'];g=f['geometry']
    polys=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
    m=np.zeros((H,W),np.uint8)
    for poly in polys:
        rings=[np.array(r,float) for r in poly]
        cv2.fillPoly(m,[px(rings[0])],1,shift=4)
        for h in rings[1:]: cv2.fillPoly(m,[px(h)],0,shift=4)
    inside=m.sum()
    # share of LGA area inside DEM extent (approx via bbox of coords)
    allc=np.vstack([np.array(r) for poly in polys for r in poly])
    tot_area=p['AREA_ALBERS_SQKM']; dem_area=inside*(30.9*24.4)/1e6
    frac=gm[m.astype(bool)].mean() if inside else 0
    name=p['LGA_NAME_2026']
    if frac<0.5: 
        if frac>0.05: print('skip',name,round(frac,2))
        continue
    cover=dem_area/tot_area
    sub=np.where(m.astype(bool),dem,np.nan);k=np.nanargmax(sub);rr,cc=divmod(k,W)
    out.append(dict(c='L'+p['LGA_CODE_2026'],n=name.replace(' (Vic)',''),e=round(float(sub.flat[k]),1),lo=round(float(np.nanmin(sub)),1),mean=round(float(np.nanmean(sub)),1),
        a=round(tot_area,1),x=round(minx+(cc+.5)*res,6),y=round(maxy-(rr+.5)*res,6),cover=round(cover,3),frac=round(float(frac),3),
        ext=[float(allc[:,0].min()),float(allc[:,1].min()),float(allc[:,0].max()),float(allc[:,1].max())],geom=polys))
    print(name,out[-1]['e'],'gmel',round(frac,2),'dem cover',round(cover,3),out[-1]['ext'])
json.dump(out,open('/home/claude/data/lga_raw.json','w'))
print(len(out))
