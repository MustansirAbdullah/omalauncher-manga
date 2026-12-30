# python pack.py : dl/area.osm.pbf (Geofabrik, OpenStreetMap, ODbL) -> map.bin, every building and road of the area in area.py in 500 m squares.
# map.bin: "UAE2", tiles u32, then per tile i16 ix, i16 iy, u32 offset, u16 buildings, u16 roads, u16 water (0 none, 1 shore, 2 all); then the tiles.
# shore: 33 x 33 i8, rows going north, how far inside the water (+) or outside (-) in 0.5 m, comes first in its tile.
# building: u16 height m, u16 floor-from m, u8 flags (1 height known), u8 corners, corners as i16 x,y in dm from the tile's corner. road: u8 class, u8 points, points alike.
import struct,zlib,math,sys,time
import numpy as np
from multiprocessing import Pool
from area import FILE as F,LAT,LON,SOUTH as LA0,NORTH as LA1,WEST as LO0,EAST as LO1
KY=110900.;KX=111320*math.cos(math.radians(LAT));TS=500.
def vi(b,p):
    r=s=0
    while 1:
        c=b[p];p+=1;r|=(c&127)<<s
        if c<128: return r,p
        s+=7
def fields(b,p=0,e=None):
    e=len(b) if e is None else e
    while p<e:
        k,p=vi(b,p);w=k&7;f=k>>3
        if w==0: v,p=vi(b,p);yield f,v
        elif w==2: n,p=vi(b,p);yield f,(p,p+n);p+=n
        elif w==5: yield f,0;p+=4
        else: yield f,0;p+=8
def packed(b,r):
    a=np.frombuffer(b,np.uint8,r[1]-r[0],r[0])
    if not len(a): return np.zeros(0,np.int64)
    end=np.nonzero(a<128)[0];st=np.r_[0,end[:-1]+1];pos=np.arange(len(a))-np.repeat(st,end-st+1)
    return np.add.reduceat((a&127).astype(np.uint64)<<(7*pos).astype(np.uint64),st).astype(np.uint64)
def zz(u): return (u>>np.uint64(1)).astype(np.int64)^-(u&np.uint64(1)).astype(np.int64)
def small(b,r):
    o=[];p=r[0]
    while p<r[1]: v,p=vi(b,p);o.append(v)
    return o
def blobs():
    o=[]
    with open(F,"rb") as f:
        while 1:
            h=f.read(4)
            if len(h)<4: return o
            hb=f.read(struct.unpack(">I",h)[0]);t=n=None
            for k,v in fields(hb):
                if k==1: t=hb[v[0]:v[1]]
                if k==3: n=v
            if t==b"OSMData": o.append((f.tell(),n))
            f.seek(n,1)
def load(a):
    with open(F,"rb") as f: f.seek(a[0]);b=f.read(a[1])
    for k,v in fields(b):
        if k==1: return b[v[0]:v[1]]
        if k==3: return zlib.decompress(b[v[0]:v[1]])
RC={"motorway":4,"trunk":4,"primary":3,"motorway_link":3,"trunk_link":3,"primary_link":2,"secondary":2,"secondary_link":2,"tertiary":2,"tertiary_link":1,"residential":1,"unclassified":1,"living_street":1,"service":0}
def num(s):
    s=s.strip().split(" ")[0].replace("m","").replace(",",".")
    try: return float(s)
    except ValueError: return None
def work(a):
    b=load(a);st=[];gr=[];g=100;la=lo=0
    for k,v in fields(b):
        if k==1: st=[b[x[0]:x[1]] for f,x in fields(b,*v) if f==1]
        elif k==2: gr.append(v)
        elif k==17: g=v
        elif k==19: la=v
        elif k==20: lo=v
    N=[];W=[];R=[];K={i:s.decode("utf8","replace") for i,s in enumerate(st) if s in(b"building",b"building:part",b"highway",b"height",b"building:levels",b"min_height",b"building:min_level",b"type",b"tunnel",b"area",b"natural",b"water",b"place",b"waterway")}
    for q in gr:
        for k,v in fields(b,*q):
            if k==2:
                d=dict(fields(b,*v))
                i=np.cumsum(zz(packed(b,d[1])));y=(np.cumsum(zz(packed(b,d[8])))*g+la)*1e-9;x=(np.cumsum(zz(packed(b,d[9])))*g+lo)*1e-9
                m=(y>LA0)&(y<LA1)&(x>LO0)&(x<LO1);N.append((i[m],((x[m]-LON)*KX).astype(np.float32),((y[m]-LAT)*KY).astype(np.float32)))
            elif k in(3,4):
                d={};
                for f,x in fields(b,*v): d[f]=x
                if 2 not in d and k==3:
                    if 8 in d: W.append((d[1],None,np.cumsum(zz(packed(b,d[8])))))
                    continue
                t={K[p]:st[u].decode("utf8","replace") for p,u in zip(small(b,d[2]),small(b,d[3])) if p in K} if 2 in d else {}
                if k==3:
                    if "building" in t or "building:part" in t or t.get("highway") in RC or t.get("natural") in("water","coastline") or t.get("waterway")=="riverbank": W.append((d[1],t,np.cumsum(zz(packed(b,d[8]))) if 8 in d else np.zeros(0,np.int64)))
                elif t.get("type")=="multipolygon" and ("building" in t or t.get("natural")=="water") and 9 in d:
                    ids=np.cumsum(zz(packed(b,d[9])));ro=small(b,d[8]);R.append((t,[int(i) for i,r in zip(ids,ro) if st[r] in(b"outer",b"")],[int(i) for i,r in zip(ids,ro) if st[r]==b"inner"]))
    if N: N=[tuple(np.concatenate([n[j] for n in N]) for j in range(3))]
    return N,W,R
def main():
    t0=time.time();B=blobs();print(len(B),"blocks",flush=True);N=[];W=[];R=[]
    with Pool() as p:
        for n,w,r in p.imap(work,B,4): N+=n;W+=w;R+=r
    I=np.concatenate([n[0] for n in N]);X=np.concatenate([n[1] for n in N]);Y=np.concatenate([n[2] for n in N]);o=np.argsort(I,kind="stable");I,X,Y=I[o],X[o],Y[o]
    print("points",len(I),"ways",len(W),"relations",len(R),round(time.time()-t0),"s",flush=True)
    def pts(ref):
        j=np.searchsorted(I,ref);j[j==len(I)]=0;ok=I[j]==ref;return X[j],Y[j],ok
    need={i:t for t,ids,_ in R if "building" in t for i in ids};bl=[];rd=[];wat=[];coast=[];byid={}
    wr=[(o,n) for t,o,n in R if t.get("natural")=="water"];wids={i for o,n in wr for i in o+n}
    def shape(t,x,y):
        x=x.astype(float);y=y.astype(float);u=x-x[0];v=y-y[0];ar=(np.dot(u[:-1],v[1:])-np.dot(u[1:],v[:-1]))/2 # from its own corner: far from the middle the numbers are too big otherwise
        if abs(ar)<14: return
        x,y=x[:-1],y[:-1]
        # corners that don't matter
        if len(x)>6:
            k=np.ones(len(x),bool)
            for i in range(len(x)):
                a=i-1
                while not k[a]: a-=1
                c=(i+1)%len(x);d=math.hypot(x[c]-x[a],y[c]-y[a]);h=abs((x[c]-x[a])*(y[a]-y[i])-(x[a]-x[i])*(y[c]-y[a]))/max(d,.01)
                if h<.35 and k.sum()>4: k[i]=False
            x,y=x[k],y[k]
        if len(x)>250: s=len(x)//250+1;x,y=x[::s],y[::s]
        h=num(t.get("height",""));l=num(t.get("building:levels",""));lo=num(t.get("min_height",""));ml=num(t.get("building:min_level",""))
        if h is None and l: h=l*3.6
        if h is not None and not 1<h<900: h=None
        bl.append([x,y,h,lo if lo is not None else (ml or 0)*3.6,abs(ar),t.get("building",""),"building:part" in t and "building" not in t,float(x.mean()),float(y.mean())])
    for i,t,ref in W:
        if len(ref)<2: continue
        rt=need.get(i);x,y,ok=pts(ref)
        if i in wids: byid[i]=ref
        if t and t.get("natural")=="coastline":
            if ok.sum()>1: coast.append((x.astype(float),y.astype(float),ok))
        elif t and (t.get("natural")=="water" or t.get("waterway")=="riverbank") and ok.all() and ref[0]==ref[-1] and len(ref)>3 and i not in wids: wat.append([np.c_[x.astype(float),y.astype(float)]])
        if t and t.get("highway") in RC and "building" not in t:
            if not ok.any() or t.get("tunnel")=="yes" or t.get("area")=="yes": continue
            if ok.all(): rd.append((RC[t["highway"]],x,y))
        elif ok.all() and ref[0]==ref[-1] and len(ref)>3:
            if t and ("building" in t or "building:part" in t): shape(t,x,y)
            elif rt and "building" in rt: shape(rt,x,y)
    print("buildings",len(bl),"roads",len(rd),round(time.time()-t0),"s",flush=True)
    C=np.array([[b[7],b[8],b[2] or 0,b[6],b[3]] for b in bl]);G={}
    for i,(cx,cy) in enumerate(C[:,:2]): G.setdefault((int(cx//130),int(cy//130)),[]).append(i)
    rng=np.random.default_rng(7);U=rng.random(len(bl));drop=set()
    def inside(px,py,x,y):
        c=False;j=len(x)-1
        for i in range(len(x)):
            if (y[i]>py)!=(y[j]>py) and px<(x[j]-x[i])*(py-y[i])/(y[j]-y[i])+x[i]: c=not c
            j=i
        return c
    for i in np.nonzero(C[:,3]>0)[0]:
        if bl[i][2] is None: drop.add(i);continue
        a,b=int(C[i,0]//130),int(C[i,1]//130)
        for u in(-1,0,1):
            for v in(-1,0,1):
                for j in G.get((a+u,b+v),()):
                    if not bl[j][6] and j not in drop and inside(C[i,0],C[i,1],bl[j][0],bl[j][1]): drop.add(j)
    for o,n in wr:
        rings=[];left=[byid[i] for i in o+n if i in byid]
        while left:
            c=left.pop()
            while c[0]!=c[-1]:
                for j,w in enumerate(left):
                    if w[0]==c[-1]: c=np.r_[c,w[1:]];left.pop(j);break
                    if w[-1]==c[-1]: c=np.r_[c,w[::-1][1:]];left.pop(j);break
                else: break
            if c[0]==c[-1] and len(c)>3:
                x,y,ok=pts(c)
                if ok.all(): rings.append(np.c_[x.astype(float),y.astype(float)])
        if rings: wat.append(rings)
    known=0;T={}
    for i,b in enumerate(bl):
        if i in drop: continue
        fl=1
        if b[2] is None:
            fl=0;A=b[4];u=U[i];k=b[5]
            h=3+2*u if A<45 else 6.5+3*u if A<450 else 8+7*u
            if k in("apartments","hotel"): h=15+14*u
            elif k in("warehouse","industrial"): h=8+4*u
            elif k in("roof","carport","garage","shed","hut","tent"): h=4
            elif 260<A<6000 and k not in("house","villa","detached","mosque"):
                a,c=int(b[7]//130),int(b[8]//130);n=[C[j,2] for p in(-2,-1,0,1,2) for q in(-2,-1,0,1,2) for j in G.get((a+p,c+q),()) if C[j,2]>0 and C[j,4]<20]
                if len(n)>=3 and np.median(n)>14: h=max(h,np.quantile(n,.35+.45*u)*(.8+.3*u))
            b[2]=h
        else: known+=1
        T.setdefault((math.floor(b[7]/TS),math.floor(b[8]/TS)),[[],[]])[0].append((b,fl))
    for c,x,y in rd:
        k=None;run=[]
        for i in range(len(x)-1):
            q=(math.floor((x[i]+x[i+1])/2/TS),math.floor((y[i]+y[i+1])/2/TS))
            if q!=k or len(run)>200:
                if len(run)>1: T.setdefault(k,[[],[]])[1].append((c,run))
                run=[(x[i],y[i])];k=q
            run.append((x[i+1],y[i+1]))
        if len(run)>1: T.setdefault(k,[[],[]])[1].append((c,run))
    import water;wt=water.tiles(wat,coast,set(T),TS);print('water shapes',len(wat),'coast pieces',len(coast),'shore tiles',sum(v is not True for v in wt.values()),'open water tiles',sum(v is True for v in wt.values()),round(time.time()-t0),'s',flush=True)
    for k in wt: T.setdefault(k,[[],[]])
    body=bytearray();idx=[];sb=sr=0
    dm=lambda v,o:max(-32768,min(32767,round((float(v)-o)*10)))
    for (ix,iy),(bs,rs) in sorted(T.items()):
        o=len(body);ox,oy=ix*TS,iy*TS;q=wt.get((ix,iy))
        if q is not None and q is not True: body+=q.tobytes()
        for b,fl in bs:
            body+=struct.pack("<HHBB",round(b[2]),round(max(0,b[3])),fl,len(b[0]));body+=struct.pack("<%dh"%(2*len(b[0])),*[w for x,y in zip(b[0],b[1]) for w in(dm(x,ox),dm(y,oy))])
        sb+=len(body)-o;o2=len(body)
        for c,p in rs: body+=struct.pack("<BB",c,len(p))+struct.pack("<%dh"%(2*len(p)),*[w for x,y in p for w in(dm(x,ox),dm(y,oy))])
        sr+=len(body)-o2;idx.append((ix,iy,o,len(bs),len(rs),0 if q is None else 2 if q is True else 1))
    h=b"UAE2"+struct.pack("<I",len(idx))+b"".join(struct.pack("<hhIHHH",*i) for i in idx);open("map.bin","wb").write(h+body)
    print("tiles",len(idx),"buildings",sum(i[3] for i in idx),"height known",known,"road pieces",sum(i[4] for i in idx));print("MB: buildings %.1f roads %.1f all %.1f, squeezed %.1f"%(sb/1e6,sr/1e6,(len(h)+len(body))/1e6,len(zlib.compress(h+body,6))/1e6),round(time.time()-t0),"s")
if __name__=="__main__": main()
