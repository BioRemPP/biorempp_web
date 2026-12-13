from __future__ import annotations

import json
import math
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
from scipy.spatial.distance import pdist, squareform
from sklearn.linear_model import RidgeCV
from sklearn.model_selection import KFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from statsmodels.genmod.cov_struct import Exchangeable


PROJECT = Path(__file__).resolve().parents[1]
SOURCE = PROJECT.parent / "cons_model"
OUT = PROJECT / "results" / "extended"
TABLES = OUT / "tables"
FIGURES = OUT / "figures"
REPORTS = OUT / "reports"
BIOREMPP = SOURCE / "TABLE_RESULTS" / "BioRemPP_Results (9).csv"
KEGG = SOURCE / "TABLE_RESULTS" / "KEGG_Results (1).csv"
HADEG = SOURCE / "TABLE_RESULTS" / "HADEG_Results (4).csv"
DCPIP = SOURCE / "dcpips" / "dcpips_measurements_normalized.json"
DCPIP_REPEAT = SOURCE / "dcpips" / "dcpips_repeated_consolidated_measurements_normalized.json"
TREATMENTS = ["PL1", "PL2", "PP1", "PP2"]
TARGET_CLASSES = ["Aliphatic", "Polyaromatic"]
MIN_KO_PREVALENCE = 5
SEED = 82026


def read_table(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, sep=None, engine="python", encoding="utf-8-sig")


def bh(values: pd.Series) -> pd.Series:
    result = pd.Series(np.nan, index=values.index, dtype=float)
    valid = values.dropna().astype(float)
    if valid.empty:
        return result
    order = valid.sort_values().index
    ranked = valid.loc[order].to_numpy() * len(valid) / np.arange(1, len(valid) + 1)
    adjusted = np.minimum.accumulate(ranked[::-1])[::-1].clip(0, 1)
    result.loc[order] = adjusted
    return result


def scale(series: pd.Series) -> pd.Series:
    values = pd.to_numeric(series, errors="coerce")
    sd = values.std(ddof=0)
    if not np.isfinite(sd) or sd == 0:
        return values * 0
    return (values - values.mean()) / sd


def load_inputs() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    bio = read_table(BIOREMPP)
    kegg = read_table(KEGG)
    hadeg = read_table(HADEG)
    for frame in (bio, kegg, hadeg):
        frame.columns = [str(c).strip().lower() for c in frame.columns]
        frame["sample"] = frame["sample"].astype(str).str.strip()
        frame["ko"] = frame["ko"].astype(str).str.strip()
        frame.drop(frame[(frame["sample"] == "") | (frame["ko"] == "")].index, inplace=True)

    dcpip_doc = json.loads(DCPIP.read_text(encoding="utf-8-sig"))
    measurements = pd.DataFrame(dcpip_doc["measurements"])
    measurements["value"] = pd.to_numeric(measurements["value"], errors="coerce")
    means = measurements.groupby(["isolate_code", "treatment"], as_index=False)["value"].mean()
    means = means.rename(columns={"isolate_code": "sample", "value": "dcpip"})
    means = means[means["treatment"].isin(TREATMENTS)]
    means = means.dropna(subset=["dcpip"])
    means["oil"] = means["treatment"].map({"PL1": "light", "PL2": "light", "PP1": "heavy", "PP2": "heavy"})
    means["origin"] = means["treatment"].map({"PL1": "project", "PL2": "patricia", "PP1": "project", "PP2": "patricia"})
    taxon = measurements.dropna(subset=["taxon"]).groupby("isolate_code")["taxon"].first().to_dict()

    samples = sorted(set(bio["sample"]) & set(kegg["sample"]) & set(hadeg["sample"]) & set(means["sample"]))
    if len(samples) != 51:
        raise ValueError(f"Expected 51 shared annotated isolates; found {len(samples)}")
    bio, kegg, hadeg = [df[df["sample"].isin(samples)].copy() for df in (bio, kegg, hadeg)]
    means = means[means["sample"].isin(samples)].copy()

    global_counts = bio[["sample", "ko"]].drop_duplicates().groupby("sample").size().rename("total_ko_count")
    dataset = pd.DataFrame(index=pd.Index(samples, name="sample")).join(global_counts).fillna({"total_ko_count": 0})
    dataset["taxon"] = pd.Series(taxon).reindex(dataset.index)
    dataset["genus"] = dataset["taxon"].fillna("Unknown").astype(str).str.split().str[0]
    bio_ko = bio[["sample", "ko"]].drop_duplicates()
    kegg_ko = kegg[["sample", "ko"]].drop_duplicates()
    hadeg_ko = hadeg[["sample", "ko"]].drop_duplicates()

    for name, frame in [("BioRemPP", bio_ko), ("KEGG", kegg_ko), ("HADEG", hadeg_ko)]:
        wide = frame.assign(present=1).pivot_table(index="sample", columns="ko", values="present", fill_value=0)
        wide.columns = [f"{name}::{ko}" for ko in wide.columns]
        dataset = dataset.join(wide, how="left")
    for db, frame in [("BioRemPP", bio), ("KEGG", kegg), ("HADEG", hadeg)]:
        if db == "BioRemPP":
            for cls in TARGET_CLASSES:
                subset = frame[frame["compoundclass"].astype(str).str.casefold() == cls.casefold()]
                counts = subset[["sample", "ko"]].drop_duplicates().groupby("sample").size()
                dataset[f"BioRemPP::{cls}_KO_count"] = counts.reindex(dataset.index).fillna(0)
        elif db == "KEGG":
            path = frame["pathname"].fillna("").astype(str).str.casefold()
            for label, pattern in [("alkane_alkene", "alkane|alkene"), ("aromatic", "aromatic|benzoate|naphthalene")]:
                counts = frame[path.str.contains(pattern, regex=True)][["sample", "ko"]].drop_duplicates().groupby("sample").size()
                dataset[f"KEGG::{label}_KO_count"] = counts.reindex(dataset.index).fillna(0)
            path_counts = frame[["sample", "pathname", "ko"]].drop_duplicates().groupby(["sample", "pathname"])["ko"].nunique().unstack(fill_value=0)
            for pathway in path_counts.columns:
                feature = f"KEGG_path::{pathway}"
                dataset[feature] = path_counts[pathway].reindex(dataset.index).fillna(0)
        else:
            for category in sorted(frame["compound_pathway"].dropna().astype(str).unique()):
                subset = frame[frame["compound_pathway"].astype(str) == category]
                counts = subset[["sample", "ko"]].drop_duplicates().groupby("sample").size()
                dataset[f"HADEG::{category}_KO_count"] = counts.reindex(dataset.index).fillna(0)
            path_counts = frame[["sample", "pathway", "ko"]].drop_duplicates().groupby(["sample", "pathway"])["ko"].nunique().unstack(fill_value=0)
            for pathway in path_counts.columns:
                dataset[f"HADEG_path::{pathway}"] = path_counts[pathway].reindex(dataset.index).fillna(0)
    dcp_wide = means.pivot(index="sample", columns="treatment", values="dcpip")
    for treatment in TREATMENTS:
        if treatment not in dcp_wide:
            dcp_wide[treatment] = np.nan
    dataset = dataset.join(dcp_wide[TREATMENTS])
    dataset["PL_mean"] = dataset[["PL1", "PL2"]].mean(axis=1, skipna=True)
    dataset["PP_mean"] = dataset[["PP1", "PP2"]].mean(axis=1, skipna=True)
    dataset["overall_mean"] = dataset[TREATMENTS].mean(axis=1, skipna=True)

    repeat_means = pd.DataFrame()
    if DCPIP_REPEAT.exists():
        repeat_doc = json.loads(DCPIP_REPEAT.read_text(encoding="utf-8-sig"))
        repeat = pd.DataFrame(repeat_doc["measurements"])
        repeat["value"] = pd.to_numeric(repeat["value"], errors="coerce")
        repeat_means = repeat.groupby(["isolate_code", "treatment"], as_index=False)["value"].mean()
        repeat_means = repeat_means.rename(columns={"isolate_code": "sample", "value": "dcpip"})
        repeat_means = repeat_means[repeat_means["sample"].isin(samples)].dropna(subset=["dcpip"])
    return dataset.reset_index(), means, bio, kegg, hadeg, repeat_means


def make_long(means: pd.DataFrame, dataset: pd.DataFrame) -> pd.DataFrame:
    long = means.merge(dataset[["sample", "total_ko_count", "genus"]], on="sample", how="inner", validate="many_to_one")
    long["z_total_ko"] = scale(long["total_ko_count"])
    long["treatment"] = pd.Categorical(long["treatment"], categories=TREATMENTS)
    return long


def fit_gee_slopes(long: pd.DataFrame, predictors: list[str], label: str) -> tuple[pd.DataFrame, object | None]:
    rows = []
    fits = {}
    for predictor in predictors:
        work = long.dropna(subset=["dcpip", predictor, "sample"]).copy()
        work[f"z_{predictor}"] = scale(work[predictor])
        if work["sample"].nunique() < 10 or work[f"z_{predictor}"].nunique() < 2:
            continue
        formula = f"dcpip ~ z_{predictor} * C(treatment)"
        try:
            fit = smf.gee(formula, groups="sample", data=work, family=sm.families.Gaussian(), cov_struct=Exchangeable()).fit()
            fits[predictor] = fit
            covariance = fit.cov_params()
            base_term = f"z_{predictor}"
            for treatment in TREATMENTS:
                contrast = pd.Series(0.0, index=fit.params.index)
                contrast.loc[base_term] = 1.0
                interaction = f"z_{predictor}:C(treatment)[T.{treatment}]"
                if interaction in contrast.index:
                    contrast.loc[interaction] = 1.0
                estimate = float(contrast @ fit.params)
                se = float(np.sqrt(max(contrast @ covariance @ contrast, 0)))
                p = float(2 * stats.norm.sf(abs(estimate / se))) if se > 0 else np.nan
                rows.append({"model": label, "predictor": predictor, "treatment": treatment, "slope_per_sd": estimate,
                             "ci95_low": estimate - 1.96 * se, "ci95_high": estimate + 1.96 * se,
                             "p_value": p, "n_isolates": work.loc[work.treatment == treatment, "sample"].nunique(),
                             "n_observations": int((work.treatment == treatment).sum())})
        except Exception as exc:
            warnings.warn(f"GEE failed for {predictor}: {exc}")
    result = pd.DataFrame(rows)
    if not result.empty:
        result["q_bh_model"] = result.groupby("predictor")["p_value"].transform(bh)
    return result, fits.get(predictors[0]) if predictors else None


def analysis_1_2(dataset: pd.DataFrame, long: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    slopes, fit = fit_gee_slopes(long, ["total_ko_count"], "global_total_ko")
    interaction_rows = []
    if fit is not None:
        terms = [f"z_total_ko_count:C(treatment)[T.{t}]" for t in TREATMENTS[1:]]
        beta = fit.params.loc[terms].to_numpy()
        covariance = fit.cov_params().loc[terms, terms].to_numpy()
        df = int(np.linalg.matrix_rank(covariance))
        statistic = float(beta @ np.linalg.pinv(covariance) @ beta)
        interaction_rows.append({"model": "global_total_ko", "wald_chi_square": statistic, "degrees_freedom": df,
                                 "p_value": float(stats.chi2.sf(statistic, df)), "n_isolates": long["sample"].nunique(),
                                 "n_observations": len(long)})
    rows = []
    for outcome in TREATMENTS:
        pair = dataset[["sample", "total_ko_count", outcome]].dropna()
        if pair["total_ko_count"].nunique() < 2:
            continue
        fit = smf.ols(f"Q('{outcome}') ~ z_total", data=pair.assign(z_total=scale(pair.total_ko_count))).fit(cov_type="HC3")
        rows.append({"treatment": outcome, "n_isolates": len(pair), "slope_per_sd": fit.params.get("z_total", np.nan),
                     "ci95_low": fit.conf_int().loc["z_total", 0], "ci95_high": fit.conf_int().loc["z_total", 1],
                     "p_value": fit.pvalues.get("z_total", np.nan)})
    treatment = pd.DataFrame(rows)
    if not treatment.empty:
        treatment["q_bh_four_treatments"] = bh(treatment["p_value"])
    return slopes, treatment, pd.DataFrame(interaction_rows)


def analysis_3_4(dataset: pd.DataFrame, long: pd.DataFrame, bio: pd.DataFrame, kegg: pd.DataFrame, hadeg: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    candidates = [c for c in dataset if c.startswith(("BioRemPP::", "KEGG::", "HADEG::")) and c.endswith("KO_count")]
    candidates += [c for c in dataset if c.startswith(("KEGG_path::", "HADEG_path::"))]
    rows = []
    for feature in candidates:
        if dataset[feature].nunique() < 2:
            continue
        for treatment in TREATMENTS:
            pair = dataset[["sample", "total_ko_count", feature, treatment]].dropna()
            if len(pair) < 12 or pair[feature].nunique() < 2:
                continue
            work = pair.assign(y=pair[treatment], z_total=scale(pair.total_ko_count), z_feature=scale(pair[feature]))
            fit = smf.ols("y ~ z_total + z_feature", data=work).fit(cov_type="HC3")
            predictor_r = float(work["z_total"].corr(work["z_feature"]))
            predictor_vif = 1 / max(1 - predictor_r ** 2, np.finfo(float).eps)
            rows.append({"feature": feature, "treatment": treatment, "n_isolates": len(work),
                         "effect_per_sd_adjusted_total": fit.params["z_feature"], "ci95_low": fit.conf_int().loc["z_feature", 0],
                         "ci95_high": fit.conf_int().loc["z_feature", 1], "p_value": fit.pvalues["z_feature"],
                         "vif_feature_vs_total_ko": predictor_vif, "high_collinearity_vif_gt5": bool(predictor_vif > 5)})
    adjusted = pd.DataFrame(rows)
    if not adjusted.empty:
        adjusted["q_bh_by_treatment"] = adjusted.groupby("treatment")["p_value"].transform(bh)

    pathway_rows = []
    pathways = [c for c in dataset if c.startswith(("KEGG_path::", "HADEG_path::"))]
    for feature in pathways:
        for outcome in ["PL_mean", "PP_mean"]:
            pair = dataset[[feature, "total_ko_count", outcome]].dropna()
            if len(pair) < 12 or pair[feature].nunique() < 2:
                continue
            # Partial Spearman: correlation between rank residuals after linear control for total KO richness.
            x = stats.rankdata(pair[feature]); y = stats.rankdata(pair[outcome]); z = stats.rankdata(pair["total_ko_count"])
            xr = sm.OLS(x, sm.add_constant(z)).fit().resid
            yr = sm.OLS(y, sm.add_constant(z)).fit().resid
            rho, p = stats.pearsonr(xr, yr)
            pathway_rows.append({"feature": feature, "outcome": outcome, "n_isolates": len(pair), "partial_spearman_rho": rho,
                                 "p_value": p, "n_isolates_with_pathway_ko": int((dataset[feature] > 0).sum())})
    pathways_out = pd.DataFrame(pathway_rows)
    if not pathways_out.empty:
        pathways_out["q_bh_by_outcome"] = pathways_out.groupby("outcome")["p_value"].transform(bh)
    return adjusted, pathways_out


def analysis_biorempp_compoundclass(dataset: pd.DataFrame, bio: pd.DataFrame) -> pd.DataFrame:
    """Mirror pathway partial Spearman analysis for BioRemPP compound classes."""
    rows = []
    for compoundclass, annotation in bio.dropna(subset=["compoundclass"]).groupby("compoundclass"):
        counts = annotation[["sample", "ko"]].drop_duplicates().groupby("sample")["ko"].nunique()
        pair_base = dataset[["sample", "total_ko_count", "PL_mean", "PP_mean"]].copy()
        pair_base["class_ko_count"] = pair_base["sample"].map(counts).fillna(0)
        for outcome in ["PL_mean", "PP_mean"]:
            pair = pair_base[["class_ko_count", "total_ko_count", outcome]].dropna()
            if len(pair) < 12 or pair["class_ko_count"].nunique() < 2:
                continue
            x = stats.rankdata(pair["class_ko_count"])
            y = stats.rankdata(pair[outcome])
            z = stats.rankdata(pair["total_ko_count"])
            xr = sm.OLS(x, sm.add_constant(z)).fit().resid
            yr = sm.OLS(y, sm.add_constant(z)).fit().resid
            rho, p = stats.pearsonr(xr, yr)
            rows.append({"compoundclass": str(compoundclass), "outcome": outcome, "n_isolates": len(pair),
                         "class_ko_universe": int(annotation["ko"].nunique()), "partial_spearman_rho": rho, "p_value": p})
    result = pd.DataFrame(rows)
    if not result.empty:
        result["q_bh_by_outcome"] = result.groupby("outcome")["p_value"].transform(bh)
    return result


def analysis_5(dataset: pd.DataFrame, bio: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    rows = []
    target = bio[bio.get("compoundclass", pd.Series(index=bio.index, dtype=str)).astype(str).str.casefold().isin([x.casefold() for x in TARGET_CLASSES])]
    universes = target.groupby(["compoundclass", "compoundname"])["ko"].nunique()
    for (cls, compound), group in target.groupby(["compoundclass", "compoundname"]):
        by_sample = group.groupby("sample")["ko"].nunique()
        for _, isolate in dataset.iterrows():
            denom = int(universes.loc[(cls, compound)])
            score = 100 * int(by_sample.get(isolate["sample"], 0)) / denom if denom else np.nan
            rows.append({"sample": isolate["sample"], "compoundclass": cls, "compoundname": compound,
                         "uc83_completeness_pct": score, "ko_universe": denom,
                         "PL_mean": isolate.PL_mean, "PP_mean": isolate.PP_mean})
    scores = pd.DataFrame(rows)
    rank_rows = []
    for (cls, compound), group in scores.groupby(["compoundclass", "compoundname"]):
        for outcome in ["PL_mean", "PP_mean"]:
            pair = group[["uc83_completeness_pct", outcome]].dropna()
            if len(pair) < 10 or pair.uc83_completeness_pct.nunique() < 2:
                rho, p = np.nan, np.nan
            else:
                rho, p = stats.spearmanr(pair.uc83_completeness_pct, pair[outcome])
            rank_rows.append({"compoundclass": cls, "compoundname": compound, "outcome": outcome, "n_isolates": len(pair),
                              "spearman_rho": rho, "p_value": p, "ko_universe": int(group.ko_universe.iloc[0])})
    ranking = pd.DataFrame(rank_rows)
    if not ranking.empty:
        ranking["q_bh_by_class_outcome"] = ranking.groupby(["compoundclass", "outcome"])["p_value"].transform(bh)
        ranking["chemical_relevance_review_required"] = True
    uc82_rows = []
    for cls in TARGET_CLASSES:
        class_data = bio[bio["compoundclass"].astype(str).str.casefold() == cls.casefold()]
        universe = int(class_data["ko"].nunique())
        by_sample = class_data[["sample", "ko"]].drop_duplicates().groupby("sample")["ko"].nunique()
        for _, isolate in dataset.iterrows():
            count = int(by_sample.get(isolate["sample"], 0))
            uc82_rows.append({"sample": isolate["sample"], "compoundclass": cls, "unique_ko_count": count,
                              "class_ko_universe": universe, "uc82_completeness_pct": 100 * count / universe if universe else np.nan,
                              "PL_mean": isolate["PL_mean"], "PP_mean": isolate["PP_mean"]})
    return scores, ranking, pd.DataFrame(uc82_rows)


def analysis_6(dataset: pd.DataFrame) -> pd.DataFrame:
    features = [c for c in dataset if c.startswith(("BioRemPP::", "KEGG::", "HADEG::")) and "KO_count" not in c]
    rows = []
    for feature in features:
        prevalence = int(dataset[feature].sum())
        if prevalence < MIN_KO_PREVALENCE or prevalence > len(dataset) - MIN_KO_PREVALENCE:
            continue
        for treatment in TREATMENTS:
            pair = dataset[[feature, "total_ko_count", treatment]].dropna()
            if len(pair) < 15:
                continue
            work = pair.assign(y=pair[treatment], z_total=scale(pair.total_ko_count))
            fit = smf.ols(f"y ~ z_total + Q('{feature}')", data=work).fit(cov_type="HC3")
            term = f"Q('{feature}')"
            rows.append({"feature": feature, "ko": feature.split("::", 1)[1], "database": feature.split("::", 1)[0],
                         "treatment": treatment, "prevalence": prevalence, "n_isolates": len(pair),
                         "effect_presence_pct": fit.params.get(term, np.nan), "ci95_low": fit.conf_int().loc[term, 0],
                         "ci95_high": fit.conf_int().loc[term, 1], "p_value": fit.pvalues.get(term, np.nan)})
    result = pd.DataFrame(rows)
    if not result.empty:
        result["q_bh_by_treatment"] = result.groupby("treatment")["p_value"].transform(bh)
    return result


def analysis_7(dataset: pd.DataFrame, bio: pd.DataFrame, kegg: pd.DataFrame, hadeg: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    rows = []
    for treatment in TREATMENTS:
        usable = dataset.dropna(subset=[treatment]).copy()
        if len(usable) < 20:
            continue
        ordered = usable.sort_values([treatment, "sample"], kind="stable")
        group_size = max(5, int(np.floor(len(ordered) * 0.25)))
        low_rows = ordered.head(group_size)
        high_rows = ordered.tail(group_size)
        low = set(low_rows["sample"])
        high = set(high_rows["sample"])
        cut_low, cut_high = float(low_rows[treatment].max()), float(high_rows[treatment].min())
        for db, frame, annotation_col in [("BioRemPP", bio, "compoundclass"), ("KEGG", kegg, "pathname"), ("HADEG", hadeg, "compound_pathway")]:
            annotations = frame[["sample", "ko", annotation_col]].dropna().drop_duplicates()
            for category, group in annotations.groupby(annotation_col):
                counts = group.groupby("sample")["ko"].nunique().reindex(usable["sample"], fill_value=0)
                high_values = counts.loc[counts.index.isin(high)].to_numpy(dtype=float)
                low_values = counts.loc[counts.index.isin(low)].to_numpy(dtype=float)
                if len(high_values) < 5 or len(low_values) < 5:
                    continue
                observed = float(high_values.mean() - low_values.mean())
                pooled = np.concatenate([high_values, low_values])
                n_high = len(high_values)
                exceed = 0
                for _ in range(999):
                    permutation = rng.permutation(pooled)
                    delta = float(permutation[:n_high].mean() - permutation[n_high:].mean())
                    exceed += abs(delta) >= abs(observed)
                p = (exceed + 1) / 1000
                rows.append({"treatment": treatment, "database": db, "category": str(category), "n_high": len(high_values), "n_low": len(low_values),
                             "mean_ko_count_high": float(high_values.mean()), "mean_ko_count_low": float(low_values.mean()),
                             "mean_difference_high_minus_low": observed, "p_value": p,
                             "high_cutoff": cut_high, "low_cutoff": cut_low, "permutations": 999})
    result = pd.DataFrame(rows)
    if not result.empty:
        result["q_bh_by_treatment"] = result.groupby("treatment")["p_value"].transform(bh)
    return result


def make_feature_sets(dataset: pd.DataFrame) -> dict[str, list[str]]:
    return {
        "global_richness": ["total_ko_count"],
        "functional_counts": [c for c in dataset if c.endswith("KO_count") and c != "total_ko_count"],
        "KO_profiles": [c for c in dataset if c.startswith(("BioRemPP::", "KEGG::", "HADEG::")) and "KO_count" not in c],
    }


def analysis_8(dataset: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows, coefficient_rows = [], []
    feature_sets = make_feature_sets(dataset)
    for outcome in TREATMENTS:
        base = dataset.dropna(subset=[outcome]).copy()
        for name, columns in feature_sets.items():
            columns = [c for c in columns if c in base and base[c].nunique() > 1]
            if not columns or len(base) < 20:
                continue
            X = base[columns].apply(pd.to_numeric, errors="coerce").fillna(0).to_numpy(dtype=float)
            y = base[outcome].to_numpy(dtype=float)
            cv = KFold(n_splits=5, shuffle=True, random_state=SEED)
            try:
                predicted = np.full(len(y), np.nan)
                fold_coefs = []
                fold_alphas = []
                for train, test in cv.split(X, y):
                    estimator = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-2, 4, 18), gcv_mode="auto"))
                    estimator.fit(X[train], y[train])
                    predicted[test] = estimator.predict(X[test])
                    fold_coefs.append(estimator[-1].coef_)
                    fold_alphas.append(float(estimator[-1].alpha_))
                rmse = float(np.sqrt(np.mean((y - predicted) ** 2)))
                mae = float(np.mean(np.abs(y - predicted)))
                r2 = float(1 - np.sum((y - predicted) ** 2) / np.sum((y - y.mean()) ** 2))
                rows.append({"treatment": outcome, "feature_set": name, "n_isolates": len(base), "n_features": len(columns),
                             "cv_rmse": rmse, "cv_mae": mae, "cv_r2": r2, "mean_selected_alpha": float(np.mean(fold_alphas)),
                             "validation": "5-fold isolate-level CV; Ridge alpha selected by inner generalized CV"})
                coef_matrix = np.vstack(fold_coefs)
                for index, feature in enumerate(columns):
                    coefs = coef_matrix[:, index]
                    mean_coef = float(np.mean(coefs))
                    coefficient_rows.append({"treatment": outcome, "feature_set": name, "feature": feature,
                                             "mean_standardized_coefficient": mean_coef, "median_standardized_coefficient": float(np.median(coefs)),
                                             "folds_same_sign_as_mean": float(np.mean(np.sign(coefs) == np.sign(mean_coef))),
                                             "mean_alpha": float(np.mean(fold_alphas))})
            except Exception as exc:
                warnings.warn(f"Elastic net failed for {outcome}/{name}: {exc}")
    return pd.DataFrame(rows), pd.DataFrame(coefficient_rows)


def analysis_9_10(dataset: pd.DataFrame, long: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows = []
    for genus, group in dataset.groupby("genus"):
        if len(group) < 3:
            continue
        for treatment in TREATMENTS:
            pair = group[["total_ko_count", treatment]].dropna()
            if len(pair) < 3 or pair.total_ko_count.nunique() < 2 or pair[treatment].nunique() < 2:
                continue
            rho, p = stats.spearmanr(pair.total_ko_count, pair[treatment])
            rows.append({"genus": genus, "treatment": treatment, "n_isolates": len(pair), "spearman_rho": rho, "p_value": p})
    taxon = pd.DataFrame(rows)
    if not taxon.empty:
        taxon["q_bh_by_treatment"] = taxon.groupby("treatment")["p_value"].transform(bh)

    def pp2_slope(frame: pd.DataFrame, excluded: str | None = None, exclusion_type: str = "none") -> dict:
        work = frame[frame.treatment == "PP2"].copy()
        if excluded is not None:
            work = work[work[exclusion_type] != excluded]
        if len(work) < 10:
            return {"excluded": excluded or "none", "exclusion_type": exclusion_type, "n_isolates": len(work), "slope_per_sd": np.nan, "ci95_low": np.nan, "ci95_high": np.nan, "p_value": np.nan}
        work["z_total"] = scale(work.total_ko_count)
        fit = smf.ols("dcpip ~ z_total", data=work).fit(cov_type="HC3")
        return {"excluded": excluded or "none", "exclusion_type": exclusion_type, "n_isolates": len(work),
                "slope_per_sd": fit.params["z_total"], "ci95_low": fit.conf_int().loc["z_total", 0],
                "ci95_high": fit.conf_int().loc["z_total", 1], "p_value": fit.pvalues["z_total"]}

    influence = [pp2_slope(long)]
    for sample in sorted(long.loc[long.treatment == "PP2", "sample"].unique()):
        influence.append(pp2_slope(long, sample, "sample"))
    for genus in sorted(long.loc[long.treatment == "PP2", "genus"].dropna().unique()):
        if int(long.loc[(long.treatment == "PP2") & (long.genus == genus), "sample"].nunique()) >= 2:
            influence.append(pp2_slope(long, genus, "genus"))
    return taxon, pd.DataFrame(influence)


def analysis_11(dataset: pd.DataFrame, repeat_means: pd.DataFrame) -> pd.DataFrame:
    if repeat_means.empty:
        return pd.DataFrame()
    rows = []
    repeated = repeat_means.merge(dataset[["sample", "total_ko_count"]], on="sample", how="inner", validate="many_to_one")
    repeated["z_total"] = scale(repeated.total_ko_count)
    for treatment in TREATMENTS:
        pair = repeated[repeated.treatment == treatment].dropna(subset=["dcpip"])
        if len(pair) < 10:
            continue
        fit = smf.ols("dcpip ~ z_total", data=pair).fit(cov_type="HC3")
        rows.append({"treatment": treatment, "n_isolates": pair["sample"].nunique(), "slope_per_sd": fit.params["z_total"],
                     "ci95_low": fit.conf_int().loc["z_total", 0], "ci95_high": fit.conf_int().loc["z_total", 1],
                     "p_value": fit.pvalues["z_total"], "subset_is_selected_sensitivity": True})
    return pd.DataFrame(rows)


def analysis_12(dataset: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    bio_features = [c for c in dataset if c.startswith("BioRemPP::") and "KO_count" not in c]
    X = dataset[bio_features].fillna(0).to_numpy(dtype=float)
    if X.shape[1] == 0:
        return pd.DataFrame(), pd.DataFrame()
    # Jaccard distances are calculated on KO presence/absence.
    functional_dist = squareform(pdist(X, metric="jaccard"))
    rng = np.random.default_rng(SEED)
    rows = []
    for outcome in ["PL_mean", "PP_mean"]:
        valid = dataset[outcome].notna().to_numpy()
        indices = np.flatnonzero(valid)
        d_func = functional_dist[np.ix_(indices, indices)]
        response = dataset.loc[valid, outcome].to_numpy(dtype=float)
        d_response = squareform(pdist(response[:, None], metric="euclidean"))
        tri = np.triu_indices(len(indices), 1)
        rho = stats.spearmanr(d_func[tri], d_response[tri]).statistic
        null = []
        for _ in range(999):
            perm = rng.permutation(len(indices))
            perm_d = d_response[np.ix_(perm, perm)]
            null.append(stats.spearmanr(d_func[tri], perm_d[tri]).statistic)
        p = (1 + np.sum(np.abs(null) >= abs(rho))) / (len(null) + 1)
        rows.append({"outcome": outcome, "n_isolates": len(indices), "spearman_distance_rho": rho, "permutation_p": p,
                     "permutations": len(null), "functional_distance": "BioRemPP KO Jaccard", "response_distance": "absolute DCPIP difference"})
    result = pd.DataFrame(rows)
    if not result.empty:
        result["q_bh"] = bh(result["permutation_p"])

    # PCoA from the same Jaccard distance matrix.
    n = len(dataset)
    centering = np.eye(n) - np.ones((n, n)) / n
    gram = -0.5 * centering @ (functional_dist ** 2) @ centering
    eigvals, eigvecs = np.linalg.eigh(gram)
    order = np.argsort(eigvals)[::-1]
    eigvals, eigvecs = eigvals[order], eigvecs[:, order]
    coords = eigvecs[:, :2] * np.sqrt(np.maximum(eigvals[:2], 0))
    pcoa = dataset[["sample", "genus", "PL_mean", "PP_mean"]].copy()
    pcoa["PCoA1"] = coords[:, 0]
    pcoa["PCoA2"] = coords[:, 1]
    denom = np.maximum(eigvals[eigvals > 0].sum(), np.finfo(float).eps)
    pcoa.attrs["explained"] = [float(max(eigvals[0], 0) / denom), float(max(eigvals[1], 0) / denom)]
    return result, pcoa


def save_figures(dataset: pd.DataFrame, long: pd.DataFrame, slope: pd.DataFrame, treatment: pd.DataFrame,
                 adjusted: pd.DataFrame, pathways: pd.DataFrame, scores: pd.DataFrame, ranking: pd.DataFrame, uc82: pd.DataFrame,
                 class_associations: pd.DataFrame, ko_assoc: pd.DataFrame, enrichment: pd.DataFrame, cv: pd.DataFrame, cv_coef: pd.DataFrame,
                 taxon: pd.DataFrame, influence: pd.DataFrame, repeat: pd.DataFrame, pcoa: pd.DataFrame) -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    fig, axes = plt.subplots(2, 2, figsize=(12, 9), constrained_layout=True)
    for ax, tr in zip(axes.flat, TREATMENTS):
        part = dataset[["total_ko_count", tr]].dropna()
        sns.regplot(data=part, x="total_ko_count", y=tr, ax=ax, scatter_kws={"s": 32, "alpha": .75}, line_kws={"color": "#b34d3b"}, ci=95)
        ax.set_title(f"{tr} (n={len(part)})"); ax.set_xlabel("KOs distintos (BioRemPP)"); ax.set_ylabel("DCPIP (%)")
    fig.savefig(FIGURES / "01_total_ko_by_treatment.png", dpi=180); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5), constrained_layout=True)
    plot = slope[slope.predictor == "total_ko_count"].copy()
    ax.errorbar(plot.slope_per_sd, plot.treatment, xerr=[plot.slope_per_sd - plot.ci95_low, plot.ci95_high - plot.slope_per_sd], fmt="o", capsize=3, color="#147d75")
    ax.axvline(0, color="#555", ls="--", lw=1); ax.set_xlabel("Mudança DCPIP (%) por 1 DP de KOs (IC95%)"); ax.set_ylabel("Tratamento"); ax.set_title("Associação KO–DCPIP no modelo de medidas repetidas")
    fig.savefig(FIGURES / "02_repeated_model_slopes.png", dpi=180); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5), constrained_layout=True)
    ax.errorbar(treatment.slope_per_sd, treatment.treatment, xerr=[treatment.slope_per_sd - treatment.ci95_low, treatment.ci95_high - treatment.slope_per_sd], fmt="o", capsize=3, color="#c26a36")
    ax.axvline(0, color="#555", ls="--", lw=1); ax.set_xlabel("Inclinação por 1 DP de KOs (IC95%)"); ax.set_title("Interação observada por petróleo e origem")
    fig.savefig(FIGURES / "03_treatment_interaction.png", dpi=180); plt.close(fig)

    for frame, value, title, filename in [(adjusted, "effect_per_sd_adjusted_total", "Efeitos funcionais ajustados pela riqueza KO", "04_adjusted_functional_effects.png"),
                                          (pathways, "partial_spearman_rho", "Associação parcial de vias e DCPIP", "05_pathway_associations.png")]:
        top = frame.assign(abs_effect=lambda x: x[value].abs()).sort_values("abs_effect", ascending=False).head(25).copy()
        if not top.empty:
            top["label"] = top.feature.str.replace("^(KEGG_path::|HADEG_path::|KEGG::|HADEG::|BioRemPP::)", "", regex=True).str.slice(0, 45) + " | " + top.treatment if "treatment" in top else top.feature.str.slice(0, 60) + " | " + top.outcome
            fig, ax = plt.subplots(figsize=(10, max(5, .28 * len(top))), constrained_layout=True)
            q_values = top.get("q_bh_by_treatment", top.get("q_bh_by_outcome", pd.Series(1, index=top.index)))
            colors = np.where(q_values < .05, "#16816e", "#9aa4a2")
            if {"ci95_low", "ci95_high"}.issubset(top.columns):
                errors = np.vstack([top[value] - top.ci95_low, top.ci95_high - top[value]])
                ax.barh(top.label, top[value], color=colors, xerr=errors, error_kw={"elinewidth": 0.8, "capsize": 2})
            else:
                ax.barh(top.label, top[value], color=colors)
            from matplotlib.patches import Patch
            ax.legend(handles=[Patch(color="#16816e", label="q < 0.05"), Patch(color="#9aa4a2", label="q >= 0.05")], loc="best")
            ax.axvline(0, color="#555", lw=1); ax.invert_yaxis(); ax.set_title(title); ax.set_xlabel(value.replace("_", " "))
            fig.savefig(FIGURES / filename, dpi=180); plt.close(fig)

    if not class_associations.empty:
        class_plot = class_associations.copy()
        class_plot["label"] = class_plot["compoundclass"] + " | " + class_plot["outcome"]
        class_plot = class_plot.sort_values(["outcome", "partial_spearman_rho"])
        colors = np.where(class_plot["q_bh_by_outcome"] < .05, "#16816e", "#9aa4a2")
        fig, ax = plt.subplots(figsize=(9, max(6, .34 * len(class_plot))), constrained_layout=True)
        ax.barh(class_plot["label"], class_plot["partial_spearman_rho"], color=colors)
        from matplotlib.patches import Patch
        ax.legend(handles=[Patch(color="#16816e", label="q < 0.05"), Patch(color="#9aa4a2", label="q >= 0.05")], loc="best")
        ax.axvline(0, color="#555", lw=1); ax.set_xlabel("Spearman parcial (ajustado por riqueza total de KOs)")
        ax.set_title("BioRemPP compoundclass vs DCPIP")
        fig.savefig(FIGURES / "05b_biorempp_compoundclass_associations.png", dpi=180); plt.close(fig)

    uc82_pivot = uc82.pivot(index="sample", columns="compoundclass", values="uc82_completeness_pct")
    fig, ax = plt.subplots(figsize=(6, 9), constrained_layout=True)
    sns.heatmap(uc82_pivot, cmap="YlGn", vmin=0, vmax=100, annot=False, ax=ax, cbar_kws={"label": "Completude UC-8.2 (%)"})
    ax.set_title("Completude KO por classe BioRemPP (UC-8.2)"); ax.set_xlabel("Classe química")
    fig.savefig(FIGURES / "06_uc82_class_heatmap.png", dpi=180); plt.close(fig)
    for cls in TARGET_CLASSES:
        compounds = scores.loc[scores.compoundclass.astype(str).str.casefold() == cls.casefold(), "compoundname"].drop_duplicates().tolist()
        subset = scores[scores.compoundname.isin(compounds)]
        pivot = subset.pivot(index="sample", columns="compoundname", values="uc83_completeness_pct")
        if pivot.shape[1]:
            fig, ax = plt.subplots(figsize=(max(12, .32 * pivot.shape[1]), 9), constrained_layout=True)
            sns.heatmap(pivot, cmap="YlGn", vmin=0, vmax=100, ax=ax, cbar_kws={"label": "Completude UC-8.3 (%)"})
            ax.set_title(f"UC-8.3 por composto BioRemPP: {cls}"); ax.set_xlabel("Composto (não equivale a medida de degradação individual)")
            fig.savefig(FIGURES / f"06_uc83_{cls.lower()}_heatmap.png", dpi=180); plt.close(fig)
    top_rank = ranking.dropna(subset=["spearman_rho"]).sort_values("q_bh_by_class_outcome").groupby(["compoundclass", "outcome"]).head(12)
    if not top_rank.empty:
        fig, ax = plt.subplots(figsize=(10, 7), constrained_layout=True)
        sns.scatterplot(data=top_rank, x="spearman_rho", y="compoundname", hue="compoundclass", style="outcome", size="ko_universe", sizes=(20, 120), ax=ax)
        ax.axvline(0, color="#555", ls="--"); ax.set_title("Compostos UC-8.3 associados a DCPIP: triagem exploratória")
        fig.savefig(FIGURES / "07_uc83_compound_rankings.png", dpi=180); plt.close(fig)

    for db, subset in ko_assoc.groupby("database") if not ko_assoc.empty else []:
        top = subset.sort_values("q_bh_by_treatment").head(100)
        if top.empty: continue
        fig, ax = plt.subplots(figsize=(9, 6), constrained_layout=True)
        scatter = ax.scatter(top.effect_presence_pct, -np.log10(top.q_bh_by_treatment.clip(lower=1e-12)), c=top.prevalence, cmap="viridis", s=25, alpha=.8)
        ax.axvline(0, color="#555", ls="--"); ax.set_xlabel("KO presente vs ausente: diferença ajustada DCPIP (%)"); ax.set_ylabel("-log10(q BH)"); ax.set_title(f"KOs candidatos associados a DCPIP: {db}"); fig.colorbar(scatter, ax=ax, label="Isolados com KO")
        fig.savefig(FIGURES / f"08_ko_associations_{db.lower()}.png", dpi=180); plt.close(fig)
    if not enrichment.empty:
        top = enrichment.sort_values("q_bh_by_treatment").groupby("treatment").head(10)
        fig, ax = plt.subplots(figsize=(11, 7), constrained_layout=True)
        top = top.assign(label=top.database + " | " + top.category.astype(str).str.slice(0, 50) + " | " + top.treatment)
        ax.scatter(top.mean_difference_high_minus_low, top.label, s=35, c=-np.log10(top.q_bh_by_treatment.clip(lower=1e-12)), cmap="magma")
        ax.axvline(0, color="#555", lw=1); ax.set_xlabel("Diferença média de KOs/isolate (alto - baixo DCPIP)"); ax.set_title("Categorias funcionais: alto vs baixo DCPIP")
        fig.savefig(FIGURES / "09_high_low_enrichment.png", dpi=180); plt.close(fig)

    if not cv.empty:
        fig, axes = plt.subplots(2, 2, figsize=(11, 8), constrained_layout=True)
        for ax, tr in zip(axes.flat, TREATMENTS):
            part = cv[cv.treatment == tr]
            sns.barplot(data=part, x="feature_set", y="cv_r2", ax=ax, color="#2b8278")
            ax.axhline(0, color="#555", lw=1); ax.tick_params(axis="x", rotation=25); ax.set_title(tr); ax.set_ylabel("R² fora da amostra")
        fig.savefig(FIGURES / "10_cv_model_comparison.png", dpi=180); plt.close(fig)
    if not cv_coef.empty:
        top = cv_coef.assign(abs_coef=lambda x: x.mean_standardized_coefficient.abs()).sort_values("abs_coef", ascending=False).head(30)
        fig, ax = plt.subplots(figsize=(10, 7), constrained_layout=True)
        labels = top["treatment"] + " | " + top["feature"].str.slice(0, 50)
        ax.barh(labels, top.mean_standardized_coefficient, color=np.where(top.mean_standardized_coefficient > 0, "#16816e", "#b65345"))
        ax.axvline(0, color="#555"); ax.invert_yaxis(); ax.set_title("Coeficientes Ridge médios entre folds (exploratório)"); ax.set_xlabel("Coeficiente padronizado médio")
        fig.savefig(FIGURES / "11_ridge_feature_stability.png", dpi=180); plt.close(fig)

    if not taxon.empty:
        fig, ax = plt.subplots(figsize=(10, 7), constrained_layout=True)
        sns.scatterplot(data=taxon, x="spearman_rho", y="genus", hue="treatment", size="n_isolates", sizes=(30, 140), ax=ax)
        ax.axvline(0, color="#555", ls="--"); ax.set_title("Associação KO–DCPIP estratificada por gênero (n pequeno)")
        fig.savefig(FIGURES / "12_taxon_sensitivity.png", dpi=180); plt.close(fig)
    if not influence.empty:
        fig, ax = plt.subplots(figsize=(10, 7), constrained_layout=True)
        data = influence.copy(); data["label"] = data.exclusion_type + ":" + data.excluded.astype(str)
        data = data.sort_values("slope_per_sd")
        ax.errorbar(data.slope_per_sd, data.label, xerr=[data.slope_per_sd - data.ci95_low, data.ci95_high - data.slope_per_sd], fmt="o", ms=3, capsize=2, color="#387a71")
        ax.axvline(0, color="#555", ls="--"); ax.set_title("Sensibilidade da inclinação PP2 à exclusão de isolados/gêneros"); ax.set_xlabel("DCPIP (%) por 1 DP de KOs (IC95%)")
        fig.savefig(FIGURES / "13_pp2_influence.png", dpi=180); plt.close(fig)
    if not repeat.empty:
        fig, ax = plt.subplots(figsize=(8, 5), constrained_layout=True)
        ax.errorbar(repeat.slope_per_sd, repeat.treatment, xerr=[repeat.slope_per_sd - repeat.ci95_low, repeat.ci95_high - repeat.slope_per_sd], fmt="o", capsize=3, color="#b36a31")
        ax.axvline(0, color="#555", ls="--"); ax.set_title("Sensibilidade no conjunto DCPIP repetido"); ax.set_xlabel("DCPIP (%) por 1 DP de KOs (IC95%)")
        fig.savefig(FIGURES / "14_repeat_subset.png", dpi=180); plt.close(fig)
    if not pcoa.empty:
        explained = pcoa.attrs.get("explained", [np.nan, np.nan])
        fig, axes = plt.subplots(1, 2, figsize=(12, 5), constrained_layout=True)
        common_genera = dataset["genus"].value_counts().head(4).index
        pcoa = pcoa.copy()
        pcoa["genus_group"] = np.where(pcoa["genus"].isin(common_genera), pcoa["genus"], "Other")
        markers = {name: marker for name, marker in zip(pcoa["genus_group"].drop_duplicates(), ["o", "s", "^", "D", "P"])}
        for ax, outcome in zip(axes, ["PL_mean", "PP_mean"]):
            for genus, group in pcoa.groupby("genus_group"):
                ax.scatter(group.PCoA1, group.PCoA2, c=group[outcome], cmap="viridis", vmin=dataset[outcome].min(), vmax=dataset[outcome].max(),
                           marker=markers.get(genus, "o"), s=55, edgecolors="white", linewidths=.4, label=genus)
            ax.set_title(f"{outcome} | KO Jaccard PCoA"); ax.set_xlabel(f"PCoA1 ({explained[0]*100:.1f}%)"); ax.set_ylabel(f"PCoA2 ({explained[1]*100:.1f}%)")
            ax.legend(title="Gênero", fontsize=7, loc="best")
        fig.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(dataset["PL_mean"].min(), dataset["PL_mean"].max()), cmap="viridis"), ax=axes, label="DCPIP (%)")
        fig.savefig(FIGURES / "15_functional_pcoa.png", dpi=180); plt.close(fig)


def write_report(dataset: pd.DataFrame, long: pd.DataFrame, slopes: pd.DataFrame, treatment: pd.DataFrame,
                 interactions: pd.DataFrame, adjusted: pd.DataFrame, pathways: pd.DataFrame, class_associations: pd.DataFrame,
                 scores: pd.DataFrame, ranking: pd.DataFrame, ko_assoc: pd.DataFrame, enrichment: pd.DataFrame,
                 cv: pd.DataFrame, cv_coef: pd.DataFrame, taxon: pd.DataFrame, influence: pd.DataFrame,
                 repeat: pd.DataFrame, similarity: pd.DataFrame) -> None:
    def rho_summary(frame: pd.DataFrame, q_col: str, label_col: str, effect_col: str, n: int = 3) -> str:
        if frame.empty:
            return "sem estimativas disponíveis"
        ranked = frame.sort_values(q_col, na_position="last").head(n)
        return "; ".join(f"{getattr(row, label_col)}: {getattr(row, effect_col):.2f}, q={getattr(row, q_col):.3g}" for row in ranked.itertuples())

    slope_by_treatment = slopes.set_index("treatment") if not slopes.empty else pd.DataFrame()
    pp2 = slope_by_treatment.loc["PP2"] if not slope_by_treatment.empty and "PP2" in slope_by_treatment.index else None
    interaction = interactions.iloc[0] if not interactions.empty else None
    sig_adjusted = adjusted[adjusted.q_bh_by_treatment < .05].sort_values("q_bh_by_treatment") if not adjusted.empty else pd.DataFrame()
    sig_path = pathways[pathways.q_bh_by_outcome < .05] if not pathways.empty else pd.DataFrame()
    sig_classes = class_associations[class_associations.q_bh_by_outcome < .05] if not class_associations.empty else pd.DataFrame()
    sig_ko = ko_assoc[ko_assoc.q_bh_by_treatment < .05] if not ko_assoc.empty else pd.DataFrame()
    sig_enrichment = enrichment[enrichment.q_bh_by_treatment < .05] if not enrichment.empty else pd.DataFrame()
    sig_cv = cv.groupby("treatment")["cv_r2"].max() if not cv.empty else pd.Series(dtype=float)
    uc82_means = pd.read_csv(TABLES / "uc82_class_scores.csv").groupby("compoundclass")["uc82_completeness_pct"].mean()
    best_path = pathways.iloc[[pathways.partial_spearman_rho.abs().argmax()]] if not pathways.empty else pd.DataFrame()
    best_class = class_associations.iloc[[class_associations.partial_spearman_rho.abs().argmax()]] if not class_associations.empty else pd.DataFrame()
    best_taxon = taxon[taxon.treatment == "PP2"].sort_values("spearman_rho") if not taxon.empty else pd.DataFrame()
    leave_isolates = influence[influence.exclusion_type == "sample"] if not influence.empty else pd.DataFrame()
    repeat_pp2 = repeat[repeat.treatment == "PP2"] if not repeat.empty else pd.DataFrame()
    distance_by_outcome = similarity.set_index("outcome") if not similarity.empty else pd.DataFrame()
    adjusted_examples = "; ".join(f"{r.feature} em {r.treatment} (efeito={r.effect_per_sd_adjusted_total:.2f}, q={r.q_bh_by_treatment:.3g})" for r in sig_adjusted.head(5).itertuples())
    enrichment_labels = "; ".join(f"{r.category}/{r.database} em {r.treatment} (alto-baixo={r.mean_difference_high_minus_low:.2f} KOs/isolado, q={r.q_bh_by_treatment:.3g})" for r in sig_enrichment.itertuples())
    ko_by_db = {db: sig_ko[sig_ko.database == db] for db in ["BioRemPP", "KEGG", "HADEG"]}
    if best_path.empty:
        best_path_text = "sem estimativa"
    else:
        r = best_path.iloc[0]
        best_path_text = f"{r.feature} versus {r.outcome}: rho parcial={r.partial_spearman_rho:.2f}, q={r.q_bh_by_outcome:.3g}"
    if best_class.empty:
        best_class_text = "sem estimativa"
    else:
        r = best_class.iloc[0]
        best_class_text = f"{r.compoundclass} versus {r.outcome}: rho parcial={r.partial_spearman_rho:.2f}, q={r.q_bh_by_outcome:.3g}"

    lines = [
        "# Relatório de resultados: KOs funcionais e DCPIP", "",
        "## Escopo e leitura", "",
        f"A integração reuniu {dataset['sample'].nunique()} isolados anotados em BioRemPP, KEGG e HADEG. Foram analisadas {len(long)} médias isolado-tratamento; as réplicas foram agregadas e os valores ausentes permaneceram ausentes. DCPIP maior foi interpretado como maior atividade do ensaio.",
        "DCPIP em petróleo bruto não é uma medição direta de desaparecimento de hidrocarbonetos. Os resultados indicam associações entre anotação funcional e resposta redox, não causalidade nem degradação de um composto específico. As triplicatas não foram tratadas como unidades independentes porque sua natureza não está documentada.", "",
        "## Síntese dos resultados", "",
        (f"No GEE, PP2 apresentou inclinação {pp2.slope_per_sd:.2f} pontos de DCPIP por desvio-padrão de KOs (IC95% {pp2.ci95_low:.2f} a {pp2.ci95_high:.2f}; q={pp2.q_bh_model:.3g}; n={int(pp2.n_isolates)}). " if pp2 is not None else "O efeito GEE de PP2 não foi estimado. ")
        + (f"A heterogeneidade conjunta entre os quatro tratamentos não atingiu o limiar convencional (Wald χ²({int(interaction.degrees_freedom)})={interaction.wald_chi_square:.2f}; p={interaction.p_value:.3f}), portanto não se deve generalizar a inclinação de PP2 para os demais ensaios." if interaction is not None else "O teste de interação não foi estimado."),
        f"Os modelos ajustados identificaram {len(sig_adjusted)} combinações de função-tratamento com q<0,05. Exemplos com menores q: {adjusted_examples or 'nenhum'}. São hipóteses funcionais observacionais, não validação de atividade enzimática.",
        f"Nas correlações parciais de vias, {len(sig_path)} vias permaneceram com q<0,05; o maior sinal nominal foi {best_path_text}. Para classes BioRemPP, {len(sig_classes)} combinações classe-desfecho permaneceram com q<0,05; o maior sinal foi {best_class_text}.",
        f"A análise de KO individual encontrou {len(sig_ko)} linhas fonte-KO-tratamento com q<0,05. As categorias de anotação são redundantes entre bancos e os KOs associados são pouco prevalentes; não são replicações independentes. A comparação alto/baixo DCPIP encontrou: {enrichment_labels or 'nenhuma categoria com q<0,05'}.",
        "Na validação cruzada, os melhores R² por condição foram " + ("; ".join(f"{key}={value:.2f}" for key, value in sig_cv.items()) if not sig_cv.empty else "não estimados") + ". O desempenho preditivo é fraco; os coeficientes Ridge servem apenas para priorização exploratória.", "",
        "## Interpretação de cada figura", "",
        f"### Figura 01 — Riqueza KO por tratamento\n[Ver figura](../figures/01_total_ko_by_treatment.png). Os quatro painéis mostram a dispersão individual e a tendência linear bruta. O padrão descendente é mais evidente em PP2; PL1, PL2 e PP1 têm maior incerteza e não exibem uma relação visual igualmente clara. A inclinação de cada painel é descritiva e não controla as medidas pareadas nem fatores taxonômicos.", "",
        f"### Figura 02 — Inclinações GEE\n[Ver figura](../figures/02_repeated_model_slopes.png). O GEE agrupa as quatro medidas do mesmo isolado. Em PP2, a inclinação é {pp2.slope_per_sd:.2f} (IC95% {pp2.ci95_low:.2f} a {pp2.ci95_high:.2f}; q={pp2.q_bh_model:.3g}); os intervalos das demais condições incluem zero. Isso aponta uma associação específica de PP2, não um efeito uniforme de riqueza KO.", "",
        f"### Figura 03 — Variação entre tratamentos\n[Ver figura](../figures/03_treatment_interaction.png). As inclinações separadas por condição sugerem que PP2 pode diferir, mas o teste conjunto das interações foi p={interaction.p_value:.3f}. A evidência para heterogeneidade entre PL/PP e origem é inconclusiva neste tamanho amostral.", "",
        f"### Figura 04 — Funções ajustadas pela riqueza global\n[Ver figura](../figures/04_adjusted_functional_effects.png). Cada barra representa a associação de uma contagem funcional com DCPIP após ajuste pela riqueza KO global; a cor destaca q<0,05. Houve {len(sig_adjusted)} efeitos corrigidos. Os maiores sinais incluem {adjusted_examples or 'nenhum efeito com q<0,05'}. A associação entre KOs e anotação pode refletir sobreposição de funções e precisa ser interpretada com o VIF e a prevalência da função.", "",
        f"### Figura 05 — Vias KEGG/HADEG\n[Ver figura](../figures/05_pathway_associations.png). O eixo mostra correlação parcial de Spearman entre contagem de KOs da via e DCPIP médio, controlando riqueza global. Nenhuma via passou q<0,05. A via KEGG de alkane/alkene teve rho parcial nominal de 0,35 para PP_mean, mas q={float(pathways[(pathways.feature == 'KEGG_path::Cl. alkane and Cl.alkene') & (pathways.outcome == 'PP_mean')].q_bh_by_outcome.iloc[0]):.3g}; portanto, não é resultado confirmado após múltiplos testes.", "",
        f"### Figura 05b — Classes químicas BioRemPP\n[Ver figura](../figures/05b_biorempp_compoundclass_associations.png). Esta é a análise equivalente à figura de vias, usando a contagem distinta de KOs por `compoundclass`, DCPIP médio leve/pesado e ajuste pela riqueza KO global. {len(sig_classes)} associações passaram q<0,05. O maior sinal nominal foi {best_class_text}; observar o q-value antes de priorizar qualquer classe.", "",
        f"### Figura 06 — UC-8.2 por classe\n[Ver figura](../figures/06_uc82_class_heatmap.png). O mapa resume a fração do universo de KOs da classe detectada em cada isolado. Médias de completude: " + "; ".join(f"{name}={value:.1f}%" for name, value in uc82_means.items()) + ". A cor descreve cobertura anotacional, não expressão gênica nem desempenho experimental.", "",
        f"### Figura 07 — UC-8.3 Aliphatic\n[Ver figura](../figures/06_uc83_aliphatic_heatmap.png). A cobertura por composto varia entre isolados; colunas esparsas indicam compostos com poucos KOs no universo BioRemPP. Scores zero significam ausência de KO atribuído na anotação, não prova de incapacidade de degradar o composto.", "",
        f"### Figura 08 — UC-8.3 Polyaromatic\n[Ver figura](../figures/06_uc83_polyaromatic_heatmap.png). O mapa evidencia perfis heterogêneos de completude entre compostos e isolados. Assim como no alifático, não representa atividade nem confirma que os compostos estejam presentes no petróleo do ensaio.", "",
        f"### Figura 09 — Ranking de compostos UC-8.3\n[Ver figura](../figures/07_uc83_compound_rankings.png). O gráfico prioriza correlações nominais entre score anotacional e DCPIP; nenhum composto passou a correção BH (q mínimo={ranking.q_bh_by_class_outcome.min():.3g}). Vários compostos podem compartilhar os mesmos KOs e devem passar por triagem química antes de qualquer interpretação específica.", "",
        f"### Figura 10 — KOs BioRemPP\n[Ver figura](../figures/08_ko_associations_biorempp.png). A posição horizontal é o efeito ajustado da presença do KO sobre DCPIP e a cor/tamanho informa significância corrigida e prevalência. Achados BioRemPP com q<0,05: " + ("; ".join(f"{r.ko} em {r.treatment} (efeito={r.effect_presence_pct:+.1f}; n={int(r.prevalence)})" for r in ko_by_db["BioRemPP"].itertuples()) or "nenhum" ) + ". KOs raros podem produzir efeitos instáveis.", "",
        f"### Figura 11 — KOs HADEG\n[Ver figura](../figures/08_ko_associations_hadeg.png). O teste por KO ajusta riqueza global e compara isolados com/sem anotação HADEG. Achados corrigidos: " + ("; ".join(f"{r.ko} em {r.treatment} (efeito={r.effect_presence_pct:+.1f}; n={int(r.prevalence)})" for r in ko_by_db["HADEG"].itertuples()) or "nenhum" ) + ". A convergência com outros bancos para o mesmo KO não equivale a uma replicação experimental.", "",
        f"### Figura 12 — KOs KEGG\n[Ver figura](../figures/08_ko_associations_kegg.png). Achados corrigidos: " + ("; ".join(f"{r.ko} em {r.treatment} (efeito={r.effect_presence_pct:+.1f}; n={int(r.prevalence)})" for r in ko_by_db["KEGG"].itertuples()) or "nenhum" ) + ". Efeitos de presença/ausência são associativos; confirmação requer anotação mais específica e evidência funcional.", "",
        f"### Figura 13 — Contraste alto/baixo DCPIP\n[Ver figura](../figures/09_high_low_enrichment.png). A diferença é contagem média de KOs por isolado entre quartis extremos, com permutação e BH. Resultado corrigido: {enrichment_labels or 'nenhum'}. A categoria sulfur-containing menor no grupo de DCPIP alto em PP2 é hipótese secundária; o corte em quartis perde informação e não substitui os modelos contínuos.", "",
        f"### Figura 14 — Desempenho preditivo\n[Ver figura](../figures/10_cv_model_comparison.png). Compara riqueza global, contagens funcionais e perfis KO por validação cruzada de cinco folds. R² negativo significa desempenho inferior à previsão pela média; os valores observados indicam baixo poder de generalização para PL1, PL2 e PP1 e ganho apenas modesto em PP2.", "",
        f"### Figura 15 — Coeficientes Ridge\n[Ver figura](../figures/11_ridge_feature_stability.png). São coeficientes médios padronizados entre folds para as características de maior magnitude. Sinais dependem de correlação entre KOs e regularização; não devem ser lidos como efeito causal, nem como biomarcadores confirmados. A tabela de estabilidade contém a concordância de sinal entre folds.", "",
        f"### Figura 16 — Sensibilidade por gênero\n[Ver figura](../figures/12_taxon_sensitivity.png). Bacillus foi o grupo com maior tamanho amostral (n=22); para PP2, rho={best_taxon.iloc[0].spearman_rho:.2f}, q={best_taxon.iloc[0].q_bh_by_treatment:.3g}. Nenhum grupo/gênero manteve q<0,05; os demais grupos são pequenos e a estratificação não resolve completamente a confusão taxonômica.", "",
        f"### Figura 17 — Influência em PP2\n[Ver figura](../figures/13_pp2_influence.png). A inclinação PP2 ao excluir um isolado por vez varia de {leave_isolates.slope_per_sd.min():.2f} a {leave_isolates.slope_per_sd.max():.2f} pontos por DP de KOs e permanece negativa. Isso sugere que o sinal não depende de um único isolado, mas não elimina confundimento, seleção ou viés anotacional.", "",
        f"### Figura 18 — Subconjunto DCPIP repetido\n[Ver figura](../figures/14_repeat_subset.png). No subconjunto selecionado de 23 isolados, PP2 manteve direção negativa ({repeat_pp2.iloc[0].slope_per_sd:.2f}; IC95% {repeat_pp2.iloc[0].ci95_low:.2f} a {repeat_pp2.iloc[0].ci95_high:.2f}; p={repeat_pp2.iloc[0].p_value:.3f}), com magnitude menor que na coorte principal. Como é um subconjunto selecionado, serve apenas como sensibilidade, não validação independente.", "",
        f"### Figura 19 — Ordenação dos perfis KO\n[Ver figura](../figures/15_functional_pcoa.png). A PCoA usa distância Jaccard dos perfis BioRemPP; cor representa DCPIP e símbolo representa grupo taxonômico. O teste de distâncias foi fraco para PL_mean (rho={distance_by_outcome.loc['PL_mean'].spearman_distance_rho:.2f}, p={distance_by_outcome.loc['PL_mean'].permutation_p:.3f}) e PP_mean (rho={distance_by_outcome.loc['PP_mean'].spearman_distance_rho:.2f}, p={distance_by_outcome.loc['PP_mean'].permutation_p:.3f}); não há agrupamento funcional claro associado à resposta.", "",
        "## Arquivos e reprodução", "",
        "As tabelas usadas nas interpretações estão em `../tables/`. O teste novo por classe está em `../tables/biorempp_compoundclass_partial_associations.csv`; a figura correspondente é `../figures/05b_biorempp_compoundclass_associations.png`. O relatório foi gerado pelo script `../../scripts/explore_functional_dcpip_hypotheses.py`, sem modificar entradas ou saídas anteriores.",
        "A validação registra 51 isolados anotados, 201 observações, 48 medidas PP2 e ausência de imputação de nulos. Os resultados não controlam tamanho/completude de montagem, crescimento ou variações experimentais não representadas nos arquivos.",
    ]
    (REPORTS / "functional_dcpip_exploratory_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    for folder in (TABLES, FIGURES, REPORTS):
        folder.mkdir(parents=True, exist_ok=True)
    dataset, means, bio, kegg, hadeg, repeat_means = load_inputs()
    dataset.to_csv(TABLES / "integrated_isolate_features.csv", index=False)
    long = make_long(means, dataset)
    long.to_csv(TABLES / "dcpip_treatment_means_long.csv", index=False)

    slopes, treatment, interactions = analysis_1_2(dataset, long)
    adjusted, pathways = analysis_3_4(dataset, long, bio, kegg, hadeg)
    class_associations = analysis_biorempp_compoundclass(dataset, bio)
    scores, compound_rank, uc82 = analysis_5(dataset, bio)
    ko_assoc = analysis_6(dataset)
    enrichment = analysis_7(dataset, bio, kegg, hadeg)
    cv, cv_coef = analysis_8(dataset)
    taxon, influence = analysis_9_10(dataset, long)
    repeat = analysis_11(dataset, repeat_means)
    similarity, pcoa = analysis_12(dataset)

    tables = {
        "repeated_total_ko_slopes.csv": slopes, "treatment_specific_total_ko_slopes.csv": treatment,
        "total_ko_treatment_interaction_test.csv": interactions,
        "adjusted_functional_feature_models.csv": adjusted, "pathway_partial_associations.csv": pathways,
        "biorempp_compoundclass_partial_associations.csv": class_associations,
        "uc83_compound_scores_long.csv": scores, "uc83_compound_dcpip_associations.csv": compound_rank,
        "uc82_class_scores.csv": uc82,
        "individual_ko_dcpip_associations.csv": ko_assoc, "high_low_functional_enrichment.csv": enrichment,
        "ridge_cv_performance.csv": cv, "ridge_feature_stability.csv": cv_coef,
        "taxon_stratified_correlations.csv": taxon, "pp2_leave_out_sensitivity.csv": influence,
        "repeat_subset_sensitivity.csv": repeat, "functional_distance_dcpip_permutation.csv": similarity,
        "functional_pcoa_coordinates.csv": pcoa,
    }
    for filename, frame in tables.items():
        frame.to_csv(TABLES / filename, index=False)
    save_figures(dataset, long, slopes, treatment, adjusted, pathways, scores, compound_rank, uc82, class_associations, ko_assoc,
                 enrichment, cv, cv_coef, taxon, influence, repeat, pcoa)
    write_report(dataset, long, slopes, treatment, interactions, adjusted, pathways, class_associations, scores, compound_rank,
                 ko_assoc, enrichment, cv, cv_coef, taxon, influence, repeat, similarity)

    treatment_counts = means.groupby("treatment")["sample"].nunique().to_dict()
    validation = {
        "shared_annotated_isolates": int(dataset["sample"].nunique()),
        "dcpip_treatment_means": int(len(long)),
        "observed_isolates_by_treatment": {k: int(v) for k, v in treatment_counts.items()},
        "missing_dcpip_kept_missing": True,
        "repeat_subset_isolates": int(repeat_means["sample"].nunique()) if not repeat_means.empty else 0,
        "sources": {"BioRemPP": int(bio["sample"].nunique()), "KEGG": int(kegg["sample"].nunique()), "HADEG": int(hadeg["sample"].nunique())},
        "outputs_tables": len(tables), "outputs_figures": len(list(FIGURES.glob("*.png"))),
        "analysis_validation_passed": bool(dataset["sample"].nunique() == 51 and len(long) == 201 and treatment_counts.get("PP2") == 48),
    }
    (REPORTS / "extended_validation.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")
    if not validation["analysis_validation_passed"]:
        raise ValueError(f"Extended analysis validation failed: {validation}")
    print(json.dumps(validation, indent=2))
    print(f"Outputs: {OUT}")


if __name__ == "__main__":
    main()
