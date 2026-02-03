
from pyspark.sql import SparkSession
import os
import config

def count_spark_rows():
    spark = SparkSession.builder \
        .appName("CountRows") \
        .master("local[*]") \
        .config("spark.driver.memory", "2g") \
        .getOrCreate()
    
    spark_path = os.path.join(config.DATA_DIR, "processed_data_spark")
    if os.path.exists(spark_path):
        try:
            df = spark.read.parquet(spark_path)
            count = df.count()
            print(f"processed_data_spark: {count} rows")
        except Exception as e:
            print(f"Error reading spark data: {e}")
            
    spark_demo_path = os.path.join(config.DATA_DIR, "processed_data_spark_demo")
    if os.path.exists(spark_demo_path):
        try:
            df = spark.read.parquet(spark_demo_path)
            count = df.count()
            print(f"processed_data_spark_demo: {count} rows")
        except Exception as e:
             print(f"Error reading spark demo data: {e}")

    spark.stop()

if __name__ == "__main__":
    count_spark_rows()
