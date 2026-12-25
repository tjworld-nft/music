# ねんどの人形を「式」で作る道具。前=+X 上=+Y 右=+Z。長さはだいたい1。
import numpy as np, json, struct, os
from skimage import measure
import fast_simplification as fs
L=np.linalg.norm
def V(*a): return np.array(a,float)
# ---------- 形
def sph(c,r): c=np.array(c,float); return lambda p: L(p-c,axis=1)-r
def ell(c,r):
    c=np.array(c,float); r=np.array(r,float)
    def f(p):
        q=(p-c); k0=L(q/r,axis=1); k1=L(q/(r*r),axis=1)
        return np.where(k0<1e-6,-r.min(),k0*(k0-1)/np.maximum(k1,1e-9))
    return f
def cap(a,b,ra,rb=None):
    a=np.array(a,float); b=np.array(b,float); rb=ra if rb is None else rb; ab=b-a; n=ab@ab
    def f(p):
        t=np.clip(((p-a)@ab)/n,0,1); return L(p-a-t[:,None]*ab,axis=1)-(ra+(rb-ra)*t)
    return f
def tube(P,R):
    P=np.array(P,float); R=np.broadcast_to(np.array(R,float),(len(P),)) if np.ndim(R)==0 else np.array(R,float)
    def f(p):
        d=np.full(len(p),1e9)
        for i in range(len(P)-1):
            ab=P[i+1]-P[i]; n=max(ab@ab,1e-12); t=np.clip(((p-P[i])@ab)/n,0,1)
            d=np.minimum(d,L(p-P[i]-t[:,None]*ab,axis=1)-(R[i]+(R[i+1]-R[i])*t))
        return d
    return f
def curve(pts,n=24):   # なめらかな線
    pts=np.array(pts,float); m=len(pts); q=np.vstack([2*pts[0]-pts[1],pts,2*pts[-1]-pts[-2]]); out=[]
    for u in np.linspace(0,m-1-1e-9,n):
        i=int(u); t=u-i; a,b,c,d=q[i],q[i+1],q[i+2],q[i+3]
        out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(out)
def torus(c,R,r,ax=1):
    c=np.array(c,float); o=[i for i in range(3) if i!=ax]
    def f(p):
        q=p-c; return np.hypot(np.hypot(q[:,o[0]],q[:,o[1]])-R,q[:,ax])-r
    return f
def box(c,h,r=0.):
    c=np.array(c,float); h=np.array(h,float)-r
    def f(p):
        q=np.abs(p-c)-h; return L(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
    return f
def cyl(c,R,h,r=0.,ax=1):
    c=np.array(c,float); o=[i for i in range(3) if i!=ax]
    def f(p):
        q=p-c; a=np.hypot(q[:,o[0]],q[:,o[1]])-R+r; b=np.abs(q[:,ax])-h+r
        return np.minimum(np.maximum(a,b),0)+np.hypot(np.maximum(a,0),np.maximum(b,0))-r
    return f
# ---------- 組み合わせ
def smin(a,b,k):
    if k<=0: return np.minimum(a,b)
    h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*h*k/6
def U(*f,k=0.):
    def g(p):
        d=f[0](p)
        for h in f[1:]: d=smin(d,h(p),k)
        return d
    return g
def I(*f,k=0.):
    def g(p):
        d=-f[0](p)
        for h in f[1:]: d=smin(d,-h(p),k)
        return -d
    return g
def S(a,b,k=0.): return lambda p: -smin(-a(p),b(p),k)
def off(f,r): return lambda p: f(p)-r
def mv(f,t): t=np.array(t,float); return lambda p: f(p-t)
def rot(f,ax,deg,o=(0,0,0)):
    o=np.array(o,float); a=np.radians(deg); c,s=np.cos(a),np.sin(a); i,j=[(1,2),(2,0),(0,1)][ax]
    def g(p):
        q=p-o; r=q.copy(); r[:,i]=c*q[:,i]+s*q[:,j]; r[:,j]=-s*q[:,i]+c*q[:,j]; return f(r+o)
    return g
def scl(f,s,o=(0,0,0)):
    o=np.array(o,float); s=np.array(s,float)*np.ones(3); m=s.min(); return lambda p: f((p-o)/s+o)*m
def mirz(f):   # 左右両方
    def g(p): q=p.copy(); q[:,2]=np.abs(q[:,2]); return f(q)
    return g
# ---------- 平らな形（ひれ）
def smooth_poly(pts,n=6):
    P=np.array(pts,float); m=len(P); out=[]
    for i in range(m):
        a,b,c,d=P[i-1],P[i],P[(i+1)%m],P[(i+2)%m]
        for t in np.linspace(0,1,n,endpoint=False):
            out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(out)
def poly2(pts):
    P=np.array(pts,float)
    def f(x,y):
        d=np.full(len(x),1e9); s=np.ones(len(x)); n=len(P); j=n-1
        for i in range(n):
            ex,ey=P[j]-P[i]; wx=x-P[i,0]; wy=y-P[i,1]
            t=np.clip((wx*ex+wy*ey)/max(ex*ex+ey*ey,1e-12),0,1); d=np.minimum(d,(wx-ex*t)**2+(wy-ey*t)**2)
            c1=y>=P[i,1]; c2=y<P[j,1]; c3=ex*wy>ey*wx; al=(c1&c2&c3)|(~c1&~c2&~c3); s=np.where(al,-s,s); j=i
        return s*np.sqrt(d)
    return f
def fin(pts,th=.02,edge=.008,z=0.,ribs=0,ribdir=None,smooth=5,taper=.35):
    """XY面の平らなひれ。th=根元の厚み（半分） edge=ふちの厚み。ribs=すじの数"""
    P=smooth_poly(pts,smooth) if smooth else np.array(pts,float); g=poly2(P)
    c=P.mean(0); 
    def f(p):
        d2=g(p[:,0],p[:,1]); w=np.clip(-d2/taper/max(np.ptp(P,axis=0).min(),1e-6),0,1); h=edge+(th-edge)*w
        if ribs:
            o=np.array(ribdir if ribdir is not None else c,float); a=np.arctan2(p[:,1]-o[1],p[:,0]-o[0]); h=h*(1+.28*np.cos(a*ribs))
        q=np.abs(p[:,2]-z)-h*.6; r=edge*.9; a=d2+r
        return (np.minimum(np.maximum(a,q),0)+np.hypot(np.maximum(a,0),np.maximum(q,0))-r)*.8
    return f
def skinband(body,region,h=.007,k=.012,inn=.03):
    """体の表面に貼ったねんどのひも・玉（もよう）。region<0 の所だけ"""
    def f(p): b=body(p); return -smin(-np.maximum(b-h,-(b+inn)),-region(p),k)
    return f
# ---------- 体の輪切り（魚の胴）
def loft(xs,ry,rz,cy=None,p=2.2):
    """x にそって だ円の輪切り。ry=高さの半分 rz=幅の半分 cy=中心の高さ"""
    from scipy.interpolate import PchipInterpolator as PI
    xs=np.array(xs,float); Y=PI(xs,ry); Z=PI(xs,rz); C=PI(xs,cy if cy is not None else np.zeros(len(xs)))
    x0,x1=xs[0],xs[-1]
    def f(q):
        x=np.clip(q[:,0],x0,x1); a=np.maximum(Y(x),1e-4); b=np.maximum(Z(x),1e-4); y=q[:,1]-C(x); z=q[:,2]
        k0=(np.abs(y/a)**p+np.abs(z/b)**p)**(1/p); r=np.hypot(y,z); d=np.where(k0>1e-6,r*(1-1/np.maximum(k0,1e-6)),-np.minimum(a,b))
        d=np.where(k0<1,np.maximum(d,-np.minimum(a,b)),d)
        ex=np.maximum(np.maximum(x0-q[:,0],q[:,0]-x1),0); return np.where(ex>0,np.hypot(ex,np.maximum(d,0)),d)*.8
    f.Y,f.Z,f.C=Y,Z,C
    return f
# ---------- 面にする
def mesh(f,lo,hi,res,blk=8):
    lo=np.array(lo,float); hi=np.array(hi,float); n=np.ceil((hi-lo)/res/blk).astype(int)*blk
    g=np.full(tuple(n+1),np.nan); b=n//blk
    I3=np.stack(np.meshgrid(*[np.arange(k) for k in b],indexing='ij'),-1).reshape(-1,3)
    c=lo+(I3*blk+blk/2)*res; d=f(c); hd=blk*res*.5*np.sqrt(3)*1.35
    near=np.abs(d)<hd; g_s=np.where(d>0,1.,-1.)
    G=np.ones(tuple(n+1)); 
    for (i,j,k),s in zip(I3[~near],g_s[~near]):
        if s<0: G[i*blk:i*blk+blk+1,j*blk:j*blk+blk+1,k*blk:k*blk+blk+1]=-1
    N=I3[near]
    if len(N)==0: return np.zeros((0,3)),np.zeros((0,3),int)
    o=np.stack(np.meshgrid(*[np.arange(blk+1)]*3,indexing='ij'),-1).reshape(-1,3)
    ids=(N[:,None,:]*blk+o[None]).reshape(-1,3); key=np.unique(ids@np.array([1,2000,4000000]))
    ids=np.stack([key%2000,(key//2000)%2000,key//4000000],1)
    val=np.concatenate([f(lo+ch*res) for ch in np.array_split(ids,max(1,len(ids)//200000))])
    G[ids[:,0],ids[:,1],ids[:,2]]=val
    if G.min()>0: return np.zeros((0,3)),np.zeros((0,3),int)
    v,t,_,_=measure.marching_cubes(G,0.0,spacing=(res,)*3); return v+lo,t[:,::-1]
def grad(f,p,e=2e-3):
    g=np.stack([f(p+np.eye(3)[i]*e)-f(p-np.eye(3)[i]*e) for i in range(3)],1); n=L(g,axis=1,keepdims=True); return g/np.maximum(n,1e-9),n[:,0]/(2*e)
