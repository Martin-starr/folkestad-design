"""The table in the second scene: the tired page as a pale print-out, and the coat the roller leaves on it, new page and all. python table.py   writes old/land-<k>.png (paper), tex/coat-<k>-<d|p>.png (paint), -a (outline of the stroke), -s (where the paper lies).
   Stage pixels: the paper is 610 x 431 (phone 262 x 370) with its corner at 655,384 (phone 109,240) in a picture of 1920 x 1200 (phone 480 x 960)."""
import os,sys,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import coat
H=os.path.dirname(os.path.abspath(__file__)); F=H+'/tex/Fraunces-drip.ttf'
GEOM=dict(d=dict(W=1920,H=1200,x=655,y=384,w=610,h=431,z=3.0),p=dict(W=480,H=960,x=109,y=240,w=262,h=370,z=5.0))
WORDS=dict(en=('Dripwell & Sons','Warm by','Friday.'),no=('Drypp & Sønner','Varmt før','helga.')); WORDS['xx']=WORDS['en']
def paper(k,land=True):
    """a browser print-out: white margins, a line at the top and the address at the bottom, colours that have seen the sun"""
    pg=Image.open(f'{H}/old/page-{"en" if k=="xx" else k}.png').convert('RGB'); W,Hh=(4400,3109) if land else (3109,4400); im=Image.new('RGB',(W,Hh),(253,252,249)); d=ImageDraw.Draw(im)
    if land: s=5.6; m=pg.resize((int(720*s),int(450*s)),Image.NEAREST); x,y=(W-m.size[0])//2,(Hh-m.size[1])//2+6
    else: c=pg.crop((178,0,720,450)); s=5.0; m=c.resize((int(542*s),int(450*s)),Image.NEAREST); x,y=(W-m.size[0])//2,330
    im.paste(m,(x,y)); return im
def text(d,s,f,x,y,tr,fill=255,an='l',S=1):
    adv=[f.getlength(c)+tr*f.size for c in s]; w=sum(adv)-tr*f.size; x=x-w/2 if an=='m' else x-w if an=='r' else x
    # kerning by pairs, as a browser does it
    for i,c in enumerate(s):
        d.text((x,y),c,fill,font=f,anchor='ls'); x+=adv[i]+((f.getlength(s[i:i+2])-f.getlength(c)-f.getlength(s[i+1])) if i<len(s)-1 else 0)
def coatmask(k,v):
    g=GEOM[v]; S=g['z']; w,h=int(g['W']*S),int(g['H']*S); x0,y0,pw,ph=[g[q]*S for q in('x','y','w','h')]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); n=lambda c,o,s:coat.fbm(h,w,c*S,o,s)
    if v=='d':      # one stroke of the roller from the right to the left, a little taller than the paper
        L_,R_,T_,B_=x0-44*S,x0+pw+64*S,y0-20*S,y0+ph+20*S; A=(coat.noise(1,w,90*S,3)[0]-.5)*2.6*S+(coat.noise(1,w,9*S,4)[0]-.5)*1.5*S; C=(coat.noise(1,w,110*S,5)[0]-.5)*2.6*S+(coat.noise(1,w,8*S,6)[0]-.5)*1.5*S; e1=np.minimum(yy-T_-A[None,:],B_+C[None,:]-yy)
        lane=(coat.noise(h,1,26*S,7)-.5)*24*S+(coat.noise(h,1,5*S,8)-.5)*13*S; f=n(5.0,3,9); e2=np.minimum(R_+lane-xx+(f-.5)*30*S,xx-L_-lane*.5+(f-.5)*18*S); dry=np.clip((xx-(R_-40*S))/(46*S),0,1)
    else:           # from the top down
        L_,R_,T_,B_=x0-13*S,x0+pw+13*S,y0-40*S,y0+ph+26*S; A=(coat.noise(h,1,60*S,3)-.5)*1.6*S+(coat.noise(h,1,6*S,4)-.5)*.9*S; C=(coat.noise(h,1,70*S,5)-.5)*1.6*S+(coat.noise(h,1,5*S,6)-.5)*.9*S; e1=np.minimum(xx-L_-A,R_+C-xx)
        lane=(coat.noise(1,w,16*S,7)-.5)*14*S+(coat.noise(1,w,3*S,8)-.5)*8*S; f=n(3.2,3,9); e2=np.minimum(yy-T_-lane+(f-.5)*18*S,B_+lane*.5-yy+(f-.5)*12*S); dry=np.clip(((T_+26*S)-yy)/(30*S),0,1)
    e=np.minimum(e1+(n(1.6,2,11)-.5)*1.3*S,e2); br=coat.fbm(h,w,(3.4 if v=='d' else 2.2)*S,3,13,sx=2.6 if v=='d' else 1.0,sy=1.0 if v=='d' else 2.6)*.72+(coat.noise(h,1,7*S,17) if v=='d' else coat.noise(1,w,4*S,17))*.28; e=np.where(dry>0,np.minimum(e,(br-.20-.36*dry**1.5)*11*S),e); out=np.clip(e/(.55*S)+.5,0,1)
    # the new page, left bare in the paint
    im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im); P=lambda a,b:(x0+a*S,y0+b*S); a,b,c=WORDS[k]
    fm=lambda z:ImageFont.truetype(H+'/tex/Manrope-800.ttf',int(z*S)); btn=dict(en='Book a visit',no='Bestill time',xx='Book a visit')[k]
    def pill(cx,cy,z,tx):      # a button: white, with the words in paint
        f=fm(z); tr=-.03; tw=sum(f.getlength(c)+tr*f.size for c in tx)-tr*f.size; X,Y=P(cx,cy); hw,hh=tw/2+z*1.15*S,z*1.22*S; d.rounded_rectangle([X-hw,Y-hh,X+hw,Y+hh],hh,fill=255); text(d,tx,f,X,Y+z*.355*S,tr,fill=0,an='m')
    if v=='d':
        z=100 if k!='no' else 90; fs=ImageFont.truetype(F,int(25*S)); fb=ImageFont.truetype(F,int(z*S)); cx=432; text(d,a,fs,*P(cx,76),-.03,an='m'); text(d,b,fb,*P(cx,192),-.045,an='m'); text(d,c,fb,*P(cx,192+z*.9),-.045,an='m'); pill(cx,357,16.5,btn)
    else:
        z=60 if k!='no' else 53; fs=ImageFont.truetype(F,int(17*S)); fb=ImageFont.truetype(F,int(z*S)); cx=131; text(d,a,fs,*P(cx,40),-.03,an='m'); text(d,b,fb,*P(cx,104),-.045,an='m'); text(d,c,fb,*P(cx,104+z*.9),-.045,an='m'); pill(cx,206,12,btn)
    t=np.asarray(im,np.float32)/255; ed=(cv2.distanceTransform((t>.5).astype(np.uint8),cv2.DIST_L2,5)-cv2.distanceTransform((t<=.5).astype(np.uint8),cv2.DIST_L2,5))/S+(n(1.5,2,21)-.5)*.42; t=np.clip(ed/.35+.5,0,1)
    pm=out*(1-t); sh=np.clip(np.minimum(np.minimum(xx-x0,x0+pw-xx),np.minimum(yy-y0,y0+ph-yy))/(.9*S)+.5,0,1)
    for q,s in((pm,''),(out,'-a'),(sh,'-s')): cv2.imwrite(f'{H}/tex/coat-{k}-{v}{s}.png',(q*255+.5).astype(np.uint8))
    print(k,v,w,h)
if __name__=='__main__':
    for k in('en','no'): paper(k).save(f'{H}/old/land-{k}.png'); paper(k,False).save(f'{H}/old/port-{k}.png')
    for k in('en','no'): coatmask(k,'d'); coatmask(k,'p')
