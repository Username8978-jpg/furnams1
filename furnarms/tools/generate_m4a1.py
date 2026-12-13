import numpy as np, math, os, shutil
from PIL import Image, ImageDraw

OUT="/home/claude/furnarms/src/main/resources/assets/furnarms"
os.makedirs(f"{OUT}/models/item",exist_ok=True); os.makedirs(f"{OUT}/textures/items",exist_ok=True)

# ---------------- texture atlas 4x4 cells (64px) ----------------
rng=np.random.default_rng(7)
N=256; tex=np.zeros((N,N,3),np.float32)
def cell(i): c,r=i%4,i//4; return c*64,r*64
def fill(i,base,noise,fn=None):
    x0,y0=cell(i)
    a=np.zeros((64,64,3),np.float32)+np.array(base,np.float32)
    a+=rng.normal(0,noise,(64,64,1))
    if fn: a=fn(a)
    tex[y0:y0+64,x0:x0+64]=a
def scratches(a):
    for _ in range(14):
        x=rng.integers(0,64);y=rng.integers(0,64);l=rng.integers(6,22)
        for k in range(l):
            if x+k<64: a[y,x+k]+=28
    return a
def brushed(a):
    a+=rng.normal(0,5,(64,1,3)); return a
def grid(a):
    a[::8,:]-=14; a[:,::8]-=14; a[1::8,:]+=8; a[:,1::8]+=8; return a
def lens(a):
    a[:]=(18,34,52); yy,xx=np.mgrid[0:64,0:64]; d=(xx-32)**2+(yy-32)**2
    a[d<9]=(220,30,30); a[(d>=9)&(d<30)]=(90,20,20); a[:2]=(60,70,80); a[-2:]=(60,70,80); return a
def edge(a): return a
fill(0,(30,30,33),5)                      # polymer
fill(1,(55,57,61),4,scratches)            # receiver
fill(2,(105,108,114),3,brushed)           # steel
fill(3,(38,39,42),3,grid)                 # magazine
fill(4,(0,0,0),0,lens)                    # lens
fill(5,(18,18,20),3)                      # dark rubber
tex=np.clip(tex,0,255).astype(np.uint8)
img=Image.fromarray(tex,"RGB"); img.save(f"{OUT}/textures/items/m4a1.png")

# ---------------- mesh helpers ----------------
def nrm(v): v=np.array(v,float); l=np.linalg.norm(v); return v/l if l>0 else v
class Part:
    def __init__(s): s.faces=[]   # (pts, normals, zone)
    def add(s,pts,zone,center,normals=None):
        pts=[np.array(p,float) for p in pts]
        n=nrm(np.cross(pts[1]-pts[0],pts[2]-pts[0]))
        if len(pts)==4 and np.linalg.norm(n)==0: n=nrm(np.cross(pts[2]-pts[0],pts[3]-pts[0]))
        if normals is None:
            cen=sum(pts)/len(pts)
            if np.dot(n,cen-center)<0: pts=pts[::-1]; n=-n
            normals=[n]*len(pts)
        else:
            normals=[nrm(x) for x in normals]
            if np.dot(n,sum(normals))<0: pts=pts[::-1]; normals=normals[::-1]
        s.faces.append((pts,normals,zone))
    def rotz(s,deg,pivot):
        a=math.radians(deg); c,sn=math.cos(a),math.sin(a); p=np.array(pivot,float)
        def r(v,pt=True):
            w=v-p if pt else v
            o=np.array([w[0]*c-w[1]*sn,w[0]*sn+w[1]*c,w[2]])
            return o+p if pt else o
        s.faces=[([r(q) for q in pts],[r(n,False) for n in ns],z) for pts,ns,z in s.faces]
        return s

def box(x1,x2,y1,y2,z1,z2,zone):
    P=Part(); c=((x1+x2)/2,(y1+y2)/2,(z1+z2)/2)
    for q in [[(x2,y1,z1),(x2,y2,z1),(x2,y2,z2),(x2,y1,z2)],[(x1,y1,z1),(x1,y1,z2),(x1,y2,z2),(x1,y2,z1)],
              [(x1,y2,z1),(x1,y2,z2),(x2,y2,z2),(x2,y2,z1)],[(x1,y1,z1),(x2,y1,z1),(x2,y1,z2),(x1,y1,z2)],
              [(x1,y1,z2),(x2,y1,z2),(x2,y2,z2),(x1,y2,z2)],[(x1,y1,z1),(x1,y2,z1),(x2,y2,z1),(x2,y1,z1)]]:
        P.add(q,zone,c)
    return P

def loft(x1,A,x2,B,zone):
    (a0,a1,az),(b0,b1,bz)=A,B; P=Part(); c=((x1+x2)/2,(a0+a1+b0+b1)/4,0)
    a=[(x1,a0,-az),(x1,a0,az),(x1,a1,az),(x1,a1,-az)]; b=[(x2,b0,-bz),(x2,b0,bz),(x2,b1,bz),(x2,b1,-bz)]
    P.add(a,zone,c);P.add(b,zone,c)
    for i in range(4): P.add([a[i],a[(i+1)%4],b[(i+1)%4],b[i]],zone,c)
    return P

def cyl(x1,x2,cy,cz,r1,r2,zone,seg=14):
    P=Part(); c=((x1+x2)/2,cy,cz)
    ang=[2*math.pi*i/seg for i in range(seg)]
    for i in range(seg):
        a,b=ang[i],ang[(i+1)%seg]
        pa1=(x1,cy+r1*math.cos(a),cz+r1*math.sin(a)); pb1=(x1,cy+r1*math.cos(b),cz+r1*math.sin(b))
        pa2=(x2,cy+r2*math.cos(a),cz+r2*math.sin(a)); pb2=(x2,cy+r2*math.cos(b),cz+r2*math.sin(b))
        na=(0,math.cos(a),math.sin(a)); nb=(0,math.cos(b),math.sin(b))
        P.add([pa1,pb1,pb2,pa2],zone,c,[na,nb,nb,na])
        P.add([(x1,cy,cz),pb1,pa1],zone,c,[(-1,0,0)]*3)
        P.add([(x2,cy,cz),pa2,pb2],zone,c,[(1,0,0)]*3)
    return P

parts=[]
Y=0.130   # ось ствола
# приклад + буферная трубка
parts.append(loft(0.00,(0.040,0.140,0.020),0.17,(0.070,0.125,0.017),0))
parts.append(box(-0.008,0.002,0.038,0.142,-0.021,0.021,5))            # затыльник
parts.append(cyl(0.17,0.27,0.103,0.0,0.017,0.017,1))
# ресиверы
parts.append(box(0.22,0.48,0.115,0.160,-0.0165,0.0165,1))             # верхний
parts.append(box(0.22,0.42,0.080,0.115,-0.0165,0.0165,1))             # нижний
parts.append(box(0.295,0.375,0.040,0.080,-0.0165,0.0165,1))           # шахта магазина
# планка Пикатинни + зубцы
parts.append(box(0.22,0.58,0.160,0.166,-0.0105,0.0105,1))
for i in range(15):
    x=0.225+i*0.0235
    parts.append(box(x,x+0.0125,0.166,0.171,-0.0105,0.0105,1))
# рукоять затвора
parts.append(box(0.222,0.262,0.171,0.180,-0.009,0.009,2))
parts.append(box(0.222,0.234,0.166,0.186,-0.012,0.012,2))
# оптика
parts.append(box(0.31,0.36,0.171,0.182,-0.013,0.013,1))
parts.append(box(0.30,0.375,0.182,0.215,-0.0165,0.0165,0))
parts.append(box(0.3745,0.3775,0.185,0.212,-0.0135,0.0135,4))         # линза
parts.append(box(0.2995,0.3015,0.185,0.212,-0.0135,0.0135,4))
# окно выброса, фиксатор затвора
parts.append(box(0.335,0.405,0.132,0.152,0.0165,0.0185,5))
parts.append(box(0.404,0.412,0.128,0.150,0.0165,0.0195,2))
parts.append(box(0.36,0.372,0.088,0.100,0.0165,0.0195,2))             # защёлка магазина
# переводчик огня
parts.append(box(0.255,0.275,0.098,0.108,0.0165,0.0190,2))
# цевьё (круглое) с термощитками
parts.append(cyl(0.48,0.72,Y,0.0,0.027,0.027,0,seg=12))
for x in (0.50,0.545,0.59,0.635,0.68):
    parts.append(cyl(x,x+0.006,Y,0.0,0.0295,0.0295,5,seg=12))
parts.append(cyl(0.47,0.485,Y,0.0,0.0295,0.0295,2,seg=12))             # дельта-кольцо
# газоблок и мушка
parts.append(box(0.715,0.745,Y-0.014,Y+0.014,-0.014,0.014,2))
parts.append(box(0.724,0.736,Y+0.014,Y+0.056,-0.003,0.003,2))
# ствол и пламегаситель
parts.append(cyl(0.72,0.84,Y,0.0,0.0085,0.0085,2))
parts.append(cyl(0.80,0.84,Y,0.0,0.0125,0.0125,2))
parts.append(cyl(0.84,0.905,Y,0.0,0.0115,0.0115,5))
parts.append(cyl(0.905,0.912,Y,0.0,0.0125,0.0125,2))
# рукоятка
parts.append(box(0.245,0.283,0.018,0.082,-0.0155,0.0155,0).rotz(-18,(0.264,0.082,0)))
# спусковая скоба и крючок
parts.append(box(0.282,0.330,0.060,0.066,-0.004,0.004,1))
parts.append(box(0.324,0.330,0.060,0.084,-0.004,0.004,1))
parts.append(box(0.296,0.302,0.066,0.082,-0.0025,0.0025,2).rotz(10,(0.299,0.082,0)))
# магазин (слегка загнутый)
parts.append(box(0.298,0.372,0.000,0.040,-0.0125,0.0125,3).rotz(7,(0.335,0.040,0)))
parts.append(box(0.298,0.372,-0.034,0.002,-0.0125,0.0125,3).rotz(14,(0.335,0.040,0)))
parts.append(box(0.296,0.374,0.036,0.082,-0.0128,0.0128,3))

# ---------------- центрируем (0.5,0.5,0.5) ----------------
allp=np.array([p for P in parts for pts,_,_ in P.faces for p in pts])
mn,mx=allp.min(0),allp.max(0); off=np.array([0.5,0.5,0.5])-(mn+mx)/2
size=mx-mn

# ---------------- экспорт OBJ ----------------
def zone_uv(z,k):
    c,r=z%4,z//4; e=0.006
    u0,u1=c/4+e,(c+1)/4-e; v1,v0=1-r/4-e,1-(r+1)/4+e
    q=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)] if k==4 else [(u0,v0),(u1,v0),((u0+u1)/2,v1)]
    return q
V={};VT={};VN={}; lines_v=[];lines_vt=[];lines_vn=[];faces=[]
def idx(d,lst,key,fmt):
    if key not in d: d[key]=len(d)+1; lst.append(fmt)
    return d[key]
tris=[]   # для превью
bad=0
for P in parts:
    for pts,ns,z in P.faces:
        uvs=zone_uv(z,len(pts)); f=[]
        for p,n,uv in zip(pts,ns,uvs):
            p=p+off
            vi=idx(V,lines_v,tuple(np.round(p,5)),"v %.5f %.5f %.5f"%tuple(p))
            ti=idx(VT,lines_vt,tuple(np.round(uv,5)),"vt %.5f %.5f"%uv)
            ni=idx(VN,lines_vn,tuple(np.round(n,4)),"vn %.4f %.4f %.4f"%tuple(n))
            f.append((vi,ti,ni))
        faces.append(f)
        # проверка обхода
        gn=np.cross(pts[1]-pts[0],pts[2]-pts[0])
        if np.dot(gn,sum(ns))<0: bad+=1
        for k in range(1,len(pts)-1):
            tris.append((np.array([pts[0],pts[k],pts[k+1]])+off,np.array([uvs[0],uvs[k],uvs[k+1]]),np.array([ns[0],ns[k],ns[k+1]])))

def write(path,mtl):
    with open(path,"w") as fo:
        fo.write(f"# M4A1 - generated\nmtllib {mtl}\no M4A1\n")
        fo.write("\n".join(lines_v)+"\n"+"\n".join(lines_vt)+"\n"+"\n".join(lines_vn)+"\nusemtl m4a1\ns off\n")
        for f in faces: fo.write("f "+" ".join(f"{a}/{b}/{c}" for a,b,c in f)+"\n")
write(f"{OUT}/models/item/m4a1.obj","m4a1.mtl")
open(f"{OUT}/models/item/m4a1.mtl","w").write("newmtl m4a1\nKa 1 1 1\nKd 1 1 1\nmap_Kd furnarms:items/m4a1\n")

# версия для Blender (относительный путь к PNG)
B="/home/claude/gen/blender"; os.makedirs(B,exist_ok=True)
write(f"{B}/m4a1.obj","m4a1.mtl"); open(f"{B}/m4a1.mtl","w").write("newmtl m4a1\nKa 1 1 1\nKd 1 1 1\nmap_Kd m4a1.png\n")
shutil.copy(f"{OUT}/textures/items/m4a1.png",f"{B}/m4a1.png")
print("verts",len(lines_v),"faces",len(faces),"tris",len(tris),"size(m)",np.round(size,3),"bad winding",bad)

# ---------------- превью ----------------
T=np.array(Image.open(f"{OUT}/textures/items/m4a1.png"),np.float32)
pos=np.array([t[0] for t in tris]);uv=np.array([t[1] for t in tris]);nn=np.array([t[2] for t in tris])
def render(R,W,H,S):
    ss=2; W2,H2=W*ss,H*ss; S*=ss
    img=np.zeros((H2,W2,3),np.float32)+np.array([46,50,58],np.float32); zb=np.full((H2,W2),-1e9)
    P=(pos-0.5)@R.T; Nn=nn@R.T; L=nrm((-0.35,0.75,0.65))
    for t in range(len(P)):
        p=P[t]; sx=W2/2+p[:,0]*S; sy=H2/2-p[:,1]*S; z=p[:,2]
        x0,x1=max(int(sx.min()),0),min(int(sx.max())+1,W2-1); y0,y1=max(int(sy.min()),0),min(int(sy.max())+1,H2-1)
        if x1<x0 or y1<y0: continue
        xs,ys=np.meshgrid(np.arange(x0,x1+1)+0.5,np.arange(y0,y1+1)+0.5)
        d=(sy[1]-sy[2])*(sx[0]-sx[2])+(sx[2]-sx[1])*(sy[0]-sy[2])
        if abs(d)<1e-9: continue
        l0=((sy[1]-sy[2])*(xs-sx[2])+(sx[2]-sx[1])*(ys-sy[2]))/d
        l1=((sy[2]-sy[0])*(xs-sx[2])+(sx[0]-sx[2])*(ys-sy[2]))/d
        l2=1-l0-l1; m=(l0>=-1e-4)&(l1>=-1e-4)&(l2>=-1e-4)
        dep=l0*z[0]+l1*z[1]+l2*z[2]
        yi,xi=np.nonzero(m); 
        if len(yi)==0: continue
        gx,gy=xi+x0,yi+y0; dd=dep[yi,xi]; ok=dd>zb[gy,gx]
        if not ok.any(): continue
        yi,xi,gx,gy,dd=yi[ok],xi[ok],gx[ok],gy[ok],dd[ok]
        a,b,c=l0[yi,xi],l1[yi,xi],l2[yi,xi]
        u=a*uv[t,0,0]+b*uv[t,1,0]+c*uv[t,2,0]; v=a*uv[t,0,1]+b*uv[t,1,1]+c*uv[t,2,1]
        tx=np.clip((u*256).astype(int),0,255); ty=np.clip(((1-v)*256).astype(int),0,255)
        col=T[ty,tx]
        n=a[:,None]*Nn[t,0]+b[:,None]*Nn[t,1]+c[:,None]*Nn[t,2]; n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
        lt=0.30+0.80*np.clip(n@L,0,1)+0.12*np.clip(n[:,2],0,1)
        img[gy,gx]=np.clip(col*lt[:,None]*1.35,0,255); zb[gy,gx]=dd
    im=Image.fromarray(img.astype(np.uint8),"RGB").resize((W,H),Image.LANCZOS); return im
def Ry(d): a=math.radians(d);c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rx(d): a=math.radians(d);c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
W,H=1000,380
a=render(np.eye(3),W,H,1000*0.95/size[0]*0.95)
b=render(Rx(18)@Ry(-32),W,H,1000*0.95/size[0]*0.88)
out=Image.new("RGB",(W,H*2+10),(46,50,58)); out.paste(a,(0,0)); out.paste(b,(0,H+10))
out.save("/mnt/user-data/outputs/m4a1_preview.png"); print("preview ok")
