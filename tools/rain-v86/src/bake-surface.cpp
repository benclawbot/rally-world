// V86 offline exterior hydrology bake. Read a decompressed original FIRCAR01 mesh;
// intersect radial rays with the actual paint/window triangles, retaining the outermost.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <array>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
using V=std::array<float,3>;
V sub(V a,V b){for(int i=0;i<3;i++)a[i]-=b[i];return a;}
V cross(V a,V b){return {a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]};}
float dot(V a,V b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
template<class T>T r(const unsigned char*p){T x;memcpy(&x,p,sizeof(T));return x;}
struct Tri{V a,b,c,cen;bool glass;};struct Node{V lo,hi;int left,right,i,j;};
std::vector<Tri> ts;std::vector<Node> nodes;
int build(int i,int j){
 V lo={1e20f,1e20f,1e20f},hi={-1e20f,-1e20f,-1e20f};
 for(int k=i;k<j;k++)for(auto v:{ts[k].a,ts[k].b,ts[k].c})for(int h=0;h<3;h++){lo[h]=std::min(lo[h],v[h]);hi[h]=std::max(hi[h],v[h]);}
 int n=nodes.size();nodes.push_back({lo,hi,-1,-1,i,j});
 if(j-i>16){V span=sub(hi,lo);int h=std::max_element(span.begin(),span.end())-span.begin(),m=(i+j)/2;
 std::nth_element(ts.begin()+i,ts.begin()+m,ts.begin()+j,[h](const Tri&a,const Tri&b){return a.cen[h]<b.cen[h];});
 int l=build(i,m),rr=build(m,j);nodes[n].left=l;nodes[n].right=rr;}return n;
}
void ray(int n,V o,V d,float &deep,bool& glass){
 auto &q=nodes[n];float near=0,far=10;
 for(int i=0;i<3;i++){if(fabs(d[i])<1e-9){if(o[i]<q.lo[i]||o[i]>q.hi[i])return;continue;}
 float a=(q.lo[i]-o[i])/d[i],b=(q.hi[i]-o[i])/d[i];near=std::max(near,std::min(a,b));far=std::min(far,std::max(a,b));if(far<near||far<deep)return;}
 if(q.left>=0){ray(q.left,o,d,deep,glass);ray(q.right,o,d,deep,glass);return;}
 for(int k=q.i;k<q.j;k++){const auto&t=ts[k];V e=sub(t.b,t.a),f=sub(t.c,t.a),p=cross(d,f);float det=dot(e,p);if(fabs(det)<1e-10)continue;
 V v=sub(o,t.a);float inv=1/det,u=inv*dot(v,p);if(u<0||u>1)continue;V b=cross(v,e);float w=inv*dot(d,b);
 if(w<0||w+u>1)continue;float dist=inv*dot(f,b);if(dist>deep){deep=dist;glass=t.glass;}}
}
int main(){std::vector<unsigned char> bytes;unsigned char block[65536];size_t got;while((got=fread(block,1,sizeof(block),stdin)))bytes.insert(bytes.end(),block,block+got);
 auto p=bytes.data();if(bytes.size()<24||memcmp(p,"FIRCAR01",8))return 1;
 int N=r<uint32_t>(p+8),ni=r<uint32_t>(p+12),s=r<uint32_t>(p+20);auto ib=p+24+N*s;if(bytes.size()!=size_t(24+N*s+ni*4))return 2;
 for(int i=0;i<ni;i+=3){Tri t;V*v[3]={&t.a,&t.b,&t.c};int mat=-1;for(int k=0;k<3;k++){auto idx=r<uint32_t>(ib+(i+k)*4);auto a=p+24+idx*s;int g=a[23];if(g!=0&&g!=2&&g!=12&&g!=13&&g!=17){mat=-1;break;}mat=g;memcpy(v[k]->data(),a,12);}
 if(mat<0)continue;t.glass=mat==2;for(int j=0;j<3;j++)t.cen[j]=(t.a[j]+t.b[j]+t.c[j])/3;ts.push_back(t);}
 if(ts.empty())return 3;build(0,ts.size());V cen,ext;for(int j=0;j<3;j++){cen[j]=(nodes[0].lo[j]+nodes[0].hi[j])/2;ext[j]=(nodes[0].hi[j]-nodes[0].lo[j])/2;}fwrite(cen.data(),4,3,stdout);fwrite(ext.data(),4,3,stdout);
 for(int face=0;face<5;face++)for(int j=0;j<23;j++)for(int i=0;i<17;i++){
 float u=i/8.f-1,v=j/11.f-1;V d=(face==0?V{u,v,1}:face==1?V{-1,u,v}:face==2?V{1,u,v}:face==3?V{u,-1,v}:V{u,1,v});
 for(int k=0;k<3;k++)d[k]*=ext[k];float deepest=0;bool glass=false;ray(0,cen,d,deepest,glass);unsigned char val=deepest>0?(int(std::lround(std::min(1.f,deepest)*127))|(glass?128:0)):0;fwrite(&val,1,1,stdout);}
}
