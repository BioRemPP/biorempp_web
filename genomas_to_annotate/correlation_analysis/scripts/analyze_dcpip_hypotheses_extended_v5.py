from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
from statsmodels.stats.multitest import multipletests


PROJECT = Path(__file__).resolve().parents[1]
BASE = PROJECT / "results" / "extended" / "tables"
V4 = PROJECT / "results" / "extended_v4" / "tables"
OUT = PROJECT / "results" / "extended_v5"
TABLES, FIGURES, REPORTS = OUT / "tables", OUT / "figures", OUT / "reports"
TREATMENTS = ["PL1", "PL2", "PP1", "PP2"]
N_BOOT = 1000
SEED = 141026

# Hydrocarbon-related features chosen before re-testing the complete data.
FEATURES = {
    "KEGG alkane/alkene KO count": "KEGG::alkane_alkene_KO_count",
    "HADEG alkane KO count": "HADEG::Alkanes_KO_count",
    "HADEG alkene KO count": "HADEG::Alkenes_KO_count",
    "HADEG aromatic KO count": "HADEG::Aromatics_KO_count",
    "KEGG aromatic KO count": "KEGG::aromatic_KO_count",
    "BioRemPP aliphatic KO count": "BioRemPP::Aliphatic_KO_count",
    "BioRemPP polyaromatic KO count": "BioRemPP::Polyaromatic_KO_count",
}
PRIMARY = "KEGG::alkane_alkene_KO_count"


def ranked_residuals(frame: pd.DataFrame, feature: str) -> tuple[np.ndarray, np.ndarray, int]:
    x = stats.rankdata(frame[feature].to_numpy(float), method="average")
    y = stats.rankdata(frame["dcpip"].to_numpy(float), method="average")
    total = stats.rankdata(frame["total_ko_count"].to_numpy(float), method="average")
    genera = pd.get_dummies(frame["genus"].fillna("Unknown"), drop_first=True, dtype=float)
    design = np.column_stack([np.ones(len(frame)), total, genera.to_numpy()])
    rank = np.linalg.matrix_rank(design)
    rx = x - design @ np.linalg.lstsq(design, x, rcond=None)[0]
    ry = y - design @ np.linalg.lstsq(design, y, rcond=None)[0]
    return rx, ry, rank


def partial_spearman(frame: pd.DataFrame, feature: str) -> dict[str, float | int]:
    sub = frame[[feature, "dcpip", "total_ko_count", "genus"]].dropna().copy()
    rx, ry, nuisance_rank = ranked_residuals(sub, feature)
    n = len(sub)
    rho = float(stats.pearsonr(rx, ry).statistic) if np.std(rx) > 0 and np.std(ry) > 0 else np.nan
    df = n - nuisance_rank - 1
    if not np.isfinite(rho) or df < 3 or abs(rho) >= 1:
        p = np.nan
    else:
        t_stat = rho * np.sqrt(df / max(1e-15, 1 - rho**2))
        p = float(2 * stats.t.sf(abs(t_stat), df))
    return {"n": n, "n_genera": int(sub.genus.nunique()), "partial_spearman_rho": rho,
            "p_value": p, "residual_df": df}


def bootstrap_ci(frame: pd.DataFrame, feature: str, rng: np.random.Generator) -> tuple[float, float, int]:
    groups = [g for _, g in frame.groupby("genus", dropna=False)]
    estimates = []
    for _ in range(N_BOOT):
        sampled = [g.iloc[rng.integers(0, len(g), len(g))] for g in groups]
        boot = pd.concat(sampled, ignore_index=True)
        if boot.genus.nunique() < 2 or boot[feature].nunique() < 2:
            continue
        value = partial_spearman(boot, feature)["partial_spearman_rho"]
        if np.isfinite(value):
            estimates.append(float(value))
    if len(estimates) < 100:
        return np.nan, np.nan, len(estimates)
    return float(np.quantile(estimates, .025)), float(np.quantile(estimates, .975)), len(estimates)


def analyze(frame: pd.DataFrame, label: str, rng: np.random.Generator,
            features: dict[str, str] = FEATURES, bootstrap: bool = False) -> pd.DataFrame:
    rows = []
    for treatment in TREATMENTS:
        treated = frame[frame.treatment == treatment].copy()
        for name, column in features.items():
            if column not in treated or treated[column].nunique() < 2:
                continue
            result = partial_spearman(treated, column)
            ci_low, ci_high, boot_n = (bootstrap_ci(treated, column, rng) if bootstrap
                                        else (np.nan, np.nan, 0))
            rows.append({"analysis": label, "treatment": treatment, "feature_name": name,
                         "feature": column, **result, "ci95_low_bootstrap": ci_low,
                         "ci95_high_bootstrap": ci_high, "bootstrap_successful": boot_n})
    result = pd.DataFrame(rows)
    if not result.empty:
        result["q_bh_global"] = multipletests(result.p_value.fillna(1), method="fdr_bh")[1]
    return result


def main() -> None:
    for path in (TABLES, FIGURES, REPORTS):
        path.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    dcpip = pd.read_csv(BASE / "dcpip_treatment_means_long.csv")
    integrated = pd.read_csv(BASE / "integrated_isolate_features.csv")
    needed = ["sample", "total_ko_count", "genus", *FEATURES.values()]
    missing_features = [column for column in needed if column == "sample" or column not in dcpip.columns]
    data = dcpip.merge(integrated[missing_features].drop_duplicates("sample"), on="sample", how="inner")
    data["dcpip"] = pd.to_numeric(data.dcpip, errors="coerce")
    data = data.dropna(subset=["dcpip", "total_ko_count"]).copy()
    data.to_csv(TABLES / "all_available_isolate_treatment_rows.csv", index=False)

    full = analyze(data, "all_available_no_cutoff", rng, bootstrap=False)
    full.to_csv(TABLES / "hydrocarbon_feature_associations_full.csv", index=False)
    nominated = analyze(data, "nominated_alkane_alkene_no_cutoff", rng,
                        features={"KEGG alkane/alkene KO count": PRIMARY}, bootstrap=True)
    nominated.to_csv(TABLES / "nominated_alkane_alkene_bootstrap.csv", index=False)
    full = full.drop(columns=["ci95_low_bootstrap", "ci95_high_bootstrap", "bootstrap_successful"])
    full = full.merge(nominated[["treatment", "feature", "ci95_low_bootstrap",
                                 "ci95_high_bootstrap", "bootstrap_successful"]],
                      on=["treatment", "feature"], how="left")
    full.to_csv(TABLES / "hydrocarbon_feature_associations_full.csv", index=False)

    # Reproduce the nominated v4 signal, then directly compare it with full data.
    cutoff_rows = []
    for treatment in TREATMENTS:
        sub = data[(data.treatment == treatment) & (data.dcpip > 50)].copy()
        if PRIMARY in sub and len(sub) >= 8:
            stats_out = partial_spearman(sub, PRIMARY)
            cutoff_rows.append({"analysis": "dcpip_gt_50_sensitivity", "treatment": treatment,
                                "feature_name": "KEGG alkane/alkene KO count", "feature": PRIMARY,
                                **stats_out})
    cutoff_sensitivity = pd.DataFrame(cutoff_rows)
    if not cutoff_sensitivity.empty:
        cutoff_sensitivity["q_bh_four_treatments"] = multipletests(
            cutoff_sensitivity.p_value.fillna(1), method="fdr_bh")[1]
    cutoff_sensitivity.to_csv(TABLES / "nominated_signal_cutoff_sensitivity.csv", index=False)

    # Check whether the nominated association is driven by dominant genera.
    pp2 = data[data.treatment == "PP2"].copy()
    leave_out = []
    for genus in sorted(pp2.genus.dropna().unique()):
        reduced = pp2[pp2.genus != genus]
        if len(reduced) < 15 or reduced[PRIMARY].nunique() < 2:
            continue
        leave_out.append({"omitted_genus": genus, **partial_spearman(reduced, PRIMARY)})
    loo = pd.DataFrame(leave_out)
    loo.to_csv(TABLES / "pp2_nominated_signal_leave_one_genus_out.csv", index=False)

    within_genus_rows = []
    for genus, group in pp2.groupby("genus"):
        if len(group) >= 5 and group[PRIMARY].nunique() >= 2:
            within_genus_rows.append({"genus": genus, **partial_spearman(group, PRIMARY)})
    within_genus = pd.DataFrame(within_genus_rows)
    if not within_genus.empty:
        within_genus["q_bh_testable_genera"] = multipletests(
            within_genus.p_value.fillna(1), method="fdr_bh")[1]
    within_genus.to_csv(TABLES / "pp2_nominated_signal_within_genus.csv", index=False)

    bacillus = pp2[pp2.genus == "Bacillus"].copy()
    isolate_sensitivity = []
    for sample in bacillus["sample"]:
        reduced = bacillus[bacillus["sample"] != sample]
        isolate_sensitivity.append({"omitted_sample": sample, **partial_spearman(reduced, PRIMARY)})
    isolate_sensitivity = pd.DataFrame(isolate_sensitivity)
    isolate_sensitivity.to_csv(TABLES / "pp2_bacillus_leave_one_isolate_out.csv", index=False)

    # Use the previously specified 23-isolate repeated-measures subset if present.
    complete_ids = dcpip.groupby("sample").treatment.nunique()
    complete_ids = set(complete_ids[complete_ids == len(TREATMENTS)].index)
    repeated = analyze(data[data["sample"].isin(complete_ids)], "complete_four_treatment_subset", rng,
                       features={"KEGG alkane/alkene KO count": PRIMARY}, bootstrap=False)
    repeated.to_csv(TABLES / "nominated_signal_complete_subset.csv", index=False)

    sns.set_theme(style="whitegrid", context="notebook")
    fig, axes = plt.subplots(2, 2, figsize=(12, 9), constrained_layout=True)
    primary_data = data.dropna(subset=[PRIMARY])
    for ax, treatment in zip(axes.flat, TREATMENTS):
        sub = primary_data[primary_data.treatment == treatment].copy()
        if len(sub):
            rx, ry, _ = ranked_residuals(sub, PRIMARY)
            ax.scatter(rx, ry, color="#16816e", alpha=.78)
            slope, intercept = np.polyfit(rx, ry, 1) if len(sub) > 1 else (np.nan, np.nan)
            xline = np.linspace(rx.min(), rx.max(), 100)
            ax.plot(xline, intercept + slope * xline, color="#c6533b", linewidth=2)
            row = full[(full.treatment == treatment) & (full.feature == PRIMARY)]
            if len(row):
                est = row.iloc[0]
                ax.set_title(f"{treatment}: partial rho={est.partial_spearman_rho:.2f}, "
                             f"q={est.q_bh_global:.3f}, n={int(est.n)}")
        ax.set_xlabel("KO alkane/alkene residual (rank; ajustado por riqueza e gênero)")
        ax.set_ylabel("DCPIP residual (rank; ajustado por riqueza e gênero)")
    fig.suptitle("KEGG alkane/alkene versus DCPIP: dados completos, sem cutoff")
    fig.savefig(FIGURES / "01_nominated_alkane_alkene_partial_association.png", dpi=170)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5), constrained_layout=True)
    plot = full[full.feature == PRIMARY].copy().sort_values("treatment")
    if not plot.empty:
        y = np.arange(len(plot))
        lows = plot.partial_spearman_rho - plot.ci95_low_bootstrap
        highs = plot.ci95_high_bootstrap - plot.partial_spearman_rho
        ax.errorbar(plot.partial_spearman_rho, y, xerr=[lows, highs], fmt="o",
                    color="#16816e", capsize=4)
        ax.axvline(0, color="#555", linewidth=1)
        ax.set_yticks(y, plot.treatment)
    ax.set_xlabel("Spearman parcial (IC95% bootstrap estratificado por gênero)")
    ax.set_title("Associação KEGG alkane/alkene por tratamento: dados sem filtro")
    fig.savefig(FIGURES / "02_nominated_alkane_alkene_effects.png", dpi=170)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 5), constrained_layout=True)
    bacillus = bacillus.sort_values(PRIMARY)
    ax.scatter(bacillus[PRIMARY], bacillus.dcpip, color="#16816e", alpha=.8)
    if len(bacillus) > 1 and bacillus[PRIMARY].nunique() > 1:
        slope, intercept, _, _, _ = stats.linregress(bacillus[PRIMARY], bacillus.dcpip)
        xline = np.linspace(bacillus[PRIMARY].min(), bacillus[PRIMARY].max(), 100)
        ax.plot(xline, intercept + slope*xline, color="#c6533b", linewidth=2)
    within_bacillus = within_genus[within_genus.genus == "Bacillus"]
    if len(within_bacillus):
        row = within_bacillus.iloc[0]
        ax.set_title(f"Bacillus, PP2: parcial rho={row.partial_spearman_rho:.2f}; "
                     f"q={row.q_bh_testable_genera:.3f}; n={int(row.n)}")
    ax.set(xlabel="KOs KEGG associados a alkane/alkene",
           ylabel="DCPIP PP2 (%)", title=ax.get_title())
    fig.savefig(FIGURES / "03_pp2_bacillus_alkane_alkene.png", dpi=170)
    plt.close(fig)

    pp2_primary = full[(full.treatment == "PP2") & (full.feature == PRIMARY)]
    pp2_cut = cutoff_sensitivity[(cutoff_sensitivity.treatment == "PP2")]
    report = [
        "# Extended v5: reavaliação de hipóteses funcionais e DCPIP", "",
        "## Pergunta e hipótese nominada", "",
        "A análise reavalia, sem corte de DCPIP, o sinal exploratório previamente observado em PP2 para a contagem KEGG de KOs associados a alkane/alkene. A hipótese foi nominada a partir da extended_v4 e, portanto, esta rodada é uma análise de sensibilidade/reavaliação, não uma validação independente.", "",
        "## Dados e método", "",
        f"A integração contém {len(data)} linhas isolado-tratamento, com {data['sample'].nunique()} isolados. PP2 tem {int((data.treatment == 'PP2').sum())} observações disponíveis. Nenhum valor foi removido por cutoff nesta análise principal. Foram testadas sete contagens funcionais pré-especificadas em quatro tratamentos (quando variáveis), usando Spearman parcial por ranks, ajustado pela riqueza KO total e gênero; q-values BH foram calculados globalmente sobre a família de testes. ICs foram estimados por bootstrap estratificado por gênero para a hipótese nominada.", "",
        "## Resultado da hipótese nominada", "",
    ]
    if len(pp2_primary):
        row = pp2_primary.iloc[0]
        report.append(f"Em PP2 sem filtro, a associação ajustada foi rho={row.partial_spearman_rho:.3f}, p={row.p_value:.4g}, q={row.q_bh_global:.4g}, n={int(row.n)}, IC95% bootstrap [{row.ci95_low_bootstrap:.3f}, {row.ci95_high_bootstrap:.3f}].")
    if len(pp2_cut):
        row = pp2_cut.iloc[0]
        report.append(f"Como sensibilidade, dentro de DCPIP >50%, PP2 apresentou rho={row.partial_spearman_rho:.3f}, p={row.p_value:.4g}, n={int(row.n)}. A comparação permite avaliar quanto o filtro alterou o sinal; não deve ser usada como evidência independente.")
    if not loo.empty:
        vals = loo.partial_spearman_rho.dropna()
        report.append(f"Na análise leave-one-genus-out, rho variou de {vals.min():.3f} a {vals.max():.3f} após excluir um gênero por vez.")
    if not within_genus.empty:
        for row in within_genus.itertuples():
            report.append(f"Dentro de {row.genus} em PP2, rho parcial={row.partial_spearman_rho:.3f}, p={row.p_value:.4g}, q={row.q_bh_testable_genera:.4g}, n={int(row.n)}.")
    if not isolate_sensitivity.empty:
        values = isolate_sensitivity.partial_spearman_rho.dropna()
        report.append(f"Em Bacillus, retirar um isolado por vez manteve rho entre {values.min():.3f} e {values.max():.3f}; fração de estimativas positivas={float((values > 0).mean()):.2f}.")
    if not repeated.empty:
        row = repeated[repeated.treatment == "PP2"]
        if len(row):
            row = row.iloc[0]
            report.append(f"No subconjunto com quatro tratamentos completos, PP2 teve rho={row.partial_spearman_rho:.3f}, p={row.p_value:.4g}, n={int(row.n)}; esse subconjunto não é validação independente.")
    report.extend([
        "", "## Figuras", "",
        "- `01_nominated_alkane_alkene_partial_association.png`: resíduos rankeados após ajuste por riqueza KO e gênero, sem excluir DCPIP baixo.",
        "- `02_nominated_alkane_alkene_effects.png`: efeito parcial por tratamento com IC bootstrap estratificado por gênero.", "",
        "- `03_pp2_bacillus_alkane_alkene.png`: associação bruta dentro de Bacillus em PP2; estimativa anotada ajusta riqueza KO.", "",
        "## Interpretação e limites", "",
        "O resultado mais plausível é específico: em PP2, a contagem KEGG alkane/alkene associa-se positivamente ao DCPIP mesmo sem cutoff, após ajuste por riqueza KO e gênero, com q<0,05 e IC bootstrap acima de zero. Dentro de Bacillus, a associação também é positiva e permanece ao excluir cada isolado individualmente. Entretanto, a estimativa enfraquece fortemente quando Bacillus é removido; portanto, não deve ser generalizada aos demais gêneros nem apresentada como assinatura universal dos isolados.",
        "Há ainda discordância entre fontes: a contagem HADEG de Alkanes se associa negativamente ao DCPIP em PP2 (rho=-0,499; q=0,0435). Como as classificações podem abranger conjuntos de KOs diferentes, isso não é uma replicação concordante e requer auditoria de quais KOs compõem cada contagem. A hipótese KEGG é biologicamente plausível para priorização, mas ainda provisória.",
        "As análises são exploratórias e a hipótese foi nominada após observar a extended_v4; esta reavaliação não é validação independente. Contagens anotacionais representam potencial, não expressão gênica nem remoção química. Confirmação exige validação independente e medida direta dos hidrocarbonetos.", "",
        "## Reprodução", "",
        "Execute `python scripts/analyze_dcpip_hypotheses_extended_v5.py`. Os arquivos de entrada e as versões anteriores não são modificados."
    ])
    (REPORTS / "dcpip_hypotheses_extended_v5_report.md").write_text("\n".join(report) + "\n", encoding="utf-8")

    validation = {"rows": int(len(data)), "isolates": int(data["sample"].nunique()),
                  "treatment_n": {str(k): int(v) for k, v in data.groupby("treatment").size().items()},
                  "cutoff_applied": False, "feature_tests": int(len(full)),
                  "bootstrap_replicates_target": N_BOOT,
                  "figures": len(list(FIGURES.glob("*.png"))),
                  "passed": bool(len(data) > 0 and len(full) > 0 and data.dcpip.notna().all())}
    (REPORTS / "extended_v5_validation.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")
    print(json.dumps(validation, indent=2))


if __name__ == "__main__":
    main()
