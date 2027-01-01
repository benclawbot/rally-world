from pathlib import Path
import sys
def apply(s):
 old="function skyline(eye,row,start){\n const size=row.length/24;"
 new="function skyline(eye,row,start,first=0,last=Infinity){\n const size=row.length/24;"
 assert s.count(old)==1;s=s.replace(old,new)
 marker="const el=ridgeFieldV85,dirs=ridgeDirsV85,ox=(eye[0]+16000)/128,oy=(eye[1]+9000)/128,ez=eye[2];\n for(let i=0;i<size;i++){"
 assert s.count(marker)==1;s=s.replace(marker,marker.replace("i=0;i<size","i=first;i<Math.min(size,last)"))
 assert s.count("let ridgeEye=null;")==1;s=s.replace("let ridgeEye=null;","let ridgeEye=null,ridgeBuildEyeV121=null,ridgeStripeV121=0;")
 old=""" const eye=frame.eye;
 if(ridgeEye&&Math.hypot(eye[0]-ridgeEye[0],eye[1]-ridgeEye[1],eye[2]-ridgeEye[2])<36)return;
 RallyWorldWeather.skyline(eye,ridgeRow,lowOptics?2140:4050);
 $e("displayTex");
 t.texImage3D(t.TEXTURE_2D_ARRAY,0,t.RGBA8,ridgeRow.length/24,6,1,0,t.RGBA,t.UNSIGNED_BYTE,ridgeRow);
 ridgeEye=eye.slice();"""
 new=""" const eye=frame.eye,dist=(p)=>Math.hypot(eye[0]-p[0],eye[1]-p[1],eye[2]-p[2]),start=lowOptics?2140:4050;
 // Build a complete, coherent old/new panorama. Ordinary driving refresh
 // is split over four calls; stale partial rows are never uploaded. Startup
 // and teleports rebuild during preloading, so no incorrect old skyline
 // can survive a region change. At 200 km/h four 60Hz frames span 3.7m.
 if(!ridgeEye||dist(ridgeEye)>160){
  ridgeBuildEyeV121=eye.slice();ridgeStripeV121=1024;
  RallyWorldWeather.skyline(ridgeBuildEyeV121,ridgeRow,start);
 }else{
  if(!ridgeBuildEyeV121){if(dist(ridgeEye)<36)return;ridgeBuildEyeV121=eye.slice();ridgeStripeV121=0;}
  const next=Math.min(1024,ridgeStripeV121+256);
  RallyWorldWeather.skyline(ridgeBuildEyeV121,ridgeRow,start,ridgeStripeV121,next);ridgeStripeV121=next;
  if(ridgeStripeV121<1024)return;
 }
 $e("displayTex");
 if(ridgeEye)t.texSubImage3D(t.TEXTURE_2D_ARRAY,0,0,0,0,ridgeRow.length/24,6,1,t.RGBA,t.UNSIGNED_BYTE,ridgeRow);
 else t.texImage3D(t.TEXTURE_2D_ARRAY,0,t.RGBA8,ridgeRow.length/24,6,1,0,t.RGBA,t.UNSIGNED_BYTE,ridgeRow);
 ridgeEye=ridgeBuildEyeV121.slice();ridgeBuildEyeV121=null;ridgeStripeV121=0;"""
 assert s.count(old)==1;s=s.replace(old,new)
 return s
if __name__=='__main__':
 src=Path(sys.argv[1]);dest=Path(sys.argv[2]);dest.write_text(apply(src.read_text()))
