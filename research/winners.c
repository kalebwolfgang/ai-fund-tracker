#include <string.h>
#include <stdlib.h>
/* winners.py: stakes.c / no_old.c with other ways to keep and to size.
   base: a stock stays while in the best `keep`. extra: 0 nothing more | 1 also while in the best `keep2` | 2 also while above[] | 3 also while above[] and `win` times SPY since bought.
   run: 0 = equal money every time, 1 = stakes run, new ones share what sales bring, none over `cap` of the total. luck > 0: as many extra ones are kept (or the stakes dealt out) at random. */
static unsigned long long s_;static double rnd(){s_^=s_<<13;s_^=s_>>7;s_^=s_<<17;return (s_>>11)*(1.0/9007199254740992.0);}
void account_h(const float*R,const unsigned char*gone,const double*spy,int M,int start,int end,const int*day_at,const int*pick,const unsigned char*ban,const unsigned char*above,int W,int n,int keep,int keep2,int extra,double win,int run,double cap,int luck,double cost,double*out,double*info){
  double*w=calloc(M,8),*rel=calloc(M,8),*z=calloc(M,8);int*rk=malloc(4*M);int h[64],nh=0,nw[64],ex[64];double idle=1;out[0]=1;s_=88172645463325252ULL+luck*7919ULL;for(int k=0;k<20;k++)rnd();
  for(int t=start;t<end;t++){
    idle*=1+spy[t+1];double sum=0;
    for(int k=0;k<nh;k++){int j=h[k];double g=1+(double)R[(long)(t+1)*M+j];w[j]*=g;rel[j]*=g/(1+spy[t+1]);}
    int q=0;for(int k=0;k<nh;k++){int j=h[k];if(gone[(long)(t+1)*M+j]){idle+=w[j];w[j]=0;}else{sum+=w[j];h[q++]=j;}}nh=q;
    int d=day_at[t];
    if(d>=0){
      const int*o=pick+(long)d*W;int c=0;for(int k=0;k<nh;k++)rk[h[k]]=1<<30;
      for(int k=0;k<W&&o[k]>=0;k++)rk[o[k]]=k;            /* only read for held stocks */
      for(int k=0;k<keep&&k<W&&o[k]>=0&&c<n;k++)if(w[o[k]]>0)nw[c++]=o[k];
      int ne=0,want=0;for(int k=0;k<nh;k++){int j=h[k];if(rk[j]<keep)continue;ex[ne++]=j;}
      int yes[64];for(int k=0;k<ne;k++){int j=ex[k];yes[k]=extra==1?rk[j]<keep2:extra==2?above[(long)d*M+j]:extra==3?(above[(long)d*M+j]&&rel[j]>=win):0;want+=yes[k];}
      if(luck&&extra){for(int k=ne-1;k>0;k--){int a=(int)(rnd()*(k+1));int b=ex[k];ex[k]=ex[a];ex[a]=b;}for(int k=0;k<ne;k++)yes[k]=k<want;}
      for(int k=0;k<ne&&c<n;k++)if(yes[k])nw[c++]=ex[k];
      int st=c;for(int k=0;k<W&&o[k]>=0&&c<n;k++)if(w[o[k]]==0&&!ban[(long)d*M+o[k]])nw[c++]=o[k];
      double tot=sum+idle,tr=0,zs=0;
      if(luck&&run&&!extra&&st>1){for(int k=st-1;k>0;k--){int a=(int)(rnd()*(k+1));double b=w[nw[k]];w[nw[k]]=w[nw[a]];w[nw[a]]=b;}}
      if(c>=10){
        if(!run)for(int k=0;k<c;k++){z[nw[k]]=tot/n;}
        else{double u=0;int nf=0;for(int k=0;k<st;k++){z[nw[k]]=w[nw[k]]>cap*tot?cap*tot:w[nw[k]];u+=z[nw[k]];}
          double cash=tot-u;if(c>st)for(int k=st;k<c;k++)z[nw[k]]=cash/(c-st);else{for(int k=0;k<st;k++)if(z[nw[k]]<cap*tot*.999)nf++;if(nf)for(int k=0;k<st;k++)if(z[nw[k]]<cap*tot*.999)z[nw[k]]+=cash/nf;}}
        for(int k=0;k<c;k++)zs+=z[nw[k]];}
      for(int k=0;k<nh;k++){double x=z[h[k]]-w[h[k]];tr+=x<0?-x:x;}
      if(c>=10)for(int k=st;k<c;k++)tr+=z[nw[k]];
      double f=1-cost*tr/tot,mx=0;for(int k=0;k<nh;k++)w[h[k]]=0;
      nh=0;if(c>=10)for(int k=0;k<c;k++){int j=nw[k];w[j]=z[j]*f;if(k>=st)rel[j]=1;h[nh++]=j;if(z[j]/tot>mx)mx=z[j]/tot;z[j]=0;}else for(int k=0;k<c;k++)z[nw[k]]=0;
      idle=(tot-zs)*f;sum=zs*f;info[0]+=1;info[1]+=want;info[2]+=mx;info[3]+=tr/tot;if(mx>info[4])info[4]=mx;
    }
    out[t+1-start]=sum+idle;
  }
  free(w);free(rel);free(z);free(rk);
}
