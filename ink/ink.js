/* One sheet of old newspaper, one ink. Everything that bleeds, runs, whirls or breaks is drawn here by one WebGL engine and handed to the page's own canvases.
   One idea: your movement makes the ink wet. It runs while you move and dries when you stop. */
const INK_MAKE=()=>{'use strict';
const c=document.createElement('canvas');c.width=c.height=64;const gl=c.getContext('webgl2',{alpha:true,premultipliedAlpha:true,antialias:false,powerPreference:'high-performance'});if(!gl||/nogl/.test(location.hash))return null;
/* ---------------------------------------------------------------- the engine */
const buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o};
const VS='#version 300 es\nin vec2 p;out vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
const HEAD=`#version 300 es
precision highp float;in vec2 v;out vec4 o;uniform sampler2D N;uniform vec2 R;uniform float S,t;
vec4 n(vec2 p){return texture(N,p);}
vec4 nl(vec2 p,float k){return textureLod(N,p/k,max(0.,log2(256./(k*S))));}   /* the same, k px wide, where a branch may not ask for its neighbours */
/* the sheet, the ink on it, and what the ink swallows of the light: thin ink is grey and blue, thick ink is almost black. A little blue dye always runs ahead */
const vec3 P0=vec3(.929,.918,.890),I0=vec3(.118,.125,.153),K0=vec3(2.305,2.10,1.778),K1=vec3(1.62,1.16,.68);
vec3 left(float d,float b){return exp(-K0*max(d,0.)-K1*max(b,0.));}
vec4 soak(vec3 P,float d,float b){vec3 T=left(d,b);return vec4(P*(T-T.r),1.-T.r);}
/* a throw of the dice for cell i, the same every time. Soft union. A square with round corners */
float hs(float i,float r){return texelFetch(N,ivec2(int(mod(i,256.)),int(mod(r,256.))),0).a;}
float smx(float a,float b,float k){float h=clamp(.5+.5*(a-b)/k,0.,1.);return mix(b,a,h)+k*h*(1.-h);}
float sbox(vec2 p,float h,float r){vec2 k=abs(p)-h+r;return -(length(max(k,0.))+min(max(k.x,k.y),0.)-r);}
/* one run of paint: broad where it hangs, thin on its way, heavy at the end. x beside it, s how far down, L how long, w how thick, f how broad it starts */
float drop(float x,float s,float L,float w,float f,float b){float e=w*(.80+.26*b),c=L-e,r=mix(w,w*.60,smoothstep(0.,.42*L,s))+f*exp(-max(s,0.)/(w*1.9));r=mix(r,e,smoothstep(c-6.5*w,c-.2*w,s));x=abs(x);return s<c?r-x:e-length(vec2(x,s-c));}
/* ink creeps along the threads of the paper */
float weave(vec2 p){return max(n(p/vec2(300.,38.)).r,n(p/vec2(38.,300.)+.37).g)-.56;}
/* where it dries it leaves rings, close together first, then wider */
float rings(float x,float j){float p=log2(1.+max(x,0.)/4.5)*2.1+j;return mix(smoothstep(.12,.88,.5+.5*cos(6.2832*p)),.5,smoothstep(.16,.46,fwidth(p)));}
/* slow whirls, like ink on water */
vec2 whirl(vec2 p,float l){const float e=.016;return vec2(texture(N,p+vec2(0.,e),l).g-texture(N,p-vec2(0.,e),l).g,texture(N,p-vec2(e,0.),l).g-texture(N,p+vec2(e,0.),l).g);}
`;
const prog=fs=>{let P=null;return()=>{if(P)return P;const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,VS));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,HEAD+fs));gl.bindAttribLocation(p,0,'p');gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));const u={};for(let i=0,k=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i<k;i++){const a=gl.getActiveUniform(p,i);u[a.name.replace('[0]','')]=[gl.getUniformLocation(p,a.name),a.type]}return P={p,u}}};
const par=(wrap,min=gl.LINEAR)=>{for(const[k,v]of[[gl.TEXTURE_WRAP_S,wrap],[gl.TEXTURE_WRAP_T,wrap],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_MIN_FILTER,min]])gl.texParameteri(gl.TEXTURE_2D,k,v)};
/* a texture from a drawing or a picture; give it an old one to reuse it, if it came from this board */
const mine=new WeakSet,give=o=>{if(o&&mine.has(o))return o;const t=gl.createTexture();mine.add(t);return t};
const tex=(src,old,mip)=>{const t=give(old);gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,src);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);if(mip)gl.generateMipmap(gl.TEXTURE_2D);par(gl.CLAMP_TO_EDGE,mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);return t};
const grid=(w,h,d,old)=>{const t=give(old);gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,w,h,0,gl.RED,gl.UNSIGNED_BYTE,d);par(gl.CLAMP_TO_EDGE);return t};
const field=(w,h,d,old)=>{const t=give(old);gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA16F,w,h,0,gl.RGBA,gl.FLOAT,d);par(gl.CLAMP_TO_EDGE);return t};
/* cut: only this part of the drawing is new, [x, y from below, width, height] in dots */
const draw=(make,U,w,h,x,cut)=>{if(gl.isContextLost())return;const P=make();if(c.width<w||c.height<h){c.width=Math.max(c.width,w);c.height=Math.max(c.height,h)}gl.viewport(0,0,w,h);gl.enable(gl.SCISSOR_TEST);gl.scissor(...(cut||[0,0,w,h]));gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.useProgram(P.p);let k=0;const V={N:noise,E:eddies,R:[w,h],t:0,...U};
  for(const n in V){const l=P.u[n];if(!l)continue;const a=V[n],T=l[1];if(n==='acc')gl.uniform3fv(l[0],a);else if(T===gl.SAMPLER_2D){gl.activeTexture(gl.TEXTURE0+k);gl.bindTexture(gl.TEXTURE_2D,a);gl.uniform1i(l[0],k++)}else if(T===gl.FLOAT)gl.uniform1f(l[0],a);else if(T===gl.FLOAT_VEC2)gl.uniform2fv(l[0],a);else if(T===gl.FLOAT_VEC3)gl.uniform3fv(l[0],a);else gl.uniform4fv(l[0],a)}
  gl.drawArrays(gl.TRIANGLES,0,3);if(cut){const[a,b,k,l]=cut;if(k>0&&l>0){x.clearRect(a,h-b-l,k,l);x.drawImage(c,a,c.height-b-l,k,l,a,h-b-l,k,l)}return}x.globalCompositeOperation='copy';x.drawImage(c,0,c.height-h,w,h,0,0,w,h);x.globalCompositeOperation='source-over'};
/* ---------------------------------------------------------------- chance: two kinds of clouds, bubbles, dust. The same every time */
const Z=256;let cloud;const noise=(()=>{let s=7;const R=()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},d=new Uint8ClampedArray(Z*Z*4);
  const layer=F=>{const g=Array.from({length:F*F},()=>{const a=R()*6.2832;return[Math.cos(a),Math.sin(a)]});return(x,y)=>{x*=F/Z;y*=F/Z;const X=x|0,Y=y|0,a=x-X,b=y-Y,q=(i,j)=>{const v=g[(Y+j)%F*F+(X+i)%F];return v[0]*(a-i)+v[1]*(b-j)},u=a*a*a*(a*(a*6-15)+10),w=b*b*b*(b*(b*6-15)+10);return(q(0,0)*(1-u)+q(1,0)*u)*(1-w)+(q(0,1)*(1-u)+q(1,1)*u)*w}};
  const A=[4,8,16,32].map(layer),B=[6,12,24,48].map(layer),K=14,P=Array.from({length:K*K},()=>[R(),R(),R()]);
  for(let y=0;y<Z;y++)for(let x=0;x<Z;x++){let a=0,b=0,m=1;for(let i=0;i<4;i++){a+=A[i](x,y)*m;b+=B[i](x,y)*m;m*=.5}const cx=x*K/Z,cy=y*K/Z;let f=9;for(let j=-1;j<2;j++)for(let i=-1;i<2;i++){const q=P[((cy|0)+j+K)%K*K+((cx|0)+i+K)%K];f=Math.min(f,Math.hypot((cx|0)+i+q[0]-cx,(cy|0)+j+q[1]-cy)/(.45+q[2]*.6))}const k=(y*Z+x)*4;d[k]=128+a*150;d[k+1]=128+b*150;d[k+2]=f*190;d[k+3]=R()*255}
  cloud=d;const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,Z,Z,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(d.buffer));gl.generateMipmap(gl.TEXTURE_2D);par(gl.REPEAT,gl.LINEAR_MIPMAP_LINEAR);return t})();
/* the slow whirls of whirl(), worked out once for the letters: which way the ink is carried at every point of the clouds */
const eddies=(()=>{const g=new Float32Array(Z*Z),b=new Float32Array(Z*Z),o=new Float32Array(Z*Z*4),m=Z-1;for(let i=0;i<Z*Z;i++)g[i]=cloud[i*4+1]/255;for(let k=0;k<2;k++){for(let y=0;y<Z;y++)for(let x=0;x<Z;x++)b[y*Z+x]=(g[y*Z+(x-1&m)]+2*g[y*Z+x]+g[y*Z+(x+1&m)])/4;for(let y=0;y<Z;y++)for(let x=0;x<Z;x++)g[y*Z+x]=(b[(y-1&m)*Z+x]+2*b[y*Z+x]+b[(y+1&m)*Z+x])/4}
  for(let y=0;y<Z;y++)for(let x=0;x<Z;x++){const i=(y*Z+x)*4;o[i]=g[(y+4&m)*Z+x]-g[(y-4&m)*Z+x];o[i+1]=g[y*Z+(x-4&m)]-g[y*Z+(x+4&m)]}const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA16F,Z,Z,0,gl.RGBA,gl.FLOAT,o);par(gl.REPEAT);return t})();
/* the same clouds, asked from the page: ch 0 or 1, place in parts of the tile */
const at=(x,y,ch)=>{x=x*Z-.5;y=y*Z-.5;const i=Math.floor(x),j=Math.floor(y),u=x-i,w=y-j,q=(a,b)=>cloud[((b&255)*Z+(a&255))*4+ch]/255;return(q(i,j)*(1-u)+q(i+1,j)*u)*(1-w)+(q(i,j+1)*(1-u)+q(i+1,j+1)*u)*w};
/* ---------------------------------------------------------------- how far is every point from the edge of the letters, in css px, + inside. Two drawings at once: red and green; sharp, and softened */
const INF=1e20,pass=(f,o,s,n,F,V,Y)=>{for(let q=0;q<n;q++)F[q]=f[o+q*s];let k=0;V[0]=0;Y[0]=-INF;Y[1]=INF;for(let q=1;q<n;q++){let r,x;do{r=V[k];x=(F[q]-F[r]+q*q-r*r)/(q-r)/2}while(x<=Y[k]&&--k>-1);k++;V[k]=q;Y[k]=x;Y[k+1]=INF}k=0;for(let q=0;q<n;q++){while(Y[k+1]<q)k++;const r=V[k];f[o+q*s]=F[r]+(q-r)*(q-r)}};
const box=(a,w,h,r)=>{const b=new Float32Array(a.length),d=2*r+1;for(let y=0;y<h;y++){let s=0,o=y*w;for(let i=-r;i<=r;i++)s+=a[o+Math.min(w-1,Math.max(0,i))];for(let x=0;x<w;x++){b[o+x]=s/d;s+=a[o+Math.min(w-1,x+r+1)]-a[o+Math.max(0,x-r)]}}for(let x=0;x<w;x++){let s=0;for(let i=-r;i<=r;i++)s+=b[Math.min(h-1,Math.max(0,i))*w+x];for(let y=0;y<h;y++){a[y*w+x]=s/d;s+=b[Math.min(h-1,y+r+1)*w+x]-b[Math.max(0,y-r)*w+x]}}};
const dist=(img,w,h,ch,scale,out,soft=7,lim=90)=>{const n=w*h,M=Math.max(w,h),F=new Float64Array(M),V=new Uint16Array(M),Y=new Float64Array(M+1),O=new Float64Array(n),I=new Float64Array(n);for(let i=0;i<n;i++){const a=img[i*4+ch]/255;O[i]=a>=1?0:a<=0?INF:Math.max(0,.5-a)**2;I[i]=a<=0?0:a>=1?INF:Math.max(0,a-.5)**2}
  for(const G of[O,I]){for(let x=0;x<w;x++)pass(G,x,w,h,F,V,Y);for(let y=0;y<h;y++)pass(G,y*w,1,w,F,V,Y)}
  const s=new Float32Array(n);for(let i=0;i<n;i++){s[i]=Math.max(-lim,Math.min(90,(Math.sqrt(I[i])-Math.sqrt(O[i]))*scale));out[i*4+ch]=s[i]}const r=Math.max(1,Math.round(soft/scale/1.9));box(s,w,h,r);box(s,w,h,r);box(s,w,h,r);for(let i=0;i<n;i++)out[i*4+2+ch]=s[i];return out};
/* the water (see sea), smooth between its points. sw: where this drawing lies on it */
const SEA=`uniform sampler2D W;uniform vec4 sw;
vec4 sea(vec2 u){vec2 z=vec2(textureSize(W,0)),p=(u*sw.xy+sw.zw)*z-.5,i=floor(p),f=p-i,a=1.-f,w0=a*a*a/6.,w1=2./3.-.5*f*f*(2.-f),w3=f*f*f/6.,g0=w0+w1,g1=1.-g0,h0=(i-.5+w1/g0)/z,h1=(i+1.5+w3/g1)/z;
 return(texture(W,h0)*g0.x+texture(W,vec2(h1.x,h0.y))*g1.x)*g0.y+(texture(W,vec2(h0.x,h1.y))*g0.x+texture(W,h1)*g1.x)*g1.y;}
`;
/* ---------------------------------------------------------------- 1 letters, printed. They float on the water (W, see sea). Three things can happen to them
   liquid: the hand pushes the water, the letters go with it, swirl, and split into dark ink, blue and brown, with rings around them like marbled paper (liq: the whole word at once)
   blocks: the letters stand as squares of ink first, and the squares run together into type (dev), also from one word to the next (ab, inside box)
   melt: paint that runs. Every lane of a letter has its own amount of paint, so its own length, width and speed (m)
   T the words as drawn (red one, green two) · D distances · em size of the letters · sw where this drawing lies on the water · dk light letters on a dark ground · rim fades out towards the end of the drawing · dry 1 printed letters, 0 plain type, dot for dot */
const TYPE=prog(`uniform sampler2D T,D,E;uniform vec3 col;uniform vec4 box;uniform float m,ab,dir,dev,em,seed,liq,dk,rim,dry;
float ch;
float F(vec2 p,float k){vec4 a=texture(D,vec2(p.x*S/R.x,1.-p.y*S/R.y));vec2 s=mix(a.xy,a.zw,k);return mix(s.x,s.y,ch);}
float cv(vec2 p,float l){vec2 a=textureLod(T,p*S/R,l).rg;return mix(a.x,a.y,ch);}
/* is this place in squares right now (1; 2 nothing printed yet), and which of the two words stands there */
vec2 state(vec2 id,float C){float r=hs(id.x+id.y*37.,seed+3.);vec2 c=(id+.5)*C;if(dev>0.){float z=(1.-dev)*1.45-r*.45*.9-.25*clamp(id.x*C/(R.x/S),0.,1.);return vec2(z<.0?2.:z<.55?1.:0.,0.);}
 if(ab<=0.||c.x<box.x||c.x>box.z||c.y<box.y||c.y>box.w)return vec2(0.);float z=clamp((dir>0.?ab:1.-ab)*1.75-clamp((c.x-box.x)/(box.z-box.x),0.,1.)*.5-r*.25,0.,1.),w=step(.5,z);return vec2(step(.12,z)*step(z,.88),dir>0.?w:1.-w);}
`+SEA+`vec4 over(vec4 a,vec4 b){return a+b*(1.-a.a);}
void main(){vec2 p=v*R/S;float C=max(5.,em*.105);vec4 wa=texture(W,v*sw.xy+sw.zw);
/* dry and still: most of the drawing, most of the time. Ink has crept a hair into the paper: corners fill up, edges are not quite straight */
 if(abs(wa.x)+abs(wa.y)<.2&&wa.z<.010&&liq<=0.&&m<=.004&&dev<=0.&&(ab<=0.||ab>=1.||p.x<box.x-C||p.x>box.z+C||p.y<box.y-C||p.y>box.w+C)){ch=step(.5,ab);float c=cv(p,dry*(log2(S)+.45)),y=c;
  if(dry>.5){c+=(nl(p,46.).r-.5)*.10+(nl(p,19.).g-.5)*.07;y=smoothstep(.47-.20/S-.07,.47+.20/S+.07,c);}o=vec4(col*y,y);return;}
 float Z=em/96.,ZP=Z*mix(1.9,1.,smoothstep(60.,190.,em)),a0=nl(p+seed*.17*em*4.3,em*4.3).r;wa=sea(v);float push=length(wa.xy),h=max(clamp(wa.z,0.,1.),liq>0.?smoothstep(0.,1.,liq*1.75-.75*(a0*1.3-.15)-.10*v.y):0.),h2=h*h;
 vec2 q=p-wa.xy;q+=texture(E,p/(700.*ZP)+t*.008+seed*.07).xy*h2*300.*Z;q+=texture(E,q/(300.*ZP)-t*.011+.3).xy*h2*mix(95.,150.,smoothstep(60.,190.,em))*Z;
vec2 id=floor(q/C),now=state(id,C);float sq=now.x;ch=now.y;
 float d;
 if(sq>1.5)d=-9.;
 else if(sq>.5){d=-99.;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){vec2 c=id+vec2(float(i),float(j)),w=state(c,C);if(abs(w.x-1.)>.5)continue;vec2 a=textureLod(T,(c+.5)*C*S/R,log2(max(1.,C*S))).rg;if(mix(a.x,a.y,w.y)>.34+.22*(hs(c.x+c.y*37.,seed+9.)-.5))d=smx(d,sbox(q-(c+.5)*C,C*.5+.5,C*.10),C*.12);}ch=now.y;}
 else{
  d=F(q,.10+.5*max(m,h));
  if(m>.004){float A=-99.,Lmax=em*1.5;
   for(int l=0;l<2;l++){float sp=em*(l==0?.185:.093);
    for(int j=-1;j<2;j++){float i=floor(q.x/sp)+float(j),a=hs(i,seed+float(l)*11.),b=hs(i,seed+float(l)*11.+1.),c=hs(i,seed+float(l)*11.+2.),x0=(i+.5+(a-.5)*.66)*sp,w=em*(l==0?mix(.018,.050,c):mix(.008,.019,c)),s=0.,e=-1.;
     if(w<.8||abs(q.x-x0)>w*3.4)continue;
     for(int k=0;k<15;k++){e=F(vec2(x0,q.y+s),.2);if(e>-.8||s>Lmax)break;s+=max(-e*.96,1.);}
     if(e>-.8&&s<Lmax&&(s>0.||F(vec2(x0,q.y+1.5),.2)>e+.4)){float g=smoothstep(a*.42,a*.42+.62,m),L=em*(l==0?.03+1.32*b*b*b:.50*b*b*b*b)*g;
      if(L>1.){float up=q.y+s-e;up-=F(vec2(x0,up),.2);float fx=F(vec2(x0+1.5,up),.2)-F(vec2(x0-1.5,up),.2),rm=max(.6,min(F(vec2(x0,up+em*.022),.2),em*.022)/.022*.030);w=min(w,rm*1.1)*(1.-smoothstep(1.5,2.4,abs(fx)));float z=L/max(w,.01);w*=smoothstep(1.2,4.,z);if(w<.08)continue;
       A=smx(A,drop(q.x-x0-(sin(q.y/em*7.+a*40.)+.5*sin(q.y/em*17.+b*40.))*w*.28*smoothstep(0.,w*6.,s),max(0.,up-q.y),L,w,min(w*1.5,max(0.,rm-w)*.8)*smoothstep(2.,6.5,z),b)-.6*(1.-smoothstep(.1,.85,w)),w*.35+.1);}}}}
   d=smx(d,A,em*.022*min(1.,m*3.)+.01);}
 }
 float e=smoothstep(-.55,.55,d/clamp(length(vec2(dFdx(d),dFdy(d))),.25/S,mix(1.2,40.,step(.004,max(h,push*.01)))/S));
/* the same hair where it is almost still */
 if(sq<.5){float c=cv(q,log2(S)+.45)+(nl(p,46.).r-.5)*.10+(nl(p,19.).g-.5)*.07,y=smoothstep(.47-.20/S-.07,.47+.20/S+.07,c),w=max(smoothstep(0.,.05,m),smoothstep(.01,.10,max(h,push*.004)));e=mix(mix(cv(q,0.),y,dry),e,w);d=mix(-9.,d,w);}
 float o1=e+(1.-e)*.10*exp(min(d,0.)/.8);o=vec4(col*o1,o1);
/* wet ink comes apart: what it is mixed from runs ahead and lags behind, and rings grow around it */
 float L=smoothstep(.015,.14,max(h,push*.0045)),dd=F(q,.10+.5*h),j=a0*2.6,ro=rings(max(-dd,0.),j+t*.1),ri=rings(max(dd,0.),j-t*.1);
 if(L>.002&&sq<.5){float b=.6+h*1.3,sp=h*15.*sqrt(Z)+push*.24,near=smoothstep(1.,14.,push),A=0.,B=0.;vec2 ax=normalize(mix(vec2(.34,.94),wa.xy/max(push,.01),near));float c0=max(smoothstep(-b,b*.8,dd),e*smoothstep(0.,.05,m));
  if(abs(dd)<sp+b+7.*sqrt(Z)){for(int i=0;i<6;i++){float k=(float(i)+.6)/6.*sp;A+=smoothstep(-b*1.3,b,F(q-ax*k,.3));B+=smoothstep(-b*1.3,b,F(q+ax*k*.9,.3));}A/=6.;B/=6.;}   /* only near an edge is there anything to see */
  float fa=max(A-c0,0.),fb=max(B-c0,0.),rg=exp(-max(-dd,0.)/(7.+30.*h))*ro*h*(1.-c0),I=c0*mix(1.,.45+.62*ri,h*.85);vec4 k;
  if(dk>.5){vec3 K=col*I+vec3(.52,.40,.36)*fa*(.75+.55*ro)+vec3(.20,.32,.74)*fb*(1.2+.6*ro)+vec3(.30,.38,.52)*rg*.85;K=min(K,vec3(1.));k=vec4(K,max(max(K.r,K.g),K.b));}
  else{float a=rg*.55;k=vec4(vec3(.22,.27,.42)*a,a);a=min(1.,fa*(.75+.55*ro));k=over(vec4(vec3(.56,.36,.27)*a,a),k);a=min(1.,fb*(1.2+.6*ro));k=over(vec4(vec3(.16,.29,.84)*a,a),k);k=over(vec4(col*I,I),k);}
  vec2 g=min(p,R/S-p);o=mix(o,k,L)*(rim>0.?mix(1.,smoothstep(0.,rim,min(g.x,g.y)),L):1.);}
 }`);
/* ---------------------------------------------------------------- 2 squares of ink that run together
   mode 0: a dark section prints itself over the one before, square by square · 1 into a coloured row from the right · 2 from page to page, out from "at" · 3 one tap */
const BLOCK=prog(`uniform float mode,p,C,seed,rad;uniform vec2 at;uniform vec3 acc[5];
float turn(vec2 id){float r=hs(id.x+id.y*37.,seed);if(mode<.5){float h=clamp((id.y+.5)*C*S/R.y,0.,1.);return mix(.02+.47*pow(h,1.35),.70+.42*(1.-pow(1.-h,2.2)),pow(r,1.95-1.25*h));}
 if(mode<1.5){float h=clamp(1.-(id.x+.5)*C*S/R.x,0.,1.)*mix(5.6,2.9,smoothstep(420.,1100.,R.x/S));return .02+.42*h+1.15*pow(r,1.25)*h*h+max(0.,h-1.)*.9;}
 return length((id+.5)*C-at)+r*(mode<2.5?190.:70.);}
float age(vec2 id,float w){float t=turn(id);return mode<1.5?(p-t*.88)/.12:(rad-t-w)/(mode<2.5?64.:46.);}
float pix(vec2 q,float w){vec2 b=floor(q/C);float d=-99.;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){vec2 c=b+vec2(float(i),float(j));float a=clamp(age(c,w),0.,1.);if(a<=0.)continue;a=a*a*(3.-2.*a);d=smx(d,sbox(q-(c+.5)*C,C*mix(.30,.5,a)+.35*step(.999,a),C*mix(.02,.16,a)*(1.-step(.999,a))),C*.20*a+.01);}return d;}
void main(){vec2 q=v*R/S;float d=pix(q,0.)+(n(q/120.).r-.5)*2.2+(n(q/41.).g-.5)*1.1,e=smoothstep(-.55/S,.55/S,d),A=e+(1.-e)*.12*exp(min(d,0.)/1.);vec3 c=I0;
 vec2 id=floor(q/C);float g=hs(id.x*3.+id.y*91.,seed+5.);if(mode<2.5&&g<.055){float a=age(id,0.);c=mix(acc[int(g*90.)],I0,smoothstep(1.3,1.9,a));}
 if(mode>1.5){float h=pix(q,mode<2.5?190.:120.);A*=1.-smoothstep(-.55/S,.55/S,h);}
 o=vec4(c*A,A);}`);
/* ---------------------------------------------------------------- 3 paint that runs down: the dark section hangs on to the paper in long runs while it goes. Draws the paper; what is left open shows the section above */
const RUNS=`float run(vec2 q,float f,float room,float g,float seed,float Z){float y=f+(n(vec2(q.x/900./Z,seed*.13)).g-.5)*70.*Z,d=q.y-y,s=-d;
 for(int l=0;l<2;l++){float sp=(l==0?56.:21.)*Z;for(int j=-1;j<2;j++){float i=floor(q.x/sp)+float(j),a=hs(i,seed+float(l)*13.),b=hs(i,seed+float(l)*13.+1.),c=hs(i,seed+float(l)*13.+2.),w=(l==0?mix(3.2,10.5,c*c):mix(1.3,3.2,c))*Z,
  L=room*(l==0?.06+.94*b*b*b:.34*b*b)*smoothstep(a*.30,a*.30+.45,g),x=q.x-(i+.5+(a-.5)*.7)*sp;if(L<2.)continue;
d=smx(d,drop(x,s,L,w,w*1.5,b),w*.4);}}return d;}`;
const PAINT=prog(`uniform float p,seed;`+RUNS+`
void main(){vec2 q=v*R/S;float H1=R.y/S,f=mix(-46.,H1+70.,p),d=run(q,f,min(max(f,0.)*.92,300.)*(1.-.35*p),smoothstep(0.,.45,p),seed,1.),e=smoothstep(-.55/S,.55/S,d);
 vec3 c=P0*left(.14*exp(min(d,0.)/.9),0.);o=vec4(c,1.)*(1.-e);}`);
/* ---------------------------------------------------------------- 4 pictures, printed long ago: soft grey, fine grain, the roller's stripes across, ink that did not take everywhere. p: the next one runs down over it */
const PHOTO=prog(`uniform sampler2D A,B,H,U;uniform vec4 fa,fb;uniform float p,dev,seed;`+RUNS+`
float tone(sampler2D s,vec4 f,vec2 q){return texture(s,clamp(q*S/R,0.,1.)*f.xy+f.zw,-.3).r;}
void main(){vec2 q=v*R/S,k=q+seed*vec2(137.,291.);float h=texture(H,v).r;vec2 qq=q-texture(U,v).xy*.8;float W=R.x/S,H1=R.y/S;
 float l=tone(A,fa,qq),d=-99.;
 if(p>0.){float f=mix(H1+50.,-H1*.5,p);d=run(q,f,H1*.48,smoothstep(0.,.5,p),seed*3.,clamp(W/390.,.45,1.5));float e=smoothstep(-.6/S,.6/S,d);l=mix(l*(1.-.35*exp(min(d,0.)/3.)),tone(B,fb,vec2(qq.x,max(q.y,mix(q.y,f,.55*step(q.y,f))))),e);}
/* the press: stripes across in some places, paler patches, a roller mark now and then */
 float zone=smoothstep(.42,.74,n(vec2(k.x/2100.,k.y/620.)).r+.16*n(k/vec2(400.,150.)).g),y=k.y*1.1,s1=mix(hs(floor(y),seed),hs(floor(y)+1.,seed),fract(y))-.5,s2=n(vec2(k.x/1700.,k.y/58.)).g-.5,s3=n(vec2(k.x/3000.+.3,k.y/190.)).r-.5,patch1=n(k/vec2(300.,260.)).r-.5;
 float gr=n(k*.0078*1.25).a-.5,g2=n(k*.0039+.37).a-.5,mid=4.*l*(1.-l);
 l=.055+.80*pow(clamp(l,0.,1.),.92);l+=(gr*.17+g2*.13)*(.45+.55*mid)+s1*.15*zone*(.4+.6*mid)+s2*(.05+.20*zone)+s3*.10+patch1*.07;
 l=mix(l,.80-.5*pow(1.-l,2.)+g2*.3,h*.55);
 float a=smoothstep(0.,1.,dev*1.7-.7*(hs(floor(k.y/3.),seed+4.)*.35+.65*(1.-v.y)));l=mix(.95,l,a);
 vec3 c=mix(I0*1.05,P0*.985,clamp(l,0.,1.));o=vec4(c,1.);}`);
/* ---------------------------------------------------------------- 5 five websites on the phone: the next one is poured over the last, like fresh paint */
const SITE=prog(`uniform sampler2D A,B;uniform vec4 fa,fb;uniform float p,seed;`+RUNS+`
void main(){vec2 q=v*R/S;float H1=R.y/S,W=R.x/S,Z=clamp(W/300.,.55,1.25);vec3 c=texture(A,v*fa.xy+fa.zw).rgb;
 if(p>0.){float f=mix(H1+46.*Z,-H1*.62,p),d=run(q,f,H1*.60,smoothstep(0.,.45,p),seed,Z),e=smoothstep(-.6/S,.6/S,d),s=max(f-q.y,0.);
  /* inside a run the picture is stretched, as paint is */
  vec2 u=vec2(v.x,clamp((q.y+s*.72)/H1,0.,1.));vec3 b=texture(B,u*fb.xy+fb.zw).rgb;b*=1.-.16*exp(-max(d,0.)/2.5)*step(.5,s);c*=1.-.30*exp(min(d+1.,0.)/5.);c=mix(c,b,e);}
 o=vec4(c,1.);}`);
/* ---------------------------------------------------------------- 6 age. One long sheet, and no two places alike: it yellows at the rims and in patches, the roller leaves stripes in some stretches, the ink is thinner here and there
   y0 how far down the sheet · the same recipe works on paper, ink and colour */
const AGE=prog(`uniform vec2 box;uniform float y0,deep,seed,dk,top,full;
void main(){vec2 q=vec2(v.x*box.x,y0+(1.-v.y)*box.y);float X=v.x*2.-1.;
 float a=n(q/vec2(1510.,1970.)+seed).r,b=n(q/vec2(2330.,1230.)+.41).g,c=n(q/vec2(610.,530.)+.17).r,e=n(q/vec2(233.,271.)+.63).g;
 float rim=pow(abs(X),5.)*(.35+1.3*b)+smoothstep(.55,.86,a*.6+b*.5)*.9,warm=clamp(rim*.62+(c-.5)*.16,0.,1.)*mix(.085,.012,dk);
 float zone=smoothstep(.50,.72,n(vec2(q.x/3100.,q.y/1430.)+.7).r)*smoothstep(.30,.62,n(vec2(q.x/900.,q.y/2900.)+.2).g),y=q.y*.8,s=mix(hs(floor(y),9.),hs(floor(y)+1.,9.),fract(y)),s2=n(vec2(q.x/2300.,q.y/74.)).g,len=smoothstep(.34,.66,n(vec2(q.x/760.,q.y/17.)).r);
 float stripe=zone*(smoothstep(.55,1.,s)*len*.11+max(0.,s2-.5)*.16),thin=max(0.,c*.45+e*.35+a*.2-.50)*mix(.13,.05,dk),pale=clamp(stripe+thin,0.,.16);
 float dark=zone*smoothstep(.72,1.,1.-s)*(1.-len)*.035;
 vec3 K=vec3(.50,.36,.16)*warm+vec3(.93,.915,.88)*pale+I0*dark;float in0=top+(1.-v.y)*box.y;o=vec4(K,warm+pale+dark)*mix(1.,smoothstep(0.,260.,in0)*smoothstep(0.,260.,full-in0),deep);}`);
/* ---------------------------------------------------------------- 7 the same water, seen in the paper itself: faint rings behind the words, here and there, while you scroll (amp) and where your hand has been
   y0 how far down the sheet · full how long the section is: it sinks towards both ends · dk 1 on a dark ground */
const TIDE=prog(SEA+`uniform float y0,full,amp,dk,seed;
void main(){vec2 p=v*R/S,P=vec2(p.x,y0+R.y/S-p.y);
 float here=amp*smoothstep(.50,.68,nl(P+(.11+seed)*2300.,2300.).g),hand=smoothstep(.02,.45,texture(W,v*sw.xy+sw.zw).z),up=max(here,hand)*smoothstep(0.,150.,P.y)*smoothstep(0.,150.,full-P.y);if(up<.01){o=vec4(0.);return;}
 vec4 w=sea(v);vec2 q=P-vec2(w.x,-w.y)*1.1;q+=vec2(n(q/1900.+t*.004).g-.5,n(q/1700.+.31-t*.003).r-.5)*260.;
 float x=(n(q/1650.+seed).r*.72+n(q/690.+.2).g*.28)*30.,li=smoothstep(.50,.97,.5+.5*cos(6.2832*x))*(1.-smoothstep(.10,.34,fwidth(x)*S));
 float a=li*up;
 vec3 c=dk>.5?vec3(.42,.47,.62):mix(vec3(.20,.30,.62),vec3(.54,.37,.28),smoothstep(.38,.62,n(P/900.).r));a*=dk>.5?.20:.135;o=vec4(c*a,a);}`);
/* ---------------------------------------------------------------- 4 the big name through broken, liquid glass
   lay: a point on the cut and the way it looks. amt how thick the glass is */
const GLASS=prog(`uniform sampler2D T,D,H,U;uniform vec4 lay;uniform float amt,lit;uniform vec3 ink;
float cov(vec2 u,float b){vec2 k=clamp(u,.002,.998);return smoothstep(-b,b*.8,texture(D,vec2(k.x,1.-k.y)).z-length((u-k)*R/S));}
float far(vec2 u){vec2 k=clamp(u,.002,.998);return texture(D,vec2(k.x,1.-k.y)).z-length((u-k)*R/S);}
void main(){vec2 q=v*R/S;float Z=lit/74.;vec2 Q=q/Z;float w=n(q/150.).r-.5,w2=n(q/66.+.4).g-.5,g=n(q/256.*S*.5).a-.5,a=n(Q/vec2(420.,380.)+t*.008).r-.5,h=clamp(texture(H,v).r*(.8+a),0.,1.),b0=n(Q/700.+.2).g-.5;vec2 nn=normalize(lay.zw),tt=vec2(-nn.y,nn.x),push=texture(U,v).xy;
 float L=dot(q-lay.xy,nn),L2=dot(q-lay.xy-tt*lit*.9,normalize(nn*.5-tt)),z=smoothstep(0.,lit,L),z2=smoothstep(0.,lit*1.5,L);
 float on=step(0.,L)*step(.01,amt),sh=step(0.,L2)*on;
 float pull=L-L/(1.+1.25*smoothstep(0.,lit*1.1,L)*amt);vec2 f=-nn*pull*on+whirl(Q/700.+t*.008,3.3)*(z2*120.*Z*amt+h*h*330.);vec2 fine=whirl((q+f)/Z/300.-t*.011+.3,2.7)*(z2*16.*Z*amt+h*h*190.);f+=fine;f+=on*(tt+nn*.18)*(sin(L/lit*7.5+dot(q,tt)/lit*1.1+a*6.-t*.7)*.30+sin(L/lit*3.1-dot(q,tt)/lit*.8+b0*5.+t*.45)*.24)*lit*z*amt;f+=push*(.4+.6*smoothstep(0.,.25,h));
 f+=on*((nn*-(7.+30.*z)+tt*(16.+38.*z))*amt*(1.-.55*sh)+(nn*-10.-tt*30.)*sh*amt);f+=on*(nn*.5+tt)*sin(L*.20+a*7.-t*.8)*(1.5+8.*z)*amt;
 vec2 u=v+f*S/R;float e=max(on*amt,h),b=.55+on*11.*z2*z2*amt+h*1.5,sp=(on*(3.+27.*z2)*amt+h*16.),c0=cov(u,b),A=0.,B=0.;vec2 ax=(nn*.94+tt*.34)*S/R;
 if(e>.01){for(int i=0;i<7;i++){float k=(float(i)+.6)/7.*sp;A+=cov(u-ax*k,b*(.9+k*.05));B+=cov(u+ax*k*.9,b*(.9+k*.05));}A/=7.;B/=7.;}else{A=B=c0;}
 float d=far(u),j=a*2.6,ro=rings(max(-d,0.),j+t*.1),ri=rings(max(d,0.),j-t*.1),wet=max(z2*on*amt,h);
 float I=mix(texture(T,v).r*(1.-max(0.,w+w2*.7)*.5),c0*mix(1.,.45+.62*ri,wet*.85),max(on,smoothstep(.02,.1,h)));
 vec3 K=ink*(1.+g*.08)*I;K+=vec3(.52,.40,.36)*max(A-c0,0.)*(.75+.55*ro)+vec3(.20,.32,.74)*max(B-c0,0.)*(1.2+.6*ro);
 K+=vec3(.30,.38,.52)*exp(-max(-d,0.)/(7.+30.*wet))*ro*wet*(1.-c0)*.85;
 float zz=max(-far(v+(f-fine*.85)*S/R),0.),pz=log2(1.+zz/(9.*sqrt(Z)))*3.1+j*.9-t*.16,li=.5+.5*cos(6.2832*pz);K+=vec3(.47,.50,.56)*smoothstep(.62,.98,li)*(1.-smoothstep(.12,.36,fwidth(pz)))*exp(-zz/(lit*1.3))*amt*smoothstep(1.,6.,max(-d,0.))*(1.-c0)*(.8+.5*g);
 float ed=exp(-abs(L)/.5)*amt+exp(-abs(L2)/.5)*amt*on*.8,ha=exp(-max(L,0.)/9.)*amt*on;K+=vec3(.80,.90,1.)*ed*.6+vec3(.22,.34,.62)*ha*.13;K*=mix(1.,smoothstep(0.,R.y/S*.42,R.y/S-q.y),max(on,smoothstep(0.,.1,h)));
 float M=clamp(max(max(K.r,K.g),K.b),0.,1.);o=vec4(min(K,vec3(1.)),M);}`);
/* ---------------------------------------------------------------- how the finger has pushed the wet ink, in px. It flows back by itself */
const push=(W,H,cell=12)=>{const w=Math.max(8,Math.round(W/cell)),h=Math.max(6,Math.round(H/cell)),a=new Float32Array(w*h*4);let T=null,top=0;return{get top(){return top},
  add(x,y,r,vx,vy){const l=Math.hypot(vx,vy),k=l>46?46/l:1;for(let j=0;j<h;j++)for(let i=0;i<w;i++){const u=(i+.5)*W/w-x,z=(j+.5)*H/h-y,e=Math.exp(-(u*u+z*z)/(r*r));if(e>.02){const q=((h-1-j)*w+i)*4;a[q]=Math.max(-90,Math.min(90,a[q]-vx*k*e));a[q+1]=Math.max(-90,Math.min(90,a[q+1]+vy*k*e))}}top=1},
  cool(dt,ms=900){if(!top)return;const f=Math.exp(-dt/ms);top=0;for(let i=0;i<a.length;i+=4){a[i]*=f;a[i+1]*=f;const m=Math.abs(a[i])+Math.abs(a[i+1]);if(m>top)top=m}if(top<.25){a.fill(0);top=0}},
  get tex(){return T=field(w,h,a,T)}}};
/* ---------------------------------------------------------------- one basin of water under the whole window. The hand pushes it; it gives way, swirls, and comes to rest by itself. Headers and paper float on it
   x, y how far the ink is carried, in px, y upwards · z how wet it is there */
const sea=()=>{let w=0,h=0,W=1,H=1,X,Y,Z,A,B,C,P,Q,out,T=null,top=0,fx=null,fy=0,tx=0,ty=0,r=80;
  const splat=(x,y,ux,uy,z)=>{const cx=W/w,cy=H/h,i0=Math.max(0,Math.floor((x-r*2.2)/cx)),i1=Math.min(w-1,Math.ceil((x+r*2.2)/cx)),j0=Math.max(0,Math.floor((y-r*2.2)/cy)),j1=Math.min(h-1,Math.ceil((y+r*2.2)/cy));for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const a=(i+.5)*cx-x,b=(j+.5)*cy-y,e=Math.exp(-(a*a+b*b)/(r*r)),k=j*w+i,s=e*.62;X[k]+=(ux-X[k])*s;Y[k]+=(uy-Y[k])*s;Z[k]+=(1-Z[k])*e*z}};
  return{get top(){return top},get r(){return r},
  fit(a,b){W=a;H=b;const c=Math.max(10,Math.sqrt(a*b/6000));w=Math.max(12,Math.round(a/c));h=Math.max(10,Math.round(b/c));[X,Y,Z,A,B,C,P,Q]=Array.from({length:8},()=>new Float32Array(w*h));out=new Float32Array(w*h*4);top=0;fx=null;r=Math.max(46,Math.min(118,a*.047))},
  /* where the hand is, in px of the window */
  hand(x,y){tx=x;ty=y;if(fx==null||Math.hypot(x-fx,y-fy)>r*7){fx=x;fy=y}},lift(){fx=null},
  /* one moment further. up: how far the page has moved up under the water */
  step(dt,up){const k=Math.min(3,dt/16.7),cx=W/w,cy=H/h;
    if(fx!=null&&(tx!==fx||ty!==fy)){const dx=tx-fx,dy=ty-fy,l=Math.hypot(dx,dy),s=Math.min(r*1.9,l/k*9),n=Math.min(10,Math.ceil(l/(r*.45)));for(let i=1;i<=n;i++)splat(fx+dx*i/n,H-(fy+dy*i/n),dx/l*s,-dy/l*s,Math.min(1,s/(r*1.1))*.5);fx=tx;fy=ty;top=1}
    if(!top)return;
    const a=.12*k,f=Math.exp(-dt/210),g=Math.exp(-dt/640),su=up/cy;
    for(let j=0;j<h;j++)for(let i=0;i<w;i++){const o=j*w+i,x=i-X[o]*a/cx,y=j-Y[o]*a/cy-su;let u=0,v=0,z=0;if(x>-1&&y>-1&&x<w&&y<h){const I=Math.floor(x),J=Math.floor(y),p=x-I,q=y-J;for(let e=0;e<4;e++){const m=I+(e&1),n=J+(e>>1);if(m<0||n<0||m>=w||n>=h)continue;const c=(e&1?p:1-p)*(e>>1?q:1-q),t=n*w+m;u+=X[t]*c;v+=Y[t]*c;z+=Z[t]*c}}A[o]=u*f;B[o]=v*f;C[o]=z*g}
    [X,A]=[A,X];[Y,B]=[B,Y];[Z,C]=[C,Z];
    /* water cannot be squeezed together: what comes in has to go out again. That makes the swirls */
    for(let j=1;j<h-1;j++)for(let i=1;i<w-1;i++){const o=j*w+i;Q[o]=.5*(X[o+1]-X[o-1]+Y[o+w]-Y[o-w]);P[o]*=.7}
    for(let t=0;t<9;t++)for(let j=1;j<h-1;j++)for(let i=1;i<w-1;i++){const o=j*w+i;P[o]+=1.5*((P[o-1]+P[o+1]+P[o-w]+P[o+w]-Q[o])*.25-P[o])}
    let m=0;for(let j=1;j<h-1;j++)for(let i=1;i<w-1;i++){const o=j*w+i;X[o]-=.5*(P[o+1]-P[o-1]);Y[o]-=.5*(P[o+w]-P[o-w]);const e=Math.max((Math.abs(X[o])+Math.abs(Y[o]))*.01,Z[o]);if(e>m)m=e}
    top=m;if(top<.008){X.fill(0);Y.fill(0);Z.fill(0);P.fill(0);top=0}},
  /* how much is going on under this box, and where the box lies on the water */
  at(b){if(!top)return 0;const cx=W/w,cy=H/h,i0=Math.max(0,Math.floor(b.left/cx)-1),i1=Math.min(w-1,Math.ceil(b.right/cx)),j0=Math.max(0,Math.floor((H-b.bottom)/cy)-1),j1=Math.min(h-1,Math.ceil((H-b.top)/cy));let m=0;for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const o=j*w+i,e=Math.max((Math.abs(X[o])+Math.abs(Y[o]))*.01,Z[o]);if(e>m)m=e}return m},
  /* the part of this box where the ink is carried at all: [x0, y0, x1, y1], in px from its lower left corner */
  hot(b){const cx=W/w,cy=H/h,i0=Math.max(0,Math.floor(b.left/cx)-1),i1=Math.min(w-1,Math.ceil(b.right/cx)),j0=Math.max(0,Math.floor((H-b.bottom)/cy)-1),j1=Math.min(h-1,Math.ceil((H-b.top)/cy));let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const o=j*w+i;if(Math.abs(X[o])+Math.abs(Y[o])>.16||Z[o]>.008){if(i<x0)x0=i;if(i>x1)x1=i;if(j<y0)y0=j;if(j>y1)y1=j}}return x1<0?null:[(x0-.8)*cx-b.left,(y0-.8)*cy-H+b.bottom,(x1+1.8)*cx-b.left,(y1+1.8)*cy-H+b.bottom]},
  lies:b=>[b.width/W,b.height/H,b.left/W,(H-b.bottom)/H],
  get tex(){for(let i=0,k=0;i<w*h;i++,k+=4){out[k]=X[i];out[k+1]=Y[i];out[k+2]=Z[i]}return T=field(w,h,out,T)}}};
/* ---------------------------------------------------------------- a small map of where it is hot. It cools by itself */
const map=(W,H,cell=13)=>{const w=Math.max(8,Math.round(W/cell)),h=Math.max(6,Math.round(H/cell)),a=new Float32Array(w*h),d=new Uint8Array(w*h);let T=null,top=0;return{get top(){return top},
  add(x,y,r,v){for(let j=0;j<h;j++)for(let i=0;i<w;i++){const u=(i+.5)*W/w-x,z=(j+.5)*H/h-y,e=v*Math.exp(-(u*u+z*z)/(r*r));if(e>.01){const k=(h-1-j)*w+i;a[k]=Math.min(1.15,a[k]+e)}}top=1},
  cool(dt,ms=900){const f=Math.exp(-dt/ms);top=0;for(let i=0;i<a.length;i++){a[i]=a[i]*f-dt*.00006;if(a[i]<0)a[i]=0;if(a[i]>top)top=a[i]}},
  get tex(){for(let i=0;i<a.length;i++)d[i]=Math.min(255,a[i]*255);return T=grid(w,h,d,T)}}};
const cold=grid(2,2,new Uint8Array(4)),calmly=field(2,2,new Float32Array(16));
/* a phone may take the drawing board away while the page sleeps; the page then asks for a new one */
c.addEventListener('webglcontextlost',e=>{e.preventDefault();dispatchEvent(new Event('inklost'))});
return{gl,draw,tex,field,grid,dist,map,push,sea,at,cold,still:calmly,dice:(i,r)=>cloud[((r&255)*Z+(i&255))*4+3]/255,TYPE,BLOCK,PAINT,PHOTO,SITE,GLASS,AGE,TIDE}};
