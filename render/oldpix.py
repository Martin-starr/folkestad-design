"""The tired website, drawn the way it really looked: few pixels, no smoothing, 256 colours. Then blown up so the pixels show.
   python oldpix.py            writes old/old-wall.png, old-wall-p.png, old-sign.png, old-sign-p.png, old-sheet.png"""
import os,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); L='/usr/share/fonts/truetype/liberation/Liberation'
FT={}
def font(n,s): return FT.setdefault((n,s),ImageFont.truetype(L+n+'.ttf',s))
CREAM,NAVY,RED,LINK,GREY=(239,230,196),(36,64,126),(166,31,31),(26,47,191),(201,195,174)
class Page:
    def __init__(s,w,h,bg=CREAM): s.w,s.h=w,h; s.im=Image.new('RGB',(w,h),bg); s.d=ImageDraw.Draw(s.im); s.d.fontmode='1'
    def t(s,x,y,txt,f='Serif-Regular',z=12,c=(0,0,0),an='l',ul=False,sh=None,sp=0):
        """text, unsmoothed, every letter on whole pixels as it was. y is the baseline"""
        F=font(f,z); G=s.glyphs(txt,f,z,sp); wd=sum(q[1] for q in G); x=round(x-(wd if an=='r' else wd/2 if an=='m' else 0))
        def put(dx,dy,col):
            q=x+dx
            for ch,(l,a_) in zip(txt,G): s.d.text((q-l,y+dy),ch,col,font=F,anchor='ls'); q+=a_
        if sh: put(sh[0],sh[0],sh[1])
        put(0,0,c)
        if ul: s.d.line([(x,y+2),(x+wd-1,y+2)],fill=c)
        return x,x+wd
    def glyphs(s,txt,f,z,sp=0):
        """for each letter: where its ink starts, and how far to the next. Small type gets the same gap between all letters, like a bitmap font"""
        F=font(f,z); out=[]; gap=1 if z<17 else 2
        for i,ch in enumerate(txt):
            if z>=22 or ch==' ': out.append((0,(max(1,int(F.getlength(ch,mode='1')+.5)) if z>=22 else max(3,round(z*.30)))+sp)); continue
            m=Image.new('1',(z*3,z*3)); d=ImageDraw.Draw(m); d.fontmode='1'; d.text((z,z*2),ch,1,font=F,anchor='ls'); bb=m.getbbox() or (z,0,z+1,0); out.append((bb[0]-z,bb[2]-bb[0]+gap+sp))
        return out
    def box(s,x,y,w,h,fill=None,up=None,b=2,lo=None,hi=None):
        if fill: s.d.rectangle((x,y,x+w-1,y+h-1),fill=fill)
        if up is not None:
            hi=hi or (255,250,226); lo=lo or (128,122,104); a,c=(hi,lo) if up else (lo,hi)
            for i in range(b): s.d.line([(x+i,y+h-1-i),(x+i,y+i),(x+w-1-i,y+i)],fill=a); s.d.line([(x+i+1,y+h-1-i),(x+w-1-i,y+h-1-i),(x+w-1-i,y+i+1)],fill=c)
    def band(s,y0,y1,a=(36,64,126),b=(106,143,202)):
        """a gradient in few colours, dithered"""
        M=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16; n=7; t=(np.arange(y0,y1)-y0)/(y1-y0-1)*(n-1); T=np.tile(M,(len(t)//4+1,s.w//4+1))[:len(t),:s.w]; k=np.floor(t[:,None]+T).clip(0,n-1)/(n-1); g=np.array(a)*(1-k[...,None])+np.array(b)*k[...,None]; s.im.paste(Image.fromarray(g.astype(np.uint8)),(0,y0)); s.d=ImageDraw.Draw(s.im); s.d.fontmode='1'
    def broken(s,x,y,k=1):
        """the picture that never loaded"""
        s.box(x,y,16*k,18*k,(255,255,255),False,1,(150,150,150),(214,214,214))
        for i in range(8):
            for q in(0,1): s.d.rectangle((x+(3+i+q)*k,y+(4+i)*k,x+(3+i+q)*k+k-1,y+(4+i)*k+k-1),fill=(208,24,20)); s.d.rectangle((x+(11-i+q)*k-k,y+(4+i)*k,x+(11-i+q)*k-1,y+(4+i)*k+k-1),fill=(208,24,20))
    def counter(s,x,y,num='004127',k=1,on=(70,236,72),ground=(12,12,12)):
        """seven-segment digits, one little picture each"""
        W,H=9*k,15*k; cw=W+4*k; s.box(x,y,cw*len(num)+4*k+4,H+6*k+4,ground,False,2,(110,108,100),(232,226,205)); off=tuple(int(g*.95+o*.05) for g,o in zip(ground,on)); SEG=dict(a=(2,0,6,2),b=(7,2,9,7),c=(7,8,9,13),d=(2,13,7,15),e=(0,8,2,13),f=(0,2,2,7),g=(2,7,7,8)); D={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg'}
        for i,ch in enumerate(num):
            X=x+2+3*k+i*cw; Y=y+2+3*k
            for q,(a,b,c,e) in SEG.items(): s.d.rectangle((X+a*k,Y+b*k,X+max(c,a+1)*k-1,Y+max(e,b+1)*k-1),fill=on if q in D[ch] else off)
        return cw*len(num)+4*k+4
    def button(s,x,y,txt,z=13,px=9,py=6,fill=(243,221,134),c=(180,72,62)):
        w=sum(q[1] for q in s.glyphs(txt,'Sans-Bold',z))+2*px; h=z+2*py; s.box(x,y,w,h,fill,True,2,(158,142,86),(250,240,186)); s.t(x+px,y+py+round(z*.83),txt,'Sans-Bold',z,c); return w,h
    def nav(s,xr,y,items,z=10,px=8,py=4,gap=3):
        ws=[sum(q[1] for q in s.glyphs(i,'Sans-Bold',z))+2*px for i in items]; x=xr-sum(ws)-gap*(len(ws)-1)
        for i,w in zip(items,ws): s.box(x,y,w,z+2*py+1,(217,212,195),True,1); s.t(x+px,y+py+round(z*.85),i,'Sans-Bold',z,LINK,ul=True); x+=w+gap
    def rule(s,x0,x1,y,h=4,n=10):
        for i,x in enumerate(range(x0,x1,n)): s.d.rectangle((x,y,min(x+n,x1)-1,y+h-1),fill=[(194,32,32),(255,225,74),(36,64,126)][i%3])
    def save(s,n,k): a=np.asarray(s.im)[...,::-1]; cv2.imwrite(f'{HERE}/old/old-{n}.png',cv2.resize(a,(s.w*k,s.h*k),interpolation=cv2.INTER_NEAREST)); print(n,s.w,s.h,'x',k)
def wall():      # 2 css px to a pixel. Only what is right of the wet edge is ever seen
    p=Page(720,450); r=706; p.t(r,167,'Dripwell & Sons','Serif-Bold',33,RED,'r'); p.t(r,189,'Plumbing * Heating * Since 1978','Sans-Bold',11,NAVY,'r')
    p.box(r-118,200,118,62,(246,241,223),False,2); p.broken(r-110,208); p.t(r-88,220,'Picture of','Serif-Regular',13); p.t(r-88,234,'our van','Serif-Regular',13)
    p.rule(450,r,272); p.button(484,289,'Click here to enter!',14,10,7); p.t(r,302,'Guestbook','Serif-Regular',13,LINK,'r',True); p.t(r,319,'Contact us','Serif-Regular',13,LINK,'r',True)
    w=p.counter(r-86,334); p.t(r-94,346,'You are','Serif-Regular',12,an='r'); p.t(r-94,359,'visitor number','Serif-Regular',12,an='r'); p.box(0,431,720,19,GREY); p.d.line([(0,430),(720,430)],fill=(142,138,123)); p.t(r,444,'Best viewed in Internet Explorer 6','Serif-Regular',12,an='r'); p.save('wall',6)
def wall_p():    # the phone: 1.75 css px to a pixel
    p=Page(225,487); p.t(9,421,'Dripwell','Serif-Bold',27,RED); p.t(9,451,'& Sons','Serif-Bold',27,RED); p.box(0,470,225,17,GREY); p.d.line([(0,469),(225,469)],fill=(142,138,123)); p.t(9,482,'Best viewed in Explorer 6','Serif-Regular',12); p.save('wall-p',9)
def sign():      # 5.6 x 2.9 m
    p=Page(560,290); p.band(0,56); p.box(0,56,560,2,(230,225,205)); p.box(0,58,560,19,GREY); p.d.line([(0,77),(560,77)],fill=(142,138,123)); r=553; m=470
    p.t(532,37,'Dripwell & Sons','Serif-BoldItalic',34,(255,225,74),'r',sh=(2,(20,34,74))); p.t(m,51,'Plumbing * Heating * Since 1978','Sans-Bold',10,(255,255,255),'m'); p.nav(r-9,59,['Links','Guestbook','Contact'],10,8,3)
    p.t(m,96,'Welcome to our website!!','Serif-Bold',15,RED,'m'); p.box(387,106,166,64,(246,241,223),False,2); p.broken(394,113); p.t(416,126,'Picture of our van','Serif-Regular',12); p.button(400,184,'Click here to enter!',13,9,6)
    p.counter(r-86,222); p.t(r-93,236,'You are visitor','Serif-Regular',11,an='r'); p.t(r-93,247,'number','Serif-Regular',11,an='r'); p.box(0,274,560,16,GREY); p.d.line([(0,273),(560,273)],fill=(142,138,123)); p.t(m-6,285,'Best viewed in Internet Explorer 6','Serif-Regular',10,an='m'); p.save('sign',10)
def sign_p():    # 2.05 x 2.95 m
    p=Page(220,317); p.t(13,265,'Dripwell','Serif-Bold',23,RED); p.t(13,289,'& Sons','Serif-Bold',23,RED); p.box(110,249,84,40,(246,241,223),False,2); p.broken(116,255); p.t(136,267,'Picture of','Serif-Regular',11); p.t(136,279,'our van','Serif-Regular',11); p.box(0,300,220,17,GREY); p.d.line([(0,299),(220,299)],fill=(142,138,123)); p.t(13,312,'Best viewed in Internet Explorer 6','Serif-Regular',10); p.save('sign-p',14)
def sheet():     # the print-out: white paper with the browser's own header and footer. A printer has no neon green
    p=Page(400,560,(253,252,248)); p.box(19,25,362,510,CREAM); q=Page(362,60); q.band(0,60); p.im.paste(q.im,(19,25)); p.d=ImageDraw.Draw(p.im); p.d.fontmode='1'
    p.t(19,18,'Welcome to Dripwell & Sons!!','Serif-Regular',12,(40,40,40)); p.t(352,18,'Page 1 of 1','Serif-Regular',12,(40,40,40),'r'); p.t(200,64,'Dripwell & Sons','Serif-BoldItalic',38,(246,216,76),'m',sh=(2,(20,34,74))); p.t(200,79,'Plumbing * Heating * Since 1978','Sans-Bold',10,(255,255,255),'m')
    p.box(19,85,362,24,GREY); p.d.line([(19,109),(380,109)],fill=(142,138,123)); p.nav(366,88,['Home','Services','Prices','Links','Guestbook','Contact'],10,6,4,3)
    p.button(131,407,'Click here to enter!',14,10,7); p.t(178,465,'You are visitor number','Serif-Regular',13,an='r'); p.counter(188,449,on=(112,176,92),ground=(44,44,42)); p.t(200,520,'Best viewed in Internet Explorer 6','Serif-Regular',12,an='m'); p.t(19,549,'http://www.dripwellandsons.example/index.htm','Serif-Regular',9,(40,40,40)); p.save('sheet',10)
if __name__=='__main__': wall(); wall_p(); sign(); sign_p(); sheet()
