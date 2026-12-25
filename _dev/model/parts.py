from build import *
def rod():   # 支えの棒（高さ1。伸ばして使う）
    m=Model('rod',.01); m.bone('root',(0,0,0)); m.bone('top',(0,1,0),'root')
    # 手で作る（式から面にすると重いので）
    m.add(cap((0,.0,0),(0,1.0,0),.013,.013),'#F3EFE6',(-.04,-.03,-.04),(.04,1.03,.04),('root','top',lambda p:(p[:,1]>.5)*1.),res=.008,tris=56,mat=1,ao=False); m.build()
def jelly():
    m=Model('jelly',.013); m.bone('root',(0,0,0)); m.bone('bell',(0,.30,0),'root')
    for i in range(3): m.bone(f't{i}',(0,.26-.16*i,0),'bell' if i==0 else f't{i-1}')
    dome=lambda p:ell((0,.30,0),(.34,.27,.34))(p); w=lambda p:np.arctan2(p[:,2],p[:,0])
    sh=I(dome,lambda p:-(p[:,1]-.24-.018*np.cos(w(p)*8)),k=.04)
    m.add(sh,'#FFFFFF',(-.4,.15,-.4),(.4,.62,.4),'bell',tris=420,mat=1)
    rimf=lambda p:np.hypot(np.hypot(p[:,0],p[:,2])-.325*(1+.03*np.cos(w(p)*8)),p[:,1]-.262-.014*np.cos(w(p)*8))-.030
    m.add(rimf,'#FF8FA8',(-.42,.18,-.42),(.42,.34,.42),'bell',tris=380,mat=1)
    dots=U(*[sph((.34*np.cos(a)*np.cos(e),.30+.27*np.sin(e),.34*np.sin(a)*np.cos(e)),.045) for a,e in ((.3,.7),(1.6,.55),(2.9,.8),(4.1,.5),(5.3,.75),(0,1.5))])
    m.add(skinband(dome,dots,.010,.01),'#FF8FA8',(-.4,.15,-.4),(.4,.62,.4),'bell',tris=260,mat=1)
    T=[]
    for i in range(6):
        a=i/6*TAU+.3; r=.19
        T.append(tube(curve([(np.cos(a)*r,.28,np.sin(a)*r),(np.cos(a)*r*1.15,.14,np.sin(a)*r*1.15),(np.cos(a)*r*.85,.0,np.sin(a)*r*.85),(np.cos(a)*r*1.1,-.14,np.sin(a)*r*1.1),(np.cos(a)*r*.9,-.26,np.sin(a)*r*.9)],9),[.034,.034,.033,.031,.029,.026,.023,.018,.010]))
    def tw(p): return np.clip((.26-p[:,1])/.16,0,2.999)
    for k in range(3):  # 3節に分けて骨づけ
        lo=.26-.16*(k+1) if k<2 else -.32; hi=.26-.16*k if k else .32
        m.add((lambda F:lambda p:F(p))(U(*T)),'#FFC2CF',(-.32,lo,-.32),(.32,hi,.32),(f't{k}',f't{min(k+1,2)}',(lambda k:lambda p:np.clip(tw(p)-k,0,1))(k)),tris=230)
    # 顔
    for z in (.10,-.10): m.add(skinband(dome,lambda p,z=z:(np.hypot((p[:,2]-z)/.030,(p[:,1]-.36)/.040)-1)*.03,.012,.004),'#22283A',(.1,.28,z-.06),(.4,.44,z+.06),'bell',res=.008,tris=70,mat=1,cull=False,ao=False)
    sm=curve([(0,.335,-.035),(0,.318,0),(0,.335,.035)],7); m.add(skinband(dome,lambda p:tube(sm,.009)(np.c_[np.zeros(len(p)),p[:,1],p[:,2]]),.010,.004),'#22283A',(.1,.28,-.06),(.4,.37,.06),'bell',res=.008,tris=70,mat=1,cull=False,ao=False)
    m.build()
TAU=2*np.pi
def note():
    m=Model('note',.011); m.bone('root',(0,0,0))
    h=rot(ell((0,.09,0),(.13,.095,.075)),2,20,(0,.09,0)); st=cap((.105,.10,0),(.105,.56,0),.024,.024); fl=fin([(.09,.60),(.20,.52),(.30,.42),(.27,.26),(.24,.36),(.17,.42),(.09,.44)],.040,.022,smooth=5)
    m.add(U(h,st,fl,k=.025),'#22283A',(-.2,-.05,-.12),(.4,.68,.12),'root',tris=420,mat=1); m.build()
def note2():
    m=Model('note2',.011); m.bone('root',(0,0,0))
    h=U(*[rot(ell((x,.09,0),(.12,.09,.075)),2,20,(x,.09,0)) for x in (-.13,.20)]); st=U(cap((-.035,.10,0),(-.035,.52,0),.024),cap((.295,.10,0),(.295,.58,0),.024)); b=box((.13,.545,0),(.19,.05,.032),.02); b=rot(b,2,10,(.13,.545,0))
    m.add(U(h,st,b,k=.025),'#22283A',(-.3,-.05,-.12),(.4,.72,.12),'root',tris=520,mat=1); m.build()
def bubble():
    m=Model('bubble',.02); m.bone('root',(0,0,0)); m.add(sph((0,0,0),.25),'#BFF1FF',(-.3,-.3,-.3),(.3,.3,.3),'root',tris=300,mat=1); m.build()
def kelp():  # カジメ
    m=Model('kelp',.012); m.bone('root',(0,0,0)); m.bone('k1',(0,.28,0),'root'); m.bone('k2',(0,.52,0),'k1'); m.bone('k3',(0,.72,0),'k2')
    G='#7A8F2A'; w=('root','k1',lambda p:(p[:,1]-.1)/.25)
    m.add(U(tube(curve([(0,.0,0),(.02,.25,0),(0,.5,0)],8),.028),*[cap((0,.03,0),(.10*np.cos(a),-.0,.10*np.sin(a)),.022,.014) for a in np.arange(5)*TAU/5],k=.02),'#8A6B2C',(-.14,-.03,-.14),(.14,.54,.14),w,tris=300)
    for i in range(9):
        a=i/9*TAU; e=.55+.35*(i%2); L0=.42+.06*(i%3)
        pts=curve([(0,.46,0),(np.cos(a)*L0*.35,.46+.22*e,np.sin(a)*L0*.35),(np.cos(a)*L0*.8,.46+.26*e,np.sin(a)*L0*.8),(np.cos(a)*L0*1.05,.40+.18*e,np.sin(a)*L0*1.05)],9)
        r=np.array([.02,.045,.062,.07,.07,.064,.052,.035,.012]); sd=np.array([-np.sin(a),0,np.cos(a)])
        def lf(p,pts=pts,r=r,sd=sd):
            d=np.full(len(p),1e9)
            for j in range(len(pts)-1):
                ab=pts[j+1]-pts[j]; t=np.clip(((p-pts[j])@ab)/(ab@ab),0,1); q=p-pts[j]-t[:,None]*ab; s=q@sd; o=np.sqrt(np.maximum((q*q).sum(1)-s*s,0)); R=r[j]+(r[j+1]-r[j])*t; d=np.minimum(d,np.hypot(np.maximum(np.abs(s)-R+.012,0),o)-.014)
            return d*.9
        m.add(lf,G if i%2 else '#94A838',(-.6,.36,-.6),(.6,.95,.6),('k1','k3',lambda p:np.clip((np.hypot(p[:,0],p[:,2])-.05)/.45,0,1)),tris=120,ao=True)
    m.build()
def arm():  # トーンアーム。原点=支点。針先は (L,-.,0) 方向=+X
    L=2.55; m=Model('arm',.022); m.bone('base',(0,0,0)); m.bone('arm',(0,.62,0),'base'); m.bone('head',(L,.60,0),'arm'); m.bone('eye',(L+.10,.645,0),'head')
    W='#FFFDF8';K='#22283A';C='#FF5A4E'
    m.add(cyl((0,.02,0),.42,.10,.04),W,(-.5,-.12,-.5),(.5,.16,.5),'base',tris=360); m.add(cyl((0,.28,0),.20,.24,.04),W,(-.3,.0,-.3),(.3,.56,.3),'base',tris=300); m.add(cyl((0,.10,0),.30,.035,.02),C,(-.4,.04,-.4),(.4,.16,.4),'base',tris=260,mat=1)
    m.add(box((0,.62,0),(.15,.10,.17),.05),C,(-.25,.45,-.25),(.25,.8,.25),'arm',tris=300,mat=1)
    m.add(tube(curve([(-.75,.62,0),(0,.62,0),(.9,.62,.10),(1.7,.62,-.06),(L-.20,.60,0)],26),.045),W,(-.85,.5,-.2),(L,.75,.25),'arm',tris=560,mat=1)
    m.add(cyl((-.62,.62,0),.17,.17,.05,ax=0),K,(-.9,.4,-.25),(-.4,.84,.25),'arm',tris=360,mat=1)
    m.add(cyl((-.62,.62,0),.175,.03,.012,ax=0),C,(-.7,.4,-.25),(-.5,.84,.25),'arm',tris=260,mat=1)
    # 針先のヘッド＝タコの頭ではなく、魚の頭の形
    hd=U(box((L-.02,.59,0),(.20,.055,.10),.05),k=.02); m.add(hd,C,(L-.32,.45,-.2),(L+.28,.72,.2),'head',res=.013,tris=1000,mat=1)
    m.add(box((L+.02,.50,0),(.10,.055,.06),.025),K,(L-.16,.40,-.12),(L+.2,.6,.12),'head',res=.012,tris=420,mat=1)
    m.add(cap((L+.08,.46,0),(L+.10,.37,0),.016,.007),W,(L,.33,-.05),(L+.16,.5,.05),'head',res=.006,tris=180,mat=1)
    m.add(cap((L+.17,.62,-.09),(L+.34,.66,-.16),.018,.024),W,(L+.1,.55,-.24),(L+.42,.74,-.02),'head',res=.008,tris=420,mat=1)
    for z in (.085,-.085): 
        m.add(sph((L+.09,.645,z),.052),'#FFFFFF',(L,.55,z-.08),(L+.2,.74,z+.08),'eye',res=.008,tris=520,mat=1,cull=False,ao=False); m.add(sph((L+.115,.655,z*1.22),.030),K,(L,.55,z*1.2-.08),(L+.2,.74,z*1.2+.08),'eye',res=.005,tris=360,mat=1,cull=False,ao=False); m.add(sph((L+.134,.673,z*1.30),.0085),'#FFFFFF',(L+.1,.65,z*1.3-.03),(L+.17,.70,z*1.3+.03),'eye',res=.003,tris=70,mat=1,cull=False,ao=False)
    m.build()
def roof():  # クラゲの屋根の1/16（+X が外向き）
    m=Model('roof',.0085); R=.80; H=.46
    m.bone('root',(0,0,0)); m.bone('p1',(.20,.40,0),'root'); m.bone('p2',(.60,.27,0),'p1'); m.bone('q1',(.775,.0,0),'p2'); m.bone('q2',(.76,-.16,0),'q1'); m.bone('q3',(.75,-.30,0),'q2')
    an=np.pi/16; dome=lambda p:ell((0,0,0),(R,H,R))(p)
    wed=lambda p:np.maximum(p[:,2]*np.cos(an)-p[:,0]*np.sin(an),-p[:,2]*np.cos(an)-p[:,0]*np.sin(an))
    w=lambda p:np.clip((np.hypot(p[:,0],p[:,2])-.15)/.40,0,1)
    body=I(dome,lambda p:-(p[:,1]-.02),lambda p:wed(p)+.002,k=.035)
    m.add(body,'#25BFC6',(-.02,-.03,-.2),(.84,.50,.2),('p1','p2',w),tris=300,mat=1)
    st=lambda p:np.abs(p[:,2])-np.clip(p[:,0],0,1)*.075
    m.add(I(skinband(dome,st,.009,.012),lambda p:-(p[:,1]-.07)),'#FFFDF8',(-.02,.0,-.2),(.85,.52,.2),('p1','p2',w),tris=620,mat=1)
    m.add(U(ell((.775,.02,0),(.055,.075,.165)),sph((.775,-.03,0),.052),k=.03),'#8FE9E4',(.6,-.12,-.2),(.9,.14,.2),'p2',tris=260,mat=1)
    T=tube([(.775,-.03,0),(.765,-.12,0),(.75,-.22,0),(.755,-.32,0),(.75,-.40,0)],[.026,.028,.026,.024,.022])
    for k,(a,b,lo,hi) in enumerate((('q1','q2',-.16,-.02),('q2','q3',-.30,-.16),('q3','q3',-.46,-.30))):
        m.add(T,'#FFFDF8',(.68,lo,-.06),(.84,hi,.06),(a,b,(lambda lo,hi:lambda p:(hi-p[:,1])/(hi-lo))(lo,hi)),tris=70,mat=1)
    m.add(sph((.75,-.42,0),.043),'#8FE9E4',(.68,-.5,-.08),(.82,-.35,.08),'q3',tris=110,mat=1); m.build()
def pole():
    m=Model('pole',.013); m.bone('root',(0,0,0)); prof=lambda p:.075+.022*np.cos(np.arctan2(p[:,2],p[:,0])*4+p[:,1]*16)
    m.add(lambda p:np.maximum(np.hypot(p[:,0],p[:,2])-prof(p),np.maximum(-p[:,1]-.02,p[:,1]-1.0))*.7,'#FFFDF8',(-.13,-.04,-.13),(.13,1.02,.13),'root',tris=700,mat=1)
    m.add(cyl((0,.03,0),.18,.045,.03),'#FF5A4E',(-.25,-.06,-.25),(.25,.12,.25),'root',tris=300,mat=1)
    m.add(U(sph((0,1.36,0),.085),cyl((0,1.26,0),.11,.03,.02),k=.02),'#FF5A4E',(-.2,1.18,-.2),(.2,1.5,.2),'root',tris=320,mat=1); m.build()
if __name__=='__main__':
    for n in sys.argv[1:]: globals()[n]()
