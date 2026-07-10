import os
from pyspark.sql import SparkSession

def get_spark_session():
    return SparkSession.builder \
        .appName("Pokemon_Analytics_Bronze") \
        .getOrCreate()

def ingest_raw_data(spark):
    print("Iniciando Ingestão - Camada Bronze...")
    
    # Mock Data: Simulando um JSON vindo de uma API (ex: PokeAPI)
    raw_data = [
        {"id": 1, "name": "Bulbasaur", "types": ["Grass", "Poison"], "stats": {"hp": 45, "attack": 49, "defense": 49}, "generation": 1, "is_legendary": False},
        {"id": 4, "name": "Charmander", "types": ["Fire"], "stats": {"hp": 39, "attack": 52, "defense": 43}, "generation": 1, "is_legendary": False},
        {"id": 7, "name": "Squirtle", "types": ["Water"], "stats": {"hp": 44, "attack": 48, "defense": 65}, "generation": 1, "is_legendary": False},
        {"id": 150, "name": "Mewtwo", "types": ["Psychic"], "stats": {"hp": 106, "attack": 110, "defense": 90}, "generation": 1, "is_legendary": True},
        {"id": 384, "name": "Rayquaza", "types": ["Dragon", "Flying"], "stats": {"hp": 105, "attack": 150, "defense": 90}, "generation": 3, "is_legendary": True},
        {"id": 25, "name": "Pikachu", "types": ["Electric"], "stats": {"hp": 35, "attack": 55, "defense": 40}, "generation": 1, "is_legendary": False}
    ]
    
    df_raw = spark.createDataFrame(raw_data)
    
    # Simulando salvamento na camada bronze (Raw format)
    bronze_path = "../../../data/delta/bronze_pokemon"
    os.makedirs(bronze_path, exist_ok=True)
    
    # Salva como parquet simulando o Delta Lake local
    df_raw.write.mode("overwrite").parquet(bronze_path)
    print(f"✅ Dados gravados com sucesso na camada Bronze: {bronze_path}")
    df_raw.show(truncate=False)

if __name__ == "__main__":
    spark = get_spark_session()
    ingest_raw_data(spark)
    spark.stop()
