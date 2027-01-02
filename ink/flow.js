/* Ink that is let go in water. A small, real fluid on the graphics card: the letters carry ink, some places let go early and some late,
   the ink is heavy and sinks in lobes, and the water it drags along bends the letters that are still there. Nothing here is a loop: it is never the same twice.
   FLOW() gives null where a phone cannot do it; then the older, simpler melt is used (ink.js). */
window.FLOW=()=>{'use strict';
const cv=document.createElement('canvas');cv.className='flow';cv.setAttribute('aria-hidden','true');
const gl=cv.getContext('webgl2',{alpha:true,premultipliedAlpha:true,antialias:false,depth:false,stencil:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});if(!gl)return null;
gl.getExtension('EXT_color_buffer_float')||gl.getExtension('EXT_color_buffer_half_float');gl.disable(gl.DITHER);
const tex=(w,h,i,f,t,lin,data=null)=>{const o=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,o);for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,lin?gl.LINEAR:gl.NEAREST],[gl.TEXTURE_MAG_FILTER,lin?gl.LINEAR:gl.NEAREST],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);gl.texImage2D(gl.TEXTURE_2D,0,i,w,h,0,f,t,data);return o};
const board=(w,h,n)=>{const[i,f]=[[gl.R16F,gl.RED],[gl.RG16F,gl.RG],,[gl.RGBA16F,gl.RGBA]][n-1],o=tex(w,h,i,f,gl.HALF_FLOAT,true),b=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,b);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,o,0);if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('no half float');gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);return{t:o,b,w,h}};
const pair=(w,h,n)=>{const p=[board(w,h,n),board(w,h,n)];return{get r(){return p[0]},get w(){return p[1]},swap(){p.reverse()},free(){for(const q of p){gl.deleteTexture(q.t);gl.deleteFramebuffer(q.b)}}}};
const HEAD=`#version 300 es
precision highp float;precision highp sampler2D;in vec2 v;out vec4 o;
float h1(vec2 p){vec3 a=fract(vec3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
`,VERT=`#version 300 es
out vec2 v;void main(){v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(v*2.-1.,0,1);}`;
/* when a place lets go, 0 early to 1 late. Measured where the ink came from, so it stays on its letter */
const WHEN=`uniform vec2 seed;uniform vec3 sheet;   /* sheet: 1 if it is no letters but a whole dark room, how far down that goes, how high the drawing is */
float when(vec2 r){vec2 p=r+seed;if(sheet.x>.5){float a=n2(p*.0052)*.52+n2(p*.015+7.)*.30+n2(p*.045+3.)*.18;return clamp((r.y-sheet.z+sheet.y)/sheet.y,0.,1.)*.66+clamp((a-.26)/.48,0.,1.)*.34;}float a=n2(p*.0078)*.50+n2(p*.021+7.)*.31+n2(p*.055+3.)*.13+n2(p*.16)*.06;return clamp((a-.24)/.52,0.,1.);}
`;
const P={};const make=(k,src)=>{const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(k+' '+gl.getShaderInfoLog(o));return o},p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,VERT));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,HEAD+src));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(k+' '+gl.getProgramInfoLog(p));const u={};for(let i=0,n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i<n;i++){const a=gl.getActiveUniform(p,i),b=a.name.replace('[0]','');u[b]=[gl.getUniformLocation(p,a.name),a.type]}P[k]={p,u}};
const SRC={
/* the water: carried along, pulled down by the ink that is in it, and never quite still */
move:`uniform sampler2D V,D;uniform vec2 box;uniform float dt,t,drag,heavy,stir,rush;uniform vec4 sp[6],sv[6];
void main(){vec2 p=v*box,w=texture(V,v-texture(V,v).xy*dt/box).xy*drag;float d=min(texture(D,v).r,1.6);
float un=pow(n2(p*.0105+vec2(t*.05,t*.11)),2.);w.y-=(heavy*d*(.18+1.75*un)+rush*(.15+min(d,1.2))*(.05+2.1*un))*dt;
vec2 q=p*.0062;float e=.35;float a=n2(q+vec2(0,e)+t*.21),b=n2(q-vec2(0,e)+t*.21),c=n2(q+vec2(e,0)+t*.21),f=n2(q-vec2(e,0)+t*.21);w+=vec2(a-b,f-c)*stir*dt*(.25+min(d,1.));
for(int i=0;i<6;i++){vec2 r=(p-sp[i].xy)/sp[i].z;w+=sv[i].xy*exp(-dot(r,r));}
/* a glass with two sides and no bottom */w.x*=smoothstep(0.,.07,v.x)*smoothstep(0.,.07,1.-v.x);o=vec4(clamp(w,-900.,900.),0,1);}`,
curl:`uniform sampler2D V;uniform vec2 px;void main(){o=vec4(.5*(texture(V,v+vec2(px.x,0)).y-texture(V,v-vec2(px.x,0)).y-texture(V,v+vec2(0,px.y)).x+texture(V,v-vec2(0,px.y)).x),0,0,1);}`,
spin:`uniform sampler2D V,C;uniform vec2 px;uniform float dt,spin;void main(){float l=abs(texture(C,v-vec2(px.x,0)).r),r=abs(texture(C,v+vec2(px.x,0)).r),b=abs(texture(C,v-vec2(0,px.y)).r),t=abs(texture(C,v+vec2(0,px.y)).r),c=texture(C,v).r;vec2 f=.5*vec2(t-b,l-r);f/=length(f)+1e-3;o=vec4(texture(V,v).xy+f*spin*c*dt,0,1);}`,
div:`uniform sampler2D V;uniform vec2 px;void main(){o=vec4(.5*(texture(V,v+vec2(px.x,0)).x-texture(V,v-vec2(px.x,0)).x+texture(V,v+vec2(0,px.y)).y-texture(V,v-vec2(0,px.y)).y),0,0,1);}`,
pres:`uniform sampler2D A,B;uniform vec2 px;void main(){o=vec4(.25*(texture(A,v+vec2(px.x,0)).r+texture(A,v-vec2(px.x,0)).r+texture(A,v+vec2(0,px.y)).r+texture(A,v-vec2(0,px.y)).r-texture(B,v).r),0,0,1);}`,
grad:`uniform sampler2D V,A;uniform vec2 px;void main(){o=vec4(texture(V,v).xy-.5*vec2(texture(A,v+vec2(px.x,0)).r-texture(A,v-vec2(px.x,0)).r,texture(A,v+vec2(0,px.y)).r-texture(A,v-vec2(0,px.y)).r),0,1);}`,
/* where the ink in every place came from */
map:`uniform sampler2D V,M;uniform vec2 box;uniform float dt,back;void main(){vec2 u=texture(V,v).xy*dt;o=vec4((texture(M,v-u/box).xy-u)*back,0,1);}`,
/* the ink in the water. r: how much, g: how long ago it let go */
dye:WHEN+`uniform sampler2D V,D,M,T;uniform vec2 box;uniform float dt,m,keep,give;uniform vec2 ch;
void main(){vec2 u=texture(V,v).xy*dt/box,b=v-u;vec4 d=texture(D,b);/* one look back and forth, so the fine threads stay */vec2 f=b+texture(V,b).xy*dt/box;vec4 e=texture(D,v)-texture(D,f);vec2 s=1./vec2(textureSize(D,0));vec4 a1=texture(D,b+s),a2=texture(D,b-s),a3=texture(D,b+vec2(s.x,-s.y)),a4=texture(D,b+vec2(-s.x,s.y));d=clamp(d+.5*e,min(min(a1,a2),min(a3,a4)),max(max(a1,a2),max(a3,a4)));
d.rg*=keep;vec2 q=v+texture(M,v).xy/box;float k=dot(texture(T,q).rg,ch),w=when(q*box),x=(w-m)/.085,lump=smoothstep(mix(.28,.40,sheet.x),mix(.72,.66,sheet.x),n2(mat2(.80,.60,-.60,.80)*q*box*.019+seed*3.)*.62+n2(mat2(.6,-.8,.8,.6)*q*box*.047+seed)*.38);float s1=k*exp(-x*x)*give*dt*mix(.10+1.9*lump,2.6*lump*lump,sheet.x);d.r+=s1*(1.-.5*min(d.r,1.6));d.g=mix(d.g,1.,clamp(s1*1.4,0.,1.));o=d;}`,
/* what you see */
show:WHEN+`uniform sampler2D M,D,T,W,G;uniform vec2 box,ch,wo;uniform float gk;uniform vec3 ink,warm,cold;uniform float m,S,t,sign,dark,wk;uniform vec3 five[5];
vec4 cub(sampler2D s,vec2 p){vec2 z=vec2(textureSize(s,0)),c=p*z-.5,f=fract(c);c-=f;vec2 a=f*f,b=a*f,w0=(1.-f)*(1.-f)*(1.-f)/6.,w1=(4.-6.*a+3.*b)/6.,w3=b/6.,w2=1.-w0-w1-w3,g0=w0+w1,g1=w2+w3,h0=(c-.5+w1/g0)/z,h1=(c+1.5+w3/g1)/z;return(texture(s,h0)*g0.x+texture(s,vec2(h1.x,h0.y))*g1.x)*g0.y+(texture(s,vec2(h0.x,h1.y))*g0.x+texture(s,h1)*g1.x)*g1.y;}
void main(){vec2 p=v*box,e=1.6/box,q=v+cub(M,v).xy/box;float L=dot(texture(T,q).rg,ch),w=when(q*box),se=sheet.x>.5?.007:.030,R=smoothstep(m-se,m+se,w);R=m<=.001?1.:R;
float worn=1.-wk*texture(W,(vec2(q.x,1.-q.y)*box+wo)/320.).r;
float d=cub(D,v).r,dx=cub(D,v+vec2(e.x,0)).r-cub(D,v-vec2(e.x,0)).r,dy=cub(D,v+vec2(0,e.y)).r-cub(D,v-vec2(0,e.y)).r;vec2 g=vec2(dx,dy);float gl=length(g),a=1.-exp(-d*1.9);
/* a veil seen from the side is dark, seen from the front you look through it */
float rim=clamp(gl*3.9/(.13+d),0.,1.),veil=a*(.36+.64*smoothstep(.5,1.35,d))+rim*a*.74;
/* at the thin edge the ink comes apart: blue to one side, brown to the other */
float s=.5+.5*sin(atan(g.y,g.x)+d*7.+3.2*n2(p*.011+t*.05)),thin=smoothstep(1.05,.22,d)*smoothstep(.012,.07,d);vec3 c=mix(ink,mix(warm,cold,smoothstep(.30,.70,s)),thin*(.22+.78*smoothstep(.15,.75,rim)));
/* light caught in the folds */
float glint=smoothstep(.35,1.,rim)*smoothstep(.2,.6,d)*(.5+.5*sin(d*22.+s*3.));c+=glint*.16*mix(cold,vec3(1),.45)*(1.-.5*dark);
float A=clamp(veil,0.,1.)*.97,B=L*R*worn;if(sheet.x>.5)A*=(1.-L*R*step(sheet.z-sheet.y-1.5,p.y))*smoothstep(0.,110.,p.y);   /* no veil over what is still dark, and none that ends in a straight line */
/* the edge where a letter is being let go is wet: it shines a little */
float wet=L*smoothstep(.10,0.,abs(w-m-.02))*step(.001,m);vec3 lc=ink+wet*.10*mix(warm,cold,s);
/* a strict grid inside the cloud: signs for how thick it is, and a few squares of colour that jump */
float cell=box.x<768.?9.:12.;vec2 i=floor(p/cell),f=(fract(p/cell)-.5)*cell,ce=(i+.5)*cell/box,cq=ce+texture(M,ce).xy/box;float cL=dot(textureLod(T,cq,2.).rg,ch)*(m<=.001?1.:smoothstep(m-se,m+se,when(cq*box))),dd=texture(D,ce).r*(1.-smoothstep(.1,.5,cL)),z=h1(i+floor(t*(1.2+2.*h1(i)))*.37),on=sign*smoothstep(.20,.36,dd)*step(.46,z);vec2 af=abs(f);float r=cell*.20,l=.62,k=0.;
if(dd>.92)k=max(step(af.x,r)*step(af.y,r)*(1.-step(af.x,r-2.*l)*step(af.y,r-2.*l)),0.);else if(dd>.68)k=step(af.x,r)*(step(abs(af.y-r*.55),l));else if(dd>.48)k=max(step(af.x,r)*step(af.y,l),step(af.y,r)*step(af.x,l));else if(dd>.32)k=step(af.x,r)*step(af.y,l);else k=step(af.x,l)*step(af.y,l);
vec3 sc=mix(ink,dark>.5?vec3(.10,.11,.14):vec3(.93,.91,.87),smoothstep(.30,.62,A));
float j=h1(i*1.7+floor(t*6.5+h1(i)*6.5)*3.1),fl=sign*step(.9905,j)*smoothstep(.16,.3,dd);if(sheet.x>.5){float w1=smoothstep(40.,130.,p.y);on*=w1;fl*=w1*step(.5,fl);}
vec3 col=c*A;float al=A;col=mix(col,sc,k*on*.86);al=mix(al,1.,k*on*.86*smoothstep(.1,.4,A));col=mix(col,five[int(h1(i+3.3)*4.99)],fl);al=mix(al,1.,fl);
if(sheet.x>.5){/* where the dark has gone lies the next sheet, in its right place; below its edge hangs what has not fallen yet */float inb=step(sheet.z-sheet.y-1.5,p.y),hole=inb*(1.-L*R),hang=(1.-inb)*L*R;vec3 pap=textureLod(G,vec2(v.x,(sheet.z-sheet.y-p.y)/gk),0.).rgb;vec4 u=vec4(pap,1.)*hole;u=u*(1.-hang)+vec4(ink,1.)*hang;o=vec4(col,al)+u*(1.-al);return;}
col=col*(1.-B)+lc*B;al=al*(1.-B)+B;o=vec4(col,al);}`};
try{const q=board(4,4,2);gl.deleteTexture(q.t);gl.deleteFramebuffer(q.b)}catch(e){return null}   /* can it keep a current at all? */
const vao=gl.createVertexArray();gl.bindVertexArray(vao);
const run=(k,to,u)=>{if(!P[k])make(k,SRC[k]);const q=P[k];gl.useProgram(q.p);let n=0;for(const a in q.u){const[l,ty]=q.u[a],x=u[a];if(x===undefined)continue;if(ty===gl.SAMPLER_2D){gl.activeTexture(gl.TEXTURE0+n);gl.bindTexture(gl.TEXTURE_2D,x);gl.uniform1i(l,n++)}else if(ty===gl.FLOAT)gl.uniform1f(l,x);else if(ty===gl.FLOAT_VEC2)gl.uniform2fv(l,x);else if(ty===gl.FLOAT_VEC3)gl.uniform3fv(l,x);else gl.uniform4fv(l,x)}
  gl.bindFramebuffer(gl.FRAMEBUFFER,to?to.b:null);gl.viewport(0,0,to?to.w:cv.width,to?to.h:cv.height);gl.drawArrays(gl.TRIANGLES,0,3)};
let slow=0,cut=1;let W=0,H=0,V,A,C,B,D,M,T=null,wear=null,under=null,underOf=null,ratio=1,t=0,seed=[0,0],nx,ny,left=0,key='';const sp=new Float32Array(24),sv=new Float32Array(24);let ns=0;
const blank=tex(1,1,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,false,new Uint8Array(4));
const o={cv,gl,lost:false,
  /* one part of it at a time, so nobody notices; true when all is ready */
  prepare(){for(const k in SRC)if(!P[k]){make(k,SRC[k]);return false}return true},
  /* w, h: the piece of page it covers, in px */
  fit(w,h){const k=w+'.'+h;if(k===key)return;key=k;W=w;H=h;for(const q of[V,A,D,M])q&&q.free();for(const q of[C,B])if(q){gl.deleteTexture(q.t);gl.deleteFramebuffer(q.b)}const c=Math.sqrt(w*h/17000);nx=Math.round(w/c);ny=Math.round(h/c);V=pair(nx,ny,2);A=pair(nx,ny,1);C=board(nx,ny,1);B=board(nx,ny,1);const f=Math.min(1.1,Math.sqrt(2.5e5/(w*h)));D=pair(Math.round(w*f),Math.round(h*f),2);M=pair(nx*2,ny*2,2);left=0},
  /* the letters, drawn white on black: a canvas as big as the box times its own sharpness */
  text(c){gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);if(T)gl.deleteTexture(T);T=tex(1,1,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,true);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,c);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false)},
  worn(im){wear=tex(1,1,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,true);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.REPEAT);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR)},
  /* the sheet that comes to light */
  next(im){if(underOf===im)return;if(under)gl.deleteTexture(under);underOf=im;ratio=im.naturalHeight/im.naturalWidth;under=tex(1,1,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,true);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.REPEAT);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im)},
  fresh(){seed=[Math.random()*900,Math.random()*900];left=0;for(const q of[V,A,D,M])for(let i=0;i<2;i++){gl.bindFramebuffer(gl.FRAMEBUFFER,q.w.b);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);q.swap()}},
  /* somebody pushes the water: place and speed in px, y down */
  push(x,y,r,a,b){if(ns>5)return;sp.set([x,H-y,r,0],ns*4);sv.set([a,-b,0,0],ns*4);ns++},
  /* how much is still moving, 0..1: when it is nothing, nobody has to draw */
  get left(){return left},
  /* m: how much has let go, 0..1. lines: [x0,y0,x1,y1] of the words, for the places that burst */
  step(dt,m,box,opt={}){slow+=(Math.min(.09,dt)-slow)*.06;if(slow>.0235&&cut>.5){cut*=.84;slow=.0166}const rush=opt.rush||0;dt=Math.min(.034,dt*(1.2+Math.min(1,rush/1100)));t+=dt;if(m>.004&&box){/* some places burst: many a little, few a lot, never on the beat */let n=ns;if(Math.random()<dt*(2.2+5*m*(1-m)*4)&&n<5){const z=Math.random()**3.2,an=Math.random()*6.283,f=(30+330*z)*Math.min(1,m*3);o.push(box[0]+Math.random()*(box[2]-box[0]),box[1]+Math.random()*(box[3]-box[1]),Math.min(W,620)*(.035+.11*Math.random()),Math.cos(an)*f,Math.abs(Math.sin(an))*f*.9-f*.12)}}
    const px=[1/nx,1/ny],b=[W,H];left=m>.004?1:Math.max(0,left-dt/2.4);
    run('move',V.w,{V:V.r.t,D:D.r.t,box:b,dt,t,drag:Math.exp(-dt*(.72+2.2*(1-Math.min(1,m*4)))),rush:rush*.95*Math.min(1,m*9),heavy:(opt.heavy||720)*(.25+.75*Math.min(1,m*2.2)),stir:300*Math.min(1,m*2.5),sp,sv});V.swap();sv.fill(0);for(let i=0;i<6;i++)sp[i*4+2]=1;ns=0;
    run('curl',C,{V:V.r.t,px});run('spin',V.w,{V:V.r.t,C:C.t,px,dt,spin:3.6});V.swap();run('div',B,{V:V.r.t,px});for(let i=0;i<14;i++){run('pres',A.w,{A:A.r.t,B:B.t,px});A.swap()}run('grad',V.w,{V:V.r.t,A:A.r.t,px});V.swap();
    run('map',M.w,{V:V.r.t,M:M.r.t,box:b,dt,back:Math.exp(-dt*(3.4*(1-Math.min(1,m*2.2))+.85))});M.swap();
    run('dye',D.w,{V:V.r.t,D:D.r.t,M:M.r.t,T:T||blank,box:b,dt,m:m*1.16-.09,keep:Math.exp(-dt*(m>.004?(opt.fade||.30):2.4)),give:m>.004?(opt.give||5.2):0,ch:opt.ch||[1,0],seed,sheet:[opt.sheet?1:0,opt.sheet||1,H]});D.swap()},
  get cut(){return cut},
  draw(S,m,u){S=Math.max(.8,S*cut);const w=Math.round(W*S),h=Math.round(H*S);if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
    run('show',null,{M:M.r.t,D:D.r.t,T:T||blank,W:wear||blank,wk:wear&&!u.sheet?1:0,wo:u.wo||[0,0],box:[W,H],ch:u.ch||[1,0],ink:u.ink,warm:u.warm||[.60,.31,.14],cold:u.cold||[.11,.21,.90],m:m<=.002?0:m*1.16-.09,S,t,sign:u.sign??1,dark:u.dark||0,five:u.five,seed,sheet:[u.sheet?1:0,u.sheet||1,H],G:under||blank,gk:W*ratio})}};
cv.addEventListener('webglcontextlost',e=>{e.preventDefault();o.lost=true});return o};
