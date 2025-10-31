import pandas as pd
import os

# Directory containing CSV files
csv_dir = '/home/ridwan/App/python/Kuliah/Media Social Analysis/News Analysis/news_portal'

# Get all CSV files
csv_files = [f for f in os.listdir(csv_dir) if f.endswith('.csv')]

print(f"Found {len(csv_files)} CSV files:")
for f in csv_files:
    print(f"  - {f}")

# Read all CSV files and combine
all_dfs = []
total_rows = 0

print("\nReading CSV files...")
for csv_file in csv_files:
    file_path = os.path.join(csv_dir, csv_file)
    df = pd.read_csv(file_path)
    rows = len(df)
    total_rows += rows
    all_dfs.append(df)
    print(f"{csv_file}: {rows} rows")

# Combine all dataframes
combined_df = pd.concat(all_dfs, ignore_index=True)

print(f"\n{'='*50}")
print(f"Total combined rows: {total_rows}")
print(f"Combined DataFrame shape: {combined_df.shape}")
print(f"{'='*50}")
