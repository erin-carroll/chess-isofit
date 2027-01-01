import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import geopandas as gpd
from scipy.interpolate import interp1d
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

os.chdir(r'C:\Users\erinc\Documents\col')

# load data
insitu = pd.read_csv('data/2025/insitu_validation_target_mean.csv')
targets = ['airpark', 'rainbow_park_grass', 'low_talus_slope']
insitu = insitu[insitu['site'].isin(targets)]

rfl = pd.read_csv('data/validation/rfl_insitu_2025.csv')

print(insitu.shape, rfl.shape)
print(rfl.columns)

# # prepare wavelengths
# def closest_wl(wl, mv):
#     return np.nanargmin(np.abs(wl-mv))

wl_neon_col = [col for col in rfl.columns if col.startswith('rfl_w')]
wl_neon = [float(x.replace('rfl_w', '')) for x in wl_neon_col]
wl_neon_col_unc = [x.replace('rfl', 'unc') for x in wl_neon_col]

wl_asd_col = [col for col in insitu.columns if col not in ['file_tag', 'date', 'site', 'utm_x', 'utm_y']]
wl_asd = [int(x) for x in wl_asd_col]

na_mask = (rfl[wl_neon_col] == -0.01).all(axis=0)
wl_neon_nan = np.array(wl_neon, dtype=float)
wl_neon_nan[na_mask.to_numpy()] = np.nan

rfl.loc[:, np.array(wl_neon_col)[na_mask]] = np.nan
rfl.loc[:, np.array(wl_neon_col_unc)[na_mask]] = np.nan

# get rfl means
rfl_mean = rfl.groupby(['site'], as_index=False)[wl_neon_col+wl_neon_col_unc].mean()
rfl_mean_fid = rfl.groupby(['site','fid'], as_index=False)[wl_neon_col+wl_neon_col_unc].mean()
print(rfl_mean.shape)
print(rfl_mean_fid.shape)

# # interpolate asd to neon wvl
# f = interp1d(wl_asd, insitu[wl_asd_col].to_numpy(), axis=1, kind='linear', bounds_error=False, fill_value=np.nan)
# asd_interp = pd.DataFrame(
#     f(wl_neon),
#     index=insitu.index,
#     columns=rfl_mean[wl_neon_col].columns
# )
# asd_interp.insert(0, 'site', insitu['site'])
# print(asd_interp.shape)

# resample ASD to NEON SRF
wl_asd_arr = np.asarray(wl_asd, dtype=float)
wl_neon_arr = np.asarray(wl_neon, dtype=float)

fwhm_neon = pd.read_csv(r"C:\Users\erinc\Documents\col\data\2025\wavelengths_2025.csv")['fwhm'].to_numpy().flatten()
print('fwhm_neon:', fwhm_neon.shape)
print('wl_neon_arr:', wl_neon_arr.shape)
print('wl_asd_arr:', wl_asd_arr.shape)

# fwhm to gaussian sd
sigma = fwhm_neon / (2 * np.sqrt(2 * np.log(2)))

# gaussian SRF
srf = np.exp(
    -0.5 * ((wl_asd_arr[:, None] - wl_neon_arr[None, :])
            / sigma[None, :])**2
)

# normalize weights for each NEON band
srf /= srf.sum(axis=0)

# weighted mean reflectance
asd_interp = pd.DataFrame(
    insitu[wl_asd_col].to_numpy() @ srf,
    index=insitu.index,
    columns=wl_neon_col
)

asd_interp.insert(0, 'site', insitu['site'])
print(asd_interp.shape)

# plot all sites on one figure
fig, ax = plt.subplots(figsize=(10, 6))

ax.plot(wl_neon_nan, rfl_mean.loc[rfl_mean['site']=='airpark', wl_neon_col].values.flatten(), label='airpark', color="#1f77b4")
ax.plot(wl_neon_nan, rfl_mean.loc[rfl_mean['site']=='rainbow_park_grass', wl_neon_col].values.flatten(), label='grass', color="#2ca02c")
ax.plot(wl_neon_nan, rfl_mean.loc[rfl_mean['site']=='low_talus_slope', wl_neon_col].values.flatten(), label='talus', color="#ff7f0e")

ax.plot(wl_neon_nan, asd_interp.loc[asd_interp['site']=='airpark', wl_neon_col].values.flatten(), '--', label='airpark ASD', color="#1f77b4")
ax.plot(wl_neon_nan, asd_interp.loc[asd_interp['site']=='rainbow_park_grass', wl_neon_col].values.flatten(), '--', label='grass ASD', color="#2ca02c")
ax.plot(wl_neon_nan, asd_interp.loc[asd_interp['site']=='low_talus_slope', wl_neon_col].values.flatten(), '--', label='talus ASD', color="#ff7f0e")

ax.set_xlabel('Wavelength (nm)')
ax.set_ylabel('Reflectance')

ax = plt.gca()
site_handles = [
    Patch(facecolor='tab:blue', label='Airpark'),
    Patch(facecolor='tab:green', label='Grass'),
    Patch(facecolor='tab:orange', label='Talus')
]
instrument_handles = [
    Line2D([0], [0], color='black', lw=2, ls='-', label='Airborne (NIS)'),
    Line2D([0], [0], color='black', lw=2, ls='--', label='Field (ASD)')
]
leg1 = ax.legend(handles=instrument_handles, title='Instrument',
                 loc='upper right', frameon=False)
ax.add_artist(leg1)
ax.legend(handles=site_handles, title='Site',
          loc='upper right', bbox_to_anchor=(0.82, 1),
          frameon=False)

plt.tight_layout()
plt.savefig('figures/insitu_reflectance_all_sites.png', dpi=300)








# calculate MAE
rfl_mean = rfl_mean.set_index('site')
asd_interp = asd_interp.set_index('site')

diff = rfl_mean[wl_neon_col] - asd_interp[wl_neon_col]
print(diff.shape)

mae = diff.abs().mean(axis=1)
print(mae.shape)
print(mae)

print(mae.mean())

# # by site
# rfl_mean_fid = rfl_mean_fid.set_index(['site', 'fid'])
# asd_interp = asd_interp.set_index('site')

# diff = rfl_mean_fid[wl_neon_col].sub(
#     asd_interp[wl_neon_col], level='site'
# )

# mae = diff.abs().mean(axis=1)

# print(mae)
# print(mae.mean())

# figures by site
# mean isofit w uncertainty

# fontsize = 14

# for t in targets:
#     tmp_insitu = asd_interp.loc[[t]]
#     tmp_insitu_rfl = tmp_insitu[wl_neon_col]
    
#     tmp_neon = rfl_mean_fid[rfl_mean_fid['site']==t]
#     tmp_neon_rfl = np.asarray(tmp_neon[wl_neon_col])
#     unc = np.asarray(tmp_neon[wl_neon_col_unc])
#     fids = [x for x in rfl_mean_fid['fid']]
#     lower = tmp_neon_rfl - unc
#     upper = tmp_neon_rfl + unc

#     fig, ax = plt.subplots(figsize=(10,5))

#     for i in range(tmp_neon_rfl.shape[0]):
#         plt.fill_between(wl_neon_nan, lower[i,:], upper[i,:], alpha=0.3, color='gray') #, label="± Uncertainty"
#         ax.plot(wl_neon_nan, tmp_neon_rfl[i,:], alpha=0.75, label=fids[i]) # color='#1f77b4'

#     ax.plot(wl_neon_nan, tmp_insitu_rfl.T, label='in situ', color='black')
#     ax.set_title(t, fontsize=fontsize)
#     ax.set_xlabel('Wavelength (nm)', fontsize=fontsize)
#     ax.set_ylabel('Reflectance', fontsize=fontsize)
#     ax.tick_params(axis='both', labelsize=fontsize-2)

#     ax.legend(fontsize=fontsize)
    
#     plt.tight_layout()
#     plt.savefig(f'figures/insitu_reflectance_{t}.png', dpi=300)