// Open-world terrain transport: actual 64m final height lattice; offline only.
#include <bits/stdc++.h>
using namespace std;
const int W=505,H=287,N=W*H;const double STEP=64.,LIM=7.5;
int dx[8]={-1,0,1,-1,1,-1,0,1},dz[8]={-1,-1,-1,0,0,1,1,1};double dist[8]={1.414213562,1,1.414213562,1,1,1.414213562,1,1.414213562};
int main(int argc,char**argv){if(argc!=2)return 1;string p=argv[1];vector<float> input(N*5);ifstream f(p+".f32",ios::binary);f.read((char*)input.data(),input.size()*4);if(!f)return 2;vector<double>B(N),G(N),A(N),C(N),F(N),h(N),de(N),flow(N),sed(N),hydro(N),wind(N),thermal(N);vector<int> order(N);iota(order.begin(),order.end(),0);
for(int i=0;i<N;i++){h[i]=B[i]=input[i];G[i]=input[N+i];A[i]=input[2*N+i];C[i]=input[3*N+i];F[i]=input[4*N+i];}
double removed=0,deposited=0,windMoved=0,thermalMoved=0,exported=0;
auto savePhase=[&](vector<double>&v,const vector<double>&prev){for(int k=0;k<N;k++)v[k]=h[k]-B[k]-(prev.empty()?0:prev[k]);};
auto apply=[&](){for(int q:order)h[q]=clamp(h[q]+de[q],B[q]-LIM*G[q],B[q]+LIM*G[q]);};
for(int iter=0;iter<36;iter++){
 sort(order.begin(),order.end(),[&](int a,int b){return h[a]>h[b];});
 fill(de.begin(),de.end(),0);fill(sed.begin(),sed.end(),0);
 for(int q:order)flow[q]=.27+.84*F[q]+.52*C[q]+.13*A[q];
 for(int q:order){int x=q%W,z=q/W,count=0,idx[8];double w[8],tot=0,steep=0;
  for(int j=0;j<8;j++){int a=x+dx[j],b=z+dz[j];if(a<0||a>=W||b<0||b>=H)continue;int k=b*W+a;double sl=(h[q]-h[k])/(STEP*dist[j]);if(sl<=1.e-6)continue;w[count]=pow(sl,1.48);idx[count++]=k;tot+=w[count-1];steep=max(steep,sl);}
  double cap=pow(min(flow[q],1200.),.48)*pow(min(steep,1.8),.8)*.23*(.40+.85*F[q]+.54*C[q]),d=cap-sed[q],guard=G[q];
  if(count==0){double m=min({sed[q],.31*guard,max(0.,B[q]+LIM*guard-h[q])});de[q]+=m;deposited+=m;exported+=sed[q]-m;continue;}
  if(d>0){double m=min({d*.27,.37*guard*clamp((flow[q]-.6)*.22,0.,1.),max(0.,h[q]-B[q]+LIM*guard)});de[q]-=m;sed[q]+=m;removed+=m;}
  else {double m=min({-d*.42,.31*guard,max(0.,B[q]+LIM*guard-h[q])});de[q]+=m;sed[q]-=m;deposited+=m;}
  for(int i=0;i<count;i++){double frac=w[i]/tot;flow[idx[i]]+=flow[q]*frac;sed[idx[i]]+=sed[q]*frac;}
 }
 apply();
}
savePhase(hydro,{});
// Prevailing west-northwest wind advects erodible exposed material eastward.
// Wind speed/cover are climate-weighted. Convex crests deflate, lee slopes receive.
for(int iter=0;iter<40;iter++){
 fill(de.begin(),de.end(),0);
 for(int z=1;z<H-1;z++)for(int x=1;x<W-1;x++){
  int q=z*W+x,k=q+1+(iter%3==0?W:0),u=q-1-(iter%3==0?W:0);double guard=min(G[q],G[k]);
  if(guard<=0)continue;double arid=A[q],cold=C[q],exposure=.12+.80*arid+.45*cold,curv=max(0.,h[q]-(h[k]+h[u])*.5),windward=max(0.,h[q]-h[u]),lee=max(0.,h[q]-h[k]);
  double demand=(.006*curv+.002*windward+.0018*lee)*exposure;double m=min({.26*exposure,demand,max(0.,h[q]-B[q]+LIM*G[q]),max(0.,B[k]+LIM*G[k]-h[k])})*guard;
  de[q]-=m;de[k]+=m;windMoved+=m;
 }
 apply();
}
savePhase(wind,hydro);vector<double> prior(N);for(int i=0;i<N;i++)prior[i]=hydro[i]+wind[i];
// Thermal / frost weathering: relax only over-steep slope pairs, conservative talus.
for(int iter=0;iter<32;iter++){
 fill(de.begin(),de.end(),0);
 for(int z=1;z<H-1;z++)for(int x=1;x<W-1;x++){
  int q=z*W+x;for(int k:{q+1,q+W}){
   double guard=min(G[q],G[k]);if(guard<=0)continue;
   double talus=STEP*(.34+.15*C[q]-.09*A[q]),d=h[q]-h[k],excess=max(0.,abs(d)-talus);
   int from=d>=0?q:k,to=d>=0?k:q;
   double m=min({excess*.022,.40,max(0.,h[from]-B[from]+LIM*G[from]),max(0.,B[to]+LIM*G[to]-h[to])})*guard;
   de[from]-=m;de[to]+=m;thermalMoved+=m;
  }
 }
 apply();
}
savePhase(thermal,prior);vector<int8_t> out(N);double sq=0,mx=0;int changed=0;double hydroSq=0,windSq=0,thermalSq=0;for(int i=0;i<N;i++){
 double delta=h[i]-B[i];int q=clamp((int)round(delta*16),-120,120);out[i]=q;changed+=q!=0;mx=max(mx,abs(q/16.));sq+=pow(q/16.,2);hydroSq+=hydro[i]*hydro[i];windSq+=wind[i]*wind[i];thermalSq+=thermal[i]*thermal[i];if(G[i]==0&&q)return 3;
}
ofstream outFile(p+".q8",ios::binary);outFile.write((char*)out.data(),N);
ofstream report(p+".report.json");report<<setprecision(12)<<"{\n\"grid\":["<<W<<","<<H<<"],\"spacing_m\":64,\"hydraulic_passes\":36,\"wind_passes\":40,\"thermal_passes\":32,\"changed_grid_cells\":"<<changed<<",\"max_abs_delta_m\":"<<mx<<",\"rms_delta_m\":"<<sqrt(sq/N)<<",\"hydraulic_rms_m\":"<<sqrt(hydroSq/N)<<",\"wind_rms_m\":"<<sqrt(windSq/N)<<",\"thermal_rms_m\":"<<sqrt(thermalSq/N)<<",\"water_eroded_m3\":"<<removed*STEP*STEP<<",\"water_deposited_m3\":"<<deposited*STEP*STEP<<",\"water_exported_m3\":"<<exported*STEP*STEP<<",\"wind_transport_m3\":"<<windMoved*STEP*STEP<<",\"thermal_transport_m3\":"<<thermalMoved*STEP*STEP<<"\n}\n";
cout<<"Offline processed "<<changed<<" changed terrain nodes, max "<<mx<<"m, RMS "<<sqrt(sq/N)<<"m\n";
}
