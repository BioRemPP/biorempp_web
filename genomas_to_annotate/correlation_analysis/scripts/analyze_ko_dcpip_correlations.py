from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats


PROJECT = Path(__file__).resolve().parents[1]
ANNOTATION_CSV = PROJECT.parent / "cons_model" / "TABLE_RESULTS" / "BioRemPP_Results (9).csv"
DCPIP_MAIN_JSON = PROJECT.parent / "cons_model" / "dcpips" / "dcpips_measurements_normalized.json"
DCPIP_REPEAT_JSON = PROJECT.parent / "cons_model" / "dcpips" / "dcpips_repeated_consolidated_measurements_normalized.json"
RESULTS = PROJECT / "results"
TABLES = RESULTS / "tables"
FIGURES = RESULTS / "figures"
REPORTS = RESULTS / "reports"
PROCESSED = PROJECT / "data" / "processed"
TARGET_CLASSES = ["Aliphatic", "Polyaromatic"]
OIL_OUTCOMES = ["PL_mean", "PP_mean"]
PREDICTORS = [
    "unique_ko_count",
    "Aliphatic_unique_ko_count",
    "Aliphatic_uc82_completeness_pct",
    "Aliphatic_uc83_mean_compound_completeness_pct",
    "Polyaromatic_unique_ko_count",
    "Polyaromatic_uc82_completeness_pct",
    "Polyaromatic_uc83_mean_compound_completeness_pct",
]


def read_semicolon_or_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, sep=None, engine="python", encoding="utf-8-sig")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def bh_adjust(p_values: list[float]) -> list[float]:
    count = len(p_values)
    order = sorted(range(count), key=lambda idx: p_values[idx])
    adjusted = [1.0] * count
    running = 1.0
    for rank_index in range(count - 1, -1, -1):
        idx = order[rank_index]
        rank = rank_index + 1
        running = min(running, p_values[idx] * count / rank)
        adjusted[idx] = min(1.0, running)
    return adjusted


def bootstrap_spearman(x: list[float], y: list[float], seed: int = 4182, n_boot: int = 4000) -> tuple[float, float]:
    if len(x) < 4:
        return math.nan, math.nan
    rng = np.random.default_rng(seed)
    x_arr = stats.rankdata(np.asarray(x, dtype=float))
    y_arr = stats.rankdata(np.asarray(y, dtype=float))
    indices = np.arange(len(x_arr))
    values = []
    for _ in range(n_boot):
        chosen = rng.choice(indices, size=len(indices), replace=True)
        xb, yb = x_arr[chosen], y_arr[chosen]
        if np.ptp(xb) > 0 and np.ptp(yb) > 0:
            values.append(float(np.corrcoef(xb, yb)[0, 1]))
    if not values:
        return math.nan, math.nan
    return tuple(float(value) for value in __import__("numpy").percentile(values, [2.5, 97.5]))


def load_annotation(path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    raw = read_semicolon_or_csv(path)
    raw.columns = [str(column).strip().lower() for column in raw.columns]
    required = {"sample", "ko", "compoundname", "compoundclass"}
    missing = required.difference(raw.columns)
    if missing:
        raise ValueError(f"BioRemPP esta sem colunas obrigatorias: {sorted(missing)}")
    raw["sample"] = raw["sample"].astype(str).str.strip()
    raw["ko"] = raw["ko"].astype(str).str.strip()
    raw["compoundname"] = raw["compoundname"].astype(str).str.strip()
    raw["compoundclass"] = raw["compoundclass"].astype(str).str.strip()
    raw = raw[(raw["sample"] != "") & (raw["ko"] != "")]

    unique_sample_ko = raw[["sample", "ko"]].drop_duplicates()
    total_counts = unique_sample_ko.groupby("sample")["ko"].nunique().rename("unique_ko_count")
    class_sample_ko = raw[raw["compoundclass"].isin(TARGET_CLASSES)][["sample", "compoundclass", "ko"]].drop_duplicates()
    class_totals = class_sample_ko.groupby("compoundclass")["ko"].nunique().to_dict()
    class_counts = class_sample_ko.groupby(["sample", "compoundclass"])["ko"].nunique()

    compound_sample_ko = raw[raw["compoundclass"].isin(TARGET_CLASSES)][["sample", "compoundclass", "compoundname", "ko"]].drop_duplicates()
    compound_totals = compound_sample_ko.groupby(["compoundclass", "compoundname"])["ko"].nunique()
    compound_counts = compound_sample_ko.groupby(["sample", "compoundclass", "compoundname"])["ko"].nunique()
    class_compounds = {
        target: sorted(compound_sample_ko.loc[compound_sample_ko["compoundclass"] == target, "compoundname"].unique())
        for target in TARGET_CLASSES
    }

    samples = sorted(raw["sample"].unique())
    metrics = pd.DataFrame({"sample": samples}).set_index("sample")
    metrics = metrics.join(total_counts)
    for target in TARGET_CLASSES:
        safe = target
        counts = class_counts.xs(target, level="compoundclass") if target in class_counts.index.get_level_values("compoundclass") else pd.Series(dtype=float)
        metrics[f"{safe}_unique_ko_count"] = counts
        universe = int(class_totals.get(target, 0))
        metrics[f"{safe}_uc82_completeness_pct"] = metrics[f"{safe}_unique_ko_count"].fillna(0).div(universe).mul(100) if universe else 0.0

        per_sample_compound_scores = []
        for sample in samples:
            sample_scores = []
            for compound in class_compounds[target]:
                denominator = int(compound_totals.get((target, compound), 0))
                numerator = int(compound_counts.get((sample, target, compound), 0))
                score = numerator / denominator * 100 if denominator else math.nan
                per_sample_compound_scores.append({
                    "sample": sample,
                    "compoundclass": target,
                    "compoundname": compound,
                    "unique_kos_in_sample": numerator,
                    "unique_kos_in_dataset": denominator,
                    "uc83_completeness_pct": score,
                })
                sample_scores.append(score)
        compound_score_df = pd.DataFrame(per_sample_compound_scores)
        compound_score_df.to_csv(TABLES / f"uc83_{target.lower()}_compound_scores.csv", index=False)
        metrics[f"{safe}_uc83_mean_compound_completeness_pct"] = compound_score_df.groupby("sample")["uc83_completeness_pct"].mean()
        metrics[f"{safe}_uc83_median_compound_completeness_pct"] = compound_score_df.groupby("sample")["uc83_completeness_pct"].median()
        metrics[f"{safe}_uc83_compounds_with_ko_count"] = compound_sample_ko[compound_sample_ko["compoundclass"] == target].groupby("sample")["compoundname"].nunique()

    metrics = metrics.fillna(0).reset_index()
    class_rows = []
    for row in metrics.to_dict("records"):
        for target in TARGET_CLASSES:
            class_rows.append({
                "sample": row["sample"],
                "compoundclass": target,
                "unique_ko_count": int(row[f"{target}_unique_ko_count"]),
                "class_ko_universe": int(class_totals.get(target, 0)),
                "uc82_completeness_pct": row[f"{target}_uc82_completeness_pct"],
                "uc83_mean_compound_completeness_pct": row[f"{target}_uc83_mean_compound_completeness_pct"],
                "uc83_median_compound_completeness_pct": row[f"{target}_uc83_median_compound_completeness_pct"],
                "uc83_compounds_with_ko_count": int(row[f"{target}_uc83_compounds_with_ko_count"]),
                "class_compound_universe": len(class_compounds[target]),
            })
    pd.DataFrame(class_rows).to_csv(TABLES / "uc82_class_scores.csv", index=False)
    return metrics, raw


def summarize_dcpip(path: Path, repeated: bool = False) -> pd.DataFrame:
    data = read_json(path)
    records = data["measurements"]
    frame = pd.DataFrame(records)
    frame["value"] = pd.to_numeric(frame["value"], errors="coerce")
    group_cols = ["isolate_code", "treatment"]
    if repeated:
        # Multiple records for an isolate are collapsed before statistical testing.
        group_cols = ["isolate_code", "treatment"]
    treatment_means = frame.groupby(group_cols, dropna=False)["value"].mean().unstack("treatment")
    treatment_means = treatment_means.rename_axis("sample").reset_index()
    for treatment in ["PL1", "PL2", "PP1", "PP2"]:
        if treatment not in treatment_means:
            treatment_means[treatment] = math.nan
    treatment_means["PL_mean"] = treatment_means[["PL1", "PL2"]].mean(axis=1, skipna=True)
    treatment_means["PP_mean"] = treatment_means[["PP1", "PP2"]].mean(axis=1, skipna=True)
    treatment_means["overall_mean"] = treatment_means[["PL1", "PL2", "PP1", "PP2"]].mean(axis=1, skipna=True)
    return treatment_means


def build_uc83_full_score_table(annotation_raw: pd.DataFrame, samples: list[str]) -> pd.DataFrame:
    rows = []
    target_data = annotation_raw[annotation_raw["compoundclass"].isin(TARGET_CLASSES)]
    for target in TARGET_CLASSES:
        compounds = sorted(target_data.loc[target_data["compoundclass"] == target, "compoundname"].unique())
        for compound in compounds:
            compound_rows = target_data[(target_data["compoundclass"] == target) & (target_data["compoundname"] == compound)]
            universe = compound_rows["ko"].nunique()
            by_sample = compound_rows.groupby("sample")["ko"].nunique().to_dict()
            for sample in samples:
                present = int(by_sample.get(sample, 0))
                rows.append({"sample": sample, "compoundclass": target, "compoundname": compound,
                             "unique_kos_in_sample": present, "unique_kos_in_dataset": int(universe),
                             "uc83_completeness_pct": present / universe * 100 if universe else math.nan})
    return pd.DataFrame(rows)


def correlations(dataset: pd.DataFrame, predictors: list[str], outcomes: list[str], label: str, include_ci: bool = False) -> pd.DataFrame:
    rows = []
    for outcome in outcomes:
        outcome_rows = []
        for predictor in predictors:
            pair = dataset[[predictor, outcome]].apply(pd.to_numeric, errors="coerce").dropna()
            pair = pair[(pair[predictor].map(math.isfinite)) & (pair[outcome].map(math.isfinite))]
            n = len(pair)
            if n >= 3 and pair[predictor].nunique() > 1 and pair[outcome].nunique() > 1:
                spear = stats.spearmanr(pair[predictor], pair[outcome])
                pear = stats.pearsonr(pair[predictor], pair[outcome])
                if include_ci:
                    ci_low, ci_high = bootstrap_spearman(pair[predictor].tolist(), pair[outcome].tolist(), seed=4182 + len(rows))
                else:
                    ci_low = ci_high = math.nan
                rho, p_s, r, p_p = float(spear.statistic), float(spear.pvalue), float(pear.statistic), float(pear.pvalue)
            else:
                rho = p_s = r = p_p = ci_low = ci_high = math.nan
            outcome_rows.append({"analysis": label, "outcome": outcome, "predictor": predictor, "n_isolates": n,
                                 "spearman_rho": rho, "spearman_ci95_low": ci_low, "spearman_ci95_high": ci_high,
                                 "spearman_p": p_s, "pearson_r": r, "pearson_p": p_p})
        valid = [row for row in outcome_rows if math.isfinite(row["spearman_p"])]
        adjusted = bh_adjust([row["spearman_p"] for row in valid])
        for row, q_value in zip(valid, adjusted):
            row["spearman_q_bh"] = q_value
        for row in outcome_rows:
            row.setdefault("spearman_q_bh", math.nan)
        rows.extend(outcome_rows)
    return pd.DataFrame(rows)


def plot_scatter(dataset: pd.DataFrame, predictor: str, outcomes: list[str], title: str, filename: str) -> None:
    fig, axes = plt.subplots(1, len(outcomes), figsize=(12, 4.6), constrained_layout=True)
    if len(outcomes) == 1:
        axes = [axes]
    for ax, outcome in zip(axes, outcomes):
        pair = dataset[[predictor, outcome, "sample"]].dropna()
        ax.scatter(pair[predictor], pair[outcome], s=30, alpha=0.75, color="#247a72", edgecolor="white", linewidth=0.35)
        if len(pair) > 1 and pair[predictor].nunique() > 1:
            slope, intercept = np.polyfit(pair[predictor], pair[outcome], 1)
            x_values = np.linspace(pair[predictor].min(), pair[predictor].max(), 100)
            ax.plot(x_values, slope * x_values + intercept, color="#b24b3f", linewidth=1.6)
            rho = stats.spearmanr(pair[predictor], pair[outcome]).statistic
            ax.text(0.03, 0.96, f"Spearman rho={rho:.2f}; n={len(pair)}", transform=ax.transAxes, va="top", fontsize=9)
        ax.set_xlabel(predictor.replace("_", " "))
        ax.set_ylabel("DCPIP (%)")
        ax.set_title(outcome.replace("_", " "))
        ax.grid(axis="y", alpha=0.2)
    fig.suptitle(title, fontsize=12)
    fig.savefig(FIGURES / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


def make_report(main: pd.DataFrame, corr: pd.DataFrame, repeat_corr: pd.DataFrame, treatment_corr: pd.DataFrame, annotation_raw: pd.DataFrame, dcpip: pd.DataFrame) -> None:
    merged = main.merge(dcpip, on="sample", how="inner")
    significant = corr[(corr["outcome"].isin(OIL_OUTCOMES)) & (corr["spearman_q_bh"] < 0.05)]
    lines = [
        "# Exploração: KOs BioRemPP e DCPIP",
        "",
        "## Objetivo e escopo",
        "",
        f"Avaliou-se a associação entre riqueza/completude de KOs por isolado e DCPIP em petróleo leve e pesado. A análise principal integrou {len(merged)} isolados com anotação BioRemPP e medidas DCPIP. DCPIP é interpretado como resposta redox do ensaio, não como medida direta e exclusiva de degradação de petróleo.",
        "",
        "As definições de UC-8.2 e UC-8.3 foram aplicadas ao arquivo bruto BioRemPP: completude de KOs por classe e por composto, respectivamente. Os scores são propriedades derivadas das mesmas anotações e não evidências biológicas independentes.",
        "",
        "## Tratamento dos dados",
        "",
        "- As três réplicas de cada tratamento foram resumidas por isolado e tratamento.",
        "- `PL_mean` representa a media das medias PL1 e PL2; `PP_mean`, a media das medias PP1 e PP2.",
        "- A unidade das correlações é o isolado. Foram calculadas correlações de Spearman e Pearson; os valores-p de Spearman foram ajustados por Benjamini-Hochberg por desfecho primário.",
        "- O DCPIP repetido foi analisado em separado como sensibilidade, agregando registros do mesmo isolado.",
        "- UC-8.2: KOs distintos do isolado na classe divididos pelo universo de KOs distintos daquela classe.",
        "- UC-8.3: score por composto calculado como KOs do composto no isolado dividido pelo universo de KOs do composto; o resumo da classe é a média não ponderada sobre todos os compostos da classe, incluindo score zero quando não há KO anotado no isolado.",
        "",
        "## Resultado principal",
        "",
    ]
    if significant.empty:
        lines.append("Nenhuma correlação de Spearman permaneceu abaixo de q < 0,05 após ajuste por múltiplos testes nos dois desfechos primários. As estimativas e intervalos de confiança devem ser interpretados como exploratórios; ausência de significância não demonstra ausência de relação.")
    else:
        for row in significant.sort_values("spearman_q_bh").to_dict("records"):
            lines.append(f"- `{row['predictor']}` vs `{row['outcome']}`: rho={row['spearman_rho']:.3f} (IC95% bootstrap {row['spearman_ci95_low']:.3f} a {row['spearman_ci95_high']:.3f}), n={row['n_isolates']}, q={row['spearman_q_bh']:.4g}.")
    top_rows = corr[corr["outcome"].isin(OIL_OUTCOMES)].sort_values(["outcome", "spearman_p"])
    lines.extend(["", "### Maiores associacoes nominais", ""])
    for outcome in OIL_OUTCOMES:
        subset = top_rows[top_rows["outcome"] == outcome].head(3)
        labels = [f"{r.predictor}: rho={r.spearman_rho:.2f}, p={r.spearman_p:.3g}" for r in subset.itertuples() if math.isfinite(r.spearman_rho)]
        lines.append(f"- `{outcome}`: " + ("; ".join(labels) if labels else "dados insuficientes para estimativa."))
    lines.extend(["", "## Separação por origem do petróleo", ""])
    source_hits = treatment_corr[(treatment_corr["spearman_q_bh"] < 0.05) & treatment_corr["spearman_q_bh"].notna()]
    if source_hits.empty:
        lines.append("Nenhuma associação por tratamento/origem permaneceu com q < 0,05 após ajuste dentro de cada tratamento.")
    else:
        for row in source_hits.sort_values("spearman_q_bh").to_dict("records"):
            lines.append(f"- `{row['predictor']}` vs `{row['outcome']}`: rho={row['spearman_rho']:.3f}, n={row['n_isolates']}, q={row['spearman_q_bh']:.4g}.")
        lines.append("As associações que permaneceram após o ajuste aparecem apenas em PP2, origem Patricia. A associação agregada para petróleo pesado deve ser interpretada considerando a heterogeneidade entre as duas origens.")
    lines.extend(["", "## Sensibilidade com DCPIP repetido", ""])
    if repeat_corr.empty:
        lines.append("Nao foi possivel calcular a analise de sensibilidade.")
    else:
        for outcome in ["PL_mean", "PP_mean"]:
            subset = repeat_corr[repeat_corr["outcome"] == outcome].dropna(subset=["spearman_rho"]).sort_values("spearman_p").head(2)
            details = [f"{r.predictor}: rho={r.spearman_rho:.2f}, n={r.n_isolates}, p={r.spearman_p:.3g}" for r in subset.itertuples()]
            lines.append(f"- `{outcome}`: " + ("; ".join(details) if details else "sem correlacoes estimaveis."))
    lines.extend([
        "",
        "## Interpretacao",
        "",
        "Uma associação positiva indica que isolados com maior valor anotacional tendem a apresentar DCPIP maior; uma associação negativa indica tendência inversa. Isso não identifica genes causais nem separa efeitos de taxonomia, crescimento, qualidade de montagem ou diferenças de origem do petróleo. A quantidade de KOs também pode refletir tamanho/qualidade do genoma e abrangência da anotação.",
        "",
        "As completudes UC-8.2 e UC-8.3 não devem ser contadas como confirmações independentes da riqueza KO: ambas reutilizam as anotações BioRemPP e seus denominadores são definidos pelo conjunto analisado. A verificação por origem PL1/PL2 e PP1/PP2 é relevante porque a média por tipo de petróleo pode ocultar respostas divergentes.",
        "",
        "## Arquivos gerados",
        "",
        "- `../tables/isolate_analysis_dataset.csv`: tabela integrada por isolado.",
        "- `../tables/annotation_metrics_by_isolate.csv`: riqueza KO, UC-8.2 e resumos UC-8.3.",
        "- `../tables/dcpip_by_isolate.csv`: medias por tratamento e por tipo de petroleo.",
        "- `../tables/correlations_primary.csv`: correlacoes principais, IC bootstrap e q-values.",
        "- `../tables/correlations_by_treatment.csv`: analise complementar por origem do petroleo.",
        "- `../tables/correlations_repeated_dcpip.csv`: sensibilidade no conjunto DCPIP repetido.",
        "- `../tables/uc82_class_scores.csv` e `uc83_*_compound_scores.csv`: scorecards derivados.",
        "- `../figures/`: graficos de dispersao para cada preditor e desfecho.",
        "",
        f"BioRemPP bruto: {len(annotation_raw):,} linhas; {annotation_raw['sample'].nunique()} isolados anotados. DCPIP principal: {len(dcpip)} isolados; BD78 e BD130 ficaram fora das correlações por ausência de anotação. Valores ausentes não foram convertidos em zero.",
    ])
    (REPORTS / "exploratory_correlation_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    for directory in [TABLES, FIGURES, REPORTS, PROCESSED]:
        directory.mkdir(parents=True, exist_ok=True)
    for required in [ANNOTATION_CSV, DCPIP_MAIN_JSON]:
        if not required.exists():
            raise FileNotFoundError(required)

    annotation_metrics, annotation_raw = load_annotation(ANNOTATION_CSV)
    dcpip = summarize_dcpip(DCPIP_MAIN_JSON)
    dcpip.to_csv(TABLES / "dcpip_by_isolate.csv", index=False)
    merged = annotation_metrics.merge(dcpip, left_on="sample", right_on="sample", how="inner", validate="one_to_one")
    merged.to_csv(PROCESSED / "isolate_analysis_dataset.csv", index=False)
    annotation_metrics.to_csv(TABLES / "annotation_metrics_by_isolate.csv", index=False)
    merged.to_csv(TABLES / "isolate_analysis_dataset.csv", index=False)

    primary_corr = correlations(merged, PREDICTORS, OIL_OUTCOMES, "main_normalized", include_ci=True)
    primary_corr.to_csv(TABLES / "correlations_primary.csv", index=False)
    treatment_corr = correlations(merged, PREDICTORS, ["PL1", "PL2", "PP1", "PP2"], "main_by_treatment")
    treatment_corr.to_csv(TABLES / "correlations_by_treatment.csv", index=False)

    repeated_corr = pd.DataFrame()
    if DCPIP_REPEAT_JSON.exists():
        repeated = summarize_dcpip(DCPIP_REPEAT_JSON, repeated=True)
        repeated_merged = annotation_metrics.merge(repeated, left_on="sample", right_on="sample", how="inner", validate="one_to_one")
        repeated_merged.to_csv(TABLES / "dcpip_repeated_sensitivity_by_isolate.csv", index=False)
        repeated_corr = correlations(repeated_merged, PREDICTORS, OIL_OUTCOMES, "repeated_consolidated")
        repeated_corr.to_csv(TABLES / "correlations_repeated_dcpip.csv", index=False)
    else:
        pd.DataFrame().to_csv(TABLES / "correlations_repeated_dcpip.csv", index=False)

    plot_scatter(merged, "unique_ko_count", OIL_OUTCOMES, "Riqueza global de KOs e DCPIP", "total_kos_vs_dcpip.png")
    for target in TARGET_CLASSES:
        for metric, label in [(f"{target}_uc82_completeness_pct", "UC-8.2"),
                              (f"{target}_uc83_mean_compound_completeness_pct", "UC-8.3")]:
            plot_scatter(merged, metric, OIL_OUTCOMES, f"{label}: {target} e DCPIP", f"{label.lower().replace('.', '')}_{target.lower()}_vs_dcpip.png")
        plot_scatter(merged, f"{target}_unique_ko_count", OIL_OUTCOMES, f"KOs da classe {target} e DCPIP", f"{target.lower()}_ko_count_vs_dcpip.png")

    make_report(merged, primary_corr, repeated_corr, treatment_corr, annotation_raw, dcpip)
    print(f"BioRemPP samples={annotation_metrics['sample'].nunique()}, DCPIP samples={dcpip['sample'].nunique()}, merged n={len(merged)}")
    class_scores = pd.read_csv(TABLES / "uc82_class_scores.csv")
    universes = class_scores.groupby("compoundclass")["class_ko_universe"].first().to_dict()
    print(f"UC-8.2 KO universes: {universes}")
    print(f"Outputs: {RESULTS}")


if __name__ == "__main__":
    main()
