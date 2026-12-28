"""Every picture's settings in one place. python shots.py roller-d .4 [SPP=20 EXP=.5 ...]  renders one here. The farm reads the same list."""
import json,os,subprocess,sys
H=os.path.dirname(os.path.abspath(__file__)); py=sys.executable
def lanes(f): return subprocess.run([py,os.path.join(H,f)],capture_output=True,text=True).stdout.strip()
KH=dict(VIEW='Khronos PBR Neutral',LOOK='None')
ROL=dict(KH,OVERK='.10',EXP='.62',COL='#2f45e0',THIN='#4256ea',TCOL='#fffdf8',SKYE='1.0',SUN='1.2',DIR='-1.5,1.0,1.1')
CAN=dict(KH,CAMZ='1.7',CANH='70',WALL='#eeece6',BUMP='1.0',BDIST='.010',FOLD='.007',SKYE='2.6',GLINT='[[-2.6,1.6,1.3,1.6,1.8,26],[2.2,-1.9,0.9,0.9,1.3,9]]',ROT='120',SUN='2.0',FILL='.84',EXP='.26',KEY='-3.0,2.0,1.6,1.8,1.8,5',SOFT='1.0',REF='-.035,.05,.12,.17,30')
SHOTS={
 'roller-d':('flat.py',dict(ROL,VW='1.5623',SPAT='[[1005,845,120,34,4]]',OLD=H+'/old/old-wall.png',ROLL='993.8,844,0',STAMP='FOLKESTAD',TEXT='[["Fresh paint",13,232,200,450,-0.045],["for tired",27,430,200,450,-0.045],["websites.",26,628,200,450,-0.045]]',WIN='-2.4,2.0,1.6,3.2,2.2,26',REF='.90,-.95,3.1,.60,.60,18',NAPW='6',WINDOW='.36,.05,1.45,.92,0'),'pass_d.py'),
 'roller-p':('flat.py',dict({**ROL,'EXP':'.74'},PORTRAIT='1',VW='.45195',WPOW='9',OLD=H+'/old/old-wall-p.png',SPAT='[[339,712,90,26,4]]',ROLL='339.3,680.8,-90',FLIP='-1',STAMP='FOLKESTAD',TEXT='[["Fresh paint",10,131,78,450,-0.045],["for tired",15.5,205,78,450,-0.045],["websites.",15,279,78,450,-0.045]]',WIN='-1.6,1.7,1.5,2.4,1.8,24',REF='.77,-.64,3.1,.60,.60,18',NAPW='6',WINDOW='.12,.04,.46,.86,0'),'pass_p.py'),
 'can-d':('can.py',dict({**CAN,'CANH':'98'},VW='.612',AT='1118,486',CAMD='-.10,-.52',SHEET='1146,540,650,5',WINDOW='.175,.0,.48,.62',RINGS='[]',MIRROR='1,2,248,-4,17',REF='0,0,.1,.1,0',TEXT='[["Fresh paint",15,234,174,450,-0.052]]',TTHICK='1.7',TEDGE='1.05',TREF='[[600,196,300,210,3.2,3,2]]',DROPS='[]',WIRE='1',
   WALLRUNS='[[222,5.5,96,2.2],[236,7.5,97,2.6],[248,4.2,58,2.0],[206,3.4,34,1.8],[262,3.0,40,1.7]]',
   SPILLS='[[1.6,[[-58,70,16],[-50,86,18],[-39,101,18],[-25,113,17],[-9,121,14],[6,125,10],[-66,86,10]],1.8],[0.1,[[-151,78,7.0],[-146,83,4.6],[-158,73,3]],1.6],[0.1,[[-166,62,2.9],[-169,58,1.7]],1.1],[0.1,[[-141,98,2.4]],1.0],[0.1,[[-177,86,1.4]],0.7]]'),None),
 'can-p':('can.py',dict({**CAN,'CANH':'98'},PORTRAIT='1',VW='.352',AT='194,684',CAMD='-.06,-.50',SHEET='200,690,316,-5',WINDOW='.02,-.13,.38,.44',RINGS='[]',MIRROR='1,2,122,3,17',REF='0,0,.1,.1,0',TEXT='[["Fresh paint",10,128,78,450,-0.052]]',TTHICK='1.7',TEDGE='1.05',TREF='[[250,108,140,90,3.2,3,2]]',DROPS='[]',WIRE='1',
   WALLRUNS='[[222,5.5,96,2.2],[236,7.5,97,2.6],[248,4.2,58,2.0],[206,3.4,34,1.8],[262,3.0,40,1.7]]',
   SPILLS='[[1.6,[[-58,70,16],[-50,86,18],[-39,101,18],[-25,113,17],[-9,121,14],[6,125,10],[-66,86,10]],1.8]]'),None),
 'quay-d':('quay.py',dict(KH,EXP='.07',SKYSAT='.8',PLATE='EN'),None),
 'quay-p':('quay.py',dict(KH,EXP='.07',SKYSAT='.8',PORTRAIT='1',LADDER='0',PLATE='EN P'),None),
}
if __name__=='__main__':
    n,s=sys.argv[1],sys.argv[2]; f,e,p=SHOTS[n]; env=dict(os.environ,MATS=os.environ.get('MATS',os.path.expanduser('~/mats')),S=s,SPP='24',OUT='/tmp/'+n,**{k:v for k,v in e.items() if k!='PLATE'})
    if p: env['PASS']=lanes(p)
    env.update(a.split('=',1) for a in sys.argv[3:])
    if 'PLATE' in e: env['TEX']='/tmp/'+n+'-t'; subprocess.run([py,os.path.join(H,'sign_plate.py'),env['TEX'],*e['PLATE'].split()],env=dict(env,Q=env.get('Q','.6')),check=True,stdout=subprocess.DEVNULL)
    r=subprocess.run([py,os.path.join(H,f)],env=env,capture_output=True,text=True); print((r.stdout.strip().splitlines() or [''])[-1],r.stderr[-1500:] if r.returncode else ''); sys.exit(r.returncode)
