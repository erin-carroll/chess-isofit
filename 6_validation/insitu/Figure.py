import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import geopandas as gpd

os.chdir(r'C:\Users\erinc\Documents\col')

insitu = pd.read_csv('data/2025/insitu_validation_target_mean.csv')

targets = ['airpark', 'rainbow_park_grass', 'low_talus_slope']
tmp = insitu[['site', 'utm_x', 'utm_y']]
tmp = tmp[tmp['site'].isin(targets)]
print(tmp.shape)
print(tmp['site'])

gdf = gpd.GeoDataFrame(tmp, geometry=gpd.points_from_xy(tmp['utm_x'], tmp['utm_y']), crs="EPSG:32613")
gdf.to_file('data/2025/val_targets.shp')

# def closest_wl(wl, mv):
#     return np.nanargmin(np.abs(wl-mv))

# wl_neon = pd.read_csv('wavelengths_2025.csv')[:,3]
# wvl_col_neon = [f'w{x}' for x in wl_neon]

# wl_asd = pd.read_csv(r"C:\Users\erinc\Documents\rs ploidy manuscript\data\GH\clean_leaf-level_spectra_2022-2023_09-02-25.csv")
# wl_col_asd = [x for x in wl_asd.columns if x.startswith('w')]
# wl_asd = [x.strip('w') for x in wl_col_asd]

# wl_neon_nan[0:4] = np.nan
# wl_neon_nan[-13:] = np.nan
# wl_neon_nan[closest_wl(wl_neon_nan, 1355.388672)] = np.nan
# wl_neon_nan[closest_wl(wl_neon_nan, 1350)] = np.nan
# wl_neon_nan[closest_wl(wl_neon_nan, 1345)] = np.nan

# wl_asd[closest_wl(wl_asd, 1360):closest_wl(wl_asd, 1410)] = np.nan
# wl_asd[closest_wl(wl_asd, 1800):closest_wl(wl_asd, 1970)] = np.nan