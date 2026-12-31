import numpy as np
import xarray as xr
from glob import glob
import pandas as pd

fps = glob(f'/global/scratch/users/erin_carroll/CHESS/*/CRBU/mosaic/*.nc')
tiles = np.unique([fp.split('/')[-1].split('.')[0].split('rfl_')[-1] for fp in fps])

def get_ndvi(rfl):
    wl = rfl.wavelength.values

    red_idx = np.argmin(np.abs(wl - 665))
    nir_idx = np.argmin(np.abs(wl - 850))

    red = rfl.isel(wavelength=red_idx).values.astype(np.float32)
    nir = rfl.isel(wavelength=nir_idx).values.astype(np.float32)

    valid = (
        np.isfinite(red) &
        np.isfinite(nir) &
        (red > 0) &
        (nir > 0)
    )

    ndvi = np.full(red.shape, np.nan, dtype=np.float32)

    np.divide(nir - red, nir + red, out=ndvi, where=valid)

    return ndvi

n = 100 # px per tile, veg and non-veg each
rng = np.random.default_rng(123)
for t in tiles:
    fp_2018 = [x for x in fps if t in x and '2018' in x][0]
    fp_2025 = [x for x in fps if t in x and '2025' in x][0]

    # get ndvi masks for both tiles
    ds_2018 = xr.open_dataset(fp_2018, engine='h5netcdf')
    rfl_2018 = ds_2018['reflectance'].transpose('northing', 'easting', 'wavelength')
    ndvi_2018 = get_ndvi(rfl_2018)
    wl = rfl_2018.wavelength.values

    ds_2025 = xr.open_dataset(fp_2025, engine='h5netcdf')
    rfl_2025 = ds_2025['reflectance'].transpose('northing', 'easting', 'wavelength')
    ndvi_2025 = get_ndvi(rfl_2025)

    # get masks
    veg = (
        (ndvi_2018 >= 0.6) &
        (ndvi_2025 >= 0.6)
    )

    nonveg = (
        (ndvi_2018 >= 0) &
        (ndvi_2018 <= 0.1) &
        (ndvi_2025 >= 0) &
        (ndvi_2025 <= 0.1)
    )

    rows_veg, cols_veg = np.where(veg)
    rows_nonveg, cols_nonveg = np.where(nonveg)
    print(f'Tile: {t}')
    print(f'{len(rows_veg)} eligible vegetated pixels')
    print(f'{len(rows_nonveg)} eligible non-vegetated pixels')

    # randomly sample px
    idx = rng.choice(len(rows_veg), size=min(n, len(rows_veg)), replace=False)
    rows_veg = rows_veg[idx]
    cols_veg = cols_veg[idx]
    idx = rng.choice(len(rows_nonveg), size=min(n, len(rows_nonveg)), replace=False)
    rows_nonveg = rows_nonveg[idx]
    cols_nonveg = cols_nonveg[idx]

    spectra_veg_2018 = rfl_2018.isel(
        northing=xr.DataArray(rows_veg, dims='pixel'),
        easting=xr.DataArray(cols_veg, dims='pixel')
    ).values
    spectra_nonveg_2018 = rfl_2018.isel(
        northing=xr.DataArray(rows_nonveg, dims='pixel'),
        easting=xr.DataArray(cols_nonveg, dims='pixel')
    ).values
    ds_2018.close()

    spectra_veg_2025 = rfl_2025.isel(
        northing=xr.DataArray(rows_veg, dims='pixel'),
        easting=xr.DataArray(cols_veg, dims='pixel')
    ).values
    spectra_nonveg_2025 = rfl_2025.isel(
        northing=xr.DataArray(rows_nonveg, dims='pixel'),
        easting=xr.DataArray(cols_nonveg, dims='pixel')
    ).values
    ds_2025.close()

    print(spectra_veg_2018.shape)
    print(spectra_nonveg_2018.shape)
    print(spectra_veg_2025.shape)
    print(spectra_nonveg_2025.shape)

    df_veg_2018 = pd.DataFrame(spectra_veg_2018, columns=[f'rfl_w{w}' for w in wl])
    df_veg_2018.insert(0, 'row', rows_veg)
    df_veg_2018.insert(1, 'col', cols_veg)
    df_veg_2018['tile'] = t
    df_veg_2018['year'] = 2018
    df_veg_2018['class'] = 'vegetated'

    df_nonveg_2018 = pd.DataFrame(spectra_nonveg_2018, columns=[f'rfl_w{w}' for w in wl])
    df_nonveg_2018.insert(0, 'row', rows_nonveg)
    df_nonveg_2018.insert(1, 'col', cols_nonveg)
    df_nonveg_2018['tile'] = t
    df_nonveg_2018['year'] = 2018
    df_nonveg_2018['class'] = 'non-vegetated'

    df_veg_2025 = pd.DataFrame(spectra_veg_2025, columns=[f'rfl_w{w}' for w in wl])
    df_veg_2025.insert(0, 'row', rows_veg)
    df_veg_2025.insert(1, 'col', cols_veg)
    df_veg_2025['tile'] = t
    df_veg_2025['year'] = 2025
    df_veg_2025['class'] = 'vegetated'

    df_nonveg_2025 = pd.DataFrame(spectra_nonveg_2025, columns=[f'rfl_w{w}' for w in wl])
    df_nonveg_2025.insert(0, 'row', rows_nonveg)
    df_nonveg_2025.insert(1, 'col', cols_nonveg)
    df_nonveg_2025['tile'] = t
    df_nonveg_2025['year'] = 2025
    df_nonveg_2025['class'] = 'non-vegetated'

    df_all = pd.concat([df_veg_2018, df_nonveg_2018, df_veg_2025, df_nonveg_2025], ignore_index=True)

    df_all.to_csv(f'/global/scratch/users/erin_carroll/CHESS/tmp/mosaic_{t}.csv', index=False)
    
    



