# tiles(water polygons, coastlines, tiles in use, tile size) -> {tile: 33x33 i8 of how far inside the water, or True for all water}
import numpy as np,math
N=32;REACH=63.
def dist(P,A,B):
    # P (n,2), segments (m,2): distance, and which side (+ right of the segment) of the nearest one
    d=B-A;L=np.maximum((d**2).sum(1),1e-9);v=P[:,None]-A[None];t=np.clip((v*d).sum(2)/L,0,1);e=v-t[...,None]*d;D=np.sqrt((e**2).sum(2));cr=(d[:,1]*v[...,0]-d[:,0]*v[...,1])/np.sqrt(L)
    m=D.min(1);near=D<m[:,None]+.02;c=np.where(near,np.abs(cr),-1).argmax(1);return m,cr[np.arange(len(P)),c]
def tiles(wat,coast,used,TS):
    C=TS/N;segs={};cs={};fill={}
    def add(S,A,B):
        lo=np.minimum(A,B)-REACH;hi=np.maximum(A,B)+REACH;a=np.floor(lo/TS).astype(int);b=np.floor(hi/TS).astype(int)
        for i in range(len(A)):
            if max(b[i]-a[i])>60: continue
            for x in range(a[i,0],b[i,0]+1):
                for y in range(a[i,1],b[i,1]+1): S.setdefault((x,y),[]).append((A[i],B[i]))
    for rings in wat:
        E=[(r[:-1],r[1:]) for r in rings];A=np.concatenate([e[0] for e in E]);B=np.concatenate([e[1] for e in E]);add(segs,A,B)
        y0=math.ceil(min(r[:,1].min() for r in rings)/C);y1=math.floor(max(r[:,1].max() for r in rings)/C)
        for j in range(y0,y1+1):
            y=j*C;m=(A[:,1]>y)!=(B[:,1]>y)
            if not m.any(): continue
            xs=np.sort(A[m,0]+(y-A[m,1])*(B[m,0]-A[m,0])/(B[m,1]-A[m,1]))
            for a,b in zip(xs[::2],xs[1::2]):
                i0,i1=math.ceil(a/C),math.floor(b/C)
                if i1<i0: continue
                for ty in ((j//N,) if j%N else (j//N,j//N-1)):
                    for tx in range((i0-1)//N,i1//N+1):
                        u=max(0,i0-tx*N);v=min(N,i1-tx*N)
                        if v>=u: fill.setdefault((tx,ty),np.zeros((N+1,N+1),bool))[j-ty*N,u:v+1]=True
    for x,y,ok in coast:
        p=np.c_[x,y];k=ok[:-1]&ok[1:];add(cs,p[:-1][k],p[1:][k])
    out={};g=np.arange(N+1)*C;gx,gy=np.meshgrid(g,g);base=np.c_[gx.ravel(),gy.ravel()];sea={}
    for k in set(segs)|set(cs)|set(fill):
        P=base+np.array(k)*TS;w=np.full(len(P),-REACH)
        f=fill.get(k);s=segs.get(k);inn=f.ravel() if f is not None else np.zeros(len(P),bool)
        if s: d=dist(P,np.array([a for a,_ in s]),np.array([b for _,b in s]))[0];w=np.where(inn,d,-d)
        elif f is not None: w=np.where(inn,REACH,-REACH)
        c=cs.get(k)
        if c:
            d,side=dist(P,np.array([a for a,_ in c]),np.array([b for _,b in c]));v=np.where(side>0,d,-d);sea[k]=v.reshape(N+1,N+1);w=np.maximum(w,v)
        w=np.clip(w,-REACH,REACH)
        if (w>=REACH).all(): out[k]=True
        elif (w>-REACH).any() and (w>-8).any(): out[k]=np.round(w*2).astype(np.int8).reshape(N+1,N+1)
    # open sea: from shore tiles whose edge is all water, outwards, as far as anything on land can see
    want={(x+a,y+b) for x,y in used for a in range(-4,5) for b in range(-4,5)};todo=[]
    side=lambda v:{(1,0):v[:,-1],(-1,0):v[:,0],(0,1):v[-1],(0,-1):v[0]}
    for k,v in sea.items():
        for (a,b),e in side(v).items():
            n=(k[0]+a,k[1]+b)
            if n not in sea and (e>0).all(): todo.append(n)
    seen=set()
    while todo:
        k=todo.pop()
        if k in seen or k in sea or k not in want: continue
        seen.add(k);out[k]=True
        for a,b in((1,0),(-1,0),(0,1),(0,-1)): todo.append((k[0]+a,k[1]+b))
    return {k:v for k,v in out.items() if k in want}
