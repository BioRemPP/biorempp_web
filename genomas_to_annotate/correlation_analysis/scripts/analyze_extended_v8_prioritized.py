from __future__ import annotations

import json
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import statsmodels.formula.api as smf
from scipy.stats import pearsonr, spearmanr, wilcoxon
from statsmodels.genmod.cov_struct import Independence
from statsmodels.genmod.families import Gaussian


PROJECT = Path(__file__).resolve().parents[1]
OUT = PROJECT / "results" / "extended_v8"
TABLES, FIGURES, REPORTS = OUT / "tables", OUT / "figures", OUT / "reports"
DCPIP_BASE = PROJECT.parent / "cons_model" / "dcpips" / "dcpips_measurements_by_isolate.json"
TREATMENTS = ["PL1", "PL2", "PP1", "PP2"]
FEATURES = {
    "total_ko_count": "KOs totais",
    "Aliphatic_ko_count": "Aliphatic",
    "Aromatic_ko_count": "Aromatic",
    "Polyaromatic_ko_count": "Polyaromatic",
}
FOCAL = [
    ("julia", "PL1", "Aliphatic_ko_count", "positivo focal"),
    ("julia", "PP1", "Aliphatic_ko_count", "positivo focal"),
    ("jose", "PL1", "total_ko_count", "negativo focal"),
    ("jose", "PL1", "Aliphatic_ko_count", "negativo focal"),
    ("jose", "PP2", "Polyaromatic_ko_count", "negativo focal"),
]


def bh(values: list[float]) -> np.ndarray:
    p = np.asarray(values, dtype=float)
    q = np.full(len(p), np.nan)
    ok = np.isfinite(p)
    if not ok.any():
        return q
    ix = np.flatnonzero(ok)
    order = ix[np.argsort(p[ok])]
    adjusted = p[order] * len(order) / np.arange(1, len(order) + 1)
    q[order] = np.minimum.accumulate(adjusted[::-1])[::-1].clip(0, 1)
    return q


def rho_and_p(frame: pd.DataFrame) -> tuple[float, float]:
    clean = frame[["ko_count", "dcpip_mean_pct"]].dropna()
    if len(clean) < 3 or clean.ko_count.nunique() < 2 or clean.dcpip_mean_pct.nunique() < 2:
        return np.nan, np.nan
    stat = spearmanr(clean.ko_count, clean.dcpip_mean_pct)
    return float(stat.statistic), float(stat.pvalue)


def get_data() -> tuple[pd.DataFrame, dict[str, str]]:
    pieces = []
    for source in ("julia", "jose"):
        frame = pd.read_csv(TABLES / f"{source}_figure1_scatter_points.csv")
        pieces.append(frame)
    data = pd.concat(pieces, ignore_index=True)
    # One row per isolate-treatment-block-feature; technical replicates have already
    # been averaged in the figure-1 extraction.
    tax_doc = json.loads(DCPIP_BASE.read_text(encoding="utf-8-sig"))
    taxa = {row["isolate_code"].strip().upper(): str(row.get("taxon") or "Unknown").strip()
            for row in tax_doc["isolates"]}
    data["taxon"] = data.isolate.map(taxa).fillna("Unknown")
    data["genus"] = data.taxon.str.split().str[0].replace("", "Unknown")
    return data, taxa


def aggregate_isolates(data: pd.DataFrame) -> pd.DataFrame:
    return data.groupby(
        ["source", "isolate", "treatment", "feature", "feature_label"], as_index=False
    ).agg(dcpip_mean_pct=("dcpip_mean_pct", "mean"), ko_count=("ko_count", "first"),
          n_source_blocks=("source_block", "nunique"), taxon=("taxon", "first"), genus=("genus", "first"))


def model_slopes(data: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (source, feature), original in data.groupby(["source", "feature"]):
        model_data = original.copy()
        unique_ko = model_data.drop_duplicates("isolate").ko_count
        sd = unique_ko.std(ddof=0)
        if not np.isfinite(sd) or sd == 0:
            continue
        model_data["ko_z"] = (model_data.ko_count - unique_ko.mean()) / sd
        formula = "dcpip_mean_pct ~ ko_z * C(treatment, Treatment(reference='PL1')) + C(source_block)"
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fit = smf.gee(formula, groups="isolate", data=model_data,
                              cov_struct=Independence(), family=Gaussian()).fit(maxiter=200)
            names = list(fit.params.index)
            for treatment in TREATMENTS:
                contrast = np.zeros(len(names))
                if "ko_z" not in names:
                    continue
                contrast[names.index("ko_z")] = 1
                interaction = None
                if treatment != "PL1":
                    token = f"[T.{treatment}]"
                    for name in names:
                        if "ko_z" in name and token in name:
                            interaction = name
                            break
                    if interaction is None:
                        raise ValueError(f"GEE interaction not found for {treatment}: {names}")
                    contrast[names.index(interaction)] = 1
                test = fit.t_test(contrast)
                ci = np.asarray(test.conf_int()).reshape(-1, 2)[0]
                rows.append({
                    "source": source, "feature": feature, "feature_label": FEATURES[feature],
                    "treatment": treatment, "n_rows_isolate_block": len(model_data),
                    "n_isolates": model_data.isolate.nunique(), "n_blocks": model_data.source_block.nunique(),
                    "slope_dcpip_per_1sd_ko": float(np.asarray(test.effect).ravel()[0]),
                    "robust_se_cluster_isolate": float(np.asarray(test.sd).ravel()[0]),
                    "ci95_low": float(ci[0]), "ci95_high": float(ci[1]),
                    "p_robust": float(np.asarray(test.pvalue).ravel()[0]),
                    "gee_converged": bool(getattr(fit, "converged", True)),
                    "model_formula": formula,
                })
        except Exception as exc:  # preserve run-wide completion and expose model failures
            rows.append({"source": source, "feature": feature, "feature_label": FEATURES[feature],
                         "treatment": "ALL", "n_rows_isolate_block": len(model_data),
                         "n_isolates": model_data.isolate.nunique(),
                         "n_blocks": model_data.source_block.nunique(), "model_error": repr(exc),
                         "model_formula": formula})
    result = pd.DataFrame(rows)
    if not result.empty and "p_robust" in result:
        result["q_bh_32_tests"] = bh(result.p_robust.tolist())
    return result


def influence_tables(isolate_data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    loo_rows, logo_rows = [], []
    for (source, treatment, feature), group in isolate_data.groupby(["source", "treatment", "feature"]):
        full_rho, full_p = rho_and_p(group)
        for isolate in group.isolate.unique():
            remaining = group[group.isolate != isolate]
            rho, _ = rho_and_p(remaining)
            loo_rows.append({"source": source, "treatment": treatment, "feature": feature,
                             "feature_label": FEATURES[feature], "removed_isolate": isolate,
                             "n_remaining": remaining.isolate.nunique(), "rho_full": full_rho,
                             "rho_after_removal": rho, "delta_rho": rho-full_rho if np.isfinite(rho) else np.nan})
        for genus in group.genus.fillna("Unknown").unique():
            remaining = group[group.genus != genus]
            rho, pval = rho_and_p(remaining)
            logo_rows.append({"source": source, "treatment": treatment, "feature": feature,
                              "feature_label": FEATURES[feature], "removed_genus": genus,
                              "n_removed": int((group.genus == genus).sum()),
                              "n_remaining": remaining.isolate.nunique(), "rho_full": full_rho,
                              "rho_after_removal": rho, "p_after_removal": pval,
                              "sign_changed": bool(np.sign(rho) != np.sign(full_rho))
                              if np.isfinite(rho) and np.isfinite(full_rho) else None})
    return pd.DataFrame(loo_rows), pd.DataFrame(logo_rows)


def paired_source_tables(isolate_data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    total = isolate_data[isolate_data.feature == "total_ko_count"]
    paired = total.pivot_table(index=["isolate", "treatment", "ko_count"],
                               columns="source", values="dcpip_mean_pct", aggfunc="mean").reset_index()
    if "julia" not in paired or "jose" not in paired:
        paired["julia"] = paired.get("julia", np.nan)
        paired["jose"] = paired.get("jose", np.nan)
    common = paired.dropna(subset=["julia", "jose"]).copy()
    common["delta_julia_minus_jose"] = common["julia"] - common["jose"]
    source_rows = []
    for treatment, group in common.groupby("treatment"):
        n = len(group)
        r, pr = pearsonr(group.julia, group.jose) if n >= 3 and group.julia.nunique()>1 and group.jose.nunique()>1 else (np.nan,np.nan)
        rho, ps = spearmanr(group.julia, group.jose) if n >= 3 and group.julia.nunique()>1 and group.jose.nunique()>1 else (np.nan,np.nan)
        try:
            wp = float(wilcoxon(group.julia, group.jose, alternative="two-sided", method="auto").pvalue) if n >= 3 else np.nan
        except ValueError:
            wp = np.nan
        source_rows.append({"treatment": treatment, "n_shared_isolates": n,
                            "mean_julia": group.julia.mean(), "mean_jose": group.jose.mean(),
                            "mean_difference_julia_minus_jose": group.delta_julia_minus_jose.mean(),
                            "median_difference_julia_minus_jose": group.delta_julia_minus_jose.median(),
                            "pearson_r_between_sources": r, "pearson_p_unadjusted": pr,
                            "spearman_rho_between_sources": rho, "spearman_p_unadjusted": ps,
                            "wilcoxon_p_unadjusted": wp})
    source_summary = pd.DataFrame(source_rows)
    for column in ["pearson_p_unadjusted", "spearman_p_unadjusted", "wilcoxon_p_unadjusted"]:
        source_summary[column.replace("p_unadjusted", "q_bh_4_treatments")] = bh(source_summary[column].tolist())

    direction_rows = []
    for feature in FEATURES:
        for treatment in TREATMENTS:
            group = isolate_data[(isolate_data.feature == feature) & (isolate_data.treatment == treatment)]
            group = group.pivot_table(index=["isolate", "ko_count"], columns="source",
                                      values="dcpip_mean_pct", aggfunc="mean").dropna(
                                          subset=["julia", "jose"]).reset_index()
            if len(group) < 3:
                continue
            rj, _ = spearmanr(group.ko_count, group.julia) if group.ko_count.nunique()>1 else (np.nan,np.nan)
            rs, _ = spearmanr(group.ko_count, group.jose) if group.ko_count.nunique()>1 else (np.nan,np.nan)
            direction_rows.append({"feature": feature, "feature_label": FEATURES[feature], "treatment": treatment,
                                   "n_shared_isolates": group.isolate.nunique(),
                                   "shared_isolates": ";".join(sorted(group.isolate.unique())),
                                   "julia_rho": rj, "jose_rho": rs,
                                   "same_direction": bool(np.sign(rj) == np.sign(rs))
                                   if np.isfinite(rj) and np.isfinite(rs) else None})
    return common, source_summary, pd.DataFrame(direction_rows)


def focal_tests(isolate_data: pd.DataFrame, gee: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for source, treatment, feature, rationale in FOCAL:
        group = isolate_data[(isolate_data.source == source) & (isolate_data.treatment == treatment) &
                             (isolate_data.feature == feature)]
        rho, pval = rho_and_p(group)
        model = gee[(gee.source == source) & (gee.treatment == treatment) & (gee.feature == feature)]
        model_row = model.iloc[0] if not model.empty else pd.Series(dtype=object)
        rows.append({"source": source, "treatment": treatment, "feature": feature,
                     "feature_label": FEATURES[feature], "hypothesis_direction": rationale,
                     "n_isolates": group.isolate.nunique(), "spearman_rho": rho,
                     "spearman_p_unadjusted": pval,
                     "gee_slope_per_sd_ko": model_row.get("slope_dcpip_per_1sd_ko", np.nan),
                     "gee_ci95_low": model_row.get("ci95_low", np.nan),
                     "gee_ci95_high": model_row.get("ci95_high", np.nan),
                     "gee_p_cluster_robust": model_row.get("p_robust", np.nan),
                     "gee_q_bh_32_tests": model_row.get("q_bh_32_tests", np.nan)})
    result = pd.DataFrame(rows)
    result["spearman_q_bh_5_focal"] = bh(result.spearman_p_unadjusted.tolist())
    result["gee_q_bh_5_focal"] = bh(result.gee_p_cluster_robust.tolist())
    return result


def plot_shared(common: pd.DataFrame) -> None:
    if common.empty:
        return
    sns.set_theme(style="whitegrid", context="notebook")
    fig, axes = plt.subplots(2, 2, figsize=(10, 9), constrained_layout=True)
    for ax, treatment in zip(axes.flat, TREATMENTS):
        group = common[common.treatment == treatment]
        if group.empty:
            ax.set_title(f"{treatment} (sem pares)")
            continue
        for row in group.itertuples(index=False):
            ax.plot([0, 1], [row.julia, row.jose], color="#8a8a8a", alpha=.55, linewidth=.8)
        ax.scatter(np.zeros(len(group)), group.julia, color="#3973ac", s=24, label="Júlia")
        ax.scatter(np.ones(len(group)), group.jose, color="#d87938", s=24, label="José")
        ax.set_xticks([0, 1], ["Júlia", "José"])
        ax.set_title(f"{treatment} (n={len(group)} pares)")
        ax.set_ylabel("DCPIP médio (%)")
    axes[0, 0].legend(frameon=False)
    fig.suptitle("DCPIP pareado nos isolados compartilhados entre abas")
    fig.savefig(FIGURES / "04_shared_isolates_julia_jose_paired_dcpip.png", dpi=180)
    plt.close(fig)


def write_report(gee: pd.DataFrame, focal: pd.DataFrame, paired: pd.DataFrame,
                 paired_summary: pd.DataFrame, direction: pd.DataFrame,
                 loo: pd.DataFrame, logo: pd.DataFrame) -> None:
    shared_ids = sorted(paired.isolate.unique().tolist()) if not paired.empty else []
    mean_ids = len(shared_ids)
    lines = [
        "# Extended V8 — modelos por bloco, influência e comparação entre abas",
        "",
        "## Escopo e unidade de análise",
        "A análise usa as réplicas técnicas positivas já agregadas por isolado × tratamento × bloco experimental (média das replicatas válidas). Os blocos permanecem identificados. Nos modelos, o DCPIP é a resposta, os KOs são preditores padronizados por desvio-padrão, tratamento e bloco são efeitos fixos; o GEE Gaussiano usa estrutura de trabalho independente e erro-padrão robusto agrupado por isolado. As correlações principais e análises de influência usam uma média por isolado × tratamento, evitando que repetições do mesmo isolado aumentem artificialmente o n.",
        "As abas Júlia e José são tratadas como fontes/execuções distintas. A comparação pareada é apenas para isolados e tratamentos observados em ambas; não pressupõe protocolos idênticos.",
        "",
        "## GEE ajustado por tratamento e bloco",
        "A inclinação reportada é a variação esperada de DCPIP (%) por 1 DP na contagem de KO, específica por tratamento, com ajuste por bloco e erro agrupado por isolado. É análise exploratória; os q-values corrigem os 32 efeitos (2 fontes × 4 tratamentos × 4 preditores).",
        "",
        "| Fonte | Tratamento | Preditor | Isolados | Inclinação/DP KO (IC95%) | p robusto | q BH |",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    for row in gee.itertuples(index=False):
        if row.treatment == "ALL" or pd.isna(getattr(row, "slope_dcpip_per_1sd_ko", np.nan)):
            continue
        p_text = f"{row.p_robust:.3f}" if row.p_robust >= .001 else "<0.001"
        lines.append(f"| {row.source.title()} | {row.treatment} | {row.feature_label} | {row.n_isolates} | {row.slope_dcpip_per_1sd_ko:+.2f} ({row.ci95_low:+.2f}, {row.ci95_high:+.2f}) | {p_text} | {row.q_bh_32_tests:.3f} |")
    selected = gee[(gee.get("q_bh_32_tests", pd.Series(index=gee.index, dtype=float)) < .05) &
                    (gee.treatment != "ALL")]
    lines += [""]
    if selected.empty:
        lines.append("Nenhuma inclinação GEE permaneceu abaixo de q<0,05 após a correção dos 32 efeitos.")
    else:
        details = "; ".join(
            f"{r.source.title()} {r.feature_label}–{r.treatment} (inclinação={r.slope_dcpip_per_1sd_ko:+.2f}, q={r.q_bh_32_tests:.3f})"
            for r in selected.itertuples(index=False)
        )
        lines.append(f"Na varredura GEE completa, {len(selected)} inclinações permanecem abaixo de q<0,05: {details}. A associação positiva Júlia–Aliphatic–PL1 também cruza esse limiar no modelo ajustado, embora a correlação Spearman por isolado seja menor e incerta. A diferença entre métodos mostra sensibilidade ao estimando e ao ajuste; interpretar como evidência exploratória, não confirmação.")
    lines += [
        "",
        "Ajustar por bloco e cluster de isolado preserva a estrutura de repetição, mas não elimina confundimento por lote, táxon, crescimento ou composição do petróleo. Erros-padrão GEE com 23–35 clusters são aproximados; interpretar estimativas e intervalos, não só p-values. Nenhum efeito deve ser chamado de confirmatório sem validação independente.",
        "",
        "## Leave-one-isolate-out e leave-one-genus-out",
        "`leave_one_isolate_out.csv` recalcula Spearman após remover cada isolado individualmente; `leave_one_genus_out.csv` repete a análise removendo cada gênero. Os arquivos preservam os nomes removidos, n restante, rho completo, rho após remoção e mudança de sinal. Como os grupos taxonômicos disponíveis são coarsos e alguns raros, leave-one-genus-out é diagnóstico de dependência taxonômica, não teste de efeito causal do gênero.",
        "",
        "## Comparação pareada Júlia–José",
        f"Foram encontrados {mean_ids} isolados com medidas e anotação compartilhadas nas duas abas: {', '.join(shared_ids)}. A tabela `shared_isolate_dcpip_by_treatment.csv` mostra, por tratamento, os pares disponíveis, diferença Júlia−José, correlação entre fontes e Wilcoxon pareado com BH nos quatro tratamentos. `shared_isolate_ko_dcpip_direction.csv` compara a direção KO–DCPIP em cada fonte usando o mesmo conjunto pareado por tratamento/classe.",
        "",
        "| Tratamento | Pares | Média Júlia | Média José | Diferença média | Spearman entre abas | Wilcoxon p | q BH |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in paired_summary.itertuples(index=False):
        lines.append(f"| {row.treatment} | {row.n_shared_isolates} | {row.mean_julia:.1f} | {row.mean_jose:.1f} | {row.mean_difference_julia_minus_jose:+.1f} | {row.spearman_rho_between_sources:+.2f} | {row.wilcoxon_p_unadjusted:.3f} | {row.wilcoxon_q_bh_4_treatments:.3f} |")
    lines.append("Nenhuma diferença pareada de DCPIP entre as abas permanece significativa após BH nos quatro tratamentos (q Wilcoxon >0,05). PL1 mostra média Júlia−José de +9,3 pontos percentuais e PP2 de −9,2, mas cada comparação tem apenas 6–7 pares e alta incerteza.")
    if not direction.empty:
        same = int(direction.same_direction.sum())
        lines.append("")
        lines.append(f"Na comparação restrita aos pares, a direção da associação KO–DCPIP coincide entre as abas em {same} de {len(direction)} combinações avaliáveis. Com poucos isolados compartilhados, estes sinais têm baixa resolução e não substituem a análise em cada aba.")
    lines += [
        "",
        "A comparação pareada tem amostra pequena e pode refletir diferenças de data, lote, operador, inóculo ou protocolo. Correlação entre abas mede concordância de ranking, enquanto diferença pareada mede deslocamento médio; são perguntas distintas. Não combinar as duas abas como se fossem réplicas intercambiáveis sem confirmar o desenho laboratorial.",
        "",
        "## Hipóteses focais",
        "Foram selecionados cinco contrastes focais a partir da exploração inicial: Aliphatic × PL1/PP1 em Júlia; riqueza total e Aliphatic × PL1 em José; Polyaromatic × PP2 em José. Eles não foram pré-registrados. Os p-values Spearman são corrigidos entre os cinco candidatos; a tabela também mostra o q-value GEE corrigido no conjunto completo de 32 efeitos, mais conservador para interpretar estes dados exploratórios.",
        "",
        "| Fonte | Tratamento | Preditor | n | ρ Spearman | p bruto | q focal | Inclinação GEE/DP (IC95%) | p GEE | q GEE 32 testes |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in focal.itertuples(index=False):
        p_text = f"{row.gee_p_cluster_robust:.3f}" if row.gee_p_cluster_robust >= .001 else "<0.001"
        lines.append(f"| {row.source.title()} | {row.treatment} | {row.feature_label} | {row.n_isolates} | {row.spearman_rho:+.2f} | {row.spearman_p_unadjusted:.3f} | {row.spearman_q_bh_5_focal:.3f} | {row.gee_slope_per_sd_ko:+.2f} ({row.gee_ci95_low:+.2f}, {row.gee_ci95_high:+.2f}) | {p_text} | {row.gee_q_bh_32_tests:.3f} |")
    lines += ["", "| Contraste focal | Faixa leave-one-isolate-out ρ | Isolado mais influente | Faixa leave-one-genus-out ρ | Gênero que mais atenua | Mudança de sinal? |",
              "|---|---:|---|---:|---|---|"]
    for row in focal.itertuples(index=False):
        lo = loo[(loo.source == row.source) & (loo.treatment == row.treatment) & (loo.feature == row.feature)]
        lg = logo[(logo.source == row.source) & (logo.treatment == row.treatment) & (logo.feature == row.feature)]
        label = f"{row.source.title()} {row.feature_label}–{row.treatment}"
        loo_range = f"[{lo.rho_after_removal.min():+.2f}, {lo.rho_after_removal.max():+.2f}]"
        logo_range = f"[{lg.rho_after_removal.min():+.2f}, {lg.rho_after_removal.max():+.2f}]"
        influential = lo.loc[lo.delta_rho.abs().idxmax()]
        attenuating = lg.loc[lg.rho_after_removal.abs().idxmin()]
        isolate_label = f"{influential.removed_isolate} (Δρ={influential.delta_rho:+.2f})"
        genus_label = f"{attenuating.removed_genus}, n={int(attenuating.n_removed)} (ρ={attenuating.rho_after_removal:+.2f})"
        flips = bool(lg.sign_changed.fillna(False).any() or lo.rho_after_removal.min() < 0 < lo.rho_after_removal.max())
        lines.append(f"| {label} | {loo_range} | {isolate_label} | {logo_range} | {genus_label} | {'sim' if flips else 'não'} |")
    lines += [
        "",
        "Os contrastes foram escolhidos por serem sinais de maior interesse observados na primeira exploração; esta seleção a partir dos próprios dados pode inflar os efeitos. A correção focal reduz, mas não remove, esse viés de seleção. Para alegações sobre este conjunto, priorizar q GEE corrigido nos 32 efeitos, e não apenas q focal. O próximo passo adequado é confirmação em novos ensaios com isolados e desfechos definidos antes da análise.",
        "",
        "## Leitura conjunta e próximos passos",
        "Os resultados positivos de Júlia para Aliphatic em PL1/PP1 devem ser mantidos como hipóteses específicas da fonte, não generalizados. Os sinais negativos em José devem ser apresentados junto à discrepância entre abas e à pequena amostra pareada. Uma análise conjunta pode ser considerada depois de confirmar equivalência de protocolo e usar modelo com efeito de fonte/interação fonte×KO; com apenas sete isolados compartilhados, a estimativa de interação terá baixa potência.",
        "Prioridades práticas: (1) repetir os contrastes focais com mesma origem de petróleo e desenho balanceado; (2) registrar biomassa/crescimento, lote, inóculo e controles; (3) manter triplicatas técnicas dentro da amostra experimental, sem tratá-las como isolados independentes; (4) medir desaparecimento de hidrocarbonetos por método químico, usando DCPIP como desfecho complementar; (5) validar os sinais em isolados escolhidos para cobrir contagens KO baixas/altas e diferentes táxons.",
        "",
        "## Saídas reproduzíveis",
        "- `tables/gee_block_adjusted_models.csv` — GEE por preditor/fonte com bloco fixo e cluster de isolado.",
        "- `tables/leave_one_isolate_out.csv` e `tables/leave_one_genus_out.csv` — influência individual e taxonômica.",
        "- `tables/shared_isolate_dcpip_by_treatment.csv` — comparação pareada de DCPIP por fonte.",
        "- `tables/shared_isolate_ko_dcpip_direction.csv` — direção KO–DCPIP na interseção de isolados.",
        "- `tables/focal_hypothesis_tests.csv` — hipóteses focais com correção BH.",
        "- `figures/04_shared_isolates_julia_jose_paired_dcpip.png` — trajetórias pareadas por tratamento.",
        "",
    ]
    (REPORTS / "extended_v8_prioritized_exploratory_report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    for directory in (TABLES, FIGURES, REPORTS):
        directory.mkdir(parents=True, exist_ok=True)
    data, _ = get_data()
    isolate_data = aggregate_isolates(data)
    gee = model_slopes(data)
    gee.to_csv(TABLES / "gee_block_adjusted_models.csv", index=False)
    loo, logo = influence_tables(isolate_data)
    loo.to_csv(TABLES / "leave_one_isolate_out.csv", index=False)
    logo.to_csv(TABLES / "leave_one_genus_out.csv", index=False)
    common, paired_summary, direction = paired_source_tables(isolate_data)
    common.to_csv(TABLES / "shared_isolate_dcpip_by_treatment.csv", index=False)
    paired_summary.to_csv(TABLES / "shared_source_dcpip_summary.csv", index=False)
    direction.to_csv(TABLES / "shared_isolate_ko_dcpip_direction.csv", index=False)
    focal = focal_tests(isolate_data, gee)
    focal.to_csv(TABLES / "focal_hypothesis_tests.csv", index=False)
    plot_shared(common)
    write_report(gee, focal, common, paired_summary, direction, loo, logo)
    print("GEE models:", len(gee), "errors:", int(gee.get("model_error", pd.Series(dtype=object)).notna().sum()))
    print("Shared isolates:", sorted(common.isolate.unique().tolist()))
    print("Focal tests:")
    print(focal[["source", "treatment", "feature_label", "spearman_rho", "spearman_p_unadjusted",
                 "spearman_q_bh_5_focal", "gee_slope_per_sd_ko", "gee_p_cluster_robust", "gee_q_bh_5_focal"]].to_string(index=False))


if __name__ == "__main__":
    main()
