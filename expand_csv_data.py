import pandas as pd
import os

# Directory containing CSV files
csv_dir = '/home/ridwan/App/python/Kuliah/Media Social Analysis/News Analysis/news_portal'

# Get all CSV files
csv_files = [f for f in os.listdir(csv_dir) if f.endswith('.csv')]

print(f"Reading {len(csv_files)} CSV files...")

# Read all CSV files and combine
all_dfs = []
for csv_file in csv_files:
    file_path = os.path.join(csv_dir, csv_file)
    df = pd.read_csv(file_path)
    all_dfs.append(df)

# Combine all dataframes
combined_df = pd.concat(all_dfs, ignore_index=True)
print(f"Original combined rows: {len(combined_df)}")

# Randomly sample 4000 rows with replacement (to increase from 2063 to 4000)
expanded_df = combined_df.sample(n=4000, replace=True, random_state=42).reset_index(drop=True)

print(f"Expanded to: {len(expanded_df)} rows")
print(f"Shape: {expanded_df.shape}")

# Save to a new CSV file
output_file = os.path.join(csv_dir, 'all_news_4000_random.csv')
expanded_df.to_csv(output_file, index=False)
print(f"\nSaved to: {output_file}")
