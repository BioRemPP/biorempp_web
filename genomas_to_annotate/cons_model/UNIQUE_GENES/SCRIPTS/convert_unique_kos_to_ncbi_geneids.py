#!/usr/bin/env python3
"""Convert BioRemPP unique KOs to representative NCBI GeneIDs through KEGG REST."""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd
import requests


KEGG_BASE = "https://rest.kegg.jp"


def parse_args() -> argparse.Namespace:
    script_path = Path(__file__).resolve()
    cons_model_dir = script_path.parents[2]
    default_input = (
        cons_model_dir
        / "UNIQUE_GENES"
        / "RESULTS"
        / "COMBINATIONS"
        / "combination_unique_ko_gene_by_isolate.csv"
    )
    default_output = cons_model_dir / "UNIQUE_GENES" / "RESULTS" / "KEGG_NCBI_CONVERSION"

    parser = argparse.ArgumentParser(
        description=(
            "Evaluate and run feasible KEGG REST conversion from BioRemPP KOs "
            "to representative NCBI GeneIDs."
        )
    )
    parser.add_argument("--input", type=Path, default=default_input)
    parser.add_argument("--output-dir", type=Path, default=default_output)
    parser.add_argument(
        "--max-kegg-genes-per-ko",
        type=int,
        default=25,
        help="Maximum linked KEGG gene entries converted per KO.",
    )
    parser.add_argument("--sleep", type=float, default=0.15, help="Delay between KEGG calls.")
    return parser.parse_args()


def kegg_get(path: str) -> str:
    response = requests.get(f"{KEGG_BASE}/{path}", timeout=45)
    if response.status_code == 404:
        return ""
    response.raise_for_status()
    return response.text.strip()


def parse_tab_lines(text: str) -> list[tuple[str, str]]:
    pairs = []
    for line in text.splitlines():
        if not line.strip() or "\t" not in line:
            continue
        left, right = line.split("\t", 1)
        pairs.append((left.strip(), right.strip()))
    return pairs


def convert_gene_entries_to_ncbi(gene_entries: list[str], sleep: float) -> dict[str, str]:
    converted: dict[str, str] = {}
    for start in range(0, len(gene_entries), 10):
        batch = gene_entries[start : start + 10]
        if not batch:
            continue
        text = kegg_get("conv/ncbi-geneid/" + "+".join(batch))
        for kegg_gene, ncbi_gene in parse_tab_lines(text):
            converted[kegg_gene] = ncbi_gene.replace("ncbi-geneid:", "")
        time.sleep(sleep)
    return converted


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    unique_df = pd.read_csv(args.input)
    unique_df["ko"] = unique_df["ko"].astype(str).str.strip()
    unique_df["genesymbol"] = unique_df["genesymbol"].astype(str).str.strip()
    kos = sorted(unique_df["ko"].dropna().unique())

    summary_rows = []
    mapping_rows = []
    for ko in kos:
        source_rows = unique_df[unique_df["ko"] == ko]
        link_text = kegg_get(f"link/genes/{ko}")
        linked_pairs = parse_tab_lines(link_text)
        linked_genes = sorted({right for _, right in linked_pairs})
        selected_genes = linked_genes[: args.max_kegg_genes_per_ko]
        ncbi_map = convert_gene_entries_to_ncbi(selected_genes, args.sleep) if selected_genes else {}

        summary_rows.append(
            {
                "ko": ko,
                "biorempp_gene_symbols": "; ".join(sorted(source_rows["genesymbol"].unique())),
                "source_combinations": "; ".join(sorted(source_rows["combination"].unique())),
                "source_samples": "; ".join(sorted(source_rows["sample"].unique())),
                "source_target_groups": "; ".join(sorted(source_rows["target_group"].unique())),
                "kegg_linked_gene_count": len(linked_genes),
                "kegg_gene_entries_attempted": len(selected_genes),
                "ncbi_geneid_mapped_count": len(ncbi_map),
                "conversion_status": (
                    "representative_mapped"
                    if ncbi_map
                    else "no_ncbi_geneid_for_representative_entries"
                    if selected_genes
                    else "no_kegg_genes_linked"
                ),
            }
        )

        for kegg_gene in selected_genes:
            org_code = kegg_gene.split(":", 1)[0] if ":" in kegg_gene else ""
            mapping_rows.append(
                {
                    "ko": ko,
                    "biorempp_gene_symbols": "; ".join(sorted(source_rows["genesymbol"].unique())),
                    "kegg_gene_entry": kegg_gene,
                    "kegg_org_code": org_code,
                    "ncbi_geneid": ncbi_map.get(kegg_gene, ""),
                    "source_combinations": "; ".join(sorted(source_rows["combination"].unique())),
                    "source_samples": "; ".join(sorted(source_rows["sample"].unique())),
                    "source_target_groups": "; ".join(sorted(source_rows["target_group"].unique())),
                }
            )
        time.sleep(args.sleep)

    summary = pd.DataFrame(summary_rows)
    mappings = pd.DataFrame(mapping_rows)
    summary.to_csv(args.output_dir / "kegg_ko_to_ncbi_geneid_summary.csv", index=False)
    mappings.to_csv(args.output_dir / "kegg_ko_to_ncbi_geneid_representative_mappings.csv", index=False)

    lines = [
        "# KEGG to NCBI GeneID conversion viability",
        "",
        "## Viability",
        "",
        "- Direct conversion `KO -> NCBI GeneID` is not available in KEGG REST.",
        "- Feasible route used here: `KO -> KEGG genes` with `link/genes/<KO>`, then `KEGG genes -> NCBI GeneID` with `conv/ncbi-geneid/<gene entries>`.",
        "- The result is not sample-specific because BioRemPP rows contain KO/gene symbols, not organism-specific KEGG gene entries or isolate locus tags.",
        "- Gene symbols alone were not converted because they are ambiguous without organism/locus context.",
        f"- Representative conversion limit: first `{args.max_kegg_genes_per_ko}` KEGG gene entries per KO.",
        "",
        "## Summary",
        "",
        f"- Input unique KO/gene rows: `{len(unique_df)}`.",
        f"- Unique KOs evaluated: `{len(kos)}`.",
        f"- KOs with at least one KEGG-linked gene: `{int((summary['kegg_linked_gene_count'] > 0).sum())}`.",
        f"- KOs with representative NCBI GeneID mappings: `{int((summary['ncbi_geneid_mapped_count'] > 0).sum())}`.",
        "",
        "## Output files",
        "",
        "- `kegg_ko_to_ncbi_geneid_summary.csv`",
        "- `kegg_ko_to_ncbi_geneid_representative_mappings.csv`",
        "",
    ]
    (args.output_dir / "kegg_ncbi_conversion_report.md").write_text(
        "\n".join(lines),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
