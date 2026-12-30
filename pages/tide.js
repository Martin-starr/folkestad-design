/* tide.js: one photograph taken at low water, and the sea put back in, live. WebGL2, no library.
   The pier is here a second time as plain shapes, measured exactly as in the photograph. They say where the water meets every pile,
   and the sea mirrors them, wearing the photograph's own steel.
   Tide(canvas,{pics:[old,steel,coat],cam:{cz,f,yh},pier:[x0,y0,x1,y1],focus}) -> {S,draw,ready,more}   S.h water level in metres, S.a blast front, S.b paint front (metres away), S.t seconds */
(function(){
const HEAD=`#version 300 es
precision highp float;precision highp sampler2D;uniform sampler2D A,B,C;uniform float fa,fb;
float hs(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float ns(vec2 p){vec2 i=floor(p),q=fract(p);q=q*q*(3.-2.*q);return mix(mix(hs(i),hs(i+vec2(1,0)),q.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),q.x),q.y);}
vec2 front(vec2 u,float Y){float w=(ns(u*vec2(90.,50.))-.5)*5.+(ns(u*vec2(330.,190.))-.5)*2.;return vec2(smoothstep(-.5,.5,fa-(Y+w)),smoothstep(-.3,.3,fb-(Y+w*.4)));}
vec3 pic(vec2 u,float Y,float l){vec2 s=front(u,Y);vec3 a=textureLod(A,u,l).rgb;if(s.x<=0.)return a;a=mix(a,textureLod(B,u,l).rgb,s.x);return s.y<=0.?a:mix(a,textureLod(C,u,l).rgb,s.y);}
`;
const VS=`#version 300 es
in vec2 p;out vec2 v;void main(){v=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}`;
/* the shapes, seen by the same camera, or by its mirror image under the water */
const GV=`#version 300 es
in vec3 q,n;in float k;uniform float h,Cz,yh,fx,fy,mir;uniform vec4 box;out vec3 w,m;flat out float id;
void main(){w=q;m=n;id=k;float z=mir>.5?2.*h-q.z:q.z,Y=q.y;vec2 a=(vec2(.5*Y+q.x*fx,yh*Y+(Cz-z)*fy)-box.xy*Y)/box.zw;gl_Position=vec4(2.*a.x-Y,Y-2.*a.y,(Y*1001.-2000.)/999.,Y);}`;
const GF=`#version 300 es
precision highp float;in vec3 w,m;flat in float id;out vec4 o;void main(){float v=clamp(w.y/200.,0.,.9999)*255.;o=vec4(floor(v)/255.,fract(v),id*.4,1.);}`;
const KF=`#version 300 es
precision highp float;out vec4 o;void main(){o=vec4(1.);}`;
const MF=HEAD+`in vec3 w,m;flat in float id;out vec4 o;uniform sampler2D G;uniform float h,Cz,yh,fx,fy,lod;
void main(){if(w.z<h-.02)discard;vec2 u=vec2(.5+w.x/w.y*fx,yh+(Cz-w.z)/w.y*fy),s=front(u,w.y);vec3 N=normalize(m);
 /* what the camera cannot see, painted from what is known about it */
 vec3 old=id<1.5?mix(vec3(.30,.17,.12),vec3(.47,.54,.55),smoothstep(4.4,6.,w.z)):vec3(.47,.54,.55),c=mix(mix(old,vec3(.60,.62,.63),s.x),id<1.5?vec3(.84,.60,.09):vec3(.50,.55,.56),s.y);
 c*=id>1.5?(N.z<-.4?.40:N.z>.4?.8:.52):.74*mix(1.,.6,smoothstep(5.4,6.8,w.z));
 if(u.y>.001&&u.x>0.&&u.x<1.){vec4 g=texture(G,vec2(u.x,1.-u.y));float Y=(g.r*255.+g.g)/255.*200.;c=mix(c,pic(u,w.y,lod),step(.5,g.a)*smoothstep(.45,.15,abs(Y-w.y)-.008*w.y));}
 o=vec4(c,1.);}`;
const FS=HEAD+`in vec2 v;out vec4 o;uniform sampler2D G,K,M,N;uniform vec2 R,I,F,AA;uniform float h,T,Cz,yh,fx,fy,zm,px,sp;uniform vec3 deep;uniform vec4 box,P;
/* the beach, by the same sum that shaped it, with a hollow round every pile */
float sand(vec2 w){float z=-.012*(w.y-10.)+.42;
 z+=.16*sin(w.x*.042+1.1+1.3*sin(w.y*.0578+1.1))*cos(w.y*.068+1.87+1.1*sin(w.x*.0273));
 z+=.11*sin(w.x*.094+2.7+1.3*sin(w.y*.0323+2.7))*cos(w.y*.038+4.59+1.1*sin(w.x*.0611));
 z+=.07*sin(w.x*.166+.4+1.3*sin(w.y*.1207+.4))*cos(w.y*.142+.68+1.1*sin(w.x*.1079));
 z+=.045*sin(w.x*.34+4.+1.3*sin(w.y*.204+4.))*cos(w.y*.24+6.8+1.1*sin(w.x*.221));
 z+=.03*sin(w.x*.62+2.2+1.3*sin(w.y*.459+2.2))*cos(w.y*.54+3.74+1.1*sin(w.x*.403));
 vec2 d=w-P.xy;float t=dot(d,P.zw),q=dot(d,vec2(-P.w,P.z));t-=sp*clamp(floor(t/sp+.5),-2.,17.);q=abs(q)-2.436;float r=t*t+q*q;return z-.15*exp(-r/.55)+.05*exp(-r/5.);}
vec3 part(vec2 u){vec4 g=texture(G,vec2(u.x,1.-u.y));return vec3((g.r*255.+g.g)/255.*200.,g.b*2.5,step(.5,g.a));}
/* how far off is the pier's side, b metres from its middle, straight ahead in this column of the picture */
float side(float c,float b){vec2 p=P.xy+vec2(-P.w,P.z)*b;float t=(c*p.y-p.x)/(P.z-c*P.w);return t<-30.?2000.:p.y+P.w*min(t,165.);}
void main(){
 float ra=R.x/R.y,ri=I.x/I.y;vec2 k=ra>ri?vec2(1.,ri/ra):vec2(ra/ri,1.);vec2 u=F+(v-AA)*k/zm;u.x+=px;                /* cover, around the point F */
 float lod=log2(max(1.,I.x*k.x/zm/R.x)),e=(u.y-yh)/fy,c=(u.x-.5)/fx,pe=k.y/zm/R.y/fy;vec3 g=part(u);float cov=texture(K,vec2(u.x,1.-u.y)).r;
 if(cov>.02&&g.z<.5){vec2 s=k/zm/R*1.1;for(int i=0;i<4;i++){vec3 q=part(u+s*vec2(i<2?-1.:1.,(i&1)==0?-1.:1.));if(q.z>.5)g=q;}}
 float Ys=950.,zs=9.;if(e>.004){Ys=(Cz+.2)/e;for(int i=0;i<4;i++){zs=sand(vec2(c*Ys,Ys));Ys=(Cz-zs)/e;}}
 cov*=smoothstep(-.12,.12,Ys-g.x);                                                                          /* the foot of a pile is down in the sand */
 float Y=cov>.5?g.x:Ys;vec3 col=pic(u,Y,lod);
 if(e>1e-4){
  vec2 Q=vec2(c*Ys,Ys);float lap=.016*(ns(Q*vec2(1.1,.8)+vec2(T*.12,-T*.17))-.5)+.045*(ns(Q*vec2(.16,.42)+vec2(3.,-T*.16))-.5)*smoothstep(14.,40.,Ys),hs_=h+lap,hp=h+lap*.5,zp=Cz-e*g.x;
  float us=smoothstep(-.006,.034+.0008*Ys,hs_-zs),qp=g.x*pe*1.1+.004,up=g.z*smoothstep(-qp,qp,hp-zp),under=mix(us,up,cov);
  col*=mix(mix(.82,1.,smoothstep(-.01,.16,zs-hs_)),mix(.80,1.,smoothstep(.02,.40,zp-hp)),cov);                                          /* what the water has just left is still wet */
  if(under>0.){
   float hh=cov>.5?hp:hs_,Yw=(Cz-hh)/e,fy_=Yw*pe/e;vec2 W=vec2(c*Yw,Yw);float dep=max(0.,hh-zs);
   float sn=side(c,2.44),sf=side(c,-2.44),s=Yw<sn-.12?sn:Yw<sf?sf:2000.,far=s>1900.?1.:clamp(1.-Yw/s,0.,1.),y0=yh+(Cz-h)/s*fy;                    /* where the pier stands in this column */
   float calm=.55+.60*smoothstep(.36,.66,ns(W*vec2(.021,.045)+vec2(T*.01,3.)));                                                       /* cat's paws: the wind touches it here and there */
   float ld=log2(max(1.,fy_*.16/.074)),lost=smoothstep(0.,5.,ld),rj=hs(gl_FragCoord.xy*.717+3.);vec3 ref=vec3(0.);vec2 slm=vec2(0.);
   vec3 far1=textureLod(A,vec2(.055,clamp(yh-e*fy,.015,yh-.004)),5.).rgb;
   /* seven looks within one pixel's worth of sea, because each ripple shows its own piece of the pier */
   for(int i=0;i<10;i++){float j=(float(i)+rj)/10.-.5;vec2 w=W+vec2(0.,j*fy_*1.15);
    vec2 s1=textureLod(N,(w+vec2(.32,-.55)*T*.55)/19.,ld).rg-.5,s2=textureLod(N,(w.yx*vec2(1.,-1.)+vec2(-.41,.30)*T*.42)/6.3,ld+1.6).rg-.5,s3=textureLod(N,(w+vec2(.7,.2)*T*.25)/61.,max(0.,ld-1.7)).rg-.5;
    vec2 sl=(s1*vec2(.034,.060)+s2*vec2(.040,.064)+s3*vec2(.010,.014))*calm;sl.y+=j*(.030+lost*.052)*calm;sl*=smoothstep(0.,.45,dep)*.85+.15;slm+=sl;
    float er=max(.004+e*.2,e+sl.y*2.);vec2 q=vec2(u.x-1.1*sl.x*(e+.02)*far*fx,max(u.y+(er-e)*far*fy,y0+.0012));
    vec4 m=textureLod(M,vec2((q.x-box.x)/box.z,1.-(q.y-box.y)/box.w),1.15+1.3*far*lost);if(s>1900.)m=vec4(0.);
    vec3 sk=textureLod(A,vec2(.055+.03*sl.x,clamp(yh-er*fy,.015,yh-.004)),5.).rgb;ref+=sk*(1.-m.a)+m.rgb*.95;}
   ref/=10.;slm/=10.;
   float cs=clamp((e+slm.y*1.6)/sqrt(1.+e*e),0.,1.),fr=.02+.98*pow(1.-cs,5.);fr=mix(fr,.93,smoothstep(60.,260.,Yw)*.75);
   vec2 ur=u+slm*vec2(.16,.10)*min(dep,1.2)/(1.+Yw*.04);vec3 gr=part(ur);float Yb=gr.z>.5?gr.x:Ys;vec3 bed=pic(ur,Yb,lod);float path=max(0.,min(Yb,Ys)-Yw)*sqrt(1.+e*e)+.0;
   vec3 tr=exp(-path*vec3(.62,.40,.42)),body=deep*(.86+.5*dot(far1,vec3(.33)))+vec3(.03,.04,.035)*(slm.y+slm.x)*16.,wa=mix(bed*tr*.94+body*(1.-tr),ref,fr);
   float edge=cov<.5?smoothstep(.075,.0,dep)*smoothstep(.35,.62,ns(vec2(W.x*2.6+T*.2,W.y*2.2-T*.35)))*.10:smoothstep(.05,.0,hh-zp)*.10;wa=mix(wa,vec3(.80,.83,.83),edge);
   float mist=1.-exp(-max(0.,Yw-40.)/420.);wa=mix(wa,textureLod(A,vec2(.05,yh-.02),5.).rgb,mist*.72);
   col=mix(col,wa,under);
  }
 }
 col+=(hs(gl_FragCoord.xy*.731+fract(T)*7.)-.5)*.012;o=vec4(col,1.);}`;
/* the pier: rods and bars, 1 unit = 1 metre. x right, y away from us, z up */
function pier([x0,y0,x1,y1]){
 const L=Math.hypot(x1-x0,y1-y0),ax=[(x1-x0)/L,(y1-y0)/L],DZ=7.3,BW=2.1,SP=8.5,n=Math.floor(L/SP),V=[];let id=1;
 const at=(u,v,z)=>[x0+ax[0]*u-ax[1]*v,y0+ax[1]*u+ax[0]*v,z],sub=(a,b)=>a.map((x,i)=>x-b[i]),un=a=>{const l=Math.hypot(...a);return a.map(x=>x/l)},cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],add=(p,...m)=>{const o=[...p];for(let i=0;i<m.length;i+=2)for(let j=0;j<3;j++)o[j]+=m[i][j]*m[i+1];return o};
 const tri=(a,b,c,na,nb,nc)=>V.push(...a,...na,id,...b,...nb,id,...c,...nc,id),frame=d=>{const x=un(cr(Math.abs(d[2])>.95?[-ax[1],ax[0],0]:[0,0,1],d));return[x,cr(d,x)]};
 const rod=(a,b,r,s=8)=>{const d=un(sub(b,a)),[X,Y]=frame(d),neg=d.map(q=>-q);for(let i=0;i<s;i++){const[p,q]=[i,i+1].map(j=>[Math.cos(j/s*6.283185),Math.sin(j/s*6.283185)]),n0=add([0,0,0],X,p[0],Y,p[1]),n1=add([0,0,0],X,q[0],Y,q[1]),A0=add(a,n0,r),A1=add(a,n1,r),B0=add(b,n0,r),B1=add(b,n1,r);tri(A0,A1,B1,n0,n1,n1);tri(A0,B1,B0,n0,n1,n0);if(r>.2){tri(b,B0,B1,d,d,d);tri(a,A1,A0,neg,neg,neg)}}};
 const bar=(a,b,w,h)=>{const d=un(sub(b,a)),[X,Y]=frame(d),c=[[-1,-1],[1,-1],[1,1],[-1,1]],P=[a,b].map(e=>c.map(([x,y])=>add(e,X,x*w/2,Y,y*h/2)));for(let i=0;i<4;i++){const j=(i+1)%4,N=[Y.map(q=>-q),X,Y,X.map(q=>-q)][i];tri(P[0][i],P[0][j],P[1][j],N,N,N);tri(P[0][i],P[1][j],P[1][i],N,N,N)}const m=d.map(q=>-q);for(const[e,N]of[[0,m],[1,d]]){tri(P[e][0],P[e][1],P[e][2],N,N,N);tri(P[e][0],P[e][2],P[e][3],N,N,N)}};
 const e=(v,z)=>v*(1+.16*(1-(z+1.2)/(DZ+.6))),br=(u,v,z,u2,v2,z2,r)=>rod(at(u,e(v,z),z),at(u2,e(v2,z2),z2),r);
 for(let i=-2;i<=n;i++){const u=i*SP,near=i<9;for(const v of[-BW,BW]){rod(at(u,v*1.16,-1.2),at(u,v,DZ-.62),.235,near?28:12);if(near){rod(at(u,v,DZ-.7),at(u,v,DZ-.6),.33,24);for(const z of[1.15,3.35,5.55])rod(at(u,e(v,z),z-.09),at(u,e(v,z),z+.09),.265,24)}if(i<n&&i%2===0){br(u,v,1.3,u+SP,v,5.5,.065);br(u+SP,v,1.3,u,v,5.5,.065)}}
  br(u,-BW,1.15,u,BW,3.35,.075);br(u,BW,1.15,u,-BW,3.35,.075);br(u,-BW,3.35,u,BW,5.55,.075);br(u,BW,3.35,u,-BW,5.55,.075);br(u,-BW,3.35,u,BW,3.35,.085);br(u,-BW,1.15,u,BW,1.15,.085);id=2;bar(at(u,-BW-.5,DZ-.42),at(u,BW+.5,DZ-.42),.3,.4);id=1}
 id=2;const a=-2*SP-3,b=n*SP;for(const v of[-BW,BW]){const g=Math.sign(v)*.32;for(const[z,w,h]of[[.10,.03,.74],[.48,.3,.035],[-.26,.3,.035]])bar(at(a,v,DZ+z),at(b,v,DZ+z),w,h);for(let k=0;k<Math.floor((b-a)/1.42);k++){const u=a+k*1.42;if(u<95)bar(at(u,v+Math.sign(v)*.075,DZ-.24),at(u,v+Math.sign(v)*.075,DZ+.46),.022,.13)}
  for(const z of[.42,.78,1.14])rod(at(a,v+g,DZ+.5+z),at(b,v+g,DZ+.5+z),z<1.1?.022:.03);for(let k=0;k<Math.floor((b-a)/1.9);k++){const u=a+k*1.9;rod(at(u,v+g,DZ+.5),at(u,v+g,DZ+1.64),.024,6)}}
 bar(at(a,0,DZ+.52),at(b,0,DZ+.52),2*BW+.66,.09);for(let k=1;k<6;k++){const u=k*SP*2.5-4;rod(at(u,-BW-.32,DZ+.5),at(u,-BW-.32,DZ+4.6),.045);rod(at(u,-BW-.32,DZ+4.6),at(u,-BW+.5,DZ+4.75),.035);bar(at(u,-BW+.35,DZ+4.72),at(u,-BW+.95,DZ+4.76),.16,.09)}
 {const e=n*SP;id=2;bar(at(e-1,0,DZ+.3),at(e+7.5,0,DZ+.3),9,.6);id=1;for(const a of[.5,3.4,6.6])for(const v of[-3.9,0,3.9])rod(at(e+a,v,-1.2),at(e+a,v,DZ),.26,10);id=2;bar(at(e+1.2,-1.6,DZ+1.85),at(e+4.6,-1.6,DZ+1.85),2.8,2.5);bar(at(e+.9,-1.6,DZ+3.22),at(e+4.9,-1.6,DZ+3.22),3.4,.24);for(const[a,b,r]of[[.6,6.4,.42],[6.4,6.6,.95],[6.6,7.7,.5],[7.7,8.05,.66]])rod(at(e+5.6,2.2,DZ+a),at(e+5.6,2.2,DZ+b),r,12)}
 return{v:new Float32Array(V),p:[x0,y0,...ax],sp:SP}}
window.Tide=function(cv,opt){
 const gl=cv.getContext('webgl2',{preserveDrawingBuffer:true,antialias:false,alpha:false,powerPreference:'high-performance'});if(!gl)return null;
 const sh=(t,s)=>{const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(x));return x},IX={A:0,B:1,C:2,N:3,G:4,K:5,M:6};
 const prog=(v,f)=>{const P=gl.createProgram();gl.attachShader(P,sh(gl.VERTEX_SHADER,v));gl.attachShader(P,sh(gl.FRAGMENT_SHADER,f));['p','q','n','k'].forEach((a,i)=>gl.bindAttribLocation(P,i?i-1:0,a));gl.linkProgram(P);if(!gl.getProgramParameter(P,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(P));const U={};P.u=(k,...x)=>{if(!(k in U))U[k]=gl.getUniformLocation(P,k);if(U[k])gl['uniform'+x.length+'f'](U[k],...x)};gl.useProgram(P);for(const k in IX){const l=gl.getUniformLocation(P,k);if(l)gl.uniform1i(l,IX[k])}return P};
 const Pf=prog(VS,FS),Pg=prog(GV,GF),Pk=prog(GV,KF),Pm=prog(GV,MF),geo=pier(opt.pier),S={h:4.4,t:0,a:-9,b:-9,zm:1,px:0,F:opt.focus||[.5,.5]},c=opt.cam;
 const vao=(d,at,st)=>{const a=gl.createVertexArray();gl.bindVertexArray(a);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,d,gl.STATIC_DRAW);at.forEach(([n,o],i)=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,st*4,o*4)});return a},quad=vao(new Float32Array([-1,-1,3,-1,-1,3]),[[2,0]],2),body=vao(geo.v,[[3,0],[3,3],[1,6]],7),nv=geo.v.length/7;
 const par=(min,mag,w)=>{gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,min);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,mag);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,w);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,w)};
 const tex=(i,im,rep)=>{const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t);if(im.length)gl.texImage2D(gl.TEXTURE_2D,0,gl.RG8,256,256,0,gl.RG,gl.UNSIGNED_BYTE,im);else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,im);gl.generateMipmap(gl.TEXTURE_2D);par(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR,rep?gl.REPEAT:gl.CLAMP_TO_EDGE)};
 /* a drawing surface: smooth edges come from four samples per point, then folded into one picture */
 const surf=(i,w,h,fmt,ms,mip)=>{const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,mip?Math.floor(Math.log2(Math.max(w,h)))+1:1,fmt,w,h);par(mip?gl.LINEAR_MIPMAP_LINEAR:ms?gl.LINEAR:gl.NEAREST,ms?gl.LINEAR:gl.NEAREST,gl.CLAMP_TO_EDGE);
  const n=ms?Math.min(4,gl.getParameter(gl.MAX_SAMPLES)):0,rb=f=>{const r=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,r);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,n,f,w,h);return r},f=gl.createFramebuffer(),z=rb(gl.DEPTH_COMPONENT24);let r=null,g=null;gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,z);
  if(ms){r=rb(fmt);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.RENDERBUFFER,r);g=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,g)}gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);
  return{on(){gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST)},off(){gl.disable(gl.DEPTH_TEST);if(ms){gl.bindFramebuffer(gl.READ_FRAMEBUFFER,f);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,g);gl.blitFramebuffer(0,0,w,h,0,0,w,h,gl.COLOR_BUFFER_BIT,gl.NEAREST)}if(mip){gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t);gl.generateMipmap(gl.TEXTURE_2D)}gl.bindFramebuffer(gl.FRAMEBUFFER,null)},free(){gl.deleteTexture(t);[f,g].forEach(x=>x&&gl.deleteFramebuffer(x));[r,z].forEach(x=>x&&gl.deleteRenderbuffer(x))}}};
 /* the wind on the water: ninety waves that fit a square exactly, so the square can be laid edge to edge */
 const wind=()=>{const n=256,W=[];let s=9;const r=()=>(s=s*16807%2147483647)/2147483647;for(let i=0;i<90;i++){const k=1+Math.floor(r()**1.5*22),a=(r()-.5)*2.5+1.2;let x=Math.round(Math.cos(a)*k),y=Math.round(Math.sin(a)*k);if(!x&&!y)y=1;W.push([x,y,r()*6.283,1/(1+Math.hypot(x,y)*.34)])}
  const c=new Float32Array(n),sn=new Float32Array(n);for(let i=0;i<n;i++){c[i]=Math.cos(i/n*6.28318);sn[i]=Math.sin(i/n*6.28318)}const gx=new Float32Array(n*n),gy=new Float32Array(n*n);for(const[x,y,p,a]of W){const cp=Math.cos(p),sp=Math.sin(p),kk=Math.hypot(x,y);for(let j=0;j<n;j++)for(let i=0;i<n;i++){const q=((x*i+y*j)%n+n)%n,v=(sn[q]*cp+c[q]*sp)*a;gx[j*n+i]+=v*x/kk;gy[j*n+i]+=v*y/kk}}
  let m=0;for(let i=0;i<n*n;i++)m=Math.max(m,Math.abs(gx[i]),Math.abs(gy[i]));const o=new Uint8Array(n*n*2);for(let i=0;i<n*n;i++){o[i*2]=127.5+gx[i]/m*127;o[i*2+1]=127.5+gy[i]/m*127}return o};
 let I=[1,1],ready=0,W=0,H=0,sf=null,box=null,mw=0,last='';const load=q=>new Promise((y,n)=>{const m=new Image;m.crossOrigin='anonymous';m.onload=()=>(m.decode?m.decode().catch(()=>{}):Promise.resolve()).then(()=>y(m));m.onerror=n;m.src=q});
 const cam=(P,b,mir)=>{gl.useProgram(P);P.u('Cz',c.cz);P.u('yh',c.yh);P.u('fx',c.f);P.u('fy',c.f*I[0]/I[1]);P.u('box',...b);P.u('mir',mir);P.u('h',S.h);P.u('fa',S.a);P.u('fb',S.b)},solid=()=>{gl.bindVertexArray(body);gl.drawArrays(gl.TRIANGLES,0,nv)};
 const go=load(opt.pics[0]).then(a=>{I=[a.naturalWidth,a.naturalHeight];tex(0,a);tex(1,a);tex(2,a);tex(3,wind(),1);ready=1;size();cv.dataset.src=I.join('x');return S});
 const more=()=>go.then(()=>Promise.all(opt.pics.slice(1).map(load))).then(m=>{m.forEach((x,i)=>tex(1+i,x));last='';if(S.t)draw()});
 function size(){const r=cv.getBoundingClientRect(),q=Math.min(devicePixelRatio||1,S.cap||9,Math.sqrt((opt.max||5.2e6)/Math.max(1,r.width*r.height)));W=Math.round(r.width*q);H=Math.round(r.height*q);if(!W||!H||!ready)return;if(cv.width===W&&cv.height===H&&sf)return;cv.width=W;cv.height=H;
  const ra=W/H,ri=I[0]/I[1],gw=Math.min(I[0],Math.round(W/(ra>ri?1:ra/ri))),gh=Math.round(gw*I[1]/I[0]);if(sf)sf.forEach(x=>x.free());box=[-.04,c.yh-.02,1.08,1.34-c.yh];mw=Math.min(1500,Math.round(gw*.8));sf=[surf(4,gw,gh,gl.RGBA8),surf(5,gw,gh,gl.R8,1),surf(6,mw,Math.round(mw/1.08*box[3]*I[1]/I[0]),gl.RGBA8,1,1)];
  [Pg,Pk].forEach((P,i)=>{sf[i].on();cam(P,[0,0,1,1],0);solid();sf[i].off()});last=''}
 new ResizeObserver(()=>{size();if(ready)draw()}).observe(cv);
 function draw(){if(!ready||!sf)return;const n=[S.h,S.a,S.b].map(x=>x.toFixed(3)).join();if(n!==last){last=n;sf[2].on();cam(Pm,box,1);Pm.u('lod',Math.max(0,Math.log2(I[0]*1.08/mw)-.4));solid();sf[2].off()}
  gl.viewport(0,0,W,H);cam(Pf,box,0);Pf.u('R',W,H);Pf.u('I',...I);Pf.u('F',...S.F);Pf.u('AA',...(S.A||S.F));Pf.u('T',S.t);Pf.u('zm',S.zm);Pf.u('px',S.px);Pf.u('sp',geo.sp);Pf.u('P',...geo.p);Pf.u('deep',...(opt.deep||[.262,.305,.305]));gl.bindVertexArray(quad);gl.drawArrays(gl.TRIANGLES,0,3)}
 return{S,draw,ready:go,more,size,gl}}
})();
