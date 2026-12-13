#!/usr/bin/env python3
"""Map unique BioRemPP genes to representative organism-specific KEGG genes."""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd
import requests


KEGG_BASE = "https://rest.kegg.jp"
OFFICIAL_TAXA = {
    "BD2": "Staphylococcus",
    "BD54": "Acinetobacter",
    "E7": "Acinetobacter",
    "BD117": "Micrococcus luteus",
    "BD120": "Bacillus subtilis",
    "BD127": "Achromobacter",
    "BD141": "Brevibacillus brevis",
    "BD147": "Cellulomonas",
    "BD161": "Rossellomorea",
}
REPRESENTATIVE_ORGANISMS = {
    "BD117": {
        "query_taxon": "Micrococcus luteus",
        "kegg_org": "mlu",
        "kegg_organism_name": "Micrococcus luteus NCTC 2665",
    },
    "BD120": {
        "query_taxon": "Bacillus subtilis",
        "kegg_org": "bsu",
        "kegg_organism_name": "Bacillus subtilis subsp. subtilis 168",
    },
    "BD127": {
        "query_taxon": "Achromobacter",
        "kegg_org": "axy",
        "kegg_organism_name": "Achromobacter xylosoxidans A8",
    },
    "BD147": {
        "query_taxon": "Cellulomonas",
        "kegg_org": "cfl",
        "kegg_organism_name": "Cellulomonas flavigena DSM 20109",
    },
    "BD141": {
        "query_taxon": "Brevibacillus brevis",
        "kegg_org": "bbe",
        "kegg_organism_name": "Brevibacillus brevis NBRC 100599",
    },
    "BD161": {
        "query_taxon": "Rossellomorea",
        "kegg_org": "bvq",
        "kegg_organism_name": "Rossellomorea vietnamensis 151-6",
    },
    "BD2": {
        "query_taxon": "Staphylococcus",
        "kegg_org": "sau",
        "kegg_organism_name": "Staphylococcus aureus subsp. aureus N315",
    },
    "BD54": {
        "query_taxon": "Acinetobacter baumannii",
        "kegg_org": "acb",
        "kegg_organism_name": "Acinetobacter baumannii ATCC 17978",
    },
    "E7": {
        "query_taxon": "Acinetobacter baumannii",
        "kegg_org": "acb",
        "kegg_organism_name": "Acinetobacter baumannii ATCC 17978",
    },
}


def parse_args() -> argparse.Namespace:
    script_path = Path(__file__).resolve()
    cons_model_dir = script_path.parents[2]
    default_unique = (
        cons_model_dir
        / "UNIQUE_GENES"
        / "RESULTS"
        / "COMBINATIONS"
        / "combination_unique_ko_gene_by_isolate.csv"
    )
    default_metrics = cons_model_dir / "CONSORTIA_MODEL_RESULTS" / "isolate_consolidated_metrics.csv"
    default_output = cons_model_dir / "UNIQUE_GENES" / "RESULTS" / "KEGG_NCBI_CONVERSION"

    parser = argparse.ArgumentParser(
        description=(
            "Map unique BioRemPP KO/gene rows to representative organism-specific "
            "KEGG genes and NCBI GeneIDs when KEGG exposes the conversion."
        )
    )
    parser.add_argument("--unique-genes", type=Path, default=default_unique)
    parser.add_argument("--metrics", type=Path, default=default_metrics)
    parser.add_argument("--output-dir", type=Path, default=default_output)
    parser.add_argument("--sleep", type=float, default=0.12)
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
        if "\t" not in line:
            continue
        left, right = line.split("\t", 1)
        pairs.append((left.strip(), right.strip()))
    return pairs


def chunks(values: list[str], size: int) -> list[list[str]]:
    return [values[i : i + size] for i in range(0, len(values), size)]


def link_org_genes(org_code: str, kos: list[str], sleep: float) -> dict[str, list[str]]:
    ko_to_genes = {ko: [] for ko in kos}
    for batch in chunks(kos, 10):
        text = kegg_get(f"link/{org_code}/" + "+".join(batch))
        for ko_entry, gene_entry in parse_tab_lines(text):
            ko = ko_entry.replace("ko:", "")
            ko_to_genes.setdefault(ko, []).append(gene_entry)
        time.sleep(sleep)
    return {ko: sorted(set(genes)) for ko, genes in ko_to_genes.items()}


def get_gene_descriptions(gene_entries: list[str], sleep: float) -> dict[str, str]:
    descriptions = {}
    for batch in chunks(gene_entries, 10):
        text = kegg_get("list/" + "+".join(batch))
        for gene_entry, description in parse_tab_lines(text):
            descriptions[gene_entry] = description
        time.sleep(sleep)
    return descriptions


def get_ncbi_geneids(gene_entries: list[str], sleep: float) -> dict[str, str]:
    ncbi = {}
    for batch in chunks(gene_entries, 10):
        text = kegg_get("conv/ncbi-geneid/" + "+".join(batch))
        for gene_entry, ncbi_gene in parse_tab_lines(text):
            ncbi[gene_entry] = ncbi_gene.replace("ncbi-geneid:", "")
        time.sleep(sleep)
    return ncbi


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    unique_df = pd.read_csv(args.unique_genes)
    metrics = pd.read_csv(args.metrics)[["sample", "taxon"]].drop_duplicates()
    metrics = metrics.rename(columns={"taxon": "source_metrics_taxon"})
    unique_df = unique_df.merge(metrics, how="left", on="sample")
    unique_df["source_metrics_taxon"] = unique_df["source_metrics_taxon"].fillna("")
    unique_df["official_taxon"] = unique_df["sample"].map(OFFICIAL_TAXA).fillna(
        unique_df["source_metrics_taxon"]
    )

    representative_rows = [
        {
            "sample": sample,
            "official_taxon": OFFICIAL_TAXA.get(sample, ""),
            "taxonomy_source": "provided_table_image",
            **config,
        }
        for sample, config in REPRESENTATIVE_ORGANISMS.items()
        if sample in set(unique_df["sample"])
    ]
    representative_df = pd.DataFrame(representative_rows)
    representative_df.to_csv(args.output_dir / "representative_kegg_organisms_by_sample.csv", index=False)

    org_ko_links = {}
    all_gene_entries = set()
    for sample, sample_df in unique_df.groupby("sample"):
        config = REPRESENTATIVE_ORGANISMS.get(sample)
        if not config:
            continue
        kos = sorted(sample_df["ko"].astype(str).unique())
        links = link_org_genes(config["kegg_org"], kos, args.sleep)
        org_ko_links[sample] = links
        for genes in links.values():
            all_gene_entries.update(genes)

    all_gene_entries_list = sorted(all_gene_entries)
    descriptions = get_gene_descriptions(all_gene_entries_list, args.sleep) if all_gene_entries_list else {}
    ncbi_geneids = get_ncbi_geneids(all_gene_entries_list, args.sleep) if all_gene_entries_list else {}

    rows = []
    for _, row in unique_df.iterrows():
        sample = row["sample"]
        config = REPRESENTATIVE_ORGANISMS.get(sample, {})
        kegg_genes = org_ko_links.get(sample, {}).get(str(row["ko"]), [])
        if not kegg_genes:
            rows.append(
                {
                    "combination": row["combination"],
                    "target_group": row["target_group"],
                    "sample": sample,
                    "official_taxon": row["official_taxon"],
                    "source_metrics_taxon": row["source_metrics_taxon"],
                    "query_taxon": config.get("query_taxon", ""),
                    "representative_kegg_org": config.get("kegg_org", ""),
                    "representative_kegg_organism_name": config.get("kegg_organism_name", ""),
                    "ko": row["ko"],
                    "biorempp_genesymbol": row["genesymbol"],
                    "compound_names": row["compound_names"],
                    "kegg_gene_entry": "",
                    "kegg_gene_description": "",
                    "ncbi_geneid": "",
                    "mapping_status": "no_gene_for_ko_in_representative_organism",
                }
            )
            continue
        for gene_entry in kegg_genes:
            rows.append(
                {
                    "combination": row["combination"],
                    "target_group": row["target_group"],
                    "sample": sample,
                    "official_taxon": row["official_taxon"],
                    "source_metrics_taxon": row["source_metrics_taxon"],
                    "query_taxon": config.get("query_taxon", ""),
                    "representative_kegg_org": config.get("kegg_org", ""),
                    "representative_kegg_organism_name": config.get("kegg_organism_name", ""),
                    "ko": row["ko"],
                    "biorempp_genesymbol": row["genesymbol"],
                    "compound_names": row["compound_names"],
                    "kegg_gene_entry": gene_entry,
                    "kegg_gene_description": descriptions.get(gene_entry, ""),
                    "ncbi_geneid": ncbi_geneids.get(gene_entry, ""),
                    "mapping_status": (
                        "representative_organism_gene_with_ncbi_geneid"
                        if ncbi_geneids.get(gene_entry)
                        else "representative_organism_gene_without_ncbi_geneid"
                    ),
                }
            )

    mapping = pd.DataFrame(rows)
    sort_columns = ["combination", "target_group", "sample", "ko", "biorempp_genesymbol"]
    mapping = mapping.sort_values(sort_columns + ["kegg_gene_entry"], na_position="last")
    mapping.to_csv(args.output_dir / "unique_genes_representative_organism_gene_mapping.csv", index=False)
    mapping.to_csv(args.output_dir / "unique_genes_representative_organism_mapping_summary.csv", index=False)

    by_consortium_dir = args.output_dir / "BY_CONSORTIUM"
    by_consortium_dir.mkdir(parents=True, exist_ok=True)
    for old_file in by_consortium_dir.glob("*.csv"):
        old_file.unlink()
    for combination, combination_df in mapping.groupby("combination", sort=True):
        combination_df.to_csv(
            by_consortium_dir
            / f"{combination}_unique_genes_representative_organism_mapping_summary.csv",
            index=False,
        )

    aggregate_summary = (
        mapping.groupby(["combination", "target_group", "sample", "representative_kegg_org"], dropna=False)
        .agg(
            unique_biorempp_rows=("ko", "nunique"),
            rows_with_kegg_gene=("kegg_gene_entry", lambda s: int((s.astype(str) != "").sum())),
            unique_kegg_gene_entries=("kegg_gene_entry", lambda s: s.replace("", pd.NA).dropna().nunique()),
            unique_ncbi_geneids=("ncbi_geneid", lambda s: s.replace("", pd.NA).dropna().nunique()),
        )
        .reset_index()
    )
    aggregate_summary.to_csv(
        args.output_dir / "unique_genes_representative_organism_aggregate_summary.csv",
        index=False,
    )

    lines = [
        "# Representative organism mapping for unique BioRemPP genes",
        "",
        "## Viability",
        "",
        "- Direct conversion from BioRemPP gene symbol to NCBI GeneID is not reliable without organism-specific locus context.",
        "- Direct conversion from KO to NCBI GeneID is also not available as a single KEGG REST operation.",
        "- The practical route used here was: unique BioRemPP KO/gene -> representative KEGG organism for the isolate taxon -> organism-specific KEGG gene entry -> NCBI GeneID when KEGG exposes it.",
        "- When `ncbi_geneid` is empty, the organism-specific KEGG gene was still found, but KEGG did not return an NCBI GeneID conversion for that entry.",
        "- The isolate taxonomy was corrected from the provided table image; `BD54` and `E7` were mapped through `Acinetobacter baumannii` (`acb`), not `Acinetobacter baylyi` (`aci`).",
        "",
        "## Counts",
        "",
        f"- Unique BioRemPP rows evaluated: `{len(unique_df)}`.",
        f"- Organism-specific KEGG gene rows returned: `{int((mapping['kegg_gene_entry'].astype(str) != '').sum())}`.",
        f"- Unique organism-specific KEGG genes: `{mapping['kegg_gene_entry'].replace('', pd.NA).dropna().nunique()}`.",
        f"- Unique NCBI GeneIDs returned: `{mapping['ncbi_geneid'].replace('', pd.NA).dropna().nunique()}`.",
        "",
        "## Output files",
        "",
        "- `representative_kegg_organisms_by_sample.csv`",
        "- `unique_genes_representative_organism_gene_mapping.csv`",
        "- `unique_genes_representative_organism_mapping_summary.csv`",
        "- `BY_CONSORTIUM/*_unique_genes_representative_organism_mapping_summary.csv`",
        "- `unique_genes_representative_organism_aggregate_summary.csv`",
        "",
    ]
    (args.output_dir / "unique_genes_representative_organism_mapping_report.md").write_text(
        "\n".join(lines),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
