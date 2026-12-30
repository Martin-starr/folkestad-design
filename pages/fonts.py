"""Cut the free typefaces down to what an English page needs: Latin letters, the few signs we use, only the weights we use."""
import subprocess,os
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
U='U+0020-007E,U+00A0,U+00A3,U+00B0,U+00B2,U+00B3,U+00B5,U+00B7,U+00BC-00BE,U+00D7,U+00E9,U+00EB,U+2011,U+2013,U+2014,U+2018,U+2019,U+201C,U+201D,U+2026,U+2032,U+2190-2193,U+2212,U+03BC'
def cut(src,out,axes,feat='kern,liga,calt,ccmp,locl,mark,mkmk,tnum,pnum,case'):
    f=TTFont(os.path.expanduser('~/fonts/src/'+src)); f=instancer.instantiateVariableFont(f,axes); t='/tmp/f.ttf'; f.save(t)
    subprocess.run(['pyftsubset',t,'--unicodes='+U,'--layout-features='+feat,'--flavor=woff2','--output-file='+os.path.expanduser('~/site/'+out)],check=True); print(out,os.path.getsize(os.path.expanduser('~/site/'+out))//1024,'KB',axes)
cut('Parkinsans.ttf','excel/parkinsans.woff2',{'wght':(400,600)})
cut('NationalPark.ttf','sureline/nationalpark.woff2',{'wght':(400,600)})
cut('SofiaSansExtraCondensed.ttf','gariebevan/sofia-xc.woff2',{'wght':(300,500)}); cut('SofiaSans.ttf','gariebevan/sofia.woff2',{'wght':(400,600)})
cut('Geologica.ttf','surepowder/geologica.woff2',{'wght':(100,500),'CRSV':0,'SHRP':0,'slnt':0})
cut('Anybody.ttf','morayblast/anybody.woff2',{'wdth':(100,130),'wght':(300,500)})
