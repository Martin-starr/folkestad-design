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
SHOTS['linen']=dict(HD,HIDE='can',AT='-900,2600',CAMD='0,0',SPILLS='[]',TREF='[]',FOLDS='[]',SOFTA='1.2',WINDOW='0,0,9,9',NX='1',NY='0',TILE='.36,.36,.60,.744')
# the story, cut from steel, on the same cloth in the same window light. 1920 x 1600 stage pixels, the first line of type starts 40,400 inside. Upright: 480 x 960, 30,100 inside
STL=dict(BASE,SIZE='2400,2000',ORG='40,400',VW='.82247',HIDE='can',AT='-900,3600',CAM='0,-.28',GROUND='canvas',WTYPE='2',WEAVE='1.2',WVA='0',FDA='4.2',WINDOW='.10,.00,.66,.86',FILL='.72',SUN='2.45',SOFT='1.3',WROT='-9',SVAL='.95',SPILLS='[]',SMEAR='[]',WALLRUNS='[]',MIRROR='',
 STEEL='brushed',LT='3.6',LTILT='.024',BANG='0',BWOB='.02',BRK='.03',BMARK='.10',BC1='#74797d',BC2='#a6abaf',BC3='#d8dcdf',GLINT='[[-2.2,0.6,1.6,0.35,2.6,30],[-0.6,1.6,1.7,0.22,1.6,36],[1.2,1.2,1.6,0.30,2.2,24],[2.2,-1.9,0.9,0.9,1.3,9]]',PEELH='1.0',PEEL='300',PCR='.06',PRG='.4',CPEEL='.09',TREF='[[430,300,520,110,9,6,1,-8],[1000,640,380,90,8,5,1,-8]]',FOLDS='[[62,0.22,0.16,0.7,0.8],[71,0.80,0.24,0.6,1.0],[28,0.86,0.70,0.6,0.9],[118,0.30,0.88,0.5,0.7],[84,0.02,0.60,0.6,0.7],[8,0.62,0.07,0.5,0.6]]')
STP=dict(STL,PORTRAIT='1',SIZE='1240,2480',ORG='30,100',VW='.33900',CAM='0,-.20',WINDOW='.025,.0,.29,.60',LT='3.2',LTILT='.034',GLINT='[[-1.5,0.7,1.6,0.22,2.6,22],[0.1,1.6,1.7,0.18,1.6,30],[1.0,1.2,1.6,0.25,2.2,14],[2.2,-1.9,0.9,0.9,1.3,9]]',PEEL='330',TREF='[[120,190,150,40,9,4,1],[250,470,120,34,8,3,1]]',FOLDS='[[62,0.30,0.12,0.7,0.8],[71,0.86,0.30,0.6,0.9],[118,0.40,0.90,0.5,0.8],[20,0.10,0.55,0.5,0.6]]')
# (the letters cut from steel, one by one: STL and STP with LETTERS=wall-<k>-<v>. Now they are bare steel on a primed plate, and the paint goes round them)
PLD={q:v for q,v in STL.items() if q[:2] not in('BC','BM','BA','BW','BR') and q not in('STEEL','LT','LTILT')}; PLD.update(GLINT='[[-2.5,1.0,1.6,0.6,2.8,22],[0.6,2.3,1.7,1.6,0.4,16],[2.1,-1.5,1.6,0.6,2.4,14],[2.2,-1.9,0.9,0.9,1.3,9]]',PTAG='S355J2  10 mm|1406|640|10',CPEEL='.11',PCR='.05',PRG='.34'); PLP=dict(PLD,**{q:STP[q] for q in('PORTRAIT','SIZE','ORG','VW','CAM','WINDOW','FOLDS')},PBOX='3,3,389.5,662',PTAG='')
for k in('en','no','xx'):
    for v,q in(('d',PLD),('p',PLP)):
        SHOTS[f'steel-{k}-{v}']=dict(q,PLATE=f'wall-{k}-{v}',TREF='[]'); SHOTS[f'inked-{k}-{v}']=dict(q,PLATE=f'wall-{k}-{v}',PAINT='1',TREF='[[860,300,620,380,5,3,2,-9]]' if v=='d' else '[[290,290,190,250,4.5,2,3,-9]]')
# the second scene: a print-out of the tired page on the same cloth, and the coat that covers it. The paper is 610 x 431 stage pixels, middle at 960,599.5 of 1920 x 1200 (upright 262 x 370, middle 240,425 of 480 x 960)
SHOTS['cloth-d']=dict(STL,WVA='0',TREF='[]',FOLDS='[[66,0.10,0.30,0.8,1.0],[22,0.70,0.14,0.6,0.9],[74,0.93,0.66,0.7,1.0],[112,0.46,0.90,0.6,0.8],[150,0.26,0.72,0.5,0.6]]',WINDOW='-.02,.03,.62,.80'); SHOTS['cloth-p']=dict(STP,WVA='0',TREF='[]',FOLDS='[[66,0.16,0.20,0.8,1.0],[22,0.80,0.10,0.6,0.9],[112,0.70,0.86,0.6,0.8]]',WINDOW='.0,.0,.30,.56')
FLAT=dict(CUT='1',WALL='#ece8df',GROUND='plain',NAPA='0',FOLDS='[]',WINDOW='0,0,9,9',NX='1',NY='0',TREF='[]')
TBL=dict(STL,SIZE='2400,1500',ORG='0,0',CAM='0,0',AT='-900,2600',**{q:v for q,v in FLAT.items() if q not in('CUT','GROUND','NAPA','WALL')},SOFTA='1.2'); TBP=dict(TBL,PORTRAIT='1',SIZE='1240,2480',VW='.33900')
PAINTD=dict(TTHICK='.42',TEDGE='.55',TWAVE='.12',TPEEL='.05',NAPT='.10',TROUGH='.36',TCOAT='1.0',TCOVER='.62',CPEELT='.075',BUMP='1.0')
for k in('en','no'):
    PP=dict(FLAT,SHSAT='.62',SHINK='.86',RINGS='[]')
    SHOTS[f'paper-{k}-d']=dict(TBL,**{**PP,'SHEET':'960,599.5,610,0','SHEETIMG':f'land-{k}.png','CURL':'.010','CURLS':'[[-1,1,1.0],[-1,-1,0.45],[1,1,0.2]]','TILE':'.30,.27,.71,.75'}); SHOTS[f'paper-{k}-p']=dict(TBP,**{**PP,'SHEET':'240,425,262,0','SHEETIMG':f'old-sheet-{k}.png','CURL':'.008','CURLS':'[[-1,-1,1.0],[1,-1,0.4],[1,1,0.2]]','TILE':'.17,.225,.84,.67'})
    SHOTS[f'coat-{k}-d']=dict(TBL,LINE=f'coat-{k}-d',PAPER=f'coat-{k}-d-s',RIDGE=f'coat-{k}-d-r',THIN='thin-d',**PAINTD,TILE='.30,.27,.72,.73'); SHOTS[f'coat-{k}-d'].update(TREF='[[1150,520,190,270,3.0,2,3,14]]'); SHOTS[f'coat-{k}-p']=dict(TBP,LINE=f'coat-{k}-p',PAPER=f'coat-{k}-p-s',RIDGE=f'coat-{k}-p-r',THIN='thin-p',**{**PAINTD,'NAPDIR':'v'},TILE='.17,.19,.83,.68'); SHOTS[f'coat-{k}-p'].update(TREF='[[318,372,86,150,3.0,2,3,14]]')
# what you dive into: wet paint, seen from straight above, with the window in it
POOL=dict(BASE,GROUND='paint',HIDE='can',AT='-900,3600',CAMD='0,0',CAM='0,0',WINDOW='0,0,9,9',NX='1',NY='0',SPILLS='[]',WALLRUNS='[]',MIRROR='',FOLDS='[]',SKYE='2.2',KEY='-2.6,2.0,1.5,3.2,0.5,9',GLINT='[[-1.0,2.6,1.6,2.4,0.6,12]]')
LIQ=dict(PROUGH='.02',TGRAD='.86')      # an old workshop window of sixteen panes: four or six on bright blue look like a well known logo
SHOTS['pool-d']=dict(POOL,**LIQ,SIZE='1920,1200',ORG='0,0',VW='.52',TGAP='.012',CALMP='1330,520,16,.075,66,104,.60,210',TREF='[[700,250,1120,900,42,4,4,-13]]'); SHOTS['pool-p']=dict(POOL,**LIQ,PORTRAIT='1',SIZE='480,960',CSS='480',ORG='0,0',VW='.24',TGAP='.009',CALMP='330,690,11,.055,46,66,.42,140',TREF='[[150,560,420,470,42,4,4,-13]]')
# the roller. ghost: the fleece throws its shadow but is drawn by the page, which turns it: fleece-* is one turn of it laid out flat, nap-* tells how the light falls round it
RKW='{"rad":0.000040,"pile":0.0045,"coat_w":0.55,"varh":0.55,"tuft":0.00145,"tipk":0.28,"root":0.80,"ro":0.34,"lean_k":1.7,"sag":0.42,"lump":1.0,"corei":0.0035'
RKP='{"rad":0.000030,"pile":0.0042,"coat_w":0.55,"varh":0.50,"tuft":0.00095,"tipk":0.30,"root":0.82,"ro":0.36,"lean_k":1.6,"sag":0.40,"lump":1.05,"corei":0.0035'
RO=dict(TBL,**{**FLAT,'RCOL':'#3550ea'}); GH=RKW+',"ghost":true}'
SHOTS['roll-m']=dict(RO,ROLL2='990,599.5,472,0,-1',FIBRES='400000',RKW=GH,TILE='.13,.23,.66,.80'); SHOTS['roll-w']=dict(RO,ROLL2='960,600,223,0,-1',FIBRES='300000',RKW=GH,TILE='.33,.365,.57,.66')
SHOTS['roll-p']=dict(RO,PORTRAIT='1',SIZE='2400,3000',CSS='960',VW='.41123',ROLL2='480,300,480,90,1',FIBRES='400000',RKW=GH,TILE='.14,.10,.97,.92')
SHOTS['nap-d']=dict(RO,ROLL2='960,600,472,0,1',NAPONLY='1',FIBRES='1700000',RKW=RKW+'}',TILE='.45,.27,.55,.73'); SHOTS['fleece-d']=dict(RO,ROLL2='960,600,472,0,1',NAPONLY='1',FIBRES='2200000',RKW=RKW+',"flat":true}',TILE='.39,.27,.61,.73')
SHOTS['nap-p']=dict(RO,PORTRAIT='1',SIZE='2400,1500',CSS='960',VW='.41123',ROLL2='480,300,480,90,1',NAPONLY='1',FIBRES='2600000',RKW=RKP+'}',TILE='.22,.35,.78,.65'); SHOTS['fleece-p']=dict(RO,PORTRAIT='1',SIZE='2400,1500',CSS='960',VW='.41123',ROLL2='480,300,480,90,1',NAPONLY='1',FIBRES='3300000',RKW=RKP+',"flat":true}',TILE='.22,.10,.78,.90')
if __name__=='__main__':
    n,s=sys.argv[1],sys.argv[2]; env=dict(os.environ,MATS=os.environ.get('MATS',os.path.expanduser('~/mats')),S=s,SPP='24',OUT='/tmp/'+n,**{k:v for k,v in SHOTS[n].items() if k!='PROG'}); env.update(a.split('=',1) for a in sys.argv[3:])
    r=subprocess.run([py,os.path.join(H,SHOTS[n].get('PROG','tin.py'))],env=env,capture_output=True,text=True); print((r.stdout.strip().splitlines() or [''])[-1],r.stderr[-1800:] if r.returncode else ''); sys.exit(r.returncode)
