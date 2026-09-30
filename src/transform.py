from pyspark.sql import SparkSession 
from pyspark.sql.functions import col, sum


def create_spark_session():
    spark = SparkSession.builder \
        .appName("RetailSalePipeline") \
        .master("local[1]") \
        .getOrCreate()

    return spark
    
if __name__ == "__main__":
    spark = create_spark_session()

    #Read raw CSV data
    df = spark.read \
        .option("header", True) \
        .option("inferSchema", True) \
        .csv("data/raw/orders.csv") 

    df = df.withColumn(
        "quantity",
        col("quantity").try_cast("integer")
    )
    # Remove invalid quantity
    df = df.filter(
        col("quantity").isNotNull() &
        (col("quantity") > 0)
    )

    # Remove invalid unit price
    df = df.filter(
        col("unit_price") > 0
    )

    df = df.dropna(
        subset=["customer_id", "region"]
    )

    df = df.dropDuplicates(["order_id"])

    # Calculate total sales amount 
    df = df.withColumn(
        "total_amount",
        col("quantity") * col("unit_price")
    )

    sales_by_region = df.groupBy("region") \
        .agg(
            sum("total_amount").alias("total_sales")
        )
    print("\nSales by region:")
    sales_by_region.show()
    
    #Check schema and data
    print("\n=== Transformed Data ===")
    df.printSchema()
    df.show()

    # Write processed data to Parquet
    print("Spark version:", spark.version)
    df.write \
        .mode("overwrite") \
        .parquet("data/processed/orders")

    #Verify Parquet output
    print("\n=== Verify Parquet Output ===")
        
    parquet_df = spark.read.parquet("data/processed/orders")
    
    parquet_df.printSchema()
    parquet_df.show()
    
    spark.stop()