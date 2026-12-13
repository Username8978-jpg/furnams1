import numpy as np, math, os, shutil
from PIL import Image
OUT="/home/claude/furnarms/src/main/resources/assets/furnarms"
os.makedirs(f"{OUT}/models/item",exist_ok=True); os.makedirs(f"{OUT}/textures/items",exist_ok=True)

# ---- зоны текстуры: 0 полимер,1 ресивер,2 сталь,3 сетка/рифление,4 красная точка,5 резина,6 дерево,7 хром,8 вороненая сталь,9 линза
def make_texture(path,seed):
    rng=np.random.default_rng(seed); tex=np.zeros((256,256,3),np.float32)
    def put(i,a): c,r=i%4,i//4; tex[r*64:(r+1)*64,c*64:(c+1)*64]=a
    def base(col,noise): return np.array(col,np.float32)+rng.normal(0,noise,(64,64,1))
    def scr(a,n=14):
        for _ in range(n):
            x=rng.integers(0,64);y=rng.integers(0,64)
            for k in range(rng.integers(6,22)):
                if x+k<64:a[y,x+k]+=28
        return a
    a=base((30,30,33),5); put(0,a)
    put(1,scr(base((55,57,61),4)))
    a=base((105,108,114),3); a+=rng.normal(0,5,(64,1,3)); put(2,a)
    a=base((38,39,42),3); a[::8,:]-=14;a[:,::8]-=14;a[1::8,:]+=8;a[:,1::8]+=8; put(3,a)
    a=np.zeros((64,64,3),np.float32)+(18,34,52); yy,xx=np.mgrid[0:64,0:64]; d=(xx-32)**2+(yy-32)**2
    a[d<9]=(220,30,30);a[(d>=9)&(d<30)]=(90,20,20);a[:2]=(60,70,80);a[-2:]=(60,70,80); put(4,a)
    put(5,base((18,18,20),3))
    a=base((112,72,38),6); yy=np.arange(64)[:,None,None]
    a+=14*np.sin(yy*0.55+rng.normal(0,0.3,(64,1,1)).cumsum(0)*0.3)+rng.normal(0,3,(64,1,1)); put(6,a)
    a=base((172,174,180),3); a+=rng.normal(0,4,(64,1,3)); put(7,a)
    put(8,scr(base((26,30,38),3),8))
    a=np.zeros((64,64,3),np.float32)+(24,44,66); a[d<700]+= (10,16,22); a[(d>=900)&(d<1000)]=(120,130,140); put(9,a)
    Image.fromarray(np.clip(tex,0,255).astype(np.uint8),"RGB").save(path)

def nrm(v): v=np.array(v,float); l=np.linalg.norm(v); return v/l if l>0 else v
class Part:
    def __init__(s): s.faces=[]
    def add(s,pts,zone,center,normals=None):
        pts=[np.array(p,float) for p in pts]
        n=nrm(np.cross(pts[1]-pts[0],pts[2]-pts[0]))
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
            o=np.array([w[0]*c-w[1]*sn,w[0]*sn+w[1]*c,w[2]]); return o+p if pt else o
        s.faces=[([r(q) for q in pts],[r(n,False) for n in ns],z) for pts,ns,z in s.faces]; return s
def box(x1,x2,y1,y2,z1,z2,zone):
    P=Part(); c=((x1+x2)/2,(y1+y2)/2,(z1+z2)/2)
    for q in [[(x2,y1,z1),(x2,y2,z1),(x2,y2,z2),(x2,y1,z2)],[(x1,y1,z1),(x1,y1,z2),(x1,y2,z2),(x1,y2,z1)],
              [(x1,y2,z1),(x1,y2,z2),(x2,y2,z2),(x2,y2,z1)],[(x1,y1,z1),(x2,y1,z1),(x2,y1,z2),(x1,y1,z2)],
              [(x1,y1,z2),(x2,y1,z2),(x2,y2,z2),(x1,y2,z2)],[(x1,y1,z1),(x1,y2,z1),(x2,y2,z1),(x2,y1,z1)]]: P.add(q,zone,c)
    return P
def loft(x1,A,x2,B,zone):
    (a0,a1,az),(b0,b1,bz)=A,B; P=Part(); c=((x1+x2)/2,(a0+a1+b0+b1)/4,0)
    a=[(x1,a0,-az),(x1,a0,az),(x1,a1,az),(x1,a1,-az)]; b=[(x2,b0,-bz),(x2,b0,bz),(x2,b1,bz),(x2,b1,-bz)]
    P.add(a,zone,c);P.add(b,zone,c)
    for i in range(4): P.add([a[i],a[(i+1)%4],b[(i+1)%4],b[i]],zone,c)
    return P
def cyl(x1,x2,cy,cz,r1,r2,zone,seg=14):
    P=Part(); c=((x1+x2)/2,cy,cz); ang=[2*math.pi*i/seg for i in range(seg)]
    for i in range(seg):
        a,b=ang[i],ang[(i+1)%seg]
        pa1=(x1,cy+r1*math.cos(a),cz+r1*math.sin(a)); pb1=(x1,cy+r1*math.cos(b),cz+r1*math.sin(b))
        pa2=(x2,cy+r2*math.cos(a),cz+r2*math.sin(a)); pb2=(x2,cy+r2*math.cos(b),cz+r2*math.sin(b))
        na=(0,math.cos(a),math.sin(a)); nb=(0,math.cos(b),math.sin(b))
        P.add([pa1,pb1,pb2,pa2],zone,c,[na,nb,nb,na])
        P.add([(x1,cy,cz),pb1,pa1],zone,c,[(-1,0,0)]*3); P.add([(x2,cy,cz),pa2,pb2],zone,c,[(1,0,0)]*3)
    return P

def zone_uv(z,k):
    c,r=z%4,z//4; e=0.006; u0,u1=c/4+e,(c+1)/4-e; v1,v0=1-r/4-e,1-(r+1)/4+e
    return [(u0,v0),(u1,v0),(u1,v1),(u0,v1)] if k==4 else [(u0,v0),(u1,v0),((u0+u1)/2,v1)]

def Ry(d): a=math.radians(d);c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rx(d): a=math.radians(d);c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])

def render(tris,T,R,W,H,S):
    pos=np.array([t[0] for t in tris]);uv=np.array([t[1] for t in tris]);nn=np.array([t[2] for t in tris])
    ss=2;W2,H2=W*ss,H*ss;S*=ss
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
        l2=1-l0-l1; m=(l0>=-1e-4)&(l1>=-1e-4)&(l2>=-1e-4); dep=l0*z[0]+l1*z[1]+l2*z[2]
        yi,xi=np.nonzero(m)
        if len(yi)==0: continue
        gx,gy=xi+x0,yi+y0; dd=dep[yi,xi]; ok=dd>zb[gy,gx]
        if not ok.any(): continue
        yi,xi,gx,gy,dd=yi[ok],xi[ok],gx[ok],gy[ok],dd[ok]
        a,b,c=l0[yi,xi],l1[yi,xi],l2[yi,xi]
        u=a*uv[t,0,0]+b*uv[t,1,0]+c*uv[t,2,0]; v=a*uv[t,0,1]+b*uv[t,1,1]+c*uv[t,2,1]
        col=T[np.clip(((1-v)*256).astype(int),0,255),np.clip((u*256).astype(int),0,255)]
        n=a[:,None]*Nn[t,0]+b[:,None]*Nn[t,1]+c[:,None]*Nn[t,2]; n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
        lt=0.30+0.80*np.clip(n@L,0,1)+0.12*np.clip(n[:,2],0,1)
        img[gy,gx]=np.clip(col*lt[:,None]*1.35,0,255); zb[gy,gx]=dd
    return Image.fromarray(img.astype(np.uint8),"RGB").resize((W,H),Image.LANCZOS)

def export(name,parts,scale,seed,preview):
    texpath=f"{OUT}/textures/items/{name}.png"; make_texture(texpath,seed)
    T=np.array(Image.open(texpath),np.float32)
    allp=np.array([p*scale for P in parts for pts,_,_ in P.faces for p in pts])
    mn,mx=allp.min(0),allp.max(0); off=np.array([0.5,0.5,0.5])-(mn+mx)/2; size=mx-mn
    V={};VT={};VN={};lv=[];lt=[];ln=[];faces=[];tris=[];bad=0
    def idx(d,lst,key,fmt):
        if key not in d: d[key]=len(d)+1; lst.append(fmt)
        return d[key]
    for P in parts:
        for pts,ns,z in P.faces:
            pts=[p*scale+off for p in pts]; uvs=zone_uv(z,len(pts)); f=[]
            for p,n,uv in zip(pts,ns,uvs):
                f.append((idx(V,lv,tuple(np.round(p,5)),"v %.5f %.5f %.5f"%tuple(p)),
                          idx(VT,lt,tuple(np.round(uv,5)),"vt %.5f %.5f"%uv),
                          idx(VN,ln,tuple(np.round(n,4)),"vn %.4f %.4f %.4f"%tuple(n))))
            faces.append(f)
            if np.dot(np.cross(pts[1]-pts[0],pts[2]-pts[0]),sum(ns))<0: bad+=1
            for k in range(1,len(pts)-1):
                tris.append((np.array([pts[0],pts[k],pts[k+1]]),np.array([uvs[0],uvs[k],uvs[k+1]]),np.array([ns[0],ns[k],ns[k+1]])))
    def write(path,mtl):
        with open(path,"w") as fo:
            fo.write(f"# {name} - generated\nmtllib {mtl}\no {name}\n"+"\n".join(lv)+"\n"+"\n".join(lt)+"\n"+"\n".join(ln)+f"\nusemtl {name}\ns off\n")
            for f in faces: fo.write("f "+" ".join(f"{a}/{b}/{c}" for a,b,c in f)+"\n")
    write(f"{OUT}/models/item/{name}.obj",f"{name}.mtl")
    open(f"{OUT}/models/item/{name}.mtl","w").write(f"newmtl {name}\nKa 1 1 1\nKd 1 1 1\nmap_Kd furnarms:items/{name}\n")
    B="/home/claude/furnarms/blender"; os.makedirs(B,exist_ok=True)
    write(f"{B}/{name}.obj",f"{name}.mtl"); open(f"{B}/{name}.mtl","w").write(f"newmtl {name}\nKa 1 1 1\nKd 1 1 1\nmap_Kd {name}.png\n")
    shutil.copy(texpath,f"{B}/{name}.png")
    print(name,"tris",len(tris),"size",np.round(size,3),"bad winding",bad)
    W,H=1000,380; s=min(1000*0.86/size[0],380*0.72/size[1])
    a=render(tris,T,np.eye(3),W,H,s); b=render(tris,T,Rx(18)@Ry(-32),W,H,s*0.93)
    o=Image.new("RGB",(W,H*2+10),(46,50,58)); o.paste(a,(0,0)); o.paste(b,(0,H+10)); o.save(preview)
