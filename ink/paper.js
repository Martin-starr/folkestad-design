/* The newspaper under everything, and the squares that let you from one room into the next.
   Plain 2D drawing, so it works on every phone. Nothing in here runs while the page lies still. */
window.SHEETS=(()=>{'use strict';
const D=document,FIVE=['#7ea6ff','#b79bff','#ff5a4a','#ff8a3a','#ffc54d'],INK='#1a1c23';
const narrow=()=>innerWidth<768,clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v));
/* ------------------------------------------------ the sheets (img/g1 to g8): loaded a good while before you get there */
const pics=new Map,sheet=n=>pic(`img/g${n}-${narrow()?'p':'d'}.webp`),pic=f=>{let o=pics.get(f);if(!o){const im=new Image;o={im,ok:false};im.decoding='async';o.go=new Promise(r=>{im.onload=()=>{o.ok=true;r(o)};im.onerror=()=>r(o)});im.src=f;pics.set(f,o)}return o};
const see=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;see.unobserve(e.target);e.target.classList.add('on')}),{rootMargin:'170% 0px'});
const lay=v=>v.querySelectorAll('.gr:not(.on)').forEach(e=>see.observe(e));
/* a sheet as something to draw with, lying exactly where the section will have it. k: how many dots for every px, top: where the section begins in the drawing */
const ink=(x,n,w,top)=>{const o=sheet(n);if(!o.ok)return null;const p=x.createPattern(o.im,'repeat'),k=w/o.im.naturalWidth;try{p.setTransform(new DOMMatrix([k,0,0,k,0,top]))}catch(e){return null}return p};
/* ------------------------------------------------ chance that is the same every time you ask */
const dice=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const hash=(x,y,s)=>{let h=Math.imul(x,374761393)+Math.imul(y,668265263)+Math.imul(s,982451653)|0;h=Math.imul(h^h>>>13,1274126177);return((h^h>>>16)>>>0)/4294967296};
const cloud=(x,y,s)=>{const i=Math.floor(x),j=Math.floor(y),u=x-i,v=y-j,a=u*u*(3-2*u),b=v*v*(3-2*v),h=(p,q)=>hash(i+p,j+q,s);return(h(0,0)*(1-a)+h(1,0)*a)*(1-b)+(h(0,1)*(1-a)+h(1,1)*a)*b};
/* ------------------------------------------------ squares. Big ones, halves, quarters, and pairs; each has its own moment. First a sign, then an outline, then a flash or a smaller square, then the next room
   kind: rise (from below, in tongues) · roll (columns, each as long as it likes) · print (line by line, like a printer) · side (from the right) */
const squares=(cv,{n:room,kind='rise',seed=1,line=INK})=>{
  const x=cv.getContext('2d');let W=0,H=0,s=1,q=1,n=0,m=0,L=[],own,occ,pat=null,beat=0,tick=0,near=false;
  const build=()=>{W=cv.parentNode.clientWidth;H=Math.round(innerHeight*(narrow()?1.02:1.0));s=Math.min(2,devicePixelRatio||1);const big=narrow()?15:Math.round(W/40);q=Math.ceil(W*s/(big*4));n=big*4;m=Math.ceil(H*s/q/4)*4;
    cv.width=n*q;cv.height=m*q;cv.style.width=n*q/s+'px';cv.style.height=m*q/s+'px';own=new Int32Array(n*m).fill(-1);occ=new Uint8Array((n+2)*(m+2));L=[];pat=null;
    const r=dice(seed*7919),N=n/4,M=m/4,used=new Uint8Array(N*M);
    const add=(a,b,w,h)=>{const cx=(a+w/2)/n,up=1-(b+h/2)/m,g=cloud(cx*(kind==='rise'?4.2:2.5)*n/60+7,up*3.1+3,seed),f=r();let t;
      if(kind==='roll')t=up*.90+.46*(cloud(Math.floor((a+.5)/4)*.62+5,1.5,seed+3)-.5)+.16*(hash(a>>2,3,seed)-.5)+.08*f;
      else if(kind==='print')t=(Math.floor(up*M)+(Math.floor(up*M)%2?cx:1-cx)*.9)/M*.95+.02+.11*(f-.5);
      else if(kind==='side')t=up*.74+.26*(.6-cx)+.34*(g-.5)+.12*(f-.5);
      else t=up*.95+.40*(g-.5)+.14*(f-.5);
      if(w*h<16)t-=.035*(16/(w*h))**.5;const k=L.length;L.push({a,b,w,h,t,r:r(),z:r(),c:FIVE[r()*5|0],st:0,sig:-1,j:0,jt:r()*9});for(let v=0;v<h;v++)for(let u=0;u<w;u++)own[(b+v)*n+a+u]=k};
    for(let j=0;j<M;j++)for(let i=0;i<N;i++){if(used[j*N+i])continue;const up=1-j/M,p=r(),a=i*4,b=j*4,free=(u,v)=>i+u<N&&j+v<M&&!used[(j+v)*N+i+u];
      const take=(u,v)=>{for(let y=0;y<v;y++)for(let z=0;z<u;z++)used[(j+y)*N+i+z]=1;add(a,b,u*4,v*4)};
      if(kind==='roll'){const len=1+(r()*3|0);let v=1;while(v<len&&free(0,v))v++;if(p<.62){take(1,v);continue}}
      else if(p<.10+.10*(1-up)&&free(1,0)&&free(0,1)&&free(1,1)){take(2,2);continue}else if(p<.24&&free(1,0)){take(2,1);continue}else if(p<.33&&free(0,1)){take(1,2);continue}
      if(r()>.30+.45*up){take(1,1);continue}used[j*N+i]=1;for(let v=0;v<2;v++)for(let u=0;u<2;u++){const c=a+u*2,d=b+v*2;if(r()<.20+.30*up)for(let y=0;y<2;y++)for(let z=0;z<2;z++)add(c+z,d+y,1,1);else add(c,d,2,2)}}};
  const sign=(p,k,cx,cy,r)=>{const t=Math.max(1,Math.round(s*1.1)),R=Math.max(t,Math.round(r));if(k<.24){p.rect(cx-R,cy-t/2,2*R,t);p.rect(cx-t/2,cy-R,t,2*R)}else if(k<.42)p.rect(cx-R,cy-t/2,2*R,t);else if(k<.58){p.rect(cx-R,cy-t*1.6,2*R,t);p.rect(cx-R,cy+t*.6,2*R,t)}else if(k<.78)p.rect(cx-t,cy-t,2*t,2*t);else{p.rect(cx-R,cy-R,2*R,t);p.rect(cx-R,cy+R-t,2*R,t);p.rect(cx-R,cy-R,t,2*R);p.rect(cx+R-t,cy-R,t,2*R)}};
  /* p: how far the next room has come, 0 (not in sight) to 1 (its beginning is at the top of the window). The front climbs half as fast again as the page, so it is with you for a whole screen. dt: the front never stands quite still while you look at it */
  const draw=(p,dt)=>{if(!L.length)build();if(!pat){pat=ink(x,room,cv.width,cv.height-s);if(!pat){sheet(room);return}for(const o of L)o.sig=-1}
    tick+=dt;const P=p*.86-.02,N=n+2;let any=false;
    for(const o of L){let f=(P-o.t)/.105;if(f>-3&&f<3.4){if(tick>o.jt){o.jt=tick+90+o.r*380;o.j=Math.random()-.5}f+=o.j*(f<0?1.0:.55)}
      /* some open up once more before they close for good */
      const hole=o.z>.84&&f>.9&&f<1.9,st=f>=0?hole?(o.r<.5?2:4):6:f>-.34?o.r<.13?5:o.r<.55?4:3:f>-.9?o.z<.62?3:2:f>-1.8?o.r<.66?1:0:f>-2.7&&o.r<.16?1:0;
      if(st!==o.st){if((st===6)!==(o.st===6)){const v=st===6?1:0;for(let y=0;y<o.h;y++)for(let z=0;z<o.w;z++)occ[(o.b+y+1)*N+o.a+z+1]=v}o.st=st;any=true}}
    for(let i=0;i<N;i++)occ[(m+1)*N+i]=1;
    if(!any&&L[0].sig>=0)return;
    const full=new Path2D,thin=new Path2D,tiny=new Path2D,col={};let some=false;const r0=Math.max(2,Math.round(q*.72));
    for(const o of L){const a=o.a+1,b=o.b+1,c=a+o.w-1,d=b+o.h-1,l=occ[b*N+a-1],l2=occ[d*N+a-1],t=occ[(b-1)*N+a],t2=occ[(b-1)*N+c],R=occ[b*N+c+1],R2=occ[d*N+c+1],u=occ[(d+1)*N+a],u2=occ[(d+1)*N+c];
      const on=o.st===6,k=on?[!l&&!t,!t2&&!R,!R2&&!u2,!u&&!l2]:[l&&t,t2&&R,R2&&u2,u&&l2],sig=o.st<<4|k.reduce((v,e,i)=>v|(e?1<<i:0),0);if(sig===o.sig)continue;o.sig=sig;some=true;
      const X=o.a*q,Y=o.b*q,w=o.w*q,h=o.h*q,r=Math.min(r0,Math.round(Math.min(w,h)*.30));x.clearRect(X,Y,w,h);
      if(on){const c0=k[0]?r:0,c1=k[1]?r:0,c2=k[2]?r:0,c3=k[3]?r:0;if(!(c0+c1+c2+c3)){full.rect(X,Y,w,h);continue}full.moveTo(X+c0,Y);full.lineTo(X+w-c1,Y);if(c1)full.arc(X+w-r,Y+r,r,-Math.PI/2,0);full.lineTo(X+w,Y+h-c2);if(c2)full.arc(X+w-r,Y+h-r,r,0,Math.PI/2);full.lineTo(X+c3,Y+h);if(c3)full.arc(X+r,Y+h-r,r,Math.PI/2,Math.PI);full.lineTo(X,Y+c0);if(c0)full.arc(X+r,Y+r,r,Math.PI,Math.PI*1.5);full.closePath();continue}
      if(k[0]){full.moveTo(X,Y);full.lineTo(X+r,Y);full.arc(X+r,Y+r,r,-Math.PI/2,-Math.PI,true);full.closePath()}if(k[1]){full.moveTo(X+w,Y);full.lineTo(X+w,Y+r);full.arc(X+w-r,Y+r,r,0,-Math.PI/2,true);full.closePath()}
      if(k[2]){full.moveTo(X+w,Y+h);full.lineTo(X+w-r,Y+h);full.arc(X+w-r,Y+h-r,r,Math.PI/2,0,true);full.closePath()}if(k[3]){full.moveTo(X,Y+h);full.lineTo(X,Y+h-r);full.arc(X+r,Y+h-r,r,Math.PI,Math.PI/2,true);full.closePath()}
      const e=Math.max(1,Math.round(s));
      if(o.st===1){const z=o.w>=4?2:1,v=o.h>=4?2:1,g=Math.min(w/z,h/v);for(let i=0;i<z;i++)for(let j=0;j<v;j++)sign(tiny,o.r*1.52%1,X+(i+.5)*w/z,Y+(j+.5)*h/v,Math.min(g*.20,4*s))}
      else if(o.st===2){const i=Math.round(Math.min(w,h)*.10);tiny.rect(X+i,Y+i,w-2*i,e);tiny.rect(X+i,Y+h-i-e,w-2*i,e);tiny.rect(X+i,Y+i,e,h-2*i);tiny.rect(X+w-i-e,Y+i,e,h-2*i)}
      else if(o.st===3){const i=Math.round(Math.min(w,h)*.32);full.rect(X+i,Y+i,w-2*i,h-2*i)}
      else if(o.st===4){const i=Math.round(Math.min(w,h)*.13);full.rect(X+i,Y+i,w-2*i,h-2*i)}
      else if(o.st===5)(col[o.c]=col[o.c]||new Path2D).rect(X,Y,w,h)}
    if(!some)return;x.fillStyle=pat;x.fill(full);x.fillStyle=line;x.fill(tiny);for(const c in col){x.fillStyle=c;x.fill(col[c])}};
  return{cv,build,draw,room,reset(){L=[];cv.width=cv.height=1},get count(){return L.length}}};
return{sheet,pic,lay,ink,squares,cloud,hash,dice,FIVE}})();
