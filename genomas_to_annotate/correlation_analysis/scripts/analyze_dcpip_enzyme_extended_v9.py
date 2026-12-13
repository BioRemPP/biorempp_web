from __future__ import annotations

import json
import re
import sys
import warnings
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
import pandas as pd
import seaborn as sns
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from statsmodels.genmod.cov_struct import Independence
from statsmodels.genmod.families import Gaussian


PROJECT = Path(__file__).resolve().parents[1]
CONS_MODEL = PROJECT.parent / "cons_model"
WORKBOOK = PROJECT / "new_data" / "DCPIP .xlsx"
BIOREMPP = CONS_MODEL / "TABLE_RESULTS" / "BioRemPP_Results (9).csv"
KEGG = CONS_MODEL / "TABLE_RESULTS" / "KEGG_Results (1).csv"
HADEG = CONS_MODEL / "TABLE_RESULTS" / "HADEG_Results (4).csv"
DCPIP_MAIN = CONS_MODEL / "dcpips" / "dcpips_measurements_normalized.json"
DCPIP_REPEAT = CONS_MODEL / "dcpips" / "dcpips_repeated_consolidated_measurements_normalized.json"
OUT = PROJECT / "results" / "extended_v9"
TABLES, FIGURES, REPORTS = OUT / "tables", OUT / "figures", OUT / "reports"
TREATMENTS = ["PL1", "PL2", "PP1", "PP2"]
SOURCES = ["julia", "jose", "json_primary", "json_repeated"]
SOURCE_LABELS = {
    "julia": "Júlia", "jose": "José",
    "json_primary": "JSON principal", "json_repeated": "JSON repetido",
}
COLORS = {"PL1": "#3973ac", "PL2": "#d87938", "PP1": "#16816e", "PP2": "#c6535b"}
CLASS_LABELS = ["Aliphatic", "Aromatic", "Polyaromatic"]
MIN_PREVALENCE = 5
SEED = 421009
sys.path.insert(0, str(PROJECT / "scripts"))
import analyze_dcpip_extended_v8_figure1 as v8  # noqa: E402


def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, sep=None, engine="python", encoding="utf-8-sig")


def bh(values: pd.Series) -> pd.Series:
    result = pd.Series(np.nan, index=values.index, dtype=float)
    valid = values.dropna().astype(float)
    if valid.empty:
        return result
    order = valid.sort_values().index
    adjusted = valid.loc[order].to_numpy() * len(valid) / np.arange(1, len(valid) + 1)
    adjusted = np.minimum.accumulate(adjusted[::-1])[::-1].clip(0, 1)
    result.loc[order] = adjusted
    return result


def valid_text(series: pd.Series) -> pd.Series:
    value = series.fillna("").astype(str).str.strip()
    return value[(value != "") & (~value.str.casefold().isin({"#n/d", "nan", "none", "null"}))]


def clean_annotations() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    bio = read_csv(BIOREMPP)
    bio.columns = [str(column).strip().lower() for column in bio.columns]
    required = {"sample", "ko", "genesymbol", "enzyme_activity", "compoundclass"}
    missing = required - set(bio.columns)
    if missing:
        raise ValueError(f"BioRemPP missing columns: {sorted(missing)}")
    bio["sample"] = bio["sample"].astype(str).str.strip().str.upper()
    bio["ko"] = bio.ko.astype(str).str.strip().str.upper()
    bio["genesymbol"] = bio.genesymbol.fillna("").astype(str).str.strip()
    bio["enzyme_activity"] = bio.enzyme_activity.fillna("").astype(str).str.strip()
    bio["compoundclass"] = bio.compoundclass.fillna("").astype(str).str.strip()
    bio = bio[bio["sample"].ne("") & bio.ko.str.fullmatch(r"K\d{5}", na=False)].copy()
    bio["activity_valid"] = bio.enzyme_activity.ne("") & ~bio.enzyme_activity.str.casefold().isin(
        {"#n/d", "nan", "none", "null"}
    )
    bio["gene_valid"] = bio.genesymbol.ne("") & ~bio.genesymbol.str.casefold().isin(
        {"#n/d", "nan", "none", "null"}
    )
    bio["class_valid"] = bio.compoundclass.str.casefold().isin({x.casefold() for x in CLASS_LABELS})
    enzyme = bio[bio.activity_valid & bio.gene_valid].copy()
    ko_enzyme = bio[bio.activity_valid].copy()
    total = bio[["sample", "ko"]].drop_duplicates()
    return bio, enzyme, ko_enzyme, total


def official_taxa(workbook: openpyxl.Workbook) -> dict[str, str]:
    sheet_name = next((s for s in workbook.sheetnames if "oficial" in s.casefold()), None)
    if not sheet_name:
        return {}
    ws = workbook[sheet_name]
    taxa: dict[str, str] = {}
    for row in range(1, ws.max_row + 1):
        text = str(ws.cell(row, 1).value or "").strip()
        match = re.match(r"^([A-Za-z0-9-]+)\s*[-–—]\s*(.+)$", text)
        if match:
            taxa[match.group(1).upper()] = match.group(2).strip()
    return taxa


def load_dcpip_sources(workbook: openpyxl.Workbook) -> tuple[dict[str, pd.DataFrame], dict[str, object]]:
    sources: dict[str, pd.DataFrame] = {}
    audit: dict[str, object] = {}
    for key, sheet in v8.SHEETS.items():
        if sheet not in workbook.sheetnames:
            raise ValueError(f"DCPIP worksheet not found: {sheet}")
        raw, exclusions, sections = v8.parse_sheet(workbook[sheet], key)
        raw["source_block"] = raw.source_block.astype(str)
        raw = raw.rename(columns={"dcpip_pct": "dcpip_pct"})
        raw["taxon"] = raw.isolate.map(official_taxa(workbook))
        sources[key] = raw[["isolate", "treatment", "source_block", "dcpip_pct", "taxon"]].copy()
        audit[key] = {"sheet": sheet, "valid_positive_replicates": len(raw),
                      "isolates_before_annotation_match": raw.isolate.nunique(),
                      "blocks": len(sections), "excluded": exclusions}

    for key, path, repeated in (
        ("json_primary", DCPIP_MAIN, False), ("json_repeated", DCPIP_REPEAT, True),
    ):
        document = json.loads(path.read_text(encoding="utf-8-sig"))
        raw = pd.DataFrame(document["measurements"])
        raw["isolate"] = raw.isolate_code.astype(str).str.strip().str.upper()
        raw["dcpip_pct"] = pd.to_numeric(raw.value, errors="coerce")
        raw = raw[np.isfinite(raw.dcpip_pct) & raw.dcpip_pct.gt(0)].copy()
        raw["treatment"] = raw.treatment.astype(str).str.strip().str.upper()
        raw = raw[raw.treatment.isin(TREATMENTS)]
        raw["taxon"] = raw.taxon.fillna("").astype(str).str.strip()
        # In the consolidated JSON, record_id identifies the isolate, not an independent run/batch.
        raw["source_block"] = "json_repeated_no_batch_metadata" if repeated else "json_primary_no_batch_metadata"
        sources[key] = raw[["isolate", "treatment", "source_block", "dcpip_pct", "taxon"]].copy()
        audit[key] = {"input": path.name, "valid_positive_replicates": len(raw),
                      "isolates_before_annotation_match": raw.isolate.nunique(),
                      "blocks": raw.source_block.nunique(),
                      "excluded_nonpositive_or_invalid": int(len(document["measurements"]) - len(raw))}
    return sources, audit


def make_feature_tables(bio: pd.DataFrame, enzyme: pd.DataFrame,
                        ko_enzyme: pd.DataFrame, total: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    samples = sorted(total["sample"].unique())
    base = pd.DataFrame({"sample": samples})
    total_counts = total.groupby("sample").ko.nunique().rename("total_ko_count")
    base = base.merge(total_counts, on="sample", how="left")
    for cls in CLASS_LABELS:
        counts = bio[bio.class_valid & bio.compoundclass.str.casefold().eq(cls.casefold())]
        counts = counts[["sample", "ko"]].drop_duplicates().groupby("sample").ko.nunique()
        base[f"{cls}_ko_count"] = base["sample"].map(counts).fillna(0).astype(int)

    genes = (enzyme[["sample", "enzyme_activity", "genesymbol"]].drop_duplicates()
             .groupby(["sample", "enzyme_activity"]).genesymbol.nunique().rename("gene_symbol_count").reset_index())
    kos = (ko_enzyme[["sample", "enzyme_activity", "ko"]].drop_duplicates()
           .groupby(["sample", "enzyme_activity"]).ko.nunique().rename("activity_ko_count").reset_index())
    activities = sorted(enzyme.enzyme_activity.unique())
    matrix = base.set_index("sample")
    feature_columns = {}
    for activity in activities:
        g = genes[genes.enzyme_activity.eq(activity)].set_index("sample").gene_symbol_count
        k = kos[kos.enzyme_activity.eq(activity)].set_index("sample").activity_ko_count
        feature_columns[f"GENE::{activity}"] = g.reindex(matrix.index).fillna(0).astype(int)
        feature_columns[f"KO::{activity}"] = k.reindex(matrix.index).fillna(0).astype(int)
    matrix = pd.concat([matrix, pd.DataFrame(feature_columns, index=matrix.index)], axis=1)
    return matrix.reset_index(), genes, kos


def activity_feature(activity: str) -> str:
    return f"GENE::{activity}"


def feature_kind(feature: str) -> str:
    return "gene_symbols" if feature.startswith("GENE::") else "KOs_per_activity"


def genus_group(taxon: object) -> str:
    first = str(taxon or "").strip().split()
    if not first:
        return "Unknown"
    genus = first[0]
    return genus if genus in {"Bacillus", "Stutzerimonas"} else "Other"


def integrate_sources(sources: dict[str, pd.DataFrame], features: pd.DataFrame) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    integrated: dict[str, pd.DataFrame] = {}
    coverage = []
    annotated = set(features["sample"])
    feature_by_sample = features.set_index("sample")
    for name, source in sources.items():
        part = source[source.isolate.isin(annotated)].copy()
        part = part.rename(columns={"isolate": "sample"})
        part = part.merge(feature_by_sample.reset_index(), on="sample", how="inner", validate="many_to_one")
        part["genus_group"] = part.taxon.map(genus_group)
        means = (part.groupby(["sample", "treatment", "source_block", "genus_group"], as_index=False)
                 .agg(dcpip_pct=("dcpip_pct", "mean"), valid_replicates=("dcpip_pct", "size")))
        means = means.merge(feature_by_sample.reset_index(), on="sample", how="left", validate="many_to_one")
        means["source"] = name
        integrated[name] = means
        coverage.append({"source": name, "label": SOURCE_LABELS[name],
                         "n_isolates_annotated": means["sample"].nunique(),
                         "n_isolate_treatment_block_points": len(means),
                         "n_positive_dcpip_replicates": len(part),
                         "treatments_observed": ";".join(sorted(means.treatment.unique()))})
    return integrated, pd.DataFrame(coverage)


def isolate_treatment_means(frame: pd.DataFrame) -> pd.DataFrame:
    keys = ["sample", "treatment", "genus_group"]
    basic = frame.groupby(keys, as_index=False).agg(
        dcpip_pct=("dcpip_pct", "mean"), source_blocks=("source_block", "nunique"))
    feature_cols = [c for c in frame.columns if c.startswith(("total_ko_count", "Aliphatic_ko_count",
                                                               "Aromatic_ko_count", "Polyaromatic_ko_count",
                                                               "GENE::", "KO::"))]
    features = frame.groupby(keys, as_index=False)[feature_cols].first()
    return basic.merge(features, on=keys, validate="one_to_one")


def eligible_features(frame: pd.DataFrame, prefix: str = "GENE::") -> list[str]:
    n = frame["sample"].nunique()
    output = []
    for feature in [c for c in frame.columns if c.startswith(prefix)]:
        values = frame[["sample", feature]].drop_duplicates("sample")[feature]
        prevalence = int(values.gt(0).sum())
        if prevalence >= MIN_PREVALENCE and prevalence <= n - MIN_PREVALENCE and values.nunique() >= 2:
            output.append(feature)
    return output


def spearman_table(data: dict[str, pd.DataFrame], features: list[str],
                   metric_name: str) -> pd.DataFrame:
    rows = []
    for source, raw in data.items():
        frame = isolate_treatment_means(raw)
        for treatment in TREATMENTS:
            subset = frame[frame.treatment.eq(treatment)]
            for feature in features:
                values = subset[["sample", feature, "dcpip_pct"]].dropna()
                unique = values.drop_duplicates("sample")
                prevalence = int(unique[feature].gt(0).sum())
                testable = (len(unique) >= 10 and prevalence >= MIN_PREVALENCE and
                            prevalence <= len(unique) - MIN_PREVALENCE and unique[feature].nunique() > 1)
                rho, p = stats.spearmanr(unique[feature], unique.dcpip_pct) if testable else (np.nan, np.nan)
                rows.append({"source": source, "treatment": treatment, "feature": feature,
                             "activity": feature.split("::", 1)[-1], "metric": metric_name,
                             "n_isolates": len(unique), "prevalence": prevalence,
                             "rho": float(rho), "p_value": float(p), "testable": testable})
    result = pd.DataFrame(rows)
    if not result.empty:
        result["q_bh_family"] = bh(result.p_value)
    return result


def partial_spearman_table(data: dict[str, pd.DataFrame], features: list[str]) -> pd.DataFrame:
    rows = []
    for source, raw in data.items():
        frame = isolate_treatment_means(raw)
        for treatment in TREATMENTS:
            subset = frame[frame.treatment.eq(treatment)]
            for feature in features:
                part = subset[["sample", feature, "total_ko_count", "genus_group", "dcpip_pct"]].dropna().drop_duplicates("sample")
                n = len(part)
                prevalence = int(part[feature].gt(0).sum())
                if n < 12 or prevalence < MIN_PREVALENCE or prevalence > n - MIN_PREVALENCE or part[feature].nunique() < 2:
                    rows.append({"source": source, "treatment": treatment, "feature": feature,
                                 "activity": feature.split("::", 1)[-1], "metric": feature_kind(feature), "n_isolates": n,
                                 "prevalence": prevalence, "rho_partial": np.nan, "p_value": np.nan,
                                 "testable": False})
                    continue
                nuisance = pd.DataFrame({"total_ko_rank": stats.rankdata(part.total_ko_count)}, index=part.index)
                genus = pd.get_dummies(part.genus_group, drop_first=True, dtype=float)
                nuisance = pd.concat([nuisance, genus.set_index(part.index)], axis=1)
                design = sm.add_constant(nuisance.astype(float), has_constant="add")
                xr = sm.OLS(stats.rankdata(part[feature]), design).fit().resid
                yr = sm.OLS(stats.rankdata(part.dcpip_pct), design).fit().resid
                rho = float(np.corrcoef(xr, yr)[0, 1])
                df = n - int(np.linalg.matrix_rank(design.to_numpy())) - 1
                t = rho * np.sqrt(df / max(1 - rho * rho, np.finfo(float).eps)) if df > 0 else np.nan
                p = float(2 * stats.t.sf(abs(t), df)) if df > 0 else np.nan
                rows.append({"source": source, "treatment": treatment, "feature": feature,
                             "activity": feature.split("::", 1)[-1], "metric": feature_kind(feature), "n_isolates": n,
                             "prevalence": prevalence, "rho_partial": rho, "p_value": p,
                             "testable": bool(np.isfinite(p))})
    result = pd.DataFrame(rows)
    if not result.empty:
        result["q_bh_family"] = bh(result.p_value)
    return result


def presence_absence_table(data: dict[str, pd.DataFrame], features: list[str]) -> pd.DataFrame:
    rows = []
    for source, raw in data.items():
        frame = isolate_treatment_means(raw)
        for treatment in TREATMENTS:
            subset = frame[frame.treatment.eq(treatment)].drop_duplicates("sample")
            for feature in features:
                values = subset[["sample", feature, "dcpip_pct"]].dropna()
                yes = values.loc[values[feature].gt(0), "dcpip_pct"]
                no = values.loc[values[feature].eq(0), "dcpip_pct"]
                testable = len(yes) >= MIN_PREVALENCE and len(no) >= MIN_PREVALENCE
                if testable:
                    p = float(stats.mannwhitneyu(yes, no, alternative="two-sided").pvalue)
                    diff = float(yes.median() - no.median())
                else:
                    p, diff = np.nan, np.nan
                rows.append({"source": source, "treatment": treatment, "activity": feature.split("::", 1)[-1],
                             "metric": feature_kind(feature),
                             "feature": feature, "n_present": len(yes), "n_absent": len(no),
                             "median_dcpip_difference_present_minus_absent": diff,
                             "p_value": p, "testable": testable})
    result = pd.DataFrame(rows)
    if not result.empty:
        result["q_bh_family"] = bh(result.p_value)
    return result


def adjusted_gee(data: dict[str, pd.DataFrame], features: list[str]) -> pd.DataFrame:
    rows = []
    for source, raw in data.items():
        work = raw.copy()
        if work.source_block.nunique() < 2:
            work["source_block"] = "single_block"
        for feature in features:
            n = work["sample"].nunique()
            prevalence = int(work[["sample", feature]].drop_duplicates("sample")[feature].gt(0).sum())
            if prevalence < MIN_PREVALENCE or prevalence > n - MIN_PREVALENCE or work[feature].nunique() < 2:
                continue
            work["z_activity"] = (work[feature] - work[feature].mean()) / (work[feature].std(ddof=0) or 1)
            work["z_total"] = (work.total_ko_count - work.total_ko_count.mean()) / (work.total_ko_count.std(ddof=0) or 1)
            formula = "dcpip_pct ~ z_activity + z_total + C(treatment) + C(source_block) + C(genus_group)"
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    fit = smf.gee(formula, groups="sample", data=work, family=Gaussian(),
                                  cov_struct=Independence()).fit(maxiter=100, cov_type="robust")
                ci = fit.conf_int().loc["z_activity"]
                p_value = float(fit.pvalues["z_activity"])
                if not np.all(np.isfinite(ci.to_numpy())) or not np.isfinite(p_value):
                    rows.append({"source": source, "activity": feature.split("::", 1)[-1], "metric": feature_kind(feature), "feature": feature,
                                 "n_isolates": n, "n_points": len(work), "prevalence": prevalence,
                                 "p_value": np.nan, "converged": bool(fit.converged),
                                 "fit_error": "non-finite robust covariance"})
                    continue
                rows.append({"source": source, "activity": feature.split("::", 1)[-1], "metric": feature_kind(feature), "feature": feature,
                             "n_isolates": n, "n_points": len(work), "prevalence": prevalence,
                             "effect_dcpip_per_sd": fit.params["z_activity"], "ci95_low": ci.iloc[0],
                             "ci95_high": ci.iloc[1], "p_value": p_value,
                             "q_bh_family": np.nan, "converged": bool(fit.converged),
                             "controls": "total KO, treatment, available independent block, genus group"})
            except Exception as exc:
                rows.append({"source": source, "activity": feature.split("::", 1)[-1], "metric": feature_kind(feature), "feature": feature,
                             "n_isolates": n, "n_points": len(work), "prevalence": prevalence,
                             "p_value": np.nan, "converged": False, "fit_error": str(exc)[:250]})
    result = pd.DataFrame(rows)
    if not result.empty:
        result["q_bh_family"] = bh(result.p_value)
    return result


def class_activity_counts(bio: pd.DataFrame, classes: pd.DataFrame) -> pd.DataFrame:
    frame = bio[bio.activity_valid & bio.class_valid].copy()
    gene = (frame[frame.gene_valid][["sample", "enzyme_activity", "compoundclass", "genesymbol"]].drop_duplicates()
            .groupby(["sample", "enzyme_activity", "compoundclass"]).genesymbol.nunique()
            .rename("gene_count").reset_index())
    ko = (frame[["sample", "enzyme_activity", "compoundclass", "ko"]].drop_duplicates()
          .groupby(["sample", "enzyme_activity", "compoundclass"]).ko.nunique()
          .rename("ko_count").reset_index())
    return gene.merge(ko, on=["sample", "enzyme_activity", "compoundclass"], how="outer",
                      validate="one_to_one").fillna({"gene_count": 0, "ko_count": 0})


def class_activity_associations(data: dict[str, pd.DataFrame], bio: pd.DataFrame) -> pd.DataFrame:
    counts = class_activity_counts(bio, pd.DataFrame())
    rows = []
    for source, raw in data.items():
        base = isolate_treatment_means(raw)
        for cls in CLASS_LABELS:
            by_class = counts[counts.compoundclass.str.casefold().eq(cls.casefold())]
            for activity, block in by_class.groupby("enzyme_activity"):
                mat = block.groupby("sample", as_index=False).agg(gene_count=("gene_count", "sum"), ko_count=("ko_count", "sum"))
                for treatment in TREATMENTS:
                    part = base[base.treatment.eq(treatment)][["sample", "dcpip_pct"]].merge(mat, on="sample", how="left")
                    part[["gene_count", "ko_count"]] = part[["gene_count", "ko_count"]].fillna(0)
                    n = part["sample"].nunique()
                    for metric, column in (("gene_symbols", "gene_count"), ("KOs", "ko_count")):
                        prev = int(part[column].gt(0).sum())
                        testable = n >= 10 and prev >= MIN_PREVALENCE and prev <= n - MIN_PREVALENCE and part[column].nunique() > 1
                        rho, p = stats.spearmanr(part[column], part.dcpip_pct) if testable else (np.nan, np.nan)
                        rows.append({"source": source, "compoundclass": cls, "activity": activity,
                                     "metric": metric, "treatment": treatment, "n_isolates": n,
                                     "prevalence": prev, "rho": rho, "p_value": p, "testable": testable})
    result = pd.DataFrame(rows)
    if not result.empty:
        result["q_bh_family"] = bh(result.p_value)
    return result


def ko_associations(data: dict[str, pd.DataFrame], ko_enzyme: pd.DataFrame) -> pd.DataFrame:
    mapping = ko_enzyme[["ko", "enzyme_activity"]].drop_duplicates()
    rows = []
    for source, raw in data.items():
        frame = isolate_treatment_means(raw)
        cohort = sorted(frame["sample"].unique())
        pres = (ko_enzyme[ko_enzyme["sample"].isin(cohort)][["sample", "ko"]].drop_duplicates()
                .assign(present=1).pivot(index="sample", columns="ko", values="present").fillna(0))
        for treatment in TREATMENTS:
            dcpip = frame[frame.treatment.eq(treatment)].drop_duplicates("sample").set_index("sample").dcpip_pct
            common = dcpip.index.intersection(pres.index)
            for ko in pres.columns:
                subset = pd.DataFrame({"dcpip": dcpip.reindex(common), "present": pres.loc[common, ko]})
                n_pos = int(subset.present.sum())
                n_neg = len(subset) - n_pos
                if n_pos < MIN_PREVALENCE or n_neg < MIN_PREVALENCE:
                    continue
                yes, no = subset.loc[subset.present.eq(1), "dcpip"], subset.loc[subset.present.eq(0), "dcpip"]
                p = float(stats.mannwhitneyu(yes, no, alternative="two-sided").pvalue)
                acts = ";".join(sorted(mapping.loc[mapping.ko.eq(ko), "enzyme_activity"].unique()))
                rows.append({"source": source, "treatment": treatment, "ko": ko, "enzyme_activities": acts,
                             "prevalence": n_pos, "n_isolates": len(subset),
                             "median_dcpip_difference_present_minus_absent": float(yes.median() - no.median()),
                             "p_value": p})
    result = pd.DataFrame(rows)
    if not result.empty:
        result["q_bh_family"] = bh(result.p_value)
    return result


def pathway_associations(data: dict[str, pd.DataFrame], bio: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    sources = []
    for db, path, label_col in (("KEGG", KEGG, "pathname"), ("HADEG", HADEG, "compound_pathway")):
        df = read_csv(path)
        df.columns = [str(c).strip().lower() for c in df.columns]
        if not {"sample", "ko", label_col}.issubset(df.columns):
            continue
        df["sample"] = df["sample"].astype(str).str.strip().str.upper()
        df["ko"] = df.ko.astype(str).str.strip().str.upper()
        df["pathway"] = df[label_col].fillna("").astype(str).str.strip()
        df = df[df.pathway.ne("") & df.ko.str.fullmatch(r"K\d{5}", na=False)]
        sources.append((db, df[["sample", "ko", "pathway"]].drop_duplicates()))
    rows, links = [], []
    for source, dcpip in data.items():
        points = isolate_treatment_means(dcpip)
        cohort = set(points["sample"])
        for db, pathways in sources:
            activity_ko = bio[bio.activity_valid & bio["sample"].isin(cohort)][["sample", "ko", "enzyme_activity"]].drop_duplicates()
            linked = activity_ko.merge(pathways[pathways["sample"].isin(cohort)], on=["sample", "ko"], how="inner")
            if not linked.empty:
                linked.insert(0, "source", source)
                linked.insert(1, "database", db)
                links.extend(linked.to_dict("records"))
            counts = linked.groupby(["sample", "pathway"], as_index=False).ko.nunique().rename(columns={"ko": "enzyme_pathway_ko_count"})
            for pathway in pathways.pathway.unique():
                mat = pd.DataFrame({"sample": sorted(cohort)}).merge(counts[counts.pathway.eq(pathway)], on="sample", how="left")
                mat["enzyme_pathway_ko_count"] = mat.enzyme_pathway_ko_count.fillna(0)
                for treatment in TREATMENTS:
                    response = points[points.treatment.eq(treatment)][["sample", "dcpip_pct"]].drop_duplicates("sample")
                    part = mat.merge(response, on="sample", how="inner")
                    n, prev = part["sample"].nunique(), int(part.enzyme_pathway_ko_count.gt(0).sum())
                    testable = n >= 10 and prev >= MIN_PREVALENCE and prev <= n-MIN_PREVALENCE and part.enzyme_pathway_ko_count.nunique() > 1
                    rho, p = stats.spearmanr(part.enzyme_pathway_ko_count, part.dcpip_pct) if testable else (np.nan, np.nan)
                    rows.append({"source": source, "database": db, "pathway": pathway,
                                 "treatment": treatment, "n_isolates": n, "prevalence": prev,
                                 "rho": rho, "p_value": p, "testable": testable})
    result = pd.DataFrame(rows)
    if not result.empty:
        result["q_bh_family"] = bh(result.p_value)
    return result, pd.DataFrame(links)


def grouped_cv(data: dict[str, pd.DataFrame], features_by_source: dict[str, list[str]]) -> tuple[pd.DataFrame, pd.DataFrame]:
    metrics, preds = [], []
    for source, raw in data.items():
        frame = isolate_treatment_means(raw)
        enzyme_features = features_by_source[source]
        gene_features = [c for c in enzyme_features if c.startswith("GENE::")]
        activity_ko_features = [c for c in enzyme_features if c.startswith("KO::")]
        base_features = ["total_ko_count", "Aliphatic_ko_count", "Aromatic_ko_count", "Polyaromatic_ko_count"]
        sets = {"KO_baseline": base_features,
                "Gene_symbol_only": gene_features,
                "Activity_KO_only": activity_ko_features,
                "KO_baseline_plus_genes": base_features + gene_features,
                "KO_baseline_plus_activity_KOs": base_features + activity_ko_features,
                "KO_baseline_plus_both": base_features + gene_features + activity_ko_features}
        for treatment in TREATMENTS:
            subset = frame[frame.treatment.eq(treatment)].dropna(subset=["dcpip_pct"]).drop_duplicates("sample").copy()
            if len(subset) < 15:
                continue
            groups = subset["sample"].to_numpy()
            splitter = GroupKFold(n_splits=min(5, len(np.unique(groups))))
            y = subset.dcpip_pct.to_numpy(float)
            for set_name, cols in sets.items():
                cols = [c for c in cols if c in subset and subset[c].nunique() > 1]
                if not cols:
                    continue
                prediction = np.full(len(subset), np.nan)
                for train, test in splitter.split(subset[cols], y, groups):
                    model = make_pipeline(StandardScaler(), Ridge(alpha=10.0))
                    model.fit(subset.iloc[train][cols], y[train])
                    prediction[test] = model.predict(subset.iloc[test][cols])
                metrics.append({"source": source, "treatment": treatment, "feature_set": set_name,
                                "n_isolates": len(subset), "r2_oof": r2_score(y, prediction),
                                "mae_oof": mean_absolute_error(y, prediction),
                                "rmse_oof": float(np.sqrt(np.mean((y-prediction)**2)))})
                for idx, predicted in enumerate(prediction):
                    preds.append({"source": source, "treatment": treatment, "feature_set": set_name,
                                  "sample": subset.iloc[idx]["sample"], "observed": y[idx], "predicted": predicted})
    return pd.DataFrame(metrics), pd.DataFrame(preds)


def treatment_interactions(data: dict[str, pd.DataFrame], features: list[str]) -> pd.DataFrame:
    rows = []
    for source, raw in data.items():
        for feature in features:
            n = raw["sample"].nunique()
            if raw[["sample", feature]].drop_duplicates("sample")[feature].nunique() < 2:
                continue
            work = raw.copy()
            work["z_activity"] = (work[feature] - work[feature].mean()) / (work[feature].std(ddof=0) or 1)
            work["z_total"] = (work.total_ko_count - work.total_ko_count.mean()) / (work.total_ko_count.std(ddof=0) or 1)
            formula = "dcpip_pct ~ z_activity * C(treatment) + z_total + C(source_block) + C(genus_group)"
            try:
                fit = smf.ols(formula, data=work).fit(cov_type="cluster", cov_kwds={"groups": work["sample"], "use_correction": True})
                if np.linalg.matrix_rank(fit.model.exog) < fit.model.exog.shape[1]:
                    rows.append({"source": source, "activity": feature.split("::", 1)[-1], "metric": feature_kind(feature), "feature": feature,
                                 "n_isolates": n, "p_interaction": np.nan,
                                 "fit_error": "rank-deficient design"})
                    continue
                interaction_names = [name for name in fit.params.index if name.startswith("z_activity:C(treatment)")]
                if interaction_names:
                    b = fit.params[interaction_names].to_numpy()
                    cov = fit.cov_params().loc[interaction_names, interaction_names].to_numpy()
                    w = float(b @ np.linalg.pinv(cov) @ b)
                    p = float(stats.chi2.sf(w, len(interaction_names)))
                    rows.append({"source": source, "activity": feature.split("::", 1)[-1], "metric": feature_kind(feature), "feature": feature,
                                 "n_isolates": n, "interaction_wald_chi2": w,
                                 "interaction_df": len(interaction_names), "p_interaction": p,
                                 "slope_PL1_per_sd": fit.params.get("z_activity", np.nan),
                                 "treatment_slopes_terms": ";".join(interaction_names)})
            except Exception as exc:
                rows.append({"source": source, "activity": feature.split("::", 1)[-1], "metric": feature_kind(feature), "feature": feature,
                             "n_isolates": n, "p_interaction": np.nan, "error": str(exc)[:200]})
    out = pd.DataFrame(rows)
    if not out.empty:
        out["q_bh_family"] = bh(out.p_interaction)
    return out


def cross_source_concordance(data: dict[str, pd.DataFrame], features: list[str]) -> pd.DataFrame:
    isolate_means = {s: isolate_treatment_means(x) for s, x in data.items()}
    rows = []
    for a, b in combinations(SOURCES, 2):
        for treatment in TREATMENTS:
            left = isolate_means[a][isolate_means[a].treatment.eq(treatment)]
            right = isolate_means[b][isolate_means[b].treatment.eq(treatment)]
            for feature in ["dcpip_pct"] + features:
                pair = left[["sample", feature]].merge(right[["sample", feature]], on="sample", suffixes=("_a", "_b"))
                pair = pair.dropna()
                rho, p = stats.spearmanr(pair[f"{feature}_a"], pair[f"{feature}_b"]) if len(pair) >= 5 and pair[f"{feature}_a"].nunique() > 1 and pair[f"{feature}_b"].nunique() > 1 else (np.nan, np.nan)
                rows.append({"source_a": a, "source_b": b, "treatment": treatment,
                             "feature": feature, "n_shared_isolates": len(pair), "spearman_rho": rho,
                             "p_unadjusted": p})
    out = pd.DataFrame(rows)
    if not out.empty:
        out["q_bh_by_feature"] = out.groupby("feature").p_unadjusted.transform(bh)
    return out


def robustness(data: dict[str, pd.DataFrame], candidates: pd.DataFrame) -> pd.DataFrame:
    rows = []
    chosen = candidates[candidates.p_value.notna()].sort_values("p_value").drop_duplicates(
        ["source", "treatment", "feature"]
    ).head(30)
    means = {s: isolate_treatment_means(x) for s, x in data.items()}
    for row in chosen.itertuples(index=False):
        part = means[row.source]
        part = part[part.treatment.eq(row.treatment)][["sample", "genus_group", row.feature, "dcpip_pct"]].dropna().drop_duplicates("sample")
        if len(part) < 10 or part[row.feature].nunique() < 2:
            continue
        full = stats.spearmanr(part[row.feature], part.dcpip_pct).statistic
        loio = []
        for isolate in part["sample"]:
            rest = part[part["sample"].ne(isolate)]
            if len(rest) >= 8 and rest[row.feature].nunique() > 1:
                loio.append(float(stats.spearmanr(rest[row.feature], rest.dcpip_pct).statistic))
        genus_values = []
        for genus in part.genus_group.unique():
            rest = part[part.genus_group.ne(genus)]
            if len(rest) >= 8 and rest[row.feature].nunique() > 1:
                genus_values.append(float(stats.spearmanr(rest[row.feature], rest.dcpip_pct).statistic))
        rows.append({"source": row.source, "treatment": row.treatment, "feature": row.feature,
                     "activity": row.feature.split("::", 1)[-1], "metric": feature_kind(row.feature), "n_isolates": len(part),
                     "rho_full": float(full), "rho_loio_min": min(loio) if loio else np.nan,
                     "rho_loio_max": max(loio) if loio else np.nan,
                     "rho_leave_group_min": min(genus_values) if genus_values else np.nan,
                     "rho_leave_group_max": max(genus_values) if genus_values else np.nan,
                     "loio_sign_stable": bool(loio and all(np.sign(x) == np.sign(full) for x in loio)),
                     "genus_sign_stable": bool(genus_values and all(np.sign(x) == np.sign(full) for x in genus_values))})
    return pd.DataFrame(rows)


def save_tables(tables: dict[str, pd.DataFrame]) -> None:
    for name, frame in tables.items():
        frame.to_csv(TABLES / f"{name}.csv", index=False)


def plot_coverage(coverage: pd.DataFrame, bio: pd.DataFrame, features: dict[str, pd.DataFrame]) -> None:
    q = bio[bio.activity_valid & bio.gene_valid].drop_duplicates(["sample", "enzyme_activity", "genesymbol"])
    activity_counts = q.groupby("enzyme_activity")["sample"].nunique().sort_values(ascending=False)
    top = activity_counts.head(30).index
    vals = []
    for source, frame in features.items():
        n = frame["sample"].nunique()
        for act in top:
            col = activity_feature(act)
            positive = int(frame[["sample", col]].drop_duplicates("sample")[col].gt(0).sum()) if col in frame else 0
            vals.append({"source": SOURCE_LABELS[source], "activity": act, "prevalence_pct": positive/n*100 if n else 0})
    plot = pd.DataFrame(vals).pivot(index="activity", columns="source", values="prevalence_pct")
    fig, ax = plt.subplots(figsize=(10, 9), constrained_layout=True)
    sns.heatmap(plot, cmap="YlGnBu", vmin=0, vmax=100, annot=True, fmt=".0f", ax=ax,
                cbar_kws={"label": "Isolados com atividade anotada (%)"})
    ax.set(title="Extended V9 | Cobertura das atividades enzimáticas", xlabel="Fonte DCPIP", ylabel="enzyme_activity")
    fig.savefig(FIGURES / "01_enzyme_annotation_coverage.png", dpi=170)
    plt.close(fig)


def plot_isolate_profiles(features_by_source: dict[str, pd.DataFrame]) -> None:
    rows = []
    for source, frame in features_by_source.items():
        gene_cols = [c for c in frame if c.startswith("GENE::")]
        ko_cols = [c for c in frame if c.startswith("KO::")]
        for _, row in frame.iterrows():
            rows.append({"source": SOURCE_LABELS[source], "sample": row["sample"],
                         "annotated_gene_activity_pairs": int(row[gene_cols].gt(0).sum()),
                         "annotated_ko_activity_pairs": int(row[ko_cols].gt(0).sum())})
    data = pd.DataFrame(rows)
    fig, axes = plt.subplots(2, 2, figsize=(12, 9), constrained_layout=True)
    for ax, source in zip(axes.flat, SOURCES):
        part = data[data.source.eq(SOURCE_LABELS[source])]
        ax.scatter(part.annotated_gene_activity_pairs, part.annotated_ko_activity_pairs,
                   s=30, alpha=.7, color="#16816e")
        ax.set(title=f"{SOURCE_LABELS[source]} (n={part['sample'].nunique()})",
               xlabel="Atividades com gene symbol anotado", ylabel="Atividades com KO anotado")
    fig.suptitle("Extended V9 | Perfil funcional enzimático por isolado")
    fig.savefig(FIGURES / "02_isolate_enzyme_profiles.png", dpi=170)
    plt.close(fig)


def plot_uc410_bubbles(features_by_source: dict[str, pd.DataFrame], bio: pd.DataFrame) -> None:
    q = bio[bio.activity_valid & bio.gene_valid].drop_duplicates(["sample", "enzyme_activity", "genesymbol"])
    top = q.groupby("enzyme_activity")["sample"].nunique().nlargest(24).index
    fig, axes = plt.subplots(2, 2, figsize=(20, 13), constrained_layout=True)
    for ax, source in zip(axes.flat, SOURCES):
        frame = features_by_source[source]
        long = frame.melt(id_vars="sample", value_vars=[activity_feature(x) for x in top],
                          var_name="activity", value_name="gene_diversity")
        long["activity"] = long.activity.str.replace("GENE::", "", regex=False)
        long = long[long.gene_diversity.gt(0)]
        acts = list(top)
        sns.scatterplot(data=long, x="activity", y="sample", size="gene_diversity", hue="gene_diversity",
                        sizes=(16, 180), palette="viridis", ax=ax, legend=False, alpha=.8)
        ax.set_xticks(range(len(acts)), acts, rotation=65, ha="right", fontsize=7)
        ax.set(title=SOURCE_LABELS[source], xlabel="Atividade enzimática", ylabel="Isolado")
    fig.suptitle("Extended V9 | UC-4.10 — diversidade de genes por atividade e isolado (top 24 atividades)")
    fig.savefig(FIGURES / "03_uc410_enzyme_diversity_bubbles.png", dpi=170)
    plt.close(fig)


def plot_association_forest(result: pd.DataFrame, filename: str, title: str,
                            effect: str = "rho", q_column: str = "q_bh_family", top_n: int = 6) -> None:
    pooled = "treatment" not in result.columns
    fig, axes = plt.subplots(2, 2, figsize=(15, 11), constrained_layout=True) if pooled else plt.subplots(
        4, 4, figsize=(22, 19), constrained_layout=True)
    for i, source in enumerate(SOURCES):
        treatment_iter = [None] if pooled else TREATMENTS
        for j, treatment in enumerate(treatment_iter):
            ax = axes.flat[i] if pooled else axes[i, j]
            mask = result.source.eq(source)
            if treatment is not None:
                mask &= result.treatment.eq(treatment)
            part = result[mask].copy()
            if effect == "rho":
                value_col = "rho"
            elif effect == "rho_partial":
                value_col = "rho_partial"
            elif effect == "effect_dcpip_per_sd":
                value_col = effect
            else:
                value_col = effect
            part = part[part[value_col].notna()].sort_values("p_value").head(top_n).sort_values(value_col)
            if not part.empty:
                colors = ["#c6533b" if q_column in part and pd.notna(q) and q < .05 else "#3973ac"
                          for q in part.get(q_column, pd.Series(np.nan, index=part.index))]
                ax.scatter(part[value_col], np.arange(len(part)), c=colors, s=34)
                labels = part.activity.astype(str) + " | " + part.metric.astype(str)
                ax.set_yticks(np.arange(len(part)), labels, fontsize=6)
            ax.axvline(0, color="#555", lw=.8)
            ax.set_title(f"{SOURCE_LABELS[source]} | efeito global" if pooled else
                         f"{SOURCE_LABELS[source]} | {treatment}", fontsize=9)
            ax.set_xlabel("Spearman ρ" if value_col.startswith("rho") else "Efeito DCPIP por DP")
            if j == 0:
                ax.set_ylabel("Atividade")
    fig.suptitle(title, fontsize=15)
    fig.savefig(FIGURES / filename, dpi=170)
    plt.close(fig)


def plot_presence_absence(result: pd.DataFrame) -> None:
    fig, axes = plt.subplots(4, 4, figsize=(22, 19), constrained_layout=True)
    for i, source in enumerate(SOURCES):
        for j, treatment in enumerate(TREATMENTS):
            ax = axes[i, j]
            part = result[(result.source == source) & (result.treatment == treatment)]
            part = part[part.p_value.notna()].sort_values("p_value").head(8).sort_values(
                "median_dcpip_difference_present_minus_absent")
            if not part.empty:
                ax.scatter(part.median_dcpip_difference_present_minus_absent, np.arange(len(part)),
                           c=np.where(part.q_bh_family.lt(.05), "#c6533b", "#3973ac"), s=34)
                labels = part.activity.astype(str) + " | " + part.metric.astype(str)
                ax.set_yticks(np.arange(len(part)), labels, fontsize=6)
            ax.axvline(0, color="#555", lw=.8)
            ax.set(title=f"{SOURCE_LABELS[source]} | {treatment}", xlabel="Δ mediana DCPIP (presente − ausente)")
            if j == 0:
                ax.set_ylabel("Atividade")
    fig.suptitle("Extended V9 | DCPIP por atividade anotada/não anotada no BioRemPP")
    fig.savefig(FIGURES / "06_activity_presence_absence.png", dpi=170)
    plt.close(fig)


def plot_class_heatmap(result: pd.DataFrame) -> None:
    if result.empty:
        return
    result = result.copy()
    result["label"] = result.compoundclass + " | " + result.activity + " | " + result.metric
    result["abs_rho"] = result.rho.abs()
    selected = result[result.testable].sort_values("p_value").head(45)
    if selected.empty:
        selected = result.sort_values("prevalence", ascending=False).head(45)
    fig, axes = plt.subplots(2, 2, figsize=(20, 15), constrained_layout=True)
    for ax, source in zip(axes.flat, SOURCES):
        part = selected[selected.source.eq(source)]
        if part.empty:
            ax.axis("off"); continue
        matrix = part.pivot_table(index="label", columns="treatment", values="rho", aggfunc="first")
        sns.heatmap(matrix, center=0, cmap="vlag", vmin=-1, vmax=1, annot=True, fmt=".2f", ax=ax,
                    cbar=ax is axes.flat[-1], annot_kws={"fontsize": 6})
        ax.set(title=SOURCE_LABELS[source], xlabel="Tratamento", ylabel="Classe BioRemPP | atividade")
    fig.suptitle("Extended V9 | Atividades por classe BioRemPP vs DCPIP")
    fig.savefig(FIGURES / "07_class_conditioned_enzyme_associations.png", dpi=170)
    plt.close(fig)


def plot_activity_ko_concordance(genes: pd.DataFrame, kos: pd.DataFrame) -> None:
    m = genes.merge(kos, on=["sample", "enzyme_activity"], how="outer").fillna({"gene_symbol_count": 0, "activity_ko_count": 0})
    fig, axes = plt.subplots(2, 2, figsize=(12, 9), constrained_layout=True)
    for ax, source in zip(axes.flat, SOURCES):
        counts = m[m["sample"].isin(features_samples[source])]
        ax.scatter(counts.gene_symbol_count, counts.activity_ko_count, s=18, alpha=.4, color="#16816e")
        ax.set(title=SOURCE_LABELS[source], xlabel="Distinct gene symbols/activity/isolate", ylabel="Distinct KOs/activity/isolate")
    fig.suptitle("Extended V9 | Concordância das métricas de diversidade enzimática")
    fig.savefig(FIGURES / "09_gene_symbol_ko_concordance.png", dpi=170)
    plt.close(fig)


def plot_cv(metrics: pd.DataFrame) -> None:
    if metrics.empty:
        return
    fig, axes = plt.subplots(2, 2, figsize=(15, 10), constrained_layout=True)
    for ax, source in zip(axes.flat, SOURCES):
        part = metrics[metrics.source.eq(source)]
        if part.empty:
            ax.axis("off"); continue
        sns.barplot(data=part, x="treatment", y="r2_oof", hue="feature_set", ax=ax)
        ax.axhline(0, color="#555", lw=.8)
        ax.set(title=SOURCE_LABELS[source], xlabel="Tratamento", ylabel="R² out-of-fold")
    fig.suptitle("Extended V9 | Ganho preditivo das atividades enzimáticas além dos KOs")
    fig.savefig(FIGURES / "12_grouped_cv_incremental_prediction.png", dpi=170)
    plt.close(fig)


def plot_interactions(result: pd.DataFrame) -> None:
    if result.empty:
        return
    fig, axes = plt.subplots(2, 2, figsize=(15, 10), constrained_layout=True)
    for ax, source in zip(axes.flat, SOURCES):
        part = result[result.source.eq(source)].sort_values("p_interaction").head(12).sort_values("slope_PL1_per_sd")
        if not part.empty:
            ax.scatter(part.slope_PL1_per_sd, np.arange(len(part)),
                       c=np.where(part.q_bh_family.lt(.05), "#c6533b", "#3973ac"), s=35)
            labels = part.activity.astype(str) + " | " + part.metric.astype(str)
            ax.set_yticks(np.arange(len(part)), labels, fontsize=7)
        ax.axvline(0, color="#555", lw=.8)
        ax.set(title=SOURCE_LABELS[source], xlabel="Inclinação de referência PL1 por DP")
    fig.suptitle("Extended V9 | Evidência de heterogeneidade da associação entre tratamentos")
    fig.savefig(FIGURES / "13_treatment_interaction_tests.png", dpi=170)
    plt.close(fig)


def plot_source_concordance(result: pd.DataFrame) -> None:
    subset = result[result.feature.eq("dcpip_pct")]
    fig, axes = plt.subplots(2, 2, figsize=(12, 9), constrained_layout=True)
    pairs = list(combinations(SOURCES, 2))
    for ax, treatment in zip(axes.flat, TREATMENTS):
        part = subset[subset.treatment.eq(treatment)].copy()
        part["pair"] = part.source_a.map(SOURCE_LABELS) + " ↔ " + part.source_b.map(SOURCE_LABELS)
        vals = part.pivot(index="pair", columns="treatment", values="spearman_rho")
        if treatment in vals:
            sns.barplot(x=vals[treatment], y=vals.index, ax=ax, color="#16816e")
        ax.axvline(0, color="#555", lw=.8)
        ax.set(title=treatment, xlabel="Spearman ρ entre fontes", ylabel="")
    fig.suptitle("Extended V9 | Concordância de DCPIP entre fontes nos isolados compartilhados")
    fig.savefig(FIGURES / "14_cross_source_concordance.png", dpi=170)
    plt.close(fig)


def plot_robustness(result: pd.DataFrame) -> None:
    if result.empty:
        return
    plot = result.copy()
    plot["label"] = plot.source.map(SOURCE_LABELS) + " " + plot.treatment + " | " + plot.activity + " | " + plot.metric
    plot = plot.sort_values("rho_full")
    y = np.arange(len(plot))
    fig, ax = plt.subplots(figsize=(12, max(6, len(plot) * .25)), constrained_layout=True)
    for i, row in enumerate(plot.itertuples(index=False)):
        ax.plot([row.rho_loio_min, row.rho_loio_max], [i, i], color="#8aa6bd", lw=2)
        ax.plot([row.rho_leave_group_min, row.rho_leave_group_max], [i, i], color="#e6a06e", lw=4, alpha=.7)
        ax.scatter(row.rho_full, i, color="#25364a", s=20, zorder=3)
    ax.axvline(0, color="#555", lw=.8)
    ax.set_yticks(y, plot.label, fontsize=7)
    ax.set(xlabel="Spearman ρ (ponto=original; azul claro=leave-one-isolate; laranja=leave-one-group)",
           title="Extended V9 | Robustez dos sinais de atividade enzimática")
    fig.savefig(FIGURES / "15_activity_signal_robustness.png", dpi=170)
    plt.close(fig)


def main() -> None:
    for folder in (TABLES, FIGURES, REPORTS):
        folder.mkdir(parents=True, exist_ok=True)
    workbook = openpyxl.load_workbook(WORKBOOK, data_only=True, read_only=False)
    bio, enzyme, ko_enzyme, total = clean_annotations()
    features, genes, kos = make_feature_tables(bio, enzyme, ko_enzyme, total)
    global features_samples
    sources, source_audit = load_dcpip_sources(workbook)
    integrated, coverage = integrate_sources(sources, features)
    features_by_source = {s: features[features["sample"].isin(d["sample"].unique())].copy() for s, d in integrated.items()}
    eligible_gene_by_source = {s: eligible_features(frame, "GENE::") for s, frame in features_by_source.items()}
    eligible_ko_by_source = {s: eligible_features(frame, "KO::") for s, frame in features_by_source.items()}
    eligible_by_source = {s: sorted(set(eligible_gene_by_source[s] + eligible_ko_by_source[s])) for s in SOURCES}
    all_gene_features = sorted({f for feats in eligible_gene_by_source.values() for f in feats})
    all_ko_features = sorted({f for feats in eligible_ko_by_source.values() for f in feats})
    all_activity_features = all_gene_features + all_ko_features
    features_samples = {s: set(frame["sample"]) for s, frame in features_by_source.items()}

    # 01-03: data audit and use-case descriptive profiles.
    plot_coverage(coverage, bio, features_by_source)
    plot_isolate_profiles(features_by_source)
    plot_uc410_bubbles(features_by_source, bio)

    # 04-05: unadjusted DCPIP associations for both operational definitions.
    gene_assoc = spearman_table(integrated, all_gene_features, "distinct_gene_symbols")
    ko_assoc = spearman_table(integrated, all_ko_features, "distinct_KOs_per_activity")
    plot_association_forest(gene_assoc, "04_gene_symbol_activity_associations.png",
                            "Extended V9 | DCPIP × diversidade de gene symbols por atividade")
    plot_association_forest(ko_assoc, "05_activity_ko_count_associations.png",
                            "Extended V9 | DCPIP × KOs associados a cada atividade", top_n=6)

    # 06-09: activity presence, class-stratified functions, partial and repeated-measures models.
    presence = presence_absence_table(integrated, all_activity_features)
    plot_presence_absence(presence)
    class_assoc = class_activity_associations(integrated, bio)
    plot_class_heatmap(class_assoc)
    partial = partial_spearman_table(integrated, all_activity_features)
    plot_association_forest(partial, "08_partial_activity_associations.png",
                            "Extended V9 | Associação parcial (controle de riqueza KO e gênero)",
                            effect="rho_partial")
    gee = adjusted_gee(integrated, all_activity_features)
    plot_association_forest(gee, "09_activity_effect_adjusted_gee.png",
                            "Extended V9 | Efeito enzimático ajustado em modelo GEE",
                            effect="effect_dcpip_per_sd", q_column="q_bh_family", top_n=6)

    # 10-11: KO-level signals and pathways coannotated with enzyme-associated KOs.
    ko_assoc_specific = ko_associations(integrated, ko_enzyme)
    pathway_assoc, pathway_links = pathway_associations(integrated, bio)
    plot_activity_ko_concordance(genes, kos)
    if not ko_assoc_specific.empty:
        top = ko_assoc_specific.sort_values("p_value").groupby(["source", "treatment"], group_keys=False).head(8)
        fig, axes = plt.subplots(4, 4, figsize=(22, 19), constrained_layout=True)
        for i, source in enumerate(SOURCES):
            for j, treatment in enumerate(TREATMENTS):
                ax = axes[i, j]
                part = top[(top.source == source) & (top.treatment == treatment)].sort_values(
                    "median_dcpip_difference_present_minus_absent")
                ax.scatter(part.median_dcpip_difference_present_minus_absent, np.arange(len(part)),
                           c=np.where(part.q_bh_family.lt(.05), "#c6533b", "#3973ac"), s=27)
                ax.axvline(0, color="#555", lw=.8)
                ax.set_yticks(np.arange(len(part)), part.ko + " | " + part.enzyme_activities.str.slice(0, 22), fontsize=5)
                ax.set(title=f"{SOURCE_LABELS[source]} | {treatment}", xlabel="Δ mediana DCPIP KO+/KO−")
        fig.suptitle("Extended V9 | KOs em atividades enzimáticas associados ao DCPIP")
        fig.savefig(FIGURES / "10_enzyme_linked_ko_associations.png", dpi=170)
        plt.close(fig)
    pathway_view = pathway_assoc[pathway_assoc.testable].sort_values("p_value").groupby(
        ["source", "treatment"], group_keys=False).head(8) if not pathway_assoc.empty else pathway_assoc
    if not pathway_view.empty:
        fig, axes = plt.subplots(4, 4, figsize=(22, 19), constrained_layout=True)
        for i, source in enumerate(SOURCES):
            for j, treatment in enumerate(TREATMENTS):
                ax = axes[i, j]
                part = pathway_view[(pathway_view.source == source) & (pathway_view.treatment == treatment)].sort_values("rho")
                ax.scatter(part.rho, np.arange(len(part)), c=np.where(part.q_bh_family.lt(.05), "#c6533b", "#3973ac"), s=25)
                ax.axvline(0, color="#555", lw=.8)
                ax.set_yticks(np.arange(len(part)), (part.database + ": " + part.pathway).str.slice(0, 34), fontsize=5)
                ax.set(title=f"{SOURCE_LABELS[source]} | {treatment}", xlabel="Spearman ρ")
        fig.suptitle("Extended V9 | KOs ligados a atividades enzimáticas em vias KEGG/HADEG")
        fig.savefig(FIGURES / "11_enzyme_linked_pathway_associations.png", dpi=170)
        plt.close(fig)
    else:
        plt.figure(figsize=(9, 3)); plt.text(.5, .5, "Nenhuma via passou os critérios de prevalência/variação", ha="center", va="center"); plt.axis("off")
        plt.savefig(FIGURES / "11_enzyme_linked_pathway_associations.png", dpi=150); plt.close()

    # 12-15: predictive increment, treatment interaction, source concordance and influence.
    cv_metrics, cv_predictions = grouped_cv(integrated, eligible_by_source)
    plot_cv(cv_metrics)
    interactions = treatment_interactions(integrated, all_activity_features)
    plot_interactions(interactions)
    cross = cross_source_concordance(integrated, all_activity_features[:30])
    plot_source_concordance(cross)
    robustness_candidates = pd.concat([
        gene_assoc[["source", "treatment", "feature", "p_value"]],
        partial[["source", "treatment", "feature", "p_value"]],
    ], ignore_index=True).groupby(["source", "treatment", "feature"], as_index=False).p_value.min()
    robust = robustness(integrated, robustness_candidates)
    plot_robustness(robust)

    tables = {
        "source_coverage": coverage,
        "annotation_qc_by_activity": enzyme.groupby("enzyme_activity", as_index=False).agg(
            n_gene_symbol_rows=("genesymbol", "size"), n_isolates=("sample", "nunique"),
            n_unique_symbols=("genesymbol", "nunique"), n_unique_kos=("ko", "nunique")),
        "enzyme_gene_symbol_counts": genes,
        "enzyme_ko_counts": kos,
        "gene_symbol_activity_associations": gene_assoc,
        "ko_activity_count_associations": ko_assoc,
        "activity_presence_absence": presence,
        "class_conditioned_activity_associations": class_assoc,
        "partial_activity_associations": partial,
        "gee_activity_effects": gee,
        "enzyme_linked_ko_associations": ko_assoc_specific,
        "enzyme_pathway_associations": pathway_assoc,
        "enzyme_ko_pathway_links": pathway_links,
        "grouped_cv_metrics": cv_metrics,
        "grouped_cv_predictions": cv_predictions,
        "treatment_interaction_tests": interactions,
        "cross_source_concordance": cross,
        "activity_robustness": robust,
    }
    for name, frame in tables.items():
        frame.to_csv(TABLES / f"{name}.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame([{"source": key, **value} for key, value in source_audit.items()]).to_csv(
        TABLES / "source_input_audit.csv", index=False, encoding="utf-8-sig")

    report = build_report(coverage, source_audit, gene_assoc, ko_assoc, partial, gee,
                          class_assoc, presence, cv_metrics, interactions, robust, enzyme)
    (REPORTS / "extended_v9_report.md").write_text(report, encoding="utf-8")
    print(f"V9 outputs: {OUT}")
    print(coverage.to_string(index=False))
    if not gee.empty:
        print("GEE q<.05:", gee[gee.q_bh_family < .05][["source", "activity", "effect_dcpip_per_sd", "q_bh_family"]].to_dict("records"))
    if not partial.empty:
        print("Partial Spearman q<.05:", partial[partial.q_bh_family < .05][["source", "treatment", "activity", "rho_partial", "q_bh_family"]].to_dict("records"))


def build_report(coverage: pd.DataFrame, audit: dict[str, object], gene_assoc: pd.DataFrame,
                 ko_assoc: pd.DataFrame, partial: pd.DataFrame, gee: pd.DataFrame,
                 class_assoc: pd.DataFrame, presence: pd.DataFrame, cv: pd.DataFrame,
                 interactions: pd.DataFrame, robustness_table: pd.DataFrame,
                 enzyme: pd.DataFrame) -> str:
    valid_labels = enzyme.enzyme_activity.nunique()
    by_source = "; ".join(f"{SOURCE_LABELS[r.source]}: {r.n_isolates_annotated} isolados" for r in coverage.itertuples())
    gee_sig = gee[gee.q_bh_family < .05] if not gee.empty else gee
    partial_sig = partial[partial.q_bh_family < .05] if not partial.empty else partial
    gene_sig = gene_assoc[gene_assoc.q_bh_family < .05] if not gene_assoc.empty else gene_assoc
    ko_sig = ko_assoc[ko_assoc.q_bh_family < .05] if not ko_assoc.empty else ko_assoc
    cv_best = cv.sort_values("mae_oof").groupby("source").head(1) if not cv.empty else cv
    lines = [
        "# Extended V9 — Atividades enzimáticas, KOs e resposta DCPIP", "",
        "## Pergunta e escopo", 
        "Investigar se a diversidade anotada de atividades enzimáticas no BioRemPP se associa à resposta DCPIP e se acrescenta informação além da riqueza de KOs. Júlia, José, JSON principal e JSON repetido foram analisados como fontes separadas; o JSON repetido não é tratado como validação independente.",
        "",
        "## Dados e método",
        f"Foram usados {valid_labels} rótulos enzyme_activity válidos. Cobertura integrada: {by_source}. A unidade para as associações simples é um isolado por tratamento, com medições/blocos agregados por média. Os modelos repetidos preservam bloco/record e agrupam erros por isolado. Valores ausentes, inválidos e DCPIP ≤0 não são convertidos em zero; DCPIP positivos foram mantidos, conforme o critério das análises anteriores.",
        "Contagens UC-4.9/4.10 foram deduplicadas por (isolado, enzyme_activity, genesymbol); em paralelo, KOs foram deduplicados por (isolado, enzyme_activity, KO). Rótulos de atividade foram preservados como anotados, sem fundir sinônimos. Atividades com menos de cinco isolados positivos ou sem variação foram mantidas em tabelas descritivas e excluídas dos testes inferenciais; testes binários também exigiram cinco isolados negativos.",
        "P-values de cada família analítica foram corrigidos por Benjamini–Hochberg. DCPIP é resposta redox do ensaio, não quantificação química direta de petróleo removido.",
        "",
        "## Síntese iterativa dos achados",
        f"- Associações não ajustadas genes-symbols × DCPIP com q<0,05: {len(gene_sig)}.",
        f"- Associações de contagem de KOs por atividade × DCPIP com q<0,05: {len(ko_sig)}.",
        f"- Associações parciais após controle de riqueza KO e grupo taxonômico com q<0,05: {len(partial_sig)}.",
        f"- Efeitos GEE ajustados com q<0,05: {len(gee_sig)}.",
        f"- Atividade-presença/ausência com q<0,05: {int((presence.q_bh_family < .05).sum()) if not presence.empty else 0}.",
        f"- Associações classe BioRemPP × atividade com q<0,05: {int((class_assoc.q_bh_family < .05).sum()) if not class_assoc.empty else 0}.",
        f"- Interações atividade × tratamento com q<0,05: {int((interactions.q_bh_family < .05).sum()) if not interactions.empty else 0}.",
        "",
        "## Resultados ajustados prioritários",
        "| Fonte | Atividade | Métrica | Efeito GEE por DP (IC95%) | p | q | n isolados |",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    if not gee.empty:
        selected = gee.sort_values("p_value").head(15)
        for row in selected.itertuples():
            lines.append(f"| {SOURCE_LABELS.get(row.source,row.source)} | {row.activity} | {row.metric} | {row.effect_dcpip_per_sd:+.2f} ({row.ci95_low:+.2f}, {row.ci95_high:+.2f}) | {row.p_value:.3g} | {row.q_bh_family:.3g} | {row.n_isolates} |")
    lines += ["", "## Validação preditiva", "| Fonte | Modelo com menor MAE | R² OOF | MAE |", "|---|---|---:|---:|"]
    if not cv_best.empty:
        for row in cv_best.itertuples():
            lines.append(f"| {SOURCE_LABELS.get(row.source,row.source)} | {row.feature_set} / {row.treatment} | {row.r2_oof:.3f} | {row.mae_oof:.2f} |")
    lines += [
        "",
        "## 15 análises e figuras",
        "1. `01_enzyme_annotation_coverage.png` — cobertura/prevalência das atividades por fonte.",
        "2. `02_isolate_enzyme_profiles.png` — diversidade anotada de atividades por isolado.",
        "3. `03_uc410_enzyme_diversity_bubbles.png` — UC-4.10, matriz de gene-symbol diversity.",
        "4. `04_gene_symbol_activity_associations.png` — correlação não ajustada genes-symbols–DCPIP.",
        "5. `05_activity_ko_count_associations.png` — correlação não ajustada KOs por atividade–DCPIP.",
        "6. `06_activity_presence_absence.png` — contraste de DCPIP por presença/ausência.",
        "7. `07_class_conditioned_enzyme_associations.png` — atividade estratificada por classe BioRemPP.",
        "8. `08_partial_activity_associations.png` — Spearman parcial, controlando riqueza KO e grupo taxonômico.",
        "9. `09_activity_effect_adjusted_gee.png` — modelo GEE ajustado por KO, tratamento, bloco e gênero.",
        "10. `10_enzyme_linked_ko_associations.png` — KOs associados a DCPIP, rotulados por atividade.",
        "11. `11_enzyme_linked_pathway_associations.png` — KOs de atividade cruzados com vias KEGG/HADEG.",
        "12. `12_grouped_cv_incremental_prediction.png` — ganho preditivo de atividades sobre o baseline KO.",
        "13. `13_treatment_interaction_tests.png` — heterogeneidade dos efeitos entre tratamentos.",
        "14. `14_cross_source_concordance.png` — concordância de DCPIP em isolados compartilhados.",
        "15. `15_activity_signal_robustness.png` — leave-one-isolate/group dos sinais selecionados.",
        "",
        "## Interpretação e limitações",
        "Os termos enzyme_activity são rótulos anotados; atividades amplas como dehydrogenase, oxidase ou transferase não identificam, isoladamente, uma reação específica de degradação. A presença de genes não demonstra expressão, fluxo metabólico ou causalidade. As quatro fontes podem compartilhar isolados e condições, portanto concordância não equivale a replicação independente. A seleção das atividades mais associadas é exploratória e a correção múltipla reduz, mas não remove, viés de seleção.",
        "A confirmação de degradação requer medição química de hidrocarbonetos residuais, idealmente junto a crescimento/biomassa e série temporal. Resultados preditivos com R² OOF negativo indicam que o modelo não supera a média fora da amostra.",
        "",
        "## Rastreabilidade",
        f"BioRemPP: `{BIOREMPP.name}`; planilha: `{WORKBOOK.name}`; JSONs: `{DCPIP_MAIN.name}`, `{DCPIP_REPEAT.name}`; KEGG: `{KEGG.name}`; HADEG: `{HADEG.name}`. Scripts: `scripts/analyze_dcpip_enzyme_extended_v9.py`.",
        "Tabelas CSV detalhadas, critérios de elegibilidade e exclusões ficam em `tables/`.", "",
    ]
    report = "\n".join(lines)
    report = report.replace(
        "Os modelos repetidos preservam bloco/record e agrupam erros por isolado.",
        "Nos modelos repetidos, erros sao agrupados por isolado e blocos da planilha sao controlados quando disponiveis. O JSON repetido nao identifica lotes independentes: record_id identifica o isolado e nao foi tratado como bloco.",
    )
    report = report.replace(
        "3. `03_uc410_enzyme_diversity_bubbles.png` — UC-4.10, matriz de gene-symbol diversity.",
        "3. `03_uc410_enzyme_diversity_bubbles.png` — UC-4.10, matriz de gene-symbol diversity. Figura suplementar `09_gene_symbol_ko_concordance.png` compara as contagens de genes e KOs por atividade.",
    )
    report = report.replace(
        "## Rastreabilidade",
        "Atividades com os mesmos KOs podem gerar métricas e estimativas idênticas; os rótulos do BioRemPP foram mantidos separados e não representam evidências independentes. Resultados por atividade são hipóteses exploratórias, sujeitas a sobreposição funcional e confundimento taxonômico. Ausência no contraste significa ausência de anotação no BioRemPP, não prova de ausência biológica do gene/atividade. A contagem de KO por atividade também é parte da riqueza total; efeitos ajustados por riqueza total são associações condicionais, não efeitos causais independentes.\n\n## Rastreabilidade",
    )
    return report


if __name__ == "__main__":
    main()
