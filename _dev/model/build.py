import sys,os,time,json,struct; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sdf import *
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','m',''); os.makedirs(OUT,exist_ok=True)
class Model:
    def __init__(s,name,res=.012): s.name=name; s.res=res; s.b=[]; s.names={}; s.pc=[]; s.colors=[]
    def bone(s,name,o,parent=None): s.names[name]=len(s.b); s.b.append((-1 if parent is None else s.names[parent],[float(x) for x in o])); return s.names[name]
    def spine(s,xs,y=0,parent=None,name='s'):
        for i,x in enumerate(xs): parent=(s.bone(f'{name}{i}',(x,y if np.isscalar(y) else y[i],0),parent),f'{name}{i}')[1]
        s.sp=(name,np.array(xs,float))
    def col(s,c):
        if c not in s.colors: s.colors.append(c)
        return s.colors.index(c)
    def add(s,f,color,lo,hi,bind,res=None,tris=None,mat=0,ao=True,cull=True,alt=False):
        """bind: 'spine' | 骨の名前 | (骨A,骨B,重みの式 p->0..1) | ('spine',骨B,式)  mat:0=ねんど 1=つや 2=すける"""
        s.pc.append(dict(f=f,c=s.col(color),lo=lo,hi=hi,bind=bind,res=res or s.res,tris=tris,mat=mat,ao=ao,cull=cull,alt=alt))
    def spinew(s,p):
        n,xs=s.sp; x=p[:,0]; sg=np.sign(xs[-1]-xs[0]); u=np.interp(x*sg,xs*sg,np.arange(len(xs))); i=np.minimum(u.astype(int),len(xs)-2)
        b0=s.names[n+'0']; return b0+i,b0+i+1,np.clip(u-i,0,1)
    def weights(s,bind,p):
        n=len(p)
        if bind=='spine': return s.spinew(p)
        if isinstance(bind,str): b=s.names[bind]; return np.full(n,b),np.full(n,b),np.zeros(n)
        a,b,w=bind; w=np.clip(w(p),0,1)
        if a=='spine':
            i,j,t=s.spinew(p); ab=np.where(t>.5,j,i)
        else: ab=np.full(n,s.names[a])
        return ab,np.full(n,s.names[b]),w
    def build(s,verbose=True):
        T=time.time(); VV=[];TT=[];off0=0; union=[q['f'] for q in s.pc if q['ao'] and not q['alt']]
        def ALL(p,skip=None):
            d=np.full(len(p),1e9)
            for q in s.pc:
                if q is skip or not q['ao'] or q['alt']: continue
                lo=np.array(q['lo'])-.12; hi=np.array(q['hi'])+.12; m=((p>lo)&(p<hi)).all(1)
                if m.any(): d[m]=np.minimum(d[m],q['f'](p[m]))
            return d
        rng=np.random.RandomState(3); D=rng.normal(size=(20,3)); D/=L(D,axis=1,keepdims=True)
        for q in s.pc:
            v,t=mesh(q['f'],q['lo'],q['hi'],q['res'])
            if len(t)==0: print('  !! 空',s.name,q['c'],s.colors[q['c']]); continue
            if q['cull']:
                d=ALL(v,q); ins=(d<-q['res']*.9); keep=~ins[t].all(1); t=t[keep]
                if len(t)==0: print('  !! 全部かくれた',s.name,s.colors[q['c']]); continue
                u,inv=np.unique(t,return_inverse=True); v=v[u]; t=inv.reshape(-1,3)
            tgt=q['tris'] or max(60,int(len(t)*.12))
            if len(t)>tgt: v2,t2=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_count=tgt,agg=2); v,t=v2.astype(float),t2
            for _ in range(2):
                g,_n=grad(q['f'],v); d=q['f'](v); v=v-g*np.clip(d,-q['res'],q['res'])[:,None]
            g,_n=grad(q['f'],v,3e-3)
            fnm=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); 
            if (fnm*g[t[:,0]]).sum()<0: t=t[:,::-1]
            oc=np.zeros(len(v)); W=0
            for dist,w in ((.03,1.),(.075,.8),(.15,.55)):
                for dd in D:
                    h=dd*np.sign(g@dd+1e-9)[:,None]; c=(g*h).sum(1); x=np.minimum(ALL(v+g*.006+h*dist),q['f'](v+g*.006+h*dist)); oc+=w*c*np.clip(1-x/(dist*.6+1e-9),0,1)*(1 if True else 0); W+=w*c
            ao=np.clip(1-oc/W*1.25,0,1)
            a,b,w=s.weights(q['bind'],v)
            VV.append(dict(p=v,n=g,ao=ao,c=q['c'],m=q['mat'],a=a,b=b,w=w)); TT.append(t+off0); off0+=len(v)
        P=np.vstack([x['p'] for x in VV]); N=np.vstack([x['n'] for x in VV]); n=len(P); assert n<65536,n
        lo,hi=P.min(0),P.max(0); c=(lo+hi)/2; sc=float((hi-lo).max()/2)
        A=np.zeros(n,dtype=[('p','<i2',3),('c','u1'),('ao','u1'),('n','<i2',2),('a','u1'),('b','u1'),('w','u1'),('m','u1')])
        A['p']=np.round((P-c)/sc*32767); A['c']=np.concatenate([np.full(len(x['p']),x['c']) for x in VV]); A['ao']=np.round(np.concatenate([x['ao'] for x in VV])*255)
        N/=np.abs(N).sum(1,keepdims=True); o=N[:,:2].copy(); neg=N[:,2]<0; sg=lambda q:np.where(q>=0,1,-1)
        o[neg]=((1-np.abs(N[:,[1,0]]))*sg(N[:,:2]))[neg]; A['n']=np.round(np.clip(o,-1,1)*32767)
        A['a']=np.concatenate([x['a'] for x in VV]); A['b']=np.concatenate([x['b'] for x in VV]); A['w']=np.round(np.concatenate([x['w'] for x in VV])*255)
        A['m']=np.concatenate([np.full(len(x['p']),x['m']) for x in VV])
        t=np.vstack(TT).astype('<u2'); 
        H=json.dumps(dict(v=n,i=t.size,c=[round(float(x),5) for x in c],s=round(sc,6),col=s.colors,b=[[p]+[round(x,4) for x in o] for p,o in s.b],bn=list(s.names)),separators=(',',':')).encode(); H+=b' '*((4-len(H)%4)%4)
        open(OUT+s.name+'.bin','wb').write(struct.pack('<I',len(H))+H+A.tobytes()+t.tobytes())
        if verbose: print(f'{s.name}: 頂点{n} 三角{len(t)} {os.path.getsize(OUT+s.name+".bin")//1024}KB {time.time()-T:.1f}s',flush=True)
