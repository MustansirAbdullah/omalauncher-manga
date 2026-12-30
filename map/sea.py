# python sea.py : says anew which whole squares of map.bin are open water: each stretch between shores goes by what most of its shore says
import numpy as np,struct,math
from area import LAT,LON,SOUTH,NORTH,WEST,EAST
b=open("map.bin","rb").read();n=struct.unpack_from("<I",b,4)[0];D=np.dtype([("x","<i2"),("y","<i2"),("o","<u4"),("b","<u2"),("r","<u2"),("w","<u2")]);I=np.frombuffer(b,D,n,8);body=b[8+n*14:];end=np.r_[I["o"][1:],len(body)]
KX=111320*math.cos(math.radians(LAT));KY=110900;x0,x1=math.ceil((WEST-LON)*KX/500),math.floor((EAST-LON)*KX/500)-1;y0,y1=math.ceil((SOUTH-LAT)*KY/500),math.floor((NORTH-LAT)*KY/500)-1
K={(int(t["x"]),int(t["y"])):i for i,t in enumerate(I)};used=[k for k,i in K.items() if I["b"][i] or I["r"][i]]
want={(x+a,y+c) for x,y in used for a in range(-4,5) for c in range(-4,5) if x0<=x+a<=x1 and y0<=y+c<=y1}
sh={k:np.frombuffer(body,np.int8,1089,int(I["o"][i])).reshape(33,33) for k,i in K.items() if I["w"][i]==1}
edge={(1,0):lambda v:v[:,0],(-1,0):lambda v:v[:,-1],(0,1):lambda v:v[0],(0,-1):lambda v:v[-1]};seen=set();sea=set();big=[]
for s in want:
    if s in seen or s in sh: continue
    c=[s];seen.add(s);vote=0;i=0
    while i<len(c):
        x,y=c[i];i+=1
        for (a,e),f in edge.items():
            q=(x+a,y+e)
            if q in sh: vote+=int((f(sh[q])>0).sum())-int((f(sh[q])<0).sum())
            elif q in want and q not in seen: seen.add(q);c.append(q)
    if vote>0: sea|=set(c)
    if len(c)>2000: big.append((len(c),vote,c[0]))
print("big stretches (squares, votes for water, where)",big)
rows=[(k,i) for k,i in K.items() if I["w"][i]!=2 or I["b"][i] or I["r"][i]]+[(k,None) for k in sea if k not in K or not(I["b"][K[k]] or I["r"][K[k]])];rows.sort();out=bytearray();J=[]
for k,i in rows:
    J.append((k[0],k[1],len(out),0 if i is None else I["b"][i],0 if i is None else I["r"][i],1 if k in sh else 2 if k in sea else 0))
    if i is not None: out+=body[I["o"][i]:end[i]]
J=np.array(J,D);open("map.bin","wb").write(b"UAE2"+struct.pack("<I",len(J))+J.tobytes()+out);print("tiles",len(J),"none/shore/all water",np.bincount(J["w"]),"MB",round((8+len(J)*14+len(out))/1e6,1))
