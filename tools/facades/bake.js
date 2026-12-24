// Bakes the facade tiles: real geometry -> orthographic G-buffer -> occlusion from a few hundred shadow maps -> weathering -> 512 px tiles.
// The geometry is drawn 3 x 3 times, so shade and dirt run on over the tile borders and a wall of one tile shows no seams.
import * as THREE from 'three';
import { S, STRIDE } from './kit.js';
import { drawLabels } from './labels.js';
import { TILES } from './tiles.js';
const q = new URLSearchParams(location.search), SS = +(q.get('ss') || 3), N = 512, G = N * SS, DIRS = +(q.get('dirs') || 160), SH = 2048;
const NOISE = `
uint hh(uint x){ x^=x>>16; x*=0x7feb352du; x^=x>>15; x*=0x846ca68bu; x^=x>>16; return x; }
float H(ivec2 c,int s){ return float(hh(hh(uint(c.x+4096)*1597334677u ^ uint(c.y+4096)*3812015801u) ^ uint(s+99)*2798796415u) >> 8)/16777216.; }
int im(int a,int n){ a%=n; return a<0?a+n:a; }
float vn(vec2 q, ivec2 n, int s){ vec2 p=q*vec2(n); ivec2 i=ivec2(floor(p)); vec2 f=fract(p); f=f*f*f*(f*(f*6.-15.)+10.);
  int x0=im(i.x,n.x),x1=im(i.x+1,n.x),y0=im(i.y,n.y),y1=im(i.y+1,n.y); return mix(mix(H(ivec2(x0,y0),s),H(ivec2(x1,y0),s),f.x),mix(H(ivec2(x0,y1),s),H(ivec2(x1,y1),s),f.x),f.y); }
float fb(vec2 q, ivec2 n, int s){ float a=.5,t=0.,w=0.; for(int i=0;i<5;i++){ t+=a*vn(q,n,s+i*7); w+=a; a*=.56; n*=2; } return t/w; }
vec3 hue(float h){ return clamp(abs(fract(h+vec3(0.,.6667,.3333))*6.-3.)-1.,0.,1.); }`;
const VERT = `precision highp float; in vec3 position,normal,off; in vec4 aC,aA,aB; uniform mat4 uVP; out vec3 vP,vN; out vec4 vC,vA,vB;
void main(){ vP=position; vP.xy+=off.xy*3.2; vN=normal; vC=aC; vA=aA; vB=aB; gl_Position=uVP*vec4(vP,1.); }`;
const GBUF = `precision highp float; precision highp int; uniform sampler2D uAtlas; uniform float uPx; uniform int uSeed; in vec3 vP,vN; in vec4 vC,vA,vB; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2;
${NOISE}
void main(){ vec2 q=vP.xy/3.2; vec3 n=normalize(vN); if(n.z<0.) n=-n; vec3 C=vC.rgb,a=C; float g=vC.a,p=vA.y,r=vA.z,sd=vA.w,k=vB.w,e=vB.z,gl=0.,h=0.; int id=int(vA.x+.5), sI=int(sd*997.); vec2 uv=vB.xy;
  if(id==0){ a*=.92+.14*fb(q,ivec2(26),sI); r=clamp(r+.12*(fb(q,ivec2(30),4)-.5),.05,1.); }
  else if(id==1){ float t=fb(q,ivec2(9),11), f=fb(q,ivec2(80),17), w=fb(q+.02*vec2(vn(q,ivec2(14),5),vn(q,ivec2(14),6)),ivec2(5),31); a*=.90+.13*t+.09*(f-.5);
    float ed=smoothstep(0.,.13,q.x)*smoothstep(1.,.87,q.x)*smoothstep(0.,.10,q.y)*smoothstep(1.,.90,q.y), fb1=mix(fb(q,ivec2(5),23),fb(q,ivec2(5),24+uSeed*3),ed)*.80+.20*f+.06*(vn(q,ivec2(160),29)-.5);
    float on=step(.01,k), fo=smoothstep(.735-.20*k,.760-.20*k,fb1)*on, fl=smoothstep(.785-.20*k,.800-.20*k,fb1)*on, cr=(1.-smoothstep(0.,.0045,abs(w-.5)))*smoothstep(.55,.68,mix(vn(q,ivec2(5),37),vn(q,ivec2(5),38+uSeed),ed));
    a=mix(a,mix(a,vec3(.56,.54,.47),.55)*(.90+.2*f),fo); a=mix(a,vec3(.34,.32,.285)*(.75+.5*f),fl); p*=1.-.45*fo; p*=1.-fl; a*=1.-.30*cr; h=.0034*t+.0016*f-.0010*fo-.0018*fl-.0010*cr; r=mix(r,.96,fl); }
  else if(id==2){ float t=fb(q,ivec2(6),41), f=fb(q,ivec2(70),43); a*=.70+.42*t+.26*(f-.5); float po=smoothstep(.70,.76,fb(q,ivec2(64),47)); a*=1.-.35*po; h=.0030*t+.0016*f-.003*po;
    if(k>0.){ float c=floor(3.2/k+.5), y=q.y*c, l=min(fract(y),1.-fract(y))/c*3.2; float b=vn(vec2(q.x,(floor(y)+.5)/c),ivec2(3,int(c)),51); a*=.90+.2*b; a*=1.-.28*(1.-smoothstep(.002,.010,l)); h+=.0022*b-.002*(1.-smoothstep(.0,.008,l)); } }
  else if(id==3){ vec2 b=q*vec2(12.,40.); float row=floor(b.y); b.x+=.5*mod(row,2.); ivec2 c=ivec2(im(int(floor(b.x)),12),im(int(row),40)); vec2 f=fract(b); float fn=fb(q,ivec2(60),53), ex=min(f.x,1.-f.x)*.2667, ey=min(f.y,1.-f.y)*.08, m=1.-smoothstep(.0045,.0095,min(ex,ey)+.011*(fn-.55)+.004*(fb(q,ivec2(150),54)-.5)); float h1=H(c,61),h2=H(c,62);
    a*=mix(vec3(1.12,1.10,1.05),vec3(.66,.58,.60),h1*h1)*(.82+.36*fn); a=mix(a,vec3(.50,.40,.33),.28*step(.90,h2)); a=mix(a,vec3(.31,.29,.255)*(.65+.6*fn),m); p*=1.-m*.6; h=(1.-m)*.009+.0022*fn+(h2-.5)*.012*(f.x-.5)+(h1-.5)*.004; r=.93; if(k>0.){ float w=fb(q,ivec2(3),57)*.82+.18*fb(q,ivec2(40),58), pl=smoothstep(.60-.2*k,.612-.2*k,w), rim=smoothstep(.575-.2*k,.60-.2*k,w); a*=1.-.35*rim*(1.-pl); a=mix(a,vec3(.36,.335,.295)*(.72+.5*fb(q,ivec2(14),59)),pl); h=mix(h,.018+.002*fn,pl); } }
  else if(id==4){ vec2 w=k>.5?q.yx:q; float gr=vn(w,ivec2(170,5),sI)*.6+vn(w,ivec2(420,14),sI+3)*.4, f=fb(q,ivec2(12),9); a*=.58+.62*gr*(.7+.6*f); h=.0010*gr; r=clamp(r+.15*(gr-.5),.2,1.); }
  else if(id==5){ float f=fb(q,ivec2(44),sI%7+70), f2=fb(q,ivec2(130),75), ru=smoothstep(1.02-.72*k,1.10-.60*k,f*.8+f2*.34); a*=.88+.2*f; vec3 rc=mix(vec3(.085,.034,.018),vec3(.30,.125,.045),f2); a=mix(a,rc,ru); p*=1.-ru; r=mix(r,.95,ru); h=.0010*ru*f2; }
  else if(id==6){ float w=vn(q,ivec2(20),81); vec3 room=mix(vec3(.016,.019,.022),vec3(.060,.066,.068),smoothstep(.15,1.05,uv.y))*(.75+.5*w); room+=vec3(.05,.045,.04)*smoothstep(.02,.0,abs(uv.y-.93))*step(.2,uv.x);
    float t=k, fo=.5+.5*sin(vP.x*64.+3.*sin(vP.x*11.+sd*9.)+uv.y*1.5), f2=.5+.5*sin(vP.x*151.+2.*sin(vP.x*23.)), cv=0.; float ed=.035*sin(uv.y*4.+sd*20.)+.02*sin(uv.y*13.);
    if(t<.5) cv=0.; else if(t<1.5) cv=max(1.-smoothstep(0.,.012,uv.x-.24-ed),1.-smoothstep(0.,.012,.78-uv.x+ed)); else if(t<2.5) cv=1.; else if(t<3.5) cv=1.-smoothstep(0.,.010,uv.y-.56); else if(t<4.5) cv=1.-smoothstep(0.,.012,uv.x-.52-ed*1.6); else if(t<5.5){ cv=.0; }
    vec3 cu=C*(.30+.55*fo+.18*f2)*(.62+.38*smoothstep(-.1,.6,uv.y)); if(sd>.45&&t<4.5) cu*=mix(vec3(1.),vec3(1.12,1.03,.84),step(.78,vn(vec2(uv.x,uv.y),ivec2(26,30),sI))*.9); a=mix(room,cu*.62,cv); float ni=mix(.55+.40*smoothstep(-.1,1.1,uv.y)-.25*w,.30+.38*fo,cv);
    if(t>5.5&&t<6.5){ float s=fract(vP.y*20.); a=mix(room,C*(.35+.6*s)*.7,step(.30+.35*step(.5,fract(sd*3.7)),uv.y)); ni=.55+.35*s; }                    // blinds
    if(t>6.5&&t<7.5){ float tu=smoothstep(.030,.0,abs(fract(uv.y*2.6+.1)-.9))*step(.18,fract(uv.x*2.+.3)); a=room*1.5+vec3(.30,.33,.34)*tu*.5+vec3(.020,.019,.018)*step(.42,H(ivec2(floor(uv*vec2(11.,1.))),sI))*smoothstep(.02,.0,uv.y-.18-.16*H(ivec2(floor(uv*vec2(11.,1.))),sI+5)); ni=.55+.5*tu; }  // office or factory with tubes
    e=ni; gl=1.; r=.07; h=.0004*vn(q,ivec2(9),83); }
  else if(id==7){ int t=int(k+.5); float s2=fract(sd*13.7); vec3 D=mix(mix(a,hue(fract(s2+.13))*.34+.07,.75),vec3(.62,.57,.47),step(.50,s2)); float m=0.; vec2 w=uv;
    if(t==1) m=step(.70,fract(w.x*17.)); else if(t==2){ m=.5*step(.62,fract(w.x*9.))+.5*step(.62,fract(w.y*9.)); m=max(m,step(.94,fract(w.x*18.))*.8); } else if(t==3){ vec2 c=w*15.; c.x+=.5*mod(floor(c.y),2.); vec2 ic=floor(c),fc=fract(c)-.5+(vec2(H(ivec2(ic),4),H(ivec2(ic),5))-.5)*.35; float an=atan(fc.y,fc.x); m=smoothstep(.02,-.02,length(fc)-.17-.09*cos(an*5.+H(ivec2(ic),3)*6.))*step(.25,H(ivec2(ic),6)); m=max(m,.5*smoothstep(.62,.70,vn(w,ivec2(40),7))); } else if(t==4) m=step(.55,fract(w.y*8.)); else if(t==5){ vec2 c=w*22.; c.x+=.5*mod(floor(c.y),2.); vec2 fc=fract(c)-.5; m=.8*smoothstep(.20,.12,length(fc)); }
    a=mix(a,D,m*.62); if(t==3||t==6){ float bd=step(w.y,.10)+step(.84,abs(w.x-.5)*2.)*0.; a=mix(a,vec3(.72,.42,.08)*(.7+.6*step(.5,fract(w.x*22.))),clamp(bd,0.,1.)*.85); } a*=.86+.2*fb(q,ivec2(60),sI); h=.0004*vn(q,ivec2(300),7); r=.95; }
  else if(id==8){ float c=floor(3.2/k+.5); vec2 b=q*c; ivec2 ic=ivec2(im(int(floor(b.x)),int(c)),im(int(floor(b.y)),int(c))); vec2 f=fract(b), d=min(f,1.-f)*k; float m=1.-smoothstep(.0015,.0045,min(d.x,d.y)), h1=H(ic,91); a*=.88+.18*h1+.10*(fb(q,ivec2(16),93)-.5); a=mix(a,vec3(.33,.31,.28),m*.8); p*=1.-m*.7; r=mix(r,.9,m); h=(1.-m)*.0018+(h1-.5)*.0035*(f.x-.5)+(H(ic,92)-.5)*.0035*(f.y-.5); }
  else if(id==9){ a=texture(uAtlas,uv).rgb*C; a=mix(vec3(dot(a,vec3(.25,.62,.13))),a,.80)*.86; r=vA.z; }
  else if(id==10){ a*=.38+.62*sd+.25*uv.x; r=.55; }
  else if(id==11){ float y=vP.y*3.+sd*7., nd=smoothstep(.06,.0,abs(fract(y)-.5)), gr=vn(vec2(uv.x*3.,q.y),ivec2(40,6),sI); a*=.62+.55*gr+.22*(sd-.5); a*=1.-.45*nd; h=.004*nd; r=.7; }
  else if(id==12){ a*=.95+.07*fb(q,ivec2(5),95); r=clamp(r+.06*(fb(q,ivec2(40),96)-.5),.1,1.); }
  else if(id==13){ a*=.80+.25*vn(q,ivec2(90),97); gl=.45; e=.72; r=.35; }
  else if(id==14){ float c=k>0.?floor(3.2/k+.5):8.; vec2 b=q*c, f=fract(b)-.5; vec2 u2=abs(f); float st=max(max(u2.x,u2.y),(u2.x+u2.y)*.7071), s4=max((u2.x+u2.y)*.7071*1.12,min(max(u2.x,u2.y)*1.12,9.)), st8=min(max(u2.x,u2.y),(u2.x+u2.y)*.7071);
    vec3 A=C,B=vec3(.82,.80,.72),D=vec3(.62,.42,.10); a=B; a=mix(a,A,step(st8,.335)); a=mix(a,D,step(st8,.235)); a=mix(a,B,step(st8,.215)); a=mix(a,A*vec3(.5,.9,1.3),step(length(f),.10)); float gt=min(abs(st8-.335),min(.5-max(u2.x,u2.y),9.))/c*3.2; a*=1.-.4*(1.-smoothstep(.001,.004,gt)); a*=.88+.2*vn(q,ivec2(110),99); r=.28; h=.0012*smoothstep(.0,.004,gt); }
  else if(id==15){ float f=fb(q,ivec2(30,9),sI%5+100), f2=fb(q,ivec2(110,40),107), st=fb(q,ivec2(60,2),109), ru=smoothstep(1.-.66*k,1.12-.52*k,f*.55+st*.42+f2*.22); a*=.78+.34*f; vec3 rc=mix(vec3(.10,.042,.02),vec3(.33,.145,.055),f2); a=mix(a,rc,ru); p*=1.-ru; r=mix(r,.93,ru); h=.0008*ru; }
  else if(id==16){ }
  else if(id==17){ a*=.80+.30*uv.y+.10*(vn(q,ivec2(5),111)-.5); float bl=step(.60+.38*sd,uv.y); a=mix(a,vec3(.30,.33,.34),bl*.16); n=normalize(n+vec3((fract(sd*17.)-.5)*.028,(fract(sd*31.)-.5)*.028,0.)); gl=1.; r=.04; e=.55+.3*uv.y; h=.0006*vn(q,ivec2(6),113); if(k>.5){ e=0.; a*=.8; } }
  else if(id==18){ float f=vn(q,ivec2(300),sI), f2=vn(q,ivec2(170),sI+1); a*=.55+.75*f; h=.006*f+.005*f2; r=.9; }
  else if(id==19){ vec2 c=vP.xy*vec2(16.875,16.875); c+=.0; ivec2 ic=ivec2(floor(c)); vec2 fc=fract(c); bool o=((ic.x+ic.y)&1)==0; float s=o?fc.y:fc.x, l=o?fc.x:fc.y, h1=H(ic,121), st=fract(s*3.), dk=smoothstep(0.,.14,min(st,1.-st)), en=smoothstep(0.,.12,min(l,1.-l)); a*=(.62+.5*h1)*(.55+.45*dk)*(.62+.38*en)*(.8+.4*fb(q,ivec2(10),122)); h=.004*dk+.004*en; r=.85; }
  if(h!=0.){ vec2 d=clamp(vec2(dFdx(h),dFdy(h))/uPx,-1.4,1.4); n=normalize(n-vec3(d,0.)*n.z); }
  o0=vec4(a,g); o1=vec4(n,r); o2=vec4(vP.z,p,gl,e); }`;
const FSV = `precision highp float; in vec3 position; out vec2 u; void main(){ u=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }`;
const ACC = `precision highp float; in vec2 u; uniform sampler2D tN,tZ; uniform highp sampler2D tS; uniform mat4 uL; uniform vec3 uD; uniform float uW; out vec4 o;
void main(){ vec3 n=texture(tN,u).xyz; float c=max(dot(normalize(n),uD),0.); vec3 P=vec3(u*3.2,texture(tZ,u).x)+n*.005+uD*.004; vec3 s=(uL*vec4(P,1.)).xyz*.5+.5; float v=step(s.z-.0002,texture(tS,s.xy).r); o=vec4(v*c*uW,c*uW,v*c,c); }`;
// sun arc: for one azimuth in the wall plane, the share of elevations (0 along the wall .. 1 straight on) from which the sun is blocked
const ARC = `precision highp float; in vec2 u; uniform sampler2D tN,tZ; uniform highp sampler2D tS; uniform mat4 uL; uniform vec3 uD,uK; out vec4 o;
void main(){ vec3 n=normalize(texture(tN,u).xyz); vec3 P=vec3(u*3.2,texture(tZ,u).x)+n*.006+uD*.004; vec3 s=(uL*vec4(P,1.)).xyz*.5+.5; o=vec4(uK*(1.-step(s.z-.0002,texture(tS,s.xy).r)),0.); }`;
const COMP = `precision highp float; precision highp int; in vec2 u; uniform sampler2D t0,t1,t2,tA,tH; uniform vec4 uLp[8]; uniform float uLr[8]; uniform int uLn,uGround,uSeed; uniform vec4 uW2; uniform float uDim;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2; layout(location=3) out vec4 o3; layout(location=4) out vec4 o4;
${NOISE}
void main(){ vec4 c=texture(t0,u), nr=texture(t1,u), zz=texture(t2,u), A=texture(tA,u); vec3 a=c.rgb,n=normalize(nr.xyz); float g=c.a,z=zz.x,p=zz.y,gl=zz.z,e=zz.w,r=nr.w; float a0=A.x/max(A.y,1e-4), ao=a0/(1.-.5*(1.-a0));
  // rain marks under every ledge, sill, slab and bracket
  float hit=9.; float ph=H(ivec2(u*1536.),3)*.04; for(int i=0;i<34;i++){ float t=.012+float(i)*.040+ph; vec2 w=u+vec2(0.,t/3.2); if(uGround==1&&w.y>1.) break; if(texture(t2,w).x-z>.035){ hit=t; break; } }
  float wx=u.x+.0035*(fb(u,ivec2(7,12),205)-.5), c1=vn(vec2(wx,u.y),ivec2(64,1),201), c2=vn(vec2(wx,u.y),ivec2(200,2),202), c3=vn(u,ivec2(20,1),203), front=smoothstep(.55,.95,n.z);
  float c4=smoothstep(.34,.66,vn(vec2(wx,u.y),ivec2(15,1),207)*.65+vn(vec2(wx,u.y),ivec2(37,1),208)*.35), len=.035+1.9*pow(clamp(c1*.55+c2*.45,0.,1.),2.4)*(.25+1.2*c3)*(.12+.88*c4), st=hit<8.?(1.-smoothstep(len*.30,len,hit))*(.30+.70*c2)*(.35+.65*c4)*(.60+.40*exp(-hit*3.)):0.; st=(st*(.55+.75*fb(u,ivec2(44,14),206))+(hit<8.?.34*exp(-hit*16.):0.))*g*front*uW2.x*mix(1.,.22,smoothstep(-.15,-.55,z));
  a=mix(a,vec3(.050,.053,.043),clamp(st*.80,0.,.88)); r=mix(r,.95,clamp(st*.6,0.,1.));
  // old damp: the noise is the same on every tile near the border, so different tiles meet without a line
  float ed=smoothstep(0.,.13,u.x)*smoothstep(1.,.87,u.x)*mix(smoothstep(0.,.10,u.y)*smoothstep(1.,.90,u.y),1.,float(uGround)); float bl=mix(fb(u,ivec2(3,3),300),fb(u,ivec2(3,3),301+uSeed),ed), bf=fb(u,ivec2(24),299); float dm=smoothstep(.54,.82,bl*.78+bf*.28)*g*uW2.y*front; a=mix(a,a*vec3(.50,.495,.455),clamp(dm,0.,1.)); r=mix(r,.97,clamp(dm*.5,0.,1.));
  float vq=mix(vn(vec2(wx,u.y),ivec2(40,1),310)*.6+vn(vec2(wx,u.y),ivec2(130,2),311)*.4,vn(vec2(wx,u.y),ivec2(40,1),320+uSeed)*.6+vn(vec2(wx,u.y),ivec2(130,2),321+uSeed)*.4,ed), vs=smoothstep(.62,.93,vq+.30*(bl-.5))*(.35+.9*fb(u,ivec2(5,3),312))*g*uW2.z*front; a=mix(a,a*vec3(.55,.555,.50),clamp(vs*.62,0.,1.));
  // splash and road dust near the ground, dust on everything that faces up, dirt in corners
  if(uGround==1){ float y=u.y*3.2; float d=exp(-y*3.2)*(.45+.75*bf)*g; a=mix(a,vec3(.23,.185,.135),clamp(d*1.05,0.,.85)); p*=1.-clamp(d,0.,1.)*.8; r=mix(r,.97,clamp(d,0.,1.)); }
  float up=smoothstep(.35,.85,n.y)*(g*.7+.15); a=mix(a,vec3(.27,.235,.185),up*.55); p*=1.-up*.45; r=mix(r,.95,up*.6);
  a*=mix(vec3(1.),vec3(.70,.66,.58),(1.-smoothstep(.12,.75,ao))*g*.65); p*=1.-.8*clamp(max(st,dm*.35),0.,1.);
  a=mix(vec3(dot(a,vec3(.25,.62,.13))),a,uW2.w); float li=0.; vec3 P=vec3(u*3.2,z); for(int i=0;i<uLn;i++){ vec3 L=uLp[i].xyz-P; float d2=dot(L,L); li+=uLp[i].w*(max(dot(n,L)/sqrt(d2),0.)*.8+.2)*uLr[i]/(d2+uLr[i]*.5); } float lm=dot(a,vec3(.3,.6,.1)); float ni=e+li*(.10+1.25*lm)*mix(1.,.30,smoothstep(-.05,.12,z))*(.16+.84*sqrt(ao))*(1.-gl)*(1.-smoothstep(.45,.95,p));
  // rooms seen through an opening: sun hardly gets there, but the engine lights the flat wall as a whole, so the colour carries it
  vec3 f=a*mix(1.,mix(uDim,1.,smoothstep(.04,.62,a0)),smoothstep(-.04,-.40,z)*(1.-gl)); o0=vec4(f,1.); o1=vec4(p,p,p,1.); o2=vec4(n,1.); o3=vec4(r,gl,clamp(ni,0.,1.),ao); o4=vec4(texture(tH,u).rgb,1.); }`;
const DOWN = `precision highp float; in vec2 u; uniform sampler2D c0,c1,c2,c3,c4; uniform int uSS; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2; layout(location=3) out vec4 o3; layout(location=4) out vec4 o4;
vec3 enc(vec3 c){ return mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c)); }
void main(){ ivec2 b=ivec2(gl_FragCoord.xy)*uSS; vec4 s0=vec4(0.),s1=s0,s2=s0,s3=s0,s4=s0; for(int j=0;j<uSS;j++)for(int i=0;i<uSS;i++){ ivec2 t=b+ivec2(i,j); s0+=texelFetch(c0,t,0); s1+=texelFetch(c1,t,0); s2+=texelFetch(c2,t,0); s3+=texelFetch(c3,t,0); s4+=texelFetch(c4,t,0);} float k=1./float(uSS*uSS); s0*=k;s1*=k;s2*=k;s3*=k;s4*=k; vec3 n=normalize(s2.xyz);
  o0=vec4(enc(clamp(s0.rgb,0.,1.)),1.); o1=vec4(s1.rgb,1.); o2=vec4(n.xy*.5+.5,s3.r,1.); o3=vec4(s3.g,s3.b,s3.a,1.); o4=vec4(s4.rgb,1.); }`;

const raw = (o) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, ...o });
let ren, gb, sh, acc, arc, comp, out, scene, cam, fsScene, fsCam, tri, mG, mD, mA, mH, mC, mDown;
async function init() {
  for (const w of [700, 800]) for (const [sub, range] of [['bengali', 'U+0951-0952,U+0964-0965,U+0980-09FE,U+200C-200D,U+20B9,U+25CC'], ['latin', 'U+0000-00FF,U+2000-206F,U+2122']]) { const f = new FontFace('Anek', `url(${window.FONTS}/anek-bangla-${sub}-${w}-normal.woff2)`, { weight: String(w), unicodeRange: range }); await f.load(); document.fonts.add(f); }
  ren = new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' }); ren.setPixelRatio(1); ren.setSize(64, 64); document.body.appendChild(ren.domElement); ren.autoClear = false; const gl = ren.getContext(); for (const e of ['EXT_color_buffer_float', 'EXT_float_blend', 'OES_texture_float_linear']) if (!gl.getExtension(e)) throw new Error('no ' + e);
  const HF = THREE.HalfFloatType, rt = (w, o) => new THREE.WebGLRenderTarget(w, w, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, depthBuffer: false, generateMipmaps: false, ...o });
  gb = rt(G, { count: 3, type: HF, depthBuffer: true }); acc = rt(G, { type: THREE.FloatType }); arc = rt(G, { type: THREE.FloatType }); comp = rt(G, { count: 5, type: HF }); out = rt(N, { count: 5, type: THREE.UnsignedByteType });
  sh = rt(SH, { depthBuffer: true, wrapS: THREE.ClampToEdgeWrapping, wrapT: THREE.ClampToEdgeWrapping }); sh.depthTexture = new THREE.DepthTexture(SH, SH, THREE.UnsignedIntType);
  const atlas = new THREE.CanvasTexture(drawLabels()); atlas.generateMipmaps = true; atlas.minFilter = THREE.LinearMipmapLinearFilter; atlas.anisotropy = 8; atlas.colorSpace = THREE.SRGBColorSpace;
  cam = new THREE.OrthographicCamera(0, S, S, 0, 0, 12); cam.position.set(0, 0, 6); cam.updateMatrixWorld(); cam.updateProjectionMatrix(); const vp = new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
  mG = raw({ vertexShader: VERT, fragmentShader: GBUF, uniforms: { uVP: { value: vp }, uAtlas: { value: atlas }, uPx: { value: S / G }, uSeed: { value: 0 } } });
  mD = raw({ vertexShader: VERT, fragmentShader: 'precision highp float; out vec4 o; void main(){ o=vec4(1.); }', uniforms: { uVP: { value: new THREE.Matrix4() } }, polygonOffset: true, polygonOffsetFactor: 1.5, polygonOffsetUnits: 2 });
  mA = raw({ vertexShader: FSV, fragmentShader: ACC, depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, uniforms: { tN: { value: gb.textures[1] }, tZ: { value: gb.textures[2] }, tS: { value: sh.depthTexture }, uL: { value: new THREE.Matrix4() }, uD: { value: new THREE.Vector3() }, uW: { value: 1 } } });
  mH = raw({ vertexShader: FSV, fragmentShader: ARC, depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, uniforms: { tN: { value: gb.textures[1] }, tZ: { value: gb.textures[2] }, tS: { value: sh.depthTexture }, uL: { value: new THREE.Matrix4() }, uD: { value: new THREE.Vector3() }, uK: { value: new THREE.Vector3() } } });
  mC = raw({ vertexShader: FSV, fragmentShader: COMP, depthTest: false, depthWrite: false, uniforms: { t0: { value: gb.textures[0] }, t1: { value: gb.textures[1] }, t2: { value: gb.textures[2] }, tA: { value: acc.texture }, tH: { value: arc.texture }, uLp: { value: Array.from({ length: 8 }, () => new THREE.Vector4()) }, uLr: { value: new Array(8).fill(1) }, uLn: { value: 0 }, uGround: { value: 0 }, uSeed: { value: 0 }, uW2: { value: new THREE.Vector4(1, 1, 1, 1) }, uDim: { value: 1 } } });
  mDown = raw({ vertexShader: FSV, fragmentShader: DOWN, depthTest: false, depthWrite: false, uniforms: { c0: { value: comp.textures[0] }, c1: { value: comp.textures[1] }, c2: { value: comp.textures[2] }, c3: { value: comp.textures[3] }, c4: { value: comp.textures[4] }, uSS: { value: SS } } });
  scene = new THREE.Scene(); fsScene = new THREE.Scene(); fsCam = new THREE.Camera(); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); tri = new THREE.Mesh(g, mA); tri.frustumCulled = false; fsScene.add(tri);
}
const full = (m, t, clear) => { tri.material = m; ren.setRenderTarget(t); if (clear) { ren.setClearColor(0, 0); ren.clear(); } ren.render(fsScene, fsCam); };
function mesh(t) {
  const k = t.build(), d = k.done(), g = new THREE.InstancedBufferGeometry(), ib = new THREE.InterleavedBuffer(d.data, STRIDE), A = (n, s, o) => g.setAttribute(n, new THREE.InterleavedBufferAttribute(ib, s, o)); A('position', 3, 0); A('normal', 3, 3); A('aC', 4, 6); A('aA', 4, 10); A('aB', 4, 14);
  const o = []; for (let y = t.ground ? 0 : -1; y <= (t.ground ? 0 : 1); y++) for (let x = -1; x <= 1; x++) o.push(x, y, 0); g.setAttribute('off', new THREE.InstancedBufferAttribute(new Float32Array(o), 3)); g.instanceCount = o.length / 3; const m = new THREE.Mesh(g, mG); m.frustumCulled = false; return { m, g, d };
}
window.bake = async (i) => {
  if (!ren) await init(); const t0 = performance.now(), t = TILES[i], { m, g, d } = mesh(t); scene.clear(); scene.add(m);
  ren.setRenderTarget(gb); ren.setClearColor(0, 1); ren.clear(); mG.uniforms.uSeed.value = i; m.material = mG; ren.render(scene, cam);
  ren.setRenderTarget(acc); ren.setClearColor(0, 0); ren.clear(); const c = new THREE.OrthographicCamera(-3.1, 3.1, 3.1, -3.1, 0, 16), at = new THREE.Vector3(S / 2, S / 2, -.6), D = new THREE.Vector3();
  const shadow = () => { c.position.copy(at).addScaledVector(D, 8); c.up.set(0, 1, 0); if (Math.abs(D.y) > .95) c.up.set(0, 0, 1); c.lookAt(at); c.updateMatrixWorld(); const L = new THREE.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); m.material = mD; mD.uniforms.uVP.value.copy(L); ren.setRenderTarget(sh); ren.setClearColor(0, 1); ren.clear(); ren.render(scene, cam); return L; };
  for (let s = 0; s < DIRS; s++) { const z = .035 + .965 * (s + .5) / DIRS, ph = s * 2.399963 + .7, rr = Math.sqrt(1 - z * z); D.set(rr * Math.cos(ph), rr * Math.sin(ph), z); mA.uniforms.uL.value.copy(shadow()); mA.uniforms.uD.value.copy(D); const e = Math.min(1, Math.max(0, (D.y + .35) / .85)); mA.uniforms.uW.value = (.34 + .66 * e * e * (3 - 2 * e)) / DIRS; full(mA, acc); if (s % 40 === 39) ren.getContext().finish(); }
  ren.setRenderTarget(arc); ren.setClearColor(0, 0); ren.clear(); const NE = 24; for (let a = 0; a < 2; a++) for (let e = 0; e < NE; e++) { const th = (e + .5) / NE * Math.PI / 2, ph = (a * 2 - 1) * 40 / 180 * Math.PI; D.set(Math.cos(th) * Math.sin(ph), Math.cos(th) * Math.cos(ph), Math.sin(th)); mH.uniforms.uL.value.copy(shadow()); mH.uniforms.uD.value.copy(D); mH.uniforms.uK.value.set(1 - a, a, .5).multiplyScalar(1 / NE); full(mH, arc); } ren.getContext().finish();
  const U = mC.uniforms; U.uLn.value = Math.min(8, d.lights.length); d.lights.slice(0, 8).forEach((l, j) => { U.uLp.value[j].set(l[0], l[1], l[2], l[3]); U.uLr.value[j] = l[4]; }); U.uGround.value = t.ground ? 1 : 0; U.uSeed.value = i * 13; const w = t.wear || [1, 1, 1]; U.uDim.value = t.dim ?? (t.open ? .42 : .70); U.uW2.value.set(w[0], w[1] * .75, w[2] * .7, t.sat ?? .80);
  full(mC, comp, true); full(mDown, out, true); const r = {}, buf = new Uint8Array(N * N * 4); ['a', 'p', 'n', 'm', 'h'].forEach((n, j) => { ren.readRenderTargetPixels(out, 0, 0, N, N, buf, undefined, j); let s = ''; for (let k = 0; k < buf.length; k += 32768) s += String.fromCharCode.apply(null, buf.subarray(k, k + 32768)); r[n] = btoa(s); });
  g.dispose(); return { r, name: t.name, tris: d.count / 3 | 0, ms: Math.round(performance.now() - t0) };
};
window.list = () => TILES.map(({ build, ...t }, i) => ({ i, ...t })); window.labels = () => drawLabels().toDataURL('image/png').split(',')[1];
