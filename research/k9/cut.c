#include <string.h>
#include <stdlib.h>
/* cut.py: winners.c (base rule, stakes that run or equal) plus a look between the checks: look_at[t] = row or -1, cut[row x column] = sell it now. What it brings goes at once into the next best that isn't held and may be bought (again = 1), or waits in SPY until the next check (again = 0). info: checks, traded, cuts */
void account_c(const float*R,const unsigned char*gone,const double*spy,int M,int start,int end,const int*day_at,const int*look_at,const int*pick,const unsigned char*ban,const unsigned char*cut,int W,int n,int keep,int run,double cap,int again,double cost,double*out,double*info){
  double*w=calloc(M,8),*z=calloc(M,8);int h[64],nh=0,nw[64];double idle=1;out[0]=1;
  for(int t=start;t<end;t++){
    idle*=1+spy[t+1];double sum=0;
    for(int k=0;k<nh;k++){int j=h[k];w[j]*=1+(double)R[(long)(t+1)*M+j];}
    int q=0;for(int k=0;k<nh;k++){int j=h[k];if(gone[(long)(t+1)*M+j]){idle+=w[j];w[j]=0;}else{sum+=w[j];h[q++]=j;}}nh=q;
    int d=day_at[t],l=look_at[t];
    if(d<0&&l>=0&&nh){
      const int*o=pick+(long)l*W;double cash=0,tot=sum+idle;int m=0,gone_=0;
      for(int k=0;k<nh;k++){int j=h[k];if(cut[(long)l*M+j]){cash+=w[j];gone_++;}else h[m++]=j;}
      if(gone_){
        int c=0;if(again)for(int k=0;k<W&&o[k]>=0&&c<gone_;k++)if(w[o[k]]==0&&!ban[(long)l*M+o[k]]&&!cut[(long)l*M+o[k]])nw[c++]=o[k];
        /* the cut ones still have w>0 while the next best are looked for, so they aren't bought back */
        for(int k=0;k<nh;k++){}
        double keepsum=0;for(int k=0;k<m;k++)keepsum+=w[h[k]];
        double tr=cash*(c?2:1),f=cost*tr;                 /* paid out of what was sold */
        for(int j=0;j<M;j++)if(w[j]>0){int in=0;for(int k=0;k<m;k++)if(h[k]==j){in=1;break;}if(!in)w[j]=0;}
        double left=cash-f;if(c)for(int k=0;k<c;k++){w[nw[k]]=left/c;h[m++]=nw[k];keepsum+=left/c;}else idle+=left;
        nh=m;sum=keepsum;info[1]+=tr/tot;info[2]+=gone_;
      }
    }
    if(d>=0){
      const int*o=pick+(long)d*W;int c=0;
      for(int k=0;k<keep&&k<W&&o[k]>=0&&c<n;k++)if(w[o[k]]>0)nw[c++]=o[k];
      int st=c;for(int k=0;k<W&&o[k]>=0&&c<n;k++)if(w[o[k]]==0&&!ban[(long)d*M+o[k]])nw[c++]=o[k];
      double tot=sum+idle,tr=0,zs=0;
      if(c>=10){
        if(!run)for(int k=0;k<c;k++)z[nw[k]]=tot/n;
        else{double u=0;int nf=0;for(int k=0;k<st;k++){z[nw[k]]=w[nw[k]]>cap*tot?cap*tot:w[nw[k]];u+=z[nw[k]];}
          double cash=tot-u;if(c>st)for(int k=st;k<c;k++)z[nw[k]]=cash/(c-st);else{for(int k=0;k<st;k++)if(z[nw[k]]<cap*tot*.999)nf++;if(nf)for(int k=0;k<st;k++)if(z[nw[k]]<cap*tot*.999)z[nw[k]]+=cash/nf;}}
        for(int k=0;k<c;k++)zs+=z[nw[k]];}
      for(int k=0;k<nh;k++){double x=z[h[k]]-w[h[k]];tr+=x<0?-x:x;}
      if(c>=10)for(int k=st;k<c;k++)tr+=z[nw[k]];
      double f=1-cost*tr/tot;for(int k=0;k<nh;k++)w[h[k]]=0;
      nh=0;if(c>=10)for(int k=0;k<c;k++){int j=nw[k];w[j]=z[j]*f;h[nh++]=j;z[j]=0;}else for(int k=0;k<c;k++)z[nw[k]]=0;
      idle=(tot-zs)*f;sum=zs*f;info[0]+=1;info[1]+=tr/tot;
    }
    out[t+1-start]=sum+idle;
  }
  free(w);free(z);
}
