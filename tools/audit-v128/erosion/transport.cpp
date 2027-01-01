/* Offline climatic multi-flow-direction transport on actual world DEM.
   Units: metres; relative artist relief, not a prediction of erosion time. */
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
constexpr int NX=505,NZ=287,N=NX*NZ; constexpr double step=64,bound=36;
const int dx[8]={-1,0,1,-1,1,-1,0,1},dy[8]={-1,-1,-1,0,0,1,1,1};
const double dist[8]={1.41421356237,1,1.41421356237,1,1,1.41421356237,1,1.41421356237};
int main(){
 vector<float> a(5*N);ifstream in("basemap.f32",ios::binary);in.read((char*)a.data(),a.size()*4);if(!in)return 2;
 vector<double> B(a.begin(),a.begin()+N),H=B,G(a.begin()+N,a.begin()+2*N),flow(N),load(N),d(N),water(N),wind(N),thermal(N);
 vector<int> order(N);iota(order.begin(),order.end(),0);
 double extracted=0,deposited=0,exported=0,aeolian=0,talus=0;
 auto climate=[&](int q,int k){return (double)a[k*N+q];};
 auto nb=[&](int q,int j){int x=q%NX+dx[j],y=q/NX+dy[j];return (x<0||x>=NX||y<0||y>=NZ)?-1:y*NX+x;};
 for(int it=0;it<72;it++){
  sort(order.begin(),order.end(),[&](int p,int q){return H[p]>H[q];});
  fill(load.begin(),load.end(),0);fill(d.begin(),d.end(),0);
  for(int q=0;q<N;q++)flow[q]=.60+.66*climate(q,4)+.50*climate(q,3)-.28*climate(q,2);
  for(int q:order){
   int ns[8],c=0;double w[8],total=0,slope=0;
   for(int j=0;j<8;j++){int k=nb(q,j);if(k<0)continue;double s=(H[q]-H[k])/(step*dist[j]);if(s<=1e-8)continue;ns[c]=k;w[c]=pow(s,2.15);total+=w[c++];slope=max(slope,s);}
   double cap=2.05*pow(min(flow[q],4500.),.49)*pow(min(slope,1.9),.93);
   double excess=cap-load[q];
   if(c==0)excess=-load[q];
   double e=0;
   // Flow concentration cuts channels, but protects divides and roads.
   if(excess>0&&c){double active=clamp((flow[q]-1.8)/13.,0.,1.);e=min({excess*.23,(.48+.22*climate(q,3))*active*G[q],max(0.,H[q]-(B[q]-bound))});d[q]-=e;load[q]+=e;extracted+=e;}
   else {e=min({-excess*.32,.31*G[q],max(0.,B[q]+bound-H[q])});d[q]+=e;load[q]-=e;deposited+=e;}
   if(c)for(int j=0;j<c;j++){double t=w[j]/total;flow[ns[j]]+=flow[q]*t;load[ns[j]]+=load[q]*t;}
   else exported+=load[q];
  }
  for(int q=0;q<N;q++){H[q]+=d[q];water[q]+=d[q];}
 }
 for(int it=0;it<44;it++){
  fill(d.begin(),d.end(),0);
  for(int y=1;y<NZ-1;y++)for(int x=1;x<NX-1;x++){
   int q=x+y*NX,k=q+1+NX,u=q-1-NX; if(G[q]<=0||G[k]<=0)continue;
   double windStrength=.1+.8*climate(q,2)+.46*climate(q,3);
   double exposed=max(0.,H[q]-(H[k]+H[u])*.5)+.20*max(0.,H[q]-H[u]);
   double t=min({.22*windStrength*min(1.,exposed*.10),max(0.,H[q]-B[q]+bound),max(0.,B[k]+bound-H[k])})*min(G[q],G[k]);
   d[q]-=t;d[k]+=t;aeolian+=t;
  }
  for(int q=0;q<N;q++){H[q]+=d[q];wind[q]+=d[q];}
 }
 for(int it=0;it<32;it++){
  fill(d.begin(),d.end(),0);
  for(int y=0;y<NZ-1;y++)for(int x=0;x<NX-1;x++){
   int q=x+y*NX;for(int k:{q+1,q+NX}){if(G[q]<=0||G[k]<=0)continue;
    double diff=H[q]-H[k],lim=step*(.46+.10*climate(q,3)-.08*climate(q,2));
    double t=min(.60,max(0.,abs(diff)-lim)*(.045+.05*climate(q,3)))*min(G[q],G[k]);
    if(diff<0)t=-t;d[q]-=t;d[k]+=t;talus+=abs(t);
   }
  }for(int q=0;q<N;q++){H[q]+=d[q];thermal[q]+=d[q];}
 }
 vector<float> out(4*N);
 for(int q=0;q<N;q++){out[q]=float(clamp((H[q]-B[q])*G[q],-bound,bound));out[N+q]=float(water[q]);out[2*N+q]=float(wind[q]);out[3*N+q]=float(thermal[q]);}
 ofstream f("transport.f32",ios::binary);f.write((char*)out.data(),out.size()*4);
 cout<<"hydraulic M3 extracted "<<extracted*step*step<<" deposited "<<deposited*step*step<<" exported "<<exported*step*step<<" wind moved "<<aeolian*step*step<<" talus moved "<<talus*step*step<<"\n";
}
