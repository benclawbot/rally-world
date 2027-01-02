#!/usr/bin/env python3
"""Independent consistency/coordinate checks for WorldCover stage sidecars."""
import base64, collections, gzip, hashlib, json, math, pathlib, random
import numpy as np
import rasterio
root=pathlib.Path(__file__).resolve().parent
m=json.load(open(root/"sidecars"/"manifest.json"))
route={x["id"]:x for x in json.load(open(root/"route-manifest.json"))["stages"]}
count=collections.Counter(); check_pixels=0; total_cells=0
rng=random.Random(136); R=6371008.8
def tile_name(lat,lon):
    return f"{'N' if lat>=0 else 'S'}{abs(lat):02d}{'E' if lon>=0 else 'W'}{abs(lon):03d}"
for id,data in m.items():
    raw=(root/"sidecars"/f"{id}.json.gz").read_bytes()
    assert hashlib.sha256(raw).hexdigest()==data["sha256"] and len(raw)==data["bytes"],id
    s=json.loads(gzip.decompress(raw))
    w,h=s["width"],s["height"]
    arr=np.frombuffer(base64.b64decode(s["values"]),dtype=np.uint8).reshape(h,w)
    hist=collections.Counter(map(int,arr.ravel()))
    assert dict(hist)=={int(k):v for k,v in s["classCounts"].items()},id
    assert set(hist)<={0,10,20,30,40,50,60,70,80,90,95,100},id
    assert round(1-hist.get(0,0)/arr.size,6)==s["coverage"],id
    srcbytes=(root/"routes"/f"{id}.json.gz").read_bytes()
    assert hashlib.sha256(srcbytes).hexdigest()==route[id]["fullSha"],id
    sd=json.loads(gzip.decompress(srcbytes));pts=np.asarray(sd["points"],np.float64)
    lon0,lat0=sd["origin"]
    a,b=pts[:,:2].min(axis=0)-s["apronM"];c,e=pts[:,:2].max(axis=0)+s["apronM"]
    assert (s["minX"],s["minZ"],s["maxX"],s["maxZ"])==tuple(round(v,2) for v in [a,b,c,e]),id
    assert (c-a)/(w-1)<=50 and (e-b)/(h-1)<=50,id
    xy=[(0,0),(w-1,0),(0,h-1),(w-1,h-1)]+[(rng.randrange(w),rng.randrange(h)) for i in range(28)]
    for x,y in xy:
        lon=lon0+math.degrees((a+(c-a)*x/(w-1))/R)/math.cos(math.radians(lat0))
        lat=lat0+math.degrees((b+(e-b)*y/(h-1))/R)
        tile=tile_name(math.floor(lat/3)*3,math.floor(lon/3)*3)
        f=root/"tiles"/f"ESA_WorldCover_10m_2021_v200_{tile}_Map.tif"
        if not f.exists(): continue
        with rasterio.open(f) as src:
            check=int(next(src.sample([(lon,lat)]))[0])
        assert arr[y,x]==check,(id,x,y,int(arr[y,x]),check)
        check_pixels+=1
    count.update(hist);total_cells+=arr.size
print(json.dumps({"stages":len(m),"expectedStages":len(route),"actualCells":total_cells,"independentlyCheckedCells":check_pixels,"classes":dict(sorted(count.items())),"totalBytes":sum(x["bytes"] for x in m.values()),"missing":sorted(set(route)-set(m))},indent=2))
