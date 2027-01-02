// RW_CANOPY_STAND_HEIGHT_V143 — physical geometry stays unchanged; the
// optional worker return is a small set of visual height targets only.
const canopySourceV143=data.canopyV143;
let canopyTargetsV143=null,canopyStatsV143=null;
if(stage.id==='finland-ss02'&&canopySourceV143?.stage===stage.id&&canopySourceV143.version===1&&
 canopySourceV143.origin?.[0]===data.origin?.[0]&&canopySourceV143.origin?.[1]===data.origin?.[1]&&
 canopySourceV143.step===8&&Number.isFinite(canopySourceV143.x0)&&Number.isFinite(canopySourceV143.y0)&&
 Number.isInteger(canopySourceV143.width)&&Number.isInteger(canopySourceV143.height)&&canopySourceV143.width>1&&canopySourceV143.height>1&&
 canopySourceV143.width*canopySourceV143.height<50000&&typeof canopySourceV143.values==='string'){
 const {x0,y0,step,width,height}=canopySourceV143;
 const raw=typeof atob==='function'?atob(canopySourceV143.values):Buffer.from(canopySourceV143.values,'base64').toString('binary');
 if(raw.length===width*height*2){
  const cells=new Uint8Array(raw.length);for(let i=0;i<cells.length;i++)cells[i]=raw.charCodeAt(i);
  function canopyAt(x,y){
   const X=(x-x0)/step-.5,Y=(y-y0)/step-.5;
   if(X<0||Y<0||X>=width-1||Y>=height-1)return null;
   const i=Math.floor(X),j=Math.floor(Y),u=X-i,v=Y-j,weights=[(1-u)*(1-v),u*(1-v),(1-u)*v,u*v],ids=[i+j*width,i+1+j*width,i+(j+1)*width,i+1+(j+1)*width];
   let h=0,w=0,cov=0;
   for(let k=0;k<4;k++){const a=cells[ids[k]*2],b=cells[ids[k]*2+1]/254;if(a===255||a<6||b<.12)continue;const f=weights[k]*b;h+=a*.5*f;w+=f;cov+=weights[k]*b;}
   if(w<.24||cov<.28)return null;
   const edge=smooth(Math.min(X,Y,width-1-X,height-1-Y)/4); // soften fixed ROI edge, never camera-dependent.
   return [clamp(h/w,3.5,32),edge*smooth((cov-.17)/.56)];
  }
  const count=groves.slice(0,10).reduce((n,x)=>n+x,0);
  canopyTargetsV143=new Float32Array(count*2);let used=0,min=Infinity,max=-Infinity,sum=0;
  for(let j=0;j<count;j++){const p=canopyAt(grove[j*12],grove[j*12+1]);if(!p||p[1]<.05)continue;canopyTargetsV143[j*2]=p[0];canopyTargetsV143[j*2+1]=p[1];used++;min=Math.min(min,p[0]);max=Math.max(max,p[0]);sum+=p[0];}
  canopyStatsV143={source:'Meta/WRI CHMv2',matchedExistingRoots:used,targetMinMetres:used?min:0,targetMaxMetres:used?max:0,targetMeanMetres:used?sum/used:0,bytes:canopyTargetsV143.byteLength};
 }
}
