"""
Gera o painel interativo (docs/index.html) a partir das tabelas Gold.

Uso:
    python src/gerar_painel.py            # Plotly carregado por CDN
    python src/gerar_painel.py --inline   # Plotly embutido, abre sem internet
"""
import argparse
import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

RAIZ = Path(__file__).resolve().parents[1]
GOLD = RAIZ / "data" / "lake" / "gold"
IND = json.loads((RAIZ / "resultados" / "indicadores.json").read_text(encoding="utf-8"))
SAIDA = RAIZ / "docs" / "index.html"

AZUL, LARANJA, CINZA, TEXTO, TEXTO2 = "#257de0", "#f47230", "#c9ced6", "#191919", "#666666"
TIPOS_PT = {"normal": "Normal", "fighting": "Lutador", "flying": "Voador", "poison": "Venenoso", "ground": "Terra",
            "rock": "Pedra", "bug": "Inseto", "ghost": "Fantasma", "steel": "Aço", "fire": "Fogo", "water": "Água",
            "grass": "Planta", "electric": "Elétrico", "psychic": "Psíquico", "ice": "Gelo", "dragon": "Dragão",
            "dark": "Sombrio", "fairy": "Fada"}


POS = {"psychic": "top center", "ice": "bottom center", "dark": "middle right", "fairy": "middle right", "water": "bottom center",
       "ghost": "top left", "electric": "middle right", "normal": "middle right", "poison": "middle right",
       "grass": "bottom center", "flying": "top center"}


def fmt(v, casas=1):
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def layout(fig, titulo, sub, altura=380):
    fig.update_layout(
        title=dict(text=f"<b>{titulo}</b><br><span style='font-size:13px;color:{TEXTO2}'>{sub}</span>",
                   x=0, xanchor="left", font=dict(size=17, color=TEXTO)),
        height=altura, margin=dict(l=10, r=24, t=78, b=40), paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", color=TEXTO, size=12),
        hoverlabel=dict(bgcolor="white", font_size=12), showlegend=False)
    fig.update_xaxes(showgrid=False, linecolor="#d0d4da", tickfont=dict(color=TEXTO2))
    fig.update_yaxes(gridcolor="#eceef1", zeroline=False, tickfont=dict(color=TEXTO2))
    return fig


def graficos():
    ger = pd.read_parquet(GOLD / "geracoes")
    tip = pd.read_parquet(GOLD / "tipos")
    meg = pd.read_parquet(GOLD / "megas")
    figs = []

    f = go.Figure(go.Bar(x=[f"Geração {g}" for g in ger.geracao], y=ger.media_total,
                         marker=dict(color=[LARANJA if g == 9 else AZUL for g in ger.geracao], cornerradius=4),
                         customdata=ger[["criaturas", "media_evolucao_final"]],
                         text=[fmt(v) for v in ger.media_total], textposition="outside", cliponaxis=False,
                         hovertemplate="%{x}<br>Média do total de atributos: %{y:.1f}<br>Evolução final: "
                                       "%{customdata[1]:.1f}<br>Criaturas: %{customdata[0]}<extra></extra>"))
    f.add_hline(y=IND["inflacao"]["media_g1_a_g8"], line=dict(color=TEXTO2, dash="dot", width=1))
    f.update_yaxes(range=[300, 470], title="Total de atributos (média)")
    figs.append(("geracoes", layout(f, "Força média por geração",
                                    f"Forma padrão, sem lendários e míticos · linha pontilhada: média das gerações 1 a 8 ({fmt(IND['inflacao']['media_g1_a_g8'])})")))

    nao_esp = meg[~meg.especial].sort_values("total_base")
    cores = [LARANJA if (not b and m) else (AZUL if b else CINZA)
             for b, m in zip(nao_esp.base_elite, nao_esp.mega_elite)]
    f = go.Figure()
    for _, r in nao_esp.iterrows():
        f.add_shape(type="line", x0=r.total_base, x1=r.total_mega, y0=r.mega, y1=r.mega,
                    line=dict(color="#d0d4da", width=2))
    f.add_trace(go.Scatter(x=nao_esp.total_base, y=nao_esp.mega, mode="markers",
                           marker=dict(color=CINZA, size=7), name="Forma base",
                           hovertemplate="%{y}<br>Base: %{x}<extra></extra>"))
    f.add_trace(go.Scatter(x=nao_esp.total_mega, y=nao_esp.mega, mode="markers",
                           marker=dict(color=cores, size=9, line=dict(color="white", width=1.5)),
                           hovertemplate="%{y}<br>Mega: %{x}<extra></extra>"))
    f.add_vline(x=600, line=dict(color=TEXTO2, dash="dot", width=1), annotation_text="nível dos lendários (600)",
                annotation_position="bottom right", annotation_font_color=TEXTO2)
    f.update_yaxes(showticklabels=False, title="", showgrid=False)
    f.update_xaxes(title="Total de atributos", range=[250, 820])
    m = IND["megas"]
    figs.append(("megas", layout(f, "Megaevoluções de criaturas não lendárias",
                                 f"Laranja: {m['nao_especiais_que_viram_elite']} megas que só chegam ao nível "
                                 "dos lendários com a megaevolução", 520)))

    tip = tip.assign(nome=tip.tipo.map(TIPOS_PT))
    destaque = {"steel": LARANJA, "ice": LARANJA, "bug": LARANJA, "dragon": LARANJA}
    f = go.Figure(go.Scatter(
        x=tip.resistencias - tip.fraquezas, y=tip.media_total, mode="markers+text", text=tip.nome,
        textposition=[POS.get(t, "top center") for t in tip.tipo], textfont=dict(size=11, color=TEXTO),
        marker=dict(size=(tip.criaturas / 4).clip(lower=8), color=[destaque.get(t, AZUL) for t in tip.tipo],
                    line=dict(color="white", width=1.5), opacity=0.9),
        customdata=tip[["criaturas", "resistencias", "fraquezas", "pct_especiais"]],
        hovertemplate="%{text}<br>Média do total: %{y:.1f}<br>Criaturas: %{customdata[0]}"
                      "<br>Resistências: %{customdata[1]} · Fraquezas: %{customdata[2]}"
                      "<br>Lendários e míticos: %{customdata[3]:.1f}%<extra></extra>"))
    f.update_xaxes(title="Saldo defensivo (resistências − fraquezas)", zeroline=True, zerolinecolor="#d0d4da")
    f.update_yaxes(title="Total de atributos (média)")
    figs.append(("tipos", layout(f, "Força e saldo defensivo por tipo",
                                 "Tamanho da bolha: número de criaturas do tipo (forma padrão)", 520)))
    return figs


def html(figs, inline):
    ind = IND
    kpis = [("Espécies analisadas", fmt(ind["especies"], 0)),
            ("Inflação de poder (geração 9 vs. 1)", f"+{fmt(ind['inflacao']['g9_vs_g1_pct'])}%"),
            ("Ganho de uma megaevolução", f"+{fmt(ind['megas']['ganho_mediano'], 0)}"),
            ("Elite não lendária com megas", f"{ind['megas']['especies_elite_sem_mega']} → "
                                              f"{ind['megas']['especies_elite_com_mega']}")]
    blocos = []
    for i, (nome, fig) in enumerate(figs):
        js = ("cdn" if not inline else True) if i == 0 else False
        blocos.append(f'<section class="card" id="{nome}">'
                      + fig.to_html(full_html=False, include_plotlyjs=js, config={"displayModeBar": False})
                      + "</section>")
    k = "".join(f'<div class="kpi"><span>{t}</span><b>{v}</b></div>' for t, v in kpis)
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Painel de balanceamento · Pokédex Analytics</title>
<style>
body{{margin:0;background:#f4f5f7;color:{TEXTO};font-family:Inter,"Segoe UI",Arial,sans-serif}}
main{{max-width:1100px;margin:0 auto;padding:28px 20px 40px}}
h1{{font-size:24px;margin:0 0 4px}} p.sub{{color:{TEXTO2};margin:0 0 20px;font-size:14px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-bottom:16px}}
.kpi{{background:white;border-radius:10px;padding:16px 18px;box-shadow:0 1px 2px rgba(0,0,0,.06)}}
.kpi span{{display:block;font-size:13px;color:{TEXTO2}}} .kpi b{{display:block;font-size:24px;margin-top:6px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.card{{background:white;border-radius:10px;padding:14px 16px 6px;box-shadow:0 1px 2px rgba(0,0,0,.06)}}
#geracoes{{grid-column:1/-1}}
@media(max-width:820px){{.grid{{grid-template-columns:1fr}}}}
footer{{color:{TEXTO2};font-size:12px;margin-top:18px}}
</style></head><body><main>
<h1>Balanceamento competitivo · 9 gerações</h1>
<p class="sub">{fmt(ind['criaturas_total'], 0)} criaturas e formas da PokeAPI · pipeline medalhão em PySpark</p>
<div class="kpis">{k}</div>
<div class="grid">{''.join(blocos)}</div>
<footer>Gerado por src/gerar_painel.py · Marcelo Vitor · dados da PokeAPI (BSD-3)</footer>
</main></body></html>"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--inline", action="store_true")
    a = ap.parse_args()
    SAIDA.parent.mkdir(exist_ok=True)
    SAIDA.write_text(html(graficos(), a.inline), encoding="utf-8")
    print(SAIDA)
