"""single.py <slug> ...  one html file with pictures and fonts inside; opens without internet"""
import re,sys,os,base64,json
NAMES=dict(sureline='Sureline Finishing',excel='Excel Powder Coatings',gariebevan='Garie Bevan Coatings',surepowder='Sure Powder Coatings',morayblast='Moray Blast')
for s in sys.argv[1:]:
    D=f'/root/site/{s}/'; h=open(D+'index.html').read()
    F={f:base64.b64encode(open(D+f,'rb').read()).decode() for f in sorted(os.listdir(D)) if f.endswith(('.webp','.woff2'))}
    h=re.sub(r'<link rel="preload"[^>]*>\n?','',h)
    faces=re.findall(r'@font-face\{[^}]*\}',h)
    for f in faces: h=h.replace(f,'')
    i=h.index('<body'); j=h.index('<script',i); head,mid,tail=h[:i],h[i:j],h[j:]
    # tags that name a file wait for the pictures
    mid=re.sub(r'\b(src|srcset)="(?!data:)([^"]*\.webp[^"]*)"',r'data-f-\1="\2"',mid)
    rest=re.sub(r'<script.*?</script>','',tail,flags=re.S); assert '.webp' not in rest,s
    shim='''<script>(()=>{const F=%s,U={},u=n=>{if(!(n in F))return n;if(!U[n]){const b=atob(F[n]),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);F[n]=1;U[n]=URL.createObjectURL(new Blob([a],{type:n.endsWith('.webp')?'image/webp':'font/woff2'}))}return U[n]};
const st=document.createElement('style');st.textContent=%s.replace(/url\\(([^)]+)\\)/g,(m,n)=>'url('+u(n)+')');document.head.append(st);
const d=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');Object.defineProperty(HTMLImageElement.prototype,'src',{...d,set(v){d.set.call(this,u(String(v)))}});
const S=v=>v.split(',').map(p=>{const[n,...r]=p.trim().split(/\\s+/);return[u(n),...r].join(' ')}).join(', ');
document.querySelectorAll('source[data-f-srcset],img[data-f-srcset]').forEach(e=>{e.setAttribute('srcset',S(e.getAttribute('data-f-srcset')))});
document.querySelectorAll('img[data-f-src]').forEach(e=>{e.src=e.getAttribute('data-f-src')})})()</script>
'''%(json.dumps(F,separators=(',',':')),json.dumps(''.join(faces)))
    o=f'/root/standalone/{NAMES[s]}.html'; open(o,'w').write(head+mid+shim+tail); print(o,round(os.path.getsize(o)/1e6,1),'MB; relative links:',set(re.findall(r'href="((?!http|#|tel:|mailto:|data:)[^"]*)"',h)))
