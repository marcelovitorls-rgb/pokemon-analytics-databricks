"""
Camada Silver: limpeza, padronização e regras de negócio.

- Atributos e tipos chegam em formato longo (uma linha por atributo/tipo) e viram colunas.
- Cada criatura é marcada como forma padrão ou alternativa (mega, gigamax, regional...).
- Lendários e míticos viram uma flag única de "especial".
- Toda checagem de qualidade é medida e gravada em resultados/qualidade_dados.csv.

Uso: python src/notebooks/silver/02_silver_transformacoes.py
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pyspark.sql import functions as F  # noqa: E402

from config import PISO_ELITE, RESULTADOS, camada, spark_session  # noqa: E402

ATRIBUTOS = {1: "hp", 2: "ataque", 3: "defesa", 4: "ataque_especial", 5: "defesa_especial", 6: "velocidade"}
FORMAS = ["mega", "gmax", "alola", "galar", "hisui", "paldea", "totem"]


def ler(spark, t):
    return spark.read.parquet(camada("bronze", t)).drop("_arquivo_origem", "_carregado_em")


def transformar(spark):
    pokemon, especies = ler(spark, "pokemon"), ler(spark, "pokemon_species")
    stats_longo, tipos_longo = ler(spark, "pokemon_stats"), ler(spark, "pokemon_types")
    tipos, eficacia = ler(spark, "types"), ler(spark, "type_efficacy")
    auditoria = []

    def medir(problema, valor, tratamento):
        auditoria.append((problema, int(valor), tratamento))
        print(f"Auditoria | {problema:<60} {int(valor):>6}")

    # 1) Atributos: formato longo -> uma coluna por atributo
    por_pokemon = stats_longo.groupBy("pokemon_id").count()
    medir("Atributos em formato longo (linhas por criatura)", stats_longo.count(),
          "Pivot para 6 colunas; checado que toda criatura tem os 6 atributos")
    assert por_pokemon.filter("count <> 6").count() == 0, "Criatura sem os 6 atributos"
    atributos = (stats_longo.groupBy("pokemon_id").pivot("stat_id", list(ATRIBUTOS))
                 .agg(F.first("base_stat")))
    for sid, nome in ATRIBUTOS.items():
        atributos = atributos.withColumnRenamed(str(sid), nome)
    atributos = atributos.withColumn("total_atributos", sum(F.col(c) for c in ATRIBUTOS.values()))

    # 2) Tipos: até duas linhas por criatura -> tipo_1 e tipo_2
    nomes_tipo = tipos.select(F.col("id").alias("type_id"), F.col("identifier").alias("tipo"))
    tipos_pk = (tipos_longo.join(nomes_tipo, "type_id").groupBy("pokemon_id").pivot("slot", [1, 2])
                .agg(F.first("tipo")).withColumnRenamed("1", "tipo_1").withColumnRenamed("2", "tipo_2"))
    usados = tipos_longo.select("type_id").distinct()
    medir("Tipos cadastrados sem nenhuma criatura ('stellar', 'unknown', 'shadow')",
          tipos.join(usados, tipos.id == usados.type_id, "left_anti").count(),
          "Fora das análises de tipo")

    # 3) Espécie: geração, lendário/mítico e evolução final
    evoluem = especies.select(F.col("evolves_from_species_id").alias("species_id")).dropna().distinct()
    especies_sel = (especies.select(
        F.col("id").alias("species_id"), F.col("generation_id").alias("geracao"),
        (F.col("is_legendary") == 1).alias("lendario"), (F.col("is_mythical") == 1).alias("mitico"))
        .join(evoluem.withColumn("tem_evolucao", F.lit(True)), "species_id", "left")
        .withColumn("evolucao_final", F.col("tem_evolucao").isNull()).drop("tem_evolucao"))

    # 4) Formas alternativas: mesma espécie, atributos diferentes
    regex = r"-(" + "|".join(FORMAS) + r")(-|$)"
    df = (pokemon.select(F.col("id").alias("pokemon_id"), F.col("identifier").alias("nome"), "species_id",
                         (F.col("is_default") == 1).alias("forma_padrao"), "base_experience")
          .withColumn("forma", F.when(F.col("forma_padrao"), "padrao")
                      .otherwise(F.coalesce(F.nullif(F.regexp_extract("nome", regex, 1), F.lit("")), F.lit("outra"))))
          .join(atributos, "pokemon_id").join(tipos_pk, "pokemon_id").join(especies_sel, "species_id")
          .withColumn("especial", F.col("lendario") | F.col("mitico"))
          .withColumn("tipo_duplo", F.col("tipo_2").isNotNull())
          .withColumn("nivel_elite", F.col("total_atributos") >= F.lit(PISO_ELITE)))

    medir("Formas alternativas misturadas às espécies (mega, gigamax, regionais...)",
          df.filter(~F.col("forma_padrao")).count(),
          "Marcadas em 'forma'; análises de geração e tipo usam só a forma padrão")
    medir("Criaturas sem experiência base", df.filter(F.col("base_experience").isNull()).count(),
          "Coluna não usada nas métricas")
    medir("Fator de eficácia em escala 0–200 (ex.: 200 = dano dobrado)", eficacia.count(),
          "Convertido para multiplicador (2,0 / 0,5 / 0)")
    medir("Criaturas sem atributos ou sem tipo", pokemon.join(atributos, pokemon.id == atributos.pokemon_id,
                                                               "left_anti").count(),
          "Nenhuma; checado a cada execução")
    assert df.count() == pokemon.count(), "Criaturas perdidas nos JOINs"
    assert df.select("pokemon_id").distinct().count() == df.count(), "Criatura duplicada"

    efic = (eficacia.join(nomes_tipo.withColumnRenamed("type_id", "damage_type_id")
                          .withColumnRenamed("tipo", "tipo_ataque"), "damage_type_id")
            .join(nomes_tipo.withColumnRenamed("type_id", "target_type_id")
                  .withColumnRenamed("tipo", "tipo_defesa"), "target_type_id")
            .select("tipo_ataque", "tipo_defesa", (F.col("damage_factor") / 100).alias("multiplicador")))

    df.write.mode("overwrite").parquet(camada("silver", "pokemon"))
    efic.write.mode("overwrite").parquet(camada("silver", "eficacia_tipos"))
    RESULTADOS.mkdir(exist_ok=True)
    with open(RESULTADOS / "qualidade_dados.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["problema", "ocorrencias", "tratamento"])
        w.writerows(auditoria)
    print(f"Silver | pokemon {df.count()} linhas · eficacia_tipos {efic.count()} linhas")


if __name__ == "__main__":
    spark = spark_session("silver")
    transformar(spark)
    spark.stop()
