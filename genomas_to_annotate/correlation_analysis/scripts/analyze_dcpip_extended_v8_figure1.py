from __future__ import annotations

import re
import unicodedata
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
import pandas as pd
import seaborn as sns
from scipy.stats import spearmanr


PROJECT = Path(__file__).resolve().parents[1]
WORKBOOK = PROJECT / "new_data" / "DCPIP .xlsx"
BIOREMPP = PROJECT.parent / "cons_model" / "TABLE_RESULTS" / "BioRemPP_Results (9).csv"
OUT = PROJECT / "results" / "extended_v8"
TABLES, FIGURES, REPORTS = OUT / "tables", OUT / "figures", OUT / "reports"
TREATMENTS = ["PL1", "PL2", "PP1", "PP2"]
CLASSES = ["Aliphatic", "Aromatic", "Polyaromatic"]
FEATURES = [
    ("total_ko_count", "Total BioRemPP KOs"),
    ("Aliphatic_ko_count", "Aliphatic KOs"),
    ("Aromatic_ko_count", "Aromatic KOs"),
    ("Polyaromatic_ko_count", "Polyaromatic KOs"),
]
COLORS = {"PL1": "#3973ac", "PL2": "#d87938", "PP1": "#16816e", "PP2": "#c6535b"}
SHEETS = {"julia": "Júlia", "jose": "José"}
BLOCK_COLUMNS = {"julia": (1, 10, 19, 28), "jose": (1, 10)}


def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, sep=None, engine="python", encoding="utf-8-sig")


def normalize_text(value: object) -> str:
    text = "" if value is None else str(value).strip().casefold()
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def treatment_from_header(value: object) -> str | None:
    text = normalize_text(value)
    if "leve" in text:
        oil = "PL"
    elif "pesado" in text:
        oil = "PP"
    else:
        return None
    match = re.search(r"\b([12])\b", text)
    return f"{oil}{match.group(1)}" if match else None


def section_header(ws, row: int, column: int) -> str:
    for candidate in range(row - 1, max(0, row - 6), -1):
        value = ws.cell(candidate, column).value
        if treatment_from_header(value):
            return str(value).strip()
    return ""


def parse_sheet(ws, source_key: str) -> tuple[pd.DataFrame, dict[str, int], list[str]]:
    starts = BLOCK_COLUMNS[source_key]
    measurements: list[dict[str, object]] = []
    exclusions: Counter[str] = Counter()
    contexts: list[dict[str, object] | None] = [None] * len(starts)
    section = 0
    section_names: list[str] = []

    for row in range(1, ws.max_row + 1):
        for block_index, start in enumerate(starts):
            label = str(ws.cell(row, start).value or "").strip().casefold()
            if label == "controle":
                if block_index == 0:
                    section += 1
                    section_names.append(f"sheet_{source_key}_{section:02d}")
                    block_id = section_names[-1]
                else:
                    block_id = section_names[-1]
                title = section_header(ws, row, start)
                treatment = treatment_from_header(title)
                if treatment is None:
                    exclusions["unresolved_treatment_section"] += 1
                    contexts[block_index] = None
                else:
                    contexts[block_index] = {
                        "source_block": block_id,
                        "control_row": row,
                        "treatment": treatment,
                    }
                continue

            context = contexts[block_index]
            if context is None or row <= int(context["control_row"]):
                continue
            isolate = str(ws.cell(row, start).value or "").strip().upper()
            if not re.fullmatch(r"[A-Z0-9-]+", isolate) or isolate == "CONTROLE":
                continue

            for replicate in range(1, 4):
                value = ws.cell(row, start + 3 + replicate).value
                if value is None or (isinstance(value, str) and not value.strip()):
                    exclusions["blank"] += 1
                    continue
                if isinstance(value, str) and value.startswith("#"):
                    exclusions["cell_error"] += 1
                    continue
                try:
                    numeric = float(value)
                except (TypeError, ValueError):
                    exclusions["non_numeric"] += 1
                    continue
                if not np.isfinite(numeric):
                    exclusions["non_numeric"] += 1
                    continue
                if numeric <= 0:
                    exclusions["nonpositive"] += 1
                    continue
                measurements.append({
                    "source": source_key,
                    "source_sheet": ws.title,
                    "source_block": context["source_block"],
                    "isolate": isolate,
                    "treatment": context["treatment"],
                    "replicate": replicate,
                    "dcpip_pct": numeric,
                    "source_row": row,
                })
    return pd.DataFrame(measurements), dict(exclusions), section_names


def biorempp_features() -> tuple[pd.DataFrame, set[str]]:
    bio = read_csv(BIOREMPP)
    bio.columns = [str(column).strip().lower() for column in bio.columns]
    required = {"sample", "ko", "compoundclass"}
    missing = required - set(bio.columns)
    if missing:
        raise ValueError(f"BioRemPP table is missing columns: {sorted(missing)}")
    bio["sample"] = bio["sample"].astype(str).str.strip().str.upper()
    bio["ko"] = bio["ko"].astype(str).str.strip()
    bio["compoundclass"] = bio["compoundclass"].astype(str).str.strip()
    bio = bio[(bio["sample"] != "") & (bio["ko"] != "") & (bio["ko"].str.casefold() != "nan")]
    matched = bio[["sample", "ko"]].drop_duplicates()
    all_counts = matched.groupby("sample").size().rename("total_ko_count")
    features = all_counts.to_frame()
    for cls in CLASSES:
        rows = bio[bio["compoundclass"].str.casefold() == cls.casefold()][["sample", "ko"]].drop_duplicates()
        features[f"{cls}_ko_count"] = rows.groupby("sample").size()
    features = features.fillna(0).astype(int).reset_index().rename(columns={"sample": "isolate"})
    return features, set(features["isolate"])


def make_plot(points: pd.DataFrame, source: str) -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    fig, axes = plt.subplots(4, 4, figsize=(17, 14), constrained_layout=True, sharey="row")
    for row_idx, (feature, feature_label) in enumerate(FEATURES):
        for col_idx, treatment in enumerate(TREATMENTS):
            ax = axes[row_idx, col_idx]
            part = points[(points["feature"] == feature) & (points["treatment"] == treatment)]
            if len(part) >= 2 and part["ko_count"].nunique() > 1:
                sns.regplot(
                    data=part, x="ko_count", y="dcpip_mean_pct", ax=ax, ci=95,
                    scatter_kws={"s": 24, "alpha": 0.65, "color": COLORS[treatment]},
                    line_kws={"color": "#c6533b", "linewidth": 1.6},
                )
            elif not part.empty:
                ax.scatter(part["ko_count"], part["dcpip_mean_pct"], s=24, alpha=.65, color=COLORS[treatment])
            ax.set_title(f"{treatment} (n={len(part)}; isolados={part.isolate.nunique()})", fontsize=10)
            ax.set_xlabel("KOs distintos no BioRemPP")
            ax.set_ylabel("DCPIP médio das réplicas válidas (%)" if col_idx == 0 else "")
            if not part.empty:
                ax.text(.98, .03, f"blocos: {part.source_block.nunique()}", transform=ax.transAxes,
                        ha="right", va="bottom", fontsize=7, color="#555")
        axes[row_idx, 0].annotate(feature_label, xy=(-.48, .5), xycoords="axes fraction",
                                  rotation=90, ha="center", va="center", fontsize=10, fontweight="bold")
    label = "Júlia" if source == "julia" else "José"
    fig.suptitle(f"DCPIP e riqueza de KOs BioRemPP por classe — dados de {label}", fontsize=15)
    fig.savefig(FIGURES / f"01_{source}_dcpip_vs_biorempp_ko_counts.png", dpi=180)
    plt.close(fig)


def main() -> None:
    for directory in (TABLES, FIGURES, REPORTS):
        directory.mkdir(parents=True, exist_ok=True)
    workbook = openpyxl.load_workbook(WORKBOOK, data_only=True, read_only=False)
    feature_table, annotated_isolates = biorempp_features()
    all_measurements: list[pd.DataFrame] = []
    provenance: dict[str, dict[str, object]] = {}

    for source, sheet_name in SHEETS.items():
        if sheet_name not in workbook.sheetnames:
            raise ValueError(f"Workbook sheet not found: {sheet_name!r}")
        raw, exclusions, sections = parse_sheet(workbook[sheet_name], source)
        raw["ko_annotation_match"] = raw["isolate"].isin(annotated_isolates)
        parsed_measurements = len(raw)
        parsed_isolates = int(raw.isolate.nunique())
        unmatched_measurements = int((~raw["ko_annotation_match"]).sum())
        unmatched_isolates = sorted(raw.loc[~raw["ko_annotation_match"], "isolate"].unique().tolist())
        raw = raw[raw["ko_annotation_match"]].copy()
        raw.to_csv(TABLES / f"{source}_figure1_replicates_matched.csv", index=False)

        means = raw.groupby(
            ["source", "source_sheet", "source_block", "isolate", "treatment"], as_index=False
        ).agg(dcpip_mean_pct=("dcpip_pct", "mean"), valid_replicates=("dcpip_pct", "size"))
        points = means.merge(feature_table, on="isolate", how="inner", validate="many_to_one")
        long = points.melt(
            id_vars=["source", "source_sheet", "source_block", "isolate", "treatment",
                     "dcpip_mean_pct", "valid_replicates"],
            value_vars=[name for name, _ in FEATURES], var_name="feature", value_name="ko_count",
        )
        long["feature_label"] = long["feature"].map(dict(FEATURES))
        long.to_csv(TABLES / f"{source}_figure1_scatter_points.csv", index=False)
        make_plot(long, source)

        summary_rows = []
        for feature, feature_label in FEATURES:
            for treatment in TREATMENTS:
                subset = points[["isolate", "treatment", "dcpip_mean_pct", feature]].dropna()
                subset = subset[subset.treatment == treatment]
                rho, p_value = (spearmanr(subset[feature], subset.dcpip_mean_pct)
                                if len(subset) >= 3 and subset[feature].nunique() > 1 else (np.nan, np.nan))
                summary_rows.append({
                    "source": source, "treatment": treatment, "feature": feature,
                    "feature_label": feature_label, "n_isolate_block_observations": len(subset),
                    "n_unique_isolates": subset.isolate.nunique(),
                    "n_source_blocks": points.loc[points.treatment == treatment, "source_block"].nunique(),
                    "spearman_rho_descriptive": rho, "spearman_p_unadjusted_descriptive": p_value,
                })
        pd.DataFrame(summary_rows).to_csv(TABLES / f"{source}_figure1_summary.csv", index=False)
        all_measurements.append(raw)
        provenance[source] = {
            "sheet": sheet_name, "sections_detected": sections,
            "valid_measurements_before_annotation_match": parsed_measurements,
            "isolate_count_before_annotation_match": parsed_isolates,
            "unmatched_measurements": unmatched_measurements,
            "unmatched_isolate_codes": unmatched_isolates,
            "valid_measurements_after_bioremp_match": len(raw),
            "isolate_count_after_bioremp_match": int(raw.isolate.nunique()),
            "matched_isolate_codes": sorted(raw.isolate.unique().tolist()),
            "excluded_counts_before_annotation_match": exclusions,
        }

    combined = pd.concat(all_measurements, ignore_index=True)
    combined.to_csv(TABLES / "julia_jose_figure1_replicates_matched.csv", index=False)
    report = [
        "# Extended V8 — figura inicial DCPIP × BioRemPP",
        "",
        "## Escopo",
        "Foram geradas somente as figuras iniciais de dispersão, uma para a aba Júlia e outra para a aba José. Cada figura contém os quatro tratamentos (PL1, PL2, PP1, PP2) e quatro medidas de riqueza: KOs BioRemPP totais, Aliphatic, Aromatic e Polyaromatic.",
        "",
        "## Método de integração",
        "Os valores de DCPIP foram lidos diretamente das abas correspondentes de `DCPIP .xlsx`. Replicatas em branco, erro, não numéricas ou menores/iguais a zero foram excluídas. Para cada isolado, tratamento e bloco experimental, foi calculada a média aritmética das replicatas positivas disponíveis. Blocos distintos foram mantidos como observações separadas; a figura não os trata como novos isolados independentes.",
        "A contagem BioRemPP foi calculada como número de KOs distintos por isolado, usando a tabela `BioRemPP_Results (9).csv`. Contagens de classe são interseções do isolado e KO distinto com a classe BioRemPP exata. Isolados sem correspondência na tabela BioRemPP foram excluídos; ausência de KO de uma classe para um isolado anotado corresponde a contagem zero.",
        "",
        "## Figuras e tabelas",
        "- `figures/01_julia_dcpip_vs_biorempp_ko_counts.png`",
        "- `figures/01_jose_dcpip_vs_biorempp_ko_counts.png`",
        "- `tables/*_figure1_scatter_points.csv`: pontos por isolado, tratamento e bloco, incluindo as quatro contagens KO.",
        "- `tables/*_figure1_replicates_matched.csv`: medições de réplica válidas após correspondência BioRemPP.",
        "- `tables/*_figure1_summary.csv`: n, número de isolados e correlação de Spearman descritiva por painel. Os testes são não ajustados e exploratórios; pontos repetidos de blocos não constituem observações independentes.",
        "",
        "## Proveniência e cobertura",
        "",
        "| Fonte | Aba | Blocos detectados | Réplicas válidas na aba | Réplicas excluídas sem match | Réplicas com match | Isolados com match |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for source, details in provenance.items():
        report.append(
            f"| {source.title()} | `{details['sheet']}` | {len(details['sections_detected'])} | "
            f"{details['valid_measurements_before_annotation_match']} | {details['unmatched_measurements']} | "
            f"{details['valid_measurements_after_bioremp_match']} | {details['isolate_count_after_bioremp_match']} |"
        )
    report += [
        "",
        "Os intervalos sombreados das retas são IC de 95% do ajuste linear simples, apresentados para visualização e não como inferência confirmatória. A correlação de Spearman resume monotonicidade, mas os blocos repetidos podem incluir o mesmo isolado; resultados devem ser interpretados como triagem exploratória. DCPIP é indicador redox do ensaio e não demonstra, por si só, remoção química dos hidrocarbonetos.",
        "",
        "### Rastreabilidade",
        f"Planilha de origem: `{WORKBOOK.name}`. BioRemPP: `{BIOREMPP.name}`. O script registra contagens de valores excluídos por planilha e preserva bloco, linha, tratamento e réplica nos arquivos de dados.",
        "",
    ]
    (REPORTS / "extended_v8_figure1_report.md").write_text("\n".join(report), encoding="utf-8")
    print(f"Output: {OUT}")
    for source, details in provenance.items():
        print(f"{source}: {details['valid_measurements_after_bioremp_match']} measurements; "
              f"{details['isolate_count_after_bioremp_match']} isolates; "
              f"{len(details['sections_detected'])} blocks; exclusions={details['excluded_counts_before_annotation_match']}")


if __name__ == "__main__":
    main()
