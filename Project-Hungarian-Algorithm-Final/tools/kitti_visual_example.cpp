// Export geometry and actual solver links for the documented counterexample.
#include "tracking.hpp"
#include <iostream>
#include <iomanip>
#include <vector>
int main(int argc,char**argv){
 if(argc!=2) return 1;
 auto f=tracking::read_kitti(argv[1]);
 auto &a=f.at(374), &b=f.at(375);
 std::vector<tracking::Box> x,y;
 std::cout<<std::setprecision(12)<<"kind,frame,idx,id,cx,cy,w,h,target,correct\n";
 for(auto *p:{&a,&b}) for(size_t i=0;i<p->detections.size();++i){auto d=p->detections[i]; auto z=d.box; (p==&a?x:y).push_back(z); std::cout<<"box,"<<p->index<<','<<i<<','<<d.truth_id<<','<<z.cx<<','<<z.cy<<','<<z.width<<','<<z.height<<",,\n";}
 for(auto method:{"hungarian","greedy"}){auto r=tracking::associate(x,y,"distance",method);std::cerr<<method<<' '<<r.objective<<'\n';for(size_t i=0;i<x.size();++i){int j=r.detection_of_track[i];std::cout<<method<<",374,"<<i<<",,,,,,"<<j<<','<<(j>=0&&a.detections[i].truth_id==b.detections[j].truth_id)<<'\n';}}
}
