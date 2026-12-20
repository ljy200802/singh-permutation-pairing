// Compile using csc /checked+ /optimize+ LinearScan.cs . No external packages.
using System;
using System.IO;
using System.Collections.Generic;
class LinearScan {
    const int N=1000, B=100, D=N*B;
    const long scale=9999999999995040L;
    static void Main() {
        var all=new long[N+1][];
        for(int n=2;n<=N;n++) all[n]=new long[B*n+1];
        var divs=new List<int>[2*D+1];
        for(int d=1;d<=2*D;d++)divs[d]=new List<int>();
        for(int j=1;j<=N;j++) for(int d=j;d<=2*D;d+=j)divs[d].Add(j);
        var E=new long[N+1];var O=new long[N+1];E[0]=scale;
        for(int d=1;d<=2*D;d++) {
            if(d>D && d%2==1)continue;
            int[] lengths=divs[d].ToArray();
            int c=0;
            for(int n=1;n<=N;n++){
                if(c<lengths.Length && lengths[c]==n)c++;
                long e=0,o=0;
                for(int i=0;i<c;i++){
                    int j=lengths[i],t=n-j;
                    if(j%2==1){e+=E[t];o+=O[t];}
                    else{e+=O[t];o+=E[t];}
                }
                E[n]=e/n;O[n]=o/n;
                if(n<2)continue;
                if(d<=B*n)all[n][d]+=E[n];
                if(d%2==0 && d/2<=B*n)all[n][d/2]-=O[n];
            }
        }
        int[] mu=new int[D+1];mu[1]=1;
        for(int d=1;d<=D;d++)for(int j=d+d;j<=D;j+=d)mu[j]-=mu[d];
        var rad=new long[D+1];
        for(int d=1;d<=D;d++)if(mu[d]!=0)for(int j=d;j<=D;j+=d)rad[j]+=16;
        for(int j=1;j<=D;j++)rad[j]+=rad[j-1];
        using(var file=new StreamWriter("linear-scan.csv")){
            file.WriteLine("n,B,first_positive_s,lower_max,upper_max,scale,fixed_center,fixed_radius");
            for(int n=2;n<=N;n++){
                long[] x=all[n];
                for(int d=1;d<=B*n;d++)
                    for(int j=d+d;j<=B*n;j+=d)x[j]-=x[d];
                long sum=0,lo=long.MinValue,hi=long.MinValue,fx=0;
                int first=0;
                for(int s=1;s<=B*n;s++){
                    sum+=x[s];
                    if(s<(n+1)/2)continue;
                    long err=(n<=7 ? 0:rad[s]);
                    if(sum>err && first==0)first=s;
                    lo=Math.Max(lo,sum-err);hi=Math.Max(hi,sum+err);
                    if(s==n)fx=sum;
                    if(s==n||s==2*n||s==5*n||s==10*n||s==20*n||s==50*n||s==100*n)
                        file.WriteLine("{0},{1},{2},{3},{4},{5},{6},{7}",n,s/n,first,lo,hi,scale,fx,n<=7?0:rad[n]);
                }
            }
        }
    }
}
