import struct
def read_dbf(path):
    with open(path,'rb') as f:
        d=f.read()
    n,hl,rl=struct.unpack('<IHH',d[4:12])
    fields=[];o=32
    while d[o]!=0x0D:
        name=d[o:o+11].split(b'\0')[0].decode();typ=chr(d[o+11]);ln=d[o+16]
        fields.append((name,typ,ln));o+=32
    recs=[]
    for i in range(n):
        r=d[hl+i*rl:hl+(i+1)*rl];p=1;rec={}
        for name,typ,ln in fields:
            v=r[p:p+ln].decode('utf-8','replace').strip();p+=ln
            rec[name]=v
        recs.append(rec)
    return fields,recs
def read_shp(path,keep=None):
    """returns list of (bbox, parts[list of list (x,y)]) or None"""
    import numpy as np
    with open(path,'rb') as f:
        d=f.read()
    o=100;out=[];i=0
    while o<len(d):
        num,cl=struct.unpack('>II',d[o:o+8]);o+=8
        st=struct.unpack('<i',d[o:o+4])[0]
        if st==0 or (keep is not None and i not in keep):
            out.append(None)
        else:
            bb=struct.unpack('<4d',d[o+4:o+36]);np_,npt=struct.unpack('<ii',d[o+36:o+44])
            parts=list(struct.unpack('<%di'%np_,d[o+44:o+44+4*np_]))+[npt]
            pts=np.frombuffer(d,dtype='<f8',count=2*npt,offset=o+44+4*np_).reshape(-1,2)
            out.append((bb,[pts[parts[k]:parts[k+1]] for k in range(np_)]))
        o+=cl*2;i+=1
    return out
