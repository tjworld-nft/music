// 舞台：回るレコードの上の、ねんどの人形（WebGL2・3Dライブラリなし）
// 人形の姿勢は、置いた時に1回だけ計算する。そのあと動くのは、円盤の角度 A だけ。
import { TAU, clamp, mix, m34, mul, trs, persp, ortho, look, mul4, sub, norm, hex, rnd } from './math.js';

const COMMON = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
#define PI 3.14159265
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h13(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),
 mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z);}
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
`;
const SKIN = `
layout(location=0) in vec3 aP; layout(location=1) in vec2 aC; layout(location=2) in vec2 aN; layout(location=3) in uvec4 aB;
uniform sampler2D uBones; uniform vec4 uGeo; uniform float uA; uniform vec4 uRing; uniform vec3 uDisc; uniform vec2 uPop; uniform vec4 uHit; // uRing: 数, 半径, 高さ, 大きさ
mat4x3 bone(int b,int i){vec4 a=texelFetch(uBones,ivec2(b*3,i),0),c=texelFetch(uBones,ivec2(b*3+1,i),0),d=texelFetch(uBones,ivec2(b*3+2,i),0);
 return mat4x3(a.x,c.x,d.x,a.y,c.y,d.y,a.z,c.z,d.z,a.w,c.w,d.w);}
vec3 oct(vec2 e){vec3 v=vec3(e,1.-abs(e.x)-abs(e.y));if(v.z<0.)v.xy=(1.-abs(v.yx))*vec2(v.x>=0.?1.:-1.,v.y>=0.?1.:-1.);return normalize(v);}
void place(out vec3 wp,out vec3 wn,out vec3 op){
 op=aP*uGeo.w+uGeo.xyz; int i=gl_InstanceID; float w=float(aB.z)/255.;
 mat4x3 A=bone(int(aB.x),i),B=bone(int(aB.y),i); mat4x3 M=A*(1.-w)+B*w;
 float e=clamp(uPop.x-float(i)*uPop.y,0.,1.); e=e>=1.?1.:max(.001,1.-pow(1.-e,3.)+.30*sin(e*3.14159)*(1.-e)); vec3 p=M*vec4(op,1.), n=normalize(mat3(M)*oct(aN));
 if(uPop.x<90.){ vec3 b=bone(0,i)*vec4(0.,0.,0.,1.); p=b+(p-b)*e; }
 wp=p; wn=n;
 if(uRing.x>.5){ float t=uA; float c=cos(t),s=sin(t); wp=vec3(p.x*c-p.z*s,p.y,p.x*s+p.z*c)+uDisc; wn=vec3(n.x*c-n.z*s,n.y,n.x*s+n.z*c);
  if(uHit.z>0.){ vec3 b=bone(0,i)*vec4(0.,0.,0.,1.); float q=(uHit.z-distance(vec2(b.x*c-b.z*s,b.x*s+b.z*c),uHit.xy)*.105)/.36; if(q>0.&&q<1.)wp.y+=uHit.w*sin(q*3.14159); } } }
`;
// 光：大きな四角い窓（ソフトボックス）1つ＋空＋台からの照り返し
const LIGHT = `
uniform sampler2D uShadow; uniform mat4 uLM; uniform vec3 uL,uEye,uSky,uBounce,uKey,uFill; uniform float uShOn,uQ;
float shadow(vec3 p,vec3 n,vec2 fc){ if(uShOn<.5)return 1.; float nl=dot(n,uL),sl=1.-clamp(nl,0.,1.); if(nl<-.25)return 0.;
 vec4 q=uLM*vec4(p+n*(.010+.022*sl)+uL*.008,1.); vec3 s=q.xyz*.5+.5; if(any(lessThan(s.xy,vec2(.002)))||any(greaterThan(s.xy,vec2(.998))))return 1.;
 vec3 lu=normalize(cross(vec3(0,1,0),uL)),lv=cross(uL,lu); vec2 g=vec2(dot(n,lu),dot(n,lv))/max(nl,.10)*.52; g*=min(1.,4./max(length(g),1e-4)); // 面のかたむき
 float r=ign(fc)*6.2832; float bl=0.,bc=0.; float z=s.z-.0008;
 int B=uQ>.5?20:12; for(int i=0;i<B;i++){float a=r+float(i)*2.4,d=sqrt((float(i)+.5)/float(B))*.012;vec2 e=vec2(cos(a),sin(a))*d;float t=textureLod(uShadow,s.xy+e,0.).r;if(t<z+min(dot(e,g),0.)-.0004){bl+=t;bc+=1.;}}
 if(bc<.5)return 1.; float pen=clamp((z-bl/bc)*.30,.0010,.012); int N=uQ>.5?28:12; float o=0.,k=.35+.9*smoothstep(.55,.1,nl);
 for(int i=0;i<N;i++){float a=r+float(i)*2.39996,d=sqrt((float(i)+.5)/float(N))*pen;vec2 e=vec2(cos(a),sin(a))*d;o+=step(z+dot(e,g)*.95-d*k,textureLod(uShadow,s.xy+e,0.).r);}
 return o/float(N);}
float softbox(vec3 r){ // 窓の映りこみ
 vec3 u=normalize(cross(vec3(0,1,0),uL)),v=cross(uL,u); float d=dot(r,uL); if(d<=.05)return 0.; vec2 q=vec2(dot(r,u),dot(r,v))/d;
 float w=smoothstep(.52,.44,abs(q.x))*smoothstep(.40,.32,abs(q.y)); w*=1.-.75*(smoothstep(.035,.012,abs(q.x))+smoothstep(.035,.012,abs(q.y))); return max(w,0.);}
vec3 tone(vec3 c){float p=max(c.r,max(c.g,c.b)); if(p<.80)return c; float d=.20; float np=1.-d*d/(p+d-.80); c*=np/p; float g=1.-1./(.10*(p-np)+1.); return mix(c,vec3(np),g);}
float ggx(float nh,float a){float a2=a*a,d=nh*nh*(a2-1.)+1.;return a2/(PI*d*d);}
`;
const FIG_VS = COMMON + SKIN + `
uniform mat4 uVP; uniform vec3 uPal[24]; uniform int uLift;
out vec3 vP,vN,vO; out vec3 vC; out float vAO,vL; flat out int vI; flat out float vM;
void main(){ vec3 p,n,o; place(p,n,o); vP=p; vN=n; vO=o; int ci=int(aC.x*255.+.5); vC=uPal[ci]; vL=float((uLift>>ci)&1); vAO=aC.y; vI=gl_InstanceID; vM=float(aB.w); gl_Position=uVP*vec4(p,1.); }`;
const FIG_FS = COMMON + LIGHT + `
in vec3 vP,vN,vO,vC; in float vAO,vL; flat in int vI; flat in float vM; out vec4 o; uniform float uSeed,uClay,uFlatN,uGlow,uGlass;
float clayH(vec3 p,float s,float px){ // 指のあと・でこぼこ
 float a=vn(p*7.+s)*.55+vn(p*17.+s*2.)*.22;
 vec3 g=p*5.5+s*3.7; vec3 c=floor(g); vec3 f=fract(g)-.5; float k=h13(c+s); float m=smoothstep(.50,.12,length(f*vec3(1.,1.5,1.)))*step(.62,k);
 float ph=length(f.xy*vec2(1.,1.7)+vec2(k*.5-.25,.42))*96.+vn(p*26.)*2.6; a+=m*sin(ph)*.013*smoothstep(.006,.0015,px);
 return a;}
void main(){
 vec3 n=normalize(vN); float s=float(vI)*7.31+uSeed; vec3 v=normalize(uEye-vP);
 vec3 dx=dFdx(vO),dy=dFdy(vO); float px=max(length(dx),length(dy));
 if(uClay>0.){ float h=clayH(vO,s,px); vec3 px3=dFdx(vP),py3=dFdy(vP); float hx=dFdx(h),hy=dFdy(h); vec3 r1=cross(py3,n),r2=cross(n,px3); float det=dot(px3,r1);
  vec3 sg=sign(det)*(hx*r1+hy*r2); float am=(vM>.5?.010:.022)*uClay; vec3 nn=normalize(abs(det)*n-am*sg); n=normalize(mix(n,nn,clamp(1.4-px*60.,0.,1.))); }
 vec3 al=vC*(1.+(h11(s)-.5)*.05); al*=1.+(vn(vO*9.+s)-.5)*.07;
 float gl=vM>.5?1.:0.; float nl=dot(n,uL); float sh=shadow(vP,normalize(vN),gl_FragCoord.xy); sh=mix(sh,1.,vL*.62); float wrap=clamp((nl+.28)/1.28,0.,1.); wrap*=wrap;
 vec3 sss=mix(vec3(1.),pow(al,vec3(.45)),.55); float dif=mix(wrap,clamp(nl,0.,1.),.55);
 vec3 c=al*uKey*dif*mix(sh,1.,.0)*mix(vec3(1.),sss,1.-clamp(nl*2.,0.,1.));
 float up=n.y*.5+.5; vec3 amb=mix(uBounce*exp(-max(vP.y,0.)*.9),uSky,up); float ao=mix(mix(vAO*vAO,vAO,.35),1.,vL*.35);
 vec3 aoC=mix(al*.55,vec3(1.),ao); c+=al*amb*ao*aoC; c+=al*uFill*(1.+vL*.75)*clamp(dot(n,v)*.75+.25,0.,1.)*mix(ao,1.,.4);
 vec3 hv=normalize(uL+v); float nh=clamp(dot(n,hv),0.,1.),fr=pow(1.-clamp(dot(n,v),0.,1.),5.);
 float ro=mix(.46,.20,gl); c+=uKey*ggx(nh,ro*ro+.02)*mix(.012,.02,gl)*clamp(nl*3.,0.,1.)*sh;
 vec3 r=reflect(-v,n); c+=(mix(.02,.05,gl)+fr*mix(.10,.45,gl))*(softbox(r)*uKey*mix(.35,2.4,gl)*mix(.35,1.,sh)+uSky*(r.y*.5+.5)*mix(.5,1.,gl))*ao;
 c+=al*pow(1.-clamp(dot(n,v),0.,1.),3.)*uSky*.22*ao; c+=vC*uGlow;
 if(uGlass>.5){ float f=pow(1.-abs(dot(n,v)),2.4); float a=.16+.62*f; vec3 q=vC*1.25*a+softbox(r)*uKey*1.6+softbox(reflect(-v,-n))*uKey*.18; o=vec4(tone(q),clamp(a,0.,1.)); return; }
 o=vec4(tone(c),length(uEye-vP)); }`;
const SH_VS = COMMON + SKIN + `uniform mat4 uVP; void main(){vec3 p,n,o;place(p,n,o);gl_Position=uVP*vec4(p,1.);}`;
const SH_FS = `#version 300 es
precision mediump float; void main(){}`;
// 円盤・段（回転体）
const LAT_VS = COMMON + `layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; uniform mat4 uVP; uniform vec3 uOff; out vec3 vP,vN; void main(){vP=aP+uOff;vN=aN;gl_Position=uVP*vec4(vP,1.);}`;
const LAT_FS = COMMON + LIGHT + `
in vec3 vP,vN; out vec4 o; uniform vec3 uCol,uCol2,uOff; uniform sampler2D uWave; uniform float uA,uKind,uClay,uN; uniform vec4 uHit; uniform sampler2D uTop; uniform vec4 uTopB;
void main(){ vec3 n=normalize(vN),v=normalize(uEye-vP); vec3 q0=vP-uOff; float R=length(q0.xz); float th=atan(q0.z,q0.x)-uA; vec3 lp=vec3(R*cos(th),vP.y,R*sin(th)); // lp=円盤の上の場所
 vec3 al=uCol; float ro=.42,spec=.02; vec3 t=normalize(vec3(-q0.z,0.,q0.x)); float px=fwidth(R);
 float aniso=0.;
 if(uKind<.5){ // レコード盤
  float g=step(.5,n.y); float gr=R*30.; float fade=smoothstep(.42,.12,fwidth(gr)); float band=smoothstep(1.62,1.60,abs(R-1.35-0.)); 
  float gap=smoothstep(.02,.008,abs(R-2.962))+smoothstep(.02,.008,abs(R-1.67)); gap=min(gap,1.);
  float gv=sin(gr*6.2832)*fade*(1.-gap); float wv=textureLod(uWave,vec2(clamp((2.95-R)/1.27,0.,1.),.5),0.).r; float ins=step(1.66,R)*step(R,2.95); wv*=ins; n=normalize(n+g*normalize(vec3(q0.x,0.,q0.z))*gv*mix(.05,.24,wv)); al*=1.-g*(1.-gap)*(.03+.17*wv*(.6+.4*gv))-.05*gap*ins; 
  float sp=.5+.5*cos(th*uN); al=mix(al,uCol2,g*smoothstep(.0,1.,smoothstep(2.50,2.48,R))*.0);
  if(uHit.z>0.){ float e=distance(vP.xz,uHit.xy),a=(e-uHit.z*5.)/.085,b=(e-(uHit.z-.15)*5.)/.06; al=mix(al,vec3(1.,.98,.92),g*min(1.,exp(-a*a)+step(.15,uHit.z)*.7*exp(-b*b))*.85*(1.-smoothstep(.45,1.05,uHit.z))); }
  aniso=g*(1.-gap*.7); ro=.22; spec=.022;
 } else { // 段（ねんど）
  float st=smoothstep(-.12,.12,sin(th*uN)); float side=1.-smoothstep(.55,.8,abs(n.y)); al=mix(uCol,uCol2,st*side);
  float h=vn(lp*6.)*.6+vn(lp*15.)*.25; vec3 a=dFdx(vP),b=dFdy(vP); float hx=dFdx(h),hy=dFdy(h); vec3 r1=cross(b,n),r2=cross(n,a); float d=dot(a,r1); n=normalize(abs(d)*n-.028*sign(d)*(hx*r1+hy*r2)); }
 float ao=1.; vec3 bc=vec3(0.); if(n.y>.4){ vec2 u=lp.xz/uTopB.x*.5+.5; vec4 q=textureLod(uTop,u,0.); vec4 q2=textureLod(uTop,u,2.6), q3=textureLod(uTop,u,4.2); float oc=max(q.a*0.,max(q2.a*.9,q3.a*.8)); ao=1.-oc*.62; bc=(q2.rgb+q3.rgb)*.5; }
 float nl=dot(n,uL),sh=shadow(vP,normalize(vN),gl_FragCoord.xy); vec3 c=al*uKey*clamp(nl,0.,1.)*sh; vec3 amb=mix(uBounce*.6,uSky,n.y*.5+.5); c+=al*amb*ao; c+=al*bc*.45;
 vec3 hv=normalize(uL+v),r=reflect(-v,n); float fr=pow(1.-clamp(dot(n,v),0.,1.),5.);
 c+=uKey*ggx(clamp(dot(n,hv),0.,1.),ro*ro)*spec*.5*clamp(nl*3.,0.,1.)*sh; c+=(spec+fr*.35)*(softbox(r)*uKey*1.1*mix(.4,1.,sh)+uSky*.8)*ao;
 if(aniso>0.){ float tl=dot(t,uL),tv=dot(t,v); float k=sqrt(max(0.,1.-tl*tl))*sqrt(max(0.,1.-tv*tv))-tl*tv; float a1=pow(clamp(k,0.,1.),420.)*.42+pow(clamp(k,0.,1.),60.)*.05; c+=uKey*a1*mix(vec3(1.),al,.25)*aniso*mix(.25,1.,sh); }
 o=vec4(tone(c),length(uEye-vP)); }`;
const TOP_FS = COMMON + `in vec3 vP,vN,vO,vC; in float vAO; flat in int vI; flat in float vM; out vec4 o; uniform float uY; void main(){ float h=max(vP.y-uY,0.); float a=exp(-h*3.2); o=vec4(vC*a,a);} `;
const QUAD_VS = `#version 300 es
out vec2 u; void main(){u=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(u*2.-1.,0.,1.);}`;
const BG_FS = COMMON + LIGHT + `in vec2 u; out vec4 o; uniform mat4 uIVP; uniform vec3 uBg,uInk; uniform float uFloor,uBaseR,uWz,uWallOn,uFoc; uniform sampler2D uWall; uniform vec4 uWallR;
void main(){ vec4 a=uIVP*vec4(u*2.-1.,-1.,1.),b=uIVP*vec4(u*2.-1.,1.,1.); vec3 p0=a.xyz/a.w,d=normalize(b.xyz/b.w-p0); vec3 c=uBg; float z=60.; float tf=d.y<-.002?(uFloor-p0.y)/d.y:1e4, tw=d.z<-.002?(uWz-p0.z)/d.z:1e4;
 vec3 pw=p0+d*tw; vec2 wq=(pw.xy-uWallR.xy)/uWallR.zw; float wt=textureGrad(uWall,vec2(wq.x,1.-wq.y),dFdx(wq)*vec2(1.,-1.),dFdy(wq)*vec2(1.,-1.)).r; bool win=all(greaterThan(wq,vec2(.002)))&&all(lessThan(wq,vec2(.998)));
 if(tw<tf){ z=uFoc; if(uWallOn>0.&&win) c=mix(c,uInk,wt*uWallOn); }
 else if(d.y<-.002){ float t=tf; vec3 p=p0+d*t; z=t; float R=length(p.xz); float sh=shadow(p,vec3(0,1,0),gl_FragCoord.xy); float con=smoothstep(uBaseR*1.42,uBaseR*.96,R); float k=smoothstep(26.,9.,R);
  float s=mix(1.,sh,.52*k); s*=1.-.42*con*con; c=mix(uBg*pow(uBg,vec3(.55)),uBg,s); float pool=exp(-dot(p.xz-uL.xz*1.2,p.xz-uL.xz*1.2)*.018); c*=1.+.045*(pool-.3)*k; }
 o=vec4(c,min(z,60.)); }`;
const DOF_FS = COMMON + `in vec2 u; out vec4 o; uniform sampler2D uT; uniform vec2 uPx,uS; uniform vec4 uF; // F: ピント距離, 絞り, 最大, 1/x
float coc(float z){return clamp(abs(z-uF.x)/z*uF.y,0.,uF.z);}
void main(){ vec2 m=uS-uPx; vec2 q=u*uS; vec4 c=textureLod(uT,q,0.); float cc=coc(c.a); vec3 s=c.rgb; float w=1.; float r=.7;
 for(int i=1;i<38;i++){ float fi=float(i),d=sqrt(fi/38.)*uF.z,a=r+fi*2.39996; vec4 t=textureLod(uT,min(q+vec2(cos(a),sin(a))*d*uPx,m),0.); float tc=coc(t.a); if(t.a>c.a+.05)tc=min(tc,cc*1.5); float k=smoothstep(d-1.5,d+1.5,tc)*(1./(1.+tc*tc*.03)); s+=min(t.rgb,vec3(1.3))*k; w+=k; }
 o=vec4(s/w,cc); }`;
const OUT_FS = COMMON + `in vec2 u; out vec4 o; uniform sampler2D uT,uD; uniform vec2 uRes; uniform float uDof,uGrain,uTime,uVig,uFade; uniform vec3 uBg; uniform vec2 uS;
void main(){ vec2 q=u*uS; vec4 c=textureLod(uT,q,0.); if(uDof>.5){vec4 b=textureLod(uD,q,0.); c.rgb=mix(c.rgb,b.rgb,smoothstep(.6,2.2,b.a));}
 c.rgb=mix(uBg,c.rgb,uFade); vec3 x=max(c.rgb,0.); x=mix(12.92*x,1.055*pow(x,vec3(1./2.4))-.055,step(.0031308,x)); x+=(ign(gl_FragCoord.xy+uTime*61.)-.5)*(1./255.+uGrain); o=vec4(x,1.); }`;

function lathe(prof, seg = 160) { // prof: [r,y] の折れ線（角は二重に）
  const P = [], I = [], n = prof.length;
  for (let i = 0; i < n; i++) {
    const a = prof[Math.max(0, i - 1)], b = prof[Math.min(n - 1, i + 1)], c = prof[i]; let nx, ny;
    if (c[2] !== undefined) { nx = c[2]; ny = c[3]; } else { const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; nx = dy / l * -1; ny = dx / l; if (nx * 1 + 0 < 0 && 0) { nx = -nx; ny = -ny; } nx = -nx; ny = -ny; }
    for (let s = 0; s <= seg; s++) { const t = s / seg * TAU, k = Math.cos(t), q = Math.sin(t); P.push(c[0] * k, c[1], c[0] * q, nx * k, ny, nx * q); }
  }
  for (let i = 0; i < n - 1; i++) for (let s = 0; s < seg; s++) { const a = i * (seg + 1) + s, b = a + seg + 1; I.push(a, b, a + 1, a + 1, b, b + 1); }
  return { v: new Float32Array(P), i: new Uint16Array(I) };
}
// 角の丸い円柱の輪郭（外から上へ）
function roundCyl(R, y0, y1, r, inner = 0) { const p = [[R, y0, 1, 0], [R, y1 - r, 1, 0]]; for (let i = 1; i <= 6; i++) { const a = i / 6 * Math.PI / 2; p.push([R - r + r * Math.cos(a), y1 - r + r * Math.sin(a), Math.cos(a), Math.sin(a)]); } p.push([inner, y1, 0, 1]); return p; }

export class Stage {
  constructor(canvas, opt = {}) {
    this.cv = canvas; this.opt = opt;
    const gl = this.gl = canvas.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance', failIfMajorPerformanceCaveat: !opt.force, preserveDrawingBuffer: !!opt.keep });
    if (!gl) throw new Error('no webgl2');
    this.hdr = !!gl.getExtension('EXT_color_buffer_float') || !!gl.getExtension('EXT_color_buffer_half_float'); gl.getExtension('OES_texture_float_linear');
    this.q = opt.q ?? 1; this.models = {}; this.rings = []; this.lat = []; this.A = 0; this.pop = 1; this.hat = 0; this.fade = 1; this.off = [0, 0, 0]; this.ink = [1, 1, 1]; this.wallOn = 0; this.wallR = [-5, 1, 10, 4]; this.wz = -4.2;
    this.cam = { az: 0, el: .42, dist: 13, tx: 0, ty: .55, tz: 0, fov: .42, focus: 0, ap: 26, sx: 0, sy: 0 };
    this.bg = hex('#BFE8EE'); this.L = norm([-.62, .86, .80]); this.key = [1.12, 1.07, .98]; this.sky = [.5, .55, .6]; this.fill = [.27, .25, .235]; this.hit = [0, 0, -1, 0];
    this.pr = {}; this.compile(); this.initGeo(); this.empty = gl.createVertexArray();
  }
  prog(name, vs, fs) {
    const gl = this.gl, p = gl.createProgram(), sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); gl.attachShader(p, o); return o; };
    const a = sh(gl.VERTEX_SHADER, vs), b = sh(gl.FRAGMENT_SHADER, fs); gl.linkProgram(p); this.pr[name] = { p, u: null, a, b };
  }
  use(name) {
    const gl = this.gl, P = this.pr[name]; gl.useProgram(P.p);
    if (!P.u) { if (!gl.getProgramParameter(P.p, gl.LINK_STATUS)) throw new Error(name + ': ' + (gl.getShaderInfoLog(P.a) || '') + (gl.getShaderInfoLog(P.b) || '') + gl.getProgramInfoLog(P.p)); P.u = {}; const n = gl.getProgramParameter(P.p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const k = gl.getActiveUniform(P.p, i).name; P.u[k.replace('[0]', '')] = gl.getUniformLocation(P.p, k); } }
    return P.u;
  }
  /** 絵の用意を、画面を止めずに待つ（はじめての端末では、ここが重い） */
  async warm() {
    const gl = this.gl, x = gl.getExtension('KHR_parallel_shader_compile'), tick = () => new Promise(r => setTimeout(r, 8)); gl.flush();
    for (const k of Object.keys(this.pr)) { if (x) for (let n = 0; n < 1200 && !gl.isContextLost() && !gl.getProgramParameter(this.pr[k].p, x.COMPLETION_STATUS_KHR); n++) await tick(); this.use(k); await tick(); }
  }
  /** はじめの1枚を、6つに小分けして描く（いちどに描くと、はじめての端末で画面が固まる） */
  async first(rs = 1) { for (let k = 1; k <= 6; k++) { this.upTo = k; this.topDirty = k < 2; this.render(Math.PI / 2, 0, null, rs); this.gl.flush(); await new Promise(r => setTimeout(r, 4)); } this.upTo = 0; }
  compile() {
    this.prog('fig', FIG_VS, FIG_FS); this.prog('sh', SH_VS, SH_FS); this.prog('lat', LAT_VS, LAT_FS); this.prog('top', FIG_VS, TOP_FS);
    this.prog('lsh', COMMON + `layout(location=0) in vec3 aP; uniform mat4 uVP; uniform vec3 uOff; void main(){gl_Position=uVP*vec4(aP+uOff,1.);}`, SH_FS);
    this.prog('bg', QUAD_VS, BG_FS); this.prog('dof', QUAD_VS, DOF_FS); this.prog('out', QUAD_VS, OUT_FS); this.prog('cp', QUAD_VS, `#version 300 es
precision mediump float; in vec2 u; out vec4 o; uniform sampler2D uT; void main(){o=textureLod(uT,u,0.);}`);
  }
  tex(w, h, ifmt, fmt, type, filt, mip) { const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, mip ? Math.floor(Math.log2(Math.max(w, h))) + 1 : 1, ifmt, w, h); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : filt); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filt); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; }
  initGeo() {
    const gl = this.gl;
    this.mkLat = (prof, o) => { const g = lathe(prof), va = gl.createVertexArray(); gl.bindVertexArray(va); const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, g.v, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 12); const e = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, e); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, g.i, gl.STATIC_DRAW); gl.bindVertexArray(null); return { va, n: g.i.length, ...o }; };
    this.disc = this.mkLat(roundCyl(3.0, -.09, 0, .035), { kind: 0 });
    this.platter = this.mkLat(roundCyl(3.12, -.30, -.09, .05), { kind: 1, n0: 60 });
    this.tier1 = this.mkLat(roundCyl(1.62, 0, .20, .07), { kind: 1 });
    this.tier2 = this.mkLat(roundCyl(1.36, .1, .50, .08), { kind: 1 });
    this.tier3 = this.mkLat(roundCyl(.66, .4, .98, .10), { kind: 1 });
    // 影の地図
    this.SS = this.q > .5 ? 2048 : 1024; this.shT = this.tex(this.SS, this.SS, gl.DEPTH_COMPONENT24, 0, 0, gl.NEAREST); this.shF = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, this.shF); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, this.shT, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE);
    // 上から見た「足もとの暗がりと色うつり」（円盤にくっついているので、1曲に1回だけ描く）
    this.topT = this.tex(512, 512, gl.RGBA8, 0, 0, gl.LINEAR, true); this.topD = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, this.topD); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, 512, 512);
    this.topF = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, this.topF); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.topT, 0); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, this.topD); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    this.topDirty = true;
  }
  async load(name, url) {
    if (this.models[name]) return this.models[name];
    return this.models[name] = (async () => {
      const q = await fetch(url); if (!q.ok) throw new Error(name + ' ' + q.status); const buf = await q.arrayBuffer(), dv = new DataView(buf), hl = dv.getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hl))); const gl = this.gl;
      const va = gl.createVertexArray(); gl.bindVertexArray(va); const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Uint8Array(buf, 4 + hl, H.v * 16), gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.SHORT, true, 16, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 2, gl.UNSIGNED_BYTE, true, 16, 6); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 2, gl.SHORT, true, 16, 8); gl.enableVertexAttribArray(3); gl.vertexAttribIPointer(3, 4, gl.UNSIGNED_BYTE, 16, 12);
      const e = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, e); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint8Array(buf, 4 + hl + H.v * 16, H.i * 2), gl.STATIC_DRAW); gl.bindVertexArray(null);
      const M = { va, n: H.i, geo: new Float32Array([...H.c, H.s]), pal: new Float32Array(72), bones: H.b.map(([p, ...o]) => [p, o]), bi: Object.fromEntries(H.bn.map((k, i) => [k, i])), col: H.col };
      H.col.forEach((c, i) => M.pal.set(hex(c), i * 3)); return M;
    })().catch(e => { delete this.models[name]; throw e; });
  }
  /** 輪に人形をならべる。pose(P, ph, i) が姿勢を書く。1回だけ計算して、あとは動かさない */
  addRing(M, { n = 16, r = 1, y = 0, s = 1, k = 1, yaw = 0, pose, pal, fixed = false, seed = 0, off = 0, at }) {
    const gl = this.gl, nb = M.bones.length, W = nb * 3, D = new Float32Array(W * n * 4);
    for (let i = 0; i < n; i++) {
      const ph = ((-i * k / n) % 1 + 1) % 1, P = { r: {}, t: {}, s: {}, m: {}, root: [0, 0, 0], yaw: 0, pitch: 0, roll: 0, sc: 1, dr: 0 };
      pose && pose(P, ph, i, n); const loc = [], wm = []; const th = fixed ? 0 : (i + off) / n * TAU;
      // 円盤の上の置き場所：前（+X）を、進む向き（時計回り）に。yaw=PI/2 で外向き
      const R0 = r + P.dr, base = at ? at(i) : mul(trs(Math.cos(th) * R0, y, Math.sin(th) * R0, 0, -(th + Math.PI / 2) + yaw + P.yaw, 0), trs(P.root[0] * s, P.root[1] * s, P.root[2] * s, P.roll, 0, P.pitch, s * P.sc, s * P.sc, s * P.sc));
      for (let b = 0; b < nb; b++) {
        const [p, o] = M.bones[b], nm = b, R = P.r[nm] || [0, 0, 0], T = P.t[nm] || [0, 0, 0], S = P.s[nm] ?? 1, po = p < 0 ? [0, 0, 0] : M.bones[p][1], sv = typeof S === 'number' ? [S, S, S] : S;
        const l = trs(o[0] - po[0] + T[0], o[1] - po[1] + T[1], o[2] - po[2] + T[2], R[0], R[1], R[2], ...sv); const m3 = P.m[nm]; if (m3) for (let q = 0; q < 3; q++) for (let c = 0; c < 3; c++) l[q * 4 + c] = m3[q * 3 + c] * sv[c]; wm[b] = p < 0 ? mul(base, l) : mul(wm[p], l);
        const inv = trs(-o[0], -o[1], -o[2], 0, 0, 0), m = mul(wm[b], inv); D.set(m, (i * W + b * 3) * 4);
      }
    }
    const t = this.tex(W, n, gl.RGBA32F, 0, 0, gl.NEAREST); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, W, n, gl.RGBA, gl.FLOAT, D);
    let pl = M.pal; if (pal) { pl = M.pal.slice(); for (const k in pal) { const i = M.col.indexOf(k); if (i >= 0) pl.set(hex(pal[k]), i * 3); } }
    const g = { M, n, t, pal: pl, fixed, seed, clay: 1, opt: { n, r, y, s, k, yaw, fixed, seed, off, at } }; this.rings.push(g); this.topDirty = true; return g;
  }
  /** 固定の人形の骨を、あとから動かす（トーンアームだけ） */
  repose(g, fn) { const o = this.rings.indexOf(g); const nw = this.addRing(g.M, { ...g.opt, pose: fn }); this.rings.pop(); this.gl.deleteTexture(g.t); g.t = nw.t; this.topDirty = false; }
  clearRings(keep = () => false) { const gl = this.gl; this.rings = this.rings.filter(g => keep(g) || (gl.deleteTexture(g.t), false)); this.topDirty = true; }
  resize(w, h, dpr) {
    const gl = this.gl, W = Math.max(2, Math.round(w * dpr)), H = Math.max(2, Math.round(h * dpr)); if (this.W === W && this.H === H) return; this.W = W; this.H = H; this.dpr = dpr; this.cv.width = W; this.cv.height = H;
    const f = this.hdr ? gl.RGBA16F : gl.RGBA8; for (const k of ['cT', 'dT']) this[k] && gl.deleteTexture(this[k]); for (const k of ['msC', 'msD']) this[k] && gl.deleteRenderbuffer(this[k]);
    this.msF ??= gl.createFramebuffer(); this.cF ??= gl.createFramebuffer(); this.dF ??= gl.createFramebuffer();
    const smp = Math.min(4, gl.getInternalformatParameter(gl.RENDERBUFFER, f, gl.SAMPLES)?.[0] || 1);
    this.msC = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, this.msC); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, smp, f, W, H); this.msD = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, this.msD); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, smp, gl.DEPTH_COMPONENT24, W, H);
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.msF); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, this.msC); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, this.msD);
    this.cT = this.tex(W, H, f, 0, 0, gl.LINEAR); gl.bindFramebuffer(gl.FRAMEBUFFER, this.cF); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.cT, 0);
    this.hw = W >> 1; this.hh = H >> 1; this.dT = this.tex(this.hw, this.hh, f, 0, 0, gl.LINEAR); gl.bindFramebuffer(gl.FRAMEBUFFER, this.dF); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.dT, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }
  lats() { const p = this.pal; return [[this.disc, p.disc, p.disc, 16], [this.platter, p.plat, p.plat2 || p.plat, 60], [this.tier1, p.t1, p.t1b || p.t1, 32], [this.tier2, p.t2, p.t2b || p.t2, 16], [this.tier3, p.t3, p.t3b || p.t3, 16]].filter(x => x[1] && !(this.hide && this.hide.has(x[0]))); }
  setPal(p) { this.pal = {}; for (const k in p) this.pal[k] = typeof p[k] === 'string' ? hex(p[k]) : p[k]; if (p.bg) this.bg = this.pal.bg; const b = this.bg, d = this.pal.disc || b; this.sky = b.map((v, i) => mix([.56, .53, .58][i], v * .92, .36)); this.bounce = d.map(v => v * .42 + .13); }
  drawRings(u, VP, A, pass) {
    const gl = this.gl; gl.uniformMatrix4fv(u.uVP, false, VP); gl.uniform1i(u.uBones, 0); gl.activeTexture(gl.TEXTURE0);
    for (const g of this.rings) { if (pass === 'top' && g.fixed) continue; if (!!g.glass !== (pass === 'glass')) continue; if (g.off || (this.bare && g.top) || (this.solo && g.fixed)) continue; gl.bindTexture(gl.TEXTURE_2D, g.t); gl.uniform4fv(u.uGeo, g.M.geo); gl.uniform4f(u.uRing, g.fixed ? 0 : 1, 0, 0, 0); gl.uniform2f(u.uPop, g.fixed || this.pop >= 1 ? 99 : Math.max(0, (this.pop - (g.late || 0)) * 3.2), g.n > 1 ? 1.1 / g.n : 0); u.uLift && gl.uniform1i(u.uLift, g.lift || 0); u.uHit && gl.uniform4fv(u.uHit, this.hit); gl.uniform1f(u.uA, A + (g.turn || 0)); u.uDisc && gl.uniform3fv(u.uDisc, pass === 'top' ? [0, 0, 0] : g.top ? [this.off[0], this.off[1] + this.hat, this.off[2]] : this.off); if (u.uPal) gl.uniform3fv(u.uPal, g.pal); if (u.uSeed) gl.uniform1f(u.uSeed, g.seed); if (u.uClay) gl.uniform1f(u.uClay, g.clay); if (u.uGlow) gl.uniform1f(u.uGlow, g.glow || 0); if (u.uGlass) gl.uniform1f(u.uGlass, g.glass ? 1 : 0); gl.bindVertexArray(g.M.va); gl.drawElementsInstanced(gl.TRIANGLES, g.M.n, gl.UNSIGNED_SHORT, 0, g.n); }
  }
  /** うしろの壁の大きな文字（白黒の絵をわたす） */
  setWall(src, rect, ink) { const gl = this.gl; if (this.wallT) gl.deleteTexture(this.wallT); this.wallT = null; if (!src) return; const t = this.wallT = this.tex(src.width, src.height, gl.R8, 0, 0, gl.LINEAR, true); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RED, gl.UNSIGNED_BYTE, src); gl.generateMipmap(gl.TEXTURE_2D); const ex = gl.getExtension('EXT_texture_filter_anisotropic'); ex && gl.texParameterf(gl.TEXTURE_2D, ex.TEXTURE_MAX_ANISOTROPY_EXT, 4); if (rect) this.wallR = rect; if (ink) this.ink = typeof ink === 'string' ? hex(ink) : ink; }
  /** 溝のこさ＝その曲の音の大きさ（0..1 のならび） */
  setWave(a) { const gl = this.gl, n = a.length, d = new Uint8Array(a.map(v => Math.max(0, Math.min(255, v * 255)))); if (this.waveT) gl.deleteTexture(this.waveT); this.waveT = this.tex(n, 1, gl.R8, 0, 0, gl.LINEAR); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, n, 1, gl.RED, gl.UNSIGNED_BYTE, d); }
  camera() {
    const c = this.cam, e = [c.tx + Math.sin(c.az) * Math.cos(c.el) * c.dist, c.ty + Math.sin(c.el) * c.dist, c.tz + Math.cos(c.az) * Math.cos(c.el) * c.dist]; this.eye = e;
    const P = persp(c.fov, this.W / this.H, 1, 80); P[8] = -c.sx; P[9] = -c.sy; this.V = look(e, [c.tx, c.ty, c.tz]); this.VP = mul4(P, this.V); this.IVP = inv4(this.VP);
    const f = 3.9; this.LM = mul4(ortho(-f, f, -f, f, 1, 16), look(this.L.map(v => v * 8), [0, .3, 0]));
  }
  common(u) { const gl = this.gl; gl.uniform3fv(u.uL, this.L); gl.uniform3fv(u.uEye, this.eye); u.uSky && gl.uniform3fv(u.uSky, this.sky); u.uBounce && gl.uniform3fv(u.uBounce, this.bounce); u.uKey && gl.uniform3fv(u.uKey, this.key); u.uFill && gl.uniform3fv(u.uFill, this.fill); u.uShOn && gl.uniform1f(u.uShOn, 1); u.uQ && gl.uniform1f(u.uQ, this.q); gl.uniformMatrix4fv(u.uLM, false, this.LM); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, this.shT); gl.uniform1i(u.uShadow, 1); }
  /** 1回転の16枚を取っておく（カメラも曲も同じ間だけ）。key が変わったら描き直す */
  play(A, slot, key, budget) {
    const gl = this.gl, B = this.W * this.H * 4 * 16; if (B > budget) { this.render(A, slot); return false; } const K = this.kept ??= { key: '', t: [], ok: 0 }; if (K.W !== this.W || K.H !== this.H) { this.drop(); K.W = this.W; K.H = this.H; } if (K.key !== key) { K.key = key; K.ok = 0; }
    K.f ??= gl.createFramebuffer(); const hit = K.ok >> slot & 1; if (!hit) { K.t[slot] ??= this.tex(this.W, this.H, gl.RGBA8, 0, 0, gl.NEAREST); gl.bindFramebuffer(gl.FRAMEBUFFER, K.f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, K.t[slot], 0); this.render(A, slot, K.f); K.ok |= 1 << slot; }
    gl.activeTexture(gl.TEXTURE0); gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.W, this.H); const u = this.use('cp'); gl.bindTexture(gl.TEXTURE_2D, K.t[slot]); gl.uniform1i(u.uT, 0); gl.bindVertexArray(this.empty); gl.drawArrays(gl.TRIANGLES, 0, 3); return !!hit;
  }
  drop() { const K = this.kept; if (!K) return; for (const t of K.t) t && this.gl.deleteTexture(t); K.t = []; K.ok = 0; K.key = ''; }
  render(A = this.A, time = 0, target = null, rs = 1) {
    const W = Math.round(this.W * rs), H = Math.round(this.H * rs), hw = W >> 1, hh = H >> 1;
    const gl = this.gl; if (!this.W || !this.pal) return; this.A = A; this.camera(); gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK); gl.depthMask(true);
    if (this.topDirty) { this.topDirty = false; gl.bindFramebuffer(gl.FRAMEBUFFER, this.topF); gl.viewport(0, 0, 512, 512); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.disable(gl.CULL_FACE); const u = this.use('top'); const V = new Float32Array([1 / 3.1, 0, 0, 0, 0, 0, .25, 0, 0, 1 / 3.1, 0, 0, 0, 0, 0, 1]); 
      gl.uniform1f(u.uY, 0); this.drawRings(u, V, 0, 'top'); gl.bindTexture(gl.TEXTURE_2D, this.topT); gl.generateMipmap(gl.TEXTURE_2D); gl.enable(gl.CULL_FACE); }
    // 影
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.shF); gl.viewport(0, 0, this.SS, this.SS); gl.clear(gl.DEPTH_BUFFER_BIT); gl.disable(gl.CULL_FACE); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 2); let u = this.use('sh'); this.drawRings(u, this.LM, A, 'sh');
    u = this.use('lsh'); gl.uniformMatrix4fv(u.uVP, false, this.LM); gl.uniform3f(u.uOff, 0, 0, 0); for (const [g] of this.lats()) { gl.uniform3fv(u.uOff, g === this.platter ? [0, 0, 0] : this.off); gl.bindVertexArray(g.va); gl.drawElements(gl.TRIANGLES, g.n, gl.UNSIGNED_SHORT, 0); } gl.disable(gl.POLYGON_OFFSET_FILL); 
    if (this.upTo === 1) return; // 本番
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.msF); gl.viewport(0, 0, W, H); gl.clear(gl.DEPTH_BUFFER_BIT); gl.disable(gl.DEPTH_TEST); u = this.use('bg'); this.common(u); gl.uniformMatrix4fv(u.uIVP, false, this.IVP); gl.uniform3fv(u.uBg, this.bg); gl.uniform1f(u.uFloor, this.floor ?? -.30); gl.uniform3fv(u.uInk, this.ink); gl.uniform1f(u.uWz, this.wz); gl.uniform1f(u.uWallOn, this.wallT ? this.wallOn : 0); gl.uniform4fv(u.uWallR, this.wallR); gl.uniform1f(u.uFoc, this.cam.dist + (this.cam.focus || 0)); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, this.wallT || this.topT); gl.uniform1i(u.uWall, 2); gl.uniform1f(u.uBaseR, this.pal.disc ? 3.12 : .01); gl.bindVertexArray(this.empty); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.enable(gl.DEPTH_TEST);
    if (this.upTo === 2) return; u = this.use('lat'); this.common(u); gl.uniform4fv(u.uHit, this.hit); gl.uniformMatrix4fv(u.uVP, false, this.VP); gl.uniform3f(u.uOff, 0, 0, 0); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, this.topT); gl.uniform1i(u.uTop, 2); gl.uniform4f(u.uTopB, 3.1, 0, 0, 0); gl.uniform1f(u.uA, A); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, this.waveT || this.topT); gl.uniform1i(u.uWave, 3);
    for (const [g, c, c2, n] of this.lats()) { gl.uniform3fv(u.uCol, c); gl.uniform3fv(u.uCol2, c2); gl.uniform1f(u.uKind, g.kind); gl.uniform3fv(u.uOff, g === this.platter ? [0, 0, 0] : this.off); gl.uniform1f(u.uN, n); gl.bindVertexArray(g.va); gl.drawElements(gl.TRIANGLES, g.n, gl.UNSIGNED_SHORT, 0); }
    if (this.upTo === 3) return; gl.enable(gl.CULL_FACE); u = this.use('fig'); this.common(u); this.drawRings(u, this.VP, A); gl.enable(gl.BLEND); gl.depthMask(false); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); this.drawRings(u, this.VP, A, 'glass'); gl.disable(gl.BLEND); gl.depthMask(true);
    if (this.upTo === 4) return; gl.bindFramebuffer(gl.READ_FRAMEBUFFER, this.msF); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, this.cF); gl.blitFramebuffer(0, 0, W, H, 0, 0, W, H, gl.COLOR_BUFFER_BIT, gl.NEAREST); gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER, [gl.COLOR_ATTACHMENT0, gl.DEPTH_ATTACHMENT]);
    gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.bindVertexArray(this.empty); gl.activeTexture(gl.TEXTURE0);
    const c = this.cam, foc = c.dist + (c.focus || 0), mx = hh * .016; if (c.ap > 0) { gl.bindFramebuffer(gl.FRAMEBUFFER, this.dF); gl.viewport(0, 0, hw, hh); gl.enable(gl.SCISSOR_TEST); gl.scissor(0, 0, hw, hh); u = this.use('dof'); gl.bindTexture(gl.TEXTURE_2D, this.cT); gl.uniform1i(u.uT, 0); gl.uniform2f(u.uPx, 1 / this.hw, 1 / this.hh); gl.uniform2f(u.uS, W / this.W, H / this.H); gl.uniform4f(u.uF, foc, c.ap * hh / 450, mx, 0); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.disable(gl.SCISSOR_TEST); }
    if (this.upTo === 5) return; gl.bindFramebuffer(gl.FRAMEBUFFER, target); gl.viewport(0, 0, this.W, this.H); u = this.use('out'); gl.uniform2f(u.uS, W / this.W, H / this.H); gl.bindTexture(gl.TEXTURE_2D, this.cT); gl.uniform1i(u.uT, 0); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, this.dT); gl.uniform1i(u.uD, 3); gl.uniform1f(u.uDof, c.ap > 0 ? 1 : 0); gl.uniform1f(u.uGrain, .012); gl.uniform1f(u.uTime, time % 7); gl.uniform1f(u.uFade, this.fade); gl.uniform3fv(u.uBg, this.bg); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.activeTexture(gl.TEXTURE0);
  }
}
function inv4(m) { const r = new Float32Array(16), [a00, a01, a02, a03, a10, a11, a12, a13, a20, a21, a22, a23, a30, a31, a32, a33] = m, b00 = a00 * a11 - a01 * a10, b01 = a00 * a12 - a02 * a10, b02 = a00 * a13 - a03 * a10, b03 = a01 * a12 - a02 * a11, b04 = a01 * a13 - a03 * a11, b05 = a02 * a13 - a03 * a12, b06 = a20 * a31 - a21 * a30, b07 = a20 * a32 - a22 * a30, b08 = a20 * a33 - a23 * a30, b09 = a21 * a32 - a22 * a31, b10 = a21 * a33 - a23 * a31, b11 = a22 * a33 - a23 * a32, d = 1 / (b00 * b11 - b01 * b10 + b02 * b09 + b03 * b08 - b04 * b07 + b05 * b06);
  r[0] = (a11 * b11 - a12 * b10 + a13 * b09) * d; r[1] = (a02 * b10 - a01 * b11 - a03 * b09) * d; r[2] = (a31 * b05 - a32 * b04 + a33 * b03) * d; r[3] = (a22 * b04 - a21 * b05 - a23 * b03) * d; r[4] = (a12 * b08 - a10 * b11 - a13 * b07) * d; r[5] = (a00 * b11 - a02 * b08 + a03 * b07) * d; r[6] = (a32 * b02 - a30 * b05 - a33 * b01) * d; r[7] = (a20 * b05 - a22 * b02 + a23 * b01) * d; r[8] = (a10 * b10 - a11 * b08 + a13 * b06) * d; r[9] = (a01 * b08 - a00 * b10 - a03 * b06) * d; r[10] = (a30 * b04 - a31 * b02 + a33 * b00) * d; r[11] = (a21 * b02 - a20 * b04 - a23 * b00) * d; r[12] = (a11 * b07 - a10 * b09 - a12 * b06) * d; r[13] = (a00 * b09 - a01 * b07 + a02 * b06) * d; r[14] = (a31 * b01 - a30 * b03 - a32 * b00) * d; r[15] = (a20 * b03 - a21 * b01 + a22 * b00) * d; return r; }
