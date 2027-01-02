"""Minimal read-only GDAL adapter, use /usr/bin/python3. Source COG pixel-grid
claims verified with GDAL GeoTransform and independent single pixel reads."""
from osgeo import gdal,osr
import numpy as np,math
from dataclasses import dataclass
gdal.UseExceptions()
@dataclass
class Window:
 col_off:int
 row_off:int
 width:int
 height:int
class CRS:
 def __init__(self,ds):self.s=osr.SpatialReference(wkt=ds.GetProjection())
 def to_epsg(self):self.s.AutoIdentifyEPSG();return int(self.s.GetAuthorityCode(None))
class Raster:
 def __init__(self,path):
  self.ds=gdal.Open(str(path),gdal.GA_ReadOnly);self.width=self.ds.RasterXSize;self.height=self.ds.RasterYSize;self.count=self.ds.RasterCount;self.crs=CRS(self.ds)
  self.band=self.ds.GetRasterBand(1);self.nodata=self.band.GetNoDataValue();self.dtypes=(str(gdal.GetDataTypeName(self.band.DataType)).lower(),);self.gt=self.ds.GetGeoTransform()
 def __enter__(self):return self
 def __exit__(self,*args):self.band=None;self.ds=None
 def xy(self,r,c):return gdal.ApplyGeoTransform(self.gt,c+.5,r+.5)
 def read(self,band,window):
  assert band==1
  return self.band.ReadAsArray(window.col_off,window.row_off,window.width,window.height)
 def sample(self,points):
  inv=gdal.InvGeoTransform(self.gt)
  for x,y in points:
   c,r=gdal.ApplyGeoTransform(inv,x,y);yield self.band.ReadAsArray(math.floor(c),math.floor(r),1,1).ravel()
class rasterio:
 @staticmethod
 def open(path):return Raster(path)
