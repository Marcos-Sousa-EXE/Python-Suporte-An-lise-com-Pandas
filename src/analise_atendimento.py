"""
Análise de Atendimento Pós-venda (SAC) com Pandas.

Inspirado na rotina de atendimento e pós-venda no varejo: trocas, entregas
atrasadas, produtos com defeito e estornos. O script lê os chamados de um mês,
calcula os indicadores que a liderança de um SAC acompanha e gera gráficos.

Indicadores calculados:
- Tempo médio de resolução (TMR)
- % de chamados resolvidos dentro do SLA (padrão: 24 horas)
- CSAT: % de clientes satisfeitos (nota 4 ou 5)
- Taxa de reabertura
- Ranking por categoria, canal e agente

Uso:
    python src/analise_atendimento.py
    python src/analise_atendimento.py --sla 48
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # gera as imagens sem precisar abrir janela
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

PASTA_PROJETO = Path(__file__).resolve().parent.parent
PASTA_IMAGENS = PASTA_PROJETO / "imagens"


# ---------------------------------------------------------------------------
# 1. Leitura e preparação
# ---------------------------------------------------------------------------

def carregar_chamados(caminho: Path) -> pd.DataFrame:
    df = pd.read_csv(caminho, parse_dates=["data_abertura"])
    df["satisfeito"] = df["nota_satisfacao"] >= 4
    return df


# ---------------------------------------------------------------------------
# 2. Indicadores
# ---------------------------------------------------------------------------

def indicadores_gerais(df: pd.DataFrame, sla_horas: float) -> dict:
    finalizados = df[df["status"] != "Em andamento"]
    avaliados = df.dropna(subset=["nota_satisfacao"])
    return {
        "Total de chamados": len(df),
        "Em andamento": int((df["status"] == "Em andamento").sum()),
        "Tempo médio de resolução (h)": round(finalizados["tempo_resolucao_horas"].mean(), 1),
        f"Resolvidos dentro do SLA de {sla_horas:g}h": f"{(finalizados['tempo_resolucao_horas'] <= sla_horas).mean():.1%}",
        "CSAT (notas 4 e 5)": f"{avaliados['satisfeito'].mean():.1%}",
        "Nota média": round(avaliados["nota_satisfacao"].mean(), 2),
        "Taxa de reabertura": f"{(df['status'] == 'Reaberto').mean():.1%}",
    }


def resumo_por(df: pd.DataFrame, coluna: str, sla_horas: float) -> pd.DataFrame:
    """Agrupa os chamados por uma coluna (categoria, canal, agente...)."""
    finalizados = df[df["status"] != "Em andamento"].copy()
    finalizados["no_sla"] = finalizados["tempo_resolucao_horas"] <= sla_horas

    tabela = finalizados.groupby(coluna).agg(
        chamados=("id_chamado", "count"),
        tmr_horas=("tempo_resolucao_horas", "mean"),
        pct_sla=("no_sla", "mean"),
        nota_media=("nota_satisfacao", "mean"),
        csat=("satisfeito", "mean"),
    )
    tabela["tmr_horas"] = tabela["tmr_horas"].round(1)
    tabela["nota_media"] = tabela["nota_media"].round(2)
    tabela["pct_sla"] = (tabela["pct_sla"] * 100).round(1)
    tabela["csat"] = (tabela["csat"] * 100).round(1)
    return tabela.sort_values("chamados", ascending=False)


# ---------------------------------------------------------------------------
# 3. Gráficos
# ---------------------------------------------------------------------------

def grafico_categorias(por_categoria: pd.DataFrame, sla_horas: float):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    dados = por_categoria.reset_index()

    sns.barplot(data=dados, y="categoria", x="chamados", hue="categoria",
                palette="viridis", legend=False, ax=axes[0])
    axes[0].set_title("Volume de chamados por categoria")
    axes[0].set_xlabel("Chamados")
    axes[0].set_ylabel("")

    dados = dados.sort_values("tmr_horas", ascending=False)
    sns.barplot(data=dados, y="categoria", x="tmr_horas", hue="categoria",
                palette="rocket", legend=False, ax=axes[1])
    axes[1].axvline(sla_horas, color="red", linestyle="--", label=f"SLA ({sla_horas:g}h)")
    axes[1].set_title("Tempo médio de resolução por categoria")
    axes[1].set_xlabel("Horas")
    axes[1].set_ylabel("")
    axes[1].legend()

    fig.tight_layout()
    fig.savefig(PASTA_IMAGENS / "categorias.png", dpi=120)
    plt.close(fig)


def grafico_agentes(por_agente: pd.DataFrame):
    dados = por_agente.reset_index()
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.scatterplot(data=dados, x="tmr_horas", y="nota_media", size="chamados",
                    sizes=(150, 600), hue="agente", palette="deep", legend=False, ax=ax)
    for _, linha in dados.iterrows():
        ax.annotate(linha["agente"], (linha["tmr_horas"], linha["nota_media"]),
                    textcoords="offset points", xytext=(0, 12), ha="center")
    ax.set_title("Agentes: tempo de resolução x satisfação\n(tamanho = volume de chamados)")
    ax.set_xlabel("Tempo médio de resolução (h) — quanto menor, melhor")
    ax.set_ylabel("Nota média — quanto maior, melhor")
    ax.margins(0.2)
    fig.tight_layout()
    fig.savefig(PASTA_IMAGENS / "agentes.png", dpi=120)
    plt.close(fig)


def grafico_evolucao(df: pd.DataFrame):
    diario = df.set_index("data_abertura").resample("W")["id_chamado"].count()
    fig, ax = plt.subplots(figsize=(9, 4))
    diario.plot(ax=ax, marker="o")
    ax.set_title("Chamados abertos por semana")
    ax.set_xlabel("")
    ax.set_ylabel("Chamados")
    fig.tight_layout()
    fig.savefig(PASTA_IMAGENS / "evolucao_semanal.png", dpi=120)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 4. Execução
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Análise de chamados de pós-venda.")
    parser.add_argument("--arquivo", default=PASTA_PROJETO / "dados" / "chamados_pos_venda.csv")
    parser.add_argument("--sla", type=float, default=24, help="SLA de resolução em horas (padrão: 24)")
    args = parser.parse_args()

    sns.set_theme(style="whitegrid")
    PASTA_IMAGENS.mkdir(exist_ok=True)

    df = carregar_chamados(Path(args.arquivo))

    print("=== Indicadores gerais ===")
    for nome, valor in indicadores_gerais(df, args.sla).items():
        print(f"{nome:.<40} {valor}")

    por_categoria = resumo_por(df, "categoria", args.sla)
    por_canal = resumo_por(df, "canal", args.sla)
    por_agente = resumo_por(df, "agente", args.sla)

    print("\n=== Por categoria ===")
    print(por_categoria.to_string())
    print("\n=== Por canal ===")
    print(por_canal.to_string())
    print("\n=== Por agente ===")
    print(por_agente.sort_values("nota_media", ascending=False).to_string())

    # Principal ofensor: categoria com mais chamados fora do SLA
    pior = por_categoria.sort_values("pct_sla").index[0]
    print(f"\n>> Ponto de atenção: '{pior}' tem o menor % de chamados resolvidos no SLA "
          f"({por_categoria.loc[pior, 'pct_sla']}%).")

    grafico_categorias(por_categoria, args.sla)
    grafico_agentes(por_agente)
    grafico_evolucao(df)
    print(f"\nGráficos salvos em: {PASTA_IMAGENS}")


if __name__ == "__main__":
    main()
