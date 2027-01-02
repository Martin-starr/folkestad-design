/* All movement on the page. No library. What melts, burns and bleeds is drawn by ink.js, the phone by phone.js.
   One sheet of old newspaper, one ink. Three things happen to ink here and nothing else: it stands in squares that run together, it runs down like paint, and where your hand is it turns liquid. */
(()=>{'use strict';
const D=document,R=D.documentElement,$=(s,r=D)=>r.querySelector(s),$$=(s,r=D)=>[...r.querySelectorAll(s)];
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,mouse=matchMedia('(hover:hover) and (pointer:fine)').matches;
const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),mix=(a,b,t)=>a+(b-a)*t,ease=(a,b,v)=>{v=clamp((v-a)/(b-a));return v*v*(3-2*v)},css=(n,e=R)=>getComputedStyle(e).getPropertyValue(n).trim();
const hex=h=>h.match(/\w\w/g).map(v=>parseInt(v,16)/255),PAPER=hex('#edeae3'),BLACK=hex('#1e2027'),WHITE=hex('#e9e6df'),FIVE=['7ea6ff','b79bff','ff5a4a','ff8a3a','ffc54d'].flatMap(c=>hex(c));
let ink=null;if(!calm)try{ink=INK_MAKE()}catch(e){console.warn(e)}
if(!calm)R.classList.add('js');R.classList.add(ink?'gl':'nogl');
/* draw one thing; if the phone cannot do it, give up for good and let the plain page show */
const put=(what,u,c,x,cut)=>{if(!ink)return false;try{ink.draw(ink[what],u,c.width,c.height,x,cut);return true}catch(e){console.warn(e);ink=null;R.classList.remove('gl');R.classList.add('nogl');$$('.lit').forEach(b=>b.classList.remove('lit'));return false}};

/* ---------------------------------------------------------------- tools */
/* one clock for everything that is drawn */
const jobs=new Set;let raf=0,last=0;
const loop=n=>{const dt=clamp(n-last,0,70);last=n;for(const f of[...jobs])if(jobs.has(f)&&f(dt)===false)jobs.delete(f);raf=jobs.size?requestAnimationFrame(loop):0};
const job=f=>{jobs.add(f);if(!raf){last=performance.now();raf=requestAnimationFrame(loop)}return()=>jobs.delete(f)};
const bez=(a,b,c,d)=>x=>{if(x<=0)return 0;if(x>=1)return 1;let l=0,h=1,t=x;for(let i=0;i<20;i++){3*(1-t)*(1-t)*t*a+3*(1-t)*t*t*c+t*t*t<x?l=t:h=t;t=(l+h)/2}return 3*(1-t)*(1-t)*t*b+3*(1-t)*t*t*d+t*t*t};
const pull=bez(.45,0,.2,1),soft=bez(.234,.884,.418,1.028),EXPO='cubic-bezier(.16,1,.3,1)',SOFT='cubic-bezier(.234,.884,.418,1.028)';
const dpr=()=>Math.min(3,devicePixelRatio||1);let vh=innerHeight,vw=innerWidth,here='home',busy=false;
/* a canvas as big as its box; s: how many dots for every px */
const size=(c,w,h,s)=>{const a=Math.max(1,Math.round(w*s)),b=Math.max(1,Math.round(h*s));if(c.width!==a||c.height!==b){c.width=a;c.height=b}};
/* fine while it lies still, a little coarser while it is hot */
const fine=(w,h,moving,most=2.3e6)=>moving?Math.max(1,Math.min(dpr(),2,Math.sqrt(most/(w*h)))):dpr();

/* ---------------------------------------------------------------- how wet the sheet is: scrolling does it, a second or two dries it */
let wet=0,yWas=scrollY,lit=false;const things=[];
/* one basin of water under the whole window (ink.js, sea). Your hand pushes it, and every header that floats there goes with it */
let water=null,drop1=null,ySea=scrollY;const fill0=()=>{water=ink?ink.sea():null;if(water)water.fit(vw,vh)},swell=b=>water&&!busy?water.at(b):0,float=b=>({W:drop1||(drop1=water.tex),sw:water.lies(b)});
const fire=dt=>{if(!ink){lit=false;return false}wet*=Math.exp(-dt/760);if(wet<.006)wet=0;drop1=null;const y=scrollY;if(water)water.step(dt,y-ySea);ySea=y;let more=wet>0||water&&water.top>0;for(const f of things)if(f(dt))more=true;if(!more){lit=false;return false}};
const wake=()=>{if(!lit&&ink){lit=true;job(fire)}};
const warm=()=>{const y=scrollY,d=Math.abs(y-yWas);yWas=y;if(d<vh*1.4)wet=Math.min(1,wet+d*.006)};

/* ---------------------------------------------------------------- small text is printed once, from left to right (style.css). Buttons and labels are simply there */
const print=e=>e.classList.add('ok');

/* ---------------------------------------------------------------- letters that search for the right sign */
const SIGNS='01/#%&+=<>X$';
const search=(set,text,{gap=95,wait=0}={})=>{let t=-wait,next=0,tail='';return job(dt=>{t+=dt;if(t<0)return;const k=Math.floor(t/gap);if(k>=text.length){set(text,'');return false}
  if(t>=next||tail.length!==text.length-k){if(t>=next){next=t+52;tail=Array.from(text.slice(k),c=>c===' '?' ':SIGNS[Math.random()*SIGNS.length|0]).join('')}else tail=tail.slice(-(text.length-k))}set(text.slice(0,k),tail)})};

/* ---------------------------------------------------------------- numbers: digits roll, and make room for themselves */
const digits=(e,wait)=>{const s=e.dataset.dg,kids=[];e.textContent='';e.style.overflow='';[...s].forEach(c=>{const b=D.createElement('span');b.textContent=c;e.append(b);kids.push([b,c])});const w=kids.map(k=>k[0].getBoundingClientRect().width);let k=0;
  kids.forEach(([b,c],i)=>{const d=wait+k*40,o={delay:d,fill:'both'};if(/\d/.test(c)){const first=k===0,to=c==='0'&&!first?10:+c;b.innerHTML='<span class="r">'+Array.from({length:12},(_,j)=>`<i>${j%10}</i>`).join('')+'</span>';b.style.cssText=`width:${w[i]}px;overflow:hidden;padding-right:.06em;margin-right:-.06em;box-sizing:content-box`;
      b.firstChild.animate([{transform:`translateY(${first?0:.9}em)`},{transform:`translateY(${-to*.9}em)`}],{...o,duration:1000,easing:SOFT});if(!first)b.animate([{width:'0px'},{width:w[i]+'px'}],{...o,duration:500,easing:'cubic-bezier(.206,.563,.389,1)'});k++}
    else if(c!=='+'){b.style.lineHeight='.9em';b.animate([{width:'0px',opacity:0},{width:w[i]+'px',opacity:1}],{...o,duration:500,easing:'cubic-bezier(.206,.563,.389,1)'})}else b.style.lineHeight='.9em'});setTimeout(()=>{e.textContent=s;e.style.overflow='visible'},wait+k*40+1060)};

/* ---------------------------------------------------------------- letters as drawings: where every letter of a text stands, and the same letters painted */
const letters=(e,o)=>{const L=[],w=D.createTreeWalker(e,4),r=D.createRange();while(w.nextNode()){const n=w.currentNode;for(let i=0;i<n.length;i++){if(!n.data[i].trim())continue;r.setStart(n,i);r.setEnd(n,i+1);const b=r.getBoundingClientRect();L.push([n.data[i],b.left-o.left,b.top-o.top,b.height,b.width])}}return L};
const write=(g,L,px,s,dy,colour,face='800 1px MR')=>{g.font=face.replace('1px',px*s+'px');const m=g.measureText('H'),k=m.fontBoundingBoxAscent/(m.fontBoundingBoxAscent+m.fontBoundingBoxDescent);g.fillStyle=colour;for(const[c,x,y,h]of L)g.fillText(c,x*s,(y-dy+h*k)*s)};
const plate=()=>{const c=D.createElement('canvas');return[c,c.getContext('2d',{willReadFrequently:true})]};

/* ---------------------------------------------------------------- 1 the headline: builds itself from squares of ink, runs down like paint under your finger and when you leave; its last word turns into squares and comes back as the next */
const LEAVE=/melt/.test(location.hash)?'melt':'liq',ARRIVE=/drip/.test(location.hash)?'drip':'liq';
const hero=(()=>{const sec=$('.s1'),cv=$('.melt',sec),x=cv.getContext('2d'),h1=$('h1',sec),cyc=$('#cyc'),words=cyc.dataset.w.split(','),[T,g]=plate(),[Q,q]=plate();
  let W=0,H=0,top=0,px,base,sets,spot,tt,td,fl,cell,mark='',old=null,t=3,dev=1,m=0,ab=0,to=0,way=0,pair=[0,1],done=false,ready=false;
  const paint=ch=>{const s=dpr(),w=Math.round(W/cell),h=Math.round(H/cell);size(T,W,H,s);size(Q,w,h,1);
    for(const[c,k]of[[g,s],[q,1/cell]]){c.globalCompositeOperation='source-over';c.fillStyle='#000';c.fillRect(0,0,c.canvas.width,c.canvas.height);c.globalCompositeOperation='lighter';write(c,base,px,k,top,'#ff0');write(c,sets[pair[0]],px,k,top,'#f00');write(c,sets[pair[1]],px,k,top,'#0f0')}
    tt=ink.tex(T,tt,1);if(!fl||fl.length!==w*h*4)fl=new Float32Array(w*h*4);const d=q.getImageData(0,0,w,h).data;for(const n of ch)ink.dist(d,w,h,n,cell,fl);td=ink.field(w,h,fl,td)};
  const o={build(){if(!ink||!sec.offsetHeight)return;const b=sec.getBoundingClientRect(),say=cyc.textContent;px=parseFloat(getComputedStyle(h1).fontSize);W=b.width;base=letters(h1,b).filter(l=>l);sets=words.map(w=>{cyc.textContent=w;return letters(cyc,b)});cyc.textContent=say;
      const cb=cyc.getBoundingClientRect(),own=letters(cyc,b),key=l=>l.slice(1).map(Math.round)+l[0],k=new Set(own.map(key));base=base.filter(l=>!k.has(key(l)));top=Math.max(0,Math.min(...base.map(l=>l[2]))-112);H=b.height-top;{const c=q,all=sets.flat(),x1=Math.max(...all.map(l=>l[1]+l[4]))+px*.12;/* the line the last word stands on, and the room it has: up to the line above, down to its tails */c.font=`800 ${px}px MR`;const f=c.measureText('H'),y=cb.top-b.top-top+cb.height*f.fontBoundingBoxAscent/(f.fontBoundingBoxAscent+f.fontBoundingBoxDescent);spot=[cb.left-b.left-px*.1,H-y-px*.34,x1,H-y+px*.78]}cv.style.top=top+'px';cv.style.height=H+'px';cell=W*H>3e5?2:1.25;to=ab=0;way=0;pair=[pair[to]||0,(pair[to]+1)%words.length];paint([0,1]);ready=true;done=false;wake()},
    next(){if(!ready||way||dev>0)return;const n=(pair[to]+1)%words.length;pair[1-to]=n;paint([1-to]);way=1;to=1-to;done=false;wake()},
    get calm(){return ready&&!way&&dev<=0&&!(water&&water.top)},
    tick(dt){if(!ready||here!=='home'||busy)return false;const y=Math.max(0,scrollY);if(y>vh*1.45)return false;
      const aim=clamp((y-4)/(vh*.8))**.85,was=m,b=cv.getBoundingClientRect(),hot=swell(b)>.012;m+=(aim-m)*(1-Math.exp(-dt/150));if(Math.abs(aim-m)<.0015)m=aim;if(dev>0)dev=Math.max(0,dev-dt/1750);
      if(way){ab=clamp(ab+(to?dt:-dt)/1300);if(ab===to)way=0}
      const live=dev>0||way||hot||m!==was;if(!live&&done)return false;if(live)t+=dt*.001;
      /* if only the hand moves, only what it moves is drawn again */
      const s=fine(W,H,live),only=hot&&dev<=0&&!way&&m===0&&was===0;size(cv,W,H,s);let cut;const key=only?cv.width+'.'+cv.height+'.'+ab:'',wetNow=hot?water.hot(b):null;if(only&&mark===key&&wetNow){const a=old||wetNow,e=[Math.min(a[0],wetNow[0]),Math.min(a[1],wetNow[1]),Math.max(a[2],wetNow[2]),Math.max(a[3],wetNow[3])].map((v,i)=>clamp(i<2?Math.floor(v*s):Math.ceil(v*s),0,i%2?cv.height:cv.width));cut=[e[0],e[1],e[2]-e[0],e[3]-e[1]]}mark=key;old=wetNow;
      if(!put('TYPE',{T:tt,D:td,...(hot?float(b):{W:ink.still,sw:[1,1,0,0]}),col:BLACK,dk:0,rim:0,liq:LEAVE==='liq'?m*.9:0,m:LEAVE==='liq'?0:m*.92,ab,dir:to?1:-1,box:spot,dev,em:px,seed:7,dry:1,S:s,t},cv,x,cut))return false;done=!live;return live}};
  things.push(o.tick);return o})();

/* ---------------------------------------------------------------- headers: some come up out of squares of ink, some hang in runs of paint and are pulled back into shape while you scroll */
const heads=$$('[data-h]').map((e,i)=>{const melt=e.dataset.h==='melt',c=D.createElement('canvas'),x=c.getContext('2d'),[T,g]=plate(),[Q,q]=plate(),col=e.closest('.dark')?WHITE:BLACK;c.setAttribute('aria-hidden','true');let W=0,H=0,px,tt,td,u=1,to=1,t=i*1.7,pad=0,ready=false,near=false,done=false;
  const o={e,build(again){if(!ink||!e.offsetWidth)return;px=parseFloat(getComputedStyle(e).fontSize);pad=Math.round(Math.max(52,Math.min(120,px*1.15)));const room=melt&&ARRIVE==='drip'?Math.round(px*1.5):pad;W=e.offsetWidth+pad*2;H=e.offsetHeight+pad+room;c.style.cssText=`left:${-pad}px;top:${-pad}px;width:${W}px;height:${H}px`;if(!c.parentNode)e.append(c);e.classList.add('lit');const L=letters(e,c.getBoundingClientRect()),s=dpr(),cell=W*H>2e5?2:px<64?1:1.25,n=Math.round(W/cell),m=Math.round(H/cell);size(T,W,H,s);size(Q,n,m,1);
      for(const[k,f]of[[g,s],[q,1/cell]]){k.fillStyle='#000';k.fillRect(0,0,k.canvas.width,k.canvas.height);write(k,L,px,f,0,'#ff0')}tt=ink.tex(T,tt,1);const f=new Float32Array(n*m*4);ink.dist(q.getImageData(0,0,n,m).data,n,m,0,cell,f,Math.min(7,px*.075));for(let k=0;k<f.length;k+=4){f[k+1]=f[k];f[k+3]=f[k+2]}td=ink.field(n,m,f,td);ready=true;done=false;if(!again)u=1;e.classList.add('lit');o.aim();wake()},
    drop(){if(ready){ready=false;e.classList.remove('lit')}},
    aim(){if(!ready)return;const r=e.getBoundingClientRect();near=r.height>0&&r.top<vh+40&&r.bottom>-60;if(!near){if(r.top>vh)u=to=1;return}const k=1-ease(0,1,(vh*.97-r.top)/(vh*(melt?.52:.44)));if(k!==to){to=k;done=false}if(u!==to)wake()},
    tick(dt){if(!ready||!near||busy)return false;const b=water&&water.top?c.getBoundingClientRect():null,hot=b&&swell(b)>.012;if(done&&u===to&&!hot)return false;u+=(to-u)*(1-Math.exp(-dt/(melt?190:130)));if(Math.abs(u-to)<.002)u=to;const live=u!==to||hot,s=fine(W,H,live,1.6e6),drip=melt&&ARRIVE==='drip';if(live)t+=dt*.001;size(c,W,H,s);if(!put('TYPE',{T:tt,D:td,...(hot?float(b):{W:ink.still,sw:[1,1,0,0]}),col,dk:col===WHITE?1:0,rim:pad*.9,liq:melt&&!drip?u:0,m:drip?u:0,ab:0,dir:1,box:[0,0,0,0],dev:melt?0:u,em:px,seed:i*5+3,dry:1,S:s,t},c,x)){e.classList.remove('lit');return false}done=!live;return live}};
  things.push(o.tick);return o});

/* ---------------------------------------------------------------- every other header is plain type until your hand is on it. Then it is drawn where it stands, floats like the rest, and is plain type again */
const plain=$$('.h2:not([data-h]),.ph h3,.qt h2,.dg').map((e,i)=>{const c=D.createElement('canvas'),x=c.getContext('2d'),host=e.closest('.qi')||e,v=e.closest('.view').id;let W=0,H=0,px,pad,tt,td,t=i*2.3;c.className='hand';c.setAttribute('aria-hidden','true');
  const o={ready:false,on:false,build(){const st=getComputedStyle(e),r=D.createRange(),[T,g]=plate(),[Q,q]=plate(),s=dpr(),h=host.getBoundingClientRect(),stand=st.writingMode[0]==='v',over=st.transform.startsWith('matrix(-1');r.selectNodeContents(e);const b=r.getBoundingClientRect();px=parseFloat(st.fontSize);pad=Math.round(Math.max(52,Math.min(120,px*1.15)));W=Math.round(b.width)+pad*2;H=Math.round(b.height)+pad*2;if(!b.width)return;c.remove();const L=letters(e,{left:b.left-pad,top:b.top-pad});o.dk=st.color.match(/[\d.]+/g)[0]>128?1:0;c.style.cssText=`left:${b.left-h.left-pad}px;top:${b.top-h.top-pad}px;width:${W}px;height:${H}px`;host.append(c);
      const cell=W*H>2e5?2:px<64?1:1.25,n=Math.round(W/cell),m=Math.round(H/cell);size(T,W,H,s);size(Q,n,m,1);for(const[k,f]of[[g,s],[q,1/cell]]){k.fillStyle='#000';k.fillRect(0,0,k.canvas.width,k.canvas.height);if(!stand){write(k,L,px,f,0,'#ff0',`${st.fontWeight} 1px ${st.fontFamily}`);continue}
        k.font=`${st.fontWeight} ${px*f}px ${st.fontFamily}`;k.fillStyle='#ff0';const a=k.measureText('H'),d=a.fontBoundingBoxDescent/(a.fontBoundingBoxAscent+a.fontBoundingBoxDescent);for(const[l,X,Y,hh,w]of L){k.save();k.translate((X+w*(over?1-d:d))*f,(Y+(over?hh:0))*f);k.rotate(over?-Math.PI/2:Math.PI/2);k.fillText(l,0,0);k.restore()}}
      tt=ink.tex(T,tt,1);const f=new Float32Array(n*m*4);ink.dist(q.getImageData(0,0,n,m).data,n,m,0,cell,f,Math.min(7,px*.075));for(let k=0;k<f.length;k+=4){f[k+1]=f[k];f[k+3]=f[k+2]}td=ink.field(n,m,f,td);o.ready=true},
    rest(){if(o.on){o.on=false;e.classList.remove('inhand');c.classList.remove('on')}},
    /* seat: where it lay on the water when its panel last stood still. A word that is wet goes on moving while the panel turns away with it */
    tick(dt){if(v!==here)return o.rest();const still=host===e||getComputedStyle(host).transform==='none'&&getComputedStyle(host.parentNode).transform==='none';if(!still&&!o.on||e.dataset.dg&&e.firstElementChild&&e.firstElementChild!==c)return o.rest();const r=still?e.getBoundingClientRect():o.seat;if(!r.width||r.bottom<0||r.top>vh||r.right<0||r.left>vw||swell(r)<=.012&&!(o.on&&swell(still?c.getBoundingClientRect():o.seat)>.012))return o.rest();if(!o.ready)o.build();if(!o.ready)return;
      const b=still?o.seat=c.getBoundingClientRect():o.seat,s=fine(W,H,true,1.6e6);t+=dt*.001;size(c,W,H,s);if(!put('TYPE',{T:tt,D:td,...float(b),col:o.dk?WHITE:BLACK,dk:o.dk,rim:pad*.9,liq:0,m:0,ab:0,dir:1,box:[0,0,0,0],dev:0,em:px,seed:i*3+2,dry:0,S:s,t},c,x))return o.rest();if(!o.on){o.on=true;e.classList.add('inhand');c.classList.add('on')}return true}};
  return o});
things.push(dt=>{if(!ink||!water||busy)return false;if(!water.top&&!plain.some(o=>o.on))return false;let more=false;for(const o of plain)if(o.tick(dt))more=true;return more});

/* ---------------------------------------------------------------- between two sections: a dark one prints itself over the last in squares of ink; where paper comes back, the dark one runs down it like paint */
const edges=$$('.edge').map(c=>({c,x:c.getContext('2d'),seed:+c.dataset.seed,lite:+c.dataset.lite,p:-1,q:0,near:false}));
const edgeAim=()=>{for(const e of edges){const r=e.c.getBoundingClientRect(),n=r.height>0&&r.bottom>-20&&r.top<vh+20;if(!n){if(e.near)e.p=-1;e.near=false;continue}e.near=true;e.w=r.width;e.hh=r.height;e.q=clamp((vh-r.bottom+(e.lite?150:190))/(vh*.97+150))}};
things.push(dt=>{let more=false;for(const e of edges){if(!e.near)continue;const was=e.p;if(e.p<0)e.p=e.q;e.p+=(e.q-e.p)*(1-Math.exp(-dt/(e.lite?170:85)));if(Math.abs(e.q-e.p)<.0006)e.p=e.q;if(e.p===was)continue;more=true;const s=fine(e.w,e.hh,true,1.9e6);size(e.c,e.w,e.hh,s);if(e.lite)put('PAINT',{p:e.p,seed:e.seed,S:s},e.c,e.x);else put('BLOCK',{mode:0,p:e.p,C:e.w/Math.round(e.w/(e.w<768?24:36)),seed:e.seed,rad:0,at:[0,0],acc:FIVE,S:s},e.c,e.x)}return more});

/* ---------------------------------------------------------------- 2 pictures in the newspaper: printed line by line; the next one runs down over the last; the ink gives way under your finger */
const cover=(i,w,h)=>{const k=Math.max(w/i.naturalWidth,h/i.naturalHeight),x=w/(i.naturalWidth*k),y=h/(i.naturalHeight*k);return[x,y,(1-x)/2,(1-y)/2]};
const films=new Map,film=box=>{const im=$('img',box),c=$('canvas',box),x=c.getContext('2d'),seed=+box.dataset.seed||1;let A,B,ia=im,ib,W=0,H=0,map,drag,lx=0,ly=0,dev=box.classList.contains('stay')?1:0,age=-1,p=0,t=seed,run=false,ready=false;
  const draw=live=>{const s=fine(W,H,live,1.6e6);size(c,W,H,s);if(put('PHOTO',{A,B:B||A,H:map.top>.004?map.tex:ink.cold,U:drag.top>0?drag.tex:ink.still,fa:cover(ia,W,H),fb:cover(ib||ia,W,H),p,dev,seed,S:s},c,x))box.classList.add('lit')};
  const tick=dt=>{if(!ink){run=false;return false}map.cool(dt,1500);drag.cool(dt,1200);if(age>=0&&dev<1){age+=dt;dev=clamp(age/1500)}if(p>0){p=Math.min(1,p+dt/1150);if(p===1){A=B;ia=ib;B=ib=null;p=0}}const live=map.top>.004||drag.top>0||dev<1||p>0;if(map.top>.004||p>0)t+=dt*.0012;draw(live);if(!live){run=false;return false}};
  const go=()=>{if(!run&&ready){run=true;job(tick)}};
  const o={reset(){ready=false;B=null;p=0;if(box.classList.contains('lit')){o.load()}},async load(){if(ready||!ink)return;if(!im.complete||!im.naturalWidth)try{await im.decode()}catch(e){return}if(ready||!ink)return;ready=true;o.fit();A=ink.tex(im,null,1);go()},
    fit(){W=box.clientWidth;H=box.clientHeight;map=ink?ink.map(W,H,W<300?8:14):{top:0,cool(){}};drag=ink?ink.push(W,H,W<300?8:14):map;if(A)go()},
    async show(wait=0){if(!ink)return;await o.load();setTimeout(()=>{if(dev<1&&age<0){age=0;go()}},wait)},
    touch(X,Y,first){if(!ready||!ink)return;const b=c.getBoundingClientRect(),x=X-b.left,y=Y-b.top,r=Math.max(22,Math.min(70,W*.15));map.add(x,y,r,first?.8:.36);if(!first&&Math.hypot(x-lx,y-ly)<120)drag.add(x,y,r*1.1,(x-lx)*.9,(y-ly)*.9);lx=x;ly=y;go()},
    async swap(src){if(p>0)return;const n=new Image;n.src=src;try{await n.decode()}catch(e){return}if(!ink||!ready){im.src=src;return}ib=n;B=ink.tex(n,null,1);p=.001;go()}};
  if(mouse){box.addEventListener('pointerenter',e=>o.touch(e.clientX,e.clientY,true));box.addEventListener('pointermove',e=>o.touch(e.clientX,e.clientY))}else for(const k of['touchstart','touchmove'])box.addEventListener(k,e=>o.touch(e.touches[0].clientX,e.touches[0].clientY,k==='touchstart'),{passive:true});films.set(box,o);return o};

/* ---------------------------------------------------------------- 3 the phone: five websites, the next one poured over the last like fresh paint */
const phone=(()=>{const sec=$('.ph'),sc=$('.sc',sec),c=$('canvas',sc),x=c.getContext('2d'),im=$$('img',sc),fm=$('.fm',sec),tx=[];let i=0,p=0,was='',near=false,W=0,H=0;
  const o={get now(){return p>.5?Math.min(4,i+1):i},get art(){return im[o.now]},sc,
    see(P){let n=P.findIndex(v=>v<1);if(n<0)n=4;i=n;p=n<4?clamp(P[n]):0;const k='#p'+(o.now+1);if(fm.getAttribute('href')!==k)fm.setAttribute('href',k);wake()},
    fit(){W=sc.clientWidth;H=sc.clientHeight;was=''},
    reset(){if(near){near=false;tx.length=0;o.load()}},async load(){if(near||!ink)return;near=true;o.fit();for(let k=0;k<5;k++){try{await im[k].decode()}catch(e){return}if(!ink)return;tx[k]=ink.tex(im[k],null,1);if(k===1||k===4)wake()}},
    tick(){if(!tx[Math.min(4,i+1)]||here!=='home'||busy||!W)return false;const r=sec.getBoundingClientRect();if(r.bottom<0||r.top>vh)return false;const k=i+'/'+p.toFixed(4);if(k===was)return false;was=k;
      const z=vw<768?1.3:1,s=Math.min(dpr()*z,930/W);size(c,W,H,s);if(put('SITE',{A:tx[i],B:tx[Math.min(4,i+1)],fa:cover(im[i],W,H),fb:cover(im[Math.min(4,i+1)],W,H),p,seed:i*3+2,S:s},c,x))sc.classList.add('lit');return false}};
  things.push(o.tick);return o})();

/* ---------------------------------------------------------------- 4 squares of ink that eat into a coloured row */
const side=(e,b)=>{const r=b.getBoundingClientRect();return e.clientY<r.top+r.height/2?-1:1};
const fill=(b,f,on,s)=>{if(on){f.style.transition='none';f.style.transform=`translateY(${s*102}%)`;f.offsetWidth;f.style.transition='';f.style.transform='none'}else f.style.transform=`translateY(${s*102}%)`;b.classList.toggle('hot',on)};
const rows=$$('.rw li').map((li,k)=>{const c=$('.px',li),x=c.getContext('2d'),b=$('.tb',li),f=$('.f',li),pn=$('.pn>div',li),o={li,b,f,k}; let W,H,t=0,run=false;
  const tick=dt=>{if(!ink){run=false;return false}t+=dt;const p=1-(1-clamp(t/1200))**2,live=t<1200,s=fine(W,H,live,1.8e6);size(c,W,H,s);put('BLOCK',{mode:1,p,C:W/Math.round(W/(W<768?20:32)),seed:k*7+2,rad:0,at:[0,0],acc:FIVE,S:s},c,x);li.classList.toggle('inked',p>.4);if(!live||!ink){run=false;return false}};
  const go=()=>{if(!run&&ink){run=true;job(tick)}};
  o.show=(again)=>{if(!again)li.classList.remove('inked');W=li.clientWidth;H=b.offsetHeight+pn.scrollHeight;c.style.height=H+'px';if(!ink)return;t=again?1e4:0;go()};
  if(mouse){b.addEventListener('pointerenter',e=>li.classList.contains('open')||fill(li,f,true,side(e,b)));b.addEventListener('pointerleave',e=>li.classList.contains('open')||fill(li,f,false,side(e,b)))}
  b.addEventListener('click',()=>{const on=!li.classList.contains('open'),keep=li.getBoundingClientRect().top;for(const r of rows)if(r!==o&&r.li.classList.contains('open')){r.li.classList.remove('open');r.b.setAttribute('aria-expanded',false);fill(r.li,r.f,false,1)}
    li.classList.toggle('open',on);b.setAttribute('aria-expanded',on);if(on){if(!li.classList.contains('hot'))fill(li,f,true,1);o.show()}else if(!mouse)fill(li,f,false,1);
    /* the row you touch stays where it is, also when one above it closes */
    let s=0;job(dt=>{s+=dt;const d=li.getBoundingClientRect().top-keep;if(Math.abs(d)>.4)scrollBy(0,d);if(s>330)return false})});
  return o});

/* ---------------------------------------------------------------- 5 quarter turns: every .8 screen the next panel pushes in and the words turn with it */
const way=(()=>{const sec=$('.qt'),st=$('.st',sec),b=$$('.dial b',sec),q=$$('.q',sec),no=$('.dial em i',sec);let k=-1;
  return()=>{if(calm)return;const r=sec.getBoundingClientRect();if(!r.height||r.bottom<-vh||r.top>vh*1.2)return;const f=-r.top/vh,n=f<-.5?-1:Math.min(3,Math.floor(Math.max(0,f)/.82));if(n===k)return;k=n;st.dataset.k=n;st.style.setProperty('--k',Math.max(0,n));q.forEach((e,i)=>e.classList.toggle('on',i===n));b.forEach((e,i)=>e.classList.toggle('on',i===n));if(n>=0)no.textContent=n+1}})();

/* ---------------------------------------------------------------- 7 rows of giant words: fast in, slow through the middle, fast out, hard cut */
const giant=(()=>{const sec=$('.wr'),sn=$$('.sn',sec).map(s=>[s,$$('span',s)]);let q=0,c=-1,run=false,at=-1,soak=0,sets=[],built=0,clock=0,stirred=false,fresh1=false;
  /* every word once as a drawing; the rows that repeat it get a copy. They are made one at a time while nothing else happens (warm), so nothing stops when you get there */
  let store=[],width=0;const fresh=()=>{if(width!==vw){width=vw;store=sn.map(()=>new Map)}};
  const word=(i,e)=>{const by=store[i],k=e.firstChild.textContent;let o=by.get(k);if(o||!e.offsetWidth)return o;const on=css('background-color',sn[i][0]).match(/[\d.]+/g).slice(0,3).map(n=>n/255),st=getComputedStyle(e),px=parseFloat(st.fontSize),pad=Math.round(px*.34),W=e.offsetWidth+pad*2,H=e.offsetHeight+pad*2,cell=W>700?2.4:1.5,s=dpr(),[T,g]=plate(),[Q,z]=plate(),b=e.getBoundingClientRect(),L=letters(e,{left:b.left-pad,top:b.top-pad});size(T,W,H,s);size(Q,W/cell,H/cell,1);
    for(const[x,f]of[[g,s],[z,1/cell]]){x.fillStyle='#000';x.fillRect(0,0,x.canvas.width,x.canvas.height);write(x,L,px,f,0,'#ff0',`${st.fontWeight} 1px ${st.fontFamily}`)}
    const F=new Float32Array(Q.width*Q.height*4);ink.dist(z.getImageData(0,0,Q.width,Q.height).data,Q.width,Q.height,0,cell,F);for(let n=0;n<F.length;n+=4){F[n+1]=F[n];F[n+3]=F[n+2]}o={W,H,pad,tt:ink.tex(T,null,1),px,td:ink.field(Q.width,Q.height,F),c:[],on,seed:by.size*1.7+i};by.set(k,o);return o};
  const warm=()=>{if(!ink||built===vw||calm)return;fresh();if(busy){setTimeout(warm,400);return}for(let i=0;i<sn.length;i++)for(const e of sn[i][1])if(e.offsetWidth&&!store[i].has(e.firstChild.textContent)){word(i,e);setTimeout(warm,wet?420:180);return}};
  const build=()=>{if(!ink||built===vw)return;built=vw;fresh();sets=sn.map(([,L],i)=>{for(const e of L){const o=word(i,e);if(!o)continue;let c=$('canvas',e);if(!c){c=D.createElement('canvas');e.append(c)}c.style.cssText=`left:${-o.pad}px;top:${-o.pad}px;width:${o.W}px;height:${o.H}px`;if(!o.c.includes(c))o.c.push(c);e.classList.add('wetted')}return[...store[i].values()]});soak=-1};
  const wash=(i,m)=>{if(!ink||!sets[i]||Math.abs(m-soak)<.004&&at===i)return;soak=m;fresh1=true;for(const o of sets[i]){const a=o.c[0],s=m>.17?Math.max(1,Math.min(dpr(),2,Math.sqrt(8e5/(o.W*o.H)))):Math.min(dpr(),2.5);size(a,o.W,o.H,s);if(!put('TYPE',ofWord(o,m,s),a,a.getContext('2d'))){$$('.wetted',sec).forEach(e=>e.classList.remove('wetted'));return}for(const b of o.c.slice(1))same(a,b);o.hot=new Set}if(water&&water.top)stir(0)};
  const ofWord=(o,m,s,w)=>({T:o.tt,D:o.td,...(w||{W:ink.still,sw:[1,1,0,0]}),col:BLACK,dk:0,rim:w?o.pad*.55:0,liq:0,m,ab:0,dir:1,box:[0,0,0,0],dev:0,em:o.px,seed:Math.round(o.seed*9),dry:1,S:s,t:clock}),same=(a,b)=>{if(b.width!==a.width||b.height!==a.height){b.width=a.width;b.height=a.height}const x=b.getContext('2d');x.globalCompositeOperation='copy';x.drawImage(a,0,0)};
  /* a word you touch is drawn by itself; when the water is quiet again it is a copy like the others */
  const stir=dt=>{if(at<0||!sets[at]||!water||busy||c<0)return false;if(!water.top&&!stirred)return false;let more=false;clock+=dt*.001;for(const o of sets[at]){if(!o.c[0]||!o.hot)continue;if(!o.rest){o.rest=D.createElement('canvas')}if(fresh1||!o.rest.width||o.restAt!==soak){if(!o.hot.has(o.c[0])){same(o.c[0],o.rest);o.restAt=soak}}
    for(const k of o.c){const b=k.getBoundingClientRect(),hot=b.width>0&&b.right>0&&b.left<vw&&b.bottom>0&&b.top<vh&&water.at(b)>.012;if(hot){const s=Math.max(1,Math.min(dpr(),2,Math.sqrt(1e6/(o.W*o.H))));size(k,o.W,o.H,s);if(!put('TYPE',ofWord(o,soak,s,float(b)),k,k.getContext('2d')))return false;o.hot.add(k);more=true}else if(o.hot.has(k)){same(o.rest,k);o.hot.delete(k)}}}fresh1=false;stirred=more;return more};things.push(stir);
  const pass=(s,end)=>{const a=.28,z=.74,d=.07,A=.60;return s<a?d+(A-d)*(1-s/a)**3:s>z&&!end?-d-(A-d)*((s-z)/(1-z))**3:end?d*(1-soft((s-a)/.55)):d-2*d*(s-a)/(z-a)};
  const draw=()=>{const u=clamp(c)*3,i=Math.min(2,Math.floor(u)),s=u-i;const hurry=s<.34?(.34-s)/.34:s>.68&&i<2?(s-.68)/.32:0;if(i!==at){soak=-1;sn.forEach((e,k)=>e[0].classList.toggle('on',k===i))}wash(i,i===1?.34+hurry*.2:hurry*.22);at=i;sn[i][1].forEach((e,j)=>{const w=e.offsetWidth;if(!w)return;const d=j%2?1:-1,free=vw-w,mid=free*(i===2?.5:j%2?.86:.14);e.style.transform=`translate3d(${(mid+pass(s,i===2)*d*Math.max(vw,w)).toFixed(1)}px,0,0)`})};
  const tick=dt=>{c+=(q-c)*(1-Math.exp(-dt/70));if(Math.abs(q-c)<.0002)c=q;draw();if(c===q){run=false;return false}};
  return{reset(){width=0;if(built){built=0;build()}},warm,build,aim(){if(calm)return;const r=sec.getBoundingClientRect();if(r.height&&r.top<vh*2.2&&r.bottom>0)build();if(!r.height||r.bottom<-40||r.top>vh*1.1){if(c>=0&&r.height)c=-1;return}q=clamp((vh*.72-r.top)/(r.height-vh*.28));if(c<0){c=q;draw()}if(!run&&c!==q){run=true;job(tick)}},draw}})();

/* ---------------------------------------------------------------- 8 the big name through broken, liquid glass. It turns while you scroll, follows the mouse, and runs under the finger */
const wide=w=>{const b=$('b',w),s=parseFloat(getComputedStyle(w).fontSize),k=b?b.getBoundingClientRect().width/s+.03:0;w.style.fontSize='';const s2=parseFloat(getComputedStyle(w).fontSize);if(k*s2>w.clientWidth)w.style.fontSize=(w.clientWidth/k).toFixed(2)+'px'};
const names=$$('.wm').map(w=>{const c=$('canvas',w),x=c.getContext('2d'),[T,g]=plate(),[Q,q]=plate();let W=0,H=0,tt,td,L,map,drag,lx=0,ly=0,t=1,u=0,to=0,mx=0,mt=0,ready=false,near=false,done=false;
  const o={w,build(){wide(w);if(!ink||!w.offsetHeight)return;const b=c.getBoundingClientRect(),px=parseFloat(getComputedStyle(w).fontSize),s=dpr(),cell=1.5,L0=letters($('b',w),b);W=b.width;H=b.height;if(!W)return;size(T,W,H,s);const n=Math.round(W/cell),m=Math.round(H/cell);size(Q,n,m,1);for(const[e,k]of[[g,s],[q,1/cell]]){e.fillStyle='#000';e.fillRect(0,0,e.canvas.width,e.canvas.height);write(e,L0,px,k,0,'#f00')}tt=ink.tex(T,tt);const f=new Float32Array(n*m*4);ink.dist(q.getImageData(0,0,n,m).data,n,m,0,cell,f,5,420);td=ink.field(n,m,f,td);L=L0;map=ink.map(W,H,W<768?10:16);drag=ink.push(W,H,W<768?10:16);ready=true;done=false;o.aim();wake()},
    aim(){if(!ready)return;const r=c.getBoundingClientRect();near=r.height>0&&r.top<vh+30&&r.bottom>-30;if(!near)return;const k=clamp((vh-r.top)/(Math.min(vh,r.height)*.97));if(k!==to){to=k;done=false;wake()}},
    mouse(v){mt=v;if(near){done=false;wake()}},
    touch(X,Y,v,first){if(!ready||!near)return;const b=c.getBoundingClientRect(),x=X-b.left,y=Y-b.top,r=W<768?46:96;map.add(x,y,r,v);if(!first&&Math.hypot(x-lx,y-ly)<170)drag.add(x,y,r*1.1,(x-lx)*.9,(y-ly)*.9);lx=x;ly=y;done=false;wake()},
    tick(dt){if(!ready||!near||busy)return false;if(done&&to===u&&mt===mx&&!wet)return false;map.cool(dt,1400);drag.cool(dt,1200);const e=1-Math.exp(-dt/190);u+=(to-u)*e;mx+=(mt-mx)*(1-Math.exp(-dt/240));if(Math.abs(to-u)<.0008)u=to;if(Math.abs(mt-mx)<.0008)mx=mt;const live=u!==to||mx!==mt||map.top>.004||drag.top>0||wet>0,s=fine(W,H,live,2e6),last=L[L.length-1],mid=H-(L[0][2]+L[0][3]*.52),a=mix(.62,-.20,ease(0,1,u))+mx*.5,px=mix(W*1.02,W*.5,ease(0,1,u))+mx*W*.34;size(c,W,H,s);if(live)t+=dt*.001*(.5+wet*1.5+Math.min(1,map.top));
      if(!put('GLASS',{T:tt,D:td,H:map.top>.004?map.tex:ink.cold,U:drag.top>0?drag.tex:ink.still,lay:[px,mid,Math.sin(a),Math.cos(a)],amt:ease(.08,.6,u)*(W<768?.66:.9)*(1+wet*.4),lit:W<768?74:165,ink:WHITE,S:s,t},c,x))return false;done=!live;return live}};
  if(mouse){w.addEventListener('pointerenter',e=>o.touch(e.clientX,e.clientY,.1,true));w.addEventListener('pointermove',e=>o.touch(e.clientX,e.clientY,.16))}else for(const k of['touchstart','touchmove'])w.addEventListener(k,e=>o.touch(e.touches[0].clientX,e.touches[0].clientY,k==='touchstart'?.8:.4,k==='touchstart'),{passive:true});
  things.push(o.tick);return o});

/* ---------------------------------------------------------------- things start when they come into view */
const io=new IntersectionObserver(es=>es.forEach(x=>{if(!x.isIntersecting)return;const e=x.target;io.unobserve(e);
  if(e.dataset.t!=null)print(e);else if(e.dataset.dg)digits(e,[...e.closest('ul').children].indexOf(e.closest('li'))*100);else e.classList.add('go')}),{rootMargin:'0px 0px -5% 0px'});
/* pictures are made ready a little before you see them */
const pre=new IntersectionObserver(es=>es.forEach(x=>{if(!x.isIntersecting)return;pre.unobserve(x.target);const f=films.get(x.target);f?f.load():phone.load()}),{rootMargin:'60% 0px'});
const arm=v=>{if(calm)return;const E=$$('[data-t]:not(.sub)',v);E.forEach(e=>{e.classList.remove('ok');io.observe(e)});
  $$('.pic:not(.stay),.rw li,[data-dg]',v).forEach(e=>{if(e.dataset.dg)e.textContent='0'+(e.dataset.dg.endsWith('+')?'+':'');e.classList.remove('go');io.observe(e)});$$('.film',v).forEach(e=>{films.get(e).fit();pre.observe(e)});heads.forEach((h,i)=>{if(!v.contains(h.e))return;if(v===views.home)setTimeout(()=>h.build(),1900+i*230);else h.build()});if(v!==views.home)setTimeout(()=>{lay(v);shore(v)},1250);names.forEach(n=>v.contains(n.w)&&(wide(n.w),setTimeout(()=>n.w.offsetHeight&&n.build(),v===views.home?2900:1300)))};

/* ---------------------------------------------------------------- fills: in from the side you enter, out on the side you leave */
const feel=v=>$$('[data-f]',v).forEach(b=>{const f=$('.fx',b),hd=b.closest('.hd');if(!f)return;
  b.addEventListener('pointerenter',e=>{if(e.pointerType!=='touch'&&!mouse)return;fill(b,f,true,e.pointerType==='touch'?1:side(e,b));if(hd)hd.classList.add(b.classList.contains('ct')?'a2':'a1')});
  b.addEventListener('pointerleave',e=>{const t=e.pointerType==='touch';if(!t&&!mouse)return;setTimeout(()=>fill(b,f,false,t?-1:side(e,b)),t?220:0);if(hd)hd.classList.remove('a1','a2')});
  b.addEventListener('focus',()=>b.matches(':focus-visible')&&fill(b,f,true,1));b.addEventListener('blur',()=>b.classList.contains('hot')&&fill(b,f,false,1))});

/* ---------------------------------------------------------------- menu: the bar drops, the panel is pulled out, the words arrive */
const M=$('#menu'),tg=$('.tg',M),face=$('.face',M),bk=$$('.bk',M),word=$('.vt span',M),pa=$('.pa',M);
let mh=480,small=false,isOpen=false,sq=0,un=0,since=0,barOn=false;
/* sq is the time in a little film of 500 ms: the bar shoots up, the stripes crash into each other and get squeezed. It runs both ways. */
const crash=t=>{const q=[clamp((t-18)/290)**4,clamp((t-206)/123)**1.2,clamp((t-236)/115),1-(1-clamp((t-259)/130))**1.6,1-(1-clamp((t-277)/207))**2.6],e=[mix(mh,52,q[0])];q.forEach((v,i)=>e.push(e[i]+44-38*v));return e};
const barDraw=()=>{let e=crash(sq);if(un>0){const u=pull(un);e=e.map((v,i)=>mix(v,mh+44*i,u))}face.style.transform=`scaleY(${(e[0]+.6)/mh})`;bk.forEach((b,i)=>b.style.transform=`translateY(${e[i]}px) scaleY(${(e[i+1]-e[i]+(i<4?.6:0))/44})`);pa.style.height=e[5]+'px';M.classList.toggle('sm',sq>30)};
const barTick=dt=>{if(isOpen){if(sq>0)un=Math.min(1,un+dt/200)}else if(since>0)since-=dt;else if(un>0)un=small?Math.max(0,un-dt/200):(sq=0,0);else sq=clamp(sq+(small?dt:-dt),0,500);barDraw();if(isOpen?un>=1||sq<=0:since<=0&&un<=0&&sq===(small?500:0)){barOn=false;return false}};
const barGo=()=>{if(calm){sq=small?500:0;un=isOpen?1:0;barDraw();return}if(!barOn){barOn=true;job(barTick)}};
const fit=()=>{const s=scrollY>40||vw<768;if(s!==small){small=s;if(!isOpen)barGo()}};
const open=o=>{if(o===isOpen)return;isOpen=o;if(o){M.style.setProperty('--wait',(sq>0&&un<1?200*(1-un):0)+'ms');bk.forEach(b=>{const i=b.firstElementChild;i.style.transition='none';i.style.transform=''})}else since=372;M.classList.toggle('op',o);tg.setAttribute('aria-expanded',o);tg.setAttribute('aria-label',o?'Close menu':'Open menu');barGo()};
const barSize=()=>{mh=face.offsetHeight;barDraw()};
tg.addEventListener('click',()=>open(!isOpen));[face,...bk].forEach(e=>e.addEventListener('click',()=>open(!isOpen)));
addEventListener('keydown',e=>{if(e.key==='Escape'&&isOpen){open(false);tg.focus()}});D.addEventListener('pointerdown',e=>{if(isOpen&&!M.contains(e.target))open(false)});
if(mouse)[['pointerenter',true],['pointerleave',false]].forEach(([t,on])=>M.addEventListener(t,e=>{if(isOpen)return;const r=bk[0].getBoundingClientRect(),s=e.clientY<r.top+20?-1:1;bk.forEach((b,i)=>{const f=b.firstElementChild;f.style.transitionDelay=(s<0?i:4-i)*50+'ms';if(on){f.style.transition='none';f.style.transform=`translateY(${s*102}%)`;f.offsetWidth;f.style.transition='';f.style.transitionDelay=(s<0?i:4-i)*50+'ms';f.style.transform='none'}else f.style.transform=`translateY(${s*102}%)`});if(on)search((a,b)=>word.textContent=a+b,'MENU',{gap:105})}));

/* ---------------------------------------------------------------- from page to page: squares of ink spread in a ring from where you tapped, the next page is behind them, and the picture flies along */
const views=Object.fromEntries($$('.view').map(v=>[v.id,v])),veil=$('#veil'),vx=veil.getContext('2d');let homeY=0,tap=null;
addEventListener('pointerdown',e=>tap=[e.clientX,e.clientY,performance.now()],{passive:true,capture:true});
const freeze=(v,y)=>{v.style.setProperty('--y',-y+'px');v.classList.add('fz')},thaw=v=>{v.classList.remove('fz','new');v.style.clipPath='';v.style.removeProperty('--y')};
/* a second copy of what is on the screen, and nothing more: for a jump inside the same page */
const double=v=>{const g=v.cloneNode(false),box=D.createElement('div'),o=$('.in0',v).getBoundingClientRect();g.removeAttribute('id');box.className='in0';g.append(box);
  for(const e of $$('.in0>*:not(main),.in0>main>*',v)){const r=e.getBoundingClientRect();if(r.bottom<-2||r.top>innerHeight+2)continue;const c=e.cloneNode(true),from=[e,...$$('canvas',e)],to=[c,...$$('canvas',c)];c.removeAttribute('id');$$('[id]',c).forEach(x=>x.removeAttribute('id'));
    from.forEach((k,i)=>{if(k.tagName==='CANVAS'&&k.width){to[i].width=k.width;to[i].height=k.height;to[i].getContext('2d').drawImage(k,0,0)}});c.style.cssText+=`;position:absolute;left:0;top:${r.top-o.top}px;width:${r.width}px;height:${r.height}px;margin:0`;box.append(c)}
  v.after(g);return g};
const change=(name,{y=0,pic,art,land,wait=0,said}={})=>{if(busy)return;const old=views[here],to=views[name],y0=scrollY;if(here==='home'&&name!=='home')homeY=y0;
  const at=v=>{const top=typeof y==='function'?y(v):y;return clamp(top,0,Math.max(0,$('.in0',v).scrollHeight-innerHeight))};
  const after=()=>{here=name;D.title=to.dataset.t0;yWas=scrollY;if(name==='home')hero.again&&hero.again();look();if(!said){try{history.pushState({p:name},'')}catch(e){}}const h=$('.h1',to);if(name!=='home'&&h)h.focus({preventScroll:true})};
  if(calm||!ink){old.hidden=true;to.hidden=false;if(!calm&&old!==to&&name!=='home')arm(to);$$('.wm',to).forEach(wide);scrollTo(0,at(to));after();return}
  busy=true;const sr=pic&&pic.getBoundingClientRect(),W=innerWidth,H=Math.max(innerHeight,R.clientHeight);art=art?art.cloneNode(true):pic&&$('.in>*',pic).cloneNode(true);D.body.style.minHeight=D.body.scrollHeight+'px';
  const from=old===to?double(old):old;freeze(from,y0);to.hidden=false;freeze(to,0);to.classList.add('new');const Y=at(to);freeze(to,Y);if(name!=='home'&&old!==to)arm(to);here=name;
  /* the picture leaves its place, grows, and lands in the next page */
  const spot=land&&land(to),dr=spot&&spot.getBoundingClientRect();if(pic&&spot&&dr.width&&dr.top<innerHeight*1.2&&dr.bottom>-200){const f=D.createElement('div');f.className='fly';art.removeAttribute('style');f.append(art);D.body.append(f);pic.style.visibility='hidden';spot.style.visibility='hidden';const round=e=>css('border-top-left-radius',e.matches('.pic')?$('.in',e):e),box=(r,e)=>({left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px',borderRadius:round(e)});
    f.animate([box(sr,pic),box(dr,spot)],{duration:900,delay:wait,easing:'cubic-bezier(.5,0,.12,1)',fill:'both'}).finished.then(()=>{spot.style.visibility='';pic.style.visibility='';f.remove()})}
  const from0=tap&&performance.now()-tap[2]<1500?tap:[W*.5,H*.5],ax=from0[0],ay=H-from0[1],far=Math.hypot(Math.max(ax,W-ax),Math.max(ay,H-ay))+450,seed=1+(Math.random()*40|0);
  /* the same dice as in the drawing: how big must the ring of ink be before this square shows the next page */
  const C=W/Math.round(W/(W<768?30:46)),n=Math.round(W/C),m=Math.ceil(H/C),need=new Float32Array(n*m);for(let j=0;j<m;j++)for(let i=0;i<n;i++)need[j*n+i]=100+Math.hypot((i+.5)*C-ax,(j+.5)*C-ay)+ink.dice(i+j*37,seed)*190;
  const s=Math.max(1,Math.min(dpr(),W<768?2:1.25));size(veil,W,H,s);veil.style.cssText=`display:block;width:${W}px;height:${H}px`;vx.clearRect(0,0,veil.width,veil.height);to.style.clipPath='path("M0 0")';let q=-wait/1050;const grow=bez(.55,.05,.45,.95);
  job(dt=>{q+=dt/1050;if(q<0)return;const r=mix(1,far,grow(clamp(q)));put('BLOCK',{mode:2,at:[ax,ay],rad:r,p:0,C,seed,acc:FIVE,S:s},veil,vx);let d='';for(let j=0;j<m;j++){let a=-1;for(let i=0;i<=n;i++){const on=i<n&&need[j*n+i]<=r;if(on){if(a<0)a=i}else if(a>=0){d+=`M${a*C-.5} ${H-j*C-C-.5}H${i*C+.5}V${H-j*C+.5}H${a*C-.5}Z`;a=-1}}}to.style.clipPath=`path("${d||'M0 0'}")`;
    if(q>=1||!ink){if(from===old){old.hidden=true;thaw(old)}else from.remove();thaw(to);scrollTo(0,Y);D.body.style.minHeight='';veil.style.display='none';busy=false;after();return false}})};
const travel=(id,a)=>{const wait=isOpen?90:0;open(false);if(id==='back'){const p=$('.pj .shot',views[here]),r=p.getBoundingClientRect();change('home',{y:homeY,wait,pic:r.bottom>60&&r.top<innerHeight?p:null,land:()=>phone.sc});return}
  if(views[id]&&id!=='home'){if(id===here)return;const ph=a&&a.closest('.ph'),p=ph?phone.sc:a&&$('.shot',a);change(id,{wait,pic:p,art:ph&&phone.art,land:v=>$('.pj .shot',v)});return}
  const inHome=id!=='end',name=inHome?'home':here,y=v=>{if(id==='home')return 0;const e=id==='end'?$('.s8',v):$('#'+id);return e.getBoundingClientRect().top-$('.in0',v).getBoundingClientRect().top};
  if(name===here){const top=y(views[here]);if(Math.abs(top-scrollY)<vh*1.4){scrollTo({top,behavior:calm?'auto':'smooth'});return}}change(name,{y,wait})};
D.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(!a||e.defaultPrevented||e.metaKey||e.ctrlKey)return;e.preventDefault();travel(a.getAttribute('href').slice(1),a)});
try{history.scrollRestoration='manual';history.replaceState({p:'home'},'')}catch(e){}
addEventListener('popstate',e=>{const p=e.state&&e.state.p||'home';tap=null;if(p!==here&&views[p])change(p,{y:p==='home'?homeY:0,said:true})});

/* ---------------------------------------------------------------- a small tag that follows the mouse */
const tip=$('#tip');if(mouse&&!calm){const s=$('span',tip);let x=0,y=0,X=0,Y=0,on=false,w=0,W=38,run=false;const tick=dt=>{const k=1-Math.exp(-dt/85);x+=(X-x)*k;y+=(Y-y)*k;w+=((on?W:38)-w)*(1-Math.exp(-dt/110));tip.style.transform=`translate(${x+16}px,${y+14}px)`;tip.style.width=w+'px';if(!on&&Math.abs(w-38)<.5){run=false;return false}};
  D.addEventListener('pointermove',e=>{X=e.clientX;Y=e.clientY;names.forEach(n=>n.mouse(X/vw-.5));const b=e.target.closest&&e.target.closest('[data-tip]');if(!!b!==on){on=!!b;tip.classList.toggle('on',on);if(on){s.textContent=b.dataset.tip;tip.style.width='auto';W=tip.offsetWidth;w=38;x=X;y=Y}}if(on&&!run){run=true;job(tick)}})}

/* ---------------------------------------------------------------- first screen: five colours walk through the menu like the leader of a film, the headline comes up, the name finds its letters */
const start=()=>{const nav=$$('#home .nav a'),logo=$('#home .logo'),name=logo.textContent,say=i=>{const a=nav[i],p=nav[i-1];if(p)fill(p,$('.fx',p),false,1);if(a)fill(a,$('.fx',a),true,-1)};let t=0,i=-1;
  job(dt=>{t+=dt;const k=Math.min(5,Math.floor(t/300));if(k===i)return;i=k;say(k);if(k<5)return;search((a,b)=>{logo.textContent=a;if(b){const s=D.createElement('s');s.textContent=b;logo.append(s)}},name,{gap:66});print($('.sub'));return false});
  /* every few seconds the last word melts into the next, as long as somebody can see it */
  const again=()=>{if(!D.hidden&&here==='home'&&!busy&&!isOpen&&scrollY<vh*.16&&hero.calm)hero.next();setTimeout(again,5400)};setTimeout(again,4300)};

/* ---------------------------------------------------------------- partners change places, one after the other */
const partners=()=>{const sl=$$('.s3>div'),all=$$('.s3 span').map(s=>s.innerHTML);let n=5;const swap=s=>{const o=s.lastElementChild,a=D.createElement('span'),q=n++%8;a.innerHTML=all[q%5].replace(/Partner \d/,'Partner '+(q+1));s.append(a);a.animate([{transform:'translateY(45px)',opacity:0},{transform:'none',opacity:1}],{duration:700,delay:340,easing:EXPO,fill:'backwards'});o.animate([{transform:'none',opacity:1},{transform:'translateY(-45px)',opacity:0}],{duration:700,easing:EXPO,fill:'forwards'}).finished.then(()=>o.remove())};
  const wave=()=>{if(here==='home'&&!busy){const r=sl[0].getBoundingClientRect();if(r.bottom>0&&r.top<innerHeight)sl.filter(s=>s.offsetWidth).forEach((s,i)=>setTimeout(()=>swap(s),i*367))}setTimeout(wave,4200)};setTimeout(wave,1600)};

/* ---------------------------------------------------------------- a few squares of ink wherever you tap. They turn dark to light and light to dark, and are gone */
const drops=[0,1,2].map(()=>{const c=D.createElement('canvas');c.className='drop';c.setAttribute('aria-hidden','true');return{c,x:c.getContext('2d'),on:false}});let drop=0;
const fall=(X,Y)=>{if(!ink||calm||busy)return;const d=drops[drop=(drop+1)%3],v=views[here],b=$('.in0',v).getBoundingClientRect(),w=vw<768?270:380,seed=Math.random()*40;let t=0;d.stop&&d.stop();$('.in0',v).append(d.c);d.c.style.cssText=`left:${X-b.left-w/2}px;top:${Y-b.top-w/2}px;width:${w}px;height:${w}px;display:block`;
  d.stop=job(dt=>{t+=dt/1100;const s=Math.min(2,dpr());size(d.c,w,w,s);if(t>=1||!put('BLOCK',{mode:3,at:[w/2,w/2],rad:soft(t)*(w*.5+120),p:0,C:w<300?15:19,seed:Math.round(seed),acc:FIVE,S:s},d.c,d.x)){d.c.remove();return false}})};
D.addEventListener('click',e=>{if(e.target.closest('#menu,a,button,input,form,.s1'))return;if(e.clientX||e.clientY)fall(e.clientX,e.clientY)});

/* ---------------------------------------------------------------- one sheet: its age is drawn once, for the whole length of the page, so no two places are alike. Every section carries on where the last one stopped */
const lay=v=>{if(!ink||!v||v.hidden)return;const o=$('.in0',v).getBoundingClientRect().top,home=v===views.home,w=innerWidth,L=home?$$('.s1,.s2,.ph,.s5,.qt .st,.s6,.wr .st,.s8',v):[$('.in0',v)],add=Object.keys(views).indexOf(v.id)*5170;
  for(const e of L){let a=$(':scope>.age',e);if(!a){a=D.createElement('div');a.className='age';a.setAttribute('aria-hidden','true');e.append(a)}const at=(e.matches('.st')?e.parentNode:e).getBoundingClientRect().top-o+add,h=e.offsetHeight,n=Math.ceil(h/700);while(a.children.length>n)a.lastChild.remove();while(a.children.length<n)a.append(D.createElement('canvas'));
    [...a.children].forEach((c,i)=>{const y=i*700,hh=Math.min(700,h-y);c.style.cssText=`top:${y}px;height:${hh}px`;size(c,w<768?w/2:w/4,hh,1);put('AGE',{box:[w,hh],y0:at+y,top:y,full:h,deep:e.matches('.s1,.in0')?0:1,seed:0,dk:e.matches('.dark,.st')?1:0},c,c.getContext('2d'))})}};
/* the same water, seen in the paper: behind the words of every section lies one drawing as big as the window. Rings rise in it while you scroll and where your hand is, and sink again */
const tides=[];const shore=v=>{if(!ink||!v||v.hidden)return;const home=v===views.home;for(const e of home?$$('.s1,.s2,.ph,.s5,.s6',v):[$('.in0',v)]){if($(':scope>.tide',e))continue;const d=D.createElement('div'),c=D.createElement('canvas');d.className='tide';d.setAttribute('aria-hidden','true');d.append(c);e.prepend(d);tides.push({e,d,c,x:c.getContext('2d'),v,dk:e.matches('.dark')?1:0,seed:tides.length*.173,fix:e.matches('.s1'),on:false,t:tides.length*9})}};
things.push(dt=>{if(!ink||!water||busy)return false;let more=false;for(const o of tides){const a=clamp(wet*1.15),quiet=a<.012&&!water.top;if(quiet||o.v!==views[here]){if(o.on){o.on=false;o.c.style.visibility='hidden'}continue}const r=o.e.getBoundingClientRect();if(r.bottom<2||r.top>vh-2)continue;const b=o.c.getBoundingClientRect(),near=swell(b)>.012;if(a<.012&&!near){if(o.on){o.on=false;o.c.style.visibility='hidden'}continue}
  o.t+=dt*.001;const s=Math.max(.5,Math.min(vw<768?1:dpr(),Math.sqrt(9e5/(b.width*b.height))));size(o.c,b.width,b.height,s);if(!put('TIDE',{...(near?float(b):{W:ink.still,sw:[1,1,0,0]}),y0:o.fix?0:b.top-r.top,full:r.height,amp:ease(0,1,a),dk:o.dk,seed:o.seed,S:s,t:o.t},o.c,o.x))return false;if(!o.on){o.on=true;o.c.style.visibility='visible'}more=true}return more});
/* the finest grain, one small tile of pure chance */
if(ink){const c=D.createElement('canvas'),x=c.getContext('2d'),n=192;c.width=c.height=n;const d=x.createImageData(n,n);let s=11;for(let i=0;i<n*n;i++){s=Math.imul(s^s>>>15,2246822519)+i|0;const r=((s^s>>>13)>>>0)/4294967296-.5,b=r>0?235:25;d.data.set([b,b-3,b-9,Math.abs(r)**1.6*62],i*4)}x.putImageData(d,0,0);c.toBlob(b=>b&&R.style.setProperty('--grain',`url(${URL.createObjectURL(b)})`))}

/* ---------------------------------------------------------------- 2 the page that sets itself: a strict grid, three pictures, one text. Every step the pictures take new places in the grid and the words run around them */
const page=(()=>{const sec=$('.fw'),f=$('.fld',sec),pics=$$('.cut',sec),say=$('.say',sec),no=$('.fw .no');
  const PLACES={6:[[[0,12,0,0],[0,12,0,0],[1,6,5,6]],[[6,8,0,0],[0,5,3,7],[4,0,2,3]],[[4,0,2,4],[0,4,2,3],[3,7,3,5]],[[4,9,2,3],[0,12,0,0],[0,0,6,4]]],
    12:[[[0,8,3,4],[3,12,4,0],[7,4,5,8]],[[9,8,3,4],[0,5,4,7],[9,0,3,5]],[[0,0,3,5],[4,7,3,5],[8,5,4,7]],[[9,8,3,4],[7,12,2,0],[0,0,6,8]]]};
  let n=6,W=0,H=0,X=[],Y=[],lh=0,sp=0,cap=0,k=-1,now=null,from,t=1e9,run=false;const words=[];
  const split=e=>{const w=D.createTreeWalker(e,4),T=[];while(w.nextNode())T.push(w.currentNode);for(const x of T){const frag=D.createDocumentFragment();for(const s of x.data.split(/(\s+)/)){if(!s)continue;if(!s.trim()){frag.append(' ');continue}const i=D.createElement('span');i.className='w';i.textContent=s;frag.append(i);words.push(i)}x.replaceWith(frag)}};
  /* lines from top to bottom; where a picture stands, the line goes on behind it, level with its top. The last three words stay together */
  const flow=P=>{const gut=vw<768?12:18,min=W*(vw<768?.43:.30),N=words.length,S=P.filter(q=>q[2]>=4&&q[3]>=4),need=i=>i===N-3?X[i]+X[i+1]+X[i+2]+2*sp:X[i];let i=0,y=0,g=0;while(i<N&&y<H+lh*6&&g++<300){const s=S.find(q=>q[1]>y+lh*.2&&q[1]<y+lh*1.02+9);if(s)y=Math.max(y,s[1]-cap);let free=[[0,W]],set=false;for(const[a,b,c,d]of S){if(b>y+lh*1.02+9||b+d+gut*.55<y+lh*.16)continue;free=free.flatMap(([l,r])=>[[l,Math.min(r,a-gut)],[Math.max(l,a+c+gut),r]].filter(([l,r])=>r-l>1))}
      for(const[l,r]of free){if(r-l<min)continue;let x=l;while(i<N&&(x+need(i)<=r||x===l&&need(i)>r-l)){words[i].style.transform=`translate(${x.toFixed(1)}px,${(y+Y[i]).toFixed(1)}px)`;x+=X[i]+sp;i++;set=true}if(i>=N)break}y+=set?lh:lh*.2}};
  const px=([a,b,c,d])=>[a*W/n,b*H/12,c*W/n,d*H/12].map((v,i)=>i>1?Math.max(0,v-(i===2&&a+c<n?0:0)):v);
  const show=P=>{now=P;pics.forEach((e,i)=>{const[a,b,c,d]=P[i];e.style.transform=`translate(${a}px,${b}px)`;e.style.width=c+'px';e.style.height=d+'px'});flow(P)};
  const move=bez(.62,0,.10,1),tick=dt=>{t+=dt;const to=PLACES[n][k].map(px);show(to.map((q,i)=>q.map((v,j)=>mix(from[i][j],v,move((t-i*70)/820)))));if(t>1000){show(to);run=false;return false}};
  const go=i=>{if(i===k||!W)return;const first=k<0;k=i;no.textContent=i+1;if(first||calm){show(PLACES[n][k].map(px));return}from=now;t=0;if(!run){run=true;job(tick)}};
  split(say);
  return{fit(){n=vw<768?6:12;W=f.clientWidth;H=f.clientHeight;if(!W)return;const st=getComputedStyle(say);lh=parseFloat(st.lineHeight);sp=parseFloat(st.fontSize)*.24;X=words.map(e=>e.offsetWidth);f.classList.add('set');
    /* two typefaces, one line to stand on */
    const foot=words.map(e=>{const i=D.createElement('i');i.style.cssText='display:inline-block;width:0;height:0';e.append(i);return i}),B=foot.map((i,k)=>i.getBoundingClientRect().bottom-words[k].getBoundingClientRect().top);foot.forEach(i=>i.remove());const b0=B[1];{const c=plate()[1];c.font=`380 ${st.fontSize} NR`;cap=b0-c.measureText('H').actualBoundingBoxAscent}Y=words.map((e,k)=>b0-B[k]-(e.closest('sup')?parseFloat(st.fontSize)*.40:0));f.style.setProperty('--n',n);pics.forEach((e,i)=>{const A=PLACES[n].map(p=>px(p[i])),b=e.firstElementChild;b.style.width=Math.max(...A.map(q=>q[2]))+'px';b.style.height=Math.max(...A.map(q=>q[3]))+'px';const o=films.get(b);if(o)o.fit()});f.classList.add('set');if(k>=0){run&&(t=1e9);show(PLACES[n][k].map(px))}else go(0)},
    aim(){if(calm||!W)return;const r=sec.getBoundingClientRect();if(r.bottom<-vh||r.top>vh*1.3)return;go(Math.min(3,Math.floor(Math.max(0,-r.top/vh-.06)/.60)))}}})();

/* ---------------------------------------------------------------- everything that listens to the scroll */
let was=0,was2=0;
const look=()=>{fit();if(busy)return;edgeAim();heads.forEach(h=>h.aim());names.forEach(n=>n.aim());if(here==='home'){page.aim();way();giant.aim();if(!mouse&&!calm){const y=scrollY,dir=y>=was?1:-1,mid=vh*.5;for(const r of rows){if(r.li.classList.contains('open'))continue;const b=r.b.getBoundingClientRect(),on=b.top<=mid&&b.bottom>mid;if(on!==r.li.classList.contains('hot'))fill(r.li,r.f,on,on?dir:-dir)}was=y}}wake()};
addEventListener('scroll',()=>{if(isOpen&&mouse&&Math.abs(scrollY-was2)>140)open(false);warm();look()},{passive:true});M.addEventListener('click',()=>was2=scrollY);

/* ---------------------------------------------------------------- a new drawing board, if the phone took the old one */
addEventListener('inklost',()=>{ink=null;const back=()=>{if(D.hidden){D.addEventListener('visibilitychange',back,{once:true});return}try{ink=INK_MAKE()}catch(e){}if(!ink){R.classList.remove('gl');R.classList.add('nogl');$$('.lit').forEach(b=>b.classList.remove('lit'));return}fill0();hero.build();lay(views[here]);heads.forEach(h=>h.build(true));plain.forEach(o=>{o.rest();o.ready=false});phone.reset();giant.reset();films.forEach(f=>f.reset());names.forEach(n=>n.w.offsetHeight&&n.build());rows.forEach(r=>r.li.classList.contains('open')&&r.show(true));edges.forEach(e=>e.p=-1);look()};setTimeout(back,250)});

/* ---------------------------------------------------------------- start */
Object.values(views).forEach(feel);feel(M);$$('.film').forEach(film);
if(!calm){if(mouse)D.addEventListener('pointermove',e=>{if(water&&!busy){water.hand(e.clientX,e.clientY);wake()}},{passive:true});else{D.addEventListener('touchstart',e=>{if(!water)return;water.lift();water.hand(e.touches[0].clientX,e.touches[0].clientY)},{passive:true});D.addEventListener('touchmove',e=>{if(!water||busy)return;water.hand(e.touches[0].clientX,e.touches[0].clientY);wake()},{passive:true});for(const k of['touchend','touchcancel'])D.addEventListener(k,()=>water&&water.lift(),{passive:true})}}
$$('.ad .sm').forEach(b=>{const L=b.dataset.swap.split(',');let i=0;const next=()=>films.get(b).swap(`img/${L[i=(i+1)%L.length]}.webp`);b.addEventListener('click',next);b.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();next()}})});
$$('form').forEach(f=>f.addEventListener('submit',e=>{e.preventDefault();$('small',f).textContent='This is a test page. Nothing is sent.'}));
small=scrollY>40||vw<768;sq=small?500:0;barSize();
phone.run=play($('.ph'),SCORE,{blur:0,length:.72,keys:{phone:['28','29','s3','s4'],desktop:['22','23','s3','s4']},see:phone.see});
addEventListener('resize',()=>{barSize();if(innerWidth===vw){if(Math.abs(innerHeight-vh)>160){vh=innerHeight;look()}return}vw=innerWidth;vh=innerHeight;fit();if(water)water.fit(vw,vh);const v=views[here];page.fit();lay(v);hero.build();heads.forEach(h=>v.contains(h.e)&&h.build(true));plain.forEach(o=>{o.rest();o.ready=false});phone.fit();names.forEach(n=>v.contains(n.w)&&n.build());edges.forEach(e=>e.p=-1);$$('.film',v).forEach(e=>films.get(e).fit());look();rows.forEach(r=>r.li.classList.contains('open')&&r.show(true))});
const fonts=D.fonts?Promise.race([Promise.all([D.fonts.load('800 40px MR'),D.fonts.load('380 40px NR'),D.fonts.load('600 20px MR'),D.fonts.load('400 20px NT'),D.fonts.load('400 13px MO')]),new Promise(r=>setTimeout(r,4000))]):Promise.resolve();
fonts.catch(()=>{}).then(()=>{page.fit();if(calm)names.forEach(n=>wide(n.w));else{fill0();hero.build();lay(views.home);shore(views.home);arm(views.home);pre.observe($('.ph'));start();partners();['BLOCK','PHOTO','PAINT','SITE','GLASS'].forEach((n,i)=>setTimeout(()=>{try{ink&&ink[n]()}catch(e){}},2050+i*210));setTimeout(giant.warm,3500)}look()});
/* wheel: same distance, soft landing. Touch and trackpad stay as they are. */
if(mouse&&!calm){let run=0,to=0,from=0,t0=0,lst=0,wh=0;const step=n=>{const u=Math.min(1,(n-t0)/750);scrollTo(0,from+(to-from)*(u>=1?1:1-2**(-10*u)));run=u<1&&!busy?requestAnimationFrame(step):0};addEventListener('wheel',e=>{if(e.ctrlKey||e.shiftKey||e.deltaX)return;if(busy){e.preventDefault();return}const n=performance.now(),d=e.deltaY*(e.deltaMode===1?40:1);if(n-lst>160)wh=Math.abs(d)>=50;lst=n;if(!wh||e.target.closest('.ls'))return;e.preventDefault();from=scrollY;to=clamp((run?to:from)+d,0,R.scrollHeight-innerHeight);t0=n;run||(run=requestAnimationFrame(step))},{passive:false});for(const t of['keydown','pointerdown'])addEventListener(t,()=>{cancelAnimationFrame(run);run=0},{passive:true})}
})();
