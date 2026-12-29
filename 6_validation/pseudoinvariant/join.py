import pandas as pd
from glob import glob

fps = glob('/global/scratch/users/erin_carroll/CHESS/2025/tmp/*insitu*.csv')
df_list = [pd.read_csv(fp) for fp in fps]
df_all = pd.concat(df_list, axis=0, ignore_index=True)
df_all.to_csv('/global/scratch/users/erin_carroll/CHESS/2025/rfl_insitu_2025.csv', index=False)