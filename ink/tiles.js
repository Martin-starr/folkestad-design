/* Big type against small type. Each tile is two words: one in the heavy grotesque, one in the old roman. One of them fills the tile, the other waits in the corner, and every time the page sets itself anew they change places.
   Behind the big word stands the same word again and again, like sheets in a pile; the pile opens when the tile has landed. Drawn letter by letter at the size it has, so it is sharp at every moment. Nothing here reacts to the mouse. */
window.TILES=(cv,{words})=>{
const x=cv.getContext('2d'),INK='#1e2027',ICE='#e9e6df',HEAVY='800 1px MR',ROMAN='380 1px NR',MONO='400 1px MO';
const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),mix=(a,b,t)=>a+(b-a)*t,soft=t=>{t=clamp(t);return t*t*(3-2*t)},out=t=>1-(1-clamp(t))**3.2;
let W=0,H=0,s=1,holes=null,holesL=null,sheet=null;
const measure=(t,f)=>{x.font=f.replace('1px','200px');const m=x.measureText(t),low=x.measureText('x').actualBoundingBoxAscent/200;return{t,f,low,l:m.actualBoundingBoxLeft/200,r:m.actualBoundingBoxRight/200,a:m.actualBoundingBoxAscent/200,d:m.actualBoundingBoxDescent/200}};
let L=[];
const set=(q,px)=>{x.font=q.f.replace('1px',px+'px')};
/* what a word needs to fill a box, and where it stands then. Ink to ink, not box to box */
const big=(q,w,h,g,top)=>{const p=Math.min((w-2*g)/(q.l+q.r),(h-g-top)/(q.a+q.d));return{px:p,x:g+q.l*p,y:h-g-q.d*p}},small=(q,g,p)=>({px:p,x:g+q.l*p,y:g+Math.max(q.a,.70)*p});
/* rect: where the tile is now, in px · turn 0 upright, 1 a quarter turn · who 0 the heavy word is big, 1 the roman one · open 0..1 the pile */
const tile=(o,[X,Y,w,h],turn,who,open)=>{if(w<3||h<3)return;const on=o.kind==='frame'?ICE:INK;x.save();x.translate(X,Y);x.beginPath();x.rect(0,0,w,h);x.clip();
  if(o.kind==='frame'){x.fillStyle='#14161b';x.fillRect(0,0,w,h)}else if(o.kind==='paper'&&sheet){x.save();x.translate(-X*.0-o.at[0],-o.at[1]);x.fillStyle=sheet;x.fillRect(o.at[0],o.at[1],w,h);x.restore()}else{x.fillStyle=o.kind==='paper'?'#e7e3d9':o.c;x.fillRect(0,0,w,h);if(sheet){x.save();x.globalCompositeOperation='multiply';x.globalAlpha=.55;x.translate(-o.at[0],-o.at[1]);x.fillStyle=sheet;x.fillRect(o.at[0],o.at[1],w,h);x.restore()}}
  const a=turn*Math.PI/2,bw=mix(w,h,turn),bh=mix(h,w,turn),m=Math.min(bw,bh),g=clamp(m*.055,7,18),sm=clamp(m*.105,12.5,30),top=g+sm*1.34+3;
  x.translate(w/2,h/2);x.rotate(-a);x.translate(-bw/2,-bh/2);
  const A=[big(o.a,bw,bh,g,top),small(o.a,g,sm)],B=[small(o.b,g,sm*1.12),big(o.b,bw,bh,g,top)],go=(p,q,t)=>({px:p.px*(q.px/p.px)**t,x:mix(p.x,q.x,t),y:mix(p.y,q.y,t)}),pa=go(A[0],A[1],who),pb=go(B[0],B[1],who);
  x.fillStyle=on;const main=who<.5?[o.a,pa]:[o.b,pb],[q,p]=main;
  /* the pile behind: every sheet shows a strip of its word, from the waist up, and every strip is lower than the one before */
  if(open>.01){const gap=Math.max(1.5,p.px*.022),foot=q.low*.46*p.px;let y=p.y-q.a*p.px-gap,e=q.a*p.px-foot;set(q,p.px);for(let i=0;i<9&&y-top>2;i++){let z=Math.min(e*out(open*1.9-i*.17),y-top);if(z<.8)break;x.save();x.beginPath();x.rect(0,y-z,bw,z);x.clip();x.fillText(q.t,p.x,y+foot);x.restore();y-=z+gap;e*=.72}}
  for(const[q,p]of[[o.a,pa],[o.b,pb]]){set(q,p.px);x.fillText(q.t,p.x,p.y)}
  /* its size, like in a book of type samples */
  if(bw>150&&bh>120){x.globalAlpha=.62;x.font=MONO.replace('1px','10.5px');x.textAlign='right';x.fillText(`${who<.5?'MR':'NR'} ${Math.round(p.px)}`,bw-g,g+8.5);x.textAlign='left';x.globalAlpha=1}
  x.setTransform(s,0,0,s,0,0);
  const t=o.kind==='frame'?holesL:holes;if(t){x.save();x.translate(X-o.at[0]*.7,Y-o.at[1]*.3);x.fillStyle=t;x.fillRect(o.at[0]*.7,o.at[1]*.3,w,h);x.restore()}
  if(o.kind==='frame'){x.strokeStyle='#ffffff3d';x.lineWidth=1;x.strokeRect(X+.5,Y+.5,w-1,h-1)}x.restore()};
return{
  fit(w,h,paper){W=w;H=h;s=Math.min(3,devicePixelRatio||1);if(w*h*s*s>5e6)s=Math.sqrt(5e6/(w*h));cv.width=Math.round(w*s);cv.height=Math.round(h*s);cv.style.width=w+'px';cv.style.height=h+'px';L=words.map(o=>({...o,a:measure(o.a,HEAVY),b:measure(o.b,ROMAN)}));
    const pat=(im,px)=>{if(!im||!im.naturalWidth)return null;const p=x.createPattern(im,'repeat'),k=px/im.naturalWidth;try{p.setTransform(new DOMMatrix([k,0,0,k,0,0]))}catch(e){}return p};sheet=pat(paper,innerWidth<768?390:1440);holes=pat(this.worn,320);holesL=pat(this.wornD,320)},
  worn:null,wornD:null,
  /* P: three places. F, T: what every tile was and becomes: {turn, who}. t: how far on its way, 0..1 · u: the pile, 0..1 */
  draw(P,F,T,t,u){x.setTransform(s,0,0,s,0,0);x.clearRect(0,0,W,H);L.forEach((o,i)=>tile(o,P[i],mix(F[i].turn,T[i].turn,t[i]),mix(F[i].who,T[i].who,t[i]),u[i]))}}};
