/* Small z-buffer renderer. Colours come from the light-baked layer pictures (looked up where each point was at rest),
   so moved geometry keeps the light of the full render. Built by hawa.py. mausam copy: water colour and glitter colour are arguments, the sky can drift. */
#include <math.h>
#include <string.h>
#include <stdlib.h>
typedef struct{float R[9],p[3],f,cx,cy;}Cam;
static Cam C0,C1; static float C0f; static int W,H,Y0; static float*RGB,*Z,*E; static int MIR;
static const float*TX;static int TW,TH; static int MODE;       /* 0 depth only, 1 test visibility, 2 draw */
void set_cam(int k,const float*a){Cam*c=k?&C1:&C0;memcpy(c->R,a,36);memcpy(c->p,a+9,12);c->f=a[12];c->cx=a[13];c->cy=a[14];}
void set_target(int w,int h,int y0,float*rgb,float*z,float*e,int mir,int mode){W=w;H=h;Y0=y0;RGB=rgb;Z=z;E=e;MIR=mir;MODE=mode;}
void set_tex(const float*t,int w,int h){TX=t;TW=w;TH=h;}
static inline void proj(const Cam*c,const float*v,float*o){float a=v[0]-c->p[0],b=v[1]-c->p[1],d=v[2]-c->p[2];const float*R=c->R;float q0=R[0]*a+R[1]*b+R[2]*d,q1=R[3]*a+R[4]*b+R[5]*d,q2=-(R[6]*a+R[7]*b+R[8]*d);if(q2<.05f){o[2]=-1;o[0]=o[1]=0;return;}o[0]=c->cx+c->f*q0/q2;o[1]=c->cy-c->f*q1/q2;o[2]=q2;}
static inline int tex(float u,float v,float*o){u-=.5f;v-=.5f;if(u<0||v<0||u>=TW-1||v>=TH-1)return 0;int x=(int)u,y=(int)v;float a=u-x,b=v-y;const float*p=TX+4*((size_t)y*TW+x),*q=p+4*TW;float w0=(1-a)*(1-b),w1=a*(1-b),w2=(1-a)*b,w3=a*b;float A=w0*p[3]+w1*p[7]+w2*q[3]+w3*q[7];if(A<.88f)return 0;A=1/A;for(int i=0;i<3;i++)o[i]=(w0*p[i]+w1*p[4+i]+w2*q[i]+w3*q[4+i])*A;return 1;}
/* s: screen x,y,depth  r: rest uv  c: fallback colours  z: world height */
static inline void tri(const float*s0,const float*s1,const float*s2,const float*r0,const float*r1,const float*r2,const float*c0,const float*c1,const float*c2,int look,float z0,float z1,float z2,int clip,float em){
  if(s0[2]<0||s1[2]<0||s2[2]<0)return; float x0=s0[0],y0=s0[1],x1=s1[0],y1=s1[1],x2=s2[0],y2=s2[1]; float ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if(fabsf(ar)<1e-6f)return;
  float mx=fminf(x0,fminf(x1,x2)),Mx=fmaxf(x0,fmaxf(x1,x2)),my=fminf(y0,fminf(y1,y2)),My=fmaxf(y0,fmaxf(y1,y2)); if(Mx<0||mx>W||My<Y0||my>H)return;
  int ix=(int)ceilf(fmaxf(mx,0)-.5f),Ix=(int)floorf(fminf(Mx,W)-.5f),iy=(int)ceilf(fmaxf(my,Y0)-.5f),Iy=(int)floorf(fminf(My,H)-.5f); if(ix<0)ix=0;if(iy<Y0)iy=Y0;if(Ix>W-1)Ix=W-1;if(Iy>H-1)Iy=H-1;
  float ia=1/ar,d0=1/s0[2],d1=1/s1[2],d2=1/s2[2];
  for(int y=iy;y<=Iy;y++){float py=y+.5f;for(int x=ix;x<=Ix;x++){float px=x+.5f;float b1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))*ia,b2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))*ia,b0=1-b1-b2; if(b0<0||b1<0||b2<0)continue;
    float iz=b0*d0+b1*d1+b2*d2,d=1/iz; size_t k=(size_t)(y-Y0)*W+x; if(d>=Z[k])continue; float g0=b0*d0*d,g1=b1*d1*d,g2=b2*d2*d; if(clip&&g0*z0+g1*z1+g2*z2<0)continue; Z[k]=d; if(MODE!=2)continue;
    if(em>0){E[k]=em;continue;} if(E[k]!=0)E[k]=0; float o[3]; if(!(look&&tex(g0*r0[0]+g1*r1[0]+g2*r2[0],g0*r0[1]+g1*r1[1]+g2*r2[1],o)))for(int i=0;i<3;i++)o[i]=g0*c0[i]+g1*c1[i]+g2*c2[i]; memcpy(RGB+3*k,o,12);}}}
static inline void P1(const float*v,float*o){float q[3]={v[0],v[1],MIR?-v[2]:v[2]};proj(&C1,q,o);}
static int seen(const float*s,float tol){int x=(int)s[0],y=(int)s[1];if(s[2]<0||x<0||y<Y0||x>=W||y>=H)return 0;return s[2]<=Z[(size_t)(y-Y0)*W+x]+tol;}
void draw_mesh(int n,const float*Vr,const float*Vn,int m,const int*F,float*col,unsigned char*vis,int clip,float em,float tol){
  float*S=malloc(n*12),*R=malloc(n*12); for(int i=0;i<n;i++){P1(Vn+3*i,S+3*i);proj(&C0,Vr+3*i,R+3*i);}
  if(MODE==1){for(int i=0;i<n;i++){float o[3];vis[i]=seen(S+3*i,tol)&&tex(R[3*i],R[3*i+1],o);if(vis[i])memcpy(col+3*i,o,12);}}
  else for(int j=0;j<m;j++){int a=F[3*j],b=F[3*j+1],c=F[3*j+2];tri(S+3*a,S+3*b,S+3*c,R+3*a,R+3*b,R+3*c,col+3*a,col+3*b,col+3*c,vis?(vis[a]&vis[b]&vis[c]):0,Vn[3*a+2],Vn[3*b+2],Vn[3*c+2],clip,em);}
  free(S);free(R);}
static inline void rodr(const float*a,float c,float s,const float*v,float*o){float d=(a[0]*v[0]+a[1]*v[1]+a[2]*v[2])*(1-c);o[0]=v[0]*c+(a[1]*v[2]-a[2]*v[1])*s+a[0]*d;o[1]=v[1]*c+(a[2]*v[0]-a[0]*v[2])*s+a[1]*d;o[2]=v[2]*c+(a[0]*v[1]-a[1]*v[0])*s+a[2]*d;}
static inline float hsh(unsigned i){i=(i^61)^(i>>16);i*=9;i^=i>>4;i*=0x27d4eb2d;i^=i>>15;return (i&0xffffff)/16777216.f;}
/* instances. kind 0: sprig of leaves (leaf = 21 vertices after nt twig vertices), 1: grass/reed (np vertices a blade), 2: rigid
   M: rest matrix 3x4, D: shift(3) rot(3) amp(1) per copy; parts: pcol/pvis per copy*part */
void draw_inst(int kind,int nt,int np,int nv,const float*v,int m,const int*F,int N,const float*M,const float*D,float t,int seed,float*pcol,unsigned char*pvis,int clip,float tol){
  int parts=(nv-nt)/np+(nt>0); int*pt=malloc(nv*4);for(int i=0;i<nv;i++)pt[i]=i<nt?parts-1:(i-nt)/np; int nl=(nv-nt)/np;
  float*w=malloc(nv*12),*u=malloc(nv*12),*S=malloc(nv*12),*R=malloc(nv*12);
  for(int i=0;i<N;i++){const float*A=M+12*i,*q=D+7*i; float o0[3]={A[3],A[7],A[11]}; float c[3]; proj(&C1,(float[3]){o0[0]+q[0],o0[1]+q[1],MIR?-(o0[2]+q[2]):o0[2]+q[2]},c); if(c[2]<0)continue; float rad=C1.f*2.2f*sqrtf(A[0]*A[0]+A[4]*A[4]+A[8]*A[8])*(kind==0&&np==21?1.f:1.f)/c[2]; if(c[0]<-rad||c[0]>W+rad||c[1]<Y0-rad||c[1]>H+rad)continue;
    for(int k=0;k<nv;k++)for(int j=0;j<3;j++)w[3*k+j]=A[4*j]*v[3*k]+A[4*j+1]*v[3*k+1]+A[4*j+2]*v[3*k+2];
    float th=sqrtf(q[3]*q[3]+q[4]*q[4]+q[5]*q[5]),ax[3]={0,0,1},ct=1,st=0; if(th>1e-5f){for(int j=0;j<3;j++)ax[j]=q[3+j]/th;ct=cosf(th);st=sinf(th);}
    if(kind==1){for(int k=0;k<nv;k++){float z=w[3*k+2],*a=w+3*k,*b=u+3*k; float f=z*z*q[6]; float dx=q[3]*f,dy=q[4]*f; float l=dx*dx+dy*dy; b[0]=a[0]+dx;b[1]=a[1]+dy;b[2]=z-.5f*l/fmaxf(z,.05f);}}
    else{ memcpy(u,w,nv*12);
      if(kind==0)for(int l=0;l<nl;l++){float*a=w+3*(nt+l*np),*b=u+3*(nt+l*np),*B=a+21; float X[3]={a[3*17]-a[3*3],a[3*17+1]-a[3*3+1],a[3*17+2]-a[3*3+2]},Y[3]={a[3*13]-B[0],a[3*13+1]-B[1],a[3*13+2]-B[2]}; float n1=1/sqrtf(X[0]*X[0]+X[1]*X[1]+X[2]*X[2]+1e-12f),n2=1/sqrtf(Y[0]*Y[0]+Y[1]*Y[1]+Y[2]*Y[2]+1e-12f); for(int j=0;j<3;j++){X[j]*=n1;Y[j]*=n2;}
        unsigned id=seed*7919u+i*64u+l; float h1=hsh(id),h2=hsh(id+991111u),h3=hsh(id+77777u); float f1=1.6f+1.7f*h1,f2=3.1f+2.4f*h2; float an=q[6]*(.62f*sinf(6.2832f*(f1*t+h2))+.38f*sinf(6.2832f*(f2*t+h3))-.25f),tw=q[6]*.8f*sinf(6.2832f*(f2*.83f*t+h1)); float c1=cosf(an),s1=sinf(an),c2=cosf(tw),s2=sinf(tw);
        for(int k=0;k<np;k++){float e[3]={a[3*k]-B[0],a[3*k+1]-B[1],a[3*k+2]-B[2]},g[3],h[3];rodr(X,c1,s1,e,g);rodr(Y,c2,s2,g,h);for(int j=0;j<3;j++)b[3*k+j]=B[j]+h[j];}}
      if(st!=0)for(int k=0;k<nv;k++){float e[3];rodr(ax,ct,st,u+3*k,e);memcpy(u+3*k,e,12);} }
    for(int k=0;k<nv;k++){for(int j=0;j<3;j++){w[3*k+j]+=o0[j];u[3*k+j]+=o0[j]+q[j];}P1(u+3*k,S+3*k);proj(&C0,w+3*k,R+3*k);}
    float*pc=pcol+3*(size_t)i*parts;unsigned char*pv=pvis+(size_t)i*parts;
    if(MODE==1){for(int l=0;l<parts;l++){int a=l<nl?nt+l*np:0,b=l<nl?a+np:nt,c=0;float g[3]={0,0,0};for(int k=a;k<b;k++){float o[3];if(seen(S+3*k,tol)&&tex(R[3*k],R[3*k+1],o)){c++;for(int j=0;j<3;j++)g[j]+=o[j];}}if(kind==2&&np!=21){c=0;g[0]=g[1]=g[2]=0;int tot=0;for(int j=0;j<m;j++)if(pt[F[3*j]]==l){tot++;float s3[3],r3[2];for(int e=0;e<3;e++)s3[e]=(S[3*F[3*j]+e]+S[3*F[3*j+1]+e]+S[3*F[3*j+2]+e])/3;for(int e=0;e<2;e++)r3[e]=(R[3*F[3*j]+e]+R[3*F[3*j+1]+e]+R[3*F[3*j+2]+e])/3;float o[3];if(seen(s3,tol)&&tex(r3[0],r3[1],o)){c++;for(int e=0;e<3;e++)g[e]+=o[e];}}pv[l]=c*4>=tot&&tot>0;}
      else pv[l]=c*4>=(b-a);if(c)for(int j=0;j<3;j++)pc[3*l+j]=g[j]/c;}}
    else for(int j=0;j<m;j++){int a=F[3*j],b=F[3*j+1],e=F[3*j+2],l=pt[a];const float*K=pc+3*l;tri(S+3*a,S+3*b,S+3*e,R+3*a,R+3*b,R+3*e,K,K,K,pv[l],u[3*a+2],u[3*b+2],u[3*e+2],clip,0);}}
  free(pt);free(w);free(u);free(S);free(R);}
/* sky where nothing was drawn: by direction, from the empty plate */
static float DR;void set_drift(float a){DR=a;}
static void sky(const float*d,float*o){float k=DR*fminf(1.f,d[2]*4),X=d[0]+k*d[1],Y=d[1]-k*d[0];float v[3]={C0.p[0]+X*900,C0.p[1]+Y*900,C0.p[2]+d[2]*900},q[3];proj(&C0,v,q);if(q[0]<1)q[0]=1;if(q[1]<1)q[1]=1;if(q[0]>TW-2)q[0]=TW-2;if(q[1]>TH-2)q[1]=TH-2;if(!tex(q[0],q[1],o))o[0]=o[1]=o[2]=.02f;}
static inline void ray(const Cam*c,float x,float y,float*d){float a=(x-c->cx)/c->f,b=-(y-c->cy)/c->f;const float*R=c->R;for(int j=0;j<3;j++)d[j]=R[j]*a+R[3+j]*b-R[6+j];float n=1/sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);for(int j=0;j<3;j++)d[j]*=n;}
void fill_sky(void){for(int y=Y0;y<H;y++)for(int x=0;x<W;x++){size_t k=(size_t)(y-Y0)*W+x;if(Z[k]<1e8f)continue;float d[3];ray(&C1,x+.5f,y+.5f,d);if(MIR){d[2]=-d[2];if(d[2]<.004f)d[2]=.004f;}sky(d,RGB+3*k);}}
static float bil(const float*g,int gw,int gh,float u,float v){if(u<0)u=0;if(v<0)v=0;if(u>gw-1.001f)u=gw-1.001f;if(v>gh-1.001f)v=gh-1.001f;int x=u,y=v;float a=u-x,b=v-y;const float*p=g+(size_t)y*gw+x;return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[gw]*(1-a)+p[gw+1]*a)*b;}
/* water: plane z=0 where the land is below it. gx,gy slope grid; w1.. wind wave list (kx,ky,amp*k,phase) */
void water(const float*land,int lw,int lh,const float*lb,const float*gx,const float*gy,int gw,int gh,const float*gb,int nw,const float*wv,const float*wamp,const float*mrgb,const float*mz,const float*me,int mw,int mh,int my0,const float*moon,float lamp,const float*lc,const float*body){
  for(int y=Y0;y<H;y++)for(int x=0;x<W;x++){size_t k=(size_t)(y-Y0)*W+x; float d[3];ray(&C1,x+.5f,y+.5f,d);if(d[2]>-1e-3f)continue;float T=-C1.p[2]/d[2];float cz=-(C1.R[6]*d[0]+C1.R[7]*d[1]+C1.R[8]*d[2]);if(T*cz>=Z[k])continue;float px=C1.p[0]+d[0]*T,py=C1.p[1]+d[1]*T;if(py>lb[3]||py<lb[2])continue;
    float lu=(px-lb[0])/(lb[1]-lb[0])*(lw-1),lv=(py-lb[2])/(lb[3]-lb[2])*(lh-1);float g=bil(land,lw,lh,lu,lv);if(g>=0)continue;
    float sx=0,sy=0,foot=T*T/(C1.f*C1.p[2]); float gu=(px-gb[0])/(gb[1]-gb[0])*(gw-1),gv=(py-gb[2])/(gb[3]-gb[2])*(gh-1);if(gu>0&&gv>0&&gu<gw-1&&gv<gh-1){sx=bil(gx,gw,gh,gu,gv);sy=bil(gy,gw,gh,gu,gv);}
    float loc=bil(wamp,64,32,(px-gb[0])/(gb[1]-gb[0])*63,(py-gb[2])/(gb[3]-gb[2])*31);
    for(int i=0;i<nw;i++){const float*w=wv+4*i;float ky=w[1]*foot*.5f,at=expf(-ky*ky*1.6f)*expf(-.12f*w[0]*w[0]*foot*foot/(C1.p[2]*C1.p[2]));float c=w[2]*at*loc*cosf(w[0]*px+w[1]*py+w[3]);sx+=c*w[0];sy+=c*w[1];}
    float n[3]={-sx,-sy,1},l=1/sqrtf(1+sx*sx+sy*sy);for(int j=0;j<3;j++)n[j]*=l;float dn=d[0]*n[0]+d[1]*n[1]+d[2]*n[2];float r[3]={d[0]-2*dn*n[0],d[1]-2*dn*n[1],d[2]-2*dn*n[2]};if(r[2]<.01f)r[2]=.01f;
    float mscale=(float)mw/W; int bx=(x+.5f)*mscale,by=(y+.5f)*mscale-my0;if(bx>=mw)bx=mw-1;if(by<0)by=0;if(by>=mh)by=mh-1;float D=mz[(size_t)by*mw+bx]/cz-T;if(D>120||D<0)D=D<0?1:120;
    float q[3];for(int it=0;it<2;it++){float Q[3]={px+r[0]*D,py+r[1]*D,-(r[2]*D)};proj(&C1,Q,q);q[0]*=mscale;q[1]=q[1]*mscale-my0;if(q[2]<0){q[0]=bx;q[1]=by;}if(q[0]<0)q[0]=0;if(q[1]<0)q[1]=0;if(q[0]>mw-1.01f)q[0]=mw-1.01f;if(q[1]>mh-1.01f)q[1]=mh-1.01f;float nd=mz[(size_t)((int)q[1])*mw+(int)q[0]]/cz-T;if(nd<0)nd=D;if(nd>120)nd=120;D=nd;}
    int ux=q[0],uy=q[1];float a=q[0]-ux,b=q[1]-uy;const float*p=mrgb+3*((size_t)uy*mw+ux);const float*e=me+(size_t)uy*mw+ux;int dx=ux<mw-1,dy=(uy<mh-1)*mw;float co=-dn;if(co<0)co=0;float F=.02f+.98f*powf(1-co,5);
    float sp=r[0]*moon[0]+r[1]*moon[1]+r[2]*moon[2];float an2=2*(1-sp);float gl=D>60?lamp*expf(-an2/(2*.0011f)):0;
    
    for(int j=0;j<3;j++)RGB[3*k+j]=F*((p[j]*(1-a)+p[3*dx+j]*a)*(1-b)+(p[3*dy+j]*(1-a)+p[3*(dy+dx)+j]*a)*b+gl*lc[j])+body[j];
    E[k]=-((e[0]*(1-a)+e[dx]*a)*(1-b)+(e[dy]*(1-a)+e[dy+dx]*a)*b)*fminf(1,F*3.2f+.25f);Z[k]=T*cz;}}
void down2(const float*a,int w,int h,int c,float*o){int W2=w/2,H2=h/2;for(int y=0;y<H2;y++)for(int x=0;x<W2;x++)for(int j=0;j<c;j++){const float*p=a+c*((size_t)2*y*w+2*x)+j;float A=p[0],B=p[c],C=p[(size_t)w*c],D=p[(size_t)w*c+c];
  if(c==3){A=A>6?6:A;B=B>6?6:B;C=C>6?6:C;D=D>6?6:D;} o[c*((size_t)y*W2+x)+j]=.25f*(A+B+C+D);}}
void lut(float*a,int n,const float*L,int m){for(int i=0;i<n;i++){float*p=a+3*i,u[3];int x[3];for(int j=0;j<3;j++){float v=p[j]<1e-6f?1e-6f:p[j];v=(log2f(v/.18f)+12)/19*(m-1);if(v<0)v=0;if(v>m-1.001f)v=m-1.001f;x[j]=v;u[j]=v-x[j];}float o[3]={0,0,0};for(int c=0;c<8;c++){int r=x[0]+(c&1),g=x[1]+((c>>1)&1),b=x[2]+(c>>2);float w=((c&1)?u[0]:1-u[0])*((c&2)?u[1]:1-u[1])*((c&4)?u[2]:1-u[2]);const float*q=L+3*((size_t)r*m*m+g*m+b);for(int j=0;j<3;j++)o[j]+=w*q[j];}memcpy(p,o,12);}}
