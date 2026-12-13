from __future__ import annotations

import json
import math
import re
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import patsy
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.genmod.cov_struct import Exchangeable
from statsmodels.genmod.families import Gaussian
from statsmodels.stats.outliers_influence import variance_inflation_factor


PROJECT = Path(__file__).resolve().parents[1]
CONS_MODEL = PROJECT.parent / "cons_model"
TABLE_RESULTS = CONS_MODEL / "TABLE_RESULTS"
INPUT_TABLES = PROJECT / "results" / "tables"
DCPIP_MAIN = CONS_MODEL / "dcpips" / "dcpips_measurements_normalized.json"
DCPIP_REPEAT = CONS_MODEL / "dcpips" / "dcpips_repeated_consolidated_measurements_normalized.json"
DCPIP_BY_ISOLATE = CONS_MODEL / "dcpips" / "dcpips_measurements_by_isolate.json"
OUT_TABLES = PROJECT / "results" / "tables"
OUT_FIGURES = PROJECT / "results" / "figures"
OUT_REPORTS = PROJECT / "results" / "reports"
TARGET_CLASSES = ["Aliphatic", "Polyaromatic"]
OIL_CATEGORIES = ["light", "heavy"]
SOURCE_CATEGORIES = ["project", "patricia"]
TREATMENT_MAP = {
    "PL1": ("light", "project"),
    "PL2": ("light", "patricia"),
    "PP1": ("heavy", "project"),
    "PP2": ("heavy", "patricia"),
}


def read_table(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, sep=None, engine="python", encoding="utf-8-sig")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def bh_adjust(values: list[float]) -> list[float]:
    if not values:
        return []
    order = np.argsort(values)
    adjusted = np.ones(len(values), dtype=float)
    running = 1.0
    for rank_index in range(len(values) - 1, -1, -1):
        index = order[rank_index]
        running = min(running, values[index] * len(values) / (rank_index + 1))
        adjusted[index] = min(1.0, running)
    return adjusted.tolist()


def standardize(series: pd.Series, center: float | None = None, scale: float | None = None) -> pd.Series:
    center = float(series.mean()) if center is None else center
    scale = float(series.std(ddof=1)) if scale is None else scale
    if not math.isfinite(scale) or scale == 0:
        raise ValueError(f"Cannot standardize constant feature {series.name}")
    return (series - center) / scale


def load_base_data() -> tuple[pd.DataFrame, pd.DataFrame, dict[str, str]]:
    required = [INPUT_TABLES / "isolate_analysis_dataset.csv", DCPIP_MAIN, DCPIP_BY_ISOLATE]
    missing = [path for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError("Run analyze_ko_dcpip_correlations.py first; missing: " + ", ".join(map(str, missing)))

    metrics = read_table(INPUT_TABLES / "isolate_analysis_dataset.csv")
    data = read_json(DCPIP_MAIN)
    rows = pd.DataFrame(data["measurements"])
    rows["value"] = pd.to_numeric(rows["value"], errors="coerce")
    dcpip_long = rows.groupby(["isolate_code", "treatment"], as_index=False)["value"].mean()
    dcpip_long = dcpip_long.rename(columns={"isolate_code": "sample", "value": "dcpip_value"})
    dcpip_long[["oil_type", "source_origin"]] = dcpip_long["treatment"].apply(
        lambda treatment: pd.Series(TREATMENT_MAP[treatment])
    )
    dcpip_long = dcpip_long.dropna(subset=["dcpip_value"])
    dcpip_long = dcpip_long.merge(metrics, on="sample", how="inner", validate="many_to_one")

    taxon_doc = read_json(DCPIP_BY_ISOLATE)
    taxon = {row["isolate_code"]: row["taxon"] for row in taxon_doc["isolates"]}
    dcpip_long["taxon"] = dcpip_long["sample"].map(taxon)
    dcpip_long["genus"] = dcpip_long["taxon"].fillna("Unknown").str.split().str[0]
    dcpip_long["oil_type"] = pd.Categorical(dcpip_long["oil_type"], categories=OIL_CATEGORIES)
    dcpip_long["source_origin"] = pd.Categorical(dcpip_long["source_origin"], categories=SOURCE_CATEGORIES)

    # Standardize predictors at the isolate level, then repeat them across conditions.
    source_metrics = metrics.set_index("sample")
    feature_columns = [
        "unique_ko_count",
        "Aliphatic_unique_ko_count",
        "Polyaromatic_unique_ko_count",
        "Aliphatic_uc83_mean_compound_completeness_pct",
        "Polyaromatic_uc83_mean_compound_completeness_pct",
    ]
    centers = {}
    for feature in feature_columns:
        center = float(source_metrics[feature].mean())
        scale = float(source_metrics[feature].std(ddof=1))
        centers[feature] = {"mean": center, "sd": scale}
        dcpip_long[f"z_{feature}"] = standardize(dcpip_long[feature], center, scale)
    return metrics, dcpip_long, centers


def fit_gee(data: pd.DataFrame, formula: str):
    model = smf.gee(
        formula=formula,
        groups="sample",
        data=data,
        cov_struct=Exchangeable(),
        family=Gaussian(),
        missing="drop",
    )
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = model.fit(maxiter=200, cov_type="robust")
    return result, [str(item.message) for item in caught]


def slope_contrasts(result, predictor: str, model_id: str) -> list[dict]:
    output = []
    design_info = result.model.data.design_info
    covariance = np.asarray(result.cov_params())
    params = np.asarray(result.params)
    for treatment, (oil_type, source_origin) in TREATMENT_MAP.items():
        base = {"oil_type": pd.Categorical([oil_type], categories=OIL_CATEGORIES)[0],
                "source_origin": pd.Categorical([source_origin], categories=SOURCE_CATEGORIES)[0],
                "z_unique_ko_count": 0.0, predictor: 0.0}
        incremented = dict(base)
        incremented[predictor] = 1.0
        rows = pd.DataFrame([base, incremented])
        design = np.asarray(patsy.build_design_matrices([design_info], rows, return_type="dataframe")[0])
        contrast = design[1] - design[0]
        estimate = float(contrast @ params)
        variance = float(contrast @ covariance @ contrast.T)
        standard_error = math.sqrt(max(variance, 0.0))
        z_stat = estimate / standard_error if standard_error > 0 else math.nan
        p_value = float(2 * stats.norm.sf(abs(z_stat))) if math.isfinite(z_stat) else math.nan
        output.append({
            "model_id": model_id,
            "predictor": predictor,
            "treatment": treatment,
            "oil_type": oil_type,
            "source_origin": source_origin,
            "slope_per_1_sd": estimate,
            "std_error": standard_error,
            "ci95_low": estimate - 1.96 * standard_error,
            "ci95_high": estimate + 1.96 * standard_error,
            "z_value": z_stat,
            "p_value": p_value,
            "n_isolates": int(result.model.data.frame.loc[result.model.data.frame["treatment"] == treatment, "sample"].nunique()),
            "n_observations": int((result.model.data.frame["treatment"] == treatment).sum()),
        })
    for row, q_value in zip(output, bh_adjust([row["p_value"] for row in output])):
        row["q_bh_within_model"] = q_value
    return output


def design_diagnostics(result, model_id: str, warning_messages: list[str]) -> dict:
    design = np.asarray(result.model.exog)
    non_intercept = [index for index, name in enumerate(result.model.exog_names) if name != "Intercept"]
    vifs = []
    for index in non_intercept:
        try:
            value = float(variance_inflation_factor(design, index))
            if math.isfinite(value):
                vifs.append(value)
        except (ValueError, np.linalg.LinAlgError, ZeroDivisionError):
            continue
    residuals = np.asarray(result.resid, dtype=float)
    fitted = np.asarray(result.fittedvalues, dtype=float)
    finite = np.isfinite(residuals) & np.isfinite(fitted)
    residuals, fitted = residuals[finite], fitted[finite]
    fitted_resid_rho = float(stats.spearmanr(fitted, residuals).statistic) if len(residuals) > 2 else math.nan
    return {
        "model_id": model_id,
        "n_observations": int(result.nobs),
        "n_isolates": int(result.model.num_group),
        "converged": bool(result.converged),
        "gee_scale": float(result.scale),
        "residual_rmse": float(np.sqrt(np.mean(residuals ** 2))),
        "residual_mae": float(np.mean(np.abs(residuals))),
        "max_abs_residual": float(np.max(np.abs(residuals))),
        "spearman_fitted_residual": fitted_resid_rho,
        "max_vif_non_intercept": max(vifs) if vifs else math.nan,
        "fit_warnings": " | ".join(warning_messages),
    }


def run_repeated_models(data: pd.DataFrame, model_suffix: str = "main") -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    specifications = [
        ("global_ko", "z_unique_ko_count", "dcpip_value ~ z_unique_ko_count * C(oil_type) * C(source_origin)", False),
        ("aliphatic_ko_adjusted", "z_Aliphatic_unique_ko_count", "dcpip_value ~ z_unique_ko_count + z_Aliphatic_unique_ko_count * C(oil_type) * C(source_origin)", True),
        ("polyaromatic_ko_adjusted", "z_Polyaromatic_unique_ko_count", "dcpip_value ~ z_unique_ko_count + z_Polyaromatic_unique_ko_count * C(oil_type) * C(source_origin)", True),
        ("aliphatic_uc83_adjusted", "z_Aliphatic_uc83_mean_compound_completeness_pct", "dcpip_value ~ z_unique_ko_count + z_Aliphatic_uc83_mean_compound_completeness_pct * C(oil_type) * C(source_origin)", True),
        ("polyaromatic_uc83_adjusted", "z_Polyaromatic_uc83_mean_compound_completeness_pct", "dcpip_value ~ z_unique_ko_count + z_Polyaromatic_uc83_mean_compound_completeness_pct * C(oil_type) * C(source_origin)", True),
    ]
    coefficient_rows, contrast_rows, diagnostics = [], [], []
    for model_id, predictor, formula, adjusted_for_global in specifications:
        model_id = f"{model_id}_{model_suffix}"
        result, fit_warnings = fit_gee(data, formula)
        params = result.params
        conf = result.conf_int()
        p_values = []
        names = []
        for name in params.index:
            if name == "Intercept":
                continue
            names.append(name)
            p_values.append(float(result.pvalues[name]))
        q_values = dict(zip(names, bh_adjust(p_values)))
        for name in params.index:
            coefficient_rows.append({
                "model_id": model_id,
                "formula": formula,
                "term": name,
                "estimate": float(params[name]),
                "std_error_robust": float(result.bse[name]),
                "ci95_low": float(conf.loc[name, 0]),
                "ci95_high": float(conf.loc[name, 1]),
                "p_value": float(result.pvalues[name]),
                "q_bh_within_model": q_values.get(name, math.nan),
                "adjusted_for_total_ko": adjusted_for_global,
            })
        contrast_rows.extend(slope_contrasts(result, predictor, model_id))
        diagnostics.append(design_diagnostics(result, model_id, fit_warnings))
    contrasts = pd.DataFrame(contrast_rows)
    return pd.DataFrame(coefficient_rows), contrasts, pd.DataFrame(diagnostics)


def partial_spearman(x: pd.Series, y: pd.Series, control: pd.Series) -> tuple[float, float, float, float, int]:
    frame = pd.concat([x, y, control], axis=1).apply(pd.to_numeric, errors="coerce").dropna()
    n = len(frame)
    if n < 5 or frame.iloc[:, 0].nunique() < 2 or frame.iloc[:, 1].nunique() < 2:
        return math.nan, math.nan, math.nan, math.nan, n
    rx, ry, rc = [stats.rankdata(frame.iloc[:, index]) for index in range(3)]
    control_matrix = np.column_stack([np.ones(n), rc])
    residual_x = rx - control_matrix @ np.linalg.lstsq(control_matrix, rx, rcond=None)[0]
    residual_y = ry - control_matrix @ np.linalg.lstsq(control_matrix, ry, rcond=None)[0]
    rho = float(np.corrcoef(residual_x, residual_y)[0, 1])
    df = n - 3
    statistic = rho * math.sqrt(df / max(1e-15, 1 - rho * rho))
    p_value = float(2 * stats.t.sf(abs(statistic), df))
    z = np.arctanh(np.clip(rho, -0.999999, 0.999999))
    se = 1 / math.sqrt(max(df - 1, 1))
    ci_low, ci_high = np.tanh([z - 1.96 * se, z + 1.96 * se])
    return rho, p_value, float(ci_low), float(ci_high), n


def build_pathway_features(metrics: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    hadeg_path = TABLE_RESULTS / "HADEG_Results (4).csv"
    kegg_path = TABLE_RESULTS / "KEGG_Results (1).csv"
    hadeg = read_table(hadeg_path)
    kegg = read_table(kegg_path)
    hadeg.columns = [str(column).strip().lower() for column in hadeg.columns]
    kegg.columns = [str(column).strip().lower() for column in kegg.columns]
    features = []
    pathway_sets: dict[str, set[str]] = {}
    for name in ["Alkanes", "Aromatics"]:
        subset = hadeg[hadeg["compound_pathway"].astype(str).str.casefold() == name.casefold()]
        ko_sets = subset.groupby("sample")["ko"].apply(lambda values: set(values.astype(str)))
        feature_name = f"HADEG_{name}_unique_ko_count"
        pathway_sets[feature_name] = set(subset["ko"].astype(str).unique())
        features.append(pd.DataFrame({"sample": metrics["sample"]}).assign(
            **{feature_name: metrics["sample"].map(ko_sets.map(len)).fillna(0).astype(int)}
        ))

    kegg_rules = {
        "KEGG_alkane_alkene_unique_ko_count": re.compile(r"alkane|alkene", re.I),
        "KEGG_aromatic_related_unique_ko_count": re.compile(r"aromatic|benzoate|naphthalene|xylene|toluene|styrene|dioxin", re.I),
    }
    for feature_name, pattern in kegg_rules.items():
        subset = kegg[kegg["pathname"].astype(str).str.contains(pattern, na=False)]
        ko_sets = subset.groupby("sample")["ko"].apply(lambda values: set(values.astype(str)))
        pathway_sets[feature_name] = set(subset["ko"].astype(str).unique())
        features.append(pd.DataFrame({"sample": metrics["sample"]}).assign(
            **{feature_name: metrics["sample"].map(ko_sets.map(len)).fillna(0).astype(int)}
        ))

    wide = metrics[["sample", "unique_ko_count", "PL_mean", "PP_mean"]].copy()
    for feature_frame in features:
        wide = wide.merge(feature_frame, on="sample", how="left", validate="one_to_one")
    rows = []
    feature_names = list(pathway_sets)
    for feature in feature_names:
        for outcome in ["PL_mean", "PP_mean"]:
            rho, p, low, high, n = partial_spearman(wide[feature], wide[outcome], wide["unique_ko_count"])
            rows.append({"pathway_feature": feature, "outcome": outcome, "n_isolates": n,
                         "partial_spearman_rho_control_total_ko": rho, "ci95_low_approx": low,
                         "ci95_high_approx": high, "p_value": p,
                         "pathway_ko_universe": len(pathway_sets[feature])})
    result = pd.DataFrame(rows)
    for outcome in result["outcome"].unique():
        mask = result["outcome"] == outcome
        valid = result.loc[mask, "p_value"].notna()
        result.loc[result.index[mask][valid], "q_bh_within_outcome"] = bh_adjust(result.loc[mask & result["p_value"].notna(), "p_value"].tolist())
    return wide, result


def taxon_sensitivity(data: pd.DataFrame, minimum_isolates: int = 3) -> pd.DataFrame:
    rows = []
    counts = data.groupby("genus")["sample"].nunique().sort_values(ascending=False)
    for genus, count in counts.items():
        if count < minimum_isolates:
            continue
        group = data[data["genus"] == genus]
        for treatment in TREATMENT_MAP:
            sample = group[group["treatment"] == treatment].dropna(subset=["unique_ko_count", "dcpip_value"])
            if len(sample) < 3 or sample["unique_ko_count"].nunique() < 2 or sample["dcpip_value"].nunique() < 2:
                rho = p_value = math.nan
            else:
                estimate = stats.spearmanr(sample["unique_ko_count"], sample["dcpip_value"])
                rho, p_value = float(estimate.statistic), float(estimate.pvalue)
            rows.append({"genus": genus, "n_isolates_genus": int(count), "treatment": treatment,
                         "n_isolates_observed": len(sample), "spearman_rho_total_ko": rho, "p_value": p_value})
    result = pd.DataFrame(rows)
    if not result.empty:
        for genus in result["genus"].unique():
            mask = (result["genus"] == genus) & result["p_value"].notna()
            result.loc[mask, "q_bh_within_genus"] = bh_adjust(result.loc[mask, "p_value"].tolist())
    return result


def rank_compound_candidates() -> pd.DataFrame:
    raw_path = TABLE_RESULTS / "BioRemPP_Results (9).csv"
    raw = read_table(raw_path)
    raw.columns = [str(column).strip().lower() for column in raw.columns]
    hadeg = read_table(TABLE_RESULTS / "HADEG_Results (4).csv")
    kegg = read_table(TABLE_RESULTS / "KEGG_Results (1).csv")
    ko_to_hadeg = hadeg.groupby("ko")["compound_pathway"].apply(lambda values: sorted(set(values.astype(str))))
    ko_to_kegg = kegg.groupby("ko")["pathname"].apply(lambda values: sorted(set(values.astype(str))))
    scores = []
    for target in TARGET_CLASSES:
        path = INPUT_TABLES / f"uc83_{target.lower()}_compound_scores.csv"
        score_data = read_table(path)
        for compound, group in score_data.groupby("compoundname"):
            score_series = group["uc83_completeness_pct"].astype(float)
            compound_rows = raw[(raw["compoundclass"] == target) & (raw["compoundname"] == compound)]
            kos = set(compound_rows["ko"].astype(str))
            pathways = sorted({pathway for ko in kos for pathway in ko_to_hadeg.get(ko, [])})
            kegg_paths = sorted({pathway for ko in kos for pathway in ko_to_kegg.get(ko, [])})
            scores.append({
                "compoundclass": target,
                "compoundname": compound,
                "unique_ko_universe": int(compound_rows["ko"].nunique()),
                "n_isolates": int(group["sample"].nunique()),
                "n_isolates_with_any_ko": int((group["unique_kos_in_sample"] > 0).sum()),
                "score_mean_pct": float(score_series.mean()),
                "score_sd_pct": float(score_series.std(ddof=1)),
                "score_range_pct": float(score_series.max() - score_series.min()),
                "hadeg_pathways_associated": "; ".join(pathways),
                "kegg_pathways_associated": "; ".join(kegg_paths),
                "requires_chemical_identity_and_relevance_review": True,
                "ready_for_bench": False,
            })
    result = pd.DataFrame(scores)
    result = result.sort_values(
        ["compoundclass", "score_sd_pct", "n_isolates_with_any_ko", "compoundname"],
        ascending=[True, False, False, True],
    )
    result["rank_within_class"] = result.groupby("compoundclass").cumcount() + 1
    result["shortlist_top3"] = result["rank_within_class"] <= 3
    return result


def plot_slope_contrasts(contrasts: pd.DataFrame) -> None:
    selected = contrasts[contrasts["model_id"].str.endswith("_main")].copy()
    selected = selected.sort_values(["predictor", "treatment"])
    predictor_labels = {
        "z_unique_ko_count": "Total KOs",
        "z_Aliphatic_unique_ko_count": "Aliphatic KOs, adjusted",
        "z_Polyaromatic_unique_ko_count": "Polyaromatic KOs, adjusted",
        "z_Aliphatic_uc83_mean_compound_completeness_pct": "UC-8.3 Aliphatic, adjusted",
        "z_Polyaromatic_uc83_mean_compound_completeness_pct": "UC-8.3 Polyaromatic, adjusted",
    }
    labels = []
    y = np.arange(len(selected))
    colors = ["#217a70" if oil == "light" else "#bd6a3b" for oil in selected["oil_type"]]
    fig, ax = plt.subplots(figsize=(10, max(5.5, len(selected) * 0.34)), constrained_layout=True)
    for index, row in enumerate(selected.itertuples()):
        ax.errorbar(row.slope_per_1_sd, index,
                    xerr=[[row.slope_per_1_sd - row.ci95_low], [row.ci95_high - row.slope_per_1_sd]],
                    fmt="o", color=colors[index], capsize=2)
        labels.append(f"{predictor_labels.get(row.predictor, row.predictor)} | {row.treatment}")
    ax.axvline(0, color="#555555", linewidth=1, linestyle="--")
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xlabel("Mudança estimada no DCPIP (%) por 1 DP do preditor (IC95%)")
    ax.set_title("Inclinações KO específicas por tratamento (GEE, agrupado por isolado)")
    ax.grid(axis="x", alpha=0.2)
    fig.savefig(OUT_FIGURES / "repeated_model_treatment_slopes.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def write_report(metrics: pd.DataFrame, long_data: pd.DataFrame, contrasts: pd.DataFrame,
                 diagnostics: pd.DataFrame, pathway_results: pd.DataFrame,
                 candidates: pd.DataFrame, taxon_results: pd.DataFrame,
                 repeat_contrasts: pd.DataFrame) -> None:
    total = contrasts[(contrasts["model_id"] == "global_ko_main")].copy()
    pp2 = total[total["treatment"] == "PP2"]
    p_pp2 = pp2.iloc[0] if not pp2.empty else None
    total_pp2_pairwise = float(metrics["PP2"].notna().sum())
    candidates_top = candidates[candidates["shortlist_top3"]]
    pathway_hits = pathway_results[pathway_results["q_bh_within_outcome"] < 0.05]
    taxon_summary = taxon_results.groupby("genus")["n_isolates_genus"].first().sort_values(ascending=False) if not taxon_results.empty else pd.Series(dtype=int)
    lines = [
        "# Modelos de medidas repetidas e próximas hipóteses",
        "",
        "## Escopo e desenho estatístico",
        "",
        f"Foram integrados {metrics['sample'].nunique()} isolados anotados. As três réplicas DCPIP existentes foram resumidas por isolado e tratamento, pois sua natureza biológica/técnica não está documentada. O modelo usa até quatro médias por isolado ({len(long_data)} observações; PP2 observado em {int(total_pp2_pairwise)} isolados).",
        "",
        "Foi ajustado GEE gaussiano com correlação exchangeable e variância robusta, agrupando medidas no isolado. A escala das variáveis KO foi padronizada por desvio-padrão. O modelo global testa interação entre riqueza KO, tipo de petróleo e origem; modelos adicionais testam contagens de classe ou média UC-8.3 por classe ajustadas pela riqueza global. UC-8.2 não foi duplicado como preditor porque é proporcional à contagem de KOs de classe.",
        "Os intervalos são de 95% e os valores-p das quatro inclinações por condição são ajustados por Benjamini-Hochberg dentro de cada modelo. Os modelos de classe/UC-8.3 e as vias permanecem exploratórios; seus ajustes são reportados dentro das respectivas famílias.",
        "",
        "## Resultado global por tratamento",
        "",
    ]
    if p_pp2 is not None:
        lines.append(f"Para PP2, a inclinação da riqueza global foi {p_pp2['slope_per_1_sd']:.2f} pontos percentuais de DCPIP por desvio-padrão de KOs (IC95% {p_pp2['ci95_low']:.2f} a {p_pp2['ci95_high']:.2f}; p={p_pp2['p_value']:.4g}; q={p_pp2['q_bh_within_model']:.4g}; n={int(p_pp2['n_isolates'])}). Como DCPIP maior foi definido como maior atividade, inclinação negativa indica atividade menor associada a maior riqueza KO nessa condição específica; isso não demonstra mecanismo causal.")
    lines.append("As inclinações por tratamento e os modelos ajustados por KOs de classe estão em `../tables/repeated_model_treatment_slopes.csv` e `../tables/repeated_model_coefficients.csv`. Os scores UC-8.3 agregados não substituem medidas de consumo de compostos individuais.")
    lines.extend(["", "## Diagnósticos e sensibilidade", ""])
    for row in diagnostics.to_dict("records"):
        lines.append(f"- `{row['model_id']}`: convergiu={row['converged']}; clusters={row['n_isolates']}; observações={row['n_observations']}; RMSE={row['residual_rmse']:.2f}; VIF máximo={row['max_vif_non_intercept']:.2f}.")
    if not repeat_contrasts.empty:
        repeat_pp2 = repeat_contrasts[(repeat_contrasts["model_id"] == "global_ko_repeat") & (repeat_contrasts["treatment"] == "PP2")]
        if not repeat_pp2.empty:
            row = repeat_pp2.iloc[0]
            lines.append(f"- DCPIP repetido, PP2: inclinação={row['slope_per_1_sd']:.2f} (IC95% {row['ci95_low']:.2f} a {row['ci95_high']:.2f}), n={int(row['n_isolates'])}, p={row['p_value']:.3g}, q={row['q_bh_within_model']:.3g}. O subconjunto é pequeno/selecionado e usado apenas como sensibilidade, não como validação independente.")
    secondary = contrasts[~contrasts["model_id"].isin(["global_ko_main", "global_ko_repeat"])]
    secondary_hits = secondary[secondary["q_bh_within_model"] < 0.05]
    if secondary_hits.empty:
        lines.append("- Nas famílias de modelos secundários, nenhum efeito de contagem de classe ou média UC-8.3 permaneceu em q < 0,05 após ajuste das quatro condições dentro de cada modelo.")
    else:
        for row in secondary_hits.to_dict("records"):
            lines.append(f"- Modelo secundário `{row['model_id']}`, `{row['treatment']}`: inclinação={row['slope_per_1_sd']:.2f}, q={row['q_bh_within_model']:.3g}.")
    max_vif = float(diagnostics["max_vif_non_intercept"].max())
    if max_vif >= 5:
        lines.append(f"- Alguns modelos secundários apresentam VIF máximo de {max_vif:.2f}; os efeitos ajustados de KO de classe devem ser lidos com cautela por colinearidade com a riqueza global.")
    if len(taxon_summary):
        lines.append("- Sensibilidade por gênero aplicada a grupos com pelo menos 3 isolados: " + ", ".join(f"{name} ({count})" for name, count in taxon_summary.items()) + ".")
    if pathway_hits.empty:
        lines.append("- Nenhuma associação parcial de via permaneceu em q < 0,05 após ajuste dentro do conjunto de vias por desfecho.")
    else:
        for row in pathway_hits.sort_values("q_bh_within_outcome").to_dict("records"):
            lines.append(f"- Via `{row['pathway_feature']}` vs `{row['outcome']}`, ajustada por KOs totais: rho parcial={row['partial_spearman_rho_control_total_ko']:.2f}, q={row['q_bh_within_outcome']:.3g}.")
    lines.extend(["", "## Candidatos UC-8.3 pendentes de triagem química", ""])
    for target in TARGET_CLASSES:
        shortlist = candidates_top[candidates_top["compoundclass"] == target]
        names = [f"{row.compoundname} (DP={row.score_sd_pct:.1f}; presença={row.n_isolates_with_any_ko}/{row.n_isolates})" for row in shortlist.itertuples()]
        lines.append(f"- `{target}`: " + ("; ".join(names) if names else "sem shortlist disponível."))
    lines.append("O ranking prioriza a variação entre isolados dos scores UC-8.3 e desempata por prevalência. Os nomes são candidatos computacionais da classe BioRemPP, não confirmação de componentes relevantes do petróleo. Antes de escolher substratos, revisar identidade/estrutura, pertinência ao petróleo e disponibilidade de padrão analítico; a tabela marca todos como ainda não liberados para bancada. As vias HADEG/KEGG associadas são apoio anotacional.")
    lines.extend([
        "",
        "## Proposta de bancada",
        "",
        "O documento `../../docs/bench_experiment_design.md` descreve a confirmação DCPIP padronizada nos 51 isolados, a validação química dirigida dos compostos priorizados e a etapa posterior de consórcios. Para degradação, o desfecho confirmatório proposto é a redução química do substrato medida por cromatografia, acompanhada de DCPIP e crescimento.",
        "",
        "## Limites",
        "",
        "A associação global é observacional. As anotações KO podem refletir tamanho/qualidade do genoma, e não há métricas de montagem no projeto para ajustar esse efeito. Os grupos taxonômicos são desbalanceados e diversos isolados têm identificação taxonômica ampla; a análise por gênero é apenas sensibilidade. DCPIP de petróleo bruto não permite atribuir atividade a um composto individual.",
        "",
        "## Saídas",
        "",
        "- `../tables/repeated_measures_long.csv`: quatro condições em formato longo, uma média por isolado-tratamento.",
        "- `../tables/treatment_observation_counts.csv`: contagem de isolados observados/ausentes por condição.",
        "- `../tables/repeated_model_coefficients.csv` e `repeated_model_treatment_slopes.csv`: coeficientes GEE e inclinações por tratamento, com IC e ajuste BH.",
        "- `../tables/repeated_model_diagnostics.csv`: convergência, resíduos e VIF.",
        "- `../tables/taxon_sensitivity_correlations.csv` e `pathway_partial_correlations.csv`: análises exploratórias.",
        "- `../tables/uc83_compound_candidate_ranking.csv`: ranking de compostos e cruzamento com HADEG/KEGG.",
        "- `../tables/repeated_dcpip_sensitivity_slopes.csv`: inclinações no DCPIP repetido.",
        "- `model_analysis_validation.json`: validação de contagens, convergência e shortlist química.",
        "- `../figures/repeated_model_treatment_slopes.png`: gráfico de inclinações por tratamento.",
    ])
    (OUT_REPORTS / "repeated_models_and_experiment_proposals.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    for directory in [OUT_TABLES, OUT_FIGURES, OUT_REPORTS]:
        directory.mkdir(parents=True, exist_ok=True)
    metrics, long_data, centers = load_base_data()
    if metrics["sample"].nunique() != 51:
        raise ValueError(f"Expected 51 BioRemPP isolates, observed {metrics['sample'].nunique()}")
    long_data.to_csv(OUT_TABLES / "repeated_measures_long.csv", index=False)
    expected_n = int(metrics["sample"].nunique())
    treatment_counts = long_data.groupby("treatment")["sample"].nunique().rename("n_isolates_observed").reset_index()
    treatment_counts["n_isolates_expected"] = expected_n
    treatment_counts["n_isolates_missing"] = treatment_counts["n_isolates_expected"] - treatment_counts["n_isolates_observed"]
    treatment_counts.to_csv(OUT_TABLES / "treatment_observation_counts.csv", index=False)
    if int(treatment_counts.loc[treatment_counts["treatment"] == "PP2", "n_isolates_observed"].iloc[0]) != 48:
        raise ValueError("Expected 48 observed PP2 isolate means; inspect the DCPIP source before interpreting changes.")

    coefficients, contrasts, diagnostics = run_repeated_models(long_data, "main")
    coefficients.to_csv(OUT_TABLES / "repeated_model_coefficients.csv", index=False)
    contrasts.to_csv(OUT_TABLES / "repeated_model_treatment_slopes.csv", index=False)
    diagnostics.to_csv(OUT_TABLES / "repeated_model_diagnostics.csv", index=False)

    pathway_wide, pathway_results = build_pathway_features(metrics)
    pathway_wide.to_csv(OUT_TABLES / "pathway_ko_metrics_by_isolate.csv", index=False)
    pathway_results.to_csv(OUT_TABLES / "pathway_partial_correlations.csv", index=False)
    taxon_results = taxon_sensitivity(long_data)
    taxon_results.to_csv(OUT_TABLES / "taxon_sensitivity_correlations.csv", index=False)
    candidate_rankings = rank_compound_candidates()
    candidate_rankings.to_csv(OUT_TABLES / "uc83_compound_candidate_ranking.csv", index=False)

    repeat_contrasts = pd.DataFrame()
    if DCPIP_REPEAT.exists():
        repeated_doc = read_json(DCPIP_REPEAT)
        repeated = pd.DataFrame(repeated_doc["measurements"])
        repeated["value"] = pd.to_numeric(repeated["value"], errors="coerce")
        repeated = repeated.groupby(["isolate_code", "treatment"], as_index=False)["value"].mean()
        repeated = repeated.rename(columns={"isolate_code": "sample", "value": "dcpip_value"})
        repeated[["oil_type", "source_origin"]] = repeated["treatment"].apply(lambda treatment: pd.Series(TREATMENT_MAP[treatment]))
        repeated = repeated.merge(metrics, on="sample", how="inner", validate="many_to_one")
        repeated["oil_type"] = pd.Categorical(repeated["oil_type"], categories=OIL_CATEGORIES)
        repeated["source_origin"] = pd.Categorical(repeated["source_origin"], categories=SOURCE_CATEGORIES)
        repeated["z_unique_ko_count"] = standardize(
            repeated["unique_ko_count"], centers["unique_ko_count"]["mean"], centers["unique_ko_count"]["sd"]
        )
        formula = "dcpip_value ~ z_unique_ko_count * C(oil_type) * C(source_origin)"
        repeated_fit, repeat_warnings = fit_gee(repeated, formula)
        repeat_contrasts = pd.DataFrame(slope_contrasts(repeated_fit, "z_unique_ko_count", "global_ko_repeat"))
        repeat_contrasts.to_csv(OUT_TABLES / "repeated_dcpip_sensitivity_slopes.csv", index=False)
        pd.DataFrame([design_diagnostics(repeated_fit, "global_ko_repeat", repeat_warnings)]).to_csv(
            OUT_TABLES / "repeated_dcpip_sensitivity_diagnostics.csv", index=False
        )
    else:
        pd.DataFrame().to_csv(OUT_TABLES / "repeated_dcpip_sensitivity_slopes.csv", index=False)

    plot_slope_contrasts(contrasts)
    write_report(metrics, long_data, contrasts, diagnostics, pathway_results,
                 candidate_rankings, taxon_results, repeat_contrasts)
    validation = {
        "annotated_isolates": int(metrics["sample"].nunique()),
        "main_model_observations": int(len(long_data)),
        "observed_isolates_by_treatment": dict(zip(treatment_counts["treatment"], treatment_counts["n_isolates_observed"].astype(int))),
        "missing_values_kept_as_missing": True,
        "main_gee_models_converged": int(diagnostics["converged"].sum()),
        "main_gee_models_total": int(len(diagnostics)),
        "repeat_sensitivity_isolates": int(repeat_contrasts["n_isolates"].max()) if not repeat_contrasts.empty else 0,
        "uc83_shortlist_count": int(candidate_rankings["shortlist_top3"].sum()),
        "uc83_candidates_released_for_bench": int(candidate_rankings.loc[candidate_rankings["shortlist_top3"], "ready_for_bench"].sum()),
        "validation_passed": bool(
            metrics["sample"].nunique() == 51
            and len(long_data) == 201
            and int(treatment_counts.loc[treatment_counts["treatment"] == "PP2", "n_isolates_observed"].iloc[0]) == 48
            and bool(diagnostics["converged"].all())
            and int(candidate_rankings["shortlist_top3"].sum()) == 6
            and int(candidate_rankings.loc[candidate_rankings["shortlist_top3"], "ready_for_bench"].sum()) == 0
        ),
    }
    (OUT_REPORTS / "model_analysis_validation.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")
    print(f"Main GEE: observations={len(long_data)}, isolates={long_data['sample'].nunique()}, PP2 n={int(treatment_counts.loc[treatment_counts.treatment.eq('PP2'), 'n_isolates_observed'].iloc[0])}")
    print(f"Model fits converged: {int(diagnostics['converged'].sum())}/{len(diagnostics)}")
    print(f"Compound shortlist: {int(candidate_rankings['shortlist_top3'].sum())} total (3 per target class)")
    print(f"Validation passed: {validation['validation_passed']}")
    print(f"Outputs: {PROJECT / 'results'}")


if __name__ == "__main__":
    main()
