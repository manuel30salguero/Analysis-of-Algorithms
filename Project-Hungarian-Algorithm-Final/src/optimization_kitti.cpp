#include "tracking.hpp"
#include <algorithm>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
using Clock=std::chrono::steady_clock;
volatile lap::Cost sink=0;
int main(int argc,char**argv){try{
 if(argc!=3)throw std::runtime_error("Usage: lap_optimization_kitti LABEL_DIR output.csv");
 std::ofstream o(argv[2]);if(!o)throw std::runtime_error("Cannot write CSV");
 o<<"sequence,frame,metric,method,previous,current,eligible,predicted,correct,objective,scans,expansions,workspace_bytes,fingerprint,time_us,same_real_links\n"<<std::setprecision(12);
 std::vector<std::filesystem::path> files;for(auto&e:std::filesystem::directory_iterator(argv[1]))if(e.path().extension()==".txt")files.push_back(e.path());std::sort(files.begin(),files.end());if(files.size()!=21)throw std::runtime_error("Expected 21 label files");
 for(auto&file:files){auto fs=tracking::read_kitti(file.string());for(size_t k=1;k<fs.size();++k){auto&prev=fs[k-1].detections;auto&curr=fs[k].detections;std::vector<tracking::Box>x,y;for(auto&d:prev)x.push_back(d.box);for(auto&d:curr)y.push_back(d.box);
 for(std::string metric:{"distance","iou"}){auto a=tracking::augmented_cost(x,y,metric);auto h=lap::hungarian(a,true),f=lap::hungarian_free_first(a,true);if(h.cost!=f.cost||!lap::valid_certificate(a,h)||!lap::valid_certificate(a,f))throw std::runtime_error("Certificate mismatch");
 auto real=[&](const lap::Result&r){std::vector<int>v(x.size(),-1);for(size_t i=0;i<x.size();++i)if(r.column_of_row[i]>=0&&size_t(r.column_of_row[i])<y.size())v[i]=r.column_of_row[i];return v;};auto hv=real(h),fv=real(f);int eligible=0;for(auto&p:prev)for(auto&q:curr)eligible+=p.truth_id==q.truth_id;
 for(int order=0;order<2;++order){bool opt=(order+k)%2;auto&r=opt?f:h;auto&v=opt?fv:hv;int predicted=0,correct=0;lap::Cost reconstructed=600000LL*(x.size()+y.size());for(size_t i=0;i<v.size();++i)if(v[i]>=0){++predicted;correct+=prev[i].truth_id==curr[v[i]].truth_id;reconstructed+=a(i,v[i])-1200000LL;}if(reconstructed!=r.cost)throw std::runtime_error("Projection mismatch");
 const std::string method=opt?"free_first":"hungarian";auto solve=[&](){return tracking::associate(x,y,metric,method).objective;};if(solve()!=r.cost)throw std::runtime_error("API mismatch");double times[3];for(int rep=0;rep<3;++rep){auto t=Clock::now();for(int b=0;b<32;++b)sink=solve();times[rep]=std::chrono::duration<double,std::micro>(Clock::now()-t).count()/32;}std::sort(times,times+3);
 o<<file.stem().string()<<','<<k<<','<<metric<<','<<(opt?"free_first":"original")<<','<<x.size()<<','<<y.size()<<','<<eligible<<','<<predicted<<','<<correct<<','<<r.cost<<','<<r.operations.scans<<','<<r.operations.expansions<<','<<r.workspace_bytes<<','<<lap::fingerprint(a)<<','<<times[1]<<','<<(hv==fv)<<'\n';
 }}}std::cerr<<file.stem().string()<<" complete\n";}
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}}
