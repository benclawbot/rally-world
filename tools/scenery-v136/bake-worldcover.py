#!/usr/bin/env python3
"""Bake ESA WorldCover land-cover classes into Rally World local-stage grids.

Source: © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel
data (2021) processed by ESA WorldCover consortium. CC BY 4.0.
Zanaga et al. (2022), ESA WorldCover 10 m 2021 v200. DOI: 10.5281/zenodo.7254221.
Public COGs: https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/
The 2021 map is an approximate visual reference, not a survey of the 2019/2020 rallies.
"""
import argparse, base64, concurrent.futures as cf, gzip, hashlib, json, math, os, pathlib, time
from collections import Counter
from urllib.request import Request,urlopen
import numpy as np
import rasterio
from rasterio.windows import Window

SITE = "https://fir-pass-rally.benclawbot.chatgpt.site/"
S3 = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/"
SOURCE = "ESA WorldCover 10 m 2021 v200 (Copernicus Sentinel-1/2 classifications); CC BY 4.0; doi:10.5281/zenodo.7254221"
CREDIT = "© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium"
CLASSES = {0:"Unknown/no data",10:"Tree cover",20:"Shrubland",30:"Grassland",40:"Cropland",50:"Built-up",60:"Bare/sparse vegetation",70:"Snow and ice",80:"Permanent water bodies",90:"Herbaceous wetland",95:"Mangroves",100:"Moss and lichen"}
R = 6371008.8
PRIORITY = ["monte-carlo-ss14","portugal-ss10","finland-ss02","corsica-ss01"]

def get(url,dest, max_bytes=300_000_000,sha=None):
    dest=pathlib.Path(dest);dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists() and dest.stat().st_size>0:
        if not sha or hashlib.sha256(dest.read_bytes()).hexdigest()==sha:return
        dest.unlink()
    last=None
    for att in range(3):
        try:
            tmp=dest.with_name(dest.name+".download")
            with urlopen(Request(url,headers={"User-Agent":"RallyWorld-WorldCover/1.0"}),timeout=90) as rsp,tmp.open("wb") as out:
                size=int(rsp.headers.get("Content-Length","0"))
                if size>max_bytes:raise RuntimeError("download exceeds budget")
                received=0;digest=hashlib.sha256()
                while True:
                    b=rsp.read(1024*1024)
                    if not b: break
                    received+=len(b)
                    if received>max_bytes:raise RuntimeError("download exceeds budget")
                    out.write(b);digest.update(b)
                if size and received!=size:raise RuntimeError(f"partial download {received}/{size}")
                if sha and digest.hexdigest()!=sha:raise RuntimeError("route SHA mismatch")
            os.replace(tmp,dest);return
        except Exception as e:
            last=e
            try:tmp.unlink()
            except FileNotFoundError:pass
            time.sleep(1+att)
    raise RuntimeError(f"{url}: {last}")

def tile_name(lat,lon):
    return f"{'N' if lat>=0 else 'S'}{abs(lat):02d}{'E' if lon>=0 else 'W'}{abs(lon):03d}"

def get_stage(stage,root,spacing,apron):
    id=stage['id'];file=root/"routes"/f"{id}.json.gz"
    get(SITE+stage['fullPack'],file,max_bytes=10_000_000,sha=stage.get("fullSha"))
    d=json.load(gzip.open(file,"rt"));pts=np.asarray(d["points"],np.float64)
    lon0,lat0=d["origin"]
    a,b=pts[:,:2].min(axis=0)-apron;c,e=pts[:,:2].max(axis=0)+apron
    nx=math.ceil((c-a)/spacing)+1;ny=math.ceil((e-b)/spacing)+1
    xx=np.linspace(a,c,nx);yy=np.linspace(b,e,ny)
    lon=lon0+np.degrees(xx/R)/math.cos(math.radians(lat0))
    lat=lat0+np.degrees(yy/R)
    lonkeys=(np.floor(lon/3)*3).astype(int);latkeys=(np.floor(lat/3)*3).astype(int)
    keys={(i,j) for i in set(latkeys) for j in set(lonkeys)}
    return (id,nx,ny,float(a),float(b),float(c),float(e),lon,lat,lonkeys,latkeys,keys)

def load_tile(key,root,offline,remote):
    lat,lon=key;code=tile_name(lat,lon)
    name=f"ESA_WorldCover_10m_2021_v200_{code}_Map.tif"
    if remote:
        return S3+name
    f=root/"tiles"/name
    if offline and not f.is_file():raise RuntimeError(f"missing local tile {name}")
    get(S3+name,f,max_bytes=150_000_000)
    with rasterio.open(f) as src:
        assert src.crs.to_epsg()==4326 and src.count==1
        assert src.width>0 and src.height>0 and src.dtypes[0]=='uint8'
    return f

def process_stage(planned,tiles,root,spacing,apron):
    id,nx,ny,a,b,c,e,lon,lat,lok,lak,keys=planned
    output=np.zeros((ny,nx),np.uint8)
    for key in keys:
        if key not in tiles:continue
        la,lo=key
        ys=np.flatnonzero(lak==la);xs=np.flatnonzero(lok==lo)
        with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",GDAL_HTTP_TIMEOUT="45",GDAL_HTTP_MAX_RETRY="2"):
            with rasterio.open(tiles[key]) as src:
                assert src.crs.to_epsg()==4326,src.crs
                col=(np.floor((lon[xs]-src.transform.c)/src.transform.a)).astype('int64')
                row=(np.floor((lat[ys]-src.transform.f)/src.transform.e)).astype('int64')
                assert col.min()>=0 and col.max()<src.width,(id,key,col.min(),col.max(),src.width)
                assert row.min()>=0 and row.max()<src.height,(id,key,row.min(),row.max(),src.height)
                # Native source-resolution bounding window and exact nearest source pixel.
                col0=int(col.min());row0=int(row.min())
                window=Window(col0,row0,int(col.max()+1-col0),int(row.max()+1-row0))
                if window.height*window.width>90_000_000:raise RuntimeError(f"{id} excessive window")
                img=src.read(1,window=window)
                output[np.ix_(ys,xs)]=img[np.ix_(row-row0,col-col0)]
    counts=Counter(map(int,output.ravel()))
    if not set(counts)<=CLASSES.keys():raise RuntimeError(f"unexpected labels: {set(counts)-CLASSES.keys()}")
    coverage=1-counts.get(0,0)/output.size
    if coverage<.999:raise RuntimeError(f"{id}: inadequate land-cover source coverage {coverage:.6f}; no fabrication")
    obj={"width":nx,"height":ny,"minX":round(a,2),"minZ":round(b,2),"maxX":round(c,2),"maxZ":round(e,2),
         "encoding":"uint8-le-base64","values":base64.b64encode(output.tobytes(order="C")).decode(),
         "coverage":round(coverage,6),"source":SOURCE,"attribution":CREDIT,
         "sampleSpacingM":[round((c-a)/(nx-1),4),round((e-b)/(ny-1),4)],"apronM":apron,
         "classCounts":dict(sorted(counts.items()))}
    raw=gzip.compress(json.dumps(obj,separators=(",",":"),ensure_ascii=False).encode(),compresslevel=9,mtime=0)
    dest=root/"sidecars"/f"{id}.json.gz"
    dest.parent.mkdir(exist_ok=True)
    dest.write_bytes(raw)
    stats={k:v for k,v in obj.items() if k not in ["values","attribution"]}
    stats.update({"path":f"assets/full-wrc-v136/{id}.json.gz","sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)})
    print(id,"coverage",f"{coverage:.6f}","cells",output.size,"bytes",len(raw),"classes",dict(counts),flush=True)
    return id,stats

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--root",default=str(pathlib.Path(__file__).resolve().parent));ap.add_argument("--spacing",type=int,default=50);ap.add_argument("--apron",type=int,default=4700)
    ap.add_argument("--only",nargs="*");ap.add_argument("--remote",action="store_true");ap.add_argument("--offline",action="store_true");ap.add_argument("--cache-limit-mib",type=int,default=1400);args=ap.parse_args()
    root=pathlib.Path(args.root);root.mkdir(exist_ok=True,parents=True)
    get(SITE+"assets/full-wrc-v132/manifest.json",root/"route-manifest.json",max_bytes=5_000_000)
    stages=json.load(open(root/"route-manifest.json"))["stages"]; lookup={s["id"]:s for s in stages}
    order=args.only or PRIORITY+[s["id"] for s in stages if s["id"] not in PRIORITY]
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        plans=list(ex.map(lambda id:get_stage(lookup[id],root,args.spacing,args.apron),order))
    keys=set().union(*(x[-1] for x in plans));keys=sorted(keys,key=lambda k: next(i for i,v in enumerate(plans) if k in v[-1]))
    # Use remote COG ranges where requested; otherwise cache official compressed tiles
    # under bounded size and do reliable local raster access.
    print("planned stages",len(plans),"tiles",len(keys),"cells",sum(x[1]*x[2] for x in plans),flush=True)
    manifestfile=root/"sidecars"/"manifest.json";manifestfile.parent.mkdir(exist_ok=True,parents=True)
    stats=json.loads(manifestfile.read_text()) if manifestfile.exists() else {}
    tiles={}
    # Honor aggregate cache limit: exact cached bytes plus expected worst-case future tile.
    for plan in plans:
        for key in plan[-1]:
            if key not in tiles:
                if not args.remote:
                    existing=list((root/"tiles").glob("*.tif"));used=sum(p.stat().st_size for p in existing)
                    code=tile_name(*key); name=f"ESA_WorldCover_10m_2021_v200_{code}_Map.tif"
                    if not (root/"tiles"/name).exists() and used+150_000_000>args.cache_limit_mib*1024*1024:
                        raise RuntimeError("WorldCover tile cache limit reached")
                tiles[key]=load_tile(key,root,args.offline,args.remote)
        id,stat=process_stage(plan,tiles,root,args.spacing,args.apron)
        stats[id]=stat
        manifestfile.write_text(json.dumps(stats,indent=2,sort_keys=True,ensure_ascii=False)+"\n")
    print("COVERAGE",len(stats),"compressed bytes",sum(x["bytes"] for x in stats.values()),flush=True)
if __name__=="__main__":main()
