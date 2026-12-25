from build import *
def eye(m,x,y,z,r,bind='s1',iris='#1B2430',ring='#FFFFFF',res=.0055,look=(.25,.1)):
    """ねんどの目玉（左右）"""
    m.add(mirz(ell((x,y,z),(r,r,r*.55))),ring,(x-r*1.4,y-r*1.4,-z-r),(x+r*1.4,y+r*1.4,z+r),bind,res=res,tris=220,mat=1,ao=False,cull=False)
    m.add(mirz(ell((x+r*look[0]*.4,y+r*look[1]*.4,z+r*.24),(r*.64,r*.64,r*.42))),iris,(x-r*1.4,y-r*1.4,-z-r),(x+r*1.4,y+r*1.4,z+r),bind,res=res,tris=160,mat=1,ao=False,cull=False)
    m.add(mirz(ell((x+r*.30,y+r*.34,z+r*.56),(r*.20,r*.20,r*.16))),'#FFFFFF',(x-r*1.4,y-r*1.4,-z-r),(x+r*1.4,y+r*1.4,z+r),bind,res=res*.6,tris=60,mat=1,ao=False,cull=False)
def pec(m,color,at,pts,th=.016,tilt=35,sweep=0,ribs=5,name='pec',par='s1',tris=150):
    """胸びれ（左右）。at=つけ根。ptsはつけ根が原点、うしろが-x"""
    for sd,z in (('R',1),('L',-1)):
        m.bone(name+sd,(at[0],at[1],at[2]*z),par)
        f=fin(pts,th,.007,ribs=ribs,ribdir=(0,0)); g=rot(rot(f,1,sweep*z),0,-tilt*z); h=mv(g,(at[0],at[1],at[2]*z)); r=max(np.abs(np.array(pts)).max(),.05)+.03
        m.add(h,color,(at[0]-r,at[1]-r,at[2]*z-r),(at[0]+r,at[1]+r,at[2]*z+r),name+sd,tris=tris,res=.008)
def sorasuzume():
    m=Model('sorasuzume',.009); xs=[.42,.22,.02,-.16,-.32,-.50]; m.spine(xs)
    BL='#1F6BFF';BD='#1450D8';YE='#FFC81F'
    b=loft([-.36,-.28,-.12,.08,.26,.40,.47],[.052,.062,.135,.175,.150,.085,.02],[.022,.028,.062,.085,.082,.055,.02],[.0,0,0,.004,.0,-.008,-.012])
    yel=lambda p:p[:,0]+.215+.05*np.cos(p[:,1]*20)
    m.add(b,BL,(-.42,-.22,-.12),(.52,.22,.12),'spine',tris=900)
    m.add(skinband(b,yel,.008,.012),YE,(-.42,-.12,-.08),(-.10,.12,.08),'spine',tris=300)
    m.add(fin([(-.30,.045),(-.40,.075),(-.60,.20),(-.63,.19),(-.51,.02),(-.51,-.02),(-.63,-.19),(-.60,-.20),(-.40,-.075),(-.30,-.045)],.024,.008,ribs=16,ribdir=(-.28,0)),YE,(-.68,-.25,-.05),(-.25,.25,.05),'spine',tris=420)
    m.add(fin([(.20,.13),(.10,.225),(-.05,.245),(-.20,.235),(-.30,.17),(-.24,.07),(-.05,.12)],.020,.008,ribs=26,ribdir=(0,-.3)),BD,(-.35,.03,-.05),(.26,.29,.05),'spine',tris=360)
    m.add(fin([(-.02,-.13),(-.09,-.235),(-.22,-.225),(-.30,-.15),(-.24,-.06),(-.10,-.09)],.020,.008,ribs=22,ribdir=(0,.2)),YE,(-.35,-.28,-.05),(.04,-.03,.05),'spine',tris=260)
    pec(m,'#7FB4FF',(.20,-.035,.078),[(.02,.025),(-.06,.06),(-.15,.045),(-.17,-.02),(-.10,-.06),(-.01,-.03)],tilt=-28,sweep=30)
    pec(m,BD,(.16,-.145,.03),[(.02,.01),(-.06,.01),(-.16,-.07),(-.14,-.10),(-.04,-.06)],tilt=20,name='pel',ribs=3,tris=110)
    eye(m,.325,.040,.050,.058)
    m.add(skinband(b,lambda p:tube([(.345,-.034,0),(.362,-.058,0),(.395,-.070,0),(.430,-.062,0),(.460,-.040,0)],.0085)(np.c_[p[:,0],p[:,1],np.zeros(len(p))]),.004,.004),'#0E3AA0',(.32,-.10,-.09),(.50,.0,.09),'s0',res=.006,tris=200)
    m.build()
if __name__=='__main__': 
    for n in sys.argv[1:]: globals()[n]()
