import os
import sys
import importlib

print("Starting Setup Verification...")

# Check Imports
try:
    import pandas
    import numpy
    import xgboost
    import tensorflow
    import flask
    import plotly
    import pyspark
    print("[PASS] Essential libraries imported successfully.")
except ImportError as e:
    print(f"[FAIL] Missing library: {e}")
    sys.exit(1)

# Check Config Paths
try:
    sys.path.append(os.getcwd())
    import config
    import config_dl
    print("[PASS] Config files imported.")
except ImportError as e:
    print(f"[FAIL] Config import failed: {e}")
    sys.exit(1)

files_to_check = [
    config.RAW_DATA_PATH,
    config.ENERGY_PROD_PATH,
    config.SMART_METER_DAILY,
    config.HOUSEHOLD_INFO,
    config.WEATHER_DATA,
    config.MODELS_DIR
]

all_exist = True
for path in files_to_check:
    if not os.path.exists(path):
        print(f"[FAIL] Missing file/directory: {path}")
        all_exist = False
    else:
        print(f"[PASS] Found: {os.path.basename(path)}")

if not all_exist:
    print("Some files are missing. Please check your archive/dataset folders.")
    sys.exit(1)

print("Setup Verification Completed Successfully!")
