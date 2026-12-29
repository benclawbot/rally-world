// Deterministic material-mask hydraulic erosion, offline only.
// Run on scratch copy of approved 64 m heightfield. No displacement shipped.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
constexpr int W=505,H=287,N=W*H,DROPS=1000000,STEPS=36;
constexpr float LIMIT=0.075f; // 64m/cell, 4.8m maximum scratch deviation.
uint32_t rng=0xa53d6b42u;
double rnd(){rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;return (rng+0.5)/4294967296.;}
float clamp01(float v){return clamp(v,0.f,1.f);}
float sm(float a,float b,float x){float u=clamp01((x-a)/(b-a));return u*u*(3-2*u);}
struct Sample{int idx[4];float w[4];float x,z,ht;};
Sample sample(const vector<float>& h,float x,float z){
 int i=(int)x,j=(int)z,k=j*W+i;float a=x-i,b=z-j;
 Sample p{{k,k+1,k+W,k+W+1},{(1-a)*(1-b),a*(1-b),(1-a)*b,a*b},
  (h[k+1]-h[k])*(1-b)+(h[k+W+1]-h[k+W])*b,
  (h[k+W]-h[k])*(1-a)+(h[k+W+1]-h[k+1])*a,0};
 for(int n=0;n<4;n++)p.ht+=h[p.idx[n]]*p.w[n];return p;
}
float apply(vector<float>& h,const vector<float>& src,vector<float>& meter,const Sample& p,float amount,bool add){
 float used=0;
 for(int n=0;n<4;n++){const int i=p.idx[n];const float v=min(amount*p.w[n],max(0.f,add?src[i]+LIMIT-h[i]:h[i]-src[i]+LIMIT));
   h[i]+=add?v:-v;meter[i]+=v;used+=v;}
 return used;
}
vector<float> level(vector<float> arr,float q){
 for(auto &v:arr)v=log1pf(v);
 vector<float> sorted=arr;size_t n=(size_t)(q*(N-1));nth_element(sorted.begin(),sorted.begin()+n,sorted.end());float maxv=max(.0001f,sorted[n]);
 for(auto &v:arr)v=clamp01(v/maxv);return arr;
}
int main(int argc,char**argv){
 if(argc!=5){cerr<<"erosion DEM.f32 old.facies out.facies stats.json\n";return 2;}
 vector<float> orig(N);ifstream in(argv[1],ios::binary);in.read(reinterpret_cast<char*>(orig.data()),N*4);if(!in||in.peek()!=EOF)return 3;
 for(auto&v:orig){if(!isfinite(v))return 4;v/=64.f;}
 vector<uint8_t> base(N*2);ifstream f(argv[2],ios::binary);f.read(reinterpret_cast<char*>(base.data()),N*2);if(!f||f.peek()!=EOF)return 5;
 vector<float> h=orig,flow(N,0),eroded(N,0),deposited(N,0);
 double removed=0,placed=0,exported=0;uint64_t steps=0,edge=0,uphill=0;
 for(int d=0;d<DROPS;d++){
   float x=1+(W-3)*rnd(),z=1+(H-3)*rnd(),vx=0,vz=0,speed=1.f,water=1.f,sed=0;
   Sample p=sample(h,x,z);bool escaped=false;
   for(int t=0;t<STEPS&&water>.08f;t++){
      p=sample(h,x,z);
      vx=.28f*vx-.72f*p.x;vz=.28f*vz-.72f*p.z;
      float len=hypotf(vx,vz);if(len<1e-6f)break;
      vx/=len;vz/=len;float xx=x+vx,zz=z+vz;
      if(xx<1||zz<1||xx>W-2||zz>H-2){escaped=true;edge++;break;}
      float diff=sample(h,xx,zz).ht-p.ht;
      for(int n=0;n<4;n++)flow[p.idx[n]]+=water*p.w[n];
      if(diff>0.01f&&sed<1e-5f){uphill++;break;}
      float capacity=max(.0015f,max(0.f,-diff)*speed*water*2.9f);
      if(diff>0||sed>=capacity){
        float want=diff>0?min(sed,diff):min(sed,(sed-capacity)*.25f);
        float applied=apply(h,orig,deposited,p,want,true);sed-=applied;placed+=applied;
      }else{
        float want=min(max(0.f,-diff),min((capacity-sed)*.30f,.018f));
        float applied=apply(h,orig,eroded,p,want,false);sed+=applied;removed+=applied;
      }
      speed=sqrtf(clamp(speed*speed-1.8f*diff,.03f,4.f));water*=.945f;x=xx;z=zz;steps++;
   }
   // Sediment exits only through open boundary or saturated scratch cell.
   if(!escaped&&sed>0){
      float applied=apply(h,orig,deposited,sample(h,x,z),sed,true);sed-=applied;placed+=applied;
   }
   exported+=sed;
 }
 auto F=level(flow,.98f),E=level(eroded,.98f),D=level(deposited,.98f);
 vector<uint8_t> out(N*2);
 uint64_t changed=0;double accum[4]={},delta=0;float maxDelta=0;int minv[4]={15,15,15,15},maxv[4]={0,0,0,0};
 for(int k=0;k<N;k++){
   int i=k%W,j=k/W;auto at=[&](int a,int b){return clamp(b,0,H-1)*W+clamp(a,0,W-1);};
   auto blur=[&](auto& arr){return .68f*arr[k]+.08f*(arr[at(i-1,j)]+arr[at(i+1,j)]+arr[at(i,j-1)]+arr[at(i,j+1)]);};
   float f=blur(F),e=blur(E),d=blur(D);
   float slope=.5f*hypotf(orig[at(i+1,j)]-orig[at(i-1,j)],orig[at(i,j+1)]-orig[at(i,j-1)]);
   float expMask=sm(.025f,.35f,slope);
   float old[4]={float(base[k*2]>>4)/15.f,float(base[k*2]&15)/15.f,float(base[k*2+1]>>4)/15.f,float(base[k*2+1]&15)/15.f};
   float v[4]={old[0]*.87f+.13f*f*(1-.38f*expMask),
      .54f*old[1]+.46f*f,.58f*old[2]+.42f*clamp01(.46f*expMask+.54f*e),
      .57f*old[3]+.43f*d*(1-.42f*expMask)};
   int q[4];for(int c=0;c<4;c++){q[c]=lround(clamp01(v[c])*15);accum[c]+=q[c]/15.;minv[c]=min(minv[c],q[c]);maxv[c]=max(maxv[c],q[c]);}
   out[k*2]=(q[0]<<4)|q[1];out[k*2+1]=(q[2]<<4)|q[3];
   changed+=out[k*2]!=base[k*2]||out[k*2+1]!=base[k*2+1];
   maxDelta=max(maxDelta,abs(h[k]-orig[k])*64.f);delta+=(h[k]-orig[k])*64.0;
 }
 if(changed<N/4||removed<=0||placed<=0||maxDelta>4.81f||abs(removed-placed-exported)>.01*removed)return 6;
 ofstream o(argv[3],ios::binary);o.write(reinterpret_cast<const char*>(out.data()),out.size());
 ofstream j(argv[4]);j.precision(12);j<<"{\n \"droplets\":"<<DROPS<<",\"seed\":2772265794,\"steps\":"<<steps<<",\"maxPath\":"<<STEPS<<",\"edgeExits\":"<<edge<<",\"uphillStops\":"<<uphill<<",\"grid\":["<<W<<","<<H<<"],\"changedCells\":"<<changed<<",\"removedCellHeightUnits\":"<<removed<<",\"depositedCellHeightUnits\":"<<placed<<",\"exportedCellHeightUnits\":"<<exported<<",\"massAccountingResidual\":"<<(removed-placed-exported)<<",\"scratchMaxHeightDeltaMetres\":"<<maxDelta<<",\"scratchTotalHeightDeltaMetres\":"<<delta<<",\"means\":["<<accum[0]/N<<","<<accum[1]/N<<","<<accum[2]/N<<","<<accum[3]/N<<"]\n}\n";
 cout<<"Offline droplets "<<DROPS<<", "<<steps<<" integration steps, changed "<<changed<<" material cells. Geometry not exported.\n";
}
