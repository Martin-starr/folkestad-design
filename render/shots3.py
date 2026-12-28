"""The pictures of the third front page. python shots3.py hero-en-d .2 [SPP=20 KEY=val ...] renders one here; the farm reads the same list."""
import json,os,subprocess,sys
H=os.path.dirname(os.path.abspath(__file__)); py=sys.executable
BASE=dict(VIEW='Khronos PBR Neutral',LOOK='None',COL='#2f45e0',CAMZ='1.7',CANH='98',WALL='#e1dcd2',BUMP='1.0',FOLD='.007',SKYE='2.6',GLINT='[[-2.6,1.6,1.3,1.6,1.8,26],[2.2,-1.9,0.9,0.9,1.3,9]]',ROT='120',SUN='2.0',FILL='.84',EXP='.26',KEY='-3.0,2.0,1.6,1.8,1.8,5',SOFT='1.0',REF='0,0,.1,.1,0',NAMEAT='297',WIRE='1',SPE='2.6',RINGS='[]',DROPS='[]',
 TROUGH='.36',TCOAT='.55',TCOVER='.45',TWAVE='.2',TTHICK='.55',TEDGE='.40',WALLRUNS='[[222,5.5,96,2.2],[236,7.5,97,2.6],[248,4.2,58,2.0],[206,3.4,34,1.8],[262,3.0,40,1.7]]')
SP='[[1.0,[[-73,56,12],[-64,76,17],[-49,92,20],[-27,103,18],[-6,108,12],[8,109,7]],2.6],[0.1,[[20,121,2.1]],1.1],[0.1,[[28,114,1.2]],0.7]]'
HD=dict(BASE,VW='.82247',AT='1152,556',CAMD='-.09,-.52',GROUND='canvas',WINDOW='.12,.02,.60,.70',TREF='[[600,190,300,210,3.2,3,2],[1008,742,120,84,5.5,2,3]]',SPILLS=SP)
HP=dict(BASE,PORTRAIT='1',VW='.47185',AT='256.4,420.4',CAMD='-.09,-.52',GROUND='canvas',WINDOW='.03,-.02,.42,.50',TREF='[[250,108,140,90,3.2,3,2],[200,488,50,36,5.5,2,3]]',SPILLS=SP)
SHOTS={}
for k in('en','no'):
    SHOTS[f'hero-{k}-d']=dict(HD,LINE=f'line-{k}-d',FRESH=f'new-{k}-d.png',MIRROR='5.4,46,439,-4,24',SHEET='1275,365,372,4',SHEETIMG=f'old-sheet-{k}.png')
    SHOTS[f'hero-{k}-p']=dict(HP,LINE=f'line-{k}-p',FRESH=f'new-{k}-p.png',MIRROR='0,27.3,107.5,-4,24',SHEET='214,404,330,-5',SHEETIMG=f'old-sheet-{k}-land.png')
LID=dict(BASE,GROUND='paint',LID='1',WALLRUNS='[[236,6.0,60,2.2],[250,3.6,34,1.8]]',SPILLS='[]',MIRROR='',SMEAR='[[238,40,-1.5,5],[58,17,-2.6,1.0],[150,9,-1.4,1.6]]')
SHOTS['lid-d']=dict(LID,VW='.82247',AT='1152,556',CAMD='-.09,-.52',WINDOW='.12,.02,.60,.70'); SHOTS['lid-p']=dict(LID,PORTRAIT='1',VW='.33959',AT='242.2,465',CAMD='-.09,-.52',WINDOW='.02,-.01,.30,.36')
SHOTS['ring']=dict(SHOTS['hero-en-d'],TILE='.50717,.27125,.74783,.65625',TWMAX='2600',RIMW='9000',SPR='.12')
# the wall and the roller
# three things for the three steps, cut out with their shadows: the old print, and the tin with its lid on
CUT=dict(BASE,CUT='1',WALL='#fbf8f3',GROUND='plain',NAPA='0',WINDOW='0,0,9,9',NX='1',NY='0',MIRROR='')
for k in('en','no'): SHOTS[f'print-{k}']=dict(CUT,VW='.82247',HIDE='can',AT='-900,2600',CAMD='0,0',SHEET='920,500,470,0',SHEETIMG=f'old-sheet-{k}-obj.png',SPILLS='[]',TILE='.350,.236,.700,.830')
SHOTS['can']=dict(LID,CUT='1',WALL='#fbf8f3',GROUND='plain',VW='.82247',AT='1152,556',CAMD='-.09,-.52',WINDOW='0,0,9,9',NX='1',NY='0',TILE='.4875,.26,.900,.900')
SHOTS['handset']=dict(CUT,VW='.41',HIDE='can',PHONE='1',PHCOL='#a3a5a9',AT='920,500',CAMD='0,0',SPILLS='[]',TILE='.375,.13,.670,.92')
K=2083/1920; ROL=dict(VIEW='Khronos PBR Neutral',LOOK='None',OVERK='.10',EXP='.62',COL='#2f45e0',THIN='#4256ea',SKYE='1.0',SUN='1.2',DIR='-1.5,1.0,1.1',WIN='-2.4,2.0,1.6,3.2,2.2,26',REF='.90,-.95,3.1,.60,.60,0',NAPW='6',MASKED='1',OLD=H+'/old/steel3-d.jpg',STEELH=H+'/old/steel3-d-h.png',WINDOW='.22,.06,1.95,1.22,0')
LANES=json.dumps([[-40,2150,round((200*i+200)*K,1),117,30+i,{'end':'x','rope':.05,'wet':[.26,.34]}] if i%2 else [2150,-40,round((200*i+200)*K,1),117,30+i,{'end':'x','rope':.05,'wet':[.26,.34]}] for i in range(-1,6)])
ROP=dict(ROL,PORTRAIT='1',OLD=H+'/old/steel3-p.jpg',STEELH=H+'/old/steel3-p-h.png',WINDOW='0,0,9,9,0',NX='1',NY='1',EXP='.70',NAP='.19'); LANEP=json.dumps([[-20,480,115,134,2,{'end':'x','v':1,'rope':0,'wet':[.28,.36]}]])
WALLB=1
SHOTS['wall-bare-d']=dict(ROL,PROG='wall3.py'); SHOTS['wall-bare-p']=dict(ROP,PROG='wall3.py')
for k in('en','no','xx'): SHOTS[f'wall-{k}-d']=dict(ROL,PROG='wall3.py',PASS=LANES,LINE=f'wall-{k}-d'); SHOTS[f'wall-{k}-p']=dict(ROP,PROG='wall3.py',PASS=LANEP,LINE=f'wall-{k}-p')
SHOTS['roll-d']=dict(ROL,PROG='wall3.py',SPRITE='1',STEELH='',RELIEF='0',ROLL='800,650,0',STAMP='folkestad',WINDOW='0,0,9,9,0',NX='1',NY='1'); SHOTS['roll-p']=dict(ROP,PROG='wall3.py',SPRITE='1',STEELH='',RELIEF='0',ROLL='115,80,-90',FLIP='-1',STAMP='folkestad',WINDOW='0,0,9,9,0',NX='1',NY='1')
if __name__=='__main__':
    n,s=sys.argv[1],sys.argv[2]; env=dict(os.environ,MATS=os.environ.get('MATS',os.path.expanduser('~/mats')),S=s,SPP='24',OUT='/tmp/'+n,**{k:v for k,v in SHOTS[n].items() if k!='PROG'}); env.update(a.split('=',1) for a in sys.argv[3:])
    r=subprocess.run([py,os.path.join(H,SHOTS[n].get('PROG','tin.py'))],env=env,capture_output=True,text=True); print((r.stdout.strip().splitlines() or [''])[-1],r.stderr[-1800:] if r.returncode else ''); sys.exit(r.returncode)
