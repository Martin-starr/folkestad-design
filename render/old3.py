"""The tired website for the third front page: the print-out under the tin (upright and lying), and the whole page as a tiny bitmap the browser blows up. English and Norwegian. python old3.py"""
import os,numpy as np,cv2
from PIL import Image,ImageDraw
from oldpix import Page,CREAM,NAVY,RED,LINK,GREY,HERE
L=dict(en=dict(name='Dripwell & Sons',line='Plumbing * Heating * Since 1978',nav=['Home','Services','Prices','Links','Guestbook'],count='You are visitor number',best='Best viewed in Internet Explorer 6',url='http://www.dripwellandsons.example/index.htm',hi='Welcome to our website!!',news='LATEST NEWS',items=['New website! (2009)','Christmas opening hours','Price list (Word)','Our brochure (14 MB)'],van='Picture of our van',enter='Click here to enter!',about='About Our Company',
      p1=['We are a leading provider of plumbing solutions for','all your needs. With many years of experience in the','industry we pride ourselves on quality, service and','customer satisfaction. Please feel free to browse.'],hi2=['Welcome to','our website!!'],s2=['We are a leading','provider of plumbing','solutions for all your','needs. Please feel'],s1=['We are a leading provider of','plumbing solutions for all your','needs. Please feel free to','browse.'],p2=['For more information about any of our many services','please do not hesitate to contact us by telephone, fax','or post during normal office hours.']),
 no=dict(name='Drypp & Sønner',line='Rør * Varme * Siden 1978',nav=['Hjem','Tjenester','Priser','Linker','Gjestebok'],count='Du er besøkende nummer',best='Best i Internet Explorer 6',url='http://www.drypp-og-sonner.example/index.htm',hi='Velkommen til vår hjemmeside!!',news='SISTE NYTT',items=['Ny hjemmeside! (2009)','Åpningstider i julen','Prisliste (Word)','Vår brosjyre (14 MB)'],van='Bilde av bilen vår',enter='Klikk her!',about='Om Vår Bedrift',
      p1=['Vi er en ledende leverandør av rørløsninger for alle','dine behov. Med mange års erfaring i bransjen setter','vi vår ære i kvalitet, service og fornøyde kunder.','Ta deg gjerne en tur rundt på siden vår.'],hi2=['Velkommen til','vår hjemmeside!!'],s2=['Vi er en ledende','leverandør av rør-','løsninger for alle','dine behov. Ta deg'],s1=['Vi er en ledende leverandør av','rørløsninger for alle dine','behov. Ta deg gjerne en tur','rundt på siden.'],p2=['For mer informasjon om våre mange tjenester, ikke','nøl med å ta kontakt på telefon, faks eller post i','vanlig kontortid.']))
def sheet(k,land=False,H0=560,nm=''):
    d=L[k]; W,H=(440,312) if land else (400,H0); p=Page(W,H,(253,252,248)); x0,x1=16,W-16; y0=16; p.box(x0,y0,x1-x0,H-y0-26,CREAM); b=66 if land else 72; q=Page(x1-x0,b); q.band(0,b); p.im.paste(q.im,(x0,y0)); p.d=ImageDraw.Draw(p.im); p.d.fontmode='1'
    p.t(x0+(12 if land else 9),y0+(38 if land else 39),d['name'],'Serif-BoldItalic',36 if land else 29,(246,216,76),sh=(2,(20,34,74))); p.t(x0+(14 if land else 11),y0+(56 if land else 57),d['line'],'Sans-Bold',11,(255,255,255))
    p.box(x0,y0+b,x1-x0,24,GREY); p.d.line([(x0,y0+b+24),(x1-1,y0+b+24)],fill=(142,138,123)); x=x0+8
    for i in d['nav']: w=sum(g[1] for g in p.glyphs(i,'Sans-Bold',11))+16; p.box(x,y0+b+3,w,18,(217,212,195),True,1); p.t(x+8,y0+b+16,i,'Sans-Bold',11,LINK,ul=True); x+=w+3
    if not land:      # what you can see round the tin: a welcome, a picture that never came, news from 2009
        p.t(x0+9,y0+b+54,d['hi'],'Serif-Bold',22 if k=='no' else 25,RED); p.rule(x0+9,x1-9,y0+b+63,5); xr=x1-9; p.box(xr-150,y0+b+80,150,96,(246,241,223),False,2); p.broken(xr-141,y0+b+89); p.t(xr-119,y0+b+102,d['van'],'Serif-Regular',14); p.box(xr-150,y0+b+186,150,52,(255,255,200),None,1); p.d.rectangle((xr-150,y0+b+186,xr-1,y0+b+237),outline=RED); p.t(xr-75,y0+b+209,'!! '+('NEW' if k=='en' else 'NYHET')+' !!','Sans-Bold',17,RED,'m'); p.t(xr-75,y0+b+228,'Fax: '+('01632 960418' if k=='en' else 'ja'),'Serif-Regular',14,an='m')
        p.t(x0+9,y0+b+94,d['about'],'Sans-Bold',14,NAVY); [p.t(x0+9,y0+b+114+i*17,q,'Serif-Regular',14) for i,q in enumerate(d['s1'])]
    if not land: p.t(214,H-68,d['count'],'Serif-Regular',14,an='r'); p.counter(224,H-84,on=(112,176,92),ground=(44,44,42)); p.t(200,H-36,d['best'],'Serif-Regular',14,an='m')
    if land:
        z=21 if k=='en' else 18; y=y0+b+48; [p.t(x0+11,y+i*22,q,'Serif-Bold',z,RED) for i,q in enumerate(d['hi2'])]; p.rule(x0+11,x0+152,y+31,4); p.t(x0+11,y+54,d['about'],'Sans-Bold',11,NAVY); [p.t(x0+11,y+72+i*16,q,'Serif-Regular',14) for i,q in enumerate(d['s2'])]
    p.t(x0,H-10,d['url'],'Serif-Regular',11,(40,40,40)); p.save(f'sheet-{k}'+('-land' if land else nm),10)
def page(k):     # the whole page, 720 x 450: one little picture, blown up by the browser with hard pixels
    d=L[k]; p=Page(720,450); p.band(0,72); p.d.fontmode='1'; p.t(18,44,d['name'],'Serif-BoldItalic',42,(255,225,74),sh=(2,(20,34,74))); p.t(20,62,d['line'],'Sans-Bold',11,(255,255,255))
    p.box(0,72,720,24,GREY); p.d.line([(0,96),(720,96)],fill=(142,138,123)); x=20
    for i in d['nav']: w=sum(g[1] for g in p.glyphs(i,'Sans-Bold',11))+20; p.box(x,75,w,18,(217,212,195),True,1); p.t(x+10,88,i,'Sans-Bold',11,LINK,ul=True); x+=w+4
    p.t(700,88,'<< >>','Sans-Bold',11,RED,'r')
    p.box(0,97,178,333,(222,232,240)); p.d.line([(178,97),(178,429)],fill=(142,138,123)); p.t(16,122,d['news'],'Sans-Bold',14,RED); y=146
    for i in d['items']: p.d.rectangle((16,y-7,20,y-3),fill=NAVY); p.t(27,y,i,'Serif-Regular',14,LINK,ul=True); y+=24
    y+=10; w,h=p.button(18,y,d['enter'],14 if k=='en' else 14,7,7); y+=h+22; a=d['count'].split(' '); p.t(16,y,' '.join(a[:2]),'Serif-Regular',14); p.t(16,y+16,' '.join(a[2:]),'Serif-Regular',14); p.counter(16,y+24)
    p.t(198,130,d['hi'],'Serif-Bold',26,RED); p.rule(198,704,142,5); p.box(520,164,184,122,(246,241,223),False,2); p.broken(530,174); p.t(554,187,d['van'],'Serif-Regular',14)
    p.t(198,180,d['about'],'Sans-Bold',17,NAVY); y=206
    for i in d['p1']+['']+d['p2']: p.t(198,y,i,'Serif-Regular',14); y+=18
    p.box(520,304,184,58,(255,255,200),None,1); p.d.rectangle((520,304,703,361),outline=RED); p.t(612,328,'!! '+('NEW' if k=='en' else 'NYHET')+' !!','Sans-Bold',17,RED,'m'); p.t(612,349,'Fax: '+('01632 960418' if k=='en' else 'ja'),'Serif-Regular',14,an='m')
    p.box(0,430,720,20,GREY); p.d.line([(0,429),(720,429)],fill=(142,138,123)); p.t(12,444,d['best']+(' at 1024 x 768' if k=='en' else ' og 1024 x 768'),'Serif-Regular',14)
    im=p.im.quantize(64,dither=Image.Dither.NONE); f=f'{HERE}/old/page-{k}.png'; im.save(f,optimize=True); print(f,os.path.getsize(f)); p.save(f'page-{k}-big',2)
for k in L: sheet(k); sheet(k,True); sheet(k,False,452,'-obj'); page(k)
