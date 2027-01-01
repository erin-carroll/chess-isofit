import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

os.chdir(r'C:\Users\erinc\Documents\col')

df18 = pd.read_csv('data/validation/rfl_pseudoinvariant_2018.csv')
df25 = pd.read_csv('data/validation/rfl_pseudoinvariant_2025.csv')

print(df18.shape, df25.shape)

# prep wvl
wl_neon_col_18 = [col for col in df18.columns if col.startswith('rfl_w')]
wl_neon_col_25 = [col for col in df25.columns if col.startswith('rfl_w')]
wl_neon_18 = np.array([float(x.replace('rfl_w', '')) for x in wl_neon_col_18], dtype=float)
wl_neon_25 = np.array([float(x.replace('rfl_w', '')) for x in wl_neon_col_25], dtype=float)

na_mask = (df18[wl_neon_col_18] == -0.01).all(axis=0)
wl_neon_nan_18 = np.array(wl_neon_18, dtype=float)
wl_neon_nan_18[na_mask.to_numpy()] = np.nan

na_mask = (df25[wl_neon_col_25] == -0.01).all(axis=0)
wl_neon_nan_25 = np.array(wl_neon_25, dtype=float)
wl_neon_nan_25[na_mask.to_numpy()] = np.nan

# just ndvi filtering, not shade for now
red_col = wl_neon_col_18[np.argmin(np.abs(wl_neon_18 - 670))]
nir_col = wl_neon_col_18[np.argmin(np.abs(wl_neon_18 - 850))]
red = df18[red_col]
nir = df18[nir_col]
ndvi = (nir - red) / (nir + red)
df18 = df18[ndvi < 0.2]

red_col = wl_neon_col_25[np.argmin(np.abs(wl_neon_25 - 670))]
nir_col = wl_neon_col_25[np.argmin(np.abs(wl_neon_25 - 850))]
red = df25[red_col]
nir = df25[nir_col]
ndvi = (nir - red) / (nir + red)
df25 = df25[ndvi < 0.2]

print(df18.shape, df25.shape)

# get fid means across px
df18 = df18.groupby(['site', 'fid'], as_index=False).mean(numeric_only=True)
df25 = df25.groupby(['site', 'fid'], as_index=False).mean(numeric_only=True)

# l2 brightness norm
def l2_normalize(arr):
    norm = np.sqrt(np.nansum(arr**2, axis=1, keepdims=True))
    norm[norm == 0] = np.nan
    return arr / norm

rfl18 = df18[wl_neon_col_18].to_numpy(dtype=float, copy=True)
rfl25 = df25[wl_neon_col_25].to_numpy(dtype=float, copy=True)

rfl18[rfl18 == -0.01] = np.nan
rfl25[rfl25 == -0.01] = np.nan

df18[wl_neon_col_18] = l2_normalize(rfl18)
df25[wl_neon_col_25] = l2_normalize(rfl25)

print(df18.shape, df25.shape)

# # for each site, viz all 2018 and 2025 fids
# sites = df18['site'].unique()
# for site in sites:
#     print(site)

#     tmp18 = df18[df18['site'] == site]
#     tmp25 = df25[df25['site'] == site]
#     fids18 = tmp18['fid'].unique()
#     fids25 = tmp25['fid'].unique()
    
#     fig, ax = plt.subplots(figsize=(10,5))
#     # for fid in fids18:
#     #     tmp18_fid = tmp18[tmp18['fid'] == fid]
#     #     ax.plot(wl_neon_nan, tmp18_fid[wl_neon_col_18].values.flatten(), label=f'{fid}', alpha=0.5, color="#ff7f0e")
#     # for fid in fids25:
#     #     tmp25_fid = tmp25[tmp25['fid'] == fid]
#     #     ax.plot(wl_neon_nan, tmp25_fid[wl_neon_col_25].values.flatten(), label=f'{fid}', alpha=1, color="#1f77b4")
#     ax.plot(wl_neon_nan_18, tmp18[wl_neon_col_18].values.T, alpha=0.7, color="#ff7f0e", label='2018')
#     ax.plot(wl_neon_nan_25, tmp25[wl_neon_col_25].values.T, alpha=0.7, color="#1f77b4", label='2025')
#     ax.set_title(site)

#     ax.set_xlabel('wavelength (nm)')
#     ax.set_ylabel('L2-normalized reflectance')

#     handles, labels = ax.get_legend_handles_labels()
#     by_label = dict(zip(labels, handles))
#     ax.legend(by_label.values(), by_label.keys())
    
#     plt.tight_layout()
#     plt.savefig(f'figures/bn_pseudoinvariant_{site}.png')
#     plt.close()
    
# sites = ['iron_gossan', 'mt_avery_1', 'mt_avery_3', 'mt_cinammon_1', 'mt_cinnamon_2', 'mt_cinnamon_3', 'roof 2']
sites = ['mt_avery_3', 'mt_cinnamon_2', 'roof 2']

df18 = df18[df18['site'].isin(sites)]
df18 = df18.groupby('site', as_index=False).mean(numeric_only=True).sort_values('site')

df25 = df25[df25['site'].isin(sites)]
df25 = df25.groupby('site', as_index=False).mean(numeric_only=True).sort_values('site')

print(df18.shape, df25.shape)

diff = df25[wl_neon_col_25].values - df18[wl_neon_col_18].values
print(diff.shape)

site_names = {
    'mt_avery_3': 'Mt. Avery',
    'mt_cinnamon_2': 'Mt. Cinnamon',
    'roof 2': 'Roof'
}

fig, axs = plt.subplots(ncols=2, nrows=len(sites), figsize=(15, 5*len(sites)))
for i, site in enumerate(df18['site']):
    tmp18 = df18[df18['site'] == site]
    tmp25 = df25[df25['site'] == site]
    ax_rfl = axs[i, 0]
    ax_dif = axs[i, 1]

    ax_rfl.plot(wl_neon_nan_18, tmp18[wl_neon_col_18].values.T, alpha=0.7, color="#ff7f0e", label='2018')
    ax_rfl.plot(wl_neon_nan_25, tmp25[wl_neon_col_25].values.T, alpha=0.7, color="#1f77b4", label='2025')
    ax_rfl.set_ylabel('L2-normalized reflectance')
    ax_rfl.set_title(site_names[site])
    ax_rfl.legend()

    ax_dif.axhline(0, color='black', linestyle='--')
    ax_dif.plot(wl_neon_nan_18, diff[i,:])
    ax_dif.set_ylabel('mean difference (2025 - 2018)')
    ax_dif.set_title(site_names[site])

    if i == len(sites) - 1:
        ax_rfl.set_xlabel('wavelength (nm)')
        ax_dif.set_xlabel('wavelength (nm)')

plt.tight_layout()
plt.savefig('figures/bn_pseudoinvariant_all_sites.png')
plt.close()

# # calculate mae
# mae = np.nanmean(np.abs(diff), axis=1)
# print(mae.shape)
# print(mae)
# print(df18['site'])

