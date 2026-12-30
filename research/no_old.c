#include <string.h>
#include <stdlib.h>
/* no_old.py: stakes.c with a list of stocks that can't be bought (they can stay). all_in.c with stakes that are not equal: size = one number for each deciding day x column of the matrix. The money is split by it among the stocks held. pick: at each deciding day the columns from best to worst (-1 = no more), day_at[t] = row in pick or -1 */
void account_b(const float*R,const unsigned char*gone,const double*spy,int M,int start,int end,const int*day_at,const int*pick,const float*size,const unsigned char*ban,int W,int n,int keep,double cost,double*out){
  double*w=calloc(M,8),*z=calloc(M,8);int*h=malloc(4*M),nh=0;int*new_=malloc(4*(n+1));double idle=1;out[0]=1;
  for(int t=start;t<end;t++){
    idle*=1+spy[t+1];double sum=0;
    for(int k=0;k<nh;k++){int j=h[k];w[j]*=1+(double)R[(long)(t+1)*M+j];}
    int q=0;for(int k=0;k<nh;k++){int j=h[k];if(gone[(long)(t+1)*M+j]){idle+=w[j];w[j]=0;}else{sum+=w[j];h[q++]=j;}}nh=q;
    int d=day_at[t];
    if(d>=0){
      const int*o=pick+(long)d*W;int c=0;
      for(int k=0;k<keep&&k<W&&o[k]>=0&&c<n;k++)if(w[o[k]]>0)new_[c++]=o[k];
      for(int k=0;k<W&&o[k]>=0&&c<n;k++)if(w[o[k]]==0&&!ban[(long)d*M+o[k]])new_[c++]=o[k];
      double tot=sum+idle,tr=0,zs=0;
      if(c>=10){double ss=0;for(int k=0;k<c;k++)ss+=size[(long)d*M+new_[k]];for(int k=0;k<c;k++){z[new_[k]]=tot*c/n*size[(long)d*M+new_[k]]/ss;zs+=z[new_[k]];}}
      for(int k=0;k<nh;k++){double x=z[h[k]]-w[h[k]];tr+=x<0?-x:x;}
      if(c>=10)for(int k=0;k<c;k++)if(w[new_[k]]==0)tr+=z[new_[k]];
      double f=1-cost*tr/tot;
      for(int k=0;k<nh;k++)w[h[k]]=0;
      nh=0;if(c>=10)for(int k=0;k<c;k++){w[new_[k]]=z[new_[k]]*f;h[nh++]=new_[k];z[new_[k]]=0;}
      idle=(tot-zs)*f;sum=zs*f;
    }
    out[t+1-start]=sum+idle;
  }
  free(w);free(z);free(h);free(new_);
}
