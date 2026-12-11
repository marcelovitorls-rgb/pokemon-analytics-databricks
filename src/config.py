"""Configuração compartilhada do pipeline medalhão (caminhos, fonte e sessão Spark)."""
from pathlib import Path

from pyspark.sql import SparkSession

RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "data" / "raw"
LAKE = RAIZ / "data" / "lake"
RESULTADOS = RAIZ / "resultados"

# Base oficial da PokeAPI (licença BSD-3), fixada numa revisão para o resultado ser reproduzível
REV = "5787c890a4d0650e4c624bf1d17e5e7286b4500c"
FONTE = f"https://raw.githubusercontent.com/PokeAPI/pokeapi/{REV}/data/v2/csv/"
TABELAS = ["pokemon", "pokemon_species", "pokemon_stats", "pokemon_types", "types", "stats", "type_efficacy"]

PISO_ELITE = 600  # total de atributos a partir do qual uma criatura joga no nível dos lendários


def camada(nome, tabela):
    return str(LAKE / nome / tabela)


def spark_session(app):
    # Local: Delta Lake é emulado com Parquet. No Databricks, troque .parquet por .format("delta").
    return (SparkSession.builder.appName(app).master("local[*]")
            .config("spark.sql.shuffle.partitions", "8")
            .config("spark.ui.showConsoleProgress", "false")
            .getOrCreate())
