<div align="center">
  <img src="https://upload.wikimedia.org/wikipedia/commons/9/98/International_Pok%C3%A9mon_logo.svg" width="400" alt="Pokémon Logo">

  # ⚡ Pokédex Analytics & Data Engineering ⚡
  
  ### 🔮 *Onde a magia do Universo Pokémon encontra o poder do Big Data!* 🔮

  <p align="center">
    <img src="https://img.shields.io/badge/Apache_Spark-E25A1C?style=for-the-badge&logo=apache-spark&logoColor=white"/>
    <img src="https://img.shields.io/badge/Databricks-FF3621?style=for-the-badge&logo=databricks&logoColor=white"/>
    <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
    <img src="https://img.shields.io/badge/Delta_Lake-00A9E0?style=for-the-badge&logo=databricks&logoColor=white"/>
  </p>
  
  <p align="center">
    <i>Construindo uma Pokédex moderna utilizando a <b>Arquitetura Medalhão</b> (Bronze, Silver, Gold).</i><br>
    👇 Rolar para baixo para ver a jornada de dados! 👇
  </p>
</div>

<br>

---

## 🌟 O Grande Desafio Analítico (A Missão!)

Mergulhamos em uma base de dados contendo atributos, tipagens elementares (Fogo 🔥, Água 💧, Planta 🌿) e estatísticas de combate de diversas gerações de Pokémon. O objetivo? Responder aos maiores mistérios competitivos do mundo Pokémon aplicando as mesmas técnicas usadas por **Data Engineers** e **Data Analysts** nas grandes corporações.

**O que estamos buscando descobrir?**
- 🏆 **Qual é a geração mais forte de todos os tempos?** (Média de *Total Stats*).
- 🧩 **Quais são os tipos mais raros do universo?**
- 🥇 **Quem são os Titãs?** (Top 3 Pokémons não-lendários com maior poder de combate).

---

## 🏗️ A Jornada dos Dados: Arquitetura Medalhão

Para domar essa quantidade absurda de dados (mais de 1.000 monstrinhos diferentes!), dividimos o processamento em três camadas, como em um ecossistema **Azure Databricks**:

| Camada | Missão | Tecnologias Envolvidas |
| :---: | :--- | :--- |
| 🥉 **Bronze** | **A Captura!** Ingestão dos dados brutos (Raw) simulando consumo de uma API. | `PySpark`, `JSON/CSV`, `Mock Data` |
| 🥈 **Silver** | **O Treinamento!** Limpeza de dados sujos, explosão de colunas de arrays, e criação de novas *features* de combate (Feature Engineering). | `withColumn()`, `when().otherwise()`, `explode()` |
| 🥇 **Gold** | **A Liga Pokémon!** Tabelas consolidadas, agrupadas e refinadas, prontas para gerar *Insights* de negócio e alimentar Dashboards. | `Spark SQL`, `groupBy()`, `Aggregations` |

---

## 📂 Mapa da Aventura (Estrutura do Repositório)

```text
pokemon-analytics/
├── data/
│   ├── raw/             📦 # Os dados brutos descansam aqui (JSONs originais)
│   └── delta/           🚀 # Tabelas otimizadas (Silver e Gold - Simuladas)
├── src/
│   └── notebooks/       
│       ├── bronze/      🥉 # 01_bronze_pokedex_ingestion.py
│       ├── silver/      🥈 # 02_silver_pokemon_transformations.py
│       └── gold/        🥇 # 03_gold_pokemon_insights.py
└── README.md            📜 # Este guia mágico
```

---

## 🚀 Quer testar no seu laboratório?

Você pode clonar este repositório e executar o pipeline localmente. Siga os passos do Prof. Carvalho:

1. **Equipe sua Mochila (Instale os pacotes):**
   ```bash
   pip install pyspark
   ```
2. **Inicie o Processamento de Dados:**
   ```bash
   # Execute as camadas na ordem correta
   python src/notebooks/bronze/01_bronze_pokedex_ingestion.py
   python src/notebooks/silver/02_silver_pokemon_transformations.py
   python src/notebooks/gold/03_gold_pokemon_insights.py
   ```

---
<div align="center">
  <b>Gotta Catch 'Em All! (Temos que processar todos!)</b><br>
  Criado e desenvolvido com ⚡ por <a href="https://www.linkedin.com/in/marcelo-vitor-lima-da-silva-a487879b/">Marcelo Vitor</a>
</div>
