/* All movement on the page. No library.
   Every time, distance and curve below was read from the reference one frame at a time. */
(()=>{'use strict';
const D=document,R=D.documentElement,$=(s,r=D)=>r.querySelector(s),$$=(s,r=D)=>[...r.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,mouse=matchMedia('(hover:hover) and (pointer:fine)').matches;
const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),mix=(a,b,t)=>a+(b-a)*t,css=(n,e=R)=>getComputedStyle(e).getPropertyValue(n).trim();
if(!calm)R.classList.add('js');

/* ---------------------------------------------------------------- tools */
/* one clock for everything that is drawn */
const jobs=new Set;let raf=0,last=0;
const loop=n=>{const dt=clamp(n-last,0,50);last=n;for(const f of[...jobs])if(jobs.has(f)&&f(dt)===false)jobs.delete(f);raf=jobs.size?requestAnimationFrame(loop):0};
const job=f=>{jobs.add(f);if(!raf){last=performance.now();raf=requestAnimationFrame(loop)}return()=>jobs.delete(f)};
const bez=(a,b,c,d)=>x=>{if(x<=0)return 0;if(x>=1)return 1;let l=0,h=1,t=x;for(let i=0;i<20;i++){3*(1-t)*(1-t)*t*a+3*(1-t)*t*t*c+t*t*t<x?l=t:h=t;t=(l+h)/2}return 3*(1-t)*(1-t)*t*b+3*(1-t)*t*t*d+t*t*t};
const pull=bez(.45,0,.2,1),EXPO='cubic-bezier(.16,1,.3,1)',SOFT='cubic-bezier(.234,.884,.418,1.028)';
/* chance that gives the same answer every time, and a soft landscape made of it */
const dice=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const hills=s=>{const r=dice(s),g=Float32Array.from({length:4096},r),at=(x,y)=>g[(x&63)+((y&63)<<6)];return(x,y)=>{const i=Math.floor(x),j=Math.floor(y);let u=x-i,v=y-j;u*=u*(3-2*u);v*=v*(3-2*v);return mix(mix(at(i,j),at(i+1,j),u),mix(at(i,j+1),at(i+1,j+1),u),v)}};
/* everybody gets a turn: sort by a value, then spread the turns evenly from 0 to 1 */
const turns=v=>{const t=new Float32Array(v.length);[...v.keys()].sort((a,b)=>v[a]-v[b]).forEach((k,i)=>t[k]=i/(v.length-1||1));return t};
const S=26,dpr=()=>Math.min(3,devicePixelRatio||1);          /* S: the size of a square, everywhere */
let vh=innerHeight,vw=innerWidth;

/* ---------------------------------------------------------------- text under bars */
const clean=e=>$$(':scope>.bar',e).forEach(b=>b.remove());
const lines=e=>{const o=e.getBoundingClientRect(),h=parseFloat(getComputedStyle(e).lineHeight),L=[],r=D.createRange(),w=D.createTreeWalker(e,4);
  while(w.nextNode()){r.selectNodeContents(w.currentNode);for(const q of r.getClientRects()){const l=L.find(x=>Math.abs(x.t-q.top)<6);if(l){l.r=Math.max(l.r,q.right);l.l=Math.min(l.l,q.left)}else L.push({t:q.top,b:q.bottom,l:q.left,r:q.right})}}
  return L.map(l=>{const t=h||l.b-l.t;return`left:${l.l-o.left}px;top:${(l.t+l.b)/2-t/2-o.top}px;width:${l.r-l.l+2}px;height:${t+.5}px`})};
/* one text or a whole page of them: first read everything, then write everything, so the phone lays the page out once and not once per line */
const bars=E=>{E=E.forEach?E:[E];E.forEach(clean);const R=E.map(lines);E.forEach((e,k)=>R[k].forEach((c,i)=>{const b=D.createElement('span');b.className='bar';b.style.cssText=c+`;--n:${i}`;e.append(b)}))};
const wipe=e=>{e.classList.add('go','ok');const n=$$(':scope>.bar',e).length;setTimeout(()=>{clean(e);e.classList.remove('go')},640+n*90)};

/* ---------------------------------------------------------------- letters that search for the right sign */
const SIGNS='01/#%&+=<>X$';
const search=(set,text,{gap=95,wait=0}={})=>{let t=-wait,next=0,tail='';return job(dt=>{t+=dt;if(t<0)return;const k=Math.floor(t/gap);if(k>=text.length){set(text,'');return false}
  if(t>=next||tail.length!==text.length-k){if(t>=next){next=t+52;tail=Array.from(text.slice(k),c=>c===' '?' ':SIGNS[Math.random()*SIGNS.length|0]).join('')}else tail=tail.slice(-(text.length-k))}set(text.slice(0,k),tail)})};

/* ---------------------------------------------------------------- numbers: digits roll, and make room for themselves */
const digits=(e,wait)=>{const s=e.dataset.dg,kids=[];e.textContent='';[...s].forEach(c=>{const b=D.createElement('span');b.textContent=c;e.append(b);kids.push([b,c])});const w=kids.map(k=>k[0].getBoundingClientRect().width);let k=0;
  kids.forEach(([b,c],i)=>{const d=wait+k*40,o={delay:d,fill:'both'};if(/\d/.test(c)){const first=k===0,to=c==='0'&&!first?10:+c;b.innerHTML='<span class="r">'+Array.from({length:12},(_,j)=>`<i>${j%10}</i>`).join('')+'</span>';b.style.width=w[i]+'px';
      b.firstChild.animate([{transform:`translateY(${first?0:.9}em)`},{transform:`translateY(${-to*.9}em)`}],{...o,duration:1000,easing:SOFT});if(!first)b.animate([{width:'0px'},{width:w[i]+'px'}],{...o,duration:500,easing:'cubic-bezier(.206,.563,.389,1)'});k++}
    else if(c!=='+'){b.style.lineHeight='.9em';b.animate([{width:'0px',opacity:0},{width:w[i]+'px',opacity:1}],{...o,duration:500,easing:'cubic-bezier(.206,.563,.389,1)'})}else b.style.lineHeight='.9em'})};

/* ---------------------------------------------------------------- the big name comes out from under squares */
const wide=w=>{const b=$('b',w),s=parseFloat(getComputedStyle(w).fontSize),k=b?b.getBoundingClientRect().width/s+.075:0;if(k>1)w.style.fontSize=(w.clientWidth/k).toFixed(2)+'px'};
const cover=(w,play)=>{const c=$('canvas',w),x=c.getContext('2d'),r=c.getBoundingClientRect(),n=Math.max(4,Math.round(r.width/S)),m=Math.max(2,Math.round(r.height/(r.width/n)));if(!r.width)return;c.width=Math.round(r.width*dpr());c.height=Math.round(r.height*dpr());const g=dice(77),f=hills(9),v=[];for(let j=0;j<m;j++)for(let i=0;i<n;i++)v.push(i/n*.5+g()*.5+f(i/2.5,j/2.5)*.35);const t=turns(v);let k=0;
  const put=()=>{x.clearRect(0,0,c.width,c.height);x.fillStyle=css('--ink');for(let j=0,q=0;j<m;j++)for(let i=0;i<n;i++,q++){const a=(k-t[q]*.84)/.16;if(a>=1)continue;const x0=Math.round(i*c.width/n),y0=Math.round(j*c.height/m);x.globalAlpha=a>0?.5:1;x.fillRect(x0,y0,Math.round((i+1)*c.width/n)-x0,Math.round((j+1)*c.height/m)-y0)}};put();if(play)job(dt=>{k+=dt/900;put();if(k>=1)return false})};

/* ---------------------------------------------------------------- things start when they come into view */
const io=new IntersectionObserver(es=>es.forEach(x=>{if(!x.isIntersecting)return;const e=x.target;io.unobserve(e);
  if(e.dataset.t!=null)wipe(e);else if(e.dataset.dg)digits(e,[...e.closest('ul,.two').children].indexOf(e.closest('li,.two>div'))*100);else if(e.matches('.wm'))cover(e,true);else if(e.matches('.stp'))$$('.pic',e).forEach(p=>p.classList.add('go'));else e.classList.add('go')}),{rootMargin:'0px 0px -12% 0px'});
const arm=v=>{if(calm)return;const E=$$('[data-t]:not(.sub)',v);E.forEach(e=>e.classList.remove('ok','go'));bars(E);E.forEach(e=>io.observe(e));
  $$('.stp,.pic:not(.stp .pic):not(.stay),.rw li,[data-dg]',v).forEach(e=>{if(e.dataset.dg)e.textContent='0'+(e.dataset.dg.endsWith('+')?'+':'');e.classList.remove('go');io.observe(e)});$$('.wm',v).forEach(e=>{wide(e);cover(e);io.observe(e)})};

/* ---------------------------------------------------------------- fills: in from the side you enter, out on the side you leave */
const side=(e,b)=>{const r=b.getBoundingClientRect();return e.clientY<r.top+r.height/2?-1:1};
const fill=(b,f,on,s)=>{if(on){f.style.transition='none';f.style.transform=`translateY(${s*102}%)`;f.offsetWidth;f.style.transition='';f.style.transform='none'}else f.style.transform=`translateY(${s*102}%)`;b.classList.toggle('hot',on)};
const feel=v=>$$('[data-f]',v).forEach(b=>{const f=$('.fx',b),hd=b.closest('.hd');if(!f)return;
  b.addEventListener('pointerenter',e=>{if(e.pointerType!=='touch'&&!mouse)return;fill(b,f,true,e.pointerType==='touch'?1:side(e,b));if(hd)hd.classList.add(b.classList.contains('ct')?'a2':'a1')});
  b.addEventListener('pointerleave',e=>{const t=e.pointerType==='touch';if(!t&&!mouse)return;setTimeout(()=>fill(b,f,false,t?-1:side(e,b)),t?220:0);if(hd)hd.classList.remove('a1','a2')});
  b.addEventListener('focus',()=>b.matches(':focus-visible')&&fill(b,f,true,1));b.addEventListener('blur',()=>b.classList.contains('hot')&&fill(b,f,false,1))});

/* ---------------------------------------------------------------- pictures turn into squares under the mouse or the finger */
const shrink=(art,n,m,ratio)=>new Promise(ok=>{const im=new Image,put=()=>{const big=D.createElement('canvas');big.width=n*8;big.height=m*8;const x=big.getContext('2d'),iw=im.naturalWidth||1,ih=im.naturalHeight||1,k=Math.max(big.width/iw,big.height/ih);x.drawImage(im,(big.width-iw*k)/2,(big.height-ih*k)/2,iw*k,ih*k);const c=D.createElement('canvas');c.width=n;c.height=m;const y=c.getContext('2d');y.imageSmoothingQuality='high';y.drawImage(big,0,0,n,m);ok(c)};im.onload=put;im.onerror=()=>ok(null);
  if(art.tagName==='IMG')im.src=art.currentSrc||art.src;else{const c=art.cloneNode(true),b=art.viewBox.baseVal;c.setAttribute('width',b.width);c.setAttribute('height',b.height);im.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(new XMLSerializer().serializeToString(c))}});
/* a little lighter, a little darker: so you see the squares on a flat colour too */
const grain=c=>{const x=c.getContext('2d');for(let j=0;j<c.height;j++)for(let i=0;i<c.width;i++){const r=Math.random();x.fillStyle=r<.5?`rgba(255,255,255,${r*.3})`:`rgba(0,0,0,${(r-.5)*.16})`;x.fillRect(i,j,1,1)}};
const mosaic=(box,size=30)=>{const c=$('canvas',box),x=c.getContext('2d'),on=new Map;let n,m,tiny,busy=false,luck;
  const ready=async()=>{const r=box.getBoundingClientRect();n=Math.max(4,Math.round(r.width/size));m=Math.max(3,Math.round(r.height/(r.width/n)));c.width=Math.round(r.width*dpr());c.height=Math.round(r.height*dpr());tiny=await shrink($('.in>*',box),n,m);luck=dice(n*m);if(tiny)grain(tiny)};
  const cell=(q,a)=>{const i=q%n,j=q/n|0,x0=Math.round(i*c.width/n),y0=Math.round(j*c.height/m);x.globalAlpha=a;x.drawImage(tiny,i,j,1,1,x0,y0,Math.round((i+1)*c.width/n)-x0,Math.round((j+1)*c.height/m)-y0)};
  const tick=dt=>{x.clearRect(0,0,c.width,c.height);x.imageSmoothingEnabled=false;for(const[q,s]of on){s.life-=dt;s.a=s.life>0?Math.min(1,s.a+dt/110):s.a-dt/380;if(s.a<=0){on.delete(q);continue}cell(q,s.a)}if(!on.size){busy=false;return false}};
  const at=async e=>{if(!tiny){await ready();if(!tiny)return}const r=box.getBoundingClientRect(),u=(e.clientX-r.left)/r.width*n,v=(e.clientY-r.top)/r.height*m;
    for(let j=Math.max(0,Math.floor(v-3));j<=Math.min(m-1,v+3);j++)for(let i=Math.max(0,Math.floor(u-3));i<=Math.min(n-1,u+3);i++){const d=Math.hypot(i+.5-u,j+.5-v);if(d<1.5||luck()<.62-d*.17){const q=j*n+i,s=on.get(q);s?s.life=420+luck()*420:on.set(q,{a:0,life:420+luck()*420})}}
    if(on.size&&!busy){busy=true;job(tick)}};
  box.addEventListener('pointermove',at);box.addEventListener('pointerdown',at);addEventListener('resize',()=>tiny=null);
  /* change the picture itself, square by square */
  return async art=>{if(busy)return;busy=true;const r=box.getBoundingClientRect();await ready();const next=await shrink(art,n,m);if(!next){busy=false;return}grain(next);tiny=next;const t=turns(Array.from({length:n*m},Math.random));let k=0,done=false;
    job(dt=>{k+=dt/420;x.clearRect(0,0,c.width,c.height);x.imageSmoothingEnabled=false;if(k>=1&&!done){done=true;$('.in',box).replaceChildren(art)}for(let q=0;q<n*m;q++){const a=k<1?clamp((k-t[q]*.8)/.2):1-clamp((k-1-t[q]*.8)/.2);if(a>0)cell(q,a)}if(k>=2){busy=false;return false}})}};
const see=(p,on)=>{if(p.classList.contains('see')===on)return;p.classList.toggle('see',on);if(on)$$('.tag',p).forEach(t=>search((a,b)=>t.textContent=a+b,t.dataset.w,{wait:230,gap:70}))};

/* ---------------------------------------------------------------- squares between two sections: each one has its own moment */
const edges=$$('.edge').map((c,k)=>({c,k,x:c.getContext('2d'),from:css(c.dataset.from),to:css(c.dataset.to),p:-1,q:0}));
const FADE=.061;   /* how long one square takes, as a part of the whole way: always about 7 in 100 are changing */
/* every row has its own stretch of the way, and inside it every square decides alone: the lowest start first, the top row lets go early too, so loose squares stay floating in the middle */
const edgeSize=e=>{const r=e.c.getBoundingClientRect(),w=Math.round(r.width*dpr()),h=Math.round(r.height*dpr());if(!w||e.c.width===w&&e.c.height===h&&e.turn)return;e.c.width=w;e.c.height=h;e.n=Math.round(r.width/S);e.m=Math.round(r.height/S);const g=dice(e.k*977+4927),v=[];for(let j=0;j<e.m;j++){const p=(e.m-1-j)/(e.m-1),lo=.03+.49*p**1.35,hi=.7+.48*(1-(1-p)**2.2);for(let i=0;i<e.n;i++)v.push(lo+(hi-lo)*g()**(1.95-1.25*p))}e.turn=turns(v);e.glow=v.map(()=>g()<.11?g()*5|0:-1);e.p=-1};
const GLOW=['#ff8d6a','#f0d95c','#a5d0ff','#a4e2b4','#ffb5d8'];
const edgeDraw=e=>{const{c,x,n,m}=e,w=c.width,h=c.height;x.globalAlpha=1;x.fillStyle=e.from;x.fillRect(0,0,w,h);x.fillStyle=e.to;for(let j=0,q=0;j<m;j++){const y0=Math.round(j*h/m),y1=Math.round((j+1)*h/m);for(let i=0;i<n;i++,q++){const a=(e.p-e.turn[q]*(1-FADE))/FADE;if(a<=0)continue;const x0=Math.round(i*w/n),x1=Math.round((i+1)*w/n),col=e.glow[q];if(col>=0&&a<1.5){x.fillStyle=GLOW[col];x.globalAlpha=Math.min(1,a/.3);x.fillRect(x0,y0,x1-x0,y1-y0);x.fillStyle=e.to;if(a>1.25){x.globalAlpha=(a-1.25)/.25;x.fillRect(x0,y0,x1-x0,y1-y0)}}else{x.globalAlpha=a<1?a:1;x.fillRect(x0,y0,x1-x0,y1-y0)}}}};
let edgeOn=false;
const edgeTick=dt=>{let more=false;for(const e of edges){if(!e.near)continue;const d=e.q-e.p;if(e.p<0||Math.abs(d)<.0006){if(e.p!==e.q){e.p=e.q;edgeDraw(e)}continue}e.p+=d*(1-Math.exp(-dt/52));edgeDraw(e);more=true}if(!more){edgeOn=false;return false}};
const edgeAim=()=>{for(const e of edges){const r=e.c.getBoundingClientRect();e.near=r.height>0&&r.bottom>-60&&r.top<innerHeight+60;if(!e.near){if(r.height)e.p=-1;continue}edgeSize(e);e.q=calm?.5:clamp(((vh-r.top)/vh-.02)/1.2)}if(!edgeOn&&edges.some(e=>e.near&&e.p!==e.q)){edgeOn=true;job(edgeTick)}};

/* ---------------------------------------------------------------- living squares inside a coloured row */
const rows=$$('.rw li').map((li,k)=>{const c=$('.px',li),x=c.getContext('2d'),b=$('.tb',li),f=$('.f',li),pn=$('.pn>div',li),o={li,b,f,k};let n,m,lv,tn,tone,t=0,live=false;const lit=new Map;
  const hex=h=>h.match(/\w\w/g).map(v=>parseInt(v,16)),A=hex(css('--c',li)),B=hex(css('--p',li));
  const build=()=>{const w=li.clientWidth,h=b.offsetHeight+pn.scrollHeight;c.style.height=h+'px';c.width=Math.round(w*dpr());c.height=Math.round(h*dpr());n=Math.round(w/S);m=Math.max(1,Math.round(h/(w/n)));const g=dice(k*71+13),f1=hills(k*19+3),f2=hills(k*23+8),e0=w<768?.56:.5,v=[];lv=[];
    for(let j=0;j<m;j++)for(let i=0;i<n;i++){const u=(i+.5)/n;let L=(u-e0+(f1(i/6,j/5)-.5)*.5+(f2(i/2.1,j/2)-.5)*.2)/.34;L=clamp(L);if(g()<.07)L*=.45;lv.push(Math.round(L*6)/6);v.push((1-u)*.6+g()*.4)}tn=turns(v);tone=Array.from({length:7},(_,i)=>`rgb(${A.map((a,q)=>Math.round(mix(a,B[q],i/6)))})`)};
  const paint=dt=>{t+=dt;const w=c.width,h=c.height;x.clearRect(0,0,w,h);let more=t<620;for(let j=0,q=0;j<m;j++){const y0=Math.round(j*h/m),y1=Math.round((j+1)*h/m);for(let i=0;i<n;i++,q++){const age=t-tn[q]*360;let z=age<0?0:lv[q];if(age>=0&&age<240&&z>0)z=mix(Math.min(1,z+.5),z,age/240);const s=lit.get(q);if(z<=0&&!s)continue;const x0=Math.round(i*w/n),x1=Math.round((i+1)*w/n);if(z>0){x.globalAlpha=1;x.fillStyle=tone[Math.round(z*6)];x.fillRect(x0,y0,x1-x0,y1-y0)}
      if(s){s.life-=dt;s.a=s.life>0?Math.min(s.top,s.a+dt/90):s.a-dt/900;if(s.a<=0)lit.delete(q);else{x.globalAlpha=s.a;x.fillStyle='#fff';x.fillRect(x0,y0,x1-x0,y1-y0)}more=true}}}if(!more){live=false;return false}};
  const wake=()=>{if(!live){live=true;job(paint)}};
  const touch=e=>{if(!li.classList.contains('open')||!n)return;const r=c.getBoundingClientRect(),u=Math.floor((e.clientX-r.left)/r.width*n),v=Math.floor((e.clientY-r.top)/r.height*m);for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){const a=u+i,d=v+j;if(a<0||d<0||a>=n||d>=m||Math.random()<.35&&(i||j))continue;const q=d*n+a,top=i||j?.12+Math.random()*.25:.5,s=lit.get(q);s?(s.life=200,s.top=Math.max(s.top,top)):lit.set(q,{a:0,top,life:200})}wake()};
  li.addEventListener('pointermove',touch);li.addEventListener('pointerdown',touch);
  o.show=()=>{build();t=calm?9999:0;lit.clear();wake()};
  if(mouse){b.addEventListener('pointerenter',e=>li.classList.contains('open')||fill(li,f,true,side(e,b)));b.addEventListener('pointerleave',e=>li.classList.contains('open')||fill(li,f,false,side(e,b)))}
  b.addEventListener('click',()=>{const on=!li.classList.contains('open'),keep=li.getBoundingClientRect().top;for(const r of rows)if(r!==o&&r.li.classList.contains('open')){r.li.classList.remove('open');r.b.setAttribute('aria-expanded',false);fill(r.li,r.f,false,1)}
    li.classList.toggle('open',on);b.setAttribute('aria-expanded',on);if(on){if(!li.classList.contains('hot'))fill(li,f,true,1);o.show()}else if(!mouse)fill(li,f,false,1);
    /* the row you touch stays where it is, also when one above it closes */
    let s=0;job(dt=>{s+=dt;const d=li.getBoundingClientRect().top-keep;if(Math.abs(d)>.4)scrollBy(0,d);if(s>330)return false})});
  return o});

/* ---------------------------------------------------------------- menu: the bar drops, the panel is pulled out, the words arrive */
const M=$('#menu'),tg=$('.tg',M),face=$('.face',M),bk=$$('.bk',M),word=$('.vt span',M);
let mh=480,small=false,isOpen=false,sq=0,un=0,since=0,barOn=false;
/* sq is the time in a little film of 500 ms: the bar shoots up, the stripes crash into each other and get squeezed. It runs both ways. */
const crash=t=>{const q=[clamp((t-18)/290)**4,clamp((t-206)/123)**1.2,clamp((t-236)/115),1-(1-clamp((t-259)/130))**1.6,1-(1-clamp((t-277)/207))**2.6],e=[mix(mh,52,q[0])];q.forEach((v,i)=>e.push(e[i]+44-38*v));return e};
const barDraw=()=>{let e=crash(sq);if(un>0){const u=pull(un);e=e.map((v,i)=>mix(v,mh+44*i,u))}face.style.transform=`scaleY(${(e[0]+.6)/mh})`;bk.forEach((b,i)=>b.style.transform=`translateY(${e[i]}px) scaleY(${(e[i+1]-e[i]+(i<4?.6:0))/44})`);M.classList.toggle('sm',sq>30)};
const barTick=dt=>{if(isOpen){if(sq>0)un=Math.min(1,un+dt/200)}else if(since>0)since-=dt;else if(un>0)un=small?Math.max(0,un-dt/200):(sq=0,0);else sq=clamp(sq+(small?dt:-dt),0,500);barDraw();if(isOpen?un>=1||sq<=0:since<=0&&un<=0&&sq===(small?500:0)){barOn=false;return false}};
const barGo=()=>{if(calm){sq=small?500:0;un=isOpen?1:0;barDraw();return}if(!barOn){barOn=true;job(barTick)}};
const fit=()=>{const s=scrollY>40||vw<768;if(s!==small){small=s;if(!isOpen)barGo()}};
const open=o=>{if(o===isOpen)return;isOpen=o;if(o){M.style.setProperty('--wait',(sq>0&&un<1?200*(1-un):0)+'ms');bk.forEach(b=>{const i=b.firstElementChild;i.style.transition='none';i.style.transform=''})}else since=372;M.classList.toggle('op',o);tg.setAttribute('aria-expanded',o);tg.setAttribute('aria-label',o?'Close menu':'Open menu');barGo()};
const barSize=()=>{mh=face.offsetHeight;barDraw()};
tg.addEventListener('click',()=>open(!isOpen));[face,...bk].forEach(e=>e.addEventListener('click',()=>open(!isOpen)));
addEventListener('keydown',e=>{if(e.key==='Escape'&&isOpen){open(false);tg.focus()}});D.addEventListener('pointerdown',e=>{if(isOpen&&!M.contains(e.target))open(false)});
if(mouse)[['pointerenter',true],['pointerleave',false]].forEach(([t,on])=>M.addEventListener(t,e=>{if(isOpen)return;const r=bk[0].getBoundingClientRect(),s=e.clientY<r.top+20?-1:1;bk.forEach((b,i)=>{const f=b.firstElementChild;f.style.transitionDelay=(s<0?i:4-i)*50+'ms';if(on){f.style.transition='none';f.style.transform=`translateY(${s*102}%)`;f.offsetWidth;f.style.transition='';f.style.transitionDelay=(s<0?i:4-i)*50+'ms';f.style.transform='none'}else f.style.transform=`translateY(${s*102}%)`});if(on)search((a,b)=>word.textContent=a+b,'MENU',{gap:105})}));

/* ---------------------------------------------------------------- from page to page: the old one falls apart in squares, its picture flies along */
const views={home:$('#home'),p1:$('#p1'),p2:$('#p2')},veil=$('#veil'),vx=veil.getContext('2d');let here='home',homeY=0,busy=false;
const freeze=(v,y)=>{v.style.setProperty('--y',-y+'px');v.classList.add('fz')},thaw=v=>{v.classList.remove('fz','new');v.style.clipPath='';v.style.removeProperty('--y')};
/* a second copy of what is on the screen, and nothing more: for a jump inside the same page */
const double=v=>{const g=v.cloneNode(false),box=D.createElement('div'),o=$('.in0',v).getBoundingClientRect();g.removeAttribute('id');box.className='in0';g.append(box);
  for(const e of $$('.in0>*:not(main),.in0>main>*',v)){const r=e.getBoundingClientRect();if(r.bottom<-2||r.top>innerHeight+2)continue;const c=e.cloneNode(true),from=[e,...$$('canvas',e)],to=[c,...$$('canvas',c)];c.removeAttribute('id');$$('[id]',c).forEach(x=>x.removeAttribute('id'));
    from.forEach((k,i)=>{if(k.tagName==='CANVAS'&&k.width){to[i].width=k.width;to[i].height=k.height;to[i].getContext('2d').drawImage(k,0,0)}});c.style.cssText+=`;position:absolute;left:0;top:${r.top-o.top}px;width:${r.width}px;height:${r.height}px;margin:0`;box.append(c)}
  v.after(g);return g};
const grounds=v=>{const L=$$('.dark,.s8',v).map(e=>[e.getBoundingClientRect(),css('background-color',e)]).filter(x=>x[0].width>innerWidth*.9);return y=>(L.find(x=>x[0].top<=y&&x[0].bottom>y)||[0,css('--paper')])[1]};
const change=(name,{y=0,pic,land,wait=0,said}={})=>{if(busy)return;const old=views[here],to=views[name],y0=scrollY;if(here==='home'&&name!=='home')homeY=y0;
  const at=v=>{const top=typeof y==='function'?y(v):y;return clamp(top,0,Math.max(0,$('.in0',v).scrollHeight-innerHeight))};
  const after=()=>{here=name;D.title=to.dataset.t0;look();if(!said){try{history.pushState({p:name},'')}catch(e){}}const h=$('.h1',to);if(name!=='home'&&h)h.focus({preventScroll:true})};
  if(calm){old.hidden=true;to.hidden=false;$$('.wm',to).forEach(wide);scrollTo(0,at(to));after();return}
  busy=true;const sr=pic&&pic.getBoundingClientRect(),art=pic&&$('.in>*',pic).cloneNode(true);D.body.style.minHeight=D.body.scrollHeight+'px';
  const from=old===to?double(old):old;freeze(from,y0);to.hidden=false;freeze(to,0);to.classList.add('new');const Y=at(to);freeze(to,Y);if(name!=='home'&&old!==to)arm(to);
  /* the picture leaves its place, grows, and lands in the next page */
  const spot=land&&land(to),dr=spot&&spot.getBoundingClientRect();if(pic&&spot&&dr.top<innerHeight*1.2&&dr.bottom>-200){const f=D.createElement('div');f.className='fly';f.append(art);D.body.append(f);pic.style.visibility='hidden';spot.style.visibility='hidden';spot.classList.add('now','go');const box=r=>({left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px'});
    f.animate([box(sr),box(dr)],{duration:640,easing:EXPO,fill:'both'}).finished.then(()=>{spot.style.visibility='';pic.style.visibility='';f.remove();setTimeout(()=>spot.classList.remove('now'),60)})}
  const W=innerWidth,H=Math.max(innerHeight,veil.parentNode.clientHeight&&from.clientHeight),n=Math.round(W/(W<768?S:30)),s=W/n,m=Math.ceil(H/s),f1=hills(Math.random()*1e6|0),f2=hills(Math.random()*1e6|0),v=[];for(let j=0;j<m;j++)for(let i=0;i<n;i++)v.push(f1(i/6.5,j/6.5)+f2(i/2.6,j/2.6)*.28+Math.random()*.1);
  const t=turns(v),glow=v.map(()=>Math.random()<.07?GLOW[Math.random()*5|0]:0),k=Math.min(2,dpr()),ground=grounds(to),col=Array.from({length:m},(_,j)=>ground(j*s+s/2)),X=i=>Math.round(i*s*k)/k;veil.width=W*k;veil.height=H*k;veil.style.cssText=`display:block;width:${W}px;height:${H}px`;vx.setTransform(k,0,0,k,0,0);to.style.clipPath='path("M0 0")';let q=-wait/560;
  job(dt=>{q+=dt/560;if(q<0)return;vx.clearRect(0,0,W,H);let d='';for(let j=0,c=0;j<m;j++){let a=-1;const y0=X(j),y1=X(j+1);vx.fillStyle=col[j];vx.globalAlpha=.5;for(let i=0;i<=n;i++,c++){const z=i<n?(q-t[c]*.84)/.16:-1;if(z>=1){if(a<0)a=i}else{if(a>=0){d+=`M${X(a)} ${y0}H${X(i)}V${y1}H${X(a)}Z`;a=-1}if(z>0){if(glow[c]){vx.fillStyle=glow[c];vx.globalAlpha=1}vx.fillRect(X(i),y0,X(i+1)-X(i),y1-y0);if(glow[c]){vx.fillStyle=col[j];vx.globalAlpha=.5}}}}c--}
    to.style.clipPath=`path("${d||'M0 0'}")`;if(q>=1){if(from===old){old.hidden=true;thaw(old)}else from.remove();thaw(to);scrollTo(0,Y);D.body.style.minHeight='';veil.style.display='none';busy=false;after();return false}})};
const travel=(id,a)=>{const wait=isOpen?90:0;open(false);if(id==='back'){const p=$('.pj>.pic',views[here]),r=p.getBoundingClientRect(),n=here;change('home',{y:homeY,wait,pic:r.bottom>60&&r.top<innerHeight?p:null,land:v=>$(`[href="#${n}"] .pic`,v)});return}
  if(views[id]&&id!=='home'){if(id===here)return;const p=a&&$('.pic',a);change(id,{wait,pic:p,land:v=>$('.pj>.pic',v)});return}
  const inHome=id!=='end',name=inHome?'home':here,y=v=>{if(id==='home')return 0;const e=id==='end'?$('.s8',v):$('#'+id);return e.getBoundingClientRect().top-$('.in0',v).getBoundingClientRect().top};
  if(name===here){const top=y(views[here]);if(Math.abs(top-scrollY)<vh*1.4){scrollTo({top,behavior:calm?'auto':'smooth'});return}}change(name,{y,wait})};
D.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(!a||e.defaultPrevented||e.metaKey||e.ctrlKey)return;e.preventDefault();travel(a.getAttribute('href').slice(1),a)});
try{history.scrollRestoration='manual';history.replaceState({p:'home'},'')}catch(e){}
addEventListener('popstate',e=>{const p=e.state&&e.state.p||'home';if(p!==here&&views[p])change(p,{y:p==='home'?homeY:0,said:true})});

/* ---------------------------------------------------------------- a small tag that follows the mouse */
const tip=$('#tip');if(mouse&&!calm){const s=$('span',tip);let x=0,y=0,X=0,Y=0,on=false,w=0,W=38,run=false;const tick=dt=>{const k=1-Math.exp(-dt/85);x+=(X-x)*k;y+=(Y-y)*k;w+=((on?W:38)-w)*(1-Math.exp(-dt/110));tip.style.transform=`translate(${x+16}px,${y+14}px)`;tip.style.width=w+'px';if(!on&&Math.abs(w-38)<.5){run=false;return false}};
  D.addEventListener('pointermove',e=>{X=e.clientX;Y=e.clientY;const b=e.target.closest&&e.target.closest('[data-tip]');if(!!b!==on){on=!!b;tip.classList.toggle('on',on);if(on){s.textContent=b.dataset.tip;W=s.scrollWidth||s.offsetWidth;tip.style.width='auto';W=tip.offsetWidth;w=38;x=X;y=Y}}if(on&&!run){run=true;job(tick)}})}

/* ---------------------------------------------------------------- first screen: five words, a band in the menu walks along, then the name finds its letters */
const wipeBez=bez(.726,-.078,.272,1.075);
const grow=(e,wait)=>{bars(e);const L=$$(':scope>.bar',e),n=L.length,full=wait+80*(n-1)+400;L.forEach(b=>b.style.transform='scaleX(0)');let t=0,ok=false;job(dt=>{t+=dt;if(t>=full&&!ok){ok=true;e.classList.add('ok')}L.forEach((b,i)=>{const a=t<full?wipeBez((t-wait-80*i)/400):1-wipeBez((t-full-90*i)/600);b.style.transformOrigin=t<full?'0 50%':'100% 50%';b.style.transform=`scaleX(${a})`});if(t>full+90*n+600){L.forEach(b=>b.remove());return false}})};
const cyc=$('#cyc'),nav=$$('#home .nav a'),words=cyc.dataset.w.split(','),end=cyc.textContent,say=i=>{const a=nav[i],p=nav[i-1];if(p)fill(p,$('.fx',p),false,1);if(a)fill(a,$('.fx',a),true,-1);cyc.textContent=a?words[i]:end;cyc.style.color=a?css('--c',a):''};
if(!calm){say(0);$('.mk').classList.add('wait')}
const hero=()=>{const logo=$('#home .logo'),name=logo.textContent,mk=$('.mk');let t=0,i=0;
  job(dt=>{t+=dt;const k=Math.min(words.length,Math.floor((t+85)/385));if(k===i)return;i=k;say(k);if(k<words.length)return;
    mk.classList.remove('wait');search((a,b)=>{logo.textContent=a;if(b){const s=D.createElement('s');s.textContent=b;logo.append(s)}},name,{gap:66});grow($('.sub'),290);return false})};

/* ---------------------------------------------------------------- partners change places, one after the other */
const partners=()=>{const sl=$$('.s3>div'),all=$$('.s3 span').map(s=>s.innerHTML);let n=5;const swap=s=>{const o=s.lastElementChild,a=D.createElement('span'),q=n++%8;a.innerHTML=all[q%5].replace(/Partner \d/,'Partner '+(q+1));s.append(a);a.animate([{transform:'translateY(45px)',opacity:0},{transform:'none',opacity:1}],{duration:700,delay:340,easing:EXPO,fill:'backwards'});o.animate([{transform:'none',opacity:1},{transform:'translateY(-45px)',opacity:0}],{duration:700,easing:EXPO,fill:'forwards'}).finished.then(()=>o.remove())};
  const wave=()=>{if(here==='home'&&!busy){const r=sl[0].getBoundingClientRect();if(r.bottom>0&&r.top<innerHeight)sl.filter(s=>s.offsetWidth).forEach((s,i)=>setTimeout(()=>swap(s),i*367))}setTimeout(wave,4200)};setTimeout(wave,1600)};

/* ---------------------------------------------------------------- everything that listens to the scroll */
let was=0;const cards=$$('.card .pic');
const look=()=>{fit();edgeAim();if(!mouse&&!calm&&here==='home'){const y=scrollY,dir=y>=was?1:-1,mid=vh*.5;for(const r of rows){if(r.li.classList.contains('open'))continue;const b=r.b.getBoundingClientRect(),on=b.top<=mid&&b.bottom>mid;if(on!==r.li.classList.contains('hot'))fill(r.li,r.f,on,on?dir:-dir)}for(const p of cards){const b=p.getBoundingClientRect(),c=(b.top+b.bottom)/2;see(p,c>vh*.22&&c<vh*.72)}was=y}};
addEventListener('scroll',()=>{if(isOpen&&mouse&&Math.abs(scrollY-was2)>140)open(false);look()},{passive:true});let was2=0;M.addEventListener('click',()=>was2=scrollY);

/* ---------------------------------------------------------------- start */
Object.values(views).forEach(feel);feel(M);
if(!calm){cards.forEach(p=>{mosaic(p);if(mouse){p.addEventListener('pointerenter',()=>see(p,true));p.addEventListener('pointerleave',()=>see(p,false))}});
  const arts=$$('#home .pic .in>*');$$('.ad .sm').forEach(b=>{let i=0;const next=mosaic(b,26);b.addEventListener('click',()=>next(arts[i++%arts.length].cloneNode(true)))})}
$$('form').forEach(f=>f.addEventListener('submit',e=>{e.preventDefault();$('small',f).textContent='This is a test page. Nothing is sent.'}));
const clk=$('#clk'),tk=()=>clk.textContent=new Date().toLocaleTimeString('en-GB');tk();setInterval(tk,1000);
small=scrollY>40||vw<768;sq=small?500:0;barSize();
addEventListener('resize',()=>{barSize();if(innerWidth===vw){if(Math.abs(innerHeight-vh)>160)vh=innerHeight;return}vw=innerWidth;vh=innerHeight;fit();$$('.view:not([hidden]) .wm').forEach(w=>{wide(w);$('canvas',w).getContext('2d').clearRect(0,0,9e3,9e3)});edges.forEach(e=>e.turn=null);look();bars($$('.view:not([hidden]) [data-t]:not(.ok):not(.sub)'));rows.forEach(r=>r.li.classList.contains('open')&&r.show())});
(D.fonts&&D.fonts.ready||Promise.resolve()).then(()=>{if(calm)$$('#home .wm').forEach(wide);else{arm(views.home);hero();partners()}look()});
/* wheel: same distance, soft landing. Touch and trackpad stay as they are. */
if(mouse&&!calm){let run=0,to=0,from=0,t0=0,lst=0,wh=0;const step=n=>{const u=Math.min(1,(n-t0)/750);scrollTo(0,from+(to-from)*(u>=1?1:1-2**(-10*u)));run=u<1&&!busy?requestAnimationFrame(step):0};addEventListener('wheel',e=>{if(e.ctrlKey||e.shiftKey||e.deltaX)return;if(busy){e.preventDefault();return}const n=performance.now(),d=e.deltaY*(e.deltaMode===1?40:1);if(n-lst>160)wh=Math.abs(d)>=50;lst=n;if(!wh||e.target.closest('.ls'))return;e.preventDefault();from=scrollY;to=clamp((run?to:from)+d,0,R.scrollHeight-innerHeight);t0=n;run||(run=requestAnimationFrame(step))},{passive:false});for(const t of['keydown','pointerdown'])addEventListener(t,()=>{cancelAnimationFrame(run);run=0},{passive:true})}
})();
