#include "assignment.hpp"
#include <algorithm>
#include <chrono>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
using Clock=std::chrono::steady_clock;
volatile lap::Cost sink=0;
lap::Result solve(const lap::Matrix& a,bool optimized,bool count=false){return optimized?lap::hungarian_free_first(a,count):lap::hungarian(a,count);}
double run(const lap::Matrix& a,bool optimized,int inner){auto t=Clock::now();for(int i=0;i<inner;++i)sink=solve(a,optimized).cost;return std::chrono::duration<double,std::micro>(Clock::now()-t).count()/inner;}
int main(int argc,char** argv){try{
 if(argc!=2)throw std::runtime_error("Usage: lap_optimization_final output.csv");
 std::ofstream out(argv[1]);if(!out)throw std::runtime_error("Cannot write CSV");
 out<<"family,n,seed,algorithm,rep,inner,time_us,cost,scans,expansions,fingerprint\n";
 for(std::string family:{"uniform","planted","near_ties","equal","adversarial","column_ramp"})for(int n:{16,32,64,128,256,512,1024}){
  int seeds=(family=="equal"||family=="adversarial"||family=="column_ramp")?1:5;
  for(int s=0;s<seeds;++s){auto seed=20261021+1009*s;lap::Matrix a; if(family=="column_ramp"){a=lap::Matrix(n,n);for(int i=0;i<n;++i)for(int j=0;j<n;++j)a(i,j)=j;}else a=lap::generate(n,n,family,seed);auto h=solve(a,false,true),f=solve(a,true,true);
   if(!lap::valid_certificate(a,h)||!lap::valid_certificate(a,f)||h.cost!=f.cost)throw std::runtime_error("Certificate or objective mismatch");
   for(int order=0;order<2;++order){bool opt=(order+s)%2;const auto& r=opt?f:h;int inner=std::clamp(static_cast<int>(2000.0/std::max(run(a,opt,1),0.001)),1,256);
    for(int rep=0;rep<3;++rep)out<<family<<','<<n<<','<<seed<<','<<(opt?"free_first":"original")<<','<<rep<<','<<inner<<','<<std::setprecision(12)<<run(a,opt,inner)<<','<<r.cost<<','<<r.operations.scans<<','<<r.operations.expansions<<','<<lap::fingerprint(a)<<'\n';
   }
  }std::cerr<<family<<' '<<n<<" complete\n";
 }
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
