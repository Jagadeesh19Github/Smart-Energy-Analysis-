
import pandas as pd
import config
import os

try:
    print(f"Reading {config.RAW_DATA_PATH}...")
    df = pd.read_csv(config.RAW_DATA_PATH)
    print(f"Shape: {df.shape}")
    print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
except Exception as e:
    print(e)
