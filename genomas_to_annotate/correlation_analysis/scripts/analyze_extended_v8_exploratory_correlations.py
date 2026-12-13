from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.stats import pearsonr, spearmanr


PROJECT = Path(__file__).resolve().parents[1]
OUT = PROJECT / "results" / "extended_v8"
TABLES, FIGURES, REPORTS = OUT / "tables", OUT / "figures", OUT / "reports"
FEATURE_LABELS = {
    "total_ko_count": "Total BioRemPP KOs",
    "Aliphatic_ko_count": "Aliphatic",
    "Aromatic_ko_count": "Aromatic",
    "Polyaromatic_ko_count": "Polyaromatic",
}
TREATMENTS = ["PL1", "PL2", "PP1", "PP2"]
SOURCES = ["julia", "jose"]
SEED = 20261015
BOOTSTRAPS = 1200


def bh_adjust(values: list[float]) -> np.ndarray:
    p = np.asarray(values, dtype=float)
    out = np.full(p.shape, np.nan)
    valid = np.isfinite(p)
    if not valid.any():
        return out
    indices = np.flatnonzero(valid)
    order = indices[np.argsort(p[valid])]
    ranked = p[order] * len(order) / np.arange(1, len(order) + 1)
    out[order] = np.minimum.accumulate(ranked[::-1])[::-1].clip(0, 1)
    return out


def rho_ci(x: np.ndarray, y: np.ndarray, rng: np.random.Generator) -> tuple[float, float]:
    n = len(x)
    if n < 4:
        return np.nan, np.nan
    values = []
    for _ in range(BOOTSTRAPS):
        idx = rng.integers(0, n, n)
        if np.unique(x[idx]).size > 1 and np.unique(y[idx]).size > 1:
            values.append(spearmanr(x[idx], y[idx]).statistic)
    if len(values) < 30:
        return np.nan, np.nan
    return tuple(np.quantile(values, [0.025, 0.975]).tolist())


def corr_record(group: pd.DataFrame, source: str, treatment: str, feature: str,
                rng: np.random.Generator, level: str) -> dict[str, object]:
    clean = group[["isolate", "ko_count", "dcpip_mean_pct"]].dropna()
    x, y = clean.ko_count.to_numpy(float), clean.dcpip_mean_pct.to_numpy(float)
    rho, p_rho = spearmanr(x, y) if len(clean) >= 3 and np.unique(x).size > 1 else (np.nan, np.nan)
    r, p_r = pearsonr(x, y) if len(clean) >= 3 and np.unique(x).size > 1 else (np.nan, np.nan)
    loo = []
    if len(clean) >= 5:
        for idx in range(len(clean)):
            keep = np.arange(len(clean)) != idx
            if np.unique(x[keep]).size > 1 and np.unique(y[keep]).size > 1:
                loo.append(spearmanr(x[keep], y[keep]).statistic)
    ci_low, ci_high = rho_ci(x, y, rng) if level == "isolate_aggregated" else (np.nan, np.nan)
    return {
        "source": source, "treatment": treatment, "feature": feature,
        "feature_label": FEATURE_LABELS[feature], "analysis_level": level,
        "n_isolates": int(clean.isolate.nunique()), "spearman_rho": rho,
        "spearman_p_unadjusted": p_rho, "spearman_ci95_low_bootstrap": ci_low,
        "spearman_ci95_high_bootstrap": ci_high, "pearson_r": r,
        "pearson_p_unadjusted": p_r, "leave_one_isolate_out_rho_min": min(loo) if loo else np.nan,
        "leave_one_isolate_out_rho_max": max(loo) if loo else np.nan,
        "leave_one_isolate_out_sign_changes": bool(min(loo) < 0 < max(loo)) if loo else None,
        "isolates": ";".join(sorted(clean.isolate.unique())),
    }


def main() -> None:
    rng = np.random.default_rng(SEED)
    observations = []
    block_rows = []
    feature_rows = []

    for source in SOURCES:
        data = pd.read_csv(TABLES / f"{source}_figure1_scatter_points.csv")
        # Keep the repeated blocks for block diagnostics, but use one value per isolate
        # and treatment for the primary correlation summary.
        for feature in FEATURE_LABELS:
            subset = data[data.feature == feature]
            for treatment in TREATMENTS:
                group = subset[subset.treatment == treatment]
                record = corr_record(group, source, treatment, feature, rng, "isolate_block")
                observations.append(record)
                for block, block_data in group.groupby("source_block"):
                    block_record = corr_record(block_data, source, treatment, feature, rng, "source_block")
                    block_record["source_block"] = block
                    block_rows.append(block_record)

        isolate_level = data.groupby(
            ["source", "isolate", "treatment", "feature", "feature_label"], as_index=False
        ).agg(dcpip_mean_pct=("dcpip_mean_pct", "mean"), ko_count=("ko_count", "first"),
              n_source_blocks=("source_block", "nunique"))
        for feature in FEATURE_LABELS:
            for treatment in TREATMENTS:
                group = isolate_level[(isolate_level.feature == feature) &
                                      (isolate_level.treatment == treatment)]
                observations.append(corr_record(group, source, treatment, feature, rng, "isolate_aggregated"))

        # Functional class richness can track total annotated KO richness; these
        # correlations assess whether class-level trends are likely just genome-wide.
        count_columns = ["total_ko_count", "Aliphatic_ko_count", "Aromatic_ko_count", "Polyaromatic_ko_count"]
        unique_isolates = data.drop_duplicates(["isolate", "feature"]).pivot(
            index="isolate", columns="feature", values="ko_count"
        ).reindex(columns=count_columns)
        for left_idx, left in enumerate(count_columns):
            for right in count_columns[left_idx + 1:]:
                rho, pval = spearmanr(unique_isolates[left], unique_isolates[right])
                feature_rows.append({"source": source, "feature_a": left, "feature_b": right,
                                     "n_isolates": len(unique_isolates), "spearman_rho": rho,
                                     "spearman_p_unadjusted": pval})

    summary = pd.DataFrame(observations)
    primary = summary[summary.analysis_level == "isolate_aggregated"].copy().reset_index(drop=True)
    primary["spearman_q_bh_32_tests"] = bh_adjust(primary.spearman_p_unadjusted.tolist())
    primary["pearson_q_bh_32_tests"] = bh_adjust(primary.pearson_p_unadjusted.tolist())
    summary = summary.merge(
        primary[["source", "treatment", "feature", "spearman_q_bh_32_tests", "pearson_q_bh_32_tests"]],
        on=["source", "treatment", "feature"], how="left",
    )
    summary.to_csv(TABLES / "correlation_sensitivity_summary.csv", index=False)
    pd.DataFrame(block_rows).to_csv(TABLES / "correlation_by_source_block.csv", index=False)
    pd.DataFrame(feature_rows).to_csv(TABLES / "ko_richness_collinearity.csv", index=False)
    primary = summary[summary.analysis_level == "isolate_aggregated"].copy()

    # A compact heatmap makes treatment-specific direction and magnitude comparable.
    matrix = primary.pivot(index=["source", "feature_label"], columns="treatment", values="spearman_rho")
    matrix = matrix.reindex(pd.MultiIndex.from_product(
        [SOURCES, list(FEATURE_LABELS.values())], names=["source", "feature_label"]
    )).reindex(columns=TREATMENTS)
    sns.set_theme(style="white", context="notebook")
    fig, axes = plt.subplots(1, 2, figsize=(12, 7), constrained_layout=True, sharey=True)
    for ax, source in zip(axes, SOURCES):
        sub = matrix.loc[source]
        sns.heatmap(sub, vmin=-1, vmax=1, center=0, cmap="vlag", annot=True, fmt=".2f",
                    linewidths=.5, linecolor="white", cbar=ax is axes[-1],
                    cbar_kws={"label": "Spearman ρ"} if ax is axes[-1] else None, ax=ax)
        ax.set_title("Júlia" if source == "julia" else "José")
        ax.set_xlabel("Tratamento")
        ax.set_ylabel("Classe / contagem KO" if source == "julia" else "")
    fig.suptitle("Associações após agregar blocos por isolado (n independente = isolados)")
    fig.savefig(FIGURES / "02_isolate_level_spearman_heatmap.png", dpi=180)
    plt.close(fig)

    # Forest plot of bootstrap CIs for the isolate-level Spearman coefficients.
    fig, axes = plt.subplots(1, 2, figsize=(13, 8), sharex=True, constrained_layout=True)
    for ax, source in zip(axes, SOURCES):
        part = primary[primary.source == source].copy()
        part["label"] = part.feature_label + " · " + part.treatment
        part = part.sort_values(["feature", "treatment"], ascending=[False, True]).reset_index(drop=True)
        y = np.arange(len(part))
        ax.errorbar(part.spearman_rho, y,
                    xerr=[part.spearman_rho - part.spearman_ci95_low_bootstrap,
                          part.spearman_ci95_high_bootstrap - part.spearman_rho],
                    fmt="o", color="#237c72", ecolor="#777", capsize=2, markersize=4)
        ax.axvline(0, color="#333", linewidth=1)
        ax.set_yticks(y, part.label, fontsize=8)
        ax.set_title("Júlia" if source == "julia" else "José")
        ax.set_xlabel("Spearman ρ e IC95% bootstrap por isolado")
    fig.suptitle("Incerteza das associações após colapsar repetições por isolado")
    fig.savefig(FIGURES / "03_isolate_level_spearman_forest.png", dpi=180)
    plt.close(fig)

    # Report concise, reproducible numerical summaries.
    lines = [
        "# Extended V8 — avaliação das associações DCPIP × KOs BioRemPP",
        "",
        "## Pergunta e interpretação",
        "As figuras iniciais sugerem inclinações positivas em alguns painéis, mas as repetições da mesma linhagem aparecem como pontos distintos. Para evitar pseudorreplicação, a análise principal abaixo agrega primeiro os blocos para obter uma média DCPIP por isolado e tratamento; cada isolado passa a contribuir no máximo uma vez por painel. A direção positiva significa associação entre mais KOs anotados e DCPIP maior, não causalidade nem prova de degradação química.",
        "",
        "## Resultados principais",
        "As correlações de Spearman abaixo são calculadas com isolados como unidades independentes. ICs são percentis de bootstrap sobre isolados. Os q-values BH corrigem os 32 testes (2 fontes × 4 tratamentos × 4 medidas); os testes permanecem exploratórios.",
        "",
        "| Fonte | Tratamento | Medida | n | ρ Spearman (IC95% bootstrap) | p bruto | q BH | Leave-one-out ρ |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    ordered = primary.sort_values(["source", "feature", "treatment"])
    for row in ordered.itertuples(index=False):
        rho = f"{row.spearman_rho:+.2f} ({row.spearman_ci95_low_bootstrap:+.2f}, {row.spearman_ci95_high_bootstrap:+.2f})"
        loo = f"[{row.leave_one_isolate_out_rho_min:+.2f}, {row.leave_one_isolate_out_rho_max:+.2f}]"
        lines.append(f"| {row.source.title()} | {row.treatment} | {row.feature_label} | {row.n_isolates} | {rho} | {row.spearman_p_unadjusted:.3f} | {row.spearman_q_bh_32_tests:.3f} | {loo} |")

    lines += [
        "",
        "## Sinais positivos",
        "Na aba Júlia, após agregar blocos por isolado, as associações positivas mais consistentes em magnitude foram Aliphatic em PL1 (ρ=+0,24; n=35), Aliphatic em PP1 (+0,16; n=35) e Aromatic em PL1 (+0,16; n=35). Aliphatic também foi positivo, mas pequeno, em PL2 (+0,11). Os intervalos bootstrap e os testes ajustados devem ser consultados na tabela: esses efeitos não constituem evidência confirmatória. Em PP2, as quatro medidas mostram direção negativa, com a associação mais marcada para KOs totais (ρ=−0,34; n=33).",
        "Na aba Júlia, o sinal positivo para Aliphatic em PL1 e PP1 não muda ao retirar um isolado por vez (leave-one-out ρ=+0,17 a +0,32 e +0,08 a +0,24, respectivamente). Isso sugere que o sinal não depende de um único ponto, mas os ICs bootstrap ainda incluem zero e a magnitude é modesta. A direção também é positiva em 3/3 blocos para Aliphatic-PL2 e para Aromatic em PL1/PL2/PP1; contudo, esses efeitos são fracos após agregar por isolado. Em PP2, todas as quatro medidas são negativas.",
        "Na aba José, não há associação positiva relevante depois de agregar os blocos por isolado. Os quatro coeficientes PP1 são positivos, mas pequenos ou incertos (ρ entre +0,04 e +0,18; todos os ICs incluem zero). Em 3/3 blocos, KOs totais e Aliphatic/Aromatic têm direção negativa em PL1 e PL2; Polyaromatic em PP2 também é negativo nos três blocos. As tendências positivas aparentes devem, portanto, ser tratadas como hipóteses específicas de Júlia, sobretudo Aliphatic sob PL1/PP1, não como padrão replicado entre as duas abas.",
        "",
        "## Associação negativa e heterogeneidade",
        "A direção geral é predominantemente nula ou negativa, não uma relação universal de que maior riqueza de KOs aumente DCPIP: 22 dos 32 coeficientes por isolado são negativos e 10 positivos. Em José, KOs totais se associam negativamente a PL1 (ρ=−0,44; n=23) e Aliphatic também em PL1 (−0,46; n=23); Polyaromatic em PP2 é −0,49 (n=23). Esses três sinais mantêm direção negativa no leave-one-out, e seus ICs bootstrap não incluem zero, mas os q-values são 0,390; portanto, nenhum resultado sobrevive à correção dos 32 testes. Em Júlia, KOs totais em PP2 são −0,34, enquanto os efeitos totais em PL1/PL2/PP1 são fracos. Nenhuma das 32 associações atinge q<0,05.",
        "As diferenças entre abas, tratamentos e classes apontam para heterogeneidade experimental e biológica. Riqueza total pode refletir tamanho/abrangência da anotação, táxon ou características de crescimento; a contagem de KOs por classe não mede expressão, atividade enzimática nem fluxo de degradação. Um sinal negativo pode surgir de composição taxonômica, outliers, inibição/baixa biomassa, química do petróleo ou desenho do ensaio, além de acaso amostral.",
        "",
        "## Avaliações de sensibilidade",
        "1. `correlation_sensitivity_summary.csv` compara correlações calculadas tratando cada ponto isolado-bloco como observação (reprodução descritiva das figuras) com as correlações após agregar blocos por isolado. Diferenças entre essas estimativas quantificam o efeito de repetição/pseudorreplicação.",
        "2. O intervalo leave-one-isolate-out mostra a faixa de ρ ao retirar um isolado por vez. Se inclui valores de sinais opostos, a direção depende de pelo menos uma linhagem e deve ser considerada instável.",
        "3. `correlation_by_source_block.csv` separa blocos experimentais para verificar consistência de direção. Os tamanhos de cada bloco são menores; usar como diagnóstico, não como testes independentes conclusivos.",
        "4. `ko_richness_collinearity.csv` mede a sobreposição entre riqueza global e riqueza por classe. Classes altamente correlacionadas com total não representam evidência independente; modelos multivariados simultâneos podem ficar colineares.",
        "5. `02_isolate_level_spearman_heatmap.png` resume a direção e magnitude por fonte/tratamento; `03_isolate_level_spearman_forest.png` mostra os coeficientes e ICs bootstrap.",
        "",
        "## Próximas análises prioritárias",
        "- Repetir a correlação com média por isolado e tratamento como análise principal; manter a identificação de bloco e incluir bloco no modelo, com isolado como agrupamento. Evitar contar réplicas técnicas como unidades independentes.",
        "- Fazer análise leave-one-isolate-out e leave-one-genus-out dos sinais de maior magnitude, reportando a faixa de estimativas e a identidade dos isolados influentes.",
        "- Comparar os mesmos isolados entre as abas/fontes quando houver IDs em comum: correlação pareada da resposta DCPIP e concordância de direção KO–DCPIP, além de estimar efeito de fonte/lote. Não assumir que as abas são medições intercambiáveis sem confirmar protocolo e independência dos experimentos.",
        "- Testar primeiro a hipótese focal Aliphatic × PL1/PP1 em Júlia e os sinais negativos de PL1/PP2 em José em dados adicionais, com hipótese e desfecho pré-especificados. Corrigir multiplicidade em qualquer varredura ampliada.",
        "- Ajustar modelos com biomassa/crescimento e controles de lote, se esses dados existirem. Validar degradação por desaparecimento químico de hidrocarbonetos (por exemplo, análise cromatográfica); DCPIP isolado é indicador redox e não prova remoção do substrato.",
        "",
        "## Limitações",
        "BioRemPP representa potencial anotado, não atividade expressa. A contagem de classe é um conjunto de KOs associados no banco, que pode se sobrepor entre classes; ela não é uma contagem de genes exclusivos ou vias completas. DCPIP é um proxy redox, e os ensaios podem variar entre petróleo/origem e execução. Não há ajuste aqui por tamanho/qualidade de genoma, biomassa, lote, táxon ou covariáveis físico-químicas. Os dados disponíveis não permitem separar esses mecanismos.",
        "",
        "## Arquivos",
        "- Dados por isolado/tratamento/bloco: `tables/julia_figure1_scatter_points.csv`, `tables/jose_figure1_scatter_points.csv`.",
        "- Diagnósticos numéricos: `tables/correlation_sensitivity_summary.csv`, `tables/correlation_by_source_block.csv`, `tables/ko_richness_collinearity.csv`.",
        "- Figuras: `figures/02_isolate_level_spearman_heatmap.png`, `figures/03_isolate_level_spearman_forest.png`.",
        "",
    ]
    (REPORTS / "extended_v8_correlation_interpretation.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {REPORTS / 'extended_v8_correlation_interpretation.md'}")
    print(f"Wrote {len(summary)} sensitivity rows and {len(block_rows)} block rows")
    print("Top positive isolate-level effects:")
    print(primary.sort_values("spearman_rho", ascending=False)[
        ["source", "treatment", "feature_label", "n_isolates", "spearman_rho", "spearman_p_unadjusted", "spearman_q_bh_32_tests"]
    ].head(8).to_string(index=False))
    print("Top negative isolate-level effects:")
    print(primary.sort_values("spearman_rho")[[
        "source", "treatment", "feature_label", "n_isolates", "spearman_rho", "spearman_p_unadjusted", "spearman_q_bh_32_tests"
    ]].head(8).to_string(index=False))


if __name__ == "__main__":
    main()
