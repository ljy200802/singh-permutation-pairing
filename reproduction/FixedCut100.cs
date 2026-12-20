// Standalone C# program. Compile: csc /checked+ /optimize+ FixedCut100.cs
// Run: FixedCut100.exe 100000 cut100.csv
// All probabilities are unconditional in S_n. The output encloses
// Delta_n in n*(center +/- radius)/9999999999995040.
using System;
using System.Collections.Generic;
using System.IO;
class FixedCut100 {
    const long S = 9999999999995040L;
    static void Main(string[] args) {
        int N=args.Length>0 ? int.Parse(args[0]) : 100000;
        if(N<2 || N>100000) throw new ArgumentException("Choose 2..100000");
        string path=args.Length>1 ? args[1] : "cut100.csv";
        var mu=new int[N+1]; var M=new int[N+1];
        mu[1]=1;
        for(int i=1;i<=N;i++) {
            for(int j=i+i;j<=N;j+=i) mu[j]-=mu[i];
            M[i]=M[i-1]+mu[i];
        }
        var lengths=new List<int>[2*N+1];
        for(int d=1;d<=2*N;d++) lengths[d]=new List<int>();
        for(int j=1;j<=N;j++) for(int d=j;d<=2*N;d+=j) lengths[d].Add(j);
        const int workers=5;
        var centers=new long[workers][];var radii=new long[workers][];
        System.Threading.Tasks.Parallel.For(0,workers,id=>Worker(N,id,workers,M,lengths,centers,radii));
        var center=centers[0];var radius=radii[0];
        for(int id=1;id<workers;id++) for(int i=1;i<=N;i++) {
            center[i]+=centers[id][i];radius[i]+=radii[id][i];
        }
        // S is divisible by 7!, so all recurrences for n <= 7 are exact.
        int yes=0,maybe=0,run=0,record=0;
        using(var f=new StreamWriter(path)){
            f.WriteLine("n,center,radius,scale,sign");
            for(int n=2;n<=N;n++) {
                string sign=radius[n]==0 && center[n]==0 ? "0" : center[n]>radius[n] ? "+" : center[n]<-radius[n] ? "-" : "?";
                if(sign=="+"){yes++;run++;}else{run=0;if(sign=="?")maybe++;}
                if(run>record){record=run;Console.WriteLine("Run {0} starts at {1}",run,n-run+1);}
                f.WriteLine("{0},{1},{2},{3},{4}",n,center[n],radius[n],S,sign);
            }
        }
        Console.WriteLine("Up to {0}: positive={1}, undecided={2}",N,yes,maybe);
    }
    static void Worker(int N, int id, int workers, int[] M, List<int>[] lengths, long[][] centers, long[][] radii) {
        var E=new long[N+1]; var O=new long[N+1];
        var center=centers[id]=new long[N+1]; var radius=radii[id]=new long[N+1];
        E[0]=S;
        for(int d=1+id;d<=2*N;d+=workers) {
            if(d>N && d%2==1) continue;
            int[] len=lengths[d].ToArray();
            int count=0;
            for(int n=1;n<=N;n++) {
                if(count<len.Length && len[count]==n) count++;
                long e=0,o=0;
                for(int k=0;k<count;k++){
                    int j=len[k], t=n-j;
                    if((j&1)==1) { e+=E[t]; o+=O[t]; }
                    else { e+=O[t]; o+=E[t]; }
                }
                E[n]=e/n; O[n]=o/n;
                if(d<=n){
                    int c=M[n/d];
                    center[n]+=c*E[n];
                    // The rounding loss in each scaled probability is at most H_n < 16 for n <= 100000.
                    if(n>7) radius[n]+=16L*Math.Abs(c);
                }
                if((d&1)==0 && d<=2*n) center[n]-=M[n/(d/2)]*O[n];
            }
        }
    }
}
