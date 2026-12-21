/* Paper: physics and drawing. Built by kaagaz.py.
   Physics: nodes joined by threads that barely stretch (XPBD, many tiny steps), bending springs with a memory for creases,
   wind pressure on every triangle, glue that peels by the energy rule  pull/width * (1 - cos angle) > G,  pins, threads that snap, wall, ground, poles. */
#include <math.h>
#include <string.h>
#include <stdlib.h>
typedef double D; typedef float f;
#define DOT(a,b) ((a)[0]*(b)[0]+(a)[1]*(b)[1]+(a)[2]*(b)[2])
typedef struct{int n,nd,nb,nt,nm,ncy,nst,ng; D*x,*v,*im,*m; int*di;D*dL,*dc,*dS;unsigned char*da; int*bi;D*bk,*bh,*b0,*by; int*ti;D*ta,*tp; D*G,*anc,*gh,*dmg;unsigned char*gl;D*eg; D*modes; D*gust; D gt0,gdt; D wall,ground; D*off; D*cyl; int*st; D mu,c,dirx,diry,rho,trav; D*fpin; int nsp; int*sp; D*spd; D*cps;} W;
static D gustat(W*w,D t){D u=(t-w->gt0)/w->gdt;if(u<0)u=0;if(u>w->ng-1.001)u=w->ng-1.001;int i=u;u-=i;return w->gust[i]*(1-u)+w->gust[i+1]*u;}
static void wind(W*w,const D*p,D t,D*o){D s=(p[0]*w->dirx+p[1]*w->diry);D U=gustat(w,t-s/6.);D e[3]={0,0,0};for(int i=0;i<w->nm;i++){D*m=w->modes+9*i;D ph=m[0]*p[0]+m[1]*p[1]+m[2]*p[2]-m[3]*t+m[4];D q=sin(ph);e[0]+=m[5]*q;e[1]+=m[6]*q;e[2]+=m[7]*sin(ph*1.0+1.3+m[8]);}
  o[0]=U*(w->dirx+e[0]);o[1]=U*(w->diry+e[1]);o[2]=U*e[2];
  if(w->wall<1e8){D d=w->wall-p[1];if(d<0)d=0;D a=.45+.55*fmin(1,d/.12);o[0]*=a;o[2]*=a;o[1]*=fmin(1,.25+d/.16);}
  if(w->ground>-1e8){D d=p[2]-w->ground;if(d<0)d=0;D a=.42+.58*fmin(1,pow(d/.5,.4));o[0]*=a;o[1]*=a;o[2]*=fmin(1,.3+d/.2);}}
static inline void cross(const D*a,const D*b,D*o){o[0]=a[1]*b[2]-a[2]*b[1];o[1]=a[2]*b[0]-a[0]*b[2];o[2]=a[0]*b[1]-a[1]*b[0];}
void step(W*w,D t,D dt,int ns,int sweeps){int n=w->n;D*F=malloc(n*24),*N=malloc(n*24),*p=malloc(n*24),*lam=malloc(w->nd*8);
 for(int s=0;s<ns;s++,t+=dt){memset(N,0,n*24);for(int i=0;i<n;i++){F[3*i]=0;F[3*i+1]=0;F[3*i+2]=-9.81*w->m[i];}
  for(int k=0;k<w->nt;k++){int a=w->ti[3*k],b=w->ti[3*k+1],c=w->ti[3*k+2];D e1[3],e2[3],nn[3],vm[3],pm[3],u[3];for(int j=0;j<3;j++){e1[j]=w->x[3*b+j]-w->x[3*a+j];e2[j]=w->x[3*c+j]-w->x[3*a+j];vm[j]=(w->v[3*a+j]+w->v[3*b+j]+w->v[3*c+j])/3;pm[j]=(w->x[3*a+j]+w->x[3*b+j]+w->x[3*c+j])/3;}cross(e1,e2,nn);D l=sqrt(DOT(nn,nn))+1e-15;
    int gl=w->gl[a]+w->gl[b]+w->gl[c]; for(int j=0;j<3;j++){N[3*a+j]+=nn[j];N[3*b+j]+=nn[j];N[3*c+j]+=nn[j];nn[j]/=l;} if(gl==3)continue;
    wind(w,pm,t,u);D U=sqrt(DOT(u,u));for(int j=0;j<3;j++)u[j]-=vm[j];D sp=sqrt(DOT(u,u)),vn=DOT(u,nn);D A=w->ta[k];
    /* pressure: across the sheet (broadside drag about 1.9) + a travelling pressure wave, the eddies that roll along a loose sheet and make it flap */
    D P=.5*w->rho*(1.9*sp*vn+ w->trav*U*U*sin(w->tp[2*k]+ (pm[0]*w->dirx+pm[2]*.5)*w->tp[2*k+1]-.55*U*w->tp[2*k+1]*t)); D q=.5*w->rho*.02*sp*A;
    for(int j=0;j<3;j++){D g=(P*A*nn[j]+q*u[j])/3;F[3*a+j]+=g;F[3*b+j]+=g;F[3*c+j]+=g;}}
  for(int i=0;i<n;i++){D l=sqrt(DOT(N+3*i,N+3*i))+1e-15;for(int j=0;j<3;j++)N[3*i+j]/=l;}
  for(int k=0;k<w->nb;k++){int a=w->bi[3*k],b=w->bi[3*k+1],c=w->bi[3*k+2];D h=w->bh[k];D*nb=N+3*b;D q[3],kv=0;for(int j=0;j<3;j++){q[j]=w->x[3*a+j]-2*w->x[3*b+j]+w->x[3*c+j];}kv=DOT(q,nb)/(h*h);D ex=kv-w->b0[k];if(ex>w->by[k])w->b0[k]+=(ex-w->by[k])*fmin(1,40*dt);if(ex<-w->by[k])w->b0[k]+=(ex+w->by[k])*fmin(1,40*dt);
    for(int j=0;j<3;j++){D r=w->bk[k]*(q[j]-w->b0[k]*h*h*nb[j]) + w->bk[k]*.0016*(w->v[3*a+j]-2*w->v[3*b+j]+w->v[3*c+j]);F[3*a+j]-=r;F[3*b+j]+=2*r;F[3*c+j]-=r;}}
  for(int i=0;i<n;i++)for(int j=0;j<3;j++){D*v=w->v+3*i+j;if(w->im[i]>0&&!w->gl[i]){*v+=F[3*i+j]*w->im[i]*dt;*v*=1-w->c*dt;D lim=30;if(*v>lim)*v=lim;if(*v<-lim)*v=-lim;}else *v=0;p[3*i+j]=w->x[3*i+j];w->x[3*i+j]+=*v*dt;}
  memset(lam,0,w->nd*8);D id2=1/(dt*dt);
  for(int q=0;q<sweeps;q++){for(int k0=0;k0<w->nd;k0++){int k=q&1?w->nd-1-k0:k0;if(!w->da[k])continue;int a=w->di[2*k],b=w->di[2*k+1];D wa=w->gl[a]?0:w->im[a],wb=w->gl[b]?0:w->im[b];if(wa+wb==0)continue;D d[3];for(int j=0;j<3;j++)d[j]=w->x[3*a+j]-w->x[3*b+j];D l=sqrt(DOT(d,d))+1e-12;D C=l-w->dL[k],al=w->dc[k]*id2;D dl=(-C-al*lam[k])/(wa+wb+al);lam[k]+=dl;dl/=l;for(int j=0;j<3;j++){w->x[3*a+j]+=wa*dl*d[j];w->x[3*b+j]-=wb*dl*d[j];}}
   for(int k=0;k<w->nst;k++){int a=w->st[2*k],b=w->st[2*k+1];D*A=w->x+3*a,*B=w->x+3*b;D dx=A[0]-B[0],dy=A[1]-B[1];if(dx*dx+dy*dy<.0012){D e=.0016-(A[2]-B[2]);if(e>0&&e<.03){D wa=w->im[a],wb=w->im[b];if(wa+wb>0){A[2]+=e*wa/(wa+wb);B[2]-=e*wb/(wa+wb);}}}}
   /* cloth layers: two points that lie on different layers (a fold, front and back of a garment) never come closer than spd: they slide apart instead of passing through */
   for(int k=0;k<w->nsp;k++){int a=w->sp[2*k],b=w->sp[2*k+1];D*A=w->x+3*a,*B=w->x+3*b;D d[3]={A[0]-B[0],A[1]-B[1],A[2]-B[2]};D l=sqrt(DOT(d,d));D m=w->spd[k];if(l<m){D wa=w->im[a],wb=w->im[b];if(wa+wb>0){D e=(m-l)/(l+1e-9)/(wa+wb);if(l<1e-6){d[0]=0;d[1]=1;d[2]=0;e=m/(wa+wb);}for(int j=0;j<3;j++){A[j]+=d[j]*e*wa;B[j]-=d[j]*e*wb;}}}}
   for(int i=0;i<n;i++){if(w->gl[i]||w->im[i]==0)continue;D*X=w->x+3*i,*P0=p+3*i;
    if(w->wall<1e8&&X[1]>w->wall-w->off[i]){D e=X[1]-(w->wall-w->off[i]);X[1]-=e;D tx=X[0]-P0[0],tz=X[2]-P0[2],tl=sqrt(tx*tx+tz*tz);D k=tl>0?fmin(1,w->mu*e/tl):0;X[0]-=tx*k;X[2]-=tz*k;}
    if(w->ground>-1e8&&X[2]<w->ground+w->off[i]){D e=w->ground+w->off[i]-X[2];X[2]+=e;D tx=X[0]-P0[0],ty=X[1]-P0[1],tl=sqrt(tx*tx+ty*ty);D k=tl>0?fmin(1,w->mu*e/tl):0;X[0]-=tx*k;X[1]-=ty*k;}
    for(int c=0;c<w->ncy;c++){D*C=w->cyl+5*c;if(X[2]<C[3]||X[2]>C[4])continue;D dx=X[0]-C[0],dy=X[1]-C[1],r=sqrt(dx*dx+dy*dy)+1e-12,e=C[2]+w->off[i]-r;if(e>0){D nx=dx/r,ny=dy/r;X[0]+=nx*e;X[1]+=ny*e;D tx=X[0]-P0[0],ty=X[1]-P0[1],tz=X[2]-P0[2],tn=tx*nx+ty*ny;tx-=tn*nx;ty-=tn*ny;D tl=sqrt(tx*tx+ty*ty+tz*tz),k=tl>0?fmin(1,w->mu*1.3*e/tl):0;X[0]-=tx*k;X[1]-=ty*k;X[2]-=tz*k;}}}}
  for(int i=0;i<n;i++)if(w->im[i]>0&&!w->gl[i])for(int j=0;j<3;j++)w->v[3*i+j]=(w->x[3*i+j]-p[3*i+j])/dt;
  /* threads that snap; pull on glued and pinned nodes */
  memset(w->fpin,0,n*24);for(int k=0;k<w->nd;k++){if(!w->da[k])continue;D fo=-lam[k]*id2;int a=w->di[2*k],b=w->di[2*k+1];if(w->dS[k]>0&&fo>w->dS[k]){w->dmg[w->n+k]+=dt*(fo/w->dS[k]-1)*60;if(w->dmg[w->n+k]>1){w->da[k]=0;continue;}} if(fo>0&&(w->gl[a]||w->gl[b]||w->im[a]==0||w->im[b]==0)){D d[3],l;for(int j=0;j<3;j++)d[j]=w->x[3*b+j]-w->x[3*a+j];l=sqrt(DOT(d,d))+1e-12;for(int j=0;j<3;j++){w->fpin[3*a+j]+=fo*d[j]/l;w->fpin[3*b+j]-=fo*d[j]/l;}}}
  for(int i=0;i<n;i++)if(w->gl[i]&&w->G[i]>0){D*g=w->fpin+3*i;for(int j=0;j<3;j++)g[j]+=F[3*i+j];D l=sqrt(DOT(g,g)),E=0;if(g[1]<0||w->wall>1e8)E=(l-DOT(g,w->eg+3*i))/w->gh[i];w->dmg[i]+=((E/w->G[i])-w->dmg[i])*fmin(1,dt/.012);if(w->dmg[i]>1){w->gl[i]=0;}}
 }free(F);free(N);free(p);free(lam);}
void wind_at(W*w,const D*p,int n,D t,D*o){for(int i=0;i<n;i++)wind(w,p+3*i,t,o+3*i);}
/* ---------------- drawing ---------------- */
typedef struct{f R[9],p[3],fx,cx,cy;}Cam; static Cam C; static int WW,HH;static f*RGB,*Z;
static f L[3],LC[3];static int SN;static f*SM,*SS,*SA;static f sB[12];  /* sun map: papers, static things; ambient map along the surface normal */
static f aB[12];static const f*PR;static int PN;
void set_cam(const f*a){memcpy(C.R,a,36);memcpy(C.p,a+9,12);C.fx=a[12];C.cx=a[13];C.cy=a[14];}
void set_target(int w,int h,f*rgb,f*z){WW=w;HH=h;RGB=rgb;Z=z;}
/* light frame b: right(3) up(3) toward-light(3) centre(3)/half packed as 12 floats: rows scaled so that map coords are -1..1, depth in metres */
void set_light(const f*l,const f*lc,int sn,f*sm,f*ss,f*sa,const f*sb,const f*ab,const f*probe,int pn){memcpy(L,l,12);memcpy(LC,lc,12);SN=sn;SM=sm;SS=ss;SA=sa;memcpy(sB,sb,48);memcpy(aB,ab,48);PR=probe;PN=pn;}
static inline void lp(const f*b,const f*v,f*o){f d[3]={v[0]-b[9],v[1]-b[10],v[2]-b[11]};o[0]=(DOT(b,d)*.5f+.5f)*SN;o[1]=(DOT(b+3,d)*.5f+.5f)*SN;o[2]=DOT(b+6,d);}
/* depth of triangles into a light map (largest toward-light value wins) */
void cast(int which,const f*V,int n,const int*F,int m){f*M=which==0?SM:which==1?SS:SA;const f*b=which==2?aB:sB;f*S=malloc(n*12);for(int i=0;i<n;i++)lp(b,V+3*i,S+3*i);
 for(int k=0;k<m;k++){f*a=S+3*F[3*k],*c=S+3*F[3*k+1],*e=S+3*F[3*k+2];f ar=(c[0]-a[0])*(e[1]-a[1])-(e[0]-a[0])*(c[1]-a[1]);if(fabsf(ar)<1e-7f)continue;int x0=fmaxf(0,floorf(fminf(a[0],fminf(c[0],e[0])))),x1=fminf(SN-1,ceilf(fmaxf(a[0],fmaxf(c[0],e[0])))),y0=fmaxf(0,floorf(fminf(a[1],fminf(c[1],e[1])))),y1=fminf(SN-1,ceilf(fmaxf(a[1],fmaxf(c[1],e[1]))));f ia=1/ar;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){f px=x+.5f,py=y+.5f;f u=((px-a[0])*(e[1]-a[1])-(e[0]-a[0])*(py-a[1]))*ia,v=((c[0]-a[0])*(py-a[1])-(px-a[0])*(c[1]-a[1]))*ia;if(u<0||v<0||u+v>1)continue;f z=a[2]+u*(c[2]-a[2])+v*(e[2]-a[2]);f*q=M+(size_t)y*SN+x;if(z>*q)*q=z;}}free(S);}
static const f PX[16]={-.94f,.94f,-.09f,.34f,-.81f,.28f,-.38f,.97f,.44f,.53f,-.26f,.79f,-.24f,-.81f,.2f,.14f},PY[16]={-.4f,-.77f,-.93f,.29f,.46f,-.48f,.28f,.1f,-.97f,.6f,-.42f,.19f,.8f,.91f,.97f,-.14f};
static f lit(const f*M,const f*p,f bias,f rot){f q[3];lp(sB,p,q);if(q[0]<2||q[1]<2||q[0]>SN-3||q[1]>SN-3)return 1;f tex=SN*.5f*sqrtf(DOT(sB,sB));f c=cosf(rot),s=sinf(rot);f R=fminf(.05f*tex,40);f bd=0;int bn=0;for(int i=0;i<16;i++){int x=q[0]+(PX[i]*c-PY[i]*s)*R,y=q[1]+(PX[i]*s+PY[i]*c)*R;if(x<0||y<0||x>=SN||y>=SN)continue;f z=M[(size_t)y*SN+x];if(z>q[2]+bias){bd+=z-q[2];bn++;}}{f z=M[(size_t)(int)q[1]*SN+(int)q[0]];if(z>q[2]+bias){bd+=z-q[2];bn++;}}if(!bn)return 1;bd/=bn;
 f r=fmaxf(1.1f,bd*.0105f*tex);int h=0;for(int i=0;i<16;i++){int x=q[0]+(PX[i]*c-PY[i]*s)*r,y=q[1]+(PX[i]*s+PY[i]*c)*r;if(x<0||y<0||x>=SN||y>=SN)continue;if(M[(size_t)y*SN+x]>q[2]+bias)h++;}return 1-h/16.f;}
static f near_(const f*p,f rot){f q[3];lp(aB,p,q);f tex=SN*.5f*sqrtf(DOT(aB,aB));f o=0;for(int i=0;i<16;i++){f R=.07f*tex*(.3f+.7f*i/15);int x=q[0]+cosf(rot+i*2.4f)*R,y=q[1]+sinf(rot+i*2.4f)*R;if(x<0||y<0||x>=SN||y>=SN)continue;f d=SA[(size_t)y*SN+x]-q[2];if(d>.0015f)o+=expf(-d/.11f);}return 1-.62f*o/16;}
static inline void amb(const f*n,f*o){f x=DOT(C.R,n),y=DOT(C.R+3,n);f l=sqrtf(x*x+y*y);if(l>.97f){x*=.97f/l;y*=.97f/l;}f u=(x*.5f+.5f)*(PN-1),v=(.5f-y*.5f)*(PN-1);int i=u,j=v;if(i>PN-2)i=PN-2;if(j>PN-2)j=PN-2;f a=u-i,b=v-j;const f*p=PR+3*(j*PN+i);for(int c=0;c<3;c++)o[c]=(p[c]*(1-a)+p[3+c]*a)*(1-b)+(p[3*PN+c]*(1-a)+p[3*PN+3+c]*a)*b;}
typedef struct{const f*t[8];int w[8],h[8],n;}Mip;
static Mip mips(const f*a,int w,int h){Mip m;m.n=1;m.t[0]=a;m.w[0]=w;m.h[0]=h;while(m.n<8&&m.w[m.n-1]>=8&&m.h[m.n-1]>=8){a=m.t[m.n-1]+4*(size_t)m.w[m.n-1]*m.h[m.n-1];m.w[m.n]=m.w[m.n-1]/2;m.h[m.n]=m.h[m.n-1]/2;m.t[m.n]=a;m.n++;}return m;}
static inline void smp(const Mip*m,f u,f v,f lod,f*o){int l=lod<0?0:(int)lod;f fl=lod-l;if(lod<0)fl=0;if(l>=m->n-1){l=m->n-1;fl=0;}f r[2][4];for(int k=0;k<=(fl>0);k++){int w=m->w[l+k],h=m->h[l+k];f x=u*w-.5f,y=v*h-.5f;if(x<0)x=0;if(y<0)y=0;if(x>w-1.001f)x=w-1.001f;if(y>h-1.001f)y=h-1.001f;int i=x,j=y;f a=x-i,b=y-j;const f*p=m->t[l+k]+4*((size_t)j*w+i);for(int c=0;c<4;c++)r[k][c]=(p[c]*(1-a)+p[4+c]*a)*(1-b)+(p[4*w+c]*(1-a)+p[4*w+4+c]*a)*b;}for(int c=0;c<4;c++)o[c]=fl>0?r[0][c]*(1-fl)+r[1][c]*fl:r[0][c];}
void mip_build(f*a,int w,int h){f*s=a;while(w>=8&&h>=8){f*d=s+4*(size_t)w*h;int W2=w/2,H2=h/2;for(int y=0;y<H2;y++)for(int x=0;x<W2;x++)for(int c=0;c<4;c++)d[4*((size_t)y*W2+x)+c]=.25f*(s[4*((size_t)2*y*w+2*x)+c]+s[4*((size_t)2*y*w+2*x+1)+c]+s[4*((size_t)(2*y+1)*w+2*x)+c]+s[4*((size_t)(2*y+1)*w+2*x+1)+c]);s=d;w=W2;h=H2;}}
void sheet(const f*V,const f*N,const f*UV,int n,const int*F,int m,const f*fa,int fw,int fh,const f*ba,int bw,int bh,f trans,f gloss,f side){
 Mip A=mips(fa,fw,fh),B=mips(ba,bw,bh);f*S=malloc(n*12);for(int i=0;i<n;i++){f a[3]={V[3*i]-C.p[0],V[3*i+1]-C.p[1],V[3*i+2]-C.p[2]};f q=-DOT(C.R+6,a);if(q<.03f){S[3*i+2]=-1;continue;}S[3*i]=C.cx+C.fx*DOT(C.R,a)/q;S[3*i+1]=C.cy-C.fx*DOT(C.R+3,a)/q;S[3*i+2]=q;}
 for(int k=0;k<m;k++){int ia=F[3*k],ib=F[3*k+1],ic=F[3*k+2];f*a=S+3*ia,*b=S+3*ib,*c=S+3*ic;if(a[2]<0||b[2]<0||c[2]<0)continue;f ar=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);if(fabsf(ar)<1e-6f)continue;int x0=fmaxf(0,ceilf(fminf(a[0],fminf(b[0],c[0]))-.5f)),x1=fminf(WW-1,floorf(fmaxf(a[0],fmaxf(b[0],c[0]))-.5f)),y0=fmaxf(0,ceilf(fminf(a[1],fminf(b[1],c[1]))-.5f)),y1=fminf(HH-1,floorf(fmaxf(a[1],fmaxf(b[1],c[1]))-.5f));f inv=1/ar;
  const f*ua=UV+2*ia,*ub=UV+2*ib,*uc=UV+2*ic;f ta=fabsf((ub[0]-ua[0])*(uc[1]-ua[1])-(uc[0]-ua[0])*(ub[1]-ua[1]));f lod=.5f*log2f(fmaxf(1e-9f,ta*fw*fh/fabsf(ar)))-.35f;int front=(ar<0)==(side>0);f zb=front?0:fabsf(side)-1; /* the back of a wall sheet shows only where it is folded over its own front: draw it on top */
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){f px=x+.5f,py=y+.5f;f u=((px-a[0])*(c[1]-a[1])-(c[0]-a[0])*(py-a[1]))*inv,v=((b[0]-a[0])*(py-a[1])-(px-a[0])*(b[1]-a[1]))*inv,w=1-u-v;if(u<0||v<0||w<0)continue;f iz=w/a[2]+u/b[2]+v/c[2],z=1/iz;size_t i=(size_t)y*WW+x;if(z-zb>=Z[i])continue;f g0=w/a[2]*z,g1=u/b[2]*z,g2=v/c[2]*z;f U=g0*ua[0]+g1*ub[0]+g2*uc[0],Vv=g0*ua[1]+g1*ub[1]+g2*uc[1];f T[4];if(front)smp(&A,U,Vv,lod,T);else smp(&B,1-U,Vv,lod,T);if(T[3]<.5f)continue;
   f nn[3],P[3];for(int j=0;j<3;j++){nn[j]=g0*N[3*ia+j]+g1*N[3*ib+j]+g2*N[3*ic+j];P[j]=g0*V[3*ia+j]+g1*V[3*ib+j]+g2*V[3*ic+j];}f l=1/sqrtf(DOT(nn,nn)+1e-12f);f vd[3]={C.p[0]-P[0],C.p[1]-P[1],C.p[2]-P[2]};if(DOT(nn,vd)<0)l=-l;for(int j=0;j<3;j++)nn[j]*=l;
   f rot=fmodf(x*2.39f+y*5.71f,6.283f);f nl=DOT(nn,L);f sh=0,o1=.0035f+.004f*(1-fabsf(nl));sh=lit(SM,P,o1,rot);if(sh>0)sh*=lit(SS,P,.012f,rot);f am[3];amb(nn,am);f dif=nl>0?nl:0,tr=nl<0?-nl*trans:nl*trans*.0f;f tone=(T[0]+T[1]+T[2])/3;f hv[3];f vl=1/sqrtf(DOT(vd,vd));for(int j=0;j<3;j++)hv[j]=vd[j]*vl+L[j];f hl=1/sqrtf(DOT(hv,hv)+1e-9f);f sp=gloss*powf(fmaxf(0,DOT(nn,hv)*hl),28)*(nl>0);
   for(int j=0;j<3;j++)RGB[3*i+j]=(T[j]/tone*tone)*((dif+tr*(j==2?.62f:j==1?.85f:1))*sh*LC[j]+am[j])+sp*sh*LC[j];Z[i]=z-zb;}}free(S);}
/* background: sky-lit plate + sun-lit plate with the papers' moving shadow, and a soft contact shadow */
void ground(const f*sky,const f*sun,const f*depth,int sw,int sh,int ss){for(int y=0;y<HH;y++)for(int x=0;x<WW;x++){size_t i=(size_t)y*WW+x;if(Z[i]<1e8f)continue;int bx=x/ss,by=y/ss;size_t b=(size_t)by*sw+bx;f z=depth[b];const f*k=sky+3*b,*s=sun+3*b;if(z>1e8f){for(int j=0;j<3;j++)RGB[3*i+j]=k[j]+s[j];continue;}
  f a=(x+.5f-C.cx)/C.fx,c=-(y+.5f-C.cy)/C.fx,P[3];for(int j=0;j<3;j++)P[j]=C.p[j]+z*(C.R[j]*a+C.R[3+j]*c-C.R[6+j]);f rot=fmodf(x*2.39f+y*5.71f,6.283f);f h=s[0]+s[1]+s[2]>.002f?lit(SM,P,.003f,rot):1,o=near_(P,rot);for(int j=0;j<3;j++)RGB[3*i+j]=k[j]*o+s[j]*h*(.5f+.5f*o);}}
void depth_mesh(const f*V,int n,const int*F,int m){f*S=malloc(n*12);for(int i=0;i<n;i++){f a[3]={V[3*i]-C.p[0],V[3*i+1]-C.p[1],V[3*i+2]-C.p[2]};f q=-DOT(C.R+6,a);S[3*i+2]=q<.03f?-1:q;if(q<.03f)continue;S[3*i]=C.cx+C.fx*DOT(C.R,a)/q;S[3*i+1]=C.cy-C.fx*DOT(C.R+3,a)/q;}
 for(int k=0;k<m;k++){f*a=S+3*F[3*k],*b=S+3*F[3*k+1],*c=S+3*F[3*k+2];if(a[2]<0||b[2]<0||c[2]<0)continue;f ar=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);if(fabsf(ar)<1e-6f)continue;int x0=fmaxf(0,ceilf(fminf(a[0],fminf(b[0],c[0]))-.5f)),x1=fminf(WW-1,floorf(fmaxf(a[0],fmaxf(b[0],c[0]))-.5f)),y0=fmaxf(0,ceilf(fminf(a[1],fminf(b[1],c[1]))-.5f)),y1=fminf(HH-1,floorf(fmaxf(a[1],fmaxf(b[1],c[1]))-.5f));f inv=1/ar;for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){f px=x+.5f,py=y+.5f;f u=((px-a[0])*(c[1]-a[1])-(c[0]-a[0])*(py-a[1]))*inv,v=((b[0]-a[0])*(py-a[1])-(px-a[0])*(b[1]-a[1]))*inv,w=1-u-v;if(u<0||v<0||w<0)continue;f z=1/(w/a[2]+u/b[2]+v/c[2]);size_t i=(size_t)y*WW+x;if(z<Z[i])Z[i]=z;}}free(S);}
