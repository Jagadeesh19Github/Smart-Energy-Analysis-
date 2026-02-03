
import pandas as pd
import os

base_path = "c:/Project_files/Smart Energy Analysis WITH REAL TIME DATA/london_smart_meter_data"

files_to_check = [
    "daily_dataset.csv",
    "informations_households.csv",
    "acorn_details.csv",
    "uk_bank_holidays.csv",
    "weather_daily_darksky.csv"
]

print("--- London Smart Meter Dataset Analysis ---")

for filename in files_to_check:
    file_path = os.path.join(base_path, filename)
    if os.path.exists(file_path):
        try:
            # Read only header for columns, then count lines for speed if needed, 
            # but 350MB is manageable for pandas read_csv (or chunk it)
            # using nrows=0 for columns and simple line count for rows to be fast
            
            # Get Columns
            df_head = pd.read_csv(file_path, nrows=1)
            columns = list(df_head.columns)
            
            # Get Row Count (efficiently)
            row_count = 0
            with open(file_path, 'r', encoding='utf-8') as f:
                row_count = sum(1 for line in f) - 1 # Subtract header
            
            print(f"\nFile: {filename}")
            print(f"Rows: {row_count}")
            print(f"Columns ({len(columns)}): {columns}")
            
        except Exception as e:
            print(f"Error reading {filename}: {e}")
    else:
        print(f"\nFile: {filename} NOT FOUND")

# Check one from halfhourly if possible
hh_dir = os.path.join(base_path, "halfhourly_dataset")
if os.path.exists(hh_dir):
    files = os.listdir(hh_dir)
    csv_files = [f for f in files if f.endswith('.csv')]
    if csv_files:
        sample_file = csv_files[0]
        file_path = os.path.join(hh_dir, sample_file)
        print(f"\nSample Half-Hourly File: {sample_file} (One of {len(csv_files)} files)")
        try:
             df_head = pd.read_csv(file_path, nrows=1)
             print(f"Columns: {list(df_head.columns)}")
        except:
            pass
