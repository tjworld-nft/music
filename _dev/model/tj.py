from build import *
def make():
    m=Model('tj',.0085)
    m.bone('root',(0,0,0)); m.bone('hips',(0,.245,0),'root'); m.bone('chest',(0,.325,0),'hips'); m.bone('head',(0,.455,0),'chest'); m.bone('cap',(-.01,.70,0),'head')
    for sd,z in (('R',1),('L',-1)):
        m.bone('au'+sd,(0,.415,.085*z),'chest'); m.bone('al'+sd,(0,.345,.155*z),'au'+sd); m.bone('ha'+sd,(0,.275,.215*z),'al'+sd)
    for sd,z in (('R',1),('L',-1)):
        m.bone('lu'+sd,(0,.235,.052*z),'hips'); m.bone('ll'+sd,(0,.135,.058*z),'lu'+sd); m.bone('ft'+sd,(0,.045,.062*z),'ll'+sd)
    m.bone('hair',(-.04,.58,0),'head')
    for n in ('mA','mO','mS','eO','eC'): m.bone(n,(.19,.565 if n[0]=='m' else .635,0),'head')
    SK='#FFD9C2';HR='#F4F7FB';HR2='#CFDDEA';TE='#25BFC6';TE2='#8FE9E4';BK='#22283A';WH='#FFFDF8';PT='#5A6C8F';TK='#17A7B8'
    HC=V(0,.625,0)
    head=U(ell(HC,(.188,.182,.205)),ell((.05,.555,0),(.135,.10,.15)),k=.06)
    m.add(U(head,ell((.196,.590,0),(.014,.012,.014)),k=.02),SK,(-.22,.43,-.23),(.23,.83,.23),'head',tris=1100)
    m.add(cap((0,.42,0),(0,.48,0),.045,.042),SK,(-.06,.40,-.06),(.06,.5,.06),'chest',tris=80)
    # 髪：内側のかたまり＋ふさ
    back=S(ell((-.025,.635,0),(.215,.205,.238)),box((.17,.55,0),(.16,.13,.168),.05),.03)
    lk=[]
    for i,a in enumerate(np.radians([62,82,102,124,146,168,-168,-146,-124,-102,-82,-62])):
        r=V(.205,0,.228); d=V(np.cos(a),0,np.sin(a)); f=1 if i%2 else -.6
        pts=curve([V(-.02,.68,0)+d*r*.92,V(-.02,.60,0)+d*r*1.05,V(-.02,.52,0)+d*r*1.03,V(-.015,.462-.014*(i%3),0)+d*r*(1.10+.05*f)],7)
        lk.append(tube(pts,[.045,.05,.053,.050,.041,.027,.008]))
    m.add(U(back,*lk,k=.022),HR,(-.30,.40,-.31),(.24,.88,.31),('head','hair',lambda p:np.clip((.60-p[:,1])/.14,0,1)*np.clip((-p[:,0]+.14)/.2,0.25,1)),tris=2300)
    dome0=ell((-.012,.725,0),(.250,.190,.264))
    fr=[]
    for z,x1,y1,w in ((-.180,.112,.545,.034),(-.128,.176,.640,.040),(-.058,.212,.650,.040),(.010,.219,.668,.038),(.072,.208,.650,.040),(.132,.172,.632,.038),(.190,.100,.535,.034)):
        pts=curve([(.09,.790,z*.70),(.178,.745,z*.90),(x1+.010,y1+.055,z*1.01),(x1+.002,y1,z*1.04+(.016 if z>0 else -.012))],8)
        fr.append(tube(pts,[w,w*1.08,w*1.10,w*1.08,w*.98,w*.78,w*.46,.006]))
    bang=U(*fr,k=.010)
    m.add(lambda p:np.where(p[:,1]>.705,np.maximum(bang(p),dome0(p)),bang(p)),HR,(.02,.50,-.27),(.29,.80,.27),'head',tris=1000)
    # ぼうし（クラゲ）
    def dome(p):
        q=p-V(-.012,.725,0); a=np.arctan2(q[:,2],q[:,0]); r=np.hypot(q[:,0]/.262,q[:,2]/.276); w=1+.022*np.cos(a*12)*np.clip(1.1-(q[:,1]/.2),0,1)
        e=ell((0,0,0),(.262,.200,.276))(q/np.stack([w,np.ones(len(p)),w],1)); return e
    shell=I(dome,lambda p:-(p[:,1]-.712),k=.03)
    m.add(shell,TE,(-.31,.68,-.31),(.29,.95,.31),'cap',tris=1500,mat=1)
    def rim(p):
        q=p-V(-.012,.708,0); a=np.arctan2(q[:,2],q[:,0]); R=1+.03*np.cos(a*12); r=np.hypot(q[:,0]/.265,q[:,2]/.280)/R
        return np.hypot((r-1)*.27,(q[:,1]-.010*np.cos(a*12))*.95)-.024
    m.add(rim,TE2,(-.33,.66,-.34),(.31,.76,.34),'cap',tris=1000,mat=1)
    sp=[]
    for a,el,r in ((20,38,.030),(-28,46,.036),(75,40,.028),(-80,34,.030),(130,42,.034),(-130,46,.030),(178,30,.032),(0,72,.026),(-5,20,.020),(50,20,.018),(-55,18,.020)):
        a,el=np.radians(a),np.radians(el); sp.append(sph(V(-.012,.725,0)+V(.262*np.cos(el)*np.cos(a),.2*np.sin(el),.276*np.cos(el)*np.sin(a)),r))
    m.add(skinband(dome,U(*sp),.006,.01),TE2,(-.31,.70,-.31),(.29,.96,.31),'cap',tris=700,mat=1)
    for z in (1,-1):
        A=V(-.015,.845,.150*z); B=V(-.030,1.005,.205*z); d=(B-A)/L(B-A); sd=np.cross(d,V(1,0,0)); sd/=L(sd)
        def ear(p,A=A,d=d,sd=sd,s0=1.):
            q=p-A; h=q@d; w=np.clip(1-h/.172,0,1); a=np.abs(q@sd)/(.082*s0); e=q@V(1,0,0)/(.046)
            return np.maximum(np.maximum((np.sqrt(a**2+e**2)-w**.80)*.040,h-.166),-h-.03)
        m.add(off(ear,.006),WH,(-.13,.78,min(.03*z,.31*z)),(.08,1.06,max(.03*z,.31*z)),'cap',tris=330)
        def inn(p,A=A,d=d,sd=sd):
            q=p-A-d*.012; h=q@d; w=np.clip(1-h/.128,0,1); a=np.abs(q@sd)/.050; return np.maximum(np.maximum((a-w**.85)*.04,h-.122),-h+.02)
        m.add(I(skinband(off(ear,.006),inn,.004,.008),lambda p:-(p[:,0]+.01)),'#FFA3B5',(-.05,.82,min(.03*z,.31*z)),(.08,1.03,max(.03*z,.31*z)),'cap',res=.006,tris=150)
    # ヘッドホン
    bd=curve([(-.015,.62,.268),(-.018,.73,.290),(-.02,.86,.226),(-.02,.927,.10),(-.02,.940,0),(-.02,.927,-.10),(-.02,.86,-.226),(-.018,.73,-.290),(-.015,.62,-.268)],33)
    m.add(tube(bd,.017),BK,(-.06,.58,-.34),(.03,1.0,.34),'cap',tris=420,mat=1)
    m.add(mirz(cyl((-.005,.615,.258),.072,.030,.018,ax=2)),BK,(-.09,.52,-.31),(.09,.71,.31),'head',tris=520,mat=1)
    m.add(mirz(torus((-.005,.615,.290),.040,.009,ax=2)),TE,(-.07,.55,-.31),(.07,.68,.31),'head',tris=360,mat=1)
    # 顔
    fx=lambda y,z:.0
    def onface(c,rx,ry,h,col,bone,n=150,mat=1,k=.004):
        z,y=c; reg=lambda p:(np.hypot((p[:,2]-z)/rx,(p[:,1]-y)/ry)-1)*min(rx,ry)
        m.add(I(skinband(head,reg,h,k),lambda p:-(p[:,0]-.05)),col,(.10,y-ry-.02,z-rx-.02),(.24,y+ry+.02,z+rx+.02),bone,res=.0045,tris=n,mat=mat,cull=False,ao=False)
    for z in (1,-1):
        e=.088*z
        onface((e,.628),.038,.050,.0050,'#1B3E57','eO',170)
        onface((e,.619),.031,.038,.0068,'#29B3C4','eO',130)
        onface((e,.630),.017,.024,.0084,'#123047','eO',90)
        onface((e-.013,.650),.0135,.0150,.0110,'#FFFFFF','eO',80)
        onface((e+.014,.605),.0070,.0070,.0100,'#FFFFFF','eO',40)
        arc=curve([(0,.612,e-.040),(0,.640,e-.022),(0,.649,e),(0,.640,e+.022),(0,.612,e+.040)],13)
        ar2=lambda p,A=arc: tube(np.c_[np.zeros(len(A)),A[:,1],A[:,2]],.0085)(np.c_[np.zeros(len(p)),p[:,1],p[:,2]])
        m.add(I(skinband(head,ar2,.0065,.003),lambda p:-(p[:,0]-.05)),'#1B3E57',(.10,.59,e-.06),(.24,.67,e+.06),'eC',res=.0045,tris=220,mat=1,cull=False,ao=False)
        onface((.128*z,.572),.026,.016,.0040,'#FF9E94','head',70,0)
    def mouth(y,w,h,bone,tong):
        reg=lambda p:(np.hypot(p[:,2]/w,(p[:,1]-y)/h)-1)*min(w,h)
        cutt=lambda p:np.maximum(reg(p),(p[:,1]-(y+h*.45))) if tong else reg(p)
        m.add(I(skinband(head,cutt,.0055,.004),lambda p:-(p[:,0]-.05)),'#8E2B3C',(.10,y-h-.02,-w-.02),(.24,y+h+.02,w+.02),bone,res=.0045,tris=170,mat=0,cull=False,ao=False)
        t=lambda p:np.maximum(cutt(p)+.006,(np.hypot(p[:,2]/(w*.75),(p[:,1]-(y-h*.75))/(h*.8))-1)*w*.7)
        m.add(I(skinband(head,t,.0085,.004),lambda p:-(p[:,0]-.05)),'#FF7F8A',(.10,y-h-.02,-w-.02),(.24,y+h,w+.02),bone,res=.0045,tris=90,mat=1,cull=False,ao=False)
    mouth(.538,.044,.042,'mA',True); mouth(.545,.020,.022,'mO',False)
    sm=curve([(0,.556,-.030),(0,.543,-.014),(0,.540,0),(0,.543,.014),(0,.556,.030)],9)
    m.add(I(skinband(head,lambda p:tube(sm,.0062)(np.c_[np.zeros(len(p)),p[:,1],p[:,2]]),.0055,.003),lambda p:-(p[:,0]-.05)),'#8E2B3C',(.1,.52,-.05),(.24,.58,.05),'mS',res=.0045,tris=130,cull=False,ao=False)
    # 体
    shirt=U(loftY([.262,.30,.36,.405,.435],[.088,.090,.082,.074,.045],[.105,.106,.098,.090,.055]),k=0)
    m.add(shirt,WH,(-.12,.24,-.14),(.12,.46,.14),('hips','chest',lambda p:(p[:,1]-.26)/.07),tris=420)
    m.add(ell((0,.262,0),(.072,.05,.088)),SK,(-.09,.20,-.10),(.09,.32,.10),'hips',tris=120)
    m.add(torus((0,.452,0),.046,.010),BK,(-.07,.43,-.07),(.07,.47,.07),'chest',tris=160,mat=1)
    for sd,z in (('R',1),('L',-1)):
        lo=lambda a,b:(a[0],a[1],min(a[2]*z,b[2]*z)); hi=lambda a,b:(b[0],b[1],max(a[2]*z,b[2]*z))
        a,b,c=V(0,.415,.075*z),V(0,.345,.155*z),V(0,.275,.215*z)
        m.add(I(cap(a,a+(b-a)*.95,.044,.056),lambda p,a=a,b=b:((p-(a+(b-a)*.80))@((b-a)/L(b-a))),k=.012),WH,lo((-.07,.32,.03),0) if False else (-.07,.31,min(.03*z,.22*z)),(.07,.47,max(.03*z,.22*z)),('chest','au'+sd,lambda p,z=z:(p[:,2]*z-.055)/.05),tris=240)
        arm=U(cap(a,b,.031,.029),cap(b,c,.029,.026),k=.01)
        m.add(arm,SK,(-.05,.24,min(.06*z,.26*z)),(.05,.44,max(.06*z,.26*z)),('au'+sd,'al'+sd,lambda p,b=b,c=c:.5+((p-b)@((c-V(0,.415,.075*(1 if b[2]>0 else -1)))/L(c-V(0,.415,.075*(1 if b[2]>0 else -1)))))/.05),tris=300)
        dr=(c-b)/L(c-b); hc=c+dr*.024
        hand=U(ell(hc,(.036,.036,.034)),cap(hc,hc+V(.034,.004,-.012*z)*1.2,.014,.012),cap(hc,hc+dr*.036+V(.008,0,0),.022,.017),k=.014)
        m.add(hand,SK,(-.06,.17,min(.17*z,.32*z)),(.09,.31,max(.17*z,.32*z)),'ha'+sd,tris=240)
        if sd=='R':
            ax=V(1,.12,0)/L(V(1,.12,0)); hh=hc+dr*.018
            m.add(cap(hh-ax*.085,hh+ax*.065,.014,.021),BK,(-.12,.15,.14),(.14,.32,.32),'haR',tris=170,mat=1)
            m.add(sph(hh+ax*.098,.036),'#AEBBC9',(.02,.15,.14),(.19,.34,.34),'haR',tris=240,mat=1)
            m.add(torus((0,0,0),.033,.006,ax=0) if False else (lambda p,c0=hh+ax*.076,ax=ax: np.hypot(L((p-c0)-((p-c0)@ax)[:,None]*ax,axis=1)-.031,(p-c0)@ax)-.006),TE,(.02,.15,.14),(.19,.34,.34),'haR',tris=140,mat=1)
    # ハーネスとタンク
    st=mirz(lambda p:np.maximum(np.abs(p[:,2]-.058)-.013,-(p[:,1]-.30)))
    m.add(I(skinband(shirt,st,.007,.006),lambda p:p[:,1]-.45),BK,(-.13,.28,-.12),(.13,.47,.12),'chest',tris=520,mat=1)
    m.add(I(skinband(shirt,lambda p:np.maximum(np.abs(p[:,1]-.345)-.010,np.abs(p[:,2])-.06),.0065,.005),lambda p:-p[:,0]),BK,(.0,.32,-.08),(.13,.37,.08),'chest',tris=120,mat=1)
    m.add(cap((-.135,.275,0),(-.135,.405,0),.050,.050),TK,(-.21,.20,-.07),(-.07,.48,.07),'chest',tris=420,mat=1)
    m.add(U(cap((-.135,.45,0),(-.135,.485,0),.017,.017),cap((-.135,.482,-.025),(-.135,.482,.030),.012),k=.006),BK,(-.18,.43,-.05),(-.09,.52,.06),'chest',tris=150,mat=1)
    m.add(U(torus((-.135,.30,0),.051,.007),torus((-.135,.375,0),.051,.007)),BK,(-.21,.28,-.07),(-.06,.39,.07),'chest',tris=300,mat=1)
    # ズボンとくつ
    hip=ell((0,.225,0),(.088,.050,.112))
    m.add(U(hip,k=.02),PT,(-.11,.16,-.13),(.11,.29,.13),'hips',tris=260)
    m.add(torus_ell((0,.250,0),.083,.103,.010),BK,(-.11,.22,-.13),(.11,.28,.13),'hips',tris=260,mat=1)
    for sd,z in (('R',1),('L',-1)):
        zr=lambda a,b:(min(a*z,b*z),max(a*z,b*z)); z0,z1=zr(-.03,.15)
        leg=U(cap((0,.215,.052*z),(0,.135,.058*z),.054,.056),cap((0,.135,.058*z),(0,.066,.062*z),.056,.062),k=.01)
        leg=I(leg,lambda p:-(p[:,1]-.045),k=.012)
        m.add(leg,PT,(-.09,.03,z0),(.09,.28,z1),('lu'+sd,'ll'+sd,lambda p:.5-(p[:,1]-.135)/.06),tris=360)
        m.add(box((-.005,.135,.115*z),(.034,.032,.014),.010),'#4B5B7C',(-.06,.09,min(.08*z,.15*z)),(.06,.18,max(.08*z,.15*z)),('lu'+sd,'ll'+sd,lambda p:.5-(p[:,1]-.135)/.06),tris=110)
        shoe=I(ell((.018,.022,.062*z),(.085,.050,.050)),lambda p:-(p[:,1]-.012),k=.01)
        m.add(shoe,TE,(-.08,-.01,z0),(.13,.09,z1),'ft'+sd,tris=200)
        m.add(I(ell((.018,.010,.062*z),(.092,.030,.056)),lambda p:np.abs(p[:,1]-.010)-.012,k=.006),WH,(-.09,-.01,z0),(.13,.04,z1),'ft'+sd,tris=170)
    m.build()
def loftY(ys,rx,rz):
    f=loft(ys,rx,rz,p=2.3); return lambda p:f(np.c_[p[:,1],p[:,0],p[:,2]])
def torus_ell(c,a,b,r):
    c=np.array(c,float)
    return lambda p:np.hypot((np.hypot((p[:,0]-c[0])/a,(p[:,2]-c[2])/b)-1)*min(a,b),p[:,1]-c[1])-r
if __name__=='__main__': make()
