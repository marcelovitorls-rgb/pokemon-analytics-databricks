<div align="center">

# ⚡ Pokédex Analytics: balanceamento competitivo com PySpark

<p align="center">
  <img src="https://img.shields.io/badge/Apache_Spark-E25A1C?style=for-the-badge&logo=apache-spark&logoColor=white"/>
  <img src="https://img.shields.io/badge/Databricks-FF3621?style=for-the-badge&logo=databricks&logoColor=white"/>
  <img src="https://img.shields.io/badge/Spark_SQL-003B57?style=for-the-badge&logo=apachespark&logoColor=white"/>
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
</p>

<i>Arquitetura medalhão (Bronze, Silver, Gold) sobre a base completa da PokeAPI: 1.025 espécies e 1.351 criaturas e formas.</i>

**[▶ Abrir o painel interativo](https://marcelovitorls-rgb.github.io/pokemon-analytics-databricks/)** · **Indicadores:** [indicadores.json](resultados/indicadores.json) · **Auditoria:** [qualidade_dados.csv](resultados/qualidade_dados.csv)

</div>

---

## 1. Contexto e problema de negócio

A **Liga Arena** (fictícia), que organiza torneios online de Pokémon, vai liberar criaturas das 9 gerações na próxima temporada.
O comitê de regras teme que as criaturas mais novas e as megaevoluções dominem as partidas e esvaziem a diversidade dos times, que é o que segura a audiência.
A pergunta é: **quais limites o regulamento precisa ter para a temporada continuar equilibrada?**

## 2. Origem e limpeza dos dados (ETL)

**Origem:** 7 tabelas da [PokeAPI](https://github.com/PokeAPI/pokeapi) (licença BSD-3): criaturas, espécies, atributos, tipos e a tabela de eficácia entre tipos. O pipeline baixa uma revisão fixa do repositório oficial, para que qualquer pessoa chegue aos mesmos números.

| Camada | O que faz | Arquivo |
|---|---|---|
| 🥉 **Bronze** | Ingestão dos CSVs sem alterar o conteúdo, mais metadados de linhagem (arquivo de origem e momento da carga) | [`01_bronze_ingestao.py`](src/notebooks/bronze/01_bronze_ingestao.py) |
| 🥈 **Silver** | Pivot de atributos e tipos, classificação de formas, flags de negócio e checagens de qualidade | [`02_silver_transformacoes.py`](src/notebooks/silver/02_silver_transformacoes.py) |
| 🥇 **Gold** | Tabelas de decisão em Spark SQL: gerações, tipos e megaevoluções | [`03_gold_insights.py`](src/notebooks/gold/03_gold_insights.py) |

A camada Silver **mede cada problema antes de tratar** e grava a auditoria em [`resultados/qualidade_dados.csv`](resultados/qualidade_dados.csv):

| Problema encontrado | Ocorrências | Tratamento |
|---|---:|---|
| Formas alternativas misturadas às espécies: 97 megas, 34 gigamax, 59 regionais, 12 totem e 124 outras | 326 | Marcadas na coluna `forma`. As análises de geração e tipo usam só a forma padrão; sem isso, a mesma espécie seria contada várias vezes e as médias ficariam infladas pelas megas |
| Atributos em formato longo (uma linha por atributo) | 8.106 | Pivot para 6 colunas e total; o pipeline trava se alguma criatura não tiver os 6 |
| Tipos em formato longo (uma linha por tipo) | 2.116 | Pivot para `tipo_1` e `tipo_2`; 51,3% das espécies têm dois tipos |
| Tipos cadastrados sem nenhuma criatura (`stellar`, `unknown`, `shadow`) | 3 | Fora das análises de tipo |
| Eficácia de tipos em escala 0–200 | 324 | Convertida para multiplicador (2,0 · 1,0 · 0,5 · 0) |
| Criaturas sem experiência base | 49 | Coluna não usada nas métricas |
| Criaturas sem atributos ou sem tipo, ou duplicadas após os JOINs | 0 | Checadas a cada execução |

**Regras de negócio:** "força" é o total dos 6 atributos base. Lendários e míticos (94 espécies, média de 592) formam o grupo **especial**. Uma criatura com total de **600 ou mais** joga no **nível dos lendários**, que é a mediana deles.

## 3. Principais insights (o "E daí?")

**1. Cada geração nova chega mais forte: a 9ª é a mais poderosa da série.**
A média das criaturas comuns subiu de **400,9 na Geração 1 para 444,5 na Geração 9 (+10,9%)**, enquanto as gerações 1 a 8 têm média de 406,7. Comparando só as evoluções finais, que são as que vão para o torneio, o salto é de 484,6 para **521,9**. Liberar todas as gerações sem limite empurra os times para a Geração 9 e reduz a variedade que o público vê.

**2. Liberar megaevoluções quadruplica a elite não lendária.**
**98% das megaevoluções somam exatamente +100** ao total de atributos. Hoje, só **12 espécies comuns** jogam no nível dos lendários. Com megas liberadas, esse grupo passa a **48 espécies**, porque 38 megas (de 36 espécies) cruzam a linha dos 600. Na prática, megas sem restrição equivalem a liberar dezenas de "quase lendários".

**3. Aço é o tipo mais forte para defender; Gelo, o mais frágil.**
Aço resiste a **11 dos 18 tipos** e tem só 3 fraquezas, além da 2ª maior média de força (479,7). Gelo é o oposto: é o tipo mais raro (**48 espécies**), resiste a só 1 tipo e tem 4 fraquezas. A tendência é o Aço aparecer em quase todo time e o Gelo sumir, mesmo com força média razoável (453,6).

**4. Inseto é o tipo mais fraco, e Dragão é forte por causa dos lendários.**
Inseto tem a menor média (**374,9**) e quase nenhum lendário (1,1%). Dragão lidera a força média (**504,8**), mas 20% das suas espécies são lendárias, então a força dele vem de poucos nomes que o regulamento já pode controlar.

## 4. Recomendações acionáveis

1. **Limitar criaturas da Geração 9 por time** (por exemplo, no máximo 2 de 6). O regulamento continua valorizando as novidades da temporada sem deixar o grupo mais forte (+10,9% de força média) dominar os times.
2. **Permitir no máximo 1 megaevolução por time e contá-la como lendária.** Isso devolve ao nível dos lendários as 38 megas que só chegam lá com a megaevolução e mantém a elite não lendária perto das 12 espécies atuais.
3. **Criar etapas temáticas com Inseto e Gelo** (por exemplo, uma copa mensal com pelo menos um desses tipos no time). Isso dá vitrine aos tipos que o metagame tende a abandonar e aumenta a variedade de times nas transmissões.

## 5. Visualização interativa

O painel é gerado a partir das tabelas Gold, com detalhes ao passar o mouse (média da evolução final, ganho de cada mega, resistências e fraquezas de cada tipo). **Acesse online: [marcelovitorls-rgb.github.io/pokemon-analytics-databricks](https://marcelovitorls-rgb.github.io/pokemon-analytics-databricks/)** (código-fonte em [`docs/index.html`](docs/index.html)).

![Indicadores gerais](docs/img/kpis.png)

![Força média por geração](docs/img/geracoes.png)

| | |
|---|---|
| ![Megaevoluções de criaturas não lendárias](docs/img/megas.png) | ![Força e saldo defensivo por tipo](docs/img/tipos.png) |

## ⚙️ Como reproduzir

Requer Python 3.9+ e Java 8+ (para o Spark).

```bash
git clone https://github.com/marcelovitorls-rgb/pokemon-analytics-databricks.git
cd pokemon-analytics-databricks
pip install -r requirements.txt

python src/notebooks/bronze/01_bronze_ingestao.py --baixar   # baixa a PokeAPI e grava a Bronze
python src/notebooks/silver/02_silver_transformacoes.py      # limpa, audita e grava a Silver
python src/notebooks/gold/03_gold_insights.py                # tabelas Gold e indicadores.json
python src/gerar_painel.py                                   # painel interativo
```

**No Databricks:** importe as pastas `src/notebooks` e `src/config.py`, troque `.parquet(...)` por `.format("delta").save(...)` nas escritas e aponte `RAIZ` para um volume do Unity Catalog. Localmente, o Delta Lake é emulado com Parquet.

## 📂 Estrutura

```text
pokemon-analytics-databricks/
├── data/                         # CSVs e lake local (gerados; fora do Git)
├── docs/
│   ├── index.html                # Painel interativo
│   └── img/                      # Capturas usadas neste README
├── resultados/
│   ├── indicadores.json          # Todos os números citados neste README
│   └── qualidade_dados.csv       # Auditoria da Silver
├── src/
│   ├── config.py                 # Caminhos, fonte fixada e sessão Spark
│   ├── gerar_painel.py           # Painel a partir da Gold
│   └── notebooks/
│       ├── bronze/01_bronze_ingestao.py
│       ├── silver/02_silver_transformacoes.py
│       └── gold/03_gold_insights.py
└── requirements.txt
```

## Limites da análise

- A Liga Arena é fictícia; os números são reais dentro da base da PokeAPI.
- "Força" usa só atributos base. Habilidades, golpes e itens também pesam numa partida e não estão na base.
- A Mega Floette é comparada à forma padrão de Floette, mas deriva da forma "Flor Eterna"; é o único caso em que o ganho medido (+280) foge do padrão.

---
<div align="center">
  Desenvolvido por <a href="https://www.linkedin.com/in/marcelo-vitor-lima-da-silva-a487879b/">Marcelo Vitor</a> · Pokémon e seus nomes são marcas da Nintendo, Game Freak e The Pokémon Company; projeto sem fins comerciais
</div>
