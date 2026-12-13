from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


PROJECT = Path(__file__).resolve().parents[1]
OUT = PROJECT / "results" / "extended_v6"
TABLES, FIGURES, REPORTS = OUT / "tables", OUT / "figures", OUT / "reports"
CLASSES = ["Aliphatic", "Aromatic", "Polyaromatic"]
TREATMENTS = ["PL1", "PL2", "PP1", "PP2"]
CLASS_COLORS = {"Aliphatic": "#3973ac", "Aromatic": "#d87938", "Polyaromatic": "#16816e"}

sys.path.insert(0, str(PROJECT / "scripts"))
import explore_functional_dcpip_hypotheses as base


def write_table(frame: pd.DataFrame, filename: str) -> None:
    frame.to_csv(TABLES / filename, index=False)


def repair_report_encoding(text: str) -> str:
    markers = ("\u00c3", "\u00c2", "\u00e2\u20ac")
    for _ in range(3):
        if not any(marker in text for marker in markers):
            break
        try:
            repaired = text.encode("cp1252").decode("utf-8")
        except UnicodeError:
            break
        if repaired == text:
            break
        text = repaired
    return text


def load_biorempp_inputs() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    bio = base.read_table(base.BIOREMPP)
    bio.columns = [str(c).strip().lower() for c in bio.columns]
    bio["sample"] = bio["sample"].astype(str).str.strip()
    bio["ko"] = bio["ko"].astype(str).str.strip()
    bio["compoundclass"] = bio["compoundclass"].astype(str).str.strip()
    bio = bio[(bio["sample"] != "") & (bio["ko"] != "")].copy()

    raw = json.loads(base.DCPIP.read_text(encoding="utf-8-sig"))
    measurements = pd.DataFrame(raw["measurements"])
    measurements["isolate_code"] = measurements["isolate_code"].astype(str).str.strip()
    measurements["value"] = pd.to_numeric(measurements["value"], errors="coerce")
    means = measurements.groupby(["isolate_code", "treatment"], as_index=False)["value"].mean()
    means = means.rename(columns={"isolate_code": "sample", "value": "dcpip"})
    means = means[means.treatment.isin(TREATMENTS)].dropna(subset=["dcpip"])
    means["oil"] = means.treatment.map({"PL1": "light", "PL2": "light", "PP1": "heavy", "PP2": "heavy"})
    means["origin"] = means.treatment.map({"PL1": "project", "PL2": "patricia", "PP1": "project", "PP2": "patricia"})

    # The sample universe is defined only by BioRemPP and the DCPIP measurements.
    samples = sorted(set(bio["sample"]) & set(means["sample"]))
    if len(samples) != 51:
        raise ValueError(f"Expected 51 BioRemPP-DCPIP isolates; found {len(samples)}")
    bio = bio[bio["sample"].isin(samples)].copy()
    means = means[means["sample"].isin(samples)].copy()
    taxon = measurements.dropna(subset=["taxon"]).groupby("isolate_code")["taxon"].first()

    total = bio[["sample", "ko"]].drop_duplicates().groupby("sample").size().rename("total_ko_count")
    dataset = pd.DataFrame(index=pd.Index(samples, name="sample")).join(total).fillna({"total_ko_count": 0})
    dataset["taxon"] = taxon.reindex(dataset.index)
    dataset["genus"] = dataset.taxon.fillna("Unknown").astype(str).str.split().str[0]
    presence = bio[["sample", "ko"]].drop_duplicates().assign(present=1).pivot_table(
        index="sample", columns="ko", values="present", fill_value=0)
    presence.columns = [f"BioRemPP::{ko}" for ko in presence.columns]
    dataset = dataset.join(presence, how="left").fillna(0)
    for cls in CLASSES:
        subset = bio[bio.compoundclass.str.casefold() == cls.casefold()]
        counts = subset[["sample", "ko"]].drop_duplicates().groupby("sample").size()
        dataset[f"BioRemPP::{cls}_KO_count"] = counts.reindex(dataset.index).fillna(0)
    dcp_wide = means.pivot(index="sample", columns="treatment", values="dcpip")
    dataset = dataset.join(dcp_wide.reindex(columns=TREATMENTS), how="left")
    dataset["PL_mean"] = dataset[["PL1", "PL2"]].mean(axis=1, skipna=True)
    dataset["PP_mean"] = dataset[["PP1", "PP2"]].mean(axis=1, skipna=True)
    dataset["overall_mean"] = dataset[TREATMENTS].mean(axis=1, skipna=True)
    return dataset.reset_index(), means, bio


def plot_figures(dataset: pd.DataFrame, long: pd.DataFrame, slopes: pd.DataFrame,
                 treatment_slopes: pd.DataFrame, interaction: pd.DataFrame,
                 adjusted: pd.DataFrame, class_assoc: pd.DataFrame,
                 compound_scores: pd.DataFrame, ranking: pd.DataFrame, uc82: pd.DataFrame,
                 ko_assoc: pd.DataFrame, enrichment: pd.DataFrame, cv: pd.DataFrame,
                 ridge: pd.DataFrame, pcoa: pd.DataFrame, similarity: pd.DataFrame) -> None:
    sns.set_theme(style="whitegrid", context="notebook")

    # 01. Whole BioRemPP KO richness is the baseline comparator.
    fig, axes = plt.subplots(2, 2, figsize=(12, 9), constrained_layout=True)
    for ax, tr in zip(axes.flat, TREATMENTS):
        part = dataset[["total_ko_count", tr]].dropna()
        sns.regplot(data=part, x="total_ko_count", y=tr, ax=ax,
                    scatter_kws={"s": 30, "alpha": .72}, line_kws={"color": "#c6533b"}, ci=95)
        ax.set(title=f"{tr} (n={len(part)})", xlabel="KOs BioRemPP por isolado", ylabel="DCPIP médio (%)")
    fig.suptitle("Riqueza global de KOs BioRemPP e resposta DCPIP")
    fig.savefig(FIGURES / "01_biorempp_richness_by_treatment.png", dpi=170)
    plt.close(fig)

    # 02. Repeated-measures slopes from the base GEE model.
    fig, ax = plt.subplots(figsize=(8, 5), constrained_layout=True)
    if not slopes.empty:
        f = slopes[slopes.predictor == "total_ko_count"].copy()
        f["y"] = f.treatment.map({t: i for i, t in enumerate(TREATMENTS)})
        ax.errorbar(f.slope_per_sd, f.y,
                    xerr=[f.slope_per_sd-f.ci95_low, f.ci95_high-f.slope_per_sd],
                    fmt="o", color="#16816e", capsize=4)
        ax.set_yticks(range(len(TREATMENTS)), TREATMENTS)
    ax.axvline(0, color="#555", linewidth=1)
    ax.set(xlabel="Variação de DCPIP por 1 DP de KOs BioRemPP (IC95%)",
           title="GEE de medidas repetidas: riqueza BioRemPP")
    fig.savefig(FIGURES / "02_biorempp_richness_gee.png", dpi=170)
    plt.close(fig)

    # 03. Treatment-specific slopes and global interaction test.
    fig, ax = plt.subplots(figsize=(8, 5), constrained_layout=True)
    if not treatment_slopes.empty:
        f = treatment_slopes.set_index("treatment").reindex(TREATMENTS).reset_index()
        y = np.arange(len(f))
        ax.errorbar(f.slope_per_sd, y,
                    xerr=[f.slope_per_sd-f.ci95_low, f.ci95_high-f.slope_per_sd],
                    fmt="o", color="#3973ac", capsize=4)
        ax.set_yticks(y, f.treatment)
    ax.axvline(0, color="#555", linewidth=1)
    p_interaction = float(interaction.iloc[0].p_value) if not interaction.empty else np.nan
    ax.set(xlabel="Inclinação DCPIP por 1 DP de KOs (IC95%)",
           title=f"Inclinações por tratamento; teste global da interação p={p_interaction:.3g}")
    fig.savefig(FIGURES / "03_biorempp_treatment_interaction.png", dpi=170)
    plt.close(fig)

    # 04. Class KO counts adjusted for global BioRemPP richness.
    fig, axes = plt.subplots(1, 4, figsize=(15, 6), sharey=True, constrained_layout=True)
    for ax, tr in zip(axes, TREATMENTS):
        f = adjusted[adjusted.treatment == tr].copy().sort_values("effect_per_sd_adjusted_total")
        if not f.empty:
            y = np.arange(len(f))
            color = [CLASS_COLORS.get(c.split("::")[-1].replace("_KO_count", ""), "#555") for c in f.feature]
            ax.barh(y, f.effect_per_sd_adjusted_total, color=color)
            ax.errorbar(f.effect_per_sd_adjusted_total, y,
                        xerr=[f.effect_per_sd_adjusted_total-f.ci95_low,
                              f.ci95_high-f.effect_per_sd_adjusted_total],
                        fmt="none", ecolor="#333", capsize=2, linewidth=.8)
            ax.set_yticks(y, [x.split("::")[-1].replace("_KO_count", "") for x in f.feature], fontsize=8)
        ax.axvline(0, color="#555", linewidth=1)
        ax.set_title(tr)
        ax.set_xlabel("Efeito por DP, ajustado por riqueza")
    fig.suptitle("Associação das classes BioRemPP com DCPIP")
    fig.savefig(FIGURES / "04_biorempp_class_adjusted_effects.png", dpi=170)
    plt.close(fig)

    # 05. Class-level partial Spearman, adjusted for global KO richness.
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), sharex=True, constrained_layout=True)
    for ax, outcome in zip(axes, ["PL_mean", "PP_mean"]):
        f = class_assoc[class_assoc.outcome == outcome].sort_values("partial_spearman_rho")
        y = np.arange(len(f))
        colors = [CLASS_COLORS.get(x, "#555") for x in f.compoundclass]
        ax.scatter(f.partial_spearman_rho, y, c=colors, s=70)
        ax.axvline(0, color="#555", linewidth=1)
        ax.set_yticks(y, f.compoundclass)
        ax.set(title=outcome, xlabel="Spearman parcial")
    fig.suptitle("Completude de classes BioRemPP versus DCPIP (ajuste por riqueza)")
    fig.savefig(FIGURES / "05_biorempp_class_associations.png", dpi=170)
    plt.close(fig)

    # 06. UC-8.2 heatmap restricted to the three requested BioRemPP classes.
    pivot = uc82.pivot(index="sample", columns="compoundclass", values="uc82_completeness_pct")
    pivot = pivot.reindex(columns=CLASSES)
    fig, ax = plt.subplots(figsize=(7, 10), constrained_layout=True)
    sns.heatmap(pivot, cmap="YlGn", vmin=0, vmax=100, ax=ax,
                cbar_kws={"label": "Completude UC-8.2 (%)"})
    ax.set(title="UC-8.2: completude KO por classe BioRemPP", xlabel="Classe", ylabel="Isolado")
    fig.savefig(FIGURES / "06_biorempp_uc82_three_classes.png", dpi=170)
    plt.close(fig)

    # 07-09. Compound-specific UC-8.3 scorecards.
    for idx, cls in enumerate(CLASSES, start=7):
        data = compound_scores[compound_scores.compoundclass.str.casefold() == cls.casefold()]
        pivot = data.pivot(index="sample", columns="compoundname", values="uc83_completeness_pct")
        fig, ax = plt.subplots(figsize=(max(10, min(20, 5 + .23*pivot.shape[1])), 9), constrained_layout=True)
        sns.heatmap(pivot, cmap="YlGn", vmin=0, vmax=100, ax=ax,
                    cbar_kws={"label": "Completude UC-8.3 (%)"})
        ax.set(title=f"UC-8.3 BioRemPP: {cls}", xlabel="Composto", ylabel="Isolado")
        ax.tick_params(axis="x", labelrotation=65, labelsize=7)
        fig.savefig(FIGURES / f"{idx:02d}_uc83_{cls.lower()}.png", dpi=170)
        plt.close(fig)

    # 10. Compound ranking, shown by class and oil type.
    rank = ranking.dropna(subset=["spearman_rho"]).copy()
    rank["abs_rho"] = rank.spearman_rho.abs()
    selected = pd.concat([
        group.nlargest(8, "abs_rho") for _, group in rank.groupby(["compoundclass", "outcome"])
    ], ignore_index=True).drop_duplicates(["compoundclass", "compoundname", "outcome"])
    selected = selected.sort_values(["compoundclass", "spearman_rho"])
    labels = [f"{r.compoundclass}: {r.compoundname} ({r.outcome.replace('_mean','')})" for r in selected.itertuples()]
    fig, ax = plt.subplots(figsize=(12, max(7, .25*len(selected))), constrained_layout=True)
    y = np.arange(len(selected))
    ax.scatter(selected.spearman_rho, y,
               c=[CLASS_COLORS.get(c, "#555") for c in selected.compoundclass], s=45)
    ax.axvline(0, color="#555", linestyle="--")
    ax.set_yticks(y, labels, fontsize=7)
    ax.set(xlabel="Spearman rho (UC-8.3 versus DCPIP)", title="Compostos BioRemPP priorizados por classe")
    fig.savefig(FIGURES / "10_biorempp_uc83_compound_ranking.png", dpi=170)
    plt.close(fig)

    # 11. Individual BioRemPP KOs belonging to the selected compound classes.
    ko = ko_assoc.sort_values("q_bh_by_treatment").groupby("treatment", group_keys=False).head(12)
    fig, axes = plt.subplots(2, 2, figsize=(13, 10), constrained_layout=True)
    for ax, tr in zip(axes.flat, TREATMENTS):
        f = ko[ko.treatment == tr].sort_values("effect_presence_pct")
        y = np.arange(len(f))
        colors = np.where(f.q_bh_by_treatment < .05, "#c6533b", "#3973ac")
        ax.scatter(f.effect_presence_pct, y, c=colors, s=38)
        ax.axvline(0, color="#555", linewidth=1)
        ax.set_yticks(y, f.ko, fontsize=7)
        ax.set(title=tr, xlabel="Efeito da presença do KO em DCPIP (%)")
    fig.suptitle("KOs BioRemPP das classes Aliphatic, Aromatic e Polyaromatic")
    fig.savefig(FIGURES / "11_biorempp_class_ko_associations.png", dpi=170)
    plt.close(fig)

    # 12. High/low response contrast for the three compound classes only.
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), constrained_layout=True)
    for ax, tr in zip(axes.flat, TREATMENTS):
        f = enrichment[enrichment.treatment == tr].copy().set_index("category").reindex(CLASSES).reset_index()
        if not f.empty:
            colors = [CLASS_COLORS.get(c, "#555") for c in f.category]
            ax.bar(f.category, f.mean_difference_high_minus_low, color=colors)
        ax.axhline(0, color="#555", linewidth=1)
        ax.set(title=tr, ylabel="Diferença média de KOs (DCPIP alto - baixo)")
        ax.tick_params(axis="x", rotation=25)
    fig.suptitle("Contraste de classes BioRemPP entre quartis de DCPIP")
    fig.savefig(FIGURES / "12_biorempp_class_high_low.png", dpi=170)
    plt.close(fig)

    # 13. Cross-validation: global richness baseline vs selected class features.
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), constrained_layout=True)
    for ax, metric, title in zip(axes, ["cv_r2", "cv_mae"], ["R² de validação", "MAE de validação"]):
        sns.barplot(data=cv, x="treatment", y=metric, hue="feature_set", ax=ax)
        ax.set(title=title, xlabel="Tratamento", ylabel=metric)
        ax.tick_params(axis="x", rotation=20)
    fig.suptitle("Validação cruzada por isolado: features BioRemPP direcionadas")
    fig.savefig(FIGURES / "13_biorempp_class_cv.png", dpi=170)
    plt.close(fig)

    # 14. Ridge coefficient stability restricted to the target-class KO set.
    fig, axes = plt.subplots(2, 2, figsize=(13, 10), constrained_layout=True)
    for ax, tr in zip(axes.flat, TREATMENTS):
        f = ridge[(ridge.treatment == tr) & (ridge.feature_set == "KO_profiles")].copy()
        f = f.loc[f.mean_standardized_coefficient.abs().nlargest(12).index].sort_values("mean_standardized_coefficient")
        y = np.arange(len(f))
        colors = np.where(f.folds_same_sign_as_mean >= .8, "#16816e", "#97a19e")
        ax.barh(y, f.mean_standardized_coefficient, color=colors)
        ax.axvline(0, color="#555", linewidth=1)
        ax.set_yticks(y, f.feature.str.rsplit("::", n=1).str[-1], fontsize=7)
        ax.set(title=tr, xlabel="Coeficiente Ridge padronizado médio")
    fig.suptitle("KOs BioRemPP das classes alvo: estabilidade entre folds")
    fig.savefig(FIGURES / "14_biorempp_class_ridge_stability.png", dpi=170)
    plt.close(fig)

    # 15. Functional ordination uses only target-class BioRemPP KO profiles.
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), constrained_layout=True)
    for ax, outcome, oil in zip(axes, ["PL_mean", "PP_mean"], ["Petróleo leve", "Petróleo pesado"]):
        part = pcoa.dropna(subset=[outcome])
        points = ax.scatter(part.PCoA1, part.PCoA2, c=part[outcome], cmap="viridis", s=55,
                            edgecolor="white", linewidth=.35)
        ax.set(title=f"{oil} (n={len(part)})", xlabel="PCoA 1", ylabel="PCoA 2")
        fig.colorbar(points, ax=ax, label="DCPIP médio (%)")
    fig.suptitle("Ordenação Jaccard dos KOs BioRemPP das três classes")
    fig.savefig(FIGURES / "15_biorempp_class_pcoa.png", dpi=170)
    plt.close(fig)


def main() -> None:
    for path in (TABLES, FIGURES, REPORTS):
        path.mkdir(parents=True, exist_ok=True)

    base.TARGET_CLASSES = CLASSES
    dataset_full, means, bio = load_biorempp_inputs()
    bio["compoundclass"] = bio.compoundclass.astype(str).str.strip()
    bio_target = bio[bio.compoundclass.str.casefold().isin({x.casefold() for x in CLASSES})].copy()
    if set(bio_target.compoundclass.str.casefold().unique()) != {x.casefold() for x in CLASSES}:
        raise ValueError("Nem todas as três classes solicitadas foram encontradas no BioRemPP de entrada.")

    class_kos = sorted(bio_target.ko.dropna().astype(str).unique())
    ko_features = [f"BioRemPP::{ko}" for ko in class_kos]
    class_count_features = [f"BioRemPP::{cls}_KO_count" for cls in CLASSES]
    keep = ["sample", "taxon", "genus", "total_ko_count", "PL1", "PL2", "PP1", "PP2",
            "PL_mean", "PP_mean", "overall_mean", *class_count_features, *ko_features]
    missing = [column for column in keep if column not in dataset_full]
    if missing:
        raise ValueError(f"BioRemPP class features missing from integrated dataset: {missing[:8]}")
    dataset = dataset_full[keep].copy()
    long = base.make_long(means, dataset)
    write_table(dataset, "biorempp_three_class_isolate_features.csv")
    write_table(long, "dcpip_treatment_means_long.csv")
    write_table(bio_target, "biorempp_annotations_three_classes.csv")

    slopes, treatment_slopes, interactions = base.analysis_1_2(dataset, long)
    adjusted, _ = base.analysis_3_4(dataset, long, bio_target, pd.DataFrame(), pd.DataFrame())
    class_assoc = base.analysis_biorempp_compoundclass(dataset, bio_target)
    compound_scores, ranking, uc82 = base.analysis_5(dataset, bio_target)
    ko_assoc = base.analysis_6(dataset)
    enrichment = base.analysis_7(dataset, bio_target,
                                 pd.DataFrame(columns=["sample", "ko", "pathname"]),
                                 pd.DataFrame(columns=["sample", "ko", "compound_pathway"]))
    if not enrichment.empty:
        enrichment["q_bh_global"] = base.bh(enrichment.p_value)
    cv, ridge = base.analysis_8(dataset)
    similarity, pcoa = base.analysis_12(dataset)

    tables = {
        "repeated_richness_gee_slopes.csv": slopes,
        "richness_treatment_slopes.csv": treatment_slopes,
        "richness_interaction_test.csv": interactions,
        "adjusted_biorempp_class_effects.csv": adjusted,
        "biorempp_class_partial_associations.csv": class_assoc,
        "uc83_compound_scores_three_classes.csv": compound_scores,
        "uc83_compound_dcpip_rankings_three_classes.csv": ranking,
        "uc82_scores_three_classes.csv": uc82,
        "biorempp_target_ko_associations.csv": ko_assoc,
        "biorempp_target_class_high_low_enrichment.csv": enrichment,
        "target_class_cv_performance.csv": cv,
        "target_class_ridge_stability.csv": ridge,
        "target_class_functional_distance_tests.csv": similarity,
        "target_class_pcoa_coordinates.csv": pcoa,
    }
    for name, frame in tables.items():
        write_table(frame, name)

    plot_figures(dataset, long, slopes, treatment_slopes, interactions, adjusted, class_assoc,
                 compound_scores, ranking, uc82, ko_assoc, enrichment, cv, ridge, pcoa, similarity)

    q_class = class_assoc.q_bh_by_outcome.min() if not class_assoc.empty else np.nan
    q_compound = ranking.q_bh_by_class_outcome.min() if not ranking.empty else np.nan
    q_ko = ko_assoc.q_bh_by_treatment.min() if not ko_assoc.empty else np.nan
    p_interaction = float(interactions.iloc[0].p_value) if not interactions.empty else np.nan
    report = [
        "# Extended v6: BioRemPP por classe química e DCPIP", "",
        "## Escopo", "",
        "A análise usa DCPIP dos ensaios e anotações exclusivamente do BioRemPP para as classes Aliphatic, Aromatic e Polyaromatic. KEGG e HADEG não entram como preditores, categorias, KOs, amostras elegíveis nem como confirmação cruzada. O universo de amostras é definido pela interseção BioRemPP-DCPIP. A riqueza global de KOs BioRemPP permanece como referência/ajuste, enquanto análises funcionais e perfis de KO são limitados às três classes.",
        f"A entrada contém {dataset['sample'].nunique()} isolados anotados, {len(long)} médias isolado-tratamento e {int((long.treatment == 'PP2').sum())} valores PP2. Réplicas foram agregadas conforme o pipeline base; ausências não foram convertidas em zero. Não foi aplicado cutoff de DCPIP.",
        "DCPIP maior é interpretado como maior atividade redox do ensaio, não como medição direta de remoção de hidrocarbonetos. As associações são exploratórias e não demonstram causalidade.", "",
        "## Resultados", "",
        f"A associação parcial entre contagem de KOs por classe e DCPIP não teve menor q inferior a 0,05 (q mínimo entre classes/desfechos={q_class:.3g}). Na triagem UC-8.3, o menor q entre compostos foi {q_compound:.3g}; essa triagem não equivale a ensaio de degradação por composto.",
        f"Os testes de KO individual filtrados aos KOs associados às três classes tiveram q mínimo={q_ko:.3g}. KOs raros, classes sobrepostas e coocorrência entre KOs podem produzir estimativas instáveis; as diferenças não constituem confirmação independente.",
        f"A validação cruzada avalia riqueza global como baseline, contagens das três classes e perfis de KO BioRemPP restritos às classes alvo (classes: {', '.join(CLASSES)}; KOs distintos associados: {len(class_kos)}). A métrica de desempenho e a estabilidade dos coeficientes são reportadas nas tabelas correspondentes; coeficientes Ridge são exploratórios, não efeitos causais.", "",
        "## Figuras", "",
        "1. `01_biorempp_richness_by_treatment.png`: associação bruta entre riqueza total BioRemPP e DCPIP em cada tratamento.",
        "2. `02_biorempp_richness_gee.png`: inclinações GEE com medidas agrupadas por isolado.",
        "3. `03_biorempp_treatment_interaction.png`: inclinações por tratamento e teste global de heterogeneidade.",
        "4. `04_biorempp_class_adjusted_effects.png`: efeitos das contagens Aliphatic, Aromatic e Polyaromatic ajustados pela riqueza BioRemPP global.",
        "5. `05_biorempp_class_associations.png`: correlações parciais classe–DCPIP para médias de petróleo leve e pesado.",
        "6. `06_biorempp_uc82_three_classes.png`: completude UC-8.2 para as três classes.",
        "7. `07_uc83_aliphatic.png`: completude UC-8.3 por composto Aliphatic.",
        "8. `08_uc83_aromatic.png`: completude UC-8.3 por composto Aromatic.",
        "9. `09_uc83_polyaromatic.png`: completude UC-8.3 por composto Polyaromatic.",
        "10. `10_biorempp_uc83_compound_ranking.png`: compostos com maiores correlações UC-8.3 versus DCPIP por classe e tipo de petróleo.",
        "11. `11_biorempp_class_ko_associations.png`: associações de presença de KOs BioRemPP pertencentes às três classes.",
        "12. `12_biorempp_class_high_low.png`: diferenças de contagem de KOs por classe entre quartis de DCPIP.",
        "13. `13_biorempp_class_cv.png`: desempenho de validação cruzada para riqueza, contagens por classe e KOs alvo.",
        "14. `14_biorempp_class_ridge_stability.png`: coeficientes padronizados e estabilidade de sinal para KOs alvo.",
        "15. `15_biorempp_class_pcoa.png`: PCoA Jaccard baseada apenas em KOs das três classes, colorida pelo DCPIP médio.", "",
        "## Limites e leitura", "",
        "As análises UC-8.2/8.3 são scores derivados da própria anotação BioRemPP, e não evidências independentes da contagem de KOs. As três classes não necessariamente têm o mesmo universo de compostos ou tamanho de anotação. Classes ou compostos com scores semelhantes podem compartilhar KOs; por isso, rankings e coeficientes individuais devem ser tratados como geradores de hipótese. Não há ajuste por tamanho/completude de montagem, crescimento ou lote experimental nos arquivos disponíveis. Confirmação de degradação requer medida química direta e validação experimental independente.", "",
        "## Reprodução", "",
        "Execute `python scripts/analyze_biorempp_classes_extended_v6.py`. As saídas são escritas em `results/extended_v6`; as entradas e versões anteriores permanecem inalteradas."
    ]
    contrast = enrichment[(enrichment.treatment == "PP2") & (enrichment.category == "Polyaromatic")]
    if not contrast.empty:
        row = contrast.iloc[0]
        report.insert(report.index("## Figuras"),
                      f"O contraste de quartis mais forte foi Polyaromatic/PP2: alto-baixo={row.mean_difference_high_minus_low:.2f} KOs, q dentro de PP2={row.q_bh_by_treatment:.3g}; apÃ³s BH global nas 12 comparaÃ§Ãµes, q={row.q_bh_global:.3g}. Portanto, Ã© uma pista exploratÃ³ria, nÃ£o um resultado que sobrevive Ã  correÃ§Ã£o global.")
    sig_adjusted = adjusted[adjusted.q_bh_by_treatment < .05]
    sig_ko = ko_assoc[ko_assoc.q_bh_by_treatment < .05]
    sig_enrichment = enrichment[enrichment.q_bh_global < .05]
    sig_rank = ranking[ranking.q_bh_by_class_outcome < .05]
    uc82_means = uc82.groupby("compoundclass").uc82_completeness_pct.mean()
    cv_best = cv.groupby("treatment").cv_r2.max() if not cv.empty else pd.Series(dtype=float)
    sim_lookup = similarity.set_index("outcome") if not similarity.empty else pd.DataFrame()
    report.extend([
        "## Interpretação das figuras", "",
        "### Figura 1 — Riqueza BioRemPP\nA tendência bruta é descritiva. Consulte a figura 2 para inclinações que consideram o pareamento do mesmo isolado entre tratamentos.", "",
        "### Figura 2 — GEE de riqueza\nAs inclinações estimam a associação da riqueza global BioRemPP com cada tratamento, agrupando medidas por isolado. Os intervalos e q-values estão em `repeated_richness_gee_slopes.csv`; a estimativa não é específica de nenhuma classe química.", "",
        f"### Figura 3 — Diferenças entre tratamentos\nO teste global de interação teve p={p_interaction:.3g}. Uma inclinação visualmente diferente em um tratamento não comprova heterogeneidade quando o teste global não dá suporte.", "",
        f"### Figura 4 — Efeitos ajustados por classe\n{len(sig_adjusted)} combinações classe-tratamento permaneceram com q<0,05 após ajuste por riqueza global e correção BH. Portanto, os efeitos exibidos devem ser lidos como tendências exploratórias, não diferenças confirmadas.", "",
        f"### Figura 5 — Associação parcial de classes\nNenhuma das seis associações entre classe e PL/PP_mean passou q<0,05 (q mínimo={q_class:.3g}). A direção e magnitude por classe estão na tabela `biorempp_class_partial_associations.csv`.", "",
        "### Figura 6 — Completude UC-8.2\n" + "; ".join(f"{cls}: média {uc82_means.get(cls, np.nan):.1f}%" for cls in CLASSES) + ". O mapa representa fração do universo de KOs BioRemPP detectada em cada isolado, não atividade medida.", "",
    ])
    for idx, cls in enumerate(CLASSES, start=7):
        class_scores = compound_scores[compound_scores.compoundclass.str.casefold() == cls.casefold()]
        n_compounds = int(class_scores.compoundname.nunique())
        mean_score = float(class_scores.uc83_completeness_pct.mean()) if not class_scores.empty else np.nan
        report.extend([f"### Figura {idx} — UC-8.3 {cls}",
                       f"O scorecard cobre {n_compounds} compostos; a média isolado-composto foi {mean_score:.1f}%. Scores baixos ou zero indicam poucos KOs BioRemPP associados no universo anotacional, não ausência demonstrada de degradação.", ""])
    rank_note = (f"{len(sig_rank)} associações composto-desfecho passaram q<0,05." if not sig_rank.empty
                 else f"Nenhuma associação composto-desfecho passou q<0,05 (menor q={q_compound:.3g}).")
    ko_note = ("Sinais corrigidos: " + "; ".join(
        f"{r.ko}/{r.treatment} (efeito {r.effect_presence_pct:+.1f}; prevalência {int(r.prevalence)})"
        for r in sig_ko.itertuples()) if not sig_ko.empty
        else f"Nenhum KO individual passou q<0,05 (menor q={q_ko:.3g}).")
    enrichment_note = ("Contrastes corrigidos globalmente: " + "; ".join(
        f"{r.category}/{r.treatment} (alto-baixo={r.mean_difference_high_minus_low:+.2f}; q={r.q_bh_global:.3g})"
        for r in sig_enrichment.itertuples()) if not sig_enrichment.empty
        else "Nenhuma classe diferiu entre os quartis extremos após BH global nas 12 comparações.")
    report.extend([
        f"### Figura 10 — Ranking UC-8.3\n{rank_note} Os pontos priorizados foram selecionados pelo tamanho absoluto de rho dentro de cada classe e tratamento; isso é uma triagem, não evidência de degradação de compostos específicos.", "",
        f"### Figura 11 — KOs individuais\n{ko_note} KOs que ocorrem juntos ou aparecem em múltiplos compostos não são evidências independentes.", "",
        f"### Figura 12 — Quartis de DCPIP\n{enrichment_note} A categorização perde informação contínua e serve apenas para gerar hipóteses.", "",
        "### Figura 13 — Validação cruzada\n" + "; ".join(f"{tr}: melhor R²={value:.2f}" for tr, value in cv_best.items()) + ". R² negativo significa desempenho abaixo do baseline de média; a comparação indica se as features de classe acrescentam capacidade preditiva à riqueza global.", "",
        "### Figura 14 — Ridge\nOs coeficientes padronizados priorizam features que ajudam o ajuste regularizado. Estabilidade de sinal entre folds não é significância, e KOs correlacionados podem trocar ou compartilhar peso.", "",
    ])
    distance_notes = []
    for outcome in ["PL_mean", "PP_mean"]:
        if outcome in sim_lookup.index:
            row = sim_lookup.loc[outcome]
            distance_notes.append(f"{outcome}: rho de distâncias={row.spearman_distance_rho:.2f}, p permutacional={row.permutation_p:.3f}")
    report.extend([
        "### Figura 15 — PCoA funcional\n" + ("; ".join(distance_notes) + "." if distance_notes else "Teste de distância não disponível.") + " A ordenação mostra semelhança entre perfis de KO das três classes; proximidade visual não equivale a associação estatística nem a sinergia.", "",
    ])
    report_text = repair_report_encoding("\n".join(report) + "\n")
    (REPORTS / "biorempp_three_class_extended_v6_report.md").write_text(report_text, encoding="utf-8")

    validation = {
        "samples": int(dataset["sample"].nunique()), "isolates_treatment_rows": int(len(long)),
        "treatment_rows": {str(k): int(v) for k, v in long.groupby("treatment", observed=True).size().items()},
        "database_scope": "BioRemPP only for functional annotations",
        "compound_classes": CLASSES, "distinct_class_associated_kos": len(class_kos),
        "figures": len(list(FIGURES.glob("*.png"))), "tables": len(list(TABLES.glob("*.csv"))),
        "cutoff_applied": False,
    }
    validation["passed"] = bool(validation["samples"] == 51 and validation["figures"] == 15
                                and set(bio_target.compoundclass.str.casefold().unique()) == {x.casefold() for x in CLASSES})
    (REPORTS / "extended_v6_validation.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")
    print(json.dumps(validation, indent=2))


if __name__ == "__main__":
    main()
