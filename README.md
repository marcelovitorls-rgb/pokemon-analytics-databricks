# 🎮 Pokédex Analytics: Data Engineering com PySpark

<p align="center">
  <img src="https://img.shields.io/badge/Apache_Spark-E25A1C?style=for-the-badge&logo=apache-spark&logoColor=white"/>
  <img src="https://img.shields.io/badge/Databricks-FF3621?style=for-the-badge&logo=databricks&logoColor=white"/>
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
</p>

Bem-vindo ao **Mundo Mágico dos Dados**! ⚡💧🌿

Este é um projeto de portfólio *lúdico* focado em demonstrar conhecimentos avançados em **Engenharia de Dados e PySpark**, utilizando a **Arquitetura Medalhão** (Bronze, Silver, Gold). Ao invés de usar dados corporativos monótonos, aplicamos técnicas de Big Data para responder aos maiores mistérios do Universo Pokémon!

## 🎯 O Desafio Analítico

Neste projeto, processamos uma base de dados contendo atributos, tipos e estatísticas de centenas de Pokémons para descobrir:
1. Qual a geração com o maior "Poder Base" médio?
2. Quais são as tipagens (combinações de tipos) mais raras do universo?
3. Quais são os Top 10 Pokémons não-lendários mais fortes para combate?

Tudo isso aplicando transformações que você faria no seu dia a dia corporativo usando o Azure Databricks!

## 🏗️ Arquitetura Medalhão (Delta Lake Simulado)

O projeto está dividido em três etapas claras (Notebooks):

- 🥉 **Camada Bronze (`01_bronze`):** Ingestão de dados crus (JSON/CSV mockados). Representa a leitura dos dados no estado original, sem filtro.
- 🥈 **Camada Silver (`02_silver`):** Onde a mágica acontece. Aqui usamos funções avançadas do PySpark como `explode()`, `when().otherwise()` e manipulação de arrays para tipar dados, limpar nulos e calcular os *Total Stats* de cada monstrinho.
- 🥇 **Camada Gold (`03_gold`):** Geração de tabelas agregadas usando `groupBy`, prontas para alimentar um dashboard do Power BI (A nossa Pokédex Visual).

## 📂 Como navegar pelos Notebooks (Scripts)

```text
pokemon-analytics-databricks/
├── data/
│   ├── raw/             # JSONs originais
│   └── delta/           # Simulação de tabelas delta/parquet (Silver e Gold)
├── src/
│   └── notebooks/       
│       ├── bronze/01_bronze_pokedex_ingestion.py
│       ├── silver/02_silver_pokemon_transformations.py
│       └── gold/03_gold_pokemon_insights.py
└── README.md
```

## 🚀 Como testar localmente

Você pode rodar os scripts localmente para simular o comportamento de um *Job* do Databricks:

1. Instale o PySpark na sua máquina:
   ```bash
   pip install pyspark
   ```
2. Execute os scripts em ordem:
   ```bash
   python src/notebooks/bronze/01_bronze_pokedex_ingestion.py
   python src/notebooks/silver/02_silver_pokemon_transformations.py
   python src/notebooks/gold/03_gold_pokemon_insights.py
   ```

---
*Gotta Catch 'Em All! - Desenvolvido por Marcelo Vitor*
