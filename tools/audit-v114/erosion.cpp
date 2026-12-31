#include <bits/stdc++.h>
using namespace std;const int dx[8]={-1,0,1,-1,1,-1,0,1},dy[8]={-1,-1,-1,0,0,1,1,1};const double dist[8]={1.414,1,1.414,1,1,1.414,1,1.414};
int main(int ac,char**av){if(ac!=13)return 1;string p=av[1];int nx=stoi(av[2]),ny=stoi(av[3]),N=nx*ny;double step=stod(av[4]),rain=stod(av[5]),wind=stod(av[6]),thermal=stod(av[7]),bound=stod(av[8]);int wx=stoi(av[9]),wy=stoi(av[10]),passes=stoi(av[11]);double power=stod(av[12]);vector<float> in(4*N);ifstream f(p+".input",ios::binary);f.read((char*)in.data(),in.size()*4);if(!f)return 2;vector<double> H(N),B(N),G(N),flow(N),load(N),delta(N);vector<int> order;vector<char> ok(N);double eroded=0,deposited=0,flowMass=0,windMoved=0,thermalMoved=0;
for(int i=0;i<N;i++)if(isfinite(in[i])){ok[i]=1;H[i]=B[i]=in[i];G[i]=in[3*N+i];order.push_back(i);}
for(int it=0;it<passes;it++){
 sort(order.begin(),order.end(),[&](int a,int b){return H[a]>H[b];});fill(flow.begin(),flow.end(),0);fill(load.begin(),load.end(),0);fill(delta.begin(),delta.end(),0);
 for(int q:order)flow[q]=rain*(.77+.23*clamp((double)in[N+q]/68,0.,1.));
 for(int q:order){int x=q%nx,y=q/nx,c=0,nei[8];double w[8],total=0,steep=0;
  for(int j=0;j<8;j++){int xx=x+dx[j],yy=y+dy[j];if(xx<0||xx>=nx||yy<0||yy>=ny)continue;int k=yy*nx+xx;if(!ok[k])continue;double sl=(H[q]-H[k])/(step*dist[j]);if(sl<=1e-5)continue;w[c]=pow(sl,1.55);nei[c]=k;total+=w[c++];steep=max(steep,sl);}
  double cap=pow(min(flow[q],700.),.48)*pow(min(steep,1.5),.82)*.118*rain*power,sat=clamp((flow[q]-1.)*.18,0.,1.);
  if(c==0){double d=min({load[q],.14*G[q],max(0.,B[q]+bound-H[q])});delta[q]+=d;deposited+=d;continue;}
  double a=cap-load[q];if(a>0){double e=min({a*.29,.195*G[q]*sat,max(0.,H[q]-(B[q]-bound))});delta[q]-=e;load[q]+=e;eroded+=e;}
  else {double d=min({-a*.39,.135*G[q],max(0.,B[q]+bound-H[q])});delta[q]+=d;load[q]-=d;deposited+=d;}
  for(int j=0;j<c;j++){double m=w[j]/total;int k=nei[j];flow[k]+=flow[q]*m;load[k]+=load[q]*m;flowMass+=load[q]*m;}
 }for(int q:order)H[q]+=delta[q];
}
for(int it=0;it<max(24,passes*2/3);it++){fill(delta.begin(),delta.end(),0);for(int y=1;y<ny-1;y++)for(int x=1;x<nx-1;x++){int q=y*nx+x;if(!ok[q]||G[q]<=0)continue;int k=(y+wy)*nx+x+wx,u=(y-wy)*nx+x-wx;if(ok[k]&&ok[u]&&G[k]>0){double e=max(0.,H[q]-(H[k]+H[u])*.5)+.24*max(0.,H[q]-H[u]),lee=max(0.,H[q]-H[k]);double t=min({.052*wind*min(1.,e*.45+lee*.15),max(0.,H[q]-(B[q]-bound)),max(0.,B[k]+bound-H[k])})*min(G[q],G[k]);delta[q]-=t;delta[k]+=t;windMoved+=t;}
 for(int z:{q+1,q+nx}){if(!ok[z]||G[z]<=0)continue;double d=H[q]-H[z],e=max(0.,abs(d)-step*.64),t=min(.16,thermal*e*.06)*min(G[q],G[z]);if(d<0)t=-t;delta[q]-=t;delta[z]+=t;thermalMoved+=abs(t);}}
 for(int q:order)H[q]+=delta[q];}
vector<float> out(N);for(int q:order)out[q]=(H[q]-B[q])*G[q];ofstream g(p+".output",ios::binary);g.write((char*)out.data(),N*4);
cout<<eroded*step*step<<" "<<deposited*step*step<<" "<<flowMass*step*step<<" "<<windMoved*step*step<<" "<<thermalMoved*step*step<<"\n";
}
