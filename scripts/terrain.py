import sys,json,struct,io,numpy as np,cv2,math
import tifffile
# --- hillshade basemap, reprojected to web mercator rows
d=open('/mnt/user-data/uploads/Downloads/melb_dem_1sec_tiles.bin','rb').read()
hl=struct.unpack('<I',d[:4])[0];idx=json.loads(d[4:4+hl]);o=4+hl
res=1/3600;minx,maxy=144.3,-37.15;W,H=7020,5040
dem=np.zeros((H,W),np.float32)
for t in idx:
    a=tifffile.imread(io.BytesIO(d[o:o+t['bytes']]));o+=t['bytes']
    c=round((t['minx']-minx)/res);r=round((maxy-t['maxy'])/res);dem[r:r+a.shape[0],c:c+a.shape[1]]=a
# crop
X0,X1,Y0,Y1=144.30,146.25,-38.53,-37.15
c0,c1=round((X0-minx)/res),round((X1-minx)/res);r0,r1=round((maxy-Y1)/res),round((maxy-Y0)/res)
z=dem[r0:r1,c0:c1]
f=3;z=cv2.resize(z,(z.shape[1]//f,z.shape[0]//f),interpolation=cv2.INTER_AREA)
h,w=z.shape
# mercator rows
def my(lat): return math.log(math.tan(math.pi/4+math.radians(lat)/2))
yt,yb=my(Y1),my(Y0);outH=round(h*(yt-yb)/math.radians(Y1-Y0))
lats=np.degrees(2*np.arctan(np.exp(yt-(np.arange(outH)+0.5)/outH*(yt-yb)))-math.pi/2)
rows=((Y1-lats)/(Y1-Y0)*h-0.5).astype(np.float32)
mapx=np.tile(np.arange(w,dtype=np.float32),(outH,1));mapy=np.repeat(rows[:,None],w,1)
z=cv2.remap(z,mapx,mapy,cv2.INTER_LINEAR)
h=outH
# hillshade
cell=f*30.0
gy,gx=np.gradient(z,cell)
gx*=1.6;gy*=1.6
az,alt=math.radians(315),math.radians(45)
slope=np.arctan(np.hypot(gx,gy));aspect=np.arctan2(-gx,gy)
hs=np.sin(alt)*np.cos(slope)+np.cos(alt)*np.sin(slope)*np.cos(az-aspect)
hs=np.clip(hs,0,1)
# hypsometric tint
stops=[(-5,(205,222,226)),(0.5,(205,222,226)),(1,(232,236,222)),(40,(226,232,206)),(120,(214,224,188)),(300,(196,208,170)),(600,(176,190,152)),(1000,(160,168,140)),(1300,(150,150,138))]
e=np.array([s[0] for s in stops],float);cols=np.array([s[1] for s in stops],float)
img=np.zeros((h,w,3),float)
for k in range(3): img[...,k]=np.interp(z,e,cols[:,k])
sea=z<=0.5
shade=0.55+0.6*hs
img=np.where(sea[...,None],img,np.clip(img*shade[...,None],0,255))
out=cv2.cvtColor(img.astype(np.uint8),cv2.COLOR_RGB2BGR)
cv2.imwrite('/home/claude/site/terrain.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,82])
json.dump(dict(bounds=[[Y0,X0],[Y1,X1]],w=w,h=h),open('/home/claude/site/terrain.json','w'))
print(w,h)
