import os
from glob import glob
import pandas as pd
import geopandas as gpd
import numpy as np
from spectral.io import envi
from tqdm import tqdm

import rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin

from shapely.geometry import mapping
import h5py

os.chdir('/global/scratch/users/erin_carroll/CHESS/')

year = '2018'

wl_neon = pd.read_csv(f'wavelengths_{year}.csv')['wavelength'] # nm
wvl_col_neon = [f'w{x}' for x in wl_neon]

gdf = gpd.read_file('pseudoinvariant_sites_fids.geojson')
gdf['idx'] = gdf.index
fids = gdf.flightline.unique()
fids = [x for x in fids if year in x]

# extract rfl
for fid in tqdm(fids):

    tmp = gdf[gdf['flightline']==fid] # filter raster_plot_event to a single fid

    # rasterize filtered gdf
    if '2025' in fid:
        date = fid.split('_')[-2]
        line = fid.split('_')[-3]
        fp = glob(f'2025/CRBU/flightline/extracted/*{date}*{line}*/*_rfl')[0]
    elif '2018' in fid:
        fp = f'2018/CRBU/flightline/extracted/{fid}/{fid}_rfl'

    shapes = [(mapping(geom), val) for geom, val in zip(tmp.geometry, tmp.idx)]
    with rasterio.open(fp) as src:
        r = rasterize(shapes, out_shape=(src.height, src.width), transform=src.transform, all_touched=False, fill=-9999)

    # extract spectra
    mask = r!=-9999
    rfl = envi.open(fp+'.hdr').open_memmap()[mask]
    unc = envi.open(fp.replace('rfl', 'uncert')+'.hdr').open_memmap()[mask]
    val = r[mask]
    df = pd.DataFrame({
        'idx': val,
        'fid': fid})

    # export
    df_rfl = pd.DataFrame(rfl, columns=[f'rfl_{x}' for x in wvl_col_neon])
    df_unc = pd.DataFrame(unc, columns=[f'unc_{x}' for x in wvl_col_neon])
    df = pd.concat([df, df_rfl, df_unc], axis=1)
    df = df.merge(gdf[['site', 'idx']], on='idx', how='left')

    fp_out = f'{year}/tmp/rfl_pseudoinvariant_{fid}.csv'
    df.to_csv(fp_out, index=False)