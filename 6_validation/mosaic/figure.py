import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

os.chdir(r'C:\Users\erinc\Documents\col')

df = pd.read_csv('data/validation/rfl_mosaic_vegnonveg.csv')
print(df.shape)

# prep wvl
wl_neon_col = [col for col in df.columns if col.startswith('rfl_w')]
wl_neon = np.array([float(x.replace('rfl_w', '')) for x in wl_neon_col], dtype=float)

na_mask = (df[wl_neon_col] == -0.01).all(axis=0)
wl_neon_nan = np.array(wl_neon, dtype=float)
wl_neon_nan[na_mask.to_numpy()] = np.nan

# counts = df.groupby(['tile', 'class', 'year']).size().reset_index(name='n')
# print(counts)

# l2 brightness norm
def l2_normalize(arr):
    norm = np.sqrt(np.nansum(arr**2, axis=1, keepdims=True))
    norm[norm == 0] = np.nan
    return arr / norm
rfl = df[wl_neon_col].to_numpy(dtype=float, copy=True)
rfl[rfl == -0.01] = np.nan
df[wl_neon_col] = l2_normalize(rfl)

id_cols = ['row', 'col', 'tile', 'class']
df18 = df[df['year'] == 2018].set_index(id_cols)
df25 = df[df['year'] == 2025].set_index(id_cols)

# calculate dif
diff = df25[wl_neon_col] - df18[wl_neon_col]
diff = diff.reset_index()
print(diff.shape)

# get mean, sd
diff_mean = diff.groupby('class')[wl_neon_col].mean()
diff_sd = diff.groupby('class')[wl_neon_col].std()

# plot
fig, ax = plt.subplots(figsize=(10, 6))

ax.axhline(0, color='black', linestyle='--', linewidth=1)

ax.plot(wl_neon_nan, diff_mean.loc['vegetated'], label='vegetated', color='#287D4F')
ax.fill_between(wl_neon_nan, diff_mean.loc['vegetated'] - diff_sd.loc['vegetated'], diff_mean.loc['vegetated'] + diff_sd.loc['vegetated'], color='#287D4F', alpha=0.3)

ax.plot(wl_neon_nan, diff_mean.loc['non-vegetated'], label='non-vegetated', color='#806044')
ax.fill_between(wl_neon_nan, diff_mean.loc['non-vegetated'] - diff_sd.loc['non-vegetated'], diff_mean.loc['non-vegetated'] + diff_sd.loc['non-vegetated'], color='#806044', alpha=0.3)

ax.set_xlabel('wavelength (nm)')
ax.set_ylabel('mean difference in L2-normalized reflectance\n(2025 − 2018)')

ax.legend(title='mean ± 1 SD', frameon=False, alignment='left')

plt.tight_layout()
plt.savefig('figures/mean_difference_vegetated_non-vegetated_plot.png', dpi=300)
