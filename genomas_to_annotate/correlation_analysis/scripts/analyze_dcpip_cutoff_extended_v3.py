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
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from statsmodels.genmod.cov_struct import Exchangeable
from statsmodels.stats.multitest import multipletests

PROJECT = Path(__file__).resolve().parents[1]
BASE = PROJECT / "results" / "extended" / "tables"
OUT = PROJECT / "results" / "extended_v3"
TABLES, FIGURES, REPORTS = OUT / "tables", OUT / "figures", OUT / "reports"
CUTOFF = 50.0
TREATMENTS = ["PL1", "PL2", "PP1", "PP2"]
SEED = 102026
KO_RE = re.compile(r"::K\d{5}$")


def adjust(frame: pd.DataFrame, pcol: str, by: str) -> pd.Series:
    out = pd.Series(np.nan, index=frame.index)
    for _, idx in frame.groupby(by).groups.items():
        p = frame.loc[idx, pcol].astype(float)
        ok = p.notna()
        if ok.any():
            out.loc[p.index[ok]] = multipletests(p.loc[ok], method="fdr_bh")[1]
    return out


def wilson(k: int, n: int) -> tuple[float, float]:
    ci = stats.binomtest(k, n).proportion_ci(method="wilson")
    return float(ci.low), float(ci.high)


def rank_associations(integrated: pd.DataFrame, outcomes: pd.DataFrame, features: list[str], family: str) -> pd.DataFrame:
    joined = outcomes[["sample", "success"]].merge(integrated[["sample", *features]], on="sample", how="inner")
    rows = []
    for feature in features:
        yes = joined.loc[joined.success == 1, feature].dropna().to_numpy(float)
        no = joined.loc[joined.success == 0, feature].dropna().to_numpy(float)
        if len(yes) < 3 or len(no) < 3:
            continue
        test = stats.mannwhitneyu(yes, no, alternative="two-sided", method="auto")
        auc = float(test.statistic / (len(yes) * len(no)))
        rows.append({"family": family, "feature": feature, "n_above": len(yes), "n_at_or_below": len(no),
                     "median_above": float(np.median(yes)), "median_at_or_below": float(np.median(no)),
                     "median_difference": float(np.median(yes) - np.median(no)),
                     "rank_biserial": 2 * auc - 1, "p_value": float(test.pvalue)})
    return pd.DataFrame(rows)


def forest(ax, frame: pd.DataFrame, title: str, nmax: int = 16) -> None:
    if frame.empty:
        ax.text(.5, .5, "Sem comparação estimável", ha="center", va="center", transform=ax.transAxes)
        ax.set_title(title)
        return
    f = frame.loc[frame.rank_biserial.abs().sort_values(ascending=False).head(nmax).index].sort_values("rank_biserial")
    colors = np.where(f.q_bh < .05, "#16816e", "#97a19e")
    y = np.arange(len(f))
    ax.barh(y, f.rank_biserial, color=colors)
    ax.set_yticks(y, [str(x).replace("BioRemPP::", "").replace("KEGG_path::", "KEGG:").replace("HADEG_path::", "HADEG:") for x in f.feature], fontsize=7)
    ax.axvline(0, color="#555", lw=1)
    ax.set_xlabel("Rank-biserial (positivo: maior entre DCPIP > 50%)")
    ax.set_title(title)
    ax.grid(axis="x", alpha=.2)


def logit_or(group: pd.DataFrame, xcol: str) -> dict:
    x = group[xcol].to_numpy(float)
    y = group.success.to_numpy(int)
    sd = x.std(ddof=0)
    if sd == 0 or len(np.unique(y)) < 2:
        return {"or_per_sd": np.nan, "ci_low": np.nan, "ci_high": np.nan, "p_value": np.nan}
    z = (x - x.mean()) / sd
    try:
        fit = sm.Logit(y, sm.add_constant(z)).fit(disp=False, maxiter=150)
        b, se = float(fit.params[1]), float(fit.bse[1])
        return {"or_per_sd": float(np.exp(b)), "ci_low": float(np.exp(b - 1.96 * se)),
                "ci_high": float(np.exp(b + 1.96 * se)), "p_value": float(fit.pvalues[1])}
    except Exception:
        return {"or_per_sd": np.nan, "ci_low": np.nan, "ci_high": np.nan, "p_value": np.nan}


def main() -> None:
    for folder in (TABLES, FIGURES, REPORTS):
        folder.mkdir(parents=True, exist_ok=True)
    long = pd.read_csv(BASE / "dcpip_treatment_means_long.csv")
    integrated = pd.read_csv(BASE / "integrated_isolate_features.csv")
    uc82 = pd.read_csv(BASE / "uc82_class_scores.csv")
    uc83 = pd.read_csv(BASE / "uc83_compound_scores_long.csv")
    extra = integrated.drop(columns=[c for c in ["total_ko_count", "genus", "taxon"] if c in integrated])
    data = long.merge(extra, on="sample", how="inner")
    data["success"] = (data.dcpip > CUTOFF).astype(int)
    data["status"] = np.where(data.success.eq(1), ">50%", "<=50%")
    data.to_csv(TABLES / "threshold_labels_by_treatment.csv", index=False)

    rate_rows = []
    for tr, g in data.groupby("treatment", sort=False):
        k, n = int(g.success.sum()), len(g)
        lo, hi = wilson(k, n)
        rate_rows.append({"treatment": tr, "n": n, "above_50": k, "at_or_below_50": n-k,
                          "rate": k/n, "wilson_low": lo, "wilson_high": hi})
    rates = pd.DataFrame(rate_rows).set_index("treatment").reindex(TREATMENTS).reset_index()
    rates.to_csv(TABLES / "threshold_success_rates.csv", index=False)

    total_rows = []
    for tr, g in data.groupby("treatment", sort=False):
        total_rows.append({"treatment": tr, "n": len(g), "successes": int(g.success.sum()),
                           **logit_or(g, "total_ko_count")})
    total = pd.DataFrame(total_rows)
    total["q_bh"] = multipletests(total.p_value.fillna(1), method="fdr_bh")[1]
    total.to_csv(TABLES / "total_ko_threshold_logistic.csv", index=False)

    data["z_total_ko"] = (data.total_ko_count-data.total_ko_count.mean())/data.total_ko_count.std(ddof=0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        gee = smf.gee("success ~ C(treatment)*z_total_ko", groups="sample", data=data,
                      family=sm.families.Binomial(), cov_struct=Exchangeable()).fit()
    pd.DataFrame({"term": gee.params.index, "coefficient": gee.params.values,
                  "std_error": gee.bse.values, "p_value": gee.pvalues.values}).to_csv(TABLES / "binary_gee_coefficients.csv", index=False)
    predicted = []
    for tr in TREATMENTS:
        x = np.linspace(data.total_ko_count.min(), data.total_ko_count.max(), 100)
        new = pd.DataFrame({"treatment": tr, "z_total_ko": (x-data.total_ko_count.mean())/data.total_ko_count.std(ddof=0)})
        new["total_ko_count"] = x
        new["probability"] = gee.predict(new)
        predicted.append(new)
    predicted = pd.concat(predicted, ignore_index=True)
    predicted.to_csv(TABLES / "binary_gee_predictions.csv", index=False)

    numeric = [c for c in integrated if c not in {"sample", "taxon", "genus"} and pd.api.types.is_numeric_dtype(integrated[c])]
    numeric = [c for c in numeric if c != "total_ko_count"]
    classes = [c for c in numeric if c.startswith("BioRemPP::") and c.endswith("_KO_count")]
    paths = [c for c in numeric if c.startswith(("KEGG_path::", "HADEG_path::"))]
    broad = [c for c in numeric if c.endswith("_KO_count") or c.startswith(("KEGG_path::", "HADEG_path::"))]
    all_assoc = []
    for tr in TREATMENTS:
        a = rank_associations(integrated, data[data.treatment == tr][["sample", "success"]], broad, "functional")
        if not a.empty:
            a["treatment"] = tr
            all_assoc.append(a)
    functional = pd.concat(all_assoc, ignore_index=True) if all_assoc else pd.DataFrame()
    if not functional.empty:
        functional["q_bh"] = adjust(functional, "p_value", "treatment")
    functional.to_csv(TABLES / "functional_threshold_associations.csv", index=False)
    pathway_assoc = functional[functional.feature.isin(paths)].copy()
    pathway_assoc.to_csv(TABLES / "pathway_threshold_associations.csv", index=False)
    class_assoc = functional[functional.feature.isin(classes)].copy()
    class_assoc.to_csv(TABLES / "biorempp_class_threshold_associations.csv", index=False)

    wide = data.pivot(index="sample", columns="treatment", values="dcpip")
    wide["PL_mean"] = wide[["PL1", "PL2"]].mean(axis=1, skipna=True)
    wide["PP_mean"] = wide[["PP1", "PP2"]].mean(axis=1, skipna=True)
    wide["PL_mean_success"] = (wide.PL_mean > CUTOFF).astype(int)
    wide["PP_mean_success"] = (wide.PP_mean > CUTOFF).astype(int)
    means = wide.reset_index()
    means.to_csv(TABLES / "oil_mean_threshold_labels.csv", index=False)

    uc82 = uc82.merge(means[["sample", "PL_mean_success", "PP_mean_success"]], on="sample", how="inner")
    uc82_long = uc82.melt(id_vars=["sample", "compoundclass", "uc82_completeness_pct"],
                          value_vars=["PL_mean_success", "PP_mean_success"], var_name="outcome", value_name="success")
    uc82_rows = []
    for (cls, outcome), g in uc82_long.groupby(["compoundclass", "outcome"]):
        yes, no = g.loc[g.success == 1, "uc82_completeness_pct"], g.loc[g.success == 0, "uc82_completeness_pct"]
        p = stats.mannwhitneyu(yes, no, method="auto").pvalue if min(len(yes), len(no)) >= 3 else np.nan
        uc82_rows.append({"compoundclass": cls, "outcome": outcome, "n_above": len(yes), "n_at_or_below": len(no),
                          "median_above": yes.median(), "median_at_or_below": no.median(), "p_value": p})
    uc82_assoc = pd.DataFrame(uc82_rows)
    uc82_assoc["q_bh"] = adjust(uc82_assoc, "p_value", "outcome")
    uc82_assoc.to_csv(TABLES / "uc82_threshold_associations.csv", index=False)

    uc83 = uc83.merge(means[["sample", "PL_mean_success", "PP_mean_success"]], on="sample", how="inner")
    uc83_long = uc83.melt(id_vars=["sample", "compoundclass", "compoundname", "uc83_completeness_pct"],
                          value_vars=["PL_mean_success", "PP_mean_success"], var_name="outcome", value_name="success")
    uc83_rows = []
    for (cls, compound, outcome), g in uc83_long.groupby(["compoundclass", "compoundname", "outcome"]):
        yes, no = g.loc[g.success == 1, "uc83_completeness_pct"], g.loc[g.success == 0, "uc83_completeness_pct"]
        if min(len(yes), len(no)) < 3:
            continue
        test = stats.mannwhitneyu(yes, no, method="auto")
        auc = test.statistic/(len(yes)*len(no))
        uc83_rows.append({"compoundclass": cls, "compoundname": compound, "outcome": outcome,
                          "n_above": len(yes), "n_at_or_below": len(no), "median_above": yes.median(),
                          "median_at_or_below": no.median(), "rank_biserial": 2*auc-1, "p_value": test.pvalue})
    uc83_assoc = pd.DataFrame(uc83_rows)
    uc83_assoc["q_bh"] = adjust(uc83_assoc, "p_value", "outcome")
    uc83_assoc.to_csv(TABLES / "uc83_threshold_associations.csv", index=False)

    # KO presence compared with the binary response using Fisher exact tests.
    ko_cols = [c for c in integrated if KO_RE.search(c)]
    lookup = integrated.set_index("sample")
    ko_rows = []
    for tr in TREATMENTS:
        part = data[data.treatment == tr].set_index("sample")
        for feature in ko_cols:
            present = lookup.loc[part.index, feature].fillna(0).astype(int).to_numpy()
            y = part.success.to_numpy(int)
            a, b = int(((present == 1)&(y == 1)).sum()), int(((present == 1)&(y == 0)).sum())
            c, d = int(((present == 0)&(y == 1)).sum()), int(((present == 0)&(y == 0)).sum())
            if min(a+b, c+d) < 3 or min(a+c, b+d) < 2:
                continue
            p = stats.fisher_exact([[a,b],[c,d]]).pvalue
            odds = ((a+.5)*(d+.5))/((b+.5)*(c+.5))
            ko_rows.append({"feature": feature, "ko": feature.rsplit("::",1)[-1], "database": feature.split("::",1)[0],
                            "treatment": tr, "success_present": a, "failure_present": b,
                            "success_absent": c, "failure_absent": d, "odds_ratio": odds, "p_value": p})
    ko_assoc = pd.DataFrame(ko_rows)
    if not ko_assoc.empty:
        ko_assoc["q_bh"] = adjust(ko_assoc, "p_value", "treatment")
    ko_assoc.to_csv(TABLES / "ko_fisher_threshold_associations.csv", index=False)

    # Repeated stratified CV with regularization; isolates remain the independent units.
    cv_rows, coef_rows = [], []
    cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=5, random_state=SEED)
    ko_features = ko_cols
    feature_sets = {"richness": ["total_ko_count"], "functional_counts": broad, "annotated_KOs": ko_features}
    for tr in TREATMENTS:
        part = data[data.treatment == tr]
        y = part.success.to_numpy(int)
        for set_name, cols in feature_sets.items():
            cols = [c for c in cols if c in part and part[c].nunique() > 1]
            x = part[cols].fillna(0).to_numpy(float)
            for fold, (train, test) in enumerate(cv.split(x, y)):
                model = make_pipeline(StandardScaler(), LogisticRegression(C=.2, solver="liblinear", max_iter=500, random_state=SEED))
                model.fit(x[train], y[train])
                prob = model.predict_proba(x[test])[:,1]
                cv_rows.append({"treatment": tr, "feature_set": set_name, "fold": fold,
                                "roc_auc": roc_auc_score(y[test], prob) if len(np.unique(y[test])) == 2 else np.nan,
                                "balanced_accuracy": balanced_accuracy_score(y[test], prob >= .5)})
                if set_name == "annotated_KOs":
                    coef_rows.extend({"treatment": tr, "fold": fold, "feature": f, "coefficient": float(v)}
                                     for f, v in zip(cols, model[-1].coef_[0]))
    cv_df, coef_df = pd.DataFrame(cv_rows), pd.DataFrame(coef_rows)
    cv_df.to_csv(TABLES / "binary_cv_metrics.csv", index=False)
    coef_df.to_csv(TABLES / "binary_ko_coefficients_by_fold.csv", index=False)
    coef_summary = coef_df.groupby(["treatment","feature"]).agg(
        median_coefficient=("coefficient","median"),
        sign_stability=("coefficient",lambda x:max((x>0).mean(),(x<0).mean()))).reset_index()
    coef_summary.to_csv(TABLES / "binary_ko_coefficient_stability.csv", index=False)

    tax_rows = []
    for (tr, genus), g in data.groupby(["treatment","genus"]):
        if len(g) >= 5:
            k,n=int(g.success.sum()),len(g)
            lo,hi=wilson(k,n)
            tax_rows.append({"treatment":tr,"genus":genus,"n":n,"above":k,"rate":k/n,"wilson_low":lo,"wilson_high":hi})
    tax = pd.DataFrame(tax_rows)
    tax.to_csv(TABLES / "taxon_threshold_rates.csv", index=False)

    # Logistic leave-one-isolate-out sensitivity for total KO richness.
    loo_rows=[]
    for tr,g in data.groupby("treatment",sort=False):
        g=g.reset_index(drop=True)
        for i,sample in enumerate(g["sample"]):
            keep=np.arange(len(g))!=i
            model=make_pipeline(StandardScaler(),LogisticRegression(C=.2,solver="liblinear",max_iter=500,random_state=SEED))
            model.fit(g.loc[keep,["total_ko_count"]],g.loc[keep,"success"])
            loo_rows.append({"treatment":tr,"excluded_sample":sample,"coefficient":float(model[-1].coef_[0,0])})
    loo=pd.DataFrame(loo_rows)
    loo.to_csv(TABLES / "total_ko_logistic_leave_one_out.csv",index=False)

    # PCoA on Jaccard distances of annotated KO presence profiles.
    matrix=integrated.set_index("sample")[ko_cols].fillna(0).to_numpy(float)
    dist=squareform(pdist(matrix,metric="jaccard"))
    center=np.eye(len(dist))-np.ones_like(dist)/len(dist)
    gram=-.5*center@(dist**2)@center
    vals,vecs=np.linalg.eigh(gram); order=np.argsort(vals)[::-1]
    coords=vecs[:,order[:2]]*np.sqrt(np.maximum(vals[order[:2]],0))
    pcoa=pd.DataFrame({"sample":integrated["sample"],"PCoA1":coords[:,0],"PCoA2":coords[:,1]}).merge(
        integrated[["sample","genus"]],on="sample").merge(means[["sample","PL_mean_success","PP_mean_success"]],on="sample")
    pcoa.to_csv(TABLES / "binary_threshold_pcoa.csv",index=False)

    sns.set_theme(style="whitegrid",context="notebook")
    # 01: continuous values with the binary threshold overlaid.
    fig,axs=plt.subplots(2,2,figsize=(12,9),constrained_layout=True)
    for ax,tr in zip(axs.flat,TREATMENTS):
        g=data[data.treatment==tr]
        ax.scatter(g.total_ko_count,g.dcpip,c=np.where(g.success==1,"#16816e","#c97862"),alpha=.82)
        ax.axhline(CUTOFF,color="#333",ls="--")
        ax.set(title=f"{tr} (n={len(g)})",xlabel="KOs distintos (BioRemPP)",ylabel="DCPIP médio (%)")
    fig.suptitle("Classificação binária: resposta acima de 50%")
    fig.savefig(FIGURES/"01_cutoff_scatter.png",dpi=170);plt.close(fig)

    # 02: success frequencies and Wilson intervals.
    fig,ax=plt.subplots(figsize=(8,5),constrained_layout=True)
    ax.bar(rates.treatment,rates.rate,color="#16816e")
    ax.errorbar(rates.treatment,rates.rate,yerr=[rates.rate-rates.wilson_low,rates.wilson_high-rates.rate],fmt="none",ecolor="#222",capsize=4)
    for r in rates.itertuples(): ax.text(r.treatment,r.rate+.03,f"{r.above_50}/{r.n}",ha="center",fontsize=9)
    ax.set_ylim(0,1.08);ax.set_ylabel("Proporção DCPIP > 50% (IC Wilson 95%)");ax.set_title("Taxa de resposta acima do cutoff")
    fig.savefig(FIGURES/"02_success_rates.png",dpi=170);plt.close(fig)

    # 03: repeated-measures GEE probability curves.
    fig,ax=plt.subplots(figsize=(8,5),constrained_layout=True)
    for tr,g in predicted.groupby("treatment"): ax.plot(g.total_ko_count,g.probability,label=tr,lw=2)
    ax.axhline(.5,color="#555",ls="--");ax.set_ylim(0,1)
    ax.set(xlabel="KOs distintos",ylabel="Probabilidade estimada de DCPIP > 50%",title="GEE binomial: tratamento × riqueza KO")
    ax.legend(ncol=2,frameon=False);fig.savefig(FIGURES/"03_gee_interaction.png",dpi=170);plt.close(fig)

    def association_panels(frame:pd.DataFrame,filename:str,title:str,limit:int=16):
        fig,axs=plt.subplots(2,2,figsize=(13,9),constrained_layout=True)
        for ax,tr in zip(axs.flat,TREATMENTS):
            forest(ax,frame[frame.treatment==tr] if not frame.empty else pd.DataFrame(),f"{title}: {tr}",limit)
        fig.suptitle(title);fig.savefig(FIGURES/filename,dpi=170);plt.close(fig)
    association_panels(functional,"04_functional_signatures.png","Features funcionais por status do cutoff")
    association_panels(pathway_assoc,"05_pathway_associations.png","Vias KEGG/HADEG vs DCPIP > 50%",12)
    association_panels(class_assoc,"06_biorempp_compoundclass.png","Classes BioRemPP vs DCPIP > 50%",8)

    # 07: UC-8.2 scores against petroleum-class threshold labels.
    fig,axs=plt.subplots(1,2,figsize=(12,5),constrained_layout=True)
    for ax,outcome in zip(axs,["PL_mean_success","PP_mean_success"]):
        plot=uc82.melt(id_vars=["sample","compoundclass","uc82_completeness_pct"],value_vars=[outcome],var_name="oil",value_name="success")
        sns.boxplot(data=plot,x="compoundclass",y="uc82_completeness_pct",hue="success",ax=ax,palette={0:"#c97862",1:"#16816e"})
        ax.set(title=outcome.replace("_mean_success"," > 50%"),xlabel="Classe",ylabel="Completude UC-8.2 (%)")
        ax.legend(title="Acima do cutoff",labels=["Não","Sim"],frameon=False)
    fig.savefig(FIGURES/"07_uc82_cutoff.png",dpi=170);plt.close(fig)

    def uc83_plot(cls:str,filename:str,title:str):
        fig,axs=plt.subplots(1,2,figsize=(13,7),constrained_layout=True)
        for ax,outcome in zip(axs,["PL_mean_success","PP_mean_success"]):
            f=uc83_assoc[(uc83_assoc.compoundclass==cls)&(uc83_assoc.outcome==outcome)]
            f=f.loc[f.rank_biserial.abs().sort_values(ascending=False).head(15).index].sort_values("rank_biserial")
            ax.barh(np.arange(len(f)),f.rank_biserial,color=np.where(f.q_bh<.05,"#16816e","#97a19e"))
            ax.set_yticks(np.arange(len(f)),f.compoundname,fontsize=7);ax.axvline(0,color="#555")
            ax.set(title=outcome.replace("_mean_success"," > 50%"),xlabel="Rank-biserial")
        fig.suptitle(title);fig.savefig(FIGURES/filename,dpi=170);plt.close(fig)
    uc83_plot("Aliphatic","08_uc83_aliphatic.png","UC-8.3 Aliphatic vs status do cutoff")
    uc83_plot("Polyaromatic","09_uc83_polyaromatic.png","UC-8.3 Polyaromatic vs status do cutoff")

    # 10: KO presence-absence Fisher results.
    fig,axs=plt.subplots(2,2,figsize=(13,9),constrained_layout=True)
    for ax,tr in zip(axs.flat,TREATMENTS):
        f=ko_assoc[ko_assoc.treatment==tr].sort_values("q_bh").head(18).sort_values("odds_ratio")
        colors=f.database.map({"BioRemPP":"#16816e","KEGG":"#3d77aa","HADEG":"#bf7950"})
        ax.scatter(f.odds_ratio.clip(upper=30),np.arange(len(f)),c=colors,s=35)
        ax.set_xscale("log");ax.axvline(1,color="#555",ls="--");ax.set_yticks(np.arange(len(f)),f.ko,fontsize=7)
        ax.set(title=tr,xlabel="Odds ratio (Fisher; correção 0,5)")
    fig.suptitle("KOs associados ao status DCPIP > 50%")
    fig.savefig(FIGURES/"10_ko_presence_associations.png",dpi=170);plt.close(fig)

    # 11: broad source-level distribution of functional rank effects.
    fig,ax=plt.subplots(figsize=(10,6),constrained_layout=True)
    if not functional.empty:
        functional["source"]=functional.feature.str.extract(r"^([^:]+)::",expand=False).fillna("Other")
        sns.stripplot(data=functional,x="source",y="rank_biserial",hue="treatment",dodge=True,alpha=.65,ax=ax)
    ax.axhline(0,color="#555");ax.set(xlabel="Banco/categoria",ylabel="Rank-biserial",title="Assinaturas por fonte funcional")
    fig.savefig(FIGURES/"11_annotation_source_enrichment.png",dpi=170);plt.close(fig)

    # 12: cross-validated classification performance.
    fig,axs=plt.subplots(1,2,figsize=(13,5),constrained_layout=True)
    for ax,metric in zip(axs,["roc_auc","balanced_accuracy"]):
        sns.boxplot(data=cv_df,x="feature_set",y=metric,hue="treatment",ax=ax)
        ax.axhline(.5,color="#555",ls="--");ax.set_title(metric.replace("_"," "));ax.tick_params(axis="x",rotation=12)
    fig.suptitle("Classificação regularizada em validação cruzada repetida")
    fig.savefig(FIGURES/"12_cv_performance.png",dpi=170);plt.close(fig)

    # 13: stability of KO coefficient signs over CV folds.
    fig,axs=plt.subplots(2,2,figsize=(13,9),constrained_layout=True)
    for ax,tr in zip(axs.flat,TREATMENTS):
        f=coef_summary[coef_summary.treatment==tr].copy()
        f=f.loc[f.median_coefficient.abs().sort_values(ascending=False).head(15).index].sort_values("median_coefficient")
        ax.barh(np.arange(len(f)),f.median_coefficient,color=np.where(f.sign_stability>=.8,"#16816e","#97a19e"))
        ax.set_yticks(np.arange(len(f)),f.feature.str.rsplit("::",n=1).str[-1],fontsize=7)
        ax.axvline(0,color="#555");ax.set(title=tr,xlabel="Coeficiente padronizado mediano")
    fig.suptitle("Estabilidade dos coeficientes KO entre folds")
    fig.savefig(FIGURES/"13_ko_coefficient_stability.png",dpi=170);plt.close(fig)

    # 14: taxonomy-stratified success rates.
    fig,axs=plt.subplots(2,2,figsize=(13,9),constrained_layout=True)
    for ax,tr in zip(axs.flat,TREATMENTS):
        f=tax[tax.treatment==tr].sort_values("rate");y=np.arange(len(f))
        ax.errorbar(f.rate,y,xerr=[f.rate-f.wilson_low,f.wilson_high-f.rate],fmt="o",color="#16816e",capsize=3)
        ax.set_yticks(y,[f"{r.genus} (n={r.n})" for r in f.itertuples()],fontsize=8);ax.set_xlim(0,1)
        ax.set(title=tr,xlabel="Proporção > 50% (IC Wilson)")
    fig.suptitle("Sensibilidade taxonômica; gêneros com n ≥ 5")
    fig.savefig(FIGURES/"14_taxon_sensitivity.png",dpi=170);plt.close(fig)

    # 15: PCoA profiles colored by PL/PP oil-mean status.
    fig,axs=plt.subplots(1,2,figsize=(12,5),constrained_layout=True)
    for ax,outcome,label in zip(axs,["PL_mean_success","PP_mean_success"],["PL_mean > 50%","PP_mean > 50%"]):
        sns.scatterplot(data=pcoa,x="PCoA1",y="PCoA2",hue=outcome,style="genus",s=65,alpha=.8,ax=ax,
                        palette={0:"#c97862",1:"#16816e"},legend=False)
        ax.set_title(label)
    fig.suptitle("PCoA Jaccard de KOs, colorida pelo status do cutoff")
    fig.savefig(FIGURES/"15_functional_pcoa_cutoff.png",dpi=170);plt.close(fig)

    # LOO diagnostics are retained as a table alongside the 15 requested figures.
    rate_text="; ".join(f"{r.treatment}: {r.above_50}/{r.n} ({r.rate:.1%})" for r in rates.itertuples())
    pp2=total[total.treatment=="PP2"].iloc[0]
    sig_fun=int((functional.q_bh<.05).sum()) if not functional.empty else 0
    sig_path=int((pathway_assoc.q_bh<.05).sum()) if not pathway_assoc.empty else 0
    sig_class=int((class_assoc.q_bh<.05).sum()) if not class_assoc.empty else 0
    sig_ko=int((ko_assoc.q_bh<.05).sum()) if not ko_assoc.empty else 0
    report=[
        "# Resultados com cutoff binário de DCPIP — extended_v3","",
        "## Definição do desfecho","",
        "DCPIP > 50% foi definido como resposta acima do cutoff. Valores <=50%, inclusive exatamente 50%, formam o grupo comparador; não foram descartados. O cutoff é operacional e não foi validado como limiar de degradação química. DCPIP é indicador redox, não medição direta de desaparecimento de hidrocarbonetos.",
        "A unidade é a média por isolado e tratamento, não a réplica individual. Para UC-8.2/8.3, o status é calculado separadamente para PL_mean e PP_mean, usando a média disponível dos tratamentos do tipo de óleo. Ausências continuam ausências.","",
        f"Taxas acima de 50%: {rate_text}. PL2 possui apenas {int(rates.loc[rates.treatment=='PL2','at_or_below_50'].iloc[0])} isolados <=50%, portanto seus contrastes binários são especialmente frágeis.","",
        "## Síntese","",
        f"Para a riqueza total de KOs em PP2, OR por DP={pp2.or_per_sd:.2f} (IC95% {pp2.ci_low:.2f}–{pp2.ci_high:.2f}; p={pp2.p_value:.3f}; q={pp2.q_bh:.3f}). Esta estimativa depende da classificação 50% e não substitui a análise contínua.",
        f"Após BH, foram observadas {sig_fun} associações feature-tratamento, {sig_path} associações de vias, {sig_class} associações de classes BioRemPP e {sig_ko} associações KO-tratamento com q<0,05. Resultado nulo não demonstra ausência de associação; n e desequilíbrio entre classes limitam a potência.",
        "Compostos UC-8.3 e classes UC-8.2 foram relacionados aos status baseados nas médias PL/PP. Os scores compartilham KOs e são evidência anotacional, não confirmação experimental independente.","",
        "## Figuras (15)","",
        "1. 01_cutoff_scatter.png: valores contínuos, separação >50% e linha de corte por tratamento.",
        "2. 02_success_rates.png: proporções acima do limite e intervalos Wilson.",
        "3. 03_gee_interaction.png: probabilidades GEE para status binário em função da riqueza KO e tratamento.",
        "4. 04_functional_signatures.png: diferenças rank-biserial de contagens funcionais entre status.",
        "5. 05_pathway_associations.png: comparações de vias KEGG/HADEG, com q-values.",
        "6. 06_biorempp_compoundclass.png: contagens KO por classe BioRemPP e status.",
        "7. 07_uc82_cutoff.png: completude UC-8.2 por classe e status de PL_mean/PP_mean.",
        "8. 08_uc83_aliphatic.png: compostos Aliphatic UC-8.3 com maiores diferenças rank-biserial.",
        "9. 09_uc83_polyaromatic.png: compostos Polyaromatic UC-8.3 com maiores diferenças.",
        "10. 10_ko_presence_associations.png: odds ratios de Fisher para KOs por tratamento.",
        "11. 11_annotation_source_enrichment.png: distribuição de efeitos por banco de anotação.",
        "12. 12_cv_performance.png: ROC-AUC e balanced accuracy em validação cruzada repetida.",
        "13. 13_ko_coefficient_stability.png: coeficientes regularizados e estabilidade entre folds.",
        "14. 14_taxon_sensitivity.png: taxas por gênero, somente n>=5.",
        "15. 15_functional_pcoa_cutoff.png: ordenação Jaccard dos perfis KO, colorida pelo status PL/PP.","",
        "## Sensibilidade e limites","",
        "A análise leave-one-isolate-out da regressão logística de riqueza KO foi salva em total_ko_logistic_leave_one_out.csv. Nenhum isolado foi removido da análise principal. A dicotomização perde a distância entre valores (por exemplo, 49% e 10% ficam na mesma classe) e pode tornar a inferência instável quando há poucos resultados <=50%. Os resultados contínuos de extended e extended_v2 devem ser considerados em conjunto.",
        "As predições são exploratórias, com validação cruzada em n pequeno e features correlacionadas. Não há controle disponível para qualidade/tamanho do genoma, biomassa ou lote. Confirmar degradação requer repetição independente e medida química direta.","",
        "## Reprodução","",
        "Execute primeiro explore_functional_dcpip_hypotheses.py e depois analyze_dcpip_cutoff_extended_v3.py. O script lê tabelas da análise extended e cria tabelas, relatório e exatamente 15 figuras em results/extended_v3, sem substituir análises anteriores."
    ]
    (REPORTS/"dcpip_cutoff_extended_v3_report.md").write_text("\n".join(report)+"\n",encoding="utf-8")

    validation={"cutoff":CUTOFF,"rule":">50% success; <=50% comparator","observations":int(len(data)),
                "isolates":int(data["sample"].nunique()),
                "n_by_treatment":{str(k):int(v) for k,v in data.groupby("treatment").size().items()},
                "successes_by_treatment":{str(k):int(v) for k,v in data.groupby("treatment").success.sum().items()},
                "missing_values_imputed":False,"figures":len(list(FIGURES.glob("*.png"))),
                "tables":len(list(TABLES.glob("*.csv"))),"passed":len(list(FIGURES.glob("*.png")))==15 and len(data)==201}
    (REPORTS/"extended_v3_validation.json").write_text(json.dumps(validation,indent=2),encoding="utf-8")
    print(json.dumps(validation,indent=2))


if __name__=="__main__":
    main()
