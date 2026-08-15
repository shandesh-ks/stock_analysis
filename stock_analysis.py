import requests
import pandas as pd
from pathlib import Path
pd.set_option('display.max_columns', None)

github_api_url = "https://api.github.com/repos/squareshift/stock_analysis/contents/"

res = requests.get(github_api_url)
parsed_res = res.json()

urls = [res['download_url'] for res in parsed_res if res['name'].endswith('.csv')]
csv_file = urls.pop()
d = pd.read_csv(csv_file)

data_frames = []
for url in urls:
    df = pd.read_csv(url)
    name = url.split('/')[-1].replace('.csv', '')
    df['Symbol'] = name
    data_frames.append(df)

concated_df = pd.concat(data_frames, ignore_index=True)
merged_df = pd.merge(concated_df, d, on = 'Symbol', how='left')
merged_df['timestamp'] = pd.to_datetime(merged_df['timestamp'])
grouped_df = merged_df.groupby('Sector').agg({'open': 'mean', 'close': 'mean', 'high': 'max', 'low': 'min', 'volume': 'mean'}).reset_index()
print(grouped_df)

# if 'Sector' in d: print(d['Sector'].to_string(index=False))
sector_lists = ['TECHNOLOGY', 'ENERGY & TRANSPORTATION']
if 'Sector' in grouped_df: selected_df = grouped_df[grouped_df['Sector'].isin(sector_lists)].reset_index(drop=True)
# print(selected_df.columns)
selected_df.columns = ['Sector','sector_open_mean','sector_close_mean','sector_high','sector_low','sector_volume_mean']
file_folder = Path('/Users/shandesh/Documents/workspace/csv_container')
file_folder.mkdir(parents=True, exist_ok=True)
file_path = file_folder / 'stock.csv'
selected_df.to_csv(file_path, header=True, index=False)
print('CSV saved successfully.')
