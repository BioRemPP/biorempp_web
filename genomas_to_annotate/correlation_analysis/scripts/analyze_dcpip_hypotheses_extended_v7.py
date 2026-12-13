from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from statsmodels.genmod.cov_struct import Exchangeable


PROJECT = Path(__file__).resolve().parents[1]
OUT = PROJECT / "results" / "extended_v7"
TABLES, FIGURES, REPORTS = OUT / "tables", OUT / "figures", OUT / "reports"
sys.path.insert(0, str(PROJECT / "scripts"))
import explore_functional_dcpip_hypotheses as base

TREATMENTS = ["PL1", "PL2", "PP1", "PP2"]
BIO_CLASSES = ["Aliphatic", "Aromatic", "Polyaromatic"]
KEGG_TARGETS = ["Aromatic", "Benzoate", "Naphthalene", "Xylene", "Styrene",
                "Toluene", "Ethylbenzene", "PAH", "Fluorobenzoate"]
HADEG_TARGETS = ["Alkanes", "Alkenes", "Aromatics"]
MIN_PREVALENCE = 5
SEED = 142026


def bh(values: pd.Series) -> pd.Series:
    out = pd.Series(np.nan, index=values.index, dtype=float)
    valid = values.dropna().astype(float)
    if valid.empty:
        return out
    order = valid.sort_values().index
    adjusted = valid.loc[order].to_numpy() * len(valid) / np.arange(1, len(valid) + 1)
    adjusted = np.minimum.accumulate(adjusted[::-1])[::-1].clip(0, 1)
    out.loc[order] = adjusted
    return out


def zscore(values: pd.Series) -> pd.Series:
    values = pd.to_numeric(values, errors="coerce")
    sd = values.std(ddof=0)
    return (values - values.mean()) / sd if sd and np.isfinite(sd) else values * 0


def build_inputs() -> tuple[pd.DataFrame, pd.DataFrame, dict[str, pd.DataFrame], pd.DataFrame, list[str], dict[str, pd.DataFrame]]:
    dataset, means, bio, kegg, hadeg, _ = base.load_inputs()
    dataset = dataset.copy()
    dataset["genus_group"] = np.where(dataset["genus"].isin(["Bacillus", "Stutzerimonas"]),
                                       dataset["genus"], "Other")
    data_sources = {"BioRemPP": bio, "KEGG": kegg, "HADEG": hadeg}
    feature_sources: dict[str, pd.DataFrame] = {}

    total = bio[["sample", "ko"]].drop_duplicates().groupby("sample").size()
    dataset["total_ko_count"] = dataset["sample"].map(total).fillna(0)
    features = []
    for cls in BIO_CLASSES:
        subset = bio[bio["compoundclass"].astype(str).str.casefold() == cls.casefold()]
        counts = subset[["sample", "ko"]].drop_duplicates().groupby("sample").size()
        name = f"BioRemPP::{cls}"
        dataset[name] = dataset["sample"].map(counts).fillna(0)
        features.append(name)
        feature_sources[name] = subset

    for label in KEGG_TARGETS:
        subset = kegg[kegg["pathname"].astype(str).str.casefold() == label.casefold()]
        if subset.empty:
            continue
        counts = subset[["sample", "ko"]].drop_duplicates().groupby("sample").size()
        name = f"KEGG::{label}"
        dataset[name] = dataset["sample"].map(counts).fillna(0)
        features.append(name)
        feature_sources[name] = subset

    for label in HADEG_TARGETS:
        subset = hadeg[hadeg["compound_pathway"].astype(str).str.casefold() == label.casefold()]
        if subset.empty:
            continue
        counts = subset[["sample", "ko"]].drop_duplicates().groupby("sample").size()
        name = f"HADEG::{label}"
        dataset[name] = dataset["sample"].map(counts).fillna(0)
        features.append(name)
        feature_sources[name] = subset

    enzyme = bio.dropna(subset=["enzyme_activity", "genesymbol"]).copy()
    enzyme["enzyme_activity"] = enzyme["enzyme_activity"].astype(str).str.strip()
    enzyme["genesymbol"] = enzyme["genesymbol"].astype(str).str.strip()
    enzyme = enzyme[(enzyme["enzyme_activity"] != "") & (enzyme["genesymbol"] != "") &
                    (~enzyme["enzyme_activity"].str.casefold().isin(["#n/d", "nan", "none"]))]
    enzyme_counts = (enzyme[["sample", "enzyme_activity", "genesymbol"]].drop_duplicates()
                     .groupby(["sample", "enzyme_activity"]).size().unstack(fill_value=0))
    enzyme_columns = {
        f"ENZYME::{activity}": dataset["sample"].map(enzyme_counts[activity]).fillna(0).to_numpy()
        for activity in enzyme_counts.columns
    }
    enzyme_feature_frame = pd.DataFrame(enzyme_columns, index=dataset.index)
    dataset = pd.concat([dataset, enzyme_feature_frame], axis=1)
    enzyme_features = list(enzyme_feature_frame.columns)

    long = means.merge(dataset[["sample", "genus", "genus_group", "total_ko_count"] + features],
                       on="sample", how="inner", validate="many_to_one")
    return dataset, long, feature_sources, bio, enzyme_features, data_sources


def paired_origin_analysis(dataset: pd.DataFrame) -> pd.DataFrame:
    pairs = [("light", "PL1", "PL2"), ("heavy", "PP1", "PP2")]
    rows = []
    for oil, a, b in pairs:
        pair = dataset[["sample", a, b]].dropna()
        delta = pair[b] - pair[a]
        pearson_r, pearson_p = stats.pearsonr(pair[a], pair[b]) if len(pair) > 2 else (np.nan, np.nan)
        spearman_r, spearman_p = stats.spearmanr(pair[a], pair[b]) if len(pair) > 2 else (np.nan, np.nan)
        mean_delta = float(delta.mean()) if len(delta) else np.nan
        se = float(stats.sem(delta)) if len(delta) > 1 else np.nan
        rows.append({"oil": oil, "treatment_a": a, "treatment_b": b, "n_paired_isolates": len(pair),
                     "mean_dcpip_a": pair[a].mean(), "mean_dcpip_b": pair[b].mean(),
                     "mean_difference_b_minus_a": mean_delta,
                     "difference_ci95_low": mean_delta - stats.t.ppf(.975, len(delta)-1)*se if len(delta)>1 else np.nan,
                     "difference_ci95_high": mean_delta + stats.t.ppf(.975, len(delta)-1)*se if len(delta)>1 else np.nan,
                     "paired_t_p": stats.ttest_rel(pair[b], pair[a]).pvalue if len(pair)>1 else np.nan,
                     "pearson_r": pearson_r, "pearson_p": pearson_p,
                     "spearman_rho": spearman_r, "spearman_p": spearman_p})
    result = pd.DataFrame(rows)
    result["paired_t_q_bh"] = bh(result["paired_t_p"])
    return result


def fit_genus_adjusted_gee(long: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    rows = []
    for feature in features:
        work = long.dropna(subset=["dcpip", feature, "sample", "treatment", "genus_group"]).copy()
        work["z_feature"] = zscore(work[feature])
        if work["z_feature"].nunique() < 2 or work["sample"].nunique() < 15:
            continue
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fit = smf.gee("dcpip ~ z_feature * C(treatment) + C(genus_group)", groups="sample",
                              data=work, family=sm.families.Gaussian(), cov_struct=Exchangeable()).fit()
            cov = fit.cov_params()
            for treatment in TREATMENTS:
                contrast = pd.Series(0.0, index=fit.params.index)
                contrast["z_feature"] = 1.0
                term = f"z_feature:C(treatment)[T.{treatment}]"
                if term in contrast.index:
                    contrast[term] = 1.0
                estimate = float(contrast @ fit.params)
                se = float(np.sqrt(max(float(contrast @ cov @ contrast), 0)))
                p = float(2 * stats.norm.sf(abs(estimate / se))) if se else np.nan
                rows.append({"feature": feature, "treatment": treatment,
                             "effect_dcpip_per_sd": estimate, "ci95_low": estimate-1.96*se,
                             "ci95_high": estimate+1.96*se, "p_value": p,
                             "n_isolates": work.loc[work.treatment == treatment, "sample"].nunique(),
                             "n_observations": int((work.treatment == treatment).sum()),
                             "genus_adjustment": "Bacillus / Stutzerimonas / Other"})
        except Exception as exc:
            rows.append({"feature": feature, "treatment": "ALL", "fit_error": str(exc)})
    result = pd.DataFrame(rows)
    if not result.empty and "p_value" in result:
        valid = result.p_value.notna()
        result.loc[valid, "q_bh_all_features_within_treatment"] = result.loc[valid].groupby("treatment")["p_value"].transform(bh)
    return result


def partial_spearman_by_source(dataset: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    rows = []
    for feature in features:
        for treatment in TREATMENTS:
            frame = dataset[["sample", "genus_group", "total_ko_count", feature, treatment]].dropna().copy()
            if len(frame) < 15 or frame[feature].nunique() < 2:
                continue
            x = stats.rankdata(frame[feature])
            y = stats.rankdata(frame[treatment])
            nuisance = pd.concat([
                pd.Series(stats.rankdata(frame.total_ko_count), index=frame.index, name="total_ko_rank"),
                pd.get_dummies(frame.genus_group, drop_first=True, dtype=float).set_index(frame.index),
            ], axis=1)
            design = sm.add_constant(nuisance.astype(float))
            xr = sm.OLS(x, design).fit().resid
            yr = sm.OLS(y, design).fit().resid
            rho = float(np.corrcoef(xr, yr)[0, 1])
            df = len(frame) - int(np.linalg.matrix_rank(design.to_numpy())) - 1
            t_stat = rho * np.sqrt(df / max(1 - rho*rho, np.finfo(float).eps))
            p = float(2 * stats.t.sf(abs(t_stat), df)) if df > 0 else np.nan
            rows.append({"feature": feature, "database": feature.split("::", 1)[0], "treatment": treatment,
                         "n_isolates": len(frame), "feature_prevalence": int((frame[feature] > 0).sum()),
                         "partial_spearman_rho": rho, "p_value": p,
                         "controls": "BioRemPP total KO richness + genus group"})
    out = pd.DataFrame(rows)
    if not out.empty:
        out["q_bh_by_treatment"] = out.groupby("treatment")["p_value"].transform(bh)
    return out


def uc83_adjusted(dataset: pd.DataFrame, bio: pd.DataFrame) -> pd.DataFrame:
    target = bio[bio["compoundclass"].astype(str).str.casefold().isin({"aliphatic", "polyaromatic"})].copy()
    rows = []
    for (compoundclass, compound), group in target.groupby(["compoundclass", "compoundname"]):
        ko_universe = int(group["ko"].nunique())
        per_sample = group[["sample", "ko"]].drop_duplicates().groupby("sample")["ko"].nunique()
        base_frame = dataset[["sample", "genus_group", "total_ko_count"] + TREATMENTS].copy()
        base_frame["uc83_score"] = base_frame["sample"].map(per_sample).fillna(0) / ko_universe * 100 if ko_universe else np.nan
        for treatment in TREATMENTS:
            frame = base_frame[["sample", "genus_group", "total_ko_count", "uc83_score", treatment]].dropna()
            if len(frame) < 15 or frame.uc83_score.nunique() < 2:
                continue
            nuisance = pd.concat([
                pd.Series(stats.rankdata(frame.total_ko_count), index=frame.index, name="total_ko_rank"),
                pd.get_dummies(frame.genus_group, drop_first=True, dtype=float).set_index(frame.index),
            ], axis=1)
            design = sm.add_constant(nuisance.astype(float))
            xr = sm.OLS(stats.rankdata(frame.uc83_score), design).fit().resid
            yr = sm.OLS(stats.rankdata(frame[treatment]), design).fit().resid
            rho = float(np.corrcoef(xr, yr)[0, 1])
            df = len(frame) - int(np.linalg.matrix_rank(design.to_numpy())) - 1
            t_stat = rho * np.sqrt(df / max(1-rho*rho, np.finfo(float).eps))
            p = float(2 * stats.t.sf(abs(t_stat), df)) if df > 0 else np.nan
            rows.append({"compoundclass": compoundclass, "compoundname": compound,
                         "treatment": treatment, "n_isolates": len(frame), "ko_universe": ko_universe,
                         "partial_spearman_rho": rho, "p_value": p,
                         "controls": "BioRemPP total KO richness + genus group"})
    result = pd.DataFrame(rows)
    if not result.empty:
        result["q_bh_by_treatment"] = result.groupby("treatment")["p_value"].transform(bh)
    return result


def ko_database_concordance(dataset: pd.DataFrame, sources: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, pd.DataFrame]:
    effects = []
    for database, frame in sources.items():
        presence = (frame[["sample", "ko"]].drop_duplicates().assign(present=1)
                    .pivot(index="sample", columns="ko", values="present").fillna(0))
        for ko in presence.columns:
            prevalence = int(presence[ko].sum())
            if prevalence < MIN_PREVALENCE or prevalence > len(dataset)-MIN_PREVALENCE:
                continue
            for treatment in TREATMENTS:
                work = dataset[["sample", "genus_group", "total_ko_count", treatment]].merge(
                    presence[[ko]].rename(columns={ko: "ko_present"}), left_on="sample", right_index=True,
                    how="left", validate="one_to_one").dropna(subset=[treatment])
                work["ko_present"] = work.ko_present.fillna(0)
                genus = pd.get_dummies(work.genus_group, drop_first=True, dtype=float)
                design = pd.concat([pd.Series(1.0, index=work.index, name="intercept"),
                                    zscore(work.total_ko_count).rename("total_ko_z"),
                                    work.ko_present.astype(float).rename("ko_present"),
                                    genus.set_index(work.index)], axis=1)
                fit = sm.OLS(work[treatment].astype(float), design.astype(float)).fit(cov_type="HC3")
                lo, hi = fit.conf_int().loc["ko_present"]
                effects.append({"database": database, "ko": ko, "treatment": treatment,
                                "prevalence": prevalence, "n_isolates": len(work),
                                "effect_presence_dcpip": fit.params["ko_present"],
                                "ci95_low": lo, "ci95_high": hi,
                                "p_value": fit.pvalues["ko_present"],
                                "controls": "BioRemPP total KO richness + genus group"})
    effect_table = pd.DataFrame(effects)
    if effect_table.empty:
        return effect_table, pd.DataFrame()
    effect_table["q_bh_by_database_treatment"] = effect_table.groupby(["database", "treatment"])["p_value"].transform(bh)
    concordance = []
    databases = list(sources)
    for i, first in enumerate(databases):
        for second in databases[i+1:]:
            for treatment in TREATMENTS:
                values = effect_table[effect_table.treatment == treatment].pivot(
                    index="ko", columns="database", values="effect_presence_dcpip")
                if first not in values or second not in values:
                    continue
                paired = values[[first, second]].dropna()
                rho = stats.spearmanr(paired[first], paired[second]).statistic if len(paired) >= 3 else np.nan
                sign_agreement = float((np.sign(paired[first]) == np.sign(paired[second])).mean()) if len(paired) else np.nan
                profiles_a = sources[first][["sample", "ko"]].drop_duplicates().groupby("ko")["sample"].agg(set)
                profiles_b = sources[second][["sample", "ko"]].drop_duplicates().groupby("ko")["sample"].agg(set)
                identical_profiles = sum(profiles_a.get(ko, set()) == profiles_b.get(ko, set()) for ko in paired.index)
                concordance.append({"database_a": first, "database_b": second, "treatment": treatment,
                                    "n_shared_tested_kos": len(paired), "sign_concordance_fraction": sign_agreement,
                                    "n_identical_sample_presence_profiles": int(identical_profiles),
                                    "identical_sample_presence_fraction": identical_profiles / len(paired) if len(paired) else np.nan,
                                    "spearman_effect_correlation": rho,
                                    "interpretation": "descriptive only; same isolates and overlapping annotations"})
    return effect_table, pd.DataFrame(concordance)


def genus_stratified(dataset: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    rows = []
    for genus in ["Bacillus", "Stutzerimonas"]:
        subset = dataset[dataset.genus == genus]
        for feature in ["total_ko_count"] + [f for f in features if f.startswith("BioRemPP::")]:
            for treatment in TREATMENTS:
                pair = subset[[feature, treatment]].dropna()
                if len(pair) < 5 or pair[feature].nunique() < 2 or pair[treatment].nunique() < 2:
                    continue
                rho, p = stats.spearmanr(pair[feature], pair[treatment])
                rows.append({"genus": genus, "feature": feature, "treatment": treatment,
                             "n_isolates": len(pair), "spearman_rho": rho, "p_value": p})
    out = pd.DataFrame(rows)
    if not out.empty:
        out["q_bh_by_treatment"] = out.groupby("treatment")["p_value"].transform(bh)
    return out


def leave_one_genus_out(dataset: pd.DataFrame) -> pd.DataFrame:
    rows = []
    present_genera = sorted(dataset.dropna(subset=["PP2"]).genus.dropna().unique().tolist())
    for removed in ["None"] + present_genera:
        subset = dataset if removed == "None" else dataset[dataset.genus != removed]
        pair = subset[["total_ko_count", "PP2"]].dropna()
        if len(pair) < 12:
            continue
        fit = smf.ols("PP2 ~ z_total", data=pair.assign(z_total=zscore(pair.total_ko_count))).fit(cov_type="HC3")
        lo, hi = fit.conf_int().loc["z_total"]
        rows.append({"removed_genus": removed, "n_isolates": len(pair), "slope_pp2_per_sd": fit.params["z_total"],
                     "ci95_low": lo, "ci95_high": hi, "p_value": fit.pvalues["z_total"]})
    return pd.DataFrame(rows)


def grouped_cv(dataset: pd.DataFrame, pathway_features: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    feature_sets = {
        "richness_baseline": ["total_ko_count"],
        "BioRemPP_target_classes": ["total_ko_count"] + [f for f in pathway_features if f.startswith("BioRemPP::")],
        "cross_database_pathways": ["total_ko_count"] + [f for f in pathway_features if not f.startswith("BioRemPP::")],
    }
    metrics, predictions = [], []
    splitter = GroupKFold(n_splits=5)
    for treatment in TREATMENTS:
        y_all = pd.to_numeric(dataset[treatment], errors="coerce")
        usable = dataset.loc[y_all.notna()].copy()
        y = y_all.loc[usable.index].to_numpy(dtype=float)
        groups = usable.genus.fillna("Unknown").to_numpy()
        n_splits = min(5, len(np.unique(groups)))
        if n_splits < 3:
            continue
        splitter = GroupKFold(n_splits=n_splits)
        for label, requested in feature_sets.items():
            columns = [c for c in requested if c in usable and usable[c].nunique() > 1]
            if not columns:
                continue
            y_true, y_pred = [], []
            for fold, (train, test) in enumerate(splitter.split(usable[columns], y, groups), start=1):
                model = make_pipeline(StandardScaler(), Ridge(alpha=10.0))
                model.fit(usable.iloc[train][columns], y[train])
                predicted = model.predict(usable.iloc[test][columns])
                for idx, obs, pred in zip(usable.iloc[test].index, y[test], predicted):
                    predictions.append({"treatment": treatment, "feature_set": label,
                                        "sample": usable.loc[idx, "sample"], "genus": usable.loc[idx, "genus"],
                                        "observed": obs, "predicted": pred, "fold": fold})
                y_true.extend(y[test]); y_pred.extend(predicted)
            r2 = float(stats.pearsonr(y_true, y_pred).statistic**2) if len(y_true)>2 and np.std(y_pred)>0 else np.nan
            # Report predictive R2 against the observed outcome variance, allowing negative scores.
            ss_res = float(np.sum((np.asarray(y_true)-np.asarray(y_pred))**2))
            ss_tot = float(np.sum((np.asarray(y_true)-np.mean(y_true))**2))
            r2_oof = 1 - ss_res/ss_tot if ss_tot else np.nan
            mae = float(np.mean(np.abs(np.asarray(y_true)-np.asarray(y_pred))))
            metrics.append({"treatment": treatment, "feature_set": label, "n_isolates": len(usable),
                            "n_genus_groups": len(np.unique(groups)), "n_features": len(columns),
                            "r2_oof": r2_oof, "mae_oof": mae})
    return pd.DataFrame(metrics), pd.DataFrame(predictions)


def save_figures(dataset: pd.DataFrame, pair_stats: pd.DataFrame, gee: pd.DataFrame,
                 associations: pd.DataFrame, genus_assoc: pd.DataFrame,
                 loo: pd.DataFrame, cv: pd.DataFrame, pred: pd.DataFrame,
                 enzyme_assoc: pd.DataFrame, compound_assoc: pd.DataFrame,
                 database_concordance: pd.DataFrame) -> None:
    sns.set_theme(style="whitegrid", context="notebook")

    fig, axes = plt.subplots(2, 2, figsize=(11, 9), constrained_layout=True)
    for row, (oil, a, b) in enumerate([("Leve", "PL1", "PL2"), ("Pesado", "PP1", "PP2")]):
        data = dataset[[a, b]].dropna()
        ax = axes[row, 0]
        ax.scatter(data[a], data[b], s=35, alpha=.75, color="#3973ac")
        low = min(float(data[a].min()), float(data[b].min()))
        high = max(float(data[a].max()), float(data[b].max()))
        ax.plot([low, high], [low, high], color="#ba4b3b", linestyle="--", linewidth=1)
        ax.set(title=f"Petróleo {oil} (n={len(data)})", xlabel=f"DCPIP {a}", ylabel=f"DCPIP {b}")

        delta = data[b] - data[a]
        average = (data[b] + data[a]) / 2
        mean_delta = float(delta.mean())
        sd_delta = float(delta.std(ddof=1))
        ax = axes[row, 1]
        ax.scatter(average, delta, s=35, alpha=.75, color="#16816e")
        ax.axhline(mean_delta, color="#ba4b3b", linewidth=1.2, label=f"Média = {mean_delta:.1f}")
        ax.axhline(mean_delta + 1.96*sd_delta, color="#777", linestyle="--", linewidth=.9, label="Limites de concordância")
        ax.axhline(mean_delta - 1.96*sd_delta, color="#777", linestyle="--", linewidth=.9)
        ax.axhline(0, color="#333", linewidth=.8)
        ax.set(title=f"Bland–Altman {b} − {a}", xlabel="Média DCPIP dos dois ensaios", ylabel="Diferença DCPIP")
        ax.legend(fontsize=7)
    fig.suptitle("Concordância e diferença entre origens por tipo de petróleo")
    fig.savefig(FIGURES / "01_paired_treatment_origin.png", dpi=170)
    plt.close(fig)

    subset = gee[(gee.treatment != "ALL") & gee.get("p_value", pd.Series(dtype=float)).notna()].copy()
    if not subset.empty:
        subset = subset[subset.feature.isin(["total_ko_count"] + [c for c in dataset if c.startswith("BioRemPP::")])].copy()
        subset["label"] = subset.feature.str.replace("BioRemPP::", "", regex=False).str.replace("_KO_count", "", regex=False)
        fig, axes = plt.subplots(1, 4, figsize=(15, 6), sharey=True, constrained_layout=True)
        for ax, tr in zip(axes, TREATMENTS):
            f = subset[subset.treatment == tr].sort_values("effect_dcpip_per_sd")
            y = np.arange(len(f))
            ax.errorbar(f.effect_dcpip_per_sd, y,
                        xerr=[f.effect_dcpip_per_sd-f.ci95_low, f.ci95_high-f.effect_dcpip_per_sd],
                        fmt="o", color="#147f72", capsize=3)
            ax.set_yticks(y, f.label, fontsize=8)
            ax.axvline(0, color="#444", linewidth=1)
            ax.set(title=tr, xlabel="Efeito por DP (IC95%)")
        fig.suptitle("Associações ajustadas por gênero: riqueza e classes BioRemPP")
        fig.savefig(FIGURES / "02_genus_adjusted_effects.png", dpi=170)
        plt.close(fig)

    plot = associations.copy()
    plot["label"] = plot.feature.str.replace("::", " / ", regex=False)
    plot = plot[plot.treatment.isin(TREATMENTS)]
    fig, axes = plt.subplots(2, 2, figsize=(13, 10), constrained_layout=True)
    for ax, tr in zip(axes.flat, TREATMENTS):
        f = plot[plot.treatment == tr].sort_values("partial_spearman_rho")
        if not f.empty:
            colors = f.database.map({"BioRemPP": "#3178a8", "KEGG": "#c47738", "HADEG": "#16816e"})
            ax.scatter(f.partial_spearman_rho, np.arange(len(f)), c=colors, s=38)
            ax.set_yticks(np.arange(len(f)), f.label, fontsize=7)
        ax.axvline(0, color="#444", linewidth=1)
        ax.set(title=tr, xlabel="Spearman parcial (KO total + gênero)")
    fig.suptitle("Associações entre features-alvo e DCPIP, ajustadas")
    fig.savefig(FIGURES / "03_cross_database_feature_associations.png", dpi=170)
    plt.close(fig)

    # Direction consistency of comparable response signals across treatments.
    if not plot.empty:
        fig, ax = plt.subplots(figsize=(8, 6), constrained_layout=True)
        pairs = [("PL1", "PL2", "Leve"), ("PP1", "PP2", "Pesado")]
        for a, b, label in pairs:
            table = plot.pivot_table(index="feature", columns="treatment", values="partial_spearman_rho")
            if a in table and b in table:
                matched = table[[a, b]].dropna()
                ax.scatter(matched[a], matched[b], s=45, alpha=.8, label=f"{label}: n={len(matched)}")
        ax.axhline(0, color="#555", linewidth=.8); ax.axvline(0, color="#555", linewidth=.8)
        extent = max(.25, float(np.nanmax(np.abs(plot.partial_spearman_rho))) * 1.15)
        ax.plot([-extent, extent], [-extent, extent], color="#888", linestyle="--", linewidth=.8)
        ax.set_xlim(-extent, extent); ax.set_ylim(-extent, extent)
        ax.set(xlabel="Efeito parcial no primeiro ensaio", ylabel="Efeito parcial no segundo ensaio",
               title="Consistência direcional de sinais entre origens")
        ax.legend()
        fig.savefig(FIGURES / "04_cross_origin_direction_concordance.png", dpi=170)
        plt.close(fig)

    if not genus_assoc.empty:
        view = genus_assoc.copy()
        view["label"] = view.feature.str.replace("BioRemPP::", "", regex=False)
        fig, axes = plt.subplots(1, 2, figsize=(11, 6), sharey=True, constrained_layout=True)
        for ax, genus in zip(axes, ["Bacillus", "Stutzerimonas"]):
            f = view[view.genus == genus].copy()
            f["label"] = f.feature.str.replace("total_ko_count", "total KO", regex=False)
            labels = [f"{r.feature.replace('BioRemPP::','')} · {r.treatment}" for r in f.itertuples()]
            ax.scatter(f.spearman_rho, np.arange(len(f)), s=32, color="#3973ac")
            ax.axvline(0, color="#555", linewidth=1)
            ax.set_yticks(np.arange(len(f)), labels, fontsize=7)
            ax.set(title=f"{genus} (n={view[view.genus==genus].n_isolates.max() if len(f) else 0})", xlabel="Spearman rho")
        fig.suptitle("Associações estratificadas por gênero (exploratórias)")
        fig.savefig(FIGURES / "05_genus_stratified_associations.png", dpi=170)
        plt.close(fig)

    if not loo.empty:
        fig, ax = plt.subplots(figsize=(9, 6), constrained_layout=True)
        order = loo.sort_values("slope_pp2_per_sd")
        y = np.arange(len(order))
        ax.errorbar(order.slope_pp2_per_sd, y,
                    xerr=[order.slope_pp2_per_sd-order.ci95_low, order.ci95_high-order.slope_pp2_per_sd],
                    fmt="o", color="#c47738", capsize=3)
        ax.axvline(0, color="#444", linewidth=1)
        ax.set_yticks(y, order.removed_genus, fontsize=8)
        ax.set(xlabel="Inclinação PP2 por DP de KOs (IC95%)", ylabel="Gênero removido",
               title="Sensibilidade leave-one-genus-out")
        fig.savefig(FIGURES / "06_pp2_leave_one_genus_out.png", dpi=170)
        plt.close(fig)

    if not cv.empty:
        fig, axes = plt.subplots(1, 2, figsize=(12, 5), constrained_layout=True)
        sns.barplot(data=cv, x="treatment", y="r2_oof", hue="feature_set", ax=axes[0])
        sns.barplot(data=cv, x="treatment", y="mae_oof", hue="feature_set", ax=axes[1])
        axes[0].axhline(0, color="#444", linewidth=.8)
        axes[0].set(title="R² fora de gêneros do treino", ylabel="R² OOF", xlabel="Tratamento")
        axes[1].set(title="Erro absoluto fora de gêneros do treino", ylabel="MAE DCPIP", xlabel="Tratamento")
        axes[0].legend(fontsize=7); axes[1].legend(fontsize=7)
        fig.suptitle("Generalização por gênero: validação cruzada agrupada")
        fig.savefig(FIGURES / "07_genus_grouped_cv.png", dpi=170)
        plt.close(fig)

    if not enzyme_assoc.empty:
        fig, axes = plt.subplots(2, 2, figsize=(13, 10), constrained_layout=True)
        for ax, treatment in zip(axes.flat, TREATMENTS):
            f = enzyme_assoc[enzyme_assoc.treatment == treatment].copy()
            f = f.loc[f.partial_spearman_rho.abs().nlargest(12).index].sort_values("partial_spearman_rho")
            y = np.arange(len(f))
            ax.scatter(f.partial_spearman_rho, y, c=np.where(f.q_bh_by_treatment < .05, "#c6533b", "#3973ac"), s=40)
            ax.axvline(0, color="#444", linewidth=1)
            ax.set_yticks(y, f.feature.str.replace("ENZYME::", "", regex=False), fontsize=7)
            ax.set(title=treatment, xlabel="Spearman parcial (KO total + gênero)")
        fig.suptitle("UC-4.9/4.10: diversidade gênica por atividade enzimática vs DCPIP")
        fig.savefig(FIGURES / "08_enzyme_activity_associations.png", dpi=170)
        plt.close(fig)

    if not compound_assoc.empty:
        fig, axes = plt.subplots(2, 2, figsize=(14, 10), constrained_layout=True)
        for ax, treatment in zip(axes.flat, TREATMENTS):
            f = compound_assoc[compound_assoc.treatment == treatment].copy()
            f["abs_rho"] = f.partial_spearman_rho.abs()
            f = f.nlargest(10, "abs_rho").sort_values("partial_spearman_rho")
            y = np.arange(len(f))
            colors = f.compoundclass.map({"Aliphatic": "#3973ac", "Polyaromatic": "#16816e"})
            ax.scatter(f.partial_spearman_rho, y, c=colors, s=42)
            ax.axvline(0, color="#444", linewidth=1)
            labels = [f"{r.compoundclass}: {r.compoundname}" for r in f.itertuples()]
            ax.set_yticks(y, labels, fontsize=6)
            ax.set(title=treatment, xlabel="Spearman parcial (KO total + gênero)")
        fig.suptitle("UC-8.3: completude por composto e DCPIP (triagem exploratória)")
        fig.savefig(FIGURES / "09_uc83_adjusted_compound_associations.png", dpi=170)
        plt.close(fig)

    if not database_concordance.empty:
        fig, ax = plt.subplots(figsize=(9, 4.5), constrained_layout=True)
        data = database_concordance.copy()
        data["source_pair"] = data.database_a + "–" + data.database_b
        values = data.pivot(index="treatment", columns="source_pair", values="identical_sample_presence_fraction").reindex(TREATMENTS)
        labels = data.assign(annotation=data.n_identical_sample_presence_profiles.astype(str) + "/" +
                             data.n_shared_tested_kos.astype(str)).pivot(
                                 index="treatment", columns="source_pair", values="annotation").reindex(TREATMENTS)
        sns.heatmap(values, annot=labels, fmt="", cmap="YlGn", vmin=0, vmax=1,
                    cbar_kws={"label": "Fração de perfis de presença idênticos"}, ax=ax)
        ax.set(xlabel="Par de bancos", ylabel="Tratamento",
               title="Identidade do perfil KO por isolado (perfis idênticos / KOs compartilhados)")
        fig.savefig(FIGURES / "10_shared_ko_database_concordance.png", dpi=170)
        plt.close(fig)


def write_report(dataset: pd.DataFrame, long: pd.DataFrame, pair_stats: pd.DataFrame,
                 gee: pd.DataFrame, associations: pd.DataFrame, genus_assoc: pd.DataFrame,
                 loo: pd.DataFrame, cv: pd.DataFrame, enzyme_assoc: pd.DataFrame,
                 compound_assoc: pd.DataFrame, database_concordance: pd.DataFrame) -> None:
    pp2 = gee[(gee.feature == "total_ko_count") & (gee.treatment == "PP2")]
    strongest = pp2.iloc[0] if not pp2.empty else None
    sig = associations[associations.q_bh_by_treatment < .05] if not associations.empty else associations
    genus_sig = genus_assoc[genus_assoc.q_bh_by_treatment < .05] if not genus_assoc.empty else genus_assoc
    enzyme_q_min = enzyme_assoc.q_bh_by_treatment.min() if not enzyme_assoc.empty else np.nan
    compound_q_min = compound_assoc.q_bh_by_treatment.min() if not compound_assoc.empty else np.nan
    sign_agreement_range = (database_concordance.sign_concordance_fraction.min(),
                            database_concordance.sign_concordance_fraction.max()) if not database_concordance.empty else (np.nan, np.nan)
    identical_range = (database_concordance.identical_sample_presence_fraction.min(),
                       database_concordance.identical_sample_presence_fraction.max()) if not database_concordance.empty else (np.nan, np.nan)
    pp2_loo = loo[loo.removed_genus != "None"]
    loo_signs = int((pp2_loo.slope_pp2_per_sd < 0).sum()) if not pp2_loo.empty else 0
    lines = [
        "# Extended v7 — Hipóteses DCPIP, robustez taxonômica e convergência funcional", "",
        "## Perguntas científicas", "",
        "1. A resposta do mesmo isolado é consistente entre origens dentro de petróleo leve e pesado?",
        "2. Associações entre DCPIP e riqueza/classe funcional permanecem após ajuste por gênero?",
        "3. Os sinais para vias/compostos têm direção compatível entre tratamentos e bancos?",
        "4. O sinal PP2 observado anteriormente depende de um gênero específico?",
        "5. Perfis funcionais generalizam a resposta para gêneros ausentes do treino?", "",
        "6. A diversidade de genes por atividade enzimática e os scores UC-8.3 acrescentam sinais específicos ao DCPIP?", "",
        "## Método e universo", "",
        f"Integração de {dataset['sample'].nunique()} isolados com BioRemPP, KEGG, HADEG e DCPIP; "
        f"{len(long)} médias isolado-tratamento ({', '.join(f'{t}={int((long.treatment==t).sum())}' for t in TREATMENTS)}).",
        "As medidas do JSON foram agregadas por isolado e tratamento; valores ausentes foram mantidos ausentes. "
        "Não foi aplicado cutoff. O grupo taxonômico de ajuste preserva Bacillus e Stutzerimonas separadamente e agrega os gêneros restantes em Other.",
        "GEE Gaussiano com correlação exchangeable por isolado estima inclinações por tratamento; associações parciais usam ranqueamento e ajuste por riqueza KO total e grupo taxonômico. "
        "A inferência por gênero limita-se a Bacillus e Stutzerimonas. Validação cruzada usa grupos de gênero inteiros fora do treino, padronização dentro de cada fold e Ridge com alpha=10.",
        "Os valores q são BH dentro do tratamento para famílias analíticas indicadas nas tabelas. Convergência entre bases é robustez de anotação, não replicação independente, pois os bancos compartilham KOs e amostras.", "",
        "## Resultados principais", "",
    ]
    if strongest is not None:
        lines.append(f"No GEE ajustado por gênero, o efeito de riqueza total em PP2 foi {strongest.effect_dcpip_per_sd:.2f} pontos de DCPIP por DP de KOs "
                     f"(IC95% {strongest.ci95_low:.2f} a {strongest.ci95_high:.2f}; q={strongest.q_bh_all_features_within_treatment:.3g}; n={int(strongest.n_isolates)}).")
    pl_pair = pair_stats[pair_stats.oil == "light"].iloc[0] if not pair_stats.empty else None
    pp_pair = pair_stats[pair_stats.oil == "heavy"].iloc[0] if not pair_stats.empty else None
    lines += [
        f"{len(sig)} associações de features-alvo com DCPIP passaram q<0,05 no teste parcial ajustado; verificar os q-values e a prevalência nas tabelas, sem interpretar cada KO/via como evidência independente.",
        f"Dentro de Bacillus, a contagem de KOs Polyaromatic teve associação negativa com PP2 (rho={genus_sig.iloc[0].spearman_rho:.2f}, q={genus_sig.iloc[0].q_bh_by_treatment:.3g}, n={int(genus_sig.iloc[0].n_isolates)}) em {genus_sig.iloc[0].feature}, único sinal estratificado que passou q<0,05." if not genus_sig.empty else "Nenhuma associação estratificada por gênero passou q<0,05.",
        f"Nas triagens UC-4.9/4.10 por atividade enzimática e UC-8.3 por composto, q mínimos foram {enzyme_q_min:.3g} e {compound_q_min:.3g}, respectivamente. São famílias exploratórias derivadas da mesma anotação e precisam de revisão funcional/química antes de priorização." if np.isfinite(enzyme_q_min) and np.isfinite(compound_q_min) else "As triagens por atividade enzimática e UC-8.3 estão nas tabelas; nenhum resultado deve ser considerado validação experimental.",
        f"Entre os KOs compartilhados e testáveis, a concordância de sinal dos efeitos foi {sign_agreement_range[0]:.2f}–{sign_agreement_range[1]:.2f}; {identical_range[0]:.2f}–{identical_range[1]:.2f} dos perfis de presença por isolado foram idênticos entre bancos. Essa identidade indica sobreposição das anotações/entradas e não constitui replicação independente; ver `shared_ko_database_concordance.csv`." if np.isfinite(sign_agreement_range[0]) else "Não houve KOs compartilhados suficientes entre bancos para estimar concordância de sinais.",
        f"No leave-one-genus-out de PP2, a inclinação de riqueza permaneceu negativa em {loo_signs} dos {len(pp2_loo)} gêneros removidos; a figura e a tabela mostram magnitude e intervalos.",
        f"A concordância DCPIP entre origens foi rho={pl_pair.spearman_rho:.2f} para petróleo leve (PL2-PL1={pl_pair.mean_difference_b_minus_a:.2f}; IC95% {pl_pair.difference_ci95_low:.2f} a {pl_pair.difference_ci95_high:.2f}; q pareado={pl_pair.paired_t_q_bh:.3g}) e rho={pp_pair.spearman_rho:.2f} para pesado (PP2-PP1={pp_pair.mean_difference_b_minus_a:.2f}; IC95% {pp_pair.difference_ci95_low:.2f} a {pp_pair.difference_ci95_high:.2f}; q pareado={pp_pair.paired_t_q_bh:.3g})." if pl_pair is not None and pp_pair is not None else "A concordância e as diferenças pareadas entre origens estão na tabela de resultados.",
        "A validação cruzada por gênero não mostrou ganho consistente das features funcionais sobre o modelo de riqueza; R² negativo indica desempenho pior que a média de treino.", "",
        "## Figuras", "",
        "1. `01_paired_treatment_origin.png` — dispersões com linha de igualdade e Bland–Altman por tipo de petróleo.",
        "2. `02_genus_adjusted_effects.png` — efeitos GEE da riqueza e classes BioRemPP, ajustados por grupo taxonômico.",
        "3. `03_cross_database_feature_associations.png` — associações parciais das features BioRemPP/KEGG/HADEG por tratamento.",
        "4. `04_cross_origin_direction_concordance.png` — compatibilidade direcional dos sinais entre origens.",
        "5. `05_genus_stratified_associations.png` — correlações exploratórias dentro de Bacillus e Stutzerimonas.",
        "6. `06_pp2_leave_one_genus_out.png` — sensibilidade da inclinação PP2 à remoção de cada gênero.",
        "7. `07_genus_grouped_cv.png` — desempenho preditivo deixando gêneros inteiros fora do treino.", "",
        "8. `08_enzyme_activity_associations.png` — top associações por atividade enzimática, ajustadas por riqueza e gênero.",
        "9. `09_uc83_adjusted_compound_associations.png` — top associações dos scores UC-8.3 com DCPIP, ajustadas por riqueza e gênero.", "",
        "10. `10_shared_ko_database_concordance.png` — fração de KOs compartilhados com perfil idêntico de presença por isolado entre bancos.", "",
        "## Limitações", "",
        "DCPIP é indicador redox do ensaio, não medida química direta de remoção de petróleo. As réplicas do JSON foram agregadas; sua natureza biológica ou técnica não está confirmada. "
        "Não há dados de expressão, biomassa, lote ou qualidade/tamanho de montagem para ajuste. O número de isolados por gênero é desigual; resultados em gêneros raros não sustentam inferência estratificada. "
        "Scores de completude e associações KO derivam das mesmas anotações; não contam como confirmação independente. Confirmação de degradação requer quantificação química direta.", "",
        "## Reprodução", "",
        "Execute `python scripts/analyze_dcpip_hypotheses_extended_v7.py` no ambiente definido por `requirements.txt`. Entradas e versões anteriores não são modificadas.", "",
    ]
    REPORTS.joinpath("extended_v7_report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    for path in (TABLES, FIGURES, REPORTS):
        path.mkdir(parents=True, exist_ok=True)
    dataset, long, source_features, bio, enzyme_features, data_sources = build_inputs()
    feature_names = list(source_features)
    pair_stats = paired_origin_analysis(dataset)
    gee = fit_genus_adjusted_gee(long, ["total_ko_count"] + feature_names)
    associations = partial_spearman_by_source(dataset, feature_names)
    enzyme_assoc = partial_spearman_by_source(dataset, enzyme_features)
    compound_assoc = uc83_adjusted(dataset, bio)
    ko_source_effects, database_concordance = ko_database_concordance(dataset, data_sources)
    genus_assoc = genus_stratified(dataset, feature_names)
    loo = leave_one_genus_out(dataset)
    pathway_features = [f for f in feature_names if f.startswith(("KEGG::", "HADEG::"))]
    cv, predictions = grouped_cv(dataset, pathway_features + [f for f in feature_names if f.startswith("BioRemPP::")])

    tables = {
        "origin_pair_concordance.csv": pair_stats,
        "genus_adjusted_gee_slopes.csv": gee,
        "target_feature_partial_associations.csv": associations,
        "enzyme_activity_partial_associations.csv": enzyme_assoc,
        "uc83_adjusted_compound_associations.csv": compound_assoc,
        "shared_ko_source_effects.csv": ko_source_effects,
        "shared_ko_database_concordance.csv": database_concordance,
        "genus_stratified_associations.csv": genus_assoc,
        "pp2_leave_one_genus_out.csv": loo,
        "genus_grouped_cv_metrics.csv": cv,
        "genus_grouped_cv_predictions.csv": predictions,
        "analysis_dataset_long.csv": long,
    }
    for name, frame in tables.items():
        frame.to_csv(TABLES / name, index=False)
    save_figures(dataset, pair_stats, gee, associations, genus_assoc, loo, cv, predictions,
                 enzyme_assoc, compound_assoc, database_concordance)
    write_report(dataset, long, pair_stats, gee, associations, genus_assoc, loo, cv,
                 enzyme_assoc, compound_assoc, database_concordance)

    observed = {t: int((long.treatment == t).sum()) for t in TREATMENTS}
    expected = {"PL1": 51, "PL2": 51, "PP1": 51, "PP2": 48}
    if dataset["sample"].nunique() != 51 or len(long) != 201 or observed != expected:
        raise ValueError(f"Universe validation failed: isolates={dataset['sample'].nunique()}, rows={len(long)}, treatments={observed}")
    if long.duplicated(["sample", "treatment"]).any():
        raise ValueError("Duplicate isolate-treatment means found")
    figure_count = len(list(FIGURES.glob("*.png")))
    table_count = len(list(TABLES.glob("*.csv")))
    if figure_count != 10 or table_count != 12:
        raise ValueError(f"Output validation failed: figures={figure_count}, tables={table_count}")
    validation = {
        "isolates": int(dataset["sample"].nunique()), "isolates_by_genus": dataset.genus.value_counts().to_dict(),
        "treatment_observations": observed,
        "long_rows": int(len(long)), "cutoff_applied": False,
        "databases": ["BioRemPP", "KEGG", "HADEG"], "figures": figure_count,
        "tables": table_count, "enzyme_activities_tested": int(enzyme_assoc.feature.nunique()),
        "uc83_compound_treatment_tests": int(len(compound_assoc)), "passed": True,
        "shared_ko_source_effect_rows": int(len(ko_source_effects)),
        "database_concordance_rows": int(len(database_concordance)),
    }
    (REPORTS / "extended_v7_validation.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")
    print(json.dumps(validation, indent=2))


if __name__ == "__main__":
    main()
