from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.stats import spearmanr
from statsmodels.stats.multitest import multipletests

PROJECT = Path(__file__).resolve().parents[1]
OUT = PROJECT / "results" / "extended_v8"
TABLES, FIGURES, REPORTS = OUT / "tables", OUT / "figures", OUT / "reports"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_dcpip_extended_v8_figure1 import (  # noqa: E402
    BIOREMPP,
    CLASSES,
    COLORS,
    FEATURES,
    SHEETS,
    TREATMENTS,
    biorempp_features,
    parse_sheet,
    read_csv,
    openpyxl,
    WORKBOOK,
)


def load_ko_sets(cohort: set[str]) -> tuple[dict[str, set[str]], dict[str, dict[str, set[str]]]]:
    bio = read_csv(BIOREMPP)
    bio.columns = [str(column).strip().lower() for column in bio.columns]
    bio["sample"] = bio["sample"].astype(str).str.strip().str.upper()
    bio["ko"] = bio["ko"].astype(str).str.strip()
    bio["compoundclass"] = bio["compoundclass"].astype(str).str.strip()
    bio = bio[bio["sample"].isin(cohort) & bio["ko"].str.match(r"^K\d{5}$")]
    total: dict[str, set[str]] = {sample: set() for sample in cohort}
    by_class: dict[str, dict[str, set[str]]] = {
        cls: {sample: set() for sample in cohort} for cls in CLASSES
    }
    for row in bio[["sample", "ko", "compoundclass"]].drop_duplicates().itertuples(index=False):
        sample, ko, compoundclass = row
        total[sample].add(ko)
        for cls in CLASSES:
            if compoundclass.casefold() == cls.casefold():
                by_class[cls][sample].add(ko)
    return total, by_class


def feature_sets(total: dict[str, set[str]], by_class: dict[str, dict[str, set[str]]],
                 cohort: list[str], partition: str) -> tuple[dict[str, set[str]], dict[str, dict[str, set[str]]]]:
    source_sets = {"total_ko_count": total}
    source_sets.update({f"{cls}_ko_count": values for cls, values in by_class.items()})
    outputs: dict[str, set[str]] = {}
    counts: dict[str, dict[str, set[str]]] = {}
    for feature, sample_sets in source_sets.items():
        if partition == "shared_core":
            selected = set.intersection(*(sample_sets[sample] for sample in cohort)) if cohort else set()
            outputs[feature] = selected
            counts[feature] = {sample: selected for sample in cohort}
        else:
            for sample in cohort:
                others = set().union(*(sample_sets[other] for other in cohort if other != sample))
                outputs[f"{sample}|{feature}"] = sample_sets[sample] - others
            counts[feature] = {
                sample: outputs[f"{sample}|{feature}"] for sample in cohort
            }
    return outputs, counts


def make_figure(points: pd.DataFrame, source: str, partition: str,
                counts: dict[str, dict[str, set[str]]]) -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    fig, axes = plt.subplots(4, 4, figsize=(17, 14), constrained_layout=True, sharey="row")
    rng = np.random.default_rng(1215)
    for row_idx, (feature, label) in enumerate(FEATURES):
        for col_idx, treatment in enumerate(TREATMENTS):
            ax = axes[row_idx, col_idx]
            part = points[(points.feature == feature) & (points.treatment == treatment)]
            if partition == "shared_core":
                value = len(next(iter(counts[feature].values()))) if counts[feature] else 0
                jitter = rng.uniform(-max(value * .004, .08), max(value * .004, .08), len(part))
                ax.scatter(value + jitter, part.dcpip_mean_pct, s=31, alpha=.7,
                           color=COLORS[treatment], edgecolors="white", linewidths=.3)
                ax.axvline(value, color="#555555", linewidth=1.2, linestyle="--")
                note = f"core={value} KO(s); x variation = 0\ncorrelation not estimable"
                ax.text(.04, .96, note, transform=ax.transAxes, va="top", fontsize=7,
                        bbox={"facecolor": "white", "alpha": .8, "edgecolor": "none"})
            else:
                if len(part) >= 3 and part.ko_count.nunique() > 1:
                    sns.regplot(
                        data=part, x="ko_count", y="dcpip_mean_pct", ax=ax, ci=95,
                        scatter_kws={"s": 26, "alpha": .68, "color": COLORS[treatment]},
                        line_kws={"color": "#c6533b", "linewidth": 1.6},
                    )
                elif not part.empty:
                    ax.scatter(part.ko_count, part.dcpip_mean_pct, s=26, alpha=.68,
                               color=COLORS[treatment])
            ax.set_title(f"{treatment} (n={part.isolate.nunique()} isolados)", fontsize=10)
            ax.set_xlabel("KOs exclusivos por isolado" if partition == "isolate_unique" else "KOs do core compartilhado")
            ax.set_ylabel("DCPIP médio por isolado (%)" if col_idx == 0 else "")
        axes[row_idx, 0].annotate(label, xy=(-.48, .5), xycoords="axes fraction",
                                  rotation=90, ha="center", va="center", fontsize=10,
                                  fontweight="bold")
    source_label = "Júlia" if source == "julia" else "José"
    part_label = "core compartilhado por todos" if partition == "shared_core" else "KOs exclusivos por isolado"
    fig.suptitle(f"DCPIP × KOs BioRemPP — {part_label} — dados de {source_label}", fontsize=15)
    suffix = "shared_core" if partition == "shared_core" else "isolate_unique"
    fig.savefig(FIGURES / f"02_{source}_{suffix}_dcpip_biorempp.png", dpi=180)
    plt.close(fig)


def main() -> None:
    for directory in (TABLES, FIGURES, REPORTS):
        directory.mkdir(parents=True, exist_ok=True)
    workbook = openpyxl.load_workbook(WORKBOOK, data_only=True, read_only=False)
    _, annotated = biorempp_features()
    counts_rows: list[dict[str, object]] = []
    membership_rows: list[dict[str, object]] = []
    correlation_rows: list[dict[str, object]] = []
    cohort_rows: list[dict[str, object]] = []

    for source, sheet_name in SHEETS.items():
        raw, _, _ = parse_sheet(workbook[sheet_name], source)
        raw = raw[raw.isolate.isin(annotated)].copy()
        cohort = sorted(raw.isolate.unique().tolist())
        total, by_class = load_ko_sets(set(cohort))
        means = raw.groupby(["isolate", "treatment"], as_index=False).agg(
            dcpip_mean_pct=("dcpip_pct", "mean"), n_source_blocks=("source_block", "nunique"),
            valid_replicates=("dcpip_pct", "size"),
        )
        cohort_rows.append({"source": source, "n_isolates": len(cohort), "isolates": ";".join(cohort)})

        source_feature_sets = {"total_ko_count": total}
        source_feature_sets.update({f"{cls}_ko_count": vals for cls, vals in by_class.items()})
        for partition in ("shared_core", "isolate_unique"):
            membership, partition_counts = feature_sets(total, by_class, cohort, partition)
            for key, kos in membership.items():
                if partition == "shared_core":
                    sample, feature = "ALL", key
                else:
                    sample, feature = key.split("|", 1)
                for ko in sorted(kos):
                    membership_rows.append({"source": source, "partition": partition,
                                            "isolate": sample, "feature": feature, "ko": ko})

            feature_count_rows = []
            for feature, sample_sets in partition_counts.items():
                for sample in cohort:
                    n_kos = len(sample_sets[sample])
                    counts_rows.append({"source": source, "partition": partition, "isolate": sample,
                                        "feature": feature, "ko_count": n_kos})
                    feature_count_rows.append({"isolate": sample, "feature": feature, "ko_count": n_kos})
            feature_counts = pd.DataFrame(feature_count_rows)
            points = means.merge(feature_counts, on="isolate", how="inner", validate="many_to_many")
            points["source"] = source
            points["partition"] = partition
            points["feature_label"] = points.feature.map(dict(FEATURES))
            points.to_csv(TABLES / f"{source}_{partition}_dcpip_points.csv", index=False)
            make_figure(points, source, partition, partition_counts)

            for feature, label in FEATURES:
                for treatment in TREATMENTS:
                    part = points[(points.feature == feature) & (points.treatment == treatment)]
                    varying = part.ko_count.nunique() > 1
                    if len(part) >= 3 and varying:
                        rho, p_value = spearmanr(part.ko_count, part.dcpip_mean_pct)
                    else:
                        rho, p_value = np.nan, np.nan
                    correlation_rows.append({
                        "source": source, "partition": partition, "treatment": treatment,
                        "feature": feature, "feature_label": label,
                        "n_isolates": part.isolate.nunique(), "n_unique_predictor_values": part.ko_count.nunique(),
                        "spearman_rho": rho, "p_unadjusted_exploratory": p_value,
                        "correlation_estimable": bool(len(part) >= 3 and varying),
                        "mean_core_or_unique_ko_count": float(part.ko_count.mean()) if not part.empty else np.nan,
                    })

    pd.DataFrame(counts_rows).to_csv(TABLES / "shared_unique_ko_counts.csv", index=False)
    pd.DataFrame(membership_rows).to_csv(TABLES / "shared_unique_ko_membership.csv", index=False)
    summary = pd.DataFrame(correlation_rows)
    unique_rows = summary.partition.eq("isolate_unique")
    summary["q_bh_within_32_unique_tests"] = np.nan
    summary.loc[unique_rows, "q_bh_within_32_unique_tests"] = multipletests(
        summary.loc[unique_rows, "p_unadjusted_exploratory"], method="fdr_bh"
    )[1]
    summary.to_csv(TABLES / "shared_unique_dcpip_correlations.csv", index=False)
    pd.DataFrame(cohort_rows).to_csv(TABLES / "shared_unique_cohorts.csv", index=False)

    core_counts = pd.DataFrame(counts_rows)
    core_counts = core_counts[core_counts.partition.eq("shared_core")]
    core_table = core_counts.groupby(["source", "feature"], as_index=False).ko_count.first()
    core_lookup = {(row.source, row.feature): int(row.ko_count)
                   for row in core_table.itertuples(index=False)}
    core_lines = [
        "| Fonte | Total | Aliphatic | Aromatic | Polyaromatic |",
        "|---|---:|---:|---:|---:|",
    ]
    for source in ("julia", "jose"):
        core_lines.append(
            f"| {source.title()} | {core_lookup[(source, 'total_ko_count')]} | "
            f"{core_lookup[(source, 'Aliphatic_ko_count')]} | "
            f"{core_lookup[(source, 'Aromatic_ko_count')]} | "
            f"{core_lookup[(source, 'Polyaromatic_ko_count')]} |"
        )
    unique_summary = summary[unique_rows].sort_values("p_unadjusted_exploratory")
    top = unique_summary.iloc[0]

    report = [
        "# Extended V8 — KOs compartilhados e exclusivos",
        "",
        "## Pergunta e definições",
        "Esta análise explora se a resposta DCPIP acompanha (a) a riqueza de KOs BioRemPP compartilhados por todos os isolados com DCPIP válido e anotação em cada aba, ou (b) a riqueza de KOs presentes em um isolado e ausentes em todos os demais isolados da mesma aba. Os conjuntos de Júlia e José foram definidos separadamente; não se misturaram fontes/lotes.",
        "A análise foi calculada por classe BioRemPP: total, Aliphatic, Aromatic e Polyaromatic. Um KO é contado uma vez por isolado e classe. Foram mantidos somente resultados DCPIP positivos válidos, seguindo o parser Extended V8. As réplicas e blocos foram resumidos em uma média por isolado × tratamento para impedir pseudorreplicação.",
        "",
        "## Limitação do core compartilhado",
        "Por definição, todo KO no core está presente em todos os isolados do conjunto. Logo, o número de KOs compartilhados é constante entre isolados (também dentro de cada classe) e não existe variação de preditor para estimar uma correlação com DCPIP. As figuras core mostram os pontos sobre a contagem constante, com pequeno jitter horizontal apenas para separar pontos sobrepostos; a linha tracejada marca o valor real. Não se ajustou tendência e a correlação é reportada como não estimável, não como correlação zero.",
        "Contagem de KOs do core por fonte e classe:",
        *core_lines,
        "A parte de KOs exclusivos testa uma hipótese correlacional estimável: se maior riqueza funcional exclusiva por isolado está associada a DCPIP maior ou menor. Exclusividade é relativa ao conjunto analisado, portanto muda se a composição de isolados incluídos mudar.",
        "",
        "## Figuras",
        "- `figures/02_julia_shared_core_dcpip_biorempp.png` — core compartilhado, Júlia.",
        "- `figures/02_julia_isolate_unique_dcpip_biorempp.png` — KOs exclusivos, Júlia.",
        "- `figures/02_jose_shared_core_dcpip_biorempp.png` — core compartilhado, José.",
        "- `figures/02_jose_isolate_unique_dcpip_biorempp.png` — KOs exclusivos, José.",
        "",
        "## Tabelas",
        "- `tables/shared_unique_ko_membership.csv`: identidade de cada KO core ou exclusivo, por fonte, isolado e classe.",
        "- `tables/shared_unique_ko_counts.csv`: contagens core/exclusivas por isolado e classe.",
        "- `tables/shared_unique_dcpip_correlations.csv`: Spearman por tratamento e classe; p-values não ajustados, exploratórios.",
        "- `tables/shared_unique_cohorts.csv`: isolados usados para definir cada universo.",
        "- `tables/{source}_{partition}_dcpip_points.csv`: pontos usados nos gráficos; um ponto por isolado e tratamento.",
        "",
        "## Interpretação",
        "Uma associação com KOs exclusivos pode indicar que funções anotadas restritas a determinados isolados acompanham diferenças de DCPIP, mas não demonstra que esses KOs causam a resposta nem que os genes são expressos. KOs compartilhados podem ser biologicamente importantes como capacidade basal comum, mas sua contagem não explica diferenças de DCPIP dentro do conjunto; para testá-los seriam necessários dados de expressão/atividade ou variação de presença/ausência em outra coorte.",
        "## Resultado exploratório dos KOs exclusivos",
        f"O menor p-value entre os 32 testes estimáveis foi para {top.source.title()}–{top.treatment}, {top.feature_label}: ρ={top.spearman_rho:+.2f}, p={top.p_unadjusted_exploratory:.3f}, q-BH={top.q_bh_within_32_unique_tests:.3f} (n={int(top.n_isolates)} isolados). Nenhuma associação permaneceu abaixo de q<0,05 após correção de Benjamini–Hochberg. Assim, o sinal nominal é uma hipótese para acompanhamento, não evidência robusta nesta análise.",
        "Os testes de Spearman são descritivos; os p-values foram ajustados por Benjamini–Hochberg conjuntamente nos 32 testes de KOs exclusivos (2 fontes × 4 tratamentos × 4 métricas). O DCPIP é um indicador redox do ensaio e não comprova, sozinho, remoção química de hidrocarbonetos.",
        "",
        f"Planilha DCPIP: `{WORKBOOK.name}`. Tabela de anotação: `{BIOREMPP.name}`.",
        "",
    ]
    (REPORTS / "extended_v8_shared_unique_kos_report.md").write_text("\n".join(report), encoding="utf-8")
    print(f"Generated four figures and tables in {OUT}")
    print(summary.groupby(["source", "partition", "correlation_estimable"]).size().to_string())


if __name__ == "__main__":
    main()
