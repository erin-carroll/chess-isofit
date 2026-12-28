import os
from glob import glob
import geopandas as gpd
import rasterio
from rasterio.features import rasterize

os.chdir(r"C:\Users\erinc\Documents\col")

fps = glob('cloud_shadow_masks/*.geojson')

fp = fps[0]
fid = os.path.basename(fp).removesuffix('.geojson').removeprefix('cloud_shadow_mask_')
fp_ref = f'{fid}_IGM_Data'
fp_out = f'cloud_shadow_masks/cloud_shadow_mask_{fid}.tif'

with rasterio.open(fp_ref) as ref:
    polygons = gpd.read_file(fp).to_crs(ref.crs)

    mask = rasterize(
        ((geom, 1) for geom in polygons.geometry
         if geom is not None and not geom.is_empty),
        out_shape=(ref.height, ref.width),
        transform=ref.transform,
        fill=0,
        dtype="uint8",
    )

    with rasterio.open(
        fp_out,
        "w",
        driver="GTiff",
        height=ref.height,
        width=ref.width,
        count=1,
        dtype="uint8",
        crs=ref.crs,
        transform=ref.transform,
    ) as dst:
        dst.write(mask, 1)