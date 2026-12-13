from __future__ import annotations

import json
import re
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
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import RepeatedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from statsmodels.genmod.cov_struct import Exchangeable
from statsmodels.stats.multitest import multipletests

PROJECT = Path(__file__).resolve().parents[1]
BASE = PROJECT / "results" / "extended" / "tables"
OUT = PROJECT / "results" / "extended_v4"
TABLES, FIGURES, REPORTS = OUT / "tables", OUT / "figures", OUT / "reports"
CUTOFF = 50.0
TREATMENTS = ["PL1", "PL2", "PP1", "PP2"]
SEED = 142026
KO_RE = re.compile(r"::K\d{5}$")


def bh(frame: pd.DataFrame, p_col: str, group_col: str) -> pd.Series:
    q = pd.Series(np.nan, index=frame.index, dtype=float)
    for _, idx in frame.groupby(group_col).groups.items():
        p = frame.loc[idx, p_col].astype(float)
        valid = p.notna()
        if valid.any():
            q.loc[p.index[valid]] = multipletests(p.loc[valid], method="fdr_bh")[1]
    return q


def partial_spearman(x: np.ndarray, y: np.ndarray, z: np.ndarray) -> tuple[float, float, int]:
    valid = np.isfinite(x) & np.isfinite(y) & np.isfinite(z)
    x, y, z = x[valid], y[valid], z[valid]
    n = len(x)
    if n < 6 or np.std(x) == 0 or np.std(y) == 0 or np.std(z) == 0:
        return np.nan, np.nan, n
    rx, ry, rz = (stats.rankdata(v) for v in (x, y, z))
    design = sm.add_constant(rz)
    ex = sm.OLS(rx, design).fit().resid
    ey = sm.OLS(ry, design).fit().resid
    rho = float(stats.pearsonr(ex, ey).statistic)
    t = rho * np.sqrt((n - 3) / max(1e-12, 1 - rho**2))
    p = float(2 * stats.t.sf(abs(t), n - 3))
    return rho, p, n


def feature_associations(frame: pd.DataFrame, features: list[str], label: str) -> pd.DataFrame:
    rows = []
    for tr, group in frame.groupby("treatment"):
        for feat in features:
            rho, p, n = partial_spearman(group[feat].to_numpy(float), group.dcpip.to_numpy(float),
                                         group.total_ko_count.to_numpy(float))
            if np.isfinite(p):
                rows.append({"treatment": tr, "feature": feat, "n": n, "partial_spearman_rho": rho,
                             "p_value": p, "family": label})
    result = pd.DataFrame(rows)
    if not result.empty:
        result["q_bh"] = bh(result, "p_value", "treatment")
    return result


def forest(ax, frame: pd.DataFrame, title: str, limit: int = 16) -> None:
    if frame.empty:
        ax.text(.5, .5, "Sem estimativa", ha="center", va="center", transform=ax.transAxes)
        ax.set_title(title)
        return
    f = frame.loc[frame.partial_spearman_rho.abs().sort_values(ascending=False).head(limit).index]
    f = f.sort_values("partial_spearman_rho")
    colors = np.where(f.q_bh < .05, "#16816e", "#97a19e")
    y = np.arange(len(f))
    ax.barh(y, f.partial_spearman_rho, color=colors)
    ax.set_yticks(y, [str(v).replace("BioRemPP::", "").replace("KEGG_path::", "KEGG:").replace("HADEG_path::", "HADEG:") for v in f.feature], fontsize=7)
    ax.axvline(0, color="#555", lw=1)
    ax.set_xlabel("Spearman parcial (ajustado por riqueza total)")
    ax.set_title(title)
    ax.grid(axis="x", alpha=.2)


def main() -> None:
    for folder in (TABLES, FIGURES, REPORTS):
        folder.mkdir(parents=True, exist_ok=True)
    long = pd.read_csv(BASE / "dcpip_treatment_means_long.csv")
    integrated = pd.read_csv(BASE / "integrated_isolate_features.csv")
    uc82_all = pd.read_csv(BASE / "uc82_class_scores.csv")
    uc83_all = pd.read_csv(BASE / "uc83_compound_scores_long.csv")

    # Filter first. Every downstream treatment-level analysis uses only these rows.
    features = integrated.drop(columns=[c for c in ["total_ko_count", "genus", "taxon"] if c in integrated])
    merged = long.merge(features, on="sample", how="inner")
    excluded = merged[merged.dcpip <= CUTOFF].copy()
    data = merged[merged.dcpip > CUTOFF].copy().reset_index(drop=True)
    data.to_csv(TABLES / "included_observations_dcpip_gt_50.csv", index=False)
    excluded[["sample", "treatment", "dcpip", "total_ko_count", "genus"]].to_csv(
        TABLES / "excluded_observations_dcpip_le_50_audit.csv", index=False)

    counts = data.groupby("treatment").agg(n_isolates=("sample", "nunique"), dcpip_mean=("dcpip", "mean"),
                                          dcpip_sd=("dcpip", "std"), dcpip_min=("dcpip", "min"),
                                          dcpip_max=("dcpip", "max")).reindex(TREATMENTS).reset_index()
    counts["n_excluded_le_50"] = merged.groupby("treatment").size().reindex(TREATMENTS).to_numpy() - counts.n_isolates.to_numpy()
    counts.to_csv(TABLES / "filtered_sample_counts.csv", index=False)

    # Continuous total-KO association among the retained observations only.
    slopes = []
    for tr, g in data.groupby("treatment"):
        x = (g.total_ko_count - g.total_ko_count.mean()) / g.total_ko_count.std(ddof=0)
        fit = sm.OLS(g.dcpip, sm.add_constant(x)).fit()
        rho, sp = stats.spearmanr(g.total_ko_count, g.dcpip)
        slopes.append({"treatment": tr, "n": len(g), "slope_per_sd": fit.params.iloc[1],
                       "ci_low": fit.conf_int().iloc[1, 0], "ci_high": fit.conf_int().iloc[1, 1],
                       "p_ols": fit.pvalues.iloc[1], "spearman_rho": rho, "spearman_p": sp})
    slopes = pd.DataFrame(slopes).set_index("treatment").reindex(TREATMENTS).reset_index()
    slopes["q_ols"] = multipletests(slopes.p_ols, method="fdr_bh")[1]
    slopes["q_spearman"] = multipletests(slopes.spearman_p, method="fdr_bh")[1]
    slopes.to_csv(TABLES / "total_ko_continuous_associations_filtered.csv", index=False)

    # Repeated-measures Gaussian GEE. Selection on outcome means these are conditional associations.
    data["z_total_ko"] = (data.total_ko_count-data.total_ko_count.mean())/data.total_ko_count.std(ddof=0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        gee = smf.gee("dcpip ~ C(treatment)*z_total_ko", groups="sample", data=data,
                      family=sm.families.Gaussian(), cov_struct=Exchangeable()).fit()
    gee_table = pd.DataFrame({"term": gee.params.index, "coefficient": gee.params.values,
                              "std_error": gee.bse.values, "p_value": gee.pvalues.values})
    gee_table.to_csv(TABLES / "filtered_repeated_gee_coefficients.csv", index=False)
    pred = []
    for tr in TREATMENTS:
        g = data[data.treatment == tr]
        x = np.linspace(g.total_ko_count.min(), g.total_ko_count.max(), 100)
        new = pd.DataFrame({"treatment": tr, "z_total_ko": (x-data.total_ko_count.mean())/data.total_ko_count.std(ddof=0)})
        new["total_ko_count"] = x
        new["dcpip_predicted"] = gee.predict(new)
        pred.append(new)
    pred = pd.concat(pred, ignore_index=True)
    pred.to_csv(TABLES / "filtered_gee_predictions.csv", index=False)

    numeric = [c for c in integrated if c not in {"sample", "taxon", "genus"} and pd.api.types.is_numeric_dtype(integrated[c])]
    numeric = [c for c in numeric if c != "total_ko_count"]
    broad = [c for c in numeric if c.endswith("_KO_count") or c.startswith(("KEGG_path::", "HADEG_path::"))]
    path_cols = [c for c in numeric if c.startswith(("KEGG_path::", "HADEG_path::"))]
    class_cols = [c for c in numeric if c.startswith("BioRemPP::") and c.endswith("_KO_count")]
    functional = feature_associations(data, broad, "functional")
    pathways = functional[functional.feature.isin(path_cols)].copy()
    classes = functional[functional.feature.isin(class_cols)].copy()
    functional.to_csv(TABLES / "filtered_functional_associations.csv", index=False)
    pathways.to_csv(TABLES / "filtered_pathway_associations.csv", index=False)
    classes.to_csv(TABLES / "filtered_biorempp_class_associations.csv", index=False)

    # Means by oil type are formed on measured values, then filtered at the same strict cutoff.
    wide = merged.pivot(index="sample", columns="treatment", values="dcpip")
    wide["PL_mean"] = wide[["PL1", "PL2"]].mean(axis=1, skipna=True)
    wide["PP_mean"] = wide[["PP1", "PP2"]].mean(axis=1, skipna=True)
    wide.to_csv(TABLES / "oil_means_before_filter_audit.csv")
    retained_means = wide.reset_index()
    retained_means = retained_means.merge(integrated[["sample", "total_ko_count", "genus"]], on="sample", how="inner")
    uc82_rows, uc83_rows = [], []
    for outcome, score in [("PL_mean", "PL_mean"), ("PP_mean", "PP_mean")]:
        selected_ids = set(retained_means.loc[retained_means[outcome] > CUTOFF, "sample"])
        sub82 = uc82_all[uc82_all["sample"].isin(selected_ids)].copy()
        for cls, group in sub82.groupby("compoundclass"):
            if group.uc82_completeness_pct.nunique() < 2 or group[outcome].nunique() < 2:
                rho, p = np.nan, np.nan
            else:
                rho, p = stats.spearmanr(group.uc82_completeness_pct, group[outcome])
            uc82_rows.append({"compoundclass": cls, "outcome": outcome, "n": len(group),
                              "spearman_rho": rho, "p_value": p})
        sub83 = uc83_all[uc83_all["sample"].isin(selected_ids)].copy()
        for (cls, compound), group in sub83.groupby(["compoundclass", "compoundname"]):
            if group.uc83_completeness_pct.nunique() < 2 or group[outcome].nunique() < 2:
                rho, p = np.nan, np.nan
            else:
                rho, p = stats.spearmanr(group.uc83_completeness_pct, group[outcome])
            uc83_rows.append({"compoundclass": cls, "compoundname": compound, "outcome": outcome,
                              "n": len(group), "spearman_rho": rho, "p_value": p})
    uc82_assoc = pd.DataFrame(uc82_rows)
    uc82_assoc["q_bh"] = bh(uc82_assoc, "p_value", "outcome")
    uc82_assoc.to_csv(TABLES / "filtered_uc82_associations.csv", index=False)
    uc83_assoc = pd.DataFrame(uc83_rows)
    uc83_assoc["q_bh"] = bh(uc83_assoc, "p_value", "outcome")
    uc83_assoc.to_csv(TABLES / "filtered_uc83_associations.csv", index=False)

    # KO presence/absence vs continuous DCPIP among retained rows.
    ko_cols = [c for c in integrated if KO_RE.search(c)]
    ko_lookup = integrated.set_index("sample")
    ko_rows = []
    for tr, group in data.groupby("treatment"):
        ko = ko_lookup.loc[group["sample"]]
        for feat in ko_cols:
            present = ko[feat].fillna(0).to_numpy() > 0
            yes, no = group.dcpip.to_numpy()[present], group.dcpip.to_numpy()[~present]
            if min(len(yes), len(no)) < 3:
                continue
            test = stats.ttest_ind(yes, no, equal_var=False)
            ko_rows.append({"feature": feat, "ko": feat.rsplit("::",1)[-1], "database": feat.split("::",1)[0],
                            "treatment": tr, "n_present": len(yes), "n_absent": len(no),
                            "mean_present": yes.mean(), "mean_absent": no.mean(),
                            "difference_present_minus_absent": yes.mean()-no.mean(), "p_value": test.pvalue})
    ko_assoc = pd.DataFrame(ko_rows)
    if not ko_assoc.empty:
        ko_assoc["q_bh"] = bh(ko_assoc, "p_value", "treatment")
    ko_assoc.to_csv(TABLES / "filtered_ko_dcpip_associations.csv", index=False)

    # Predictive models restricted to the retained rows.
    cv_rows, coefficient_rows = [], []
    cv = RepeatedKFold(n_splits=5, n_repeats=4, random_state=SEED)
    ko_features = ko_cols
    sets = {"richness": ["total_ko_count"], "functional_counts": broad, "annotated_KOs": ko_features}
    for tr, group in data.groupby("treatment"):
        y = group.dcpip.to_numpy(float)
        for name, cols in sets.items():
            cols = [c for c in cols if c in group and group[c].nunique() > 1]
            x = group[cols].fillna(0).to_numpy(float)
            for fold, (train, test) in enumerate(cv.split(x)):
                model = make_pipeline(StandardScaler(), Ridge(alpha=50.0))
                model.fit(x[train], y[train])
                yp = model.predict(x[test])
                cv_rows.append({"treatment": tr, "feature_set": name, "fold": fold,
                                "r2": r2_score(y[test], yp), "mae": mean_absolute_error(y[test], yp)})
                if name == "annotated_KOs":
                    coefficient_rows.extend({"treatment": tr, "fold": fold, "feature": f, "coefficient": float(c)}
                                            for f, c in zip(cols, model[-1].coef_))
    cv_df, coef_df = pd.DataFrame(cv_rows), pd.DataFrame(coefficient_rows)
    cv_df.to_csv(TABLES / "filtered_cv_metrics.csv", index=False)
    coef_df.to_csv(TABLES / "filtered_ridge_coefficients_by_fold.csv", index=False)
    coef_summary = coef_df.groupby(["treatment","feature"]).agg(
        median_coefficient=("coefficient","median"),
        sign_stability=("coefficient",lambda x:max((x>0).mean(),(x<0).mean()))).reset_index()
    coef_summary.to_csv(TABLES / "filtered_ridge_coefficient_stability.csv", index=False)

    # Taxon-stratified continuous associations; require five retained isolates.
    tax_rows=[]
    for (tr,genus),g in data.groupby(["treatment","genus"]):
        if len(g)<5: continue
        rho,p=stats.spearmanr(g.total_ko_count,g.dcpip)
        tax_rows.append({"treatment":tr,"genus":genus,"n":len(g),"spearman_rho":rho,"p_value":p})
    tax=pd.DataFrame(tax_rows)
    if not tax.empty: tax["q_bh"]=bh(tax,"p_value","treatment")
    tax.to_csv(TABLES/"filtered_taxon_associations.csv",index=False)

    # Jaccard PCoA among isolates with PL_mean or PP_mean strictly above cutoff.
    matrix=integrated.set_index("sample")[ko_cols].fillna(0)
    coords_rows=[]
    for oil,score in [("PL","PL_mean"),("PP","PP_mean")]:
        selected=retained_means[retained_means[score]>CUTOFF].copy()
        ids=selected["sample"].astype(str).tolist()
        x=matrix.loc[ids].to_numpy(float)
        d=squareform(pdist(x,metric="jaccard"))
        h=np.eye(len(d))-np.ones_like(d)/len(d)
        gram=-.5*h@(d**2)@h
        vals,vecs=np.linalg.eigh(gram); order=np.argsort(vals)[::-1]
        xy=vecs[:,order[:2]]*np.sqrt(np.maximum(vals[order[:2]],0))
        for i,sample in enumerate(ids):
            coords_rows.append({"sample":sample,"oil":oil,"mean_dcpip":selected.loc[selected["sample"]==sample,score].iloc[0],
                                "PCoA1":xy[i,0],"PCoA2":xy[i,1]})
    pcoa=pd.DataFrame(coords_rows).merge(integrated[["sample","genus"]],on="sample",how="left")
    pcoa.to_csv(TABLES/"filtered_functional_pcoa.csv",index=False)

    sns.set_theme(style="whitegrid",context="notebook")
    # 01: all retained points, no below-cutoff values.
    fig,axs=plt.subplots(2,2,figsize=(12,9),constrained_layout=True)
    for ax,tr in zip(axs.flat,TREATMENTS):
        g=data[data.treatment==tr]
        ax.scatter(g.total_ko_count,g.dcpip,color="#16816e",alpha=.78)
        if len(g) >= 2 and g.total_ko_count.nunique() > 1:
            slope, intercept, _, _, _ = stats.linregress(g.total_ko_count, g.dcpip)
            trend_x = np.linspace(g.total_ko_count.min(), g.total_ko_count.max(), 100)
            ax.plot(trend_x, intercept + slope*trend_x, color="#c6533b", lw=2,
                    label=f"Tendência linear (inclinação={slope:.2f})")
        ax.set(title=f"{tr} (n={len(g)}; todos >50%)",xlabel="KOs distintos (BioRemPP)",ylabel="DCPIP médio (%)")
        ax.legend(frameon=False, fontsize=8)
    fig.savefig(FIGURES/"01_filtered_scatter.png",dpi=170);plt.close(fig)

    # 02: OLS slopes after selection.
    fig,ax=plt.subplots(figsize=(8,5),constrained_layout=True)
    yloc=np.arange(len(slopes))
    ax.errorbar(slopes.slope_per_sd,yloc,xerr=[slopes.slope_per_sd-slopes.ci_low,slopes.ci_high-slopes.slope_per_sd],
                fmt="o",color="#16816e",capsize=4)
    ax.axvline(0,color="#555");ax.set_yticks(yloc,slopes.treatment)
    ax.set(xlabel="DCPIP por 1 DP de KOs (IC95%)",title="Inclinações entre observações acima do cutoff")
    fig.savefig(FIGURES/"02_filtered_total_ko_slopes.png",dpi=170);plt.close(fig)

    # 03: repeated-measures Gaussian GEE within retained outcome range.
    fig,ax=plt.subplots(figsize=(8,5),constrained_layout=True)
    for tr,g in pred.groupby("treatment"): ax.plot(g.total_ko_count,g.dcpip_predicted,label=tr,lw=2)
    ax.set(xlabel="KOs distintos",ylabel="DCPIP previsto (%)",title="GEE: riqueza KO × tratamento, somente DCPIP >50%")
    ax.legend(ncol=2,frameon=False);fig.savefig(FIGURES/"03_filtered_gee.png",dpi=170);plt.close(fig)

    def association_panels(frame:pd.DataFrame,filename:str,title:str,nmax:int=16):
        fig,axs=plt.subplots(2,2,figsize=(13,9),constrained_layout=True)
        for ax,tr in zip(axs.flat,TREATMENTS):
            forest(ax,frame[frame.treatment==tr] if not frame.empty else pd.DataFrame(),f"{title}: {tr}",nmax)
        fig.suptitle(title+" (somente >50%)");fig.savefig(FIGURES/filename,dpi=170);plt.close(fig)
    association_panels(functional,"04_filtered_functional_features.png","Features funcionais vs DCPIP",14)
    association_panels(pathways,"05_filtered_pathways.png","Vias KEGG/HADEG vs DCPIP",12)
    association_panels(classes,"06_filtered_biorempp_classes.png","Classes BioRemPP vs DCPIP",8)

    # Per-oil means are filtered separately for UC-8.2.
    uc82_records=[]
    for oil,score in [("PL","PL_mean"),("PP","PP_mean")]:
        ids=set(retained_means.loc[retained_means[score]>CUTOFF,"sample"])
        f=uc82_all[uc82_all["sample"].isin(ids)]
        for cls,g in f.groupby("compoundclass"):
            rho,p=stats.spearmanr(g.uc82_completeness_pct,g[score])
            uc82_records.append({"oil":oil,"compoundclass":cls,"n":len(g),"rho":rho,"p_value":p})
    uc82_assoc=pd.DataFrame(uc82_records)
    uc82_assoc["q_bh"]=bh(uc82_assoc,"p_value","oil")
    uc82_assoc.to_csv(TABLES/"filtered_uc82_correlations.csv",index=False)
    fig,axs=plt.subplots(1,2,figsize=(12,5),constrained_layout=True)
    for ax,oil,score in zip(axs,["PL","PP"],["PL_mean","PP_mean"]):
        ids=set(retained_means.loc[retained_means[score]>CUTOFF,"sample"])
        f=uc82_all[uc82_all["sample"].isin(ids)]
        sns.scatterplot(data=f,x="uc82_completeness_pct",y=score,hue="compoundclass",s=50,ax=ax)
        ax.set(title=f"{oil}: n={len(ids)} isolados",xlabel="Completude UC-8.2 (%)",ylabel="DCPIP médio (%)")
        ax.legend(frameon=False,fontsize=8)
    fig.suptitle("UC-8.2 dentro da faixa DCPIP >50%")
    fig.savefig(FIGURES/"07_filtered_uc82.png",dpi=170);plt.close(fig)

    # UC-8.3 continuous compound-specific scores, with each oil cohort filtered separately.
    def plot_uc83(cls:str,filename:str,title:str):
        fig,axs=plt.subplots(1,2,figsize=(13,7),constrained_layout=True)
        for ax,oil,score in zip(axs,["PL","PP"],["PL_mean","PP_mean"]):
            ids=set(retained_means.loc[retained_means[score]>CUTOFF,"sample"])
            f=uc83_assoc[(uc83_assoc.compoundclass==cls)&(uc83_assoc.outcome==score)].copy()
            f=f.loc[f.spearman_rho.abs().sort_values(ascending=False).head(15).index].sort_values("spearman_rho")
            ax.barh(np.arange(len(f)),f.spearman_rho,color=np.where(f.q_bh<.05,"#16816e","#97a19e"))
            ax.set_yticks(np.arange(len(f)),f.compoundname,fontsize=7);ax.axvline(0,color="#555")
            ax.set(title=f"{oil}: n={len(ids)}",xlabel="Spearman rho")
        fig.suptitle(title+" (somente médias >50%)");fig.savefig(FIGURES/filename,dpi=170);plt.close(fig)
    plot_uc83("Aliphatic","08_filtered_uc83_aliphatic.png","UC-8.3 Aliphatic vs DCPIP")
    plot_uc83("Polyaromatic","09_filtered_uc83_polyaromatic.png","UC-8.3 Polyaromatic vs DCPIP")

    # 10: KO-present vs KO-absent DCPIP means.
    fig,axs=plt.subplots(2,2,figsize=(13,9),constrained_layout=True)
    for ax,tr in zip(axs.flat,TREATMENTS):
        f=ko_assoc[ko_assoc.treatment==tr].sort_values("q_bh").head(18).sort_values("difference_present_minus_absent")
        colors=f.database.map({"BioRemPP":"#16816e","KEGG":"#3d77aa","HADEG":"#bf7950"})
        ax.scatter(f.difference_present_minus_absent,np.arange(len(f)),c=colors,s=34)
        ax.axvline(0,color="#555");ax.set_yticks(np.arange(len(f)),f.ko,fontsize=7)
        ax.set(title=tr,xlabel="DCPIP médio: KO presente - ausente")
    fig.suptitle("KOs associados ao DCPIP entre observações retidas")
    fig.savefig(FIGURES/"10_filtered_ko_associations.png",dpi=170);plt.close(fig)

    # 11: feature association distribution by annotation source.
    fig,ax=plt.subplots(figsize=(10,6),constrained_layout=True)
    if not functional.empty:
        functional["source"]=functional.feature.str.extract(r"^([^:]+)::",expand=False).fillna("Other")
        sns.stripplot(data=functional,x="source",y="partial_spearman_rho",hue="treatment",dodge=True,alpha=.65,ax=ax)
    ax.axhline(0,color="#555");ax.set(xlabel="Fonte",ylabel="Spearman parcial",title="Sinais funcionais por banco (somente >50%)")
    fig.savefig(FIGURES/"11_filtered_source_summary.png",dpi=170);plt.close(fig)

    # 12: repeated cross-validation on selected samples only.
    fig,axs=plt.subplots(1,2,figsize=(13,5),constrained_layout=True)
    for ax,metric in zip(axs,["r2","mae"]):
        sns.boxplot(data=cv_df,x="feature_set",y=metric,hue="treatment",ax=ax)
        ax.set_title(metric.upper());ax.tick_params(axis="x",rotation=12)
    fig.suptitle("Predição de DCPIP dentro da faixa retida")
    fig.savefig(FIGURES/"12_filtered_cv.png",dpi=170);plt.close(fig)

    # 13: ridge coefficient stability across folds.
    fig,axs=plt.subplots(2,2,figsize=(13,9),constrained_layout=True)
    for ax,tr in zip(axs.flat,TREATMENTS):
        f=coef_summary[coef_summary.treatment==tr]
        f=f.loc[f.median_coefficient.abs().sort_values(ascending=False).head(15).index].sort_values("median_coefficient")
        ax.barh(np.arange(len(f)),f.median_coefficient,color=np.where(f.sign_stability>=.8,"#16816e","#97a19e"))
        ax.set_yticks(np.arange(len(f)),f.feature.str.rsplit("::",n=1).str[-1],fontsize=7)
        ax.axvline(0,color="#555");ax.set(title=tr,xlabel="Coeficiente Ridge mediano")
    fig.suptitle("Estabilidade dos sinais KO entre folds")
    fig.savefig(FIGURES/"13_filtered_ridge_stability.png",dpi=170);plt.close(fig)

    # 14: taxon-specific Spearman estimates.
    fig,axs=plt.subplots(2,2,figsize=(13,9),constrained_layout=True)
    for ax,tr in zip(axs.flat,TREATMENTS):
        f=tax[tax.treatment==tr].sort_values("spearman_rho");y=np.arange(len(f))
        ax.scatter(f.spearman_rho,y,c=np.where(f.q_bh<.05,"#16816e","#97a19e"))
        ax.axvline(0,color="#555");ax.set_yticks(y,[f"{r.genus} (n={r.n})" for r in f.itertuples()],fontsize=8)
        ax.set(title=tr,xlabel="Spearman rho (KO total vs DCPIP)")
    fig.suptitle("Sensibilidade por gênero (n≥5 após filtro)")
    fig.savefig(FIGURES/"14_filtered_taxon.png",dpi=170);plt.close(fig)

    # 15: functional ordination on oil-specific retained cohorts.
    fig,axs=plt.subplots(1,2,figsize=(12,5),constrained_layout=True)
    for ax,oil in zip(axs,["PL","PP"]):
        f=pcoa[pcoa.oil==oil]
        points=ax.scatter(f.PCoA1,f.PCoA2,c=f.mean_dcpip,cmap="viridis",s=55,edgecolor="white",linewidth=.4)
        ax.set(title=f"{oil}: perfil KO dos isolados com média >50%",xlabel="PCoA 1",ylabel="PCoA 2")
        fig.colorbar(points,ax=ax,label="DCPIP médio (%)")
    fig.suptitle("PCoA Jaccard de KOs, coortes filtradas")
    fig.savefig(FIGURES/"15_filtered_functional_pcoa.png",dpi=170);plt.close(fig)

    # Report data-driven summaries, with explicit conditional interpretation.
    ntext="; ".join(f"{r.treatment}: {r.n_isolates} incluídos, {r.n_excluded_le_50} excluídos" for r in counts.itertuples())
    sigfun=int((functional.q_bh<.05).sum()) if not functional.empty else 0
    sigpath=int((pathways.q_bh<.05).sum()) if not pathways.empty else 0
    sigclass=int((classes.q_bh<.05).sum()) if not classes.empty else 0
    sigko=int((ko_assoc.q_bh<.05).sum()) if not ko_assoc.empty else 0
    report=[
        "# Análises condicionais a DCPIP > 50% — extended_v4","",
        "## Filtro aplicado","",
        "Foram excluídas de todas as análises treatment-level as observações com DCPIP <=50%; somente DCPIP estritamente >50% foi retido. Não há grupo comparador <=50% nesta versão. Os arquivos originais e os outputs extended, extended_v2 e extended_v3 não foram alterados.",
        "O filtro condiciona a amostra ao próprio desfecho. Portanto, correlações, efeitos e predições descrevem apenas a faixa selecionada acima do cutoff; podem sofrer viés de seleção/restrição de faixa e não estimam quais isolados têm maior chance de ultrapassar 50%.","",
        f"Contagem de inclusão: {ntext}. Total retido={len(data)} observações isolado-tratamento de {len(merged)} disponíveis na integração. Para UC-8.2/8.3, PL_mean e PP_mean foram filtrados separadamente em >50%.","",
        "## Síntese dos resultados","",
        f"Após BH, permaneceram {sigfun} associações de features, {sigpath} associações de vias, {sigclass} associações de classes BioRemPP e {sigko} contrastes KO-presente/ausente com q<0,05 dentro das coortes filtradas. Os n reduzidos, a seleção pelo próprio DCPIP e a colinearidade entre anotações limitam inferência.",
        "A seleção diminui o peso dos pontos baixos vistos anteriormente, mas não os corrige nem permite avaliar por que falharam o cutoff. Os resultados devem ser lidos em conjunto com as análises sem filtro, que preservam toda a variação do ensaio.","",
        "## Figuras (15)","",
        "1. 01_filtered_scatter.png: dispersões após remover DCPIP <=50%.",
        "2. 02_filtered_total_ko_slopes.png: inclinações OLS entre os valores retidos, com IC95%.",
        "3. 03_filtered_gee.png: modelo GEE repetido contínuo dentro da faixa retida.",
        "4. 04_filtered_functional_features.png: associações parciais de features funcionais ajustadas por riqueza KO.",
        "5. 05_filtered_pathways.png: associações parciais para vias KEGG/HADEG.",
        "6. 06_filtered_biorempp_classes.png: associações parciais por classe BioRemPP.",
        "7. 07_filtered_uc82.png: scores UC-8.2 apenas nos isolados cuja média PL/PP excede 50%.",
        "8. 08_filtered_uc83_aliphatic.png: correlações de scores UC-8.3 Aliphatic nas coortes PL/PP retidas.",
        "9. 09_filtered_uc83_polyaromatic.png: análise UC-8.3 Polyaromatic correspondente.",
        "10. 10_filtered_ko_associations.png: diferença de DCPIP entre presença/ausência de KO na coorte selecionada.",
        "11. 11_filtered_source_summary.png: distribuição dos sinais por banco de anotação.",
        "12. 12_filtered_cv.png: validação cruzada Ridge para prever DCPIP contínuo apenas nos retidos.",
        "13. 13_filtered_ridge_stability.png: estabilidade de coeficientes KO entre folds.",
        "14. 14_filtered_taxon.png: correlações por gênero com n>=5 depois do filtro.",
        "15. 15_filtered_functional_pcoa.png: PCoA de KOs em coortes separadas PL_mean>50% e PP_mean>50%.","",
        "## Limites de interpretação","",
        "O corte foi definido pelo usuário como regra operacional, não como limiar biologicamente validado. A exclusão por DCPIP reduz n e a amplitude do desfecho, sobretudo PP2. As relações estimadas são condicionais aos valores que passaram o cutoff; não comparar suas magnitudes diretamente com os coeficientes de análises completas como se fossem a mesma população. DCPIP não substitui quantificação química de hidrocarbonetos.",
        "Para estudar preditores de sucesso acima de 50%, deve-se manter também o grupo <=50% e usar modelos binários; esta extended_v4 responde a uma pergunta diferente: associações entre variáveis somente entre os resultados acima do limite.","",
        "## Reprodução","",
        "Execute primeiro explore_functional_dcpip_hypotheses.py e depois analyze_dcpip_filtered_extended_v4.py. O segundo script cria tabelas, report e 15 figuras em results/extended_v4, filtrando antes da modelagem."
    ]
    (REPORTS/"dcpip_filtered_extended_v4_report.md").write_text("\n".join(report)+"\n",encoding="utf-8")
    validation={"cutoff":CUTOFF,"included_rule":"DCPIP > 50","excluded_rule":"DCPIP <= 50",
                "available_observations":int(len(merged)),"retained_observations":int(len(data)),
                "excluded_observations":int(len(excluded)),
                "retained_by_treatment":{str(k):int(v) for k,v in data.groupby("treatment").size().items()},
                "excluded_by_treatment":{str(k):int(v) for k,v in excluded.groupby("treatment").size().items()},
                "figures":len(list(FIGURES.glob("*.png"))),"tables":len(list(TABLES.glob("*.csv"))),
                "passed":len(list(FIGURES.glob("*.png")))==15 and len(data)>0 and not (data.dcpip<=CUTOFF).any()}
    (REPORTS/"extended_v4_validation.json").write_text(json.dumps(validation,indent=2),encoding="utf-8")
    print(json.dumps(validation,indent=2))


if __name__=="__main__":
    main()
