// tooth.c: five blasted fields in one piece of steel. Thousands of sharp hits, same recipe as kit/steel.js, but in real micrometres.
// ./tooth out.f32 step_um x0 nx ny nf  then nf times: from_um to_um Rz seed.   Each field ends up with exactly Rz from peak to valley along the cut (first row).
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
static unsigned long long s_; static double R(){s_=s_*6364136223846793005ULL+1442695040888963407ULL;return ((s_>>33)&0x7fffffff)/2147483648.0;}
int main(int c,char**v){double st=atof(v[2]),x0=atof(v[3]);int nx=atoi(v[4]),ny=atoi(v[5]),nf=atoi(v[6]);float*O=calloc((size_t)nx*ny,4);
 double B=atof(getenv("BLEND")?getenv("BLEND"):"14"),SC=atof(getenv("SC")?getenv("SC"):"1.9"),COV=atof(getenv("COV")?getenv("COV"):"11");
 for(int f=0;f<nf;f++){double a=atof(v[7+f*4]),b=atof(v[8+f*4]),rz=atof(v[9+f*4]);s_=atoi(v[10+f*4])*7919ULL+13;for(int i=0;i<20;i++)R();
  int i0=(int)floor((a-B-x0)/st),i1=(int)ceil((b+B-x0)/st);if(i0<0)i0=0;if(i1>nx)i1=nx;int w=i1-i0;float*h=calloc((size_t)w*ny,4);double S=SC*rz/st;
  double area=(double)w*ny,Qm=S*.42;long T=(long)(COV*area/(3.14159*Qm*Qm));if(T<4000)T=4000;
  for(long i=0;i<T;i++){double k=(double)i/T,Q=S*(27-20.5*pow(k,.34))/27*(.45+1.05*R()*R()+.25*R());if(Q<1.2)Q=1.2;double cx=R()*(w+2*Q)-Q,cy=R()*(ny+2*Q)-Q,an=R()*6.283,st2=.55+.75*R(),ca=cos(an),sa=sin(an),dp=Q*(.17+.20*R()),tx=(R()-.5)*.8,ty=(R()-.5)*.8,p=1+.7*R();int nfc=3+(int)(R()*3);double A[6],D[6];
   for(int q=0;q<nfc;q++){double g=an+(q+.55*(R()-.5))*6.283/nfc,l=.72+.6*R(),cc=cos(g)*l,d=sin(g)*l,u=cc*ca+d*sa,ww=(-cc*sa+d*ca)/st2;A[q]=(u*ca-ww*sa)/Q;D[q]=(u*sa+ww*ca)/Q;}
   double m=0;int mc=0;for(int j=0;j<9;j++){int x=(int)(cx+((j%3)-1)*Q*.6),y=(int)(cy+((j/3)-1)*Q*.6);if(x<0)x=0;if(x>=w)x=w-1;if(y<0)y=0;if(y>=ny)y=ny-1;m+=h[(size_t)y*w+x];mc++;}m=m/mc-dp;
   int q=(int)ceil(Q*6.5),xa=(int)cx-q,xb=(int)cx+q,ya=(int)cy-q,yb=(int)cy+q;if(xa<0)xa=0;if(ya<0)ya=0;if(xb>=w)xb=w-1;if(yb>=ny)yb=ny-1;
   for(int y=ya;y<=yb;y++)for(int x=xa;x<=xb;x++){double dx=x-cx,dy=y-cy,d=-9;for(int e=0;e<nfc;e++){double t=dx*A[e]+dy*D[e];if(t>d)d=t;}if(d>3.2)continue;float*o=&h[(size_t)y*w+x];double z=m+dp*(pow(d<0?0:d,p)*1.2+(tx*dx+ty*dy)/Q);if(z<*o)*o=z;else if(d>1.02&&d<1.5)*o+=dp*.05*(1.5-d);}}
  // measure along the cut, inside the field only
  int ia=(int)((a-x0)/st)-i0,ib=(int)((b-x0)/st)-i0;if(ia<0)ia=0;if(ib>w)ib=w;if(getenv("SEE0"))ia=fmax(ia,(atof(getenv("SEE0"))-x0)/st-i0);if(getenv("SEE1"))ib=fmin(ib,(atof(getenv("SEE1"))-x0)/st-i0);
  double lo=1e9,hi=-1e9,av=0;for(int x=ia;x<ib;x++){double z=h[x];if(z<lo)lo=z;if(z>hi)hi=z;av+=z;}av/=(ib-ia);int cr=0;for(int x=ia+1;x<ib;x++)if((h[x-1]<av)!=(h[x]<av))cr++;double native=(hi-lo)*st,g=rz/(hi-lo),am=0;for(size_t i=0;i<(size_t)w*ny;i++)am+=h[i];am/=(double)w*ny;
  fprintf(stderr,"Rz %.0f um: hits %ld, native depth %.1f um, stretched x%.2f, wave length %.0f um\n",rz,T,native,g*1.0/1.0/ (1/st) ,2*(ib-ia)*st/(cr+1e-9));
  for(int y=0;y<ny;y++)for(int x=0;x<w;x++){double X=(x+i0)*st+x0,wa=f==0?1:(X-(a-B))/(2*B),wb=f==nf-1?1:((b+B)-X)/(2*B);wa=wa<0?0:wa>1?1:wa;wb=wb<0?0:wb>1?1:wb;O[(size_t)y*nx+x+i0]+=(h[(size_t)y*w+x]-am)*g*(wa<wb?wa:wb);}
  free(h);}
 FILE*o=fopen(v[1],"wb");fwrite(O,4,(size_t)nx*ny,o);fclose(o);return 0;}
