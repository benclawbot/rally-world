from pathlib import Path
import sys
def apply(s):
 a="let ridgeFieldV85=null,ridgeDirsV85=null;"
 assert s.count(a)==1;s=s.replace(a,a+"\nlet ridgeMetaScratchV121=null;")
 a="""   row[normal+2]=0;row[normal+3]=255;
  }
 }
}

 const schedule="""
 b="""   row[normal+2]=0;row[normal+3]=255;
  }
 }
 // Preserve the actual angular crest silhouette, but diffuse the discrete
 // crest-selector metadata along the horizon. Adjacent radials often choose
 // different 128m cells on the same real hill: raw normals and distances
 // gave hard vertical bands. Low-pass only material/lighting metadata;
 // skip absent terrain so map-edge air never becomes a false ridge.
 if(last>=size){
  if(!ridgeMetaScratchV121||ridgeMetaScratchV121.length!==row.length)ridgeMetaScratchV121=new Uint8Array(row.length);
  const src=ridgeMetaScratchV121;src.set(row);
  const taps=[-10,-6,-3,0,3,6,10],weights=[1,2,3,4,3,2,1];
  for(let layer=0;layer<3;layer++)for(let i=0;i<size;i++){
   const at=4*(i+layer*size),normal=at+size*12;if(!src[at+2])continue;
   let d=0,c=0,nx=0,ny=0,w=0;
   for(let k=0;k<7;k++){
    const q=4*((i+taps[k]+size)%size+layer*size),n=q+size*12,v=weights[k];
    if(!src[q+2])continue;
    d+=src[q+2]*v;c+=src[q+3]*v;nx+=src[n]*v;ny+=src[n+1]*v;w+=v;
   }
   if(w){row[at+2]=Math.round(d/w);row[at+3]=Math.round(c/w);row[normal]=Math.round(nx/w);row[normal+1]=Math.round(ny/w);}
  }
 }
}

 const schedule="""
 assert s.count(a)==1;s=s.replace(a,b)
 a="""        float shade=.72+.27*lambert+.12*smoothstep(0.,180.,depthBelow);
        vec3 lit=land*shade*mix(.11,1.,worldSky.x);"""
 b="""        // The selected ridge normal influences its upper shoulder strongly,
        // not the entire flat vertical band. Downhill terrain grades into a
        // softer valley colour, while actual lower layers depth-occlude it.
        float shoulder=exp(-depthBelow/(125.+.014*d));
        float shade=(.83+.25*lambert)*(.88+.12*shoulder);
        vec3 lit=land*shade*mix(.11,1.,worldSky.x);"""
 assert s.count(a)==1;s=s.replace(a,b)
 return s
if __name__=='__main__':
 src,dst=map(Path,sys.argv[1:]);dst.write_text(apply(src.read_text()))
