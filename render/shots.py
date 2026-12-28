"""Every picture's settings in one place. python shots.py roller-d .4 [SPP=20 EXP=.5 ...]  renders one here. The farm reads the same list."""
import json,os,subprocess,sys
H=os.path.dirname(os.path.abspath(__file__)); py=sys.executable
def lanes(f): return subprocess.run([py,os.path.join(H,f)],capture_output=True,text=True).stdout.strip()
KH=dict(VIEW='Khronos PBR Neutral',LOOK='None')
ROL=dict(KH,EXP='.62',COL='#2f45e0',THIN='#4256ea',TCOL='#fffdf8',SKYE='1.0',SUN='1.2',DIR='-1.5,1.0,1.1')
CAN=dict(KH,CAMZ='1.7',CANH='70',WALL='#eeece6',BUMP='1.0',BDIST='.010',FOLD='.007',SKYE='2.6',GLINT='[[-2.6,1.6,1.3,1.6,1.8,26],[2.2,-1.9,0.9,0.9,1.3,9]]',ROT='120',SUN='2.0',FILL='.84',EXP='.26',KEY='-3.0,2.0,1.6,1.8,1.8,5',SOFT='1.0',REF='-.035,.05,.12,.17,30')
SHOTS={
 'roller-d':('flat.py',dict(ROL,VW='1.5623',SPAT='[[1005,845,120,34,4]]',OLD=H+'/old/old-wall.png',ROLL='993.8,844,0',TEXT='[["Fresh paint",12,222,214,450,-0.045],["for tired",27,430,214,450,-0.045],["websites.",26,638,214,450,-0.045]]',WIN='-2.4,2.0,1.6,3.2,2.2,26',REF='.90,-.95,3.1,.60,.60,18',NAPW='6',WINDOW='.36,.05,1.45,.92,0'),'pass_d.py'),
 'roller-p':('flat.py',dict({**ROL,'EXP':'.74'},PORTRAIT='1',VW='.45195',OLD=H+'/old/old-wall-p.png',SPAT='[[339,712,90,26,4]]',ROLL='339.3,680.8,-90',FLIP='-1',TEXT='[["Fresh paint",10,131,78,450,-0.045],["for tired",15.5,205,78,450,-0.045],["websites.",15,279,78,450,-0.045]]',WIN='-1.6,1.7,1.5,2.4,1.8,24',REF='.77,-.64,3.1,.60,.60,18',NAPW='6',WINDOW='.12,.04,.46,.86,0'),'pass_p.py'),
 'can-d':('can.py',dict(CAN,VW='.5276',AT='1132,488',SHEET='1146,544,650,5',WINDOW='.175,.0,.42,.56',RINGS='[[0.385,0.440,112,246,0.95]]',MIRROR='2,4,312,-4,12',REF='0,0,.1,.1,0',DROPS='[[-138,86,5],[-148,72,2.2],[-128,103,1.6]]'),None),
 'can-p':('can.py',dict(CAN,PORTRAIT='1',VW='.290',AT='196,657',SHEET='200,690,312,-5',WINDOW='.02,-.10,.30,.36',RINGS='[[0.385,0.430,112,246,0.95]]',MIRROR='1,2,152,3,12',REF='0,0,.1,.1,0',DROPS='[]'),None),
 'quay-d':('quay.py',dict(KH,EXP='.07',SKYSAT='.8',PLATE='EN'),None),
 'quay-p':('quay.py',dict(KH,EXP='.07',SKYSAT='.8',PORTRAIT='1',LADDER='0',PLATE='EN P'),None),
}
if __name__=='__main__':
    n,s=sys.argv[1],sys.argv[2]; f,e,p=SHOTS[n]; env=dict(os.environ,MATS=os.environ.get('MATS',os.path.expanduser('~/mats')),S=s,SPP='24',OUT='/tmp/'+n,**{k:v for k,v in e.items() if k!='PLATE'})
    if p: env['PASS']=lanes(p)
    env.update(a.split('=',1) for a in sys.argv[3:])
    if 'PLATE' in e: env['TEX']='/tmp/'+n+'-t'; subprocess.run([py,os.path.join(H,'sign_plate.py'),env['TEX'],*e['PLATE'].split()],env=dict(env,Q=env.get('Q','.6')),check=True,stdout=subprocess.DEVNULL)
    r=subprocess.run([py,os.path.join(H,f)],env=env,capture_output=True,text=True); print((r.stdout.strip().splitlines() or [''])[-1],r.stderr[-1500:] if r.returncode else ''); sys.exit(r.returncode)
