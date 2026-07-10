import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, size, expr, when

def get_spark_session():
    return SparkSession.builder \
        .appName("Pokemon_Analytics_Silver") \
        .getOrCreate()

def transform_to_silver(spark):
    print("Iniciando Transformação - Camada Silver...")
    
    bronze_path = "../../../data/delta/bronze_pokemon"
    silver_path = "../../../data/delta/silver_pokemon"
    
    # Lê da Bronze
    df_bronze = spark.read.parquet(bronze_path)
    
    # Engenharia de Features (Feature Engineering)
    df_silver = df_bronze \
        .withColumn("type_1", col("types").getItem(0)) \
        .withColumn("type_2", col("types").getItem(1)) \
        .withColumn("is_dual_type", size(col("types")) > 1) \
        .withColumn("total_stats", 
                    col("stats.hp") + col("stats.attack") + col("stats.defense")) \
        .withColumn("tier",
                    when(col("is_legendary"), "Legendary")
                    .when(col("total_stats") > 200, "Elite")
                    .otherwise("Normal")) \
        .drop("types", "stats") # Drop colunas aninhadas brutas
        
    os.makedirs(silver_path, exist_ok=True)
    df_silver.write.mode("overwrite").parquet(silver_path)
    print(f"✅ Dados transformados e gravados com sucesso na camada Silver: {silver_path}")
    df_silver.show(truncate=False)

if __name__ == "__main__":
    spark = get_spark_session()
    transform_to_silver(spark)
    spark.stop()
