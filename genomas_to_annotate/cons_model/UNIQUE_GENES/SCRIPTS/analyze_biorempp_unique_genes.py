#!/usr/bin/env python3
"""BioRemPP-only unique KO/gene and UpSet analysis for selected isolates."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import pandas as pd


DEFAULT_SAMPLES = ["BD54", "BD117", "E7", "BD161", "BD120", "BD2", "BD141"]
TARGET_GROUPS = {
    "Aliphatic": ["Aliphatic"],
    "Aromatic": ["Aromatic"],
    "Polyaromatic": ["Polyaromatic"],
    "Aromatic_All": ["Aromatic", "Polyaromatic"],
}


def parse_args() -> argparse.Namespace:
    script_path = Path(__file__).resolve()
    cons_model_dir = script_path.parents[2]
    repo_dir = script_path.parents[4]
    default_input = cons_model_dir / "TABLE_RESULTS" / "BioRemPP_Results (9).csv"
    default_db = repo_dir / "src" / "data" / "databases" / "biorempp_db.csv"
    default_output = cons_model_dir / "UNIQUE_GENES" / "RESULTS"

    parser = argparse.ArgumentParser(
        description=(
            "Generate BioRemPP-only UpSet plots and unique KO/gene tables for "
            "selected isolates and compound-class targets."
        )
    )
    parser.add_argument("--input", type=Path, default=default_input)
    parser.add_argument("--biorempp-db", type=Path, default=default_db)
    parser.add_argument("--output-dir", type=Path, default=default_output)
    parser.add_argument("--samples", nargs="+", default=DEFAULT_SAMPLES)
    parser.add_argument(
        "--targets",
        nargs="+",
        default=list(TARGET_GROUPS),
        choices=list(TARGET_GROUPS),
        help="Target groups to analyze.",
    )
    return parser.parse_args()


def normalize_sample(sample: str) -> str:
    sample = str(sample).strip()
    if sample.upper() == "E7":
        return "E7"
    if sample.upper().startswith("BD"):
        return "BD" + sample[2:].strip()
    if sample.isdigit():
        return "BD" + sample
    return sample.upper()


def join_values(values: Iterable[object]) -> str:
    clean = sorted({str(v).strip() for v in values if pd.notna(v) and str(v).strip()})
    return "; ".join(clean)


def load_biorempp(path: Path, samples: list[str]) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = {
        "Sample",
        "ko",
        "cpd",
        "compoundname",
        "genesymbol",
        "referenceAG",
        "compoundclass",
        "enzyme_activity",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required BioRemPP columns: {sorted(missing)}")

    df = df.copy()
    df["Sample"] = df["Sample"].map(normalize_sample)
    df["ko"] = df["ko"].astype(str).str.strip()
    df["genesymbol"] = df["genesymbol"].astype(str).str.strip()
    df["compoundclass"] = df["compoundclass"].astype(str).str.strip()
    df["feature_id"] = df["ko"] + "|" + df["genesymbol"]
    df = df[df["Sample"].isin(samples)]
    df = df[(df["ko"] != "") & (df["genesymbol"] != "")]
    return df


def load_biorempp_db(path: Path) -> pd.DataFrame:
    db = pd.read_csv(path, sep=";")
    required = {
        "ko",
        "cpd",
        "referenceAG",
        "compoundclass",
        "compoundname",
        "genesymbol",
        "genename",
        "enzyme_activity",
    }
    missing = required - set(db.columns)
    if missing:
        raise ValueError(f"Missing required BioRemPP DB columns: {sorted(missing)}")

    db = db.copy()
    for column in required:
        db[column] = db[column].astype(str).str.strip()
    return db


def write_raw_merged_outputs(
    df: pd.DataFrame,
    db: pd.DataFrame,
    target_classes: set[str],
    output_dir: Path,
) -> None:
    raw = df[df["compoundclass"].isin(target_classes)].copy()
    raw = raw.drop(columns=["feature_id"], errors="ignore")
    raw.to_csv(output_dir / "raw_selected_biorempp_results.csv", index=False)

    merge_keys = [
        "ko",
        "cpd",
        "referenceAG",
        "compoundclass",
        "compoundname",
        "genesymbol",
        "enzyme_activity",
    ]
    db_merge = db[merge_keys + ["genename"]].drop_duplicates()
    merged = raw.merge(
        db_merge.assign(biorempp_db_match=True),
        how="left",
        on=merge_keys,
    )
    merged["biorempp_db_match"] = merged["biorempp_db_match"].fillna(False)
    merged.to_csv(output_dir / "raw_selected_biorempp_merged_with_db.csv", index=False)


def feature_sets(df: pd.DataFrame, samples: list[str]) -> dict[str, set[str]]:
    return {
        sample: set(df.loc[df["Sample"] == sample, "feature_id"].dropna().unique())
        for sample in samples
    }


def write_upset_plot(
    sets_by_sample: dict[str, set[str]],
    title: str,
    output_path: Path,
) -> None:
    all_features = sorted(set().union(*sets_by_sample.values()))
    if not all_features:
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.text(0.5, 0.5, "No BioRemPP KO/gene features found", ha="center", va="center")
        ax.axis("off")
    else:
        samples = list(sets_by_sample)
        intersections = Counter()
        for feature in all_features:
            membership = tuple(sample for sample in samples if feature in sets_by_sample[sample])
            if membership:
                intersections[membership] += 1

        top_intersections = intersections.most_common(40)
        x_positions = range(len(top_intersections))
        fig = plt.figure(figsize=(max(12, len(top_intersections) * 0.45), 7))
        grid = fig.add_gridspec(2, 1, height_ratios=[3, 1.8], hspace=0.05)
        ax_bar = fig.add_subplot(grid[0])
        ax_matrix = fig.add_subplot(grid[1], sharex=ax_bar)

        counts = [count for _, count in top_intersections]
        ax_bar.bar(list(x_positions), counts, color="#2F4858")
        ax_bar.set_ylabel("KO/gene count")
        ax_bar.set_title(title)
        ax_bar.spines[["top", "right"]].set_visible(False)
        ax_bar.tick_params(axis="x", labelbottom=False)
        for x, count in zip(x_positions, counts):
            ax_bar.text(x, count, str(count), ha="center", va="bottom", fontsize=8)

        y_positions = {sample: idx for idx, sample in enumerate(samples)}
        for x, (membership, _) in zip(x_positions, top_intersections):
            member_set = set(membership)
            active_ys = []
            for sample in samples:
                y = y_positions[sample]
                if sample in member_set:
                    ax_matrix.scatter(x, y, s=45, color="#111111", zorder=3)
                    active_ys.append(y)
                else:
                    ax_matrix.scatter(x, y, s=35, color="#D3D3D3", zorder=2)
            if len(active_ys) > 1:
                ax_matrix.plot([x, x], [min(active_ys), max(active_ys)], color="#111111", lw=1.3)

        set_labels = [f"{sample} (n={len(sets_by_sample[sample])})" for sample in samples]
        ax_matrix.set_yticks(list(y_positions.values()), set_labels)
        ax_matrix.set_xlabel("Intersections ordered by size")
        ax_matrix.spines[["top", "right", "bottom"]].set_visible(False)
        ax_matrix.tick_params(axis="x", bottom=False, labelbottom=False)
        ax_matrix.grid(axis="y", color="#EEEEEE", linewidth=0.8)
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def summarize_target(
    target_name: str,
    target_classes: list[str],
    df: pd.DataFrame,
    samples: list[str],
    output_dir: Path,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    target_df = df[df["compoundclass"].isin(target_classes)].copy()
    sets_by_sample = feature_sets(target_df, samples)
    all_features = set().union(*sets_by_sample.values()) if sets_by_sample else set()

    detail_rows = []
    summary_rows = []
    for sample in samples:
        sample_features = sets_by_sample[sample]
        other_features = set().union(
            *[features for s, features in sets_by_sample.items() if s != sample]
        )
        unique_features = sample_features - other_features
        sample_df = target_df[target_df["Sample"] == sample]
        unique_df = target_df[
            (target_df["Sample"] == sample) & (target_df["feature_id"].isin(unique_features))
        ]

        summary_rows.append(
            {
                "target_group": target_name,
                "compound_classes": "; ".join(target_classes),
                "sample": sample,
                "total_ko_gene_features": len(sample_features),
                "unique_ko_gene_features": len(unique_features),
                "total_unique_kos": sample_df["ko"].nunique(),
                "sample_compounds": sample_df["compoundname"].nunique(),
                "unique_feature_compounds": unique_df["compoundname"].nunique(),
                "total_target_features_all_samples": len(all_features),
            }
        )

        for feature_id in sorted(unique_features):
            feature_df = unique_df[unique_df["feature_id"] == feature_id]
            if feature_df.empty:
                ko, gene = feature_id.split("|", 1)
            else:
                ko = feature_df["ko"].iloc[0]
                gene = feature_df["genesymbol"].iloc[0]
            detail_rows.append(
                {
                    "target_group": target_name,
                    "sample": sample,
                    "ko": ko,
                    "genesymbol": gene,
                    "compound_classes": join_values(feature_df["compoundclass"]),
                    "compound_names": join_values(feature_df["compoundname"]),
                    "cpds": join_values(feature_df["cpd"]),
                    "enzyme_activities": join_values(feature_df["enzyme_activity"]),
                    "reference_sources": join_values(feature_df["referenceAG"]),
                    "n_compounds": feature_df["compoundname"].nunique(),
                    "n_cpds": feature_df["cpd"].nunique(),
                    "n_enzyme_activities": feature_df["enzyme_activity"].nunique(),
                }
            )

    detail = pd.DataFrame(detail_rows)
    summary = pd.DataFrame(summary_rows)
    safe_name = target_name.lower()

    summary.to_csv(output_dir / f"{safe_name}_summary_by_isolate.csv", index=False)
    detail.to_csv(output_dir / f"{safe_name}_unique_ko_gene_by_isolate.csv", index=False)
    write_upset_plot(
        sets_by_sample,
        f"BioRemPP KO/gene intersections - {target_name}",
        output_dir / f"{safe_name}_upset_plot.png",
    )
    return summary, detail


def write_report(
    output_dir: Path,
    samples: list[str],
    summaries: list[pd.DataFrame],
    details: list[pd.DataFrame],
) -> None:
    summary = pd.concat(summaries, ignore_index=True)
    detail = pd.concat(details, ignore_index=True) if details else pd.DataFrame()
    summary.to_csv(output_dir / "all_targets_summary_by_isolate.csv", index=False)
    if not detail.empty:
        detail.to_csv(output_dir / "all_targets_unique_ko_gene_by_isolate.csv", index=False)

    lines = [
        "# BioRemPP-only unique KO/gene analysis",
        "",
        "## Scope",
        "",
        "- Database used: `BioRemPP_Results (9).csv` merged with `src/data/databases/biorempp_db.csv`.",
        "- No KEGG, HADEG, DCPIP, or external database was used in the calculations.",
        f"- Samples: `{', '.join(samples)}`.",
        "- Feature definition: unique pair `ko + genesymbol`.",
        "- Targets generated: `Aliphatic`, `Aromatic`, `Polyaromatic`, and `Aromatic_All`.",
        "",
        "## Output files",
        "",
        "- `*_upset_plot.png`: UpSet plots for KO/gene intersections among the selected isolates.",
        "- `*_summary_by_isolate.csv`: per-isolate totals and unique KO/gene counts.",
        "- `*_unique_ko_gene_by_isolate.csv`: list of KO/gene features unique to each isolate, with BioRemPP compounds and activities.",
        "- `raw_selected_biorempp_results.csv`: raw selected BioRemPP result rows for the requested isolates/classes.",
        "- `raw_selected_biorempp_merged_with_db.csv`: raw selected rows enriched by merge against the BioRemPP database.",
        "- `all_targets_summary_by_isolate.csv`: combined summary.",
        "- `all_targets_unique_ko_gene_by_isolate.csv`: combined unique feature list.",
        "",
        "## Summary",
        "",
    ]

    for target in summary["target_group"].drop_duplicates():
        lines.extend([f"### {target}", ""])
        target_summary = summary[summary["target_group"] == target].copy()
        target_summary = target_summary.sort_values(
            ["unique_ko_gene_features", "total_ko_gene_features"],
            ascending=[False, False],
        )
        lines.append(
            "| Sample | Total KO/gene features | Unique KO/gene features | Compounds | Compounds linked to unique features |"
        )
        lines.append("|---|---:|---:|---:|---:|")
        for _, row in target_summary.iterrows():
            lines.append(
                f"| `{row['sample']}` | {int(row['total_ko_gene_features'])} | "
                f"{int(row['unique_ko_gene_features'])} | {int(row['sample_compounds'])} | "
                f"{int(row['unique_feature_compounds'])} |"
            )
        lines.append("")

    (output_dir / "biorempp_unique_genes_report.md").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    args = parse_args()
    samples = [normalize_sample(sample) for sample in args.samples]
    args.output_dir.mkdir(parents=True, exist_ok=True)

    df = load_biorempp(args.input, samples)
    db = load_biorempp_db(args.biorempp_db)
    present = set(df["Sample"].unique())
    missing_samples = [sample for sample in samples if sample not in present]
    if missing_samples:
        raise ValueError(f"Samples not found in BioRemPP input: {missing_samples}")

    selected_classes = {
        compound_class
        for target_name in args.targets
        for compound_class in TARGET_GROUPS[target_name]
    }
    write_raw_merged_outputs(df, db, selected_classes, args.output_dir)

    summaries = []
    details = []
    for target_name in args.targets:
        summary, detail = summarize_target(
            target_name,
            TARGET_GROUPS[target_name],
            df,
            samples,
            args.output_dir,
        )
        summaries.append(summary)
        details.append(detail)

    write_report(args.output_dir, samples, summaries, details)


if __name__ == "__main__":
    main()
