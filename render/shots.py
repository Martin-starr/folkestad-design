"""Every picture's settings in one place. python shots.py roller-d .4 [SPP=20 EXP=.5 ...]  renders one here. The farm reads the same list."""
import json,os,subprocess,sys
H=os.path.dirname(os.path.abspath(__file__)); py=sys.executable
def lanes(f): return subprocess.run([py,os.path.join(H,f)],capture_output=True,text=True).stdout.strip()
KH=dict(VIEW='Khronos PBR Neutral',LOOK='None')
ROL=dict(KH,OVERK='.10',EXP='.62',COL='#2f45e0',THIN='#4256ea',TCOL='#f6edd6',SKYE='1.0',SUN='1.2',DIR='-1.5,1.0,1.1')
CAN=dict(KH,GROUND='canvas',CAMZ='1.7',CANH='70',WALL='#eeece6',BUMP='1.0',BDIST='.010',FOLD='.007',SKYE='2.6',GLINT='[[-2.6,1.6,1.3,1.6,1.8,26],[2.2,-1.9,0.9,0.9,1.3,9]]',ROT='120',SUN='2.0',FILL='.84',EXP='.26',KEY='-3.0,2.0,1.6,1.8,1.8,5',SOFT='1.0',REF='-.035,.05,.12,.17,30')
SHOTS={
 'roller-d':('flat.py',dict(ROL,VW='1.5623',SPAT='[[1005,872,120,30,4]]',MASKED='1',OLD=H+'/old/steel-wall.jpg',STEELH=H+'/old/steel-wall-h.png',ROLL='993.8,868,0',STAMP='FOLKESTAD',TEXT='[["Fresh paint",13,226,200,450,-0.045],["for tired",27,423,200,450,-0.045],["websites.",26,620,200,450,-0.045]]',WIN='-2.4,2.0,1.6,3.2,2.2,26',REF='.90,-.95,3.1,.60,.60,18',NAPW='6',WINDOW='.36,.05,1.45,.92,0'),'pass_d.py'),
 'roller-p':('flat.py',dict({**ROL,'EXP':'.74'},PORTRAIT='1',VW='.45195',WPOW='9',MASKED='1',OLD=H+'/old/steel-wall-p.jpg',STEELH=H+'/old/steel-wall-p-h.png',SPAT='[[350,702,90,26,4]]',ROLL='350,671,-90',FLIP='-1',STAMP='FOLKESTAD',STAMPX='.226',STAMPW='.066',TEXT='[["Fresh paint",10.5,126,77.5,450,-0.045],["for tired",15.5,198,77.5,450,-0.045],["websites.",15,270,77.5,450,-0.045]]',WIN='-1.6,1.7,1.5,2.4,1.8,24',REF='.77,-.64,3.1,.60,.60,18',NAPW='6',WINDOW='.12,.04,.46,.86,0'),'pass_p.py'),
 'can-d':('can.py',dict({**CAN,'CANH':'98'},VW='.612',AT='1118,486',CAMD='-.10,-.52',SHEET='1146,540,650,5',WINDOW='.175,.0,.48,.62',RINGS='[]',MIRROR='8,1,346,-4,24',NAMEAT='297',TROUGH='.36',TCOAT='.55',TCOVER='.45',TWAVE='.2',REF='0,0,.1,.1,0',TEXT='[["Fresh paint",15,234,174,450,-0.052]]',TTHICK='.55',TEDGE='.40',TREF='[[600,196,300,210,3.2,3,2]]',DROPS='[]',WIRE='1',
   WALLRUNS='[[222,5.5,96,2.2],[236,7.5,97,2.6],[248,4.2,58,2.0],[206,3.4,34,1.8],[262,3.0,40,1.7]]',
   SPILLS='[[1.0,[[-72,58,15],[-60,80,23],[-38,99,27],[-10,109,22],[15,111,12]],1.15],[0.1,[[22,123,1.9]],0.8],[0.1,[[30,116,1.1]],0.6]]'),None),
 'can-p':('can.py',dict({**CAN,'CANH':'98'},PORTRAIT='1',VW='.352',AT='194,684',CAMD='-.06,-.50',SHEET='200,690,316,-5',WINDOW='.02,-.13,.38,.44',RINGS='[]',MIRROR='3,1,172,3,24',NAMEAT='297',TROUGH='.36',TCOAT='.55',TCOVER='.45',TWAVE='.2',REF='0,0,.1,.1,0',TEXT='[["Fresh paint",10,128,78,450,-0.052]]',TTHICK='.55',TEDGE='.40',TREF='[[250,108,140,90,3.2,3,2]]',DROPS='[]',WIRE='1',
   WALLRUNS='[[222,5.5,96,2.2],[236,7.5,97,2.6],[248,4.2,58,2.0],[206,3.4,34,1.8],[262,3.0,40,1.7]]',
   SPILLS='[[1.0,[[-72,58,15],[-60,80,23],[-38,99,27],[-10,109,22],[15,111,12]],1.15],[0.1,[[22,123,1.9]],0.8],[0.1,[[30,116,1.1]],0.6]]'),None),
 'quay-d':('quay.py',dict(KH,EXP='.07',SKYSAT='.8',PUD='-.35,-3.75,3.3,2.65,.030',REFL='1.02',RIPPLE='.022',WETC='.03',RIGHZ='.55',PLATE='EN'),None),
 'quay-p':('quay.py',dict(KH,EXP='.07',SKYSAT='.8',PORTRAIT='1',LADDER='0',PUD='0,-2.62,1.5,1.72,.026',REFL='1.02',RIPPLE='.022',WETC='.03',PLATE='EN P'),None),
}
if __name__=='__main__':
    n,s=sys.argv[1],sys.argv[2]; f,e,p=SHOTS[n]; env=dict(os.environ,MATS=os.environ.get('MATS',os.path.expanduser('~/mats')),S=s,SPP='24',OUT='/tmp/'+n,**{k:v for k,v in e.items() if k!='PLATE'})
    if p: env['PASS']=lanes(p)
    env.update(a.split('=',1) for a in sys.argv[3:])
    st={'roller-d':'wall','roller-p':'wall-p',}.get(n)      # the steel under it, made once from the scans
    if st and not os.path.exists(os.path.join(H,'old','steel-'+st+'-h.png')): subprocess.run([py,os.path.join(H,'steelmaps.py'),st],env=env,check=True,stdout=subprocess.DEVNULL)
    if 'PLATE' in e: env['TEX']='/tmp/'+n+'-t'; subprocess.run([py,os.path.join(H,'sign_plate.py'),env['TEX'],*e['PLATE'].split()],env=dict(env,Q=env.get('Q','.6')),check=True,stdout=subprocess.DEVNULL)
    r=subprocess.run([py,os.path.join(H,f)],env=env,capture_output=True,text=True); print((r.stdout.strip().splitlines() or [''])[-1],r.stderr[-1500:] if r.returncode else ''); sys.exit(r.returncode)
