"""
Camada Bronze: ingestão dos CSVs da PokeAPI sem alterar o conteúdo.
Acrescenta só metadados de linhagem (arquivo de origem e momento da carga).

Uso: python src/notebooks/bronze/01_bronze_ingestao.py [--baixar]
"""
import argparse
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pyspark.sql import functions as F  # noqa: E402

from config import FONTE, RAW, TABELAS, camada, spark_session  # noqa: E402


def baixar():
    RAW.mkdir(parents=True, exist_ok=True)
    for t in TABELAS:
        with urllib.request.urlopen(f"{FONTE}{t}.csv") as r:
            (RAW / f"{t}.csv").write_bytes(r.read())
    print(f"CSVs baixados em {RAW}")


def ingerir(spark):
    for t in TABELAS:
        arquivo = RAW / f"{t}.csv"
        if not arquivo.exists():
            raise FileNotFoundError(f"{arquivo} ausente. Rode com --baixar.")
        df = (spark.read.option("header", True).option("inferSchema", True).csv(str(arquivo))
              .withColumn("_arquivo_origem", F.lit(arquivo.name))
              .withColumn("_carregado_em", F.current_timestamp()))
        df.write.mode("overwrite").parquet(camada("bronze", t))
        print(f"Bronze | {t:<16} {df.count():>6} linhas")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--baixar", action="store_true", help="baixa os CSVs da PokeAPI antes")
    if ap.parse_args().baixar:
        baixar()
    spark = spark_session("bronze")
    ingerir(spark)
    spark.stop()
