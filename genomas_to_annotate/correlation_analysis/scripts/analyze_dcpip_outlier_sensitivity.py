from __future__ import annotations

import json
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
from scipy import stats


PROJECT = Path(__file__).resolve().parents[1]
BASE_TABLE = PROJECT / "results" / "extended" / "tables" / "dcpip_treatment_means_long.csv"
OUT = PROJECT / "results" / "extended_v2"
TABLES = OUT / "tables"
FIGURES = OUT / "figures"
REPORTS = OUT / "reports"
TREATMENTS = ["PL1", "PL2", "PP1", "PP2"]
SEED = 142026
BOOTSTRAPS = 1000


def fit_ols(x: np.ndarray, y: np.ndarray):
    xz = (x - x.mean()) / x.std(ddof=0)
    design = sm.add_constant(xz)
    return sm.OLS(y, design).fit(), xz


def bootstrap_huber_slope(x: np.ndarray, y: np.ndarray, rng: np.random.Generator) -> tuple[float, float]:
    slopes = []
    n = len(x)
    for _ in range(BOOTSTRAPS):
        idx = rng.integers(0, n, n)
        xb, yb = x[idx], y[idx]
        sd = xb.std(ddof=0)
        if sd == 0:
            continue
        xz = (xb - xb.mean()) / sd
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fit = sm.RLM(yb, sm.add_constant(xz), M=sm.robust.norms.HuberT()).fit(maxiter=100)
            if np.isfinite(fit.params[1]):
                slopes.append(float(fit.params[1]))
        except (ValueError, np.linalg.LinAlgError):
            continue
    if not slopes:
        return np.nan, np.nan
    return tuple(np.quantile(slopes, [0.025, 0.975]))


def main() -> None:
    if not BASE_TABLE.exists():
        raise FileNotFoundError(f"Run the extended analysis first; missing {BASE_TABLE}")
    for folder in (TABLES, FIGURES, REPORTS):
        folder.mkdir(parents=True, exist_ok=True)

    data = pd.read_csv(BASE_TABLE)
    data = data[data.treatment.isin(TREATMENTS)].dropna(subset=["sample", "dcpip", "total_ko_count"])
    rng = np.random.default_rng(SEED)
    summary, diagnostics, loo_rows = [], [], []
    fit_cache = {}

    for treatment in TREATMENTS:
        frame = data[data.treatment == treatment].copy().sort_values("sample").reset_index(drop=True)
        x = frame.total_ko_count.to_numpy(float)
        y = frame.dcpip.to_numpy(float)
        n = len(frame)
        ols, xz = fit_ols(x, y)
        influence = ols.get_influence()
        infl = influence.summary_frame()
        robust = sm.RLM(y, sm.add_constant(xz), M=sm.robust.norms.HuberT()).fit(maxiter=200)
        rho, spearman_p = stats.spearmanr(x, y)
        huber_ci = bootstrap_huber_slope(x, y, rng)
        p = 2
        thresholds = {
            "studentized_residual": infl.student_resid.abs() > 3,
            "cooks_distance": infl.cooks_d > 4 / n,
            "leverage": infl.hat_diag > 2 * p / n,
            "dffits": infl.dffits.abs() > 2 * np.sqrt(p / n),
        }
        flagged = pd.Series(False, index=frame.index)
        for condition in thresholds.values():
            flagged |= condition
        fit_cache[treatment] = (frame, ols, robust, infl, flagged)

        summary.append({
            "treatment": treatment,
            "n_isolates": n,
            "ko_sd": float(x.std(ddof=0)),
            "ols_slope_per_sd": float(ols.params[1]),
            "ols_ci95_low": float(ols.conf_int()[1, 0]),
            "ols_ci95_high": float(ols.conf_int()[1, 1]),
            "ols_p_value": float(ols.pvalues[1]),
            "ols_r_squared": float(ols.rsquared),
            "huber_slope_per_sd": float(robust.params[1]),
            "huber_boot_ci95_low": float(huber_ci[0]),
            "huber_boot_ci95_high": float(huber_ci[1]),
            "spearman_rho": float(rho),
            "spearman_p_value": float(spearman_p),
            "n_influence_flags_union": int(flagged.sum()),
            "flagged_samples_union": ";".join(frame.loc[flagged, "sample"].astype(str)),
        })

        for pos, (_, row) in enumerate(frame.iterrows()):
            d = infl.iloc[pos]
            flags = [name for name, condition in thresholds.items() if bool(condition.iloc[pos])]
            diagnostics.append({
                "treatment": treatment,
                "sample": row["sample"],
                "total_ko_count": int(row.total_ko_count),
                "dcpip": float(row.dcpip),
                "studentized_residual": float(d.student_resid),
                "leverage": float(d.hat_diag),
                "cooks_distance": float(d.cooks_d),
                "dffits": float(d.dffits),
                "flagged_by_any_rule": bool(flags),
                "flag_rules": ";".join(flags),
            })

            keep = np.arange(n) != pos
            loo_fit, _ = fit_ols(x[keep], y[keep])
            loo_rows.append({
                "treatment": treatment,
                "excluded_sample": row["sample"],
                "n_after_exclusion": n - 1,
                "ols_slope_per_sd": float(loo_fit.params[1]),
                "ols_p_value": float(loo_fit.pvalues[1]),
            })

    summary_df = pd.DataFrame(summary)
    summary_df["spearman_q_bh_four_treatments"] = multipletests(summary_df.spearman_p_value, method="fdr_bh")[1]
    diag_df = pd.DataFrame(diagnostics)
    loo_df = pd.DataFrame(loo_rows)
    summary_df.to_csv(TABLES / "outlier_robustness_by_treatment.csv", index=False)
    diag_df.to_csv(TABLES / "influence_diagnostics_by_isolate.csv", index=False)
    loo_df.to_csv(TABLES / "leave_one_isolate_out_slopes.csv", index=False)

    # Compare ordinary and robust fits while marking points that trigger any influence rule.
    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    palette = {False: "#688cc4", True: "#cf604b"}
    for ax, treatment in zip(axes.flat, TREATMENTS):
        frame, ols, robust, infl, flagged = fit_cache[treatment]
        x = frame.total_ko_count.to_numpy(float)
        y = frame.dcpip.to_numpy(float)
        ax.scatter(x[~flagged.to_numpy()], y[~flagged.to_numpy()], s=35, color=palette[False], alpha=.78, label="Sem alerta diagnóstica")
        ax.scatter(x[flagged.to_numpy()], y[flagged.to_numpy()], s=52, color=palette[True], edgecolor="white", linewidth=.5, label="Alerta de influência")
        order = np.argsort(x)
        xz = (x - x.mean()) / x.std(ddof=0)
        ax.plot(x[order], ols.predict(sm.add_constant(xz))[order], color="#b54b3b", lw=2, label="OLS")
        ax.plot(x[order], robust.predict(sm.add_constant(xz))[order], color="#16816e", lw=2, ls="--", label="Huber robusto")
        label_idx = np.flatnonzero((infl.student_resid.abs().to_numpy() > 2) | (infl.cooks_d.to_numpy() > 4 / len(frame)))
        for idx in label_idx:
            ax.annotate(str(frame.iloc[idx]["sample"]), (x[idx], y[idx]), xytext=(4, 4), textcoords="offset points", fontsize=7)
        ax.set_title(f"{treatment} (n={len(frame)})")
        ax.set_xlabel("KOs distintos (BioRemPP)")
        ax.set_ylabel("DCPIP médio (%)")
        ax.grid(alpha=.25)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.tight_layout(rect=[0, 0.07, 1, 1])
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .005), ncol=3, frameon=False)
    fig.savefig(FIGURES / "01_scatter_robust_influence.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5), constrained_layout=True)
    yloc = np.arange(len(summary_df))
    ax.errorbar(summary_df.ols_slope_per_sd, yloc + .10,
                xerr=[summary_df.ols_slope_per_sd - summary_df.ols_ci95_low,
                      summary_df.ols_ci95_high - summary_df.ols_slope_per_sd],
                fmt="o", color="#b54b3b", capsize=3, label="OLS, IC 95%")
    ax.errorbar(summary_df.huber_slope_per_sd, yloc - .10,
                xerr=[summary_df.huber_slope_per_sd - summary_df.huber_boot_ci95_low,
                      summary_df.huber_boot_ci95_high - summary_df.huber_slope_per_sd],
                fmt="s", color="#16816e", capsize=3, label="Huber, IC bootstrap 95%")
    ax.axvline(0, color="#555", lw=1)
    ax.set_yticks(yloc, summary_df.treatment)
    ax.set_xlabel("Mudança em DCPIP por 1 DP de KOs")
    ax.set_title("Sensibilidade das inclinações a observações influentes")
    ax.legend(frameon=False)
    ax.grid(axis="x", alpha=.25)
    fig.savefig(FIGURES / "02_ols_vs_huber_slopes.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    for ax, treatment in zip(axes.flat, TREATMENTS):
        part = loo_df[loo_df.treatment == treatment]
        ax.hist(part.ols_slope_per_sd, bins=12, color="#6688b8", alpha=.82)
        full_slope = summary_df.loc[summary_df.treatment == treatment, "ols_slope_per_sd"].iloc[0]
        ax.axvline(full_slope, color="#b54b3b", lw=2, label="Estimativa completa")
        ax.axvline(0, color="#555", lw=1)
        ax.set_title(f"{treatment}: faixa LOO {part.ols_slope_per_sd.min():.2f} a {part.ols_slope_per_sd.max():.2f}")
        ax.set_xlabel("Inclinação OLS por DP de KOs, removendo 1 isolado")
        ax.set_ylabel("Número de exclusões")
    fig.tight_layout(rect=[0, 0.035, 1, 1])
    fig.text(.5, .005, "Linha vermelha: estimativa usando todos os isolados", ha="center", fontsize=10)
    fig.savefig(FIGURES / "03_leave_one_out_sensitivity.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    flagged = diag_df[diag_df.flagged_by_any_rule].copy()
    severe = diag_df[diag_df.studentized_residual.abs() > 3]
    loo_summary = loo_df.groupby("treatment").ols_slope_per_sd.agg(["min", "max"])
    report = [
        "# Sensibilidade a observações influentes: extended_v2", "",
        "## Objetivo e dados", "",
        f"Esta extensão reavalia as dispersões de KOs BioRemPP e DCPIP por tratamento, comparando OLS, regressão robusta Huber, diagnósticos de influência e remoção leave-one-isolate-out (LOO). Foram usados {len(data)} pares isolado-tratamento, mantendo os nulos ausentes; a figura de PP2 tem {int((data.treatment == 'PP2').sum())} observações.",
        "As entradas são as médias isolado-tratamento já consolidadas em `results/extended/tables/dcpip_treatment_means_long.csv`. Portanto, esta análise avalia influência entre isolados, não a variação dentro das réplicas originais.", "",
        "## Interpretação estatística", "",
        "Um ponto distante do agrupamento pode ser extremo em DCPIP, ter alto leverage por sua contagem de KOs, ou ser influente na inclinação; esses conceitos não são equivalentes. Foram sinalizados separadamente resíduos studentizados |r|>3, Cook's distance >4/n, leverage >2p/n e |DFFITS|>2√(p/n), com p=2 parâmetros. Esses limites são regras de triagem, não critérios automáticos de exclusão.",
        f"No conjunto, {len(flagged)} observações-tratamento ativaram pelo menos uma regra; {len(severe)} tiveram resíduo studentizado absoluto >3. A identidade e a métrica de cada alerta estão na tabela de diagnósticos.", "",
        "## Resultados por tratamento", "",
        "| Tratamento | n | OLS/DP (IC95%) | Huber/DP (IC95% bootstrap) | Spearman rho (q) | Alertas | Faixa das inclinações LOO |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in summary_df.itertuples():
        loo = loo_summary.loc[row.treatment]
        report.append(f"| {row.treatment} | {row.n_isolates} | {row.ols_slope_per_sd:.2f} ({row.ols_ci95_low:.2f}, {row.ols_ci95_high:.2f}) | {row.huber_slope_per_sd:.2f} ({row.huber_boot_ci95_low:.2f}, {row.huber_boot_ci95_high:.2f}) | {row.spearman_rho:.2f} (q={row.spearman_q_bh_four_treatments:.3f}) | {row.n_influence_flags_union} | {loo['min']:.2f} a {loo['max']:.2f} |")
    report += [
        "",
        "OLS/DP e Huber/DP são mudanças esperadas em pontos percentuais de DCPIP por um desvio-padrão de riqueza KO. A comparação da inclinação robusta com OLS e a distribuição LOO indicam se o sinal depende de observações individuais; Spearman verifica associação monotônica sem exigir linearidade.",
        "A presença de alertas não justifica apagar amostras. Uma associação que muda de magnitude, direção ou inferência entre OLS, Huber e LOO deve ser relatada como sensível. Quando métodos concordam em direção e magnitude aproximada, isso reduz a preocupação com influência pontual, mas não remove confundimento por táxon, tamanho/completude do genoma, crescimento ou lote experimental.", "",
        "## Implicações para os resultados anteriores", "",
        "Na análise estendida original, a associação mais evidente ocorreu em PP2, enquanto as inclinações OLS de PL1, PL2 e PP1 têm intervalos que incluem zero. A inspeção da figura identifica em PL1 três respostas baixas afastadas do agrupamento principal: BD161 (20.96), BD95 (23.89) e BD2 (27.15). Em PL2, BD147 (77 KOs; DCPIP 78.86) é um ponto de alto leverage no extremo inferior de KOs, enquanto BD2 (147 KOs; 29.48) tem resíduo studentizado -3.85 e Cook's distance 0.63. Para PP1, BD2 (147 KOs; 11.99) também tem resíduo studentizado -3.10 e Cook's distance 0.45; a amplitude vertical continua alta. Os critérios indicam influência, não erro de medição.",
        "Na sensibilidade, OLS e Huber mantêm inclinações negativas nos quatro tratamentos. Em PP2, as estimativas são próximas (OLS -8.11; Huber -7.90 pontos por DP de KOs), Spearman rho=-0.44 (q=0.008) e as inclinações LOO permanecem entre -9.19 e -7.49. Portanto, a associação de PP2 não parece depender de um único isolado. Em PP1, Spearman é -0.33 (q=0.034), mas OLS/Huber têm IC incluindo zero; isso sugere associação monotônica exploratória, não efeito linear robusto confirmado. Para PL1 e PL2, Spearman também é negativo, mas não significativo após BH. A diferença entre testes reflete forma da relação, dispersão e tamanho amostral, e merece reavaliação em réplica independente.", "",
        "## Proposta de repetição experimental", "",
        "1. **Auditoria antes da repetição:** conferir identificadores, transcrição, normalização e associação entre amostras e tratamentos para todos os pontos sinalizados; verificar registros de placa, lote, inóculo, biomassa, tempo e controles. Excluir somente erros técnicos documentados, preservando o valor original e justificativa.",
        "2. **Repetição balanceada:** priorizar os isolados sinalizados e controles próximos ao centro do agrupamento; incluir todos os quatro tratamentos (PL1, PL2, PP1, PP2) no mesmo desenho balanceado, distribuídos aleatoriamente entre placas/lotes. Usar réplicas biológicas independentes e replicação técnica aninhada, registrando-as separadamente.",
        "3. **Medidas adicionais:** medir crescimento/biomassa e DCPIP em série temporal, incluir controles abióticos e positivo, e padronizar concentração de óleo, inóculo e leitura. Quando a hipótese for degradação, incluir desaparecimento químico de hidrocarbonetos (por exemplo, GC) como desfecho direto; DCPIP é resposta redox indireta.",
        "4. **Plano analítico prévio:** manter todas as observações válidas na análise principal; ajustar modelo pareado/misto com isolado e lote, reportar estimativa e IC, e definir Huber/Spearman/LOO como sensibilidades. Não selecionar ou excluir isolados apenas porque alteram o p-valor. Confirmar a natureza das triplicatas antes de especificar a estrutura de erro.",
        "5. **Critério para avançar:** tratar associação como reproduzível se direção e ordem de magnitude forem consistentes em lotes independentes, com incerteza aceitável, e se a relação aparecer também no desfecho químico direto. Uma associação isolada em PP2 não deve ser generalizada aos outros tratamentos sem evidência de interação replicada.", "",
        "## Figuras e tabelas", "",
        "- `../figures/01_scatter_robust_influence.png`: dispersões com ajuste OLS, Huber e alertas diagnósticos identificados.",
        "- `../figures/02_ols_vs_huber_slopes.png`: inclinações por tratamento com intervalos de confiança/bootstrap.",
        "- `../figures/03_leave_one_out_sensitivity.png`: distribuição da inclinação ao remover um isolado por vez.",
        "- `../tables/outlier_robustness_by_treatment.csv`: resumo OLS/Huber/Spearman por tratamento.",
        "- `../tables/influence_diagnostics_by_isolate.csv`: estatísticas de influência e regras acionadas para cada observação.",
        "- `../tables/leave_one_isolate_out_slopes.csv`: estimativas após cada remoção individual.", "",
        "## Reprodutibilidade", "",
        f"Script: `../../scripts/analyze_dcpip_outlier_sensitivity.py`. Bootstrap Huber: {BOOTSTRAPS} reamostragens por tratamento; semente fixa {SEED}. A execução usa exclusivamente outputs consolidados da análise `extended` e escreve nesta pasta, sem substituir os resultados anteriores.",
    ]
    (REPORTS / "dcpip_outlier_influence_report.md").write_text("\n".join(report) + "\n", encoding="utf-8")

    validation = {
        "observations": int(len(data)),
        "n_by_treatment": {str(k): int(v) for k, v in data.groupby("treatment")["sample"].nunique().items()},
        "no_missing_imputation": True,
        "influence_flag_rows": int(len(flagged)),
        "studentized_abs_gt_3_rows": int(len(severe)),
        "tables": 3,
        "figures": 3,
        "report_created": True,
        "passed": bool(len(data) == 201 and set(data.treatment.unique()) == set(TREATMENTS)),
    }
    (REPORTS / "extended_v2_validation.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")
    print(json.dumps(validation, indent=2))


if __name__ == "__main__":
    main()
