
import os
import sys

# Spark settings
APP_NAME = "PowerAnalysis_TheftDetection"
MASTER = "local[*]"  # Use all available cores
MEMORY = "4g"

# Set up paths if needed
# os.environ['HADOOP_HOME'] = "..." # If on windows and needed
