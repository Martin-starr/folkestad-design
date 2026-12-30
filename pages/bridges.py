"""Seventy small bridges in one line each, no two the same. Pure drawing: 200 wide, water at y = 60."""
import random,math
def bridge(i,r):
    k=['beam','arch','truss','deck','susp','stay','multi','bow','stone','swing'][i%10]; W=200; y=30; a,b=r.uniform(6,14),r.uniform(186,194); L=b-a; P=[]
    if k=='beam':
        n=r.choice((2,3,4)); P+=[f'M{a-4:.0f} {y+4:.1f}H{b+4:.0f}']+[f'M{a+L*j/(n+1):.1f} {y+4:.1f}V60' for j in range(1,n+1)]
    elif k=='arch':
        h=r.uniform(20,26); P+=[f'M{a:.0f} 58Q100 {58-2*h:.1f} {b:.0f} 58']; m=r.choice((7,9,11)); 
        for j in range(1,m): t=j/m; x=a+L*t; ya=58-4*h*t*(1-t); P.append(f'M{x:.1f} {y:.1f}V{ya:.1f}')
    elif k=='truss':
        m=r.choice((6,8,10)); t=y-r.uniform(15,19); P+=[f'M{a:.0f} {y:.1f}L{a+L/m:.1f} {t:.1f}H{b-L/m:.1f}L{b:.0f} {y:.1f}']; z=''
        for j in range(1,m): x=a+L*j/m; P.append(f'M{x:.1f} {t:.1f}V{y:.1f}'); 
        for j in range(1,m-1): x=a+L*j/m; up=j<m/2; P.append(f'M{x:.1f} {(t if up else y):.1f}L{x+L/m:.1f} {(y if up else t):.1f}')
        P+=[f'M{a:.0f} {y:.1f}V60M{b:.0f} {y:.1f}V60']
    elif k=='deck':
        m=r.choice((8,10,12)); d=y+r.uniform(10,13); P+=[f'M{a:.0f} {y:.1f}L{a+L/m:.1f} {d:.1f}H{b-L/m:.1f}L{b:.0f} {y:.1f}']; q=''.join(f'{"M" if j==1 else "L"}{a+L*j/m:.1f} {(d if j%2 else y):.1f}' for j in range(1,m)); P+=[q,f'M{a+L*.3:.1f} {d:.1f}V60M{a+L*.7:.1f} {d:.1f}V60']
    elif k=='susp':
        x1,x2=a+L*.2,b-L*.2; t=y-r.uniform(19,23); P+=[f'M{x1:.1f} {t-2:.1f}V60M{x2:.1f} {t-2:.1f}V60',f'M0 {y-2:.1f}L{x1:.1f} {t:.1f}Q100 {2*y-t-6:.1f} {x2:.1f} {t:.1f}L200 {y-2:.1f}']; m=r.choice((8,10)); c=2*y-t-6
        for j in range(1,m): u=j/m; x=x1+(x2-x1)*u; yy=(1-u)**2*t+2*u*(1-u)*c+u*u*t; P.append(f'M{x:.1f} {yy:.1f}V{y:.1f}')
    elif k=='stay':
        x=a+L*r.choice((.35,.5,.65)); t=5; n=r.choice((4,5,6)); P+=[f'M{x:.1f} {t}V60']
        for j in range(1,n+1): P.append(f'M{x-(x-4)*j/n:.1f} {y:.1f}L{x:.1f} {t+j*1.6:.1f}L{x+(196-x)*j/n:.1f} {y:.1f}')
    elif k in('multi','stone'):
        n=r.choice((3,4,5)); w=200/n; q=''.join(f'M{j*w+5:.1f} 60V{y+14:.1f}A{w/2-5:.1f} {(w/2-5)*(.55 if k=="stone" else .36):.1f} 0 0 1 {(j+1)*w-5:.1f} {y+14:.1f}V60' for j in range(n)); cr=y+14-(w/2-5)*(.55 if k=='stone' else .36); P+=[q,f'M0 {cr-4:.1f}H200',f'M0 {cr-8.5:.1f}H200']+[f'M{j*w:.1f} {cr-4:.1f}V60' for j in range(1,n)]
    elif k=='bow':
        h=r.uniform(20,25); P+=[f'M{a:.0f} {y:.1f}Q100 {y-2*h:.1f} {b:.0f} {y:.1f}']; m=r.choice((7,8,10))
        for j in range(1,m): t=j/m; P.append(f'M{a+L*t:.1f} {y-4*h*t*(1-t):.1f}V{y:.1f}')
        P.append(f'M{a:.0f} {y:.1f}V60M{b:.0f} {y:.1f}V60')
    else:
        P+=[f'M100 {y-16:.1f}V60M{a+L*.2:.1f} {y:.1f}H{b-L*.2:.1f}M{a+L*.2:.1f} {y:.1f}L100 {y-16:.1f}L{b-L*.2:.1f} {y:.1f}',f'M{a+L*.16:.1f} {y:.1f}V60M{b-L*.16:.1f} {y:.1f}V60']; P.append(f'M{a+L*.35:.1f} {y-8:.1f}V{y:.1f}M{b-L*.35:.1f} {y-8:.1f}V{y:.1f}')
    return ''.join(P)
def seventy(n=70):
    r=random.Random(1978); B=[bridge(i,r) for i in range(n)]; rows=[B[i:i+10] for i in range(0,n,10)]; [r.shuffle(q) for q in rows]; q=[d for w in rows for d in w]
    for i in range(1,n):      # never two of a kind side by side
        pass
    return q
if __name__=='__main__':
    s=seventy(); print(len(s),sum(map(len,s))//1024,'KB'); open('/tmp/b.html','w').write('<style>body{margin:20px;background:#12333d;display:grid;grid-template-columns:repeat(10,1fr);gap:22px 0}svg{fill:none;stroke:#e6eef0;stroke-width:1.4;overflow:visible}</style>'+''.join(f'<svg viewBox="0 0 200 66"><path d="M0 30H200{d}"/></svg>' for d in s)+'<title>ok</title>')
