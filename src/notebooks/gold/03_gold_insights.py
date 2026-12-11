"""
Camada Gold: tabelas de decisão para o comitê de regras da liga, em Spark SQL.

- gold/geracoes: força média por geração (inflação de poder)
- gold/tipos: tamanho, força e perfil defensivo/ofensivo de cada tipo
- gold/megas: quanto as megaevoluções somam e quem passa a jogar no nível dos lendários
- resultados/indicadores.json: números citados no README

Uso: python src/notebooks/gold/03_gold_insights.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from config import PISO_ELITE, RESULTADOS, camada, spark_session  # noqa: E402


def gold(spark):
    spark.read.parquet(camada("silver", "pokemon")).createOrReplaceTempView("pokemon")
    spark.read.parquet(camada("silver", "eficacia_tipos")).createOrReplaceTempView("eficacia")

    geracoes = spark.sql(f"""
        SELECT geracao,
               COUNT(*)                                             AS criaturas,
               ROUND(AVG(total_atributos), 1)                       AS media_total,
               ROUND(AVG(CASE WHEN evolucao_final THEN total_atributos END), 1) AS media_evolucao_final,
               SUM(CASE WHEN total_atributos >= {PISO_ELITE} THEN 1 ELSE 0 END) AS nivel_elite
        FROM pokemon
        WHERE forma_padrao AND NOT especial
        GROUP BY geracao ORDER BY geracao""")

    tipos = spark.sql("""
        WITH por_tipo AS (
            SELECT tipo_1 AS tipo, total_atributos, especial FROM pokemon WHERE forma_padrao
            UNION ALL
            SELECT tipo_2, total_atributos, especial FROM pokemon WHERE forma_padrao AND tipo_2 IS NOT NULL
        ),
        defesa AS (
            SELECT tipo_defesa AS tipo,
                   SUM(CASE WHEN multiplicador = 2 THEN 1 ELSE 0 END) AS fraquezas,
                   SUM(CASE WHEN multiplicador < 1 THEN 1 ELSE 0 END) AS resistencias
            FROM eficacia GROUP BY tipo_defesa
        ),
        ataque AS (
            SELECT tipo_ataque AS tipo, SUM(CASE WHEN multiplicador = 2 THEN 1 ELSE 0 END) AS super_efetivo
            FROM eficacia GROUP BY tipo_ataque
        )
        SELECT p.tipo, COUNT(*) AS criaturas, ROUND(AVG(total_atributos), 1) AS media_total,
               ROUND(100 * AVG(CASE WHEN especial THEN 1 ELSE 0 END), 1) AS pct_especiais,
               d.fraquezas, d.resistencias, a.super_efetivo
        FROM por_tipo p JOIN defesa d USING (tipo) JOIN ataque a USING (tipo)
        GROUP BY p.tipo, d.fraquezas, d.resistencias, a.super_efetivo
        ORDER BY media_total DESC""")

    megas = spark.sql(f"""
        SELECT m.nome AS mega, b.nome AS forma_base, b.geracao, b.especial,
               b.total_atributos AS total_base, m.total_atributos AS total_mega,
               m.total_atributos - b.total_atributos AS ganho,
               b.total_atributos >= {PISO_ELITE} AS base_elite, m.total_atributos >= {PISO_ELITE} AS mega_elite
        FROM pokemon m JOIN pokemon b ON b.species_id = m.species_id AND b.forma_padrao
        WHERE m.forma = 'mega'""")

    for nome, df in [("geracoes", geracoes), ("tipos", tipos), ("megas", megas)]:
        df.write.mode("overwrite").parquet(camada("gold", nome))
        print(f"Gold | {nome:<9} {df.count():>4} linhas")

    # ---------- Indicadores (driver) ----------
    g = {r.geracao: r for r in geracoes.collect()}
    t = {r.tipo: r for r in tipos.collect()}
    mg = megas.toPandas()
    nao_esp = mg[~mg.especial]
    elite_base = spark.sql(f"""SELECT COUNT(DISTINCT species_id) n FROM pokemon
                               WHERE forma_padrao AND NOT especial AND total_atributos >= {PISO_ELITE}""").first().n
    elite_com_mega = spark.sql(f"""SELECT COUNT(DISTINCT species_id) n FROM pokemon
                                   WHERE (forma_padrao OR forma = 'mega') AND NOT especial
                                     AND total_atributos >= {PISO_ELITE}""").first().n
    totais = spark.sql("""SELECT COUNT(*) total, SUM(CASE WHEN forma_padrao THEN 1 ELSE 0 END) especies,
                                 SUM(CASE WHEN forma_padrao AND especial THEN 1 ELSE 0 END) especiais,
                                 ROUND(AVG(CASE WHEN forma_padrao AND especial THEN total_atributos END), 1) media_esp,
                                 ROUND(AVG(CASE WHEN forma_padrao AND NOT especial THEN total_atributos END), 1) media_comum,
                                 ROUND(100*AVG(CASE WHEN forma_padrao AND tipo_duplo THEN 1 ELSE 0 END)
                                       / AVG(CASE WHEN forma_padrao THEN 1 ELSE 0 END), 1) pct_duplo
                          FROM pokemon""").first()
    ordem_tipos = sorted(t.values(), key=lambda r: r.criaturas)
    ind = {
        "criaturas_total": totais.total, "especies": totais.especies, "especiais": totais.especiais,
        "media_especiais": totais.media_esp, "media_comuns": totais.media_comum, "pct_tipo_duplo": totais.pct_duplo,
        "inflacao": {
            "g1_media": g[1].media_total, "g9_media": g[9].media_total,
            "g1_final": g[1].media_evolucao_final, "g9_final": g[9].media_evolucao_final,
            "g9_vs_g1_pct": round((g[9].media_total / g[1].media_total - 1) * 100, 1),
            "g9_vs_g1_final_pct": round((g[9].media_evolucao_final / g[1].media_evolucao_final - 1) * 100, 1),
            "geracao_mais_forte": max(g.values(), key=lambda r: r.media_total).geracao,
            "geracao_mais_fraca": min(g.values(), key=lambda r: r.media_total).geracao,
            "media_g1_a_g8": round(sum(r.media_total * r.criaturas for k, r in g.items() if k < 9)
                                   / sum(r.criaturas for k, r in g.items() if k < 9), 1),
        },
        "megas": {
            "total": int(len(mg)), "de_nao_especiais": int(len(nao_esp)),
            "ganho_mediano": float(mg.ganho.median()), "ganho_100_exato_pct": round((mg.ganho == 100).mean() * 100, 1),
            "nao_especiais_que_viram_elite": int((~nao_esp.base_elite & nao_esp.mega_elite).sum()),
            "especies_elite_sem_mega": int(elite_base), "especies_elite_com_mega": int(elite_com_mega),
        },
        "tipos": {
            "mais_raro": ordem_tipos[0].tipo, "mais_raro_n": ordem_tipos[0].criaturas,
            "mais_comum": ordem_tipos[-1].tipo, "mais_comum_n": ordem_tipos[-1].criaturas,
            **{f"{k}_{c}": getattr(t[k], c) for k in ["steel", "ice", "bug", "dragon"]
               for c in ["criaturas", "media_total", "pct_especiais", "fraquezas", "resistencias"]},
        },
    }
    RESULTADOS.mkdir(exist_ok=True)
    (RESULTADOS / "indicadores.json").write_text(json.dumps(ind, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(ind, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    spark = spark_session("gold")
    gold(spark)
    spark.stop()
