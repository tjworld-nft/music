# 担当B：ねんどの生き物（関数名=モデル名）
from fish import *
import build as _bd
TAU=2*np.pi
class _FS:   # 三角の数を、頼んだ数まで減らす（形は build がもう一度 面にもどす）
    @staticmethod
    def simplify(v,t,target_count,agg=2):
        import fast_simplification as fs0
        for a in (agg,3,4,5,6,8):
            v2,t2=fs0.simplify(v,t,target_count=target_count,agg=a)
            if len(t2)<=target_count*1.15: break
        return v2,t2
_bd.fs=_FS
def eyef(m,x,y,z,r,bind,yaw=0,pitch=0,iris='#1B2430',ring='#FFFFFF',res=.007,both=True,k=(.66,.30)):
    """前（+X）を向いた目玉。yaw=外への向き bind は {'R','L'} の2つでもよい"""
    for sd,s in ((('R',1),('L',-1)) if both else (('R',1),)):
        b=bind[sd] if isinstance(bind,dict) else bind; c=np.array((x,y,z*s)); a=np.radians(yaw*s); e=np.radians(pitch); d=np.array((np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)))
        lo=tuple(c-r*1.5); hi=tuple(c+r*1.5)
        m.add(sph(c,r),ring,lo,hi,b,res=res,tris=240,mat=1,ao=False,cull=False)
        m.add(sph(c+d*r*(1.06-k[0]*.86),r*k[0]),iris,lo,hi,b,res=res*.8,tris=175,mat=1,ao=False,cull=False)
        up=np.array((0,1,0)); sdv=np.cross(d,up); sdv/=np.linalg.norm(sdv)
        m.add(sph(c+d*r*1.02+up*r*.30-sdv*r*.22,r*k[0]*.34),'#FFFFFF',lo,hi,b,res=res*.6,tris=50,mat=1,ao=False,cull=False)
def lerpw(ax,a,b): return lambda p:np.clip((p[:,ax]-a)/(b-a),0,1)
def bbox(P,r): P=np.array(P); return tuple(P.min(0)-r),tuple(P.max(0)+r)
class MB(Model):   # bind に式（p -> 骨a, 骨b, 重み）も使える
    def weights(s,bind,p): return bind(p) if callable(bind) else Model.weights(s,bind,p)
    def chain(s,names,at,fn):   # fn(p)=道のり。at=それぞれの骨の道のり
        at=np.array(at,float); ids=np.array([s.names[n] for n in names])
        def w(p): u=np.interp(fn(p),at,np.arange(len(at))); i=np.minimum(u.astype(int),len(at)-2); return ids[i],ids[i+1],np.clip(u-i,0,1)
        return w
def near(P):   # 線までの近さと、道のり 0..1
    P=np.array(P,float); sg=np.linalg.norm(np.diff(P,axis=0),axis=1); cu=np.r_[0,np.cumsum(sg)]/sg.sum()
    def f(p):
        d=np.full(len(p),1e9); u=np.zeros(len(p))
        for i in range(len(P)-1):
            ab=P[i+1]-P[i]; t=np.clip(((p-P[i])@ab)/max(ab@ab,1e-12),0,1); e=np.linalg.norm(p-P[i]-t[:,None]*ab,axis=1); k=e<d; d[k]=e[k]; u[k]=(cu[i]+(cu[i+1]-cu[i])*t)[k]
        return d,u
    return f
def tubef(P,R,rib=0,amp=.06):   # R は 0..1 の表。rib=ふしの数
    N=near(P); from_=np.linspace(0,1,len(R))
    def f(p): d,u=N(p); r=np.interp(u,from_,R); return (d-r*(1+(amp*np.cos(u*TAU*rib) if rib else 0)))*.9
    f.u=lambda p:N(p)[1]; return f
def smile(m,body,x0,y,w,h,bind,z=0,r=.009,c='#22222E',depth=.012):
    sm=curve([(0,y+h,z-w),(0,y+h*.25,z-w*.5),(0,y,z),(0,y+h*.25,z+w*.5),(0,y+h,z+w)],11)
    m.add(skinband(body,lambda p:tube(sm,r)(np.c_[np.zeros(len(p)),p[:,1],p[:,2]]),depth,.004),c,(x0,y-.04,z-w-.04),(x0+.25,y+h+.04,z+w+.04),bind,res=.0065,tris=140,mat=1,cull=False,ao=False)
def lipz(m,b,pts,bind,c='#8A2A3C',r=.0085):   # 魚の口：横から見える線（左右）
    P=curve([(x,y,0) for x,y in pts],7); lo,hi=bbox(P,.05); lo=(lo[0],lo[1],-.09); hi=(hi[0],hi[1],.09)
    m.add(skinband(b,lambda p:tube(P,r)(np.c_[p[:,0],p[:,1],np.zeros(len(p))]),.006,.004),c,lo,hi,bind,res=.006,tris=140,mat=1,cull=False,ao=False)
def otohimeebi():
    m=MB('otohimeebi',.0105); m.bone('root',(0,0,0)); m.bone('body',(.05,.32,0),'root'); m.bone('k0',(-.12,.40,0),'body'); m.bone('k1',(-.30,.40,0),'k0'); m.bone('k2',(-.43,.28,0),'k1')
    W='#FFFDF6';R='#F0332E';LL='#CFC8FF'
    # 胴：頭から しっぽへ、紅白の帯
    Q=curve([(.24,.37,0),(.10,.385,0),(-.08,.42,0),(-.25,.425,0),(-.39,.35,0),(-.47,.22,0)],22); bd=tubef(Q,[.075,.118,.135,.130,.118,.108,.098,.085,.070,.050],rib=0); u=bd.u
    ch=m.chain(['body','k0','k1','k2'],[.26,.50,.74,.93],u); B=((-.60,.10,-.18),(.40,.60,.18))
    bh=U(bd,ell((.215,.385,0),(.130,.120,.122)),k=.05); m.add(bh,W,*B,ch,tris=900,mat=1)
    def bands(L): return lambda p:(lambda q:np.min([np.abs(q-c)-w for c,w in L],axis=0)*.85)(u(p))
    m.add(skinband(bh,bands([(.245,.052),(.50,.055),(.70,.050),(.885,.045)]),.010,.012),R,*B,ch,tris=760,mat=1)
    fan=U(*[rot(ell((-.545,.165,0),(.095,.022,.045)),1,a,(-.46,.20,0)) for a in (-52,-24,0,24,52)],k=.012); fan=rot(fan,2,28,(-.46,.21,0))
    m.add(fan,R,(-.72,.0,-.18),(-.36,.30,.18),'k2',tris=330,mat=1)
    # 顔
    smile(m,bh,.20,.335,.040,.020,'body',r=.010)
    for s in (1,-1): m.add(skinband(bh,lambda p,s=s:(np.hypot((p[:,2]-.078*s)/.022,(p[:,1]-.352)/.016)-1)*.015,.006,.004),'#FF9CA8',(.22,.30,.078*s-.04),(.40,.40,.078*s+.04),'body',res=.007,tris=50,mat=1,cull=False,ao=False)
    for sd,s in (('R',1),('L',-1)):
        Z=lambda P:[(x,y,z*s) for x,y,z in P]
        m.add(cap((.235,.45,.055*s),(.262,.510,.078*s),.028,.026),R,(.18,.40,min(.0,.14*s)),(.33,.56,max(.0,.14*s)),'body',tris=90,mat=1)
        # 大きなハサミ脚（紅白）
        A=(.12,.31,.08*s);E=(.21,.335,.33*s);H=(.27,.50,.475*s); m.bone('a'+sd,A,'body'); m.bone('c'+sd,E,'a'+sd); m.bone('h'+sd,H,'c'+sd); m.bone('f'+sd,(.29,.63,.462*s),'h'+sd)
        P1=[A,(.17,.30,.21*s),E]; t1=tubef(curve(P1,8),[.036,.048,.054]); lo,hi=bbox(P1,.08); m.add(t1,W,lo,hi,'a'+sd,tris=170,mat=1); m.add(skinband(t1,lambda p,t=t1:np.abs(t.u(p)-.60)*.27-.050,.008,.008),R,lo,hi,'a'+sd,res=.0085,tris=150,mat=1)
        P2=[E,(.245,.40,.43*s),H]; t2=tubef(curve(P2,8),[.054,.062,.064]); lo,hi=bbox(P2,.09); m.add(t2,W,lo,hi,'c'+sd,tris=180,mat=1); m.add(skinband(t2,lambda p,t=t2:np.abs(t.u(p)-.52)*.24-.050,.008,.008),R,lo,hi,'c'+sd,res=.0085,tris=160,mat=1)
        pm=U(ell((.288,.585,.495*s),(.064,.108,.076)),tube(Z(curve([(.29,.64,.52),(.295,.73,.535),(.295,.82,.505)],6)),np.linspace(.040,.016,6)),k=.04); lo=(.19,.44,min(.38*s,.62*s)); hi=(.38,.88,max(.38*s,.62*s))
        m.add(pm,W,lo,hi,'h'+sd,tris=330,mat=1); m.add(skinband(pm,lambda p:np.abs(p[:,1]-.585)-.046,.008,.010),R,lo,hi,'h'+sd,tris=230,mat=1)
        m.add(tube(Z(curve([(.29,.63,.462),(.295,.73,.435),(.295,.815,.468)],6)),np.linspace(.034,.014,6)),W,(.2,.56,min(.38*s,.52*s)),(.38,.86,max(.38*s,.52*s)),'f'+sd,tris=120,mat=1,ao=False)
        # 細い歩く足
        for i,(x0,x1) in enumerate(((.10,.20),(.02,-.02),(-.05,-.20))):
            P=Z(curve([(x0,.32,.07),((x0+x1)/2,.30,.19),(x1,.16,.27),(x1*1.1,.012,.30)],9)); m.bone(f'l{sd}{i}',(x0,.32,.07*s),'body'); lo,hi=bbox(P,.04)
            m.add(tube(P,[.020,.020,.020,.019,.018,.017,.016,.015,.012]),LL,lo,hi,f'l{sd}{i}',res=.008,tris=76,mat=1)
        # 長い白いひげ 3本ずつ
        for i,(a,b,c) in enumerate((((.255,.70,.085),(.32,.96,.24),(.22,1.17,.46)),((.215,.60,.17),(.36,.80,.42),(.42,.90,.68)),((.18,.72,.05),(.06,.99,.13),(-.16,1.17,.22)))):
            P=Z(curve([(.215,.475,.018),a,b,c],12)); n=f'w{sd}{i}'; m.bone(n+'a',P[0],'body'); m.bone(n+'b',P[5],n+'a'); lo,hi=bbox(P,.03); t=tubef(P,[.014,.0125,.0115,.0105,.009])
            m.add(t,W,lo,hi,m.chain([n+'a',n+'b'],[.30,.62],t.u),res=.0065,tris=84,mat=1,ao=False,cull=False)
    eyef(m,.278,.538,.086,.064,'body',yaw=16,pitch=0); m.build()
def seahorse(name,Q,R,rib,BD,LT,FN,hd,extra):
    m=MB(name,.0095); m.bone('root',(0,0,0)); m.bone('b',(0,.44,0),'root'); m.bone('h',hd['neck'],'b'); par='b'
    for j,i in enumerate(hd['k']): m.bone(f'k{j}',(Q[i][0],Q[i][1],0),par); par=f'k{j}'
    m.bone('d',extra['fin'][0]+(0,),'b')
    C=curve([(x,y,0) for x,y in Q],34); bd=tubef(C,R,rib=rib,amp=.085); u=bd.u; near_=near(C); lo,hi=bbox(C,.17)
    at=[near_(np.array([[Q[i][0],Q[i][1],0.]]))[1][0] for i in hd['k']]; un=near_(np.array([hd['neck']],float))[1][0]
    ch=m.chain(['h','b','k0','k1','k2'],[un-.03,un+.10,at[0]+.02,at[1],at[2]],u)
    m.add(bd,BD,lo,hi,ch,tris=2100,mat=1)
    if extra.get('belly'):
        c,r=extra['belly']; by=ell(c+(0,),r); m.add(by,LT,(c[0]-.2,c[1]-.22,-.2),(c[0]+.2,c[1]+.22,.2),'b',tris=300,mat=1)
    if extra.get('spots'): m.add(skinband(bd,U(*[sph((x,y,z),r) for x,y,z,r in extra['spots']]),.009,.008),LT,lo,hi,ch,tris=520,mat=1)
    m.add(hd['f'],BD,*hd['box'],'h',tris=620,mat=1)
    for f,c,l,h_,t in hd['more']: m.add(f,c,l,h_,'h',tris=t,mat=1,res=.008)
    o,pts=extra['fin']; m.add(mv(fin(pts,.018,.009,ribs=22,ribdir=(.05,0)),o+(0,)),FN,(o[0]-.2,o[1]-.16,-.05),(o[0]+.08,o[1]+.16,.05),'d',tris=220)
    x,y,z=hd['pec']; pec(m,FN,(x,y,z),[(.01,.02),(-.05,.05),(-.095,.02),(-.09,-.03),(-.03,-.035)],th=.014,tilt=15,sweep=-35,par='h',tris=90)
    x,y,z,r=hd['eye']; eyef(m,x,y,z-r*.42,r*1.04,'h',yaw=74,pitch=4); m.build()
def tatsunootoshigo():
    Y='#FFC21C'; LT='#FFE68A'; O='#FF8A1F'
    Q=[(.03,.79),(-.055,.70),(-.055,.58),(-.015,.46),(-.01,.34),(-.065,.235),(-.085,.135),(-.025,.055),(.065,.050),(.110,.115),(.070,.170),(.022,.142)]
    f=U(rot(ell((.075,.825,0),(.105,.088,.074)),2,-12,(.075,.825,0)),cap((.12,.805,0),(.285,.755,0),.036,.031),sph((.292,.753,0),.040),k=.035)
    cr=U(*[cap((.045,.89,0),(.045+.045*np.cos(a)-.02,.965,.045*np.sin(a)),.026,.017) for a in np.arange(5)/5*TAU],k=.015)
    seahorse('tatsunootoshigo',Q,[.058,.075,.108,.122,.100,.066,.050,.042,.036,.030,.024,.018],15,Y,LT,O,
        dict(neck=(-.02,.735,0),k=(4,6,8),f=f,box=((-.06,.70,-.12),(.36,.96,.12)),pec=(-.005,.775,.066),eye=(.090,.845,.056,.046),
             more=[(cr,O,(-.08,.85,-.1),(.13,1.01,.1),330),(cap((.322,.752,-.012),(.322,.752,.012),.013),'#7A3A10',(.29,.72,-.05),(.36,.79,.05),50)]),
        dict(belly=((.062,.415),(.105,.140,.108)),fin=((-.115,.50),[(.02,.075),(-.06,.105),(-.105,.04),(-.105,-.04),(-.06,-.10),(.02,-.07)])))
def tatsunoitoko():
    BR='#A3553F'; LT='#FFE9C6'; O='#FF9C6B'
    Q=[(.055,.86),(-.015,.77),(-.050,.63),(-.055,.48),(-.035,.33),(-.005,.20),(.030,.095),(.095,.040),(.150,.080),(.125,.130)]
    f=U(rot(ell((.085,.885,0),(.095,.066,.058)),2,-6,(.085,.885,0)),cap((.13,.872,0),(.25,.85,0),.031,.028),sph((.256,.849,0),.035),k=.03)
    tf=U(cap((.045,.94,0),(.02,1.0,0),.022,.012),cap((.075,.945,0),(.085,.995,0),.018,.010),k=.01)
    seahorse('tatsunoitoko',Q,[.050,.062,.076,.076,.062,.050,.040,.032,.025,.018],19,BR,LT,O,
        dict(neck=(.0,.80,0),k=(4,5,6),f=f,box=((-.06,.78,-.12),(.32,1.0,.12)),pec=(.02,.855,.052),eye=(.095,.902,.044,.040),
             more=[(tf,LT,(-.03,.90,-.06),(.13,1.04,.06),110),(cap((.284,.848,-.010),(.284,.848,.010),.011),'#4A2218',(.25,.81,-.05),(.33,.89,.05),50)]),
        dict(fin=((-.105,.47),[(.02,.06),(-.045,.075),(-.075,.02),(-.075,-.03),(-.045,-.075),(.02,-.05)]),spots=[(-.04,.72,.06,.040),(-.03,.72,-.06,.040),(-.09,.58,.05,.036),(-.09,.57,-.05,.036),(.01,.56,.05,.034),(.01,.55,-.05,.034),(-.05,.44,.07,.034),(-.05,.43,-.07,.034),(-.02,.33,.06,.030),(-.02,.32,-.06,.030),(0,.21,.05,.026),(0,.20,-.05,.026)]))
def kaeruankou():
    m=MB('kaeruankou',.0115); m.bone('root',(0,0,0)); m.bone('body',(0,.30,0),'root'); m.bone('jaw',(.13,.24,0),'body'); m.bone('l0',(.155,.555,0),'body'); m.bone('l1',(.235,.745,0),'l0'); m.bone('l2',(.36,.80,0),'l1'); m.bone('t',(-.26,.32,0),'body')
    O='#FF9A1F';F='#FFC933';DK='#C9571B';RD='#8E1F35'
    bd=U(ell((.0,.325,0),(.295,.255,.215)),ell((.13,.40,0),(.17,.185,.18)),ell((-.24,.30,0),(.17,.115,.085)),k=.12)
    m.add(bd,O,(-.48,.0,-.30),(.42,.68,.30),'body',tris=1000)
    # 口：中（こい赤）と、あご
    mo=skinband(bd,lambda p:(np.hypot(p[:,2]/.130,(p[:,1]-.310)/.095)-1)*.09,.012,.012); m.add(mo,RD,(.12,.20,-.2),(.42,.48,.2),'body',tris=260,mat=1)
    ul=curve([(.215,.375,-.168),(.300,.415,-.095),(.330,.428,0),(.300,.415,.095),(.215,.375,.168)],13); m.add(tube(ul,[.012,.020,.026,.028,.028,.028,.028,.028,.028,.028,.026,.020,.012]),O,(.12,.32,-.24),(.42,.50,.24),'body',tris=300,ao=False,cull=False)
    jw=I(ell((.215,.285,0),(.135,.125,.168)),lambda p:p[:,1]-.395+.035*np.clip(np.abs(p[:,2])/.15,0,1)**2,k=.018)
    m.add(jw,O,(.04,.12,-.22),(.44,.46,.22),'jaw',tris=420,ao=False,cull=False)
    lp=curve([(.238,.366,-.158),(.312,.374,-.090),(.340,.372,0),(.312,.374,.090),(.238,.366,.158)],13); m.add(tube(lp,[.010,.015,.018,.020,.020,.020,.020,.020,.020,.020,.018,.015,.010]),DK,(.18,.26,-.22),(.42,.46,.22),'jaw',tris=260,ao=False,cull=False)
    # つりざおとルアー
    P=curve([(.150,.54,0),(.175,.66,0),(.245,.755,0),(.35,.79,0),(.43,.765,0)],14); t=tubef(P,[.026,.021,.018,.016,.014]); lo,hi=bbox(P,.05)
    m.add(t,F,lo,hi,m.chain(['l0','l1','l2'],[.10,.48,.85],t.u),res=.008,tris=240)
    lu=U(sph((.45,.735,0),.045),*[tube(curve([(.45,.725,0),(.45+.05*np.cos(a),.670,.05*np.sin(a)),(.45+.085*np.cos(a),.625,.085*np.sin(a))],5),[.030,.030,.028,.024,.018]) for a in np.arange(4)/4*TAU+.6],k=.02)
    m.add(lu,'#FF6F91',(.30,.56,-.15),(.60,.80,.15),'l2',res=.009,tris=380,mat=1)
    # 背のとげ2つ・背びれ・しりびれ・尾
    m.add(U(rot(ell((.075,.60,0),(.050,.105,.030)),2,22,(.075,.56,0)),rot(ell((-.045,.605,0),(.070,.110,.034)),2,34,(-.045,.56,0)),k=.02),F,(-.24,.46,-.08),(.18,.76,.08),'body',tris=290)
    m.add(fin([(-.06,.54),(-.12,.665),(-.24,.67),(-.335,.565),(-.355,.44),(-.30,.38),(-.18,.46)],.030,.012,ribs=26,ribdir=(-.10,.25)),F,(-.42,.34,-.06),(.0,.74,.06),'body',tris=340)
    m.add(fin([(-.12,.12),(-.20,.03),(-.32,.045),(-.37,.13),(-.31,.21),(-.18,.19)],.028,.012,ribs=20,ribdir=(-.12,.3)),F,(-.44,-.02,-.06),(-.06,.28,.06),'body',tris=230)
    m.add(fin([(-.33,.355),(-.45,.43),(-.565,.415),(-.61,.31),(-.565,.205),(-.45,.19),(-.33,.255)],.030,.012,ribs=20,ribdir=(-.20,.305)),F,(-.66,.13,-.06),(-.28,.50,.06),'t',tris=300)
    # 足のような胸びれと腹びれ
    for sd,s in (('R',1),('L',-1)):
        Z=lambda P:[(x,y,z*s) for x,y,z in P]; m.bone('p'+sd,(-.06,.22,.17*s),'body'); m.bone('v'+sd,(.10,.12,.09*s),'body')
        P=Z(curve([(-.06,.235,.16),(-.115,.175,.25),(-.075,.075,.29)],6)); toe=[cap(P[-1],(-.075+.115*np.cos(a),.022,(.29+.095*np.sin(a))*s),.034,.024) for a in (-1.0,-.35,.3,.95)]
        lo=(-.24,-.03,min(.08*s,.44*s)); hi=(.12,.31,max(.08*s,.44*s)); m.add(U(tube(P,[.055,.052,.048,.045,.042,.040]),*toe,k=.03),F,lo,hi,'p'+sd,tris=340)
        toe=[cap((.145,.055,.125*s),(.145+.085*np.cos(a),.020,(.125+.075*np.sin(a))*s),.030,.021) for a in (-.7,0,.7)]; m.add(U(cap((.10,.14,.085*s),(.145,.055,.125*s),.045,.036),*toe,k=.025),F,(.02,-.03,min(0,.26*s)),(.30,.22,max(0,.26*s)),'v'+sd,tris=185)
        # もよう：まるい目玉もよう
        for (x,y,r) in ((-.10,.36,.045),(.0,.24,.030),(-.21,.30,.030),(-.03,.48,.030)): m.add(skinband(bd,lambda p,x=x,y=y,r=r:np.hypot(p[:,0]-x,p[:,1]-y)-r,.009,.008),DK,(x-.09,y-.09,min(.02*s,.30*s)),(x+.09,y+.09,max(.02*s,.30*s)),'body',tris=58)
    eyef(m,.215,.505,.118,.070,'body',yaw=50,pitch=6); m.build()
def kingyohanadai():
    m=MB('kingyohanadai',.0095); xs=[.42,.22,.02,-.16,-.32,-.52]; m.spine(xs)
    BD='#FF8A1E';FN='#FFBE3A';LN='#B44BE0'
    b=loft([-.36,-.28,-.12,.06,.24,.38,.455],[.050,.062,.128,.172,.160,.095,.022],[.022,.030,.066,.092,.090,.060,.020],[.0,0,.002,.004,.002,-.006,-.012])
    m.add(b,BD,(-.42,-.22,-.12),(.52,.22,.12),'spine',tris=950,mat=1)
    # 深く切れこんだ尾（三日月・両はしが長い）
    m.add(fin([(-.30,.045),(-.40,.085),(-.50,.195),(-.63,.285),(-.71,.310),(-.65,.225),(-.56,.110),(-.500,.0),(-.56,-.110),(-.65,-.225),(-.71,-.310),(-.63,-.285),(-.50,-.195),(-.40,-.085),(-.30,-.045)],.026,.010,ribs=18,ribdir=(-.26,0)),FN,(-.86,-.37,-.05),(-.25,.37,.05),'spine',tris=620)
    # 背びれ＋長いすじ
    m.add(fin([(.22,.135),(.13,.245),(-.02,.255),(-.18,.245),(-.30,.190),(-.30,.100),(-.24,.065),(-.05,.12)],.022,.009,ribs=28,ribdir=(0,-.3)),FN,(-.36,.03,-.05),(.28,.30,.05),'spine',tris=420)
    st=curve([(.175,.170,0),(.150,.290,0),(.060,.400,0),(-.070,.440,0)],12); m.add(tube(st,np.linspace(.020,.012,12)),LN,(-.12,.13,-.05),(.24,.48,.05),'spine',res=.008,tris=220,mat=1)
    m.add(fin([(-.02,-.13),(-.10,-.245),(-.21,-.265),(-.29,-.16),(-.24,-.06),(-.10,-.09)],.022,.009,ribs=22,ribdir=(0,.2)),FN,(-.35,-.31,-.05),(.04,-.03,.05),'spine',tris=280)
    pec(m,FN,(.17,-.030,.084),[(.02,.028),(-.07,.075),(-.19,.055),(-.20,-.02),(-.11,-.065),(-.01,-.035)],tilt=-26,sweep=-24)
    pec(m,FN,(.13,-.145,.03),[(.02,.01),(-.07,.005),(-.21,-.11),(-.18,-.135),(-.05,-.075)],tilt=18,name='pel',ribs=3,tris=120)
    # 目の下から胸びれへの線
    ln=curve([(.345,-.005,0),(.28,-.030,0),(.21,-.055,0)],7); m.add(skinband(b,lambda p:tube(ln,[.010,.014,.015,.015,.014,.013,.010])(np.c_[p[:,0],p[:,1],np.zeros(len(p))]),.008,.006),LN,(.17,-.10,-.12),(.40,.04,.12),'spine',res=.0055,tris=420,mat=1)
    lipz(m,b,[(.362,-.032),(.395,-.056),(.446,-.040)],'s0'); eyef(m,.312,.052,.054,.050,'s0',yaw=78,pitch=4); m.build()
def hanahaze():
    m=MB('hanahaze',.0085); xs=[.42,.22,.02,-.18,-.38,-.58,-.80]; m.spine(xs)
    BD='#8FD0FF';DB='#3B86FF';FN='#E2F4FF';PK='#FF8FB5'
    b=loft([-.42,-.34,-.15,.08,.28,.40,.47],[.042,.052,.074,.088,.090,.068,.020],[.024,.032,.052,.066,.070,.058,.020],[.0,0,0,.0,.002,-.002,-.006])
    m.add(b,BD,(-.48,-.12,-.09),(.53,.12,.09),'spine',tris=900,mat=1)
    # 背中のこい青・ほほの青い線
    m.add(skinband(b,lambda p:.056-.030*np.clip((-p[:,0]-.05)/.35,0,1)+.006*np.cos(p[:,0]*22)-p[:,1],.007,.010),DB,(-.48,.0,-.09),(.43,.12,.09),'spine',res=.007,tris=900,mat=1)
    ln=curve([(.325,-.030,0),(.27,-.024,0),(.21,-.030,0),(.15,-.028,0)],8); m.add(skinband(b,lambda p:tube(ln,.011)(np.c_[p[:,0],p[:,1],np.zeros(len(p))]),.007,.006),DB,(.13,-.07,-.10),(.45,.02,.10),'spine',res=.007,tris=240,mat=1)
    # 尾びれ：扇＋糸のように長いすじ
    m.add(fin([(-.36,.036),(-.45,.085),(-.56,.125),(-.60,.06),(-.585,.0),(-.60,-.06),(-.56,-.125),(-.45,-.085),(-.36,-.036)],.024,.010,ribs=20,ribdir=(-.28,0)),FN,(-.65,-.17,-.05),(-.30,.17,.05),'spine',tris=420)
    T=[tube(curve([(-.565,y0*.92,0),(-.65,y0*1.08,0),(-.77,y1,0),(-.92,y2,0)],9),np.linspace(.0185,.0105,9)) for y0,y1,y2 in ((.110,.150,.135),(.052,.072,.050),(.0,.0,-.02),(-.052,-.074,-.095),(-.110,-.158,-.185))]
    m.add(U(*T),'#FFFFFF',(-.96,-.24,-.04),(-.50,.21,.04),'spine',res=.0075,tris=620,mat=1)
    # 背びれ2枚・しりびれ
    m.add(fin([(.17,.070),(.13,.225),(.085,.245),(.02,.160),(-.03,.070)],.020,.009,ribs=20,ribdir=(.08,-.1)),FN,(-.08,.02,-.05),(.22,.27,.05),'spine',tris=260)
    m.add(fin([(-.045,.055),(-.07,.135),(-.20,.130),(-.345,.115),(-.36,.045),(-.20,.045)],.020,.009,ribs=26,ribdir=(-.1,-.4)),FN,(-.40,.02,-.05),(.0,.17,.05),'spine',tris=260)
    m.add(fin([(-.045,-.055),(-.07,-.130),(-.20,-.125),(-.345,-.110),(-.36,-.045),(-.20,-.045)],.020,.009,ribs=26,ribdir=(-.1,.4)),FN,(-.40,-.17,-.05),(.0,-.02,.05),'spine',tris=260)
    pec(m,FN,(.215,-.022,.056),[(.012,.020),(-.045,.050),(-.110,.030),(-.115,-.020),(-.065,-.045),(-.008,-.022)],th=.014,tilt=-24,sweep=-30,tris=120)
    lipz(m,b,[(.372,-.020),(.405,-.042),(.462,-.030)],'s0',c='#2A5BC4',r=.0075); eyef(m,.345,.032,.040,.048,'s0',yaw=78,pitch=4)
    m.add(mirz(lambda p:np.maximum(b(p)-.006,(np.hypot((p[:,0]-.350)/.018,(p[:,1]+.046)/.012)-1)*.012)),PK,(.28,-.07,-.09),(.37,-.0,.09),'s0',res=.006,tris=60,mat=1,cull=False,ao=False); m.build()
def hanaginchaku():
    m=MB('hanaginchaku',.0115); m.bone('root',(0,0,0)); m.bone('tube',(0,.10,0),'root'); m.bone('c',(0,.40,0),'tube'); m.bone('in',(0,.46,0),'c')
    SA='#F6E2B0';TB='#D9A566';PU='#A65BE6';LP='#F0CFFF';DP='#5E2FB0'
    m.add(lambda p:ell((0,.0,0),(.34,.085,.34)*np.ones(3))(p)-.006*np.cos(p[:,0]*30)*np.cos(p[:,2]*26),SA,(-.42,-.02,-.42),(.42,.16,.42),'root',tris=640)
    prof=lambda y:np.interp(y,[0,.10,.22,.34,.43,.47],[.150,.140,.150,.162,.172,.165]); tb=lambda p:np.maximum(np.hypot(p[:,0],p[:,2])-prof(p[:,1])*(1+.030*np.cos(p[:,1]*88)),np.maximum(p[:,1]-.455,-p[:,1]))*.85
    m.add(S(tb,lambda p:np.maximum(np.hypot(p[:,0],p[:,2])-.120,.36-p[:,1]),k=.03),TB,(-.22,.0,-.22),(.22,.50,.22),'tube',tris=700)
    # 花の芯
    m.add(ell((0,.44,0),(.130,.075,.130)),DP,(-.16,.35,-.16),(.16,.54,.16),'c',tris=220,mat=1)
    G=[]
    for i in range(12):
        a=i/12*TAU+.13; d=np.array((np.cos(a),0,np.sin(a))); r=.055+.028*(i%2); o=np.array((0,.47,0)); G.append(tube(curve([o+d*r,o+d*(r+.012)+(0,.085,0),o+d*(r+.045)+(0,.165,0)],6),[.026,.025,.024,.022,.019,.014]))
    m.add(U(*G),DP,(-.2,.42,-.2),(.2,.69,.2),'in',tris=580,mat=1)
    # 外の長い触手 14本
    for i in range(14):
        a=i/14*TAU; d=np.array((np.cos(a),0,np.sin(a))); o=np.array((0,.455,0)); m.bone(f'u{i}',o+d*.115,'c'); m.bone(f'v{i}',o+d*.235+(0,.150,0),f'u{i}')
        P=curve([o+d*.105,o+d*.165+(0,.095,0),o+d*.255+(0,.155,0),o+d*.365+(0,.130,0),o+d*.455+(0,.030,0)],13); t=tubef(P,[.034,.035,.034,.031,.027,.022,.015]); lo,hi=bbox(P,.05); ch=m.chain([f'u{i}',f'v{i}'],[.28,.52],t.u)
        m.add(t,PU,lo,hi,ch,tris=140,mat=1,ao=False); m.add(skinband(t,lambda p,t=t:(.70-t.u(p))*.5,.005,.006),LP,lo,hi,ch,res=.009,tris=120,mat=1,ao=False,cull=False)
    # 顔（筒の前）
    eyef(m,.135,.285,.066,.050,'tube',yaw=20,pitch=6); smile(m,tb,.10,.205,.034,.018,'tube',r=.009)
    for s in (1,-1): m.add(skinband(tb,lambda p,s=s:(np.hypot((p[:,2]-.100*s)/.024,(p[:,1]-.222)/.016)-1)*.016,.008,.004),'#FF9C8A',(.04,.17,.100*s-.045),(.20,.27,.100*s+.045),'tube',res=.007,tris=60,mat=1,cull=False,ao=False)
    m.build()
HX=.35   # あなの まん中の高さ
def iwa():
    m=MB('iwa',.0135); m.bone('root',(0,0,0)); GR='#A39DB4';DK='#43355E';PK='#F4A0B4';GN='#8CBF3F'
    body=U(ell((-.03,.33,0),(.28,.38,.37)),ell((.02,.13,.20),(.24,.20,.19)),ell((.0,.12,-.21),(.25,.17,.18)),ell((-.05,.50,.12),(.20,.18,.22)),k=.10)
    lump=lambda p:body(p)-.026*np.sin(p[:,0]*15+1)*np.sin(p[:,1]*14+.4)*np.sin(p[:,2]*15+.6)
    rim=lambda p:np.hypot(np.hypot((p[:,1]-HX)/1.06,p[:,2])-.258,p[:,0]-.205)-.038
    hole=lambda p:np.maximum(np.hypot((p[:,1]-HX)/1.06,p[:,2])-.232,-.17-p[:,0])
    full=I(S(U(lump,rim,k=.05),hole,k=.03),lambda p:-p[:,1],k=.02)
    m.add(full,GR,(-.36,-.02,-.54),(.34,.84,.54),'root',tris=1430)
    m.add(lambda p:np.maximum(np.abs(np.hypot((p[:,1]-HX)/1.06,p[:,2])-.232)-.012,np.maximum(p[:,0]-.185,-.18-p[:,0])),DK,(-.20,.06,-.29),(.22,.64,.29),'root',tris=260,cull=False)
    m.add(cyl((-.165,HX,0),.238,.014,.006,ax=0),DK,(-.20,.06,-.29),(-.13,.64,.29),'root',tris=120,cull=False)
    # ピンクの石灰藻と、みどりの海そう（どちらも三浦の岩にあるもの）
    m.add(skinband(full,(lambda g:lambda p:g(p)-.014*np.sin(p[:,1]*34+p[:,2]*21)*np.sin(p[:,2]*37+p[:,0]*18))(U(sph((.14,.13,.33),.090),sph((.06,.68,.20),.085),sph((.14,.12,-.31),.080),sph((-.02,.46,-.38),.085))),.013,.010),PK,(-.36,-.02,-.54),(.34,.84,.54),'root',tris=360)
    tf=U(*[tube(curve([(x,y,z),(x+.03*np.cos(i),y+.075,z+.03*np.sin(i)),(x+.085*np.cos(i),y+.135,z+.085*np.sin(i))],5),[.024,.026,.024,.020,.012]) for x,y,z,k in ((-.05,.665,-.10,5),) for i in np.arange(k)/k*TAU],k=.01)
    m.add(tf,GN,(-.22,.56,-.28),(.14,.86,.08),'root',tris=300,mat=1); m.build()
def kokeginpo():
    m=MB('kokeginpo',.0095); m.bone('root',(0,0,0)); m.bone('body',(-.16,HX-.02,0),'root'); m.bone('h',(.02,HX,0),'body'); m.bone('jaw',(.085,HX-.035,0),'h')
    for n,s in (('fR',1),('fL',-1)): m.bone(n,(.075,HX+.125,.060*s),'h')
    m.bone('fC',(.040,HX+.112,0),'h')
    BR='#98652F';CR='#F7DDA0';GN='#DCC244';LI='#CC9A5C'; y=HX
    hd=U(ell((.075,y-.005,0),(.125,.118,.122)),ell((.115,y-.035,0),(.105,.082,.108)),tube([(-.045,y-.03,0),(.0,y-.02,0),(.04,y-.01,0)],[.090,.100,.108]),k=.06)
    m.add(hd,BR,(-.20,y-.20,-.18),(.28,y+.18,.18),('body','h',lerpw(0,-.10,.02)),tris=1400,mat=1)
    m.add(skinband(hd,U(*[sph(c,r) for c,r in (((.10,y+.02,.125),.032),((.02,y-.03,.125),.036),((.02,y+.05,-.115),.034),((.10,y-.02,-.125),.032),((.03,y-.075,.10),.030),((.035,y-.08,-.095),.030),((-.02,y+.095,.05),.030))]),.008,.008),CR,(-.20,y-.20,-.18),(.28,y+.18,.18),('body','h',lerpw(0,-.10,.02)),tris=520,mat=1)
    # 口：上くちびるは頭、下あごは骨 jaw、口の中
    m.add(ell((.152,y-.044,0),(.062,.032,.082)),'#7C1F33',(.06,y-.10,-.12),(.24,y+.02,.12),'h',res=.007,tris=160,mat=1,cull=False)
    ul=curve([(.128,y-.014,-.104),(.202,y-.026,-.060),(.222,y-.030,0),(.202,y-.026,.060),(.128,y-.014,.104)],11); m.add(tube(ul,[.010,.015,.018,.019,.019,.019,.019,.019,.018,.015,.010]),LI,(.08,y-.09,-.14),(.27,y+.04,.14),'h',res=.008,tris=300,mat=1,cull=False)
    dl=curve([(.124,y-.030,-.100),(.196,y-.054,-.056),(.214,y-.062,0),(.196,y-.054,.056),(.124,y-.030,.100)],11); m.add(U(tube(dl,[.009,.014,.017,.018,.018,.018,.018,.018,.017,.014,.009]),ell((.118,y-.085,0),(.088,.036,.084)),k=.03),LI,(.0,y-.16,-.14),(.26,y-.02,.14),'jaw',res=.008,tris=420,mat=1,cull=False)
    # 目
    eyef(m,.105,y+.078,.074,.060,'h',yaw=22,pitch=4,iris='#7A2430')
    # 頭のふさふさ（枝わかれした皮弁）
    def tuft(o,dirs,L0,r=.017): 
        F=[]
        for d in dirs:
            d=np.array(d,float); d/=np.linalg.norm(d); o_=np.array(o,float); q=o_+d*L0; F.append(tube(curve([o_,o_+d*L0*.55+(0,.008,0),q],5),[r*1.25,r*1.15,r*1.05,r*.95,r*.7]))
            sd=np.cross(d,(1,0,0)); sd/=max(np.linalg.norm(sd),1e-6); F+= [cap(o_+d*L0*.55,o_+d*L0*.88+sd*L0*.30*k,r*.95,r*.6) for k in (1,-1)]
        return U(*F,k=.008)
    for n,s in (('fR',1),('fL',-1)): 
        o=(.075,y+.125,.062*s); m.add(tuft(o,[(.15,1,.55*s),(-.35,1,.15*s),(.35,1,.05*s)],.115),GN,(-.06,y+.09,min(-.05,.20*s)),(.17,y+.28,max(.05,.20*s)),n,res=.0075,tris=420,mat=1)
    m.add(tuft((.040,y+.105,0),[(-.1,1,.45),(-.1,1,-.45),(-.6,1,0),(.25,1,0)],.130),GN,(-.12,y+.07,-.14),(.16,y+.28,.14),'fC',res=.0075,tris=520,mat=1); m.build()
def akategani():
    m=Model('akategani',.011); m.bone('root',(0,0,0)); m.bone('body',(0,.27,0),'root')
    RED='#F0402E';DK='#6E3538';LEG='#5A3B4A';CR='#FFE7C8';IN='#22222E'
    tp=lambda p:np.c_[p[:,0],p[:,1],p[:,2]/(1+.42*np.clip(p[:,0],-.2,.2))]
    sh=lambda p:box((0,.30,0),(.19,.145,.265),.120)(tp(p))*.92
    m.add(sh,RED,(-.25,.10,-.36),(.27,.50,.36),'body',tris=760,mat=1)
    # せなかの色（うしろ半分が こい色）＋みぞ
    back=lambda p:np.maximum(p[:,0]-.035-.05*np.cos(p[:,2]*22),.350-p[:,1])
    m.add(skinband(sh,back,.010,.014),DK,(-.25,.28,-.36),(.16,.50,.36),'body',tris=420,mat=1)
    # おなか（クリーム色）
    m.add(skinband(sh,lambda p:p[:,1]-.232-.012*np.cos(p[:,2]*16),.008,.012),CR,(-.25,.10,-.36),(.27,.28,.36),'body',tris=420,mat=1)
    # 口：にっこり
    sm=curve([(0,.262,-.055),(0,.238,-.028),(0,.232,0),(0,.238,.028),(0,.262,.055)],11)
    m.add(skinband(sh,lambda p:tube(sm,.010)(np.c_[np.zeros(len(p)),p[:,1],p[:,2]]),.014,.005),IN,(.10,.19,-.10),(.27,.30,.10),'body',res=.007,tris=150,mat=1,cull=False,ao=False)
    for s in (1,-1): m.add(skinband(sh,lambda p,s=s:(np.hypot((p[:,2]-.125*s)/.032,(p[:,1]-.268)/.022)-1)*.02,.010,.005),'#FF9C7A',(.08,.21,.125*s-.06),(.27,.33,.125*s+.06),'body',res=.008,tris=70,mat=1,cull=False,ao=False)
    for sd,s in (('R',1),('L',-1)):
        Z=lambda P:[(x,y,z*s) for x,y,z in P]
        # 目の柄
        m.bone('e'+sd,(.12,.39,.085*s),'body'); P=Z([(.120,.38,.085),(.150,.52,.100)]); lo,hi=bbox(P,.06)
        m.add(cap(P[0],P[1],.032,.028),RED,lo,hi,'e'+sd,tris=110,mat=1)
        # 足4本
        for i,(x0,xk,xf) in enumerate(((.105,.20,.24),(.035,.065,.09),(-.04,-.07,-.08),(-.11,-.20,-.24))):
            y0=.235; zk=.40-.02*(i in(0,3)); zf=.545-.035*(i in(0,3)); K=(xk,.335,zk); m.bone(f'l{sd}{i}u',(x0,y0,.215*s),'body'); m.bone(f'l{sd}{i}d',(xk,.335,zk*s),f'l{sd}{i}u')
            P=Z(curve([(x0,y0,.19),((x0+xk)/2,.315,.30),K,((xk*.4+xf*.6),.19,.50),(xf,.012,zf)],12)); lo,hi=bbox(P,.07)
            m.add(tube(P,[.036,.040,.044,.046,.045,.043,.040,.038,.036,.031,.024,.013]),LEG,lo,hi,(f'l{sd}{i}u',f'l{sd}{i}d',(lambda zk:lambda p:np.clip((np.abs(p[:,2])-zk+.03)/.06,0,1))(zk)),res=.010,tris=158,mat=1)
        # ハサミ
        E=(.215,.275,.385*s); m.bone('a'+sd,(.13,.235,.20*s),'body'); m.bone('c'+sd,E,'a'+sd); m.bone('f'+sd,(.245,.555,.365*s),'c'+sd)
        P=Z([(.12,.235,.18),(.19,.23,.31),(.215,.275,.385)]); lo,hi=bbox(P,.09)
        m.add(tube(P,[.050,.055,.056]),RED,lo,hi,'a'+sd,tris=160,mat=1)
        palm=U(rot(ell((.24,.465,.43*s),(.092,.150,.125)),0,-6*s,(.24,.465,.43*s)),cap(E,(.23,.36,.41*s),.050,.06),k=.05)
        fx=tube(Z(curve([(.245,.54,.505),(.25,.64,.540),(.25,.735,.500),(.25,.775,.435)],9)),np.linspace(.064,.022,9))
        whole=U(palm,fx,k=.045); m.add(whole,RED,(.10,.2,min(.24*s,.62*s)),(.38,.84,max(.24*s,.62*s)),'c'+sd,tris=620,mat=1)
        m.add(skinband(fx,lambda p:.672-p[:,1],.007,.010),CR,(.15,.62,min(.36*s,.62*s)),(.36,.84,max(.36*s,.62*s)),'c'+sd,tris=150,mat=1)
        dc=tube(Z(curve([(.245,.555,.365),(.25,.64,.300),(.25,.735,.315),(.25,.785,.385)],9)),np.linspace(.056,.020,9))
        lo=(.15,.47,min(.21*s,.46*s)); hi=(.36,.86,max(.21*s,.46*s))
        m.add(dc,RED,lo,hi,'f'+sd,tris=240,mat=1,ao=False); m.add(skinband(dc,lambda p:.672-p[:,1],.007,.010),CR,lo,hi,'f'+sd,tris=150,mat=1,ao=False)
    eyef(m,.160,.575,.103,.086,{'R':'eR','L':'eL'},yaw=12,pitch=4)
    m.build()
def umiushi(name,BD,LN,RIM,RH,dots,FT,ring='#FFFFFF'):
    m=Model(name,.010); m.spine([.40,.20,.0,-.20,-.40])
    w=lambda p:np.arctan2(p[:,2]*2.1,p[:,0]+.02)
    wav=lambda p:1+.045*np.cos(w(p)*9)
    foot=lambda p:loft([-.60,-.50,-.30,.0,.30,.42],[.012,.035,.06,.065,.06,.02],[.012,.055,.12,.15,.13,.05],[.022,.036,.058,.064,.06,.05])(p)
    skirt=lambda p:ell((-.02,.125,0),(.455,.040,.235))(np.c_[(p[:,0]+.02)/wav(p)-.02,p[:,1]-.020*np.cos(w(p)*9)*np.clip(np.hypot(p[:,0]/.45,p[:,2]/.23),0,1),p[:,2]/wav(p)])*.85
    dome=ell((-.02,.135,0),(.395,.150,.180)); man=I(U(skirt,dome,k=.10),lambda p:.092-p[:,1]-.02*np.cos(w(p)*9),k=.02)
    m.add(foot,FT,(-.66,-.02,-.22),(.48,.18,.22),'spine',tris=420,mat=1)
    B=((-.56,.03,-.32),(.52,.34,.32))
    m.add(man,BD,*B,'spine',tris=1000,mat=1)
    e=lambda p:np.hypot((p[:,0]+.02)/.455,p[:,2]/.235)/wav(p)
    th=np.linspace(0,TAU,73); wv=1+.045*np.cos(th*9); rp=np.c_[-.02+.445*wv*np.cos(th),.118+.020*np.cos(th*9),.226*wv*np.sin(th)]   # ふち：ねんどのひもを1周
    m.add(tube(rp,.033),RIM,(-.57,.03,-.32),(.53,.22,.32),'spine',tris=1300,mat=1)
    def seg(z0,xs):   # 背中の線（太い点線）
        P=[((a,.0,z0*(1-.35*(a/.45)**2)),(b,.0,z0*(1-.35*(b/.45)**2))) for a,b in xs]; return lambda p:U(*[cap(a,b,r) for (a,b),r in zip(P,[dots['r']]*len(P))])(np.c_[p[:,0],np.zeros(len(p)),p[:,2]])
    reg=U(*[seg(z,x) for z,x in dots['l']]) if dots['l'] else None
    if reg: m.add(skinband(man,reg,.010,.010),LN,*B,'spine',tris=1100,mat=1)
    # 頭：前にちょこんと
    m.bone('hd',(.36,.12,0),'s0'); hd=U(sph((.425,.125,0),.105),ell((.34,.10,0),(.12,.075,.12)),k=.06)
    m.add(hd,BD if FT==BD else FT,(.20,-.02,-.2),(.60,.28,.2),'hd',tris=420,mat=1)
    sm=curve([(0,.098,-.036),(0,.080,-.018),(0,.076,0),(0,.080,.018),(0,.098,.036)],9)
    m.add(skinband(hd,lambda p:tube(sm,.008)(np.c_[np.zeros(len(p)),p[:,1],p[:,2]]),.010,.004),'#22222E',(.40,.05,-.07),(.58,.13,.07),'hd',res=.006,tris=110,mat=1,cull=False,ao=False)
    eyef(m,.478,.165,.062,.046,'hd',yaw=24,pitch=6,ring=ring)
    for s in (1,-1): m.add(skinband(hd,lambda p,s=s:(np.hypot((p[:,2]-.078*s)/.020,(p[:,1]-.105)/.014)-1)*.014,.006,.004),'#FF9CA8',(.40,.06,.078*s-.04),(.58,.15,.078*s+.04),'hd',res=.006,tris=50,mat=1,cull=False,ao=False)
    # 触角（ひだのある円すい）
    for sd,s in (('R',1),('L',-1)):
        m.bone('r'+sd,(.265,.22,.085*s),'s1'); a=np.array((.262,.20,.082*s)); b=np.array((.325,.435,.115*s)); ab=(b-a)/np.linalg.norm(b-a)
        def rh(p,a=a,ab=ab):
            t=(p-a)@ab; r=np.interp(t,[0,.05,.085,.13,.20,.245],[.030,.026,.046,.048,.036,.018])*(1+.13*np.cos(t*190)*(t>.07)); q=p-a-np.clip(t,0,.235)[:,None]*ab; return (np.sqrt((q*q).sum(1))-r)*.8
        lo,hi=bbox([a,b],.07); m.add(rh,RH,lo,hi,'r'+sd,res=.007,tris=300,mat=1)
    # えら：花びら7まい
    m.bone('g',(-.27,.21,0),'s3'); G=[]
    for i in range(7):
        a=i/7*TAU; d=np.array((np.cos(a),0,np.sin(a))); c0=np.array((-.27,.215,0)); P=curve([c0+d*.035,c0+d*.075+(0,.075,0),c0+d*.125+(0,.135,0),c0+d*.185+(0,.150,0)],7); G.append(tube(P,[.022,.030,.036,.038,.034,.026,.014]))
    G.append(ell((-.27,.215,0),(.062,.035,.062)))
    m.add(U(*G,k=.012),RH,(-.52,.14,-.25),(-.02,.44,.25),'g',tris=1000,mat=1); m.build()
def aoumiushi():
    umiushi('aoumiushi','#1E5BFF','#FFE24A','#FFE24A','#FF5C24',dict(r=.021,l=[(0,[(-.13,.20)]),(.085,[(-.32,-.22),(-.12,.02),(.12,.20)]),(-.085,[(-.30,-.17),(-.06,.10),(.20,.21)]),(.150,[(-.22,-.215),(-.03,-.02),(.14,.145)]),(-.150,[(-.12,-.11),(.06,.07),(.19,.195)])]),'#1E5BFF')
def shiroumiushi():
    umiushi('shiroumiushi','#FFFDF6','#2A2A36','#FFB82E','#FF962A',dict(r=.021,l=[(.0,[(-.13,-.10),(.02,.05),(.16,.18)]),(.080,[(-.32,-.30),(-.20,-.17),(-.06,-.03),(.09,.12),(.21,.212)]),(-.080,[(-.33,-.31),(-.21,-.18),(-.04,-.01),(.10,.13),(.215,.217)]),(.150,[(-.26,-.25),(-.12,-.10),(.02,.04),(.15,.16)]),(-.150,[(-.25,-.24),(-.11,-.09),(.03,.05),(.16,.17)])]),'#FFFDF6')
if __name__=='__main__':
    for n in sys.argv[1:]: globals()[n]()
