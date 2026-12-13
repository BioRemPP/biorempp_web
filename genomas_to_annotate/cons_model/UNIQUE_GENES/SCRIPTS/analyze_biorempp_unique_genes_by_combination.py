#!/usr/bin/env python3
"""BioRemPP-only KO/gene UpSet analysis by predefined isolate combination."""

from __future__ import annotations

import shutil
from pathlib import Path

import pandas as pd

from analyze_biorempp_unique_genes import (
    load_biorempp,
    load_biorempp_db,
    summarize_target,
    write_raw_merged_outputs,
)


COMBINATIONS = {
    "aliphatic_consortium": {
        "label": "BD127 + E7 + BD117",
        "samples": ["BD127", "E7", "BD117"],
        "targets": {"Aliphatic": ["Aliphatic"]},
    },
    "polyaromatic_consortium": {
        "label": "BD120 + BD54 + BD117",
        "samples": ["BD120", "BD54", "BD117"],
        "targets": {"Polyaromatic": ["Polyaromatic"]},
    },
    "negative_control": {
        "label": "BD161 + BD2 + BD147",
        "samples": ["BD161", "BD2", "BD147"],
        "targets": {
            "Aliphatic": ["Aliphatic"],
            "Polyaromatic": ["Polyaromatic"],
        },
    },
}


def clean_combination_outputs(output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    expected_combinations = set(COMBINATIONS)

    for child in output_dir.iterdir():
        if child.is_dir() and child.name not in expected_combinations:
            shutil.rmtree(child)

    generated_root_files = {
        "combination_summary_by_isolate.csv",
        "combination_unique_ko_gene_by_isolate.csv",
        "combination_biorempp_unique_genes_report.md",
    }
    for child in output_dir.iterdir():
        if child.is_file() and child.name not in generated_root_files:
            child.unlink()

    for combination, config in COMBINATIONS.items():
        combo_dir = output_dir / combination
        if not combo_dir.exists():
            continue
        expected_targets = {target.lower() for target in config["targets"]}
        generated_combo_files = {
            "raw_selected_biorempp_results.csv",
            "raw_selected_biorempp_merged_with_db.csv",
        }
        for target in expected_targets:
            generated_combo_files.update(
                {
                    f"{target}_summary_by_isolate.csv",
                    f"{target}_unique_ko_gene_by_isolate.csv",
                    f"{target}_upset_plot.png",
                }
            )
        for child in combo_dir.iterdir():
            if child.is_file() and child.name not in generated_combo_files:
                child.unlink()


def write_combined_report(
    output_dir: Path,
    combined_summary: pd.DataFrame,
    combined_detail: pd.DataFrame,
) -> None:
    combined_summary.to_csv(output_dir / "combination_summary_by_isolate.csv", index=False)
    combined_detail.to_csv(output_dir / "combination_unique_ko_gene_by_isolate.csv", index=False)

    lines = [
        "# BioRemPP-only unique KO/gene analysis by combination",
        "",
        "## Scope",
        "",
        "- Database used: `BioRemPP_Results (9).csv` merged with `src/data/databases/biorempp_db.csv`.",
        "- No KEGG, HADEG, DCPIP, or external database was used in the calculations.",
        "- Feature definition: unique pair `ko + genesymbol`.",
        "- Combinations analyzed separately to avoid mixing consortium-specific intersections.",
        "",
        "## Combinations",
        "",
        "| Combination | Isolates | Targets |",
        "|---|---|---|",
    ]

    for name, config in COMBINATIONS.items():
        targets = ", ".join(config["targets"])
        lines.append(f"| `{name}` | `{config['label']}` | `{targets}` |")

    lines.extend(["", "## Summary", ""])

    ordered = combined_summary.sort_values(
        ["combination", "target_group", "unique_ko_gene_features", "total_ko_gene_features"],
        ascending=[True, True, False, False],
    )
    for (combination, target), group in ordered.groupby(["combination", "target_group"], sort=False):
        label = COMBINATIONS[combination]["label"]
        lines.extend([f"### {combination} - {target}", "", f"Isolates: `{label}`", ""])
        lines.append(
            "| Sample | Total KO/gene features | Unique KO/gene features | Compounds | Compounds linked to unique features |"
        )
        lines.append("|---|---:|---:|---:|---:|")
        for _, row in group.iterrows():
            lines.append(
                f"| `{row['sample']}` | {int(row['total_ko_gene_features'])} | "
                f"{int(row['unique_ko_gene_features'])} | {int(row['sample_compounds'])} | "
                f"{int(row['unique_feature_compounds'])} |"
            )
        lines.append("")

    lines.extend(
        [
            "## Interpretation note",
            "",
            "Unique KO/gene features are unique only within each analyzed combination and target. "
            "A feature with zero uniqueness in one combination can still be useful biologically, "
            "but it is shared with at least one other isolate in that same segment.",
            "",
        ]
    )
    (output_dir / "combination_biorempp_unique_genes_report.md").write_text(
        "\n".join(lines),
        encoding="utf-8",
    )


def main() -> None:
    script_path = Path(__file__).resolve()
    cons_model_dir = script_path.parents[2]
    repo_dir = script_path.parents[4]
    biorempp_results = cons_model_dir / "TABLE_RESULTS" / "BioRemPP_Results (9).csv"
    biorempp_db = repo_dir / "src" / "data" / "databases" / "biorempp_db.csv"
    output_dir = cons_model_dir / "UNIQUE_GENES" / "RESULTS" / "COMBINATIONS"
    clean_combination_outputs(output_dir)

    all_samples = sorted({sample for config in COMBINATIONS.values() for sample in config["samples"]})
    df = load_biorempp(biorempp_results, all_samples)
    db = load_biorempp_db(biorempp_db)

    combined_summaries = []
    combined_details = []

    for combination, config in COMBINATIONS.items():
        combo_output_dir = output_dir / combination
        combo_output_dir.mkdir(parents=True, exist_ok=True)
        samples = config["samples"]
        combo_df = df[df["Sample"].isin(samples)].copy()

        present = set(combo_df["Sample"].unique())
        missing = [sample for sample in samples if sample not in present]
        if missing:
            raise ValueError(f"Samples not found for {combination}: {missing}")

        target_classes = {
            compound_class
            for classes in config["targets"].values()
            for compound_class in classes
        }
        write_raw_merged_outputs(combo_df, db, target_classes, combo_output_dir)

        for target_name, classes in config["targets"].items():
            summary, detail = summarize_target(
                target_name,
                classes,
                combo_df,
                samples,
                combo_output_dir,
            )
            summary.insert(0, "combination", combination)
            summary.insert(1, "combination_label", config["label"])
            detail.insert(0, "combination", combination)
            detail.insert(1, "combination_label", config["label"])
            combined_summaries.append(summary)
            combined_details.append(detail)

    combined_summary = pd.concat(combined_summaries, ignore_index=True)
    combined_detail = pd.concat(combined_details, ignore_index=True)
    write_combined_report(output_dir, combined_summary, combined_detail)


if __name__ == "__main__":
    main()
