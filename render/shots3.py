"""The pictures of the third front page. python shots3.py hero-en-d .2 [SPP=20 KEY=val ...] renders one here; the farm reads the same list."""
import json,os,subprocess,sys
H=os.path.dirname(os.path.abspath(__file__)); py=sys.executable
BASE=dict(VIEW='Khronos PBR Neutral',LOOK='None',COL='#2f45e0',CAMZ='1.7',CANH='98',WALL='#e1dcd2',BUMP='1.0',FOLD='.007',SKYE='2.6',GLINT='[[-2.6,1.6,1.3,1.6,1.8,26],[2.2,-1.9,0.9,0.9,1.3,9]]',ROT='120',SUN='2.0',FILL='.84',EXP='.26',KEY='-3.0,2.0,1.6,1.8,1.8,5',SOFT='1.0',REF='0,0,.1,.1,0',NAMEAT='297',WIRE='1',SPE='1.5',RINGS='[]',DROPS='[]',
 TROUGH='.36',TCOAT='.55',TCOVER='.45',TWAVE='.2',TTHICK='.55',TEDGE='.40',WALLRUNS='[[222,5.5,96,2.2],[236,7.5,97,2.6],[248,4.2,58,2.0],[206,3.4,34,1.8],[262,3.0,40,1.7]]')
SP='[[1.0,[[-73,56,12],[-64,76,17],[-49,92,20],[-27,103,18],[-6,108,12],[8,109,7]],0.8],[0.1,[[20,121,1.9]],0.8],[0.1,[[28,114,1.1]],0.6]]'
HD=dict(BASE,VW='.82247',AT='1152,556',CAMD='-.09,-.52',GROUND='canvas',WINDOW='.12,.02,.60,.70',TREF='[[600,190,300,210,3.2,3,2]]',SPILLS=SP)
HP=dict(BASE,PORTRAIT='1',VW='.47185',AT='256.4,420.4',CAMD='-.09,-.52',GROUND='canvas',WINDOW='.03,-.02,.42,.50',TREF='[[250,108,140,90,3.2,3,2]]',SPILLS=SP)
SHOTS={}
for k in('en','no'):
    SHOTS[f'hero-{k}-d']=dict(HD,LINE=f'line-{k}-d',FRESH=f'new-{k}-d.png',MIRROR='0,18,505,-4,24',SHEET='1364,562,560,5',SHEETIMG=f'old-sheet-{k}.png')
    SHOTS[f'hero-{k}-p']=dict(HP,LINE=f'line-{k}-p',FRESH=f'new-{k}-p.png',MIRROR='0,16,128,-4,24',SHEET='214,404,330,-5',SHEETIMG=f'old-sheet-{k}-land.png')
LID=dict(BASE,GROUND='paint',LID='1',WALLRUNS='[[236,6.0,60,2.2],[250,3.6,34,1.8]]',SPILLS='[]',MIRROR='',SMEAR='[[238,40,-1.5,5],[58,17,-2.6,1.0],[150,9,-1.4,1.6]]')
SHOTS['lid-d']=dict(LID,VW='.82247',AT='1152,556',CAMD='-.09,-.52',WINDOW='.12,.02,.60,.70'); SHOTS['lid-p']=dict(LID,PORTRAIT='1',VW='.33959',AT='242.2,465',CAMD='-.09,-.52',WINDOW='.02,-.01,.30,.36')
SHOTS['ring']=dict(SHOTS['hero-en-d'],TILE='.50717,.27125,.74783,.65625',TWMAX='2600',RIMW='9000',SPR='.12')
if __name__=='__main__':
    n,s=sys.argv[1],sys.argv[2]; env=dict(os.environ,MATS=os.environ.get('MATS',os.path.expanduser('~/mats')),S=s,SPP='24',OUT='/tmp/'+n,**SHOTS[n]); env.update(a.split('=',1) for a in sys.argv[3:])
    r=subprocess.run([py,os.path.join(H,'tin.py')],env=env,capture_output=True,text=True); print((r.stdout.strip().splitlines() or [''])[-1],r.stderr[-1800:] if r.returncode else ''); sys.exit(r.returncode)
