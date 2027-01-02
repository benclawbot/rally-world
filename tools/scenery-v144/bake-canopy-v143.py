#!/usr/bin/env python3
"""Small Oittila canopy stand-height pilot from Meta/WRI public CHMv2 COG.
Requires GDAL Python bindings with /vsicurl (on Debian use /usr/bin/python3).
Reads only native source window/COG byte ranges. No full 258MB tile download.
CC BY 4.0 derived height/coverage data; no raw satellite imagery.
"""
import argparse,base64,gzip,hashlib,json,math,os
from pathlib import Path
import numpy as np
from osgeo import gdal
R=6371008.8;MERC=6378137.;STEP=8.
TILE='1201023221'
SOURCE='https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/'+TILE+'.tif'
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('route',type=Path);p.add_argument('out',type=Path);p.add_argument('--source',default=SOURCE);a=p.parse_args();route=json.load(gzip.open(a.route));assert route['id']=='finland-ss02';lon0,lat0=route['origin'];lc=math.cos(math.radians(lat0))
 xy=np.array(route['points'])[:,:2];sta=np.r_[0,np.cumsum(np.linalg.norm(xy[1:]-xy[:-1],axis=1))];roi=xy[(sta>=200)&(sta<=1800)]
 lo=np.floor((roi.min(axis=0)-200)/STEP)*STEP;hi=np.ceil((roi.max(axis=0)+200)/STEP)*STEP;w,h=map(int,np.round((hi-lo)/STEP));assert w*h<50000
 def lonlat(x,y):return lon0+math.degrees(x/R)/lc,lat0+math.degrees(y/R)
 def merc(x,y):
  lon,lat=lonlat(x,y);return MERC*math.radians(lon),MERC*math.asinh(math.tan(math.radians(lat)))
 gdal.UseExceptions();gdal.SetConfigOption('GDAL_DISABLE_READDIR_ON_OPEN','EMPTY_DIR');gdal.SetConfigOption('CPL_VSIL_CURL_ALLOWED_EXTENSIONS','.tif');gdal.SetConfigOption('CPL_VSIL_CURL_CHUNK_SIZE','65536');gdal.SetConfigOption('GDAL_HTTP_TIMEOUT','25');gdal.SetConfigOption('GDAL_HTTP_MAX_RETRY','1');gdal.SetCacheMax(64*1024*1024)
 ds=gdal.Open('/vsicurl/'+a.source if a.source.startswith('https://') else a.source);gt=ds.GetGeoTransform();assert gt[2]==0 and gt[4]==0 and gt[1]>0 and gt[5]<0
 xx0,yy0=merc(*lo);xx1,yy1=merc(*hi);i0=max(0,math.floor((xx0-gt[0])/gt[1])-1);i1=min(ds.RasterXSize,math.ceil((xx1-gt[0])/gt[1])+1);j0=max(0,math.floor((yy1-gt[3])/gt[5])-1);j1=min(ds.RasterYSize,math.ceil((yy0-gt[3])/gt[5])+1);assert (i1-i0)*(j1-j0)<9000000 and i1>i0 and j1>j0
 band=ds.GetRasterBand(1);A=band.ReadAsArray(i0,j0,i1-i0,j1-j0);B=band.GetMaskBand().ReadAsArray(i0,j0,i1-i0,j1-j0);assert A.dtype==np.uint8 and A.shape==B.shape
 source_hash=hashlib.sha256(A.tobytes()+B.tobytes()).hexdigest();source_pixels=A.size
 x=(np.degrees((gt[0]+(i0+np.arange(i1-i0)+.5)*gt[1])/MERC)-lon0)*math.pi/180*R*lc
 lat=np.degrees(np.arctan(np.sinh((gt[3]+(j0+np.arange(j1-j0)+.5)*gt[5])/MERC)))
 y=(lat-lat0)*math.pi/180*R
 A=A[::-1,:];B=B[::-1,:];y=y[::-1]
 data=np.zeros((h,w,2),dtype=np.uint8);data[:,:,0]=255;seen=0;stand=0;targets=[];sampleProof=[]
 for j in range(h):
  jj0=int(np.searchsorted(y,lo[1]+j*STEP));jj1=int(np.searchsorted(y,lo[1]+(j+1)*STEP))
  for i in range(w):
   ii0=int(np.searchsorted(x,lo[0]+i*STEP));ii1=int(np.searchsorted(x,lo[0]+(i+1)*STEP));v=A[jj0:jj1,ii0:ii1];m=(B[jj0:jj1,ii0:ii1]>0)&(v<255)
   if not v.size or m.mean()<.95:continue
   seen+=1;q=v[m];trees=q[q>=3];cover=float(len(trees)/len(q));H=round(float(np.percentile(trees,75))*2) if trees.size else 0
   H=max(0,min(H,254));data[j,i]=[H,round(cover*254)]
   if cover>.3 and H>=8:stand+=1;targets.append(H*.5)
   if (j*w+i)%641==0:sampleProof.append([i,j,int(len(q)),int(len(trees)),H,round(cover*254)])
 rawData=data.tobytes();rawSHA=hashlib.sha256(rawData).hexdigest();assert seen>0 and stand>100
 out={'version':1,'stage':route['id'],'origin':route['origin'],'license':'CC BY 4.0','source':'Meta/WRI CHMv2, 2026; canopy estimates derived from Vantor source imagery © 2016','sourceURL':SOURCE,'sourceTile':TILE,'sourceWindow':[i0,j0,i1-i0,j1-j0],'sourceWindowSHA256':source_hash,'sourcePixels':source_pixels,'sourceEncoding':'uint8 estimated canopy height above ground in metres; valid pixel mask','method':'8m local ground cells. Per valid cell: P75 among native positive canopy pixels >=3m, quantized to 0.5m; fraction of valid pixels >=3m; NoData height255. This is a stand-height estimate for existing tree positions, not surveyed trunks or tree placement.','x0':float(lo[0]),'y0':float(lo[1]),'step':STEP,'width':w,'height':h,'encoding':'height-halfmetres-u8, cover-u8-0..254 interleaved; height255 invalid','heightScale':.5,'dataSHA256':rawSHA,'values':base64.b64encode(rawData).decode(),'coverage':seen/(w*h),'canopyCells':stand}
 a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_bytes(gzip.compress((json.dumps(out,sort_keys=True,separators=(',',':'))+'\n').encode(),compresslevel=9,mtime=0))
 print(json.dumps({'sourcePixels':source_pixels,'sourceWindow':out['sourceWindow'],'sourceWindowSHA256':source_hash,'outputCells':w*h,'validCells':seen,'canopyCells':stand,'heightP10P50P90':np.percentile(targets,[10,50,90]).tolist(),'gzipBytes':a.out.stat().st_size,'sha256':hashlib.sha256(a.out.read_bytes()).hexdigest(),'sampleProof':sampleProof},indent=2))
if __name__=='__main__':main()
