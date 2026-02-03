
import pandas as pd
import config
import os

file_path = os.path.join("c:/Project_files/Smart Energy Analysis WITH REAL TIME DATA/sgcc_theft_data/data.csv")

if os.path.exists(file_path):
    print(f"Reading {file_path}...")
    try:
        df = pd.read_csv(file_path, nrows=5)
        cols = list(df.columns)
        print(f"Total Columns: {len(cols)}")
        print(f"Columns: {cols}")
        print(f"First 5 rows:\n{df.head()}")
    except Exception as e:
        print(f"Error: {e}")
else:
    print(f"File not found: {file_path}")
