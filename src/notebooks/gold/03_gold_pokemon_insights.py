import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import avg, count, desc

def get_spark_session():
    return SparkSession.builder \
        .appName("Pokemon_Analytics_Gold") \
        .getOrCreate()

def aggregate_to_gold(spark):
    print("Iniciando Agregação - Camada Gold...")
    
    silver_path = "../../../data/delta/silver_pokemon"
    gold_path = "../../../data/delta/gold_pokemon_insights"
    
    # Lê da Silver
    df_silver = spark.read.parquet(silver_path)
    df_silver.createOrReplaceTempView("pokemon")
    
    # Insight 1: Média de Stats por Geração
    print("\n🏆 Insight 1: Média de Total Stats por Geração (Qual a geração mais forte?)")
    insight_1 = spark.sql("""
        SELECT generation, 
               ROUND(AVG(total_stats), 2) AS avg_total_stats,
               COUNT(1) as total_pokemons
        FROM pokemon
        GROUP BY generation
        ORDER BY avg_total_stats DESC
    """)
    insight_1.show()
    
    # Insight 2: Contagem de Pokémons por Tipo Principal (Type 1)
    print("\n🔥💧🌿 Insight 2: Distribuição por Tipo Primário")
    insight_2 = df_silver.groupBy("type_1") \
                         .agg(count("*").alias("qtd")) \
                         .orderBy(desc("qtd"))
    insight_2.show()
    
    # Insight 3: Os mais fortes (Top 3)
    print("\n🥇 Insight 3: Os Pokémons Mais Fortes")
    insight_3 = spark.sql("""
        SELECT name, type_1, type_2, tier, total_stats
        FROM pokemon
        ORDER BY total_stats DESC
        LIMIT 3
    """)
    insight_3.show()
    
    os.makedirs(gold_path, exist_ok=True)
    insight_1.write.mode("overwrite").parquet(f"{gold_path}/stats_by_generation")
    print(f"✅ Tabelas agregadas gravadas com sucesso na camada Gold: {gold_path}")

if __name__ == "__main__":
    spark = get_spark_session()
    aggregate_to_gold(spark)
    spark.stop()
