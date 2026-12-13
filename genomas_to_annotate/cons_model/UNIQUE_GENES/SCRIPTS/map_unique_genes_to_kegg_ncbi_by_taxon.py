#!/usr/bin/env python3
"""Map BioRemPP unique KO/gene rows to taxon-compatible KEGG genes and NCBI GeneIDs."""

from __future__ import annotations

import argparse
import re
import time
from collections import defaultdict
from pathlib import Path

import pandas as pd
import requests


KEGG_BASE = "https://rest.kegg.jp"
TAXON_QUERY_FIXES = {
    "Micococcus luteus": "Micrococcus luteus",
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
            "Use KEGG REST to map only BioRemPP unique KO/gene rows to organism-compatible "
            "KEGG gene entries and NCBI GeneIDs."
        )
    )
    parser.add_argument("--unique-genes", type=Path, default=default_unique)
    parser.add_argument("--metrics", type=Path, default=default_metrics)
    parser.add_argument("--output-dir", type=Path, default=default_output)
    parser.add_argument("--max-genes-per-row", type=int, default=10)
    parser.add_argument("--sleep", type=float, default=0.15)
    return parser.parse_args()


def kegg_get(path: str) -> str:
    response = requests.get(f"{KEGG_BASE}/{path}", timeout=60)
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


def parse_genome_line(entry: str) -> tuple[str, str, str]:
    # Example: T00010\tbsu; Bacillus subtilis subsp. subtilis 168
    if ";" not in entry:
        return "", "", entry
    code_part, organism_name = entry.split(";", 1)
    org_code = code_part.strip().split()[-1]
    return org_code.strip(), code_part.strip(), organism_name.strip()


def get_org_codes_for_taxon(taxon: str, sleep: float) -> pd.DataFrame:
    query = TAXON_QUERY_FIXES.get(taxon, taxon)
    queries = [query]
    genus = query.split()[0] if query else ""
    if genus and genus not in queries:
        queries.append(genus)

    rows = []
    seen_codes = set()
    for q in queries:
        text = kegg_get("find/genome/" + requests.utils.quote(q.replace(" ", "+"), safe="+"))
        for genome_id, description in parse_tab_lines(text):
            org_code, code_part, organism_name = parse_genome_line(description)
            if not org_code or org_code in seen_codes:
                continue
            name_lower = organism_name.lower()
            genus_match = bool(genus and genus.lower() in name_lower)
            exact_terms = [term.lower() for term in query.split()[:2]]
            species_match = all(term in name_lower for term in exact_terms) if len(exact_terms) > 1 else genus_match
            if genus_match:
                seen_codes.add(org_code)
                rows.append(
                    {
                        "taxon": taxon,
                        "kegg_query": q,
                        "kegg_genome_id": genome_id,
                        "kegg_org_code": org_code,
                        "kegg_code_field": code_part,
                        "kegg_organism_name": organism_name,
                        "genus_match": genus_match,
                        "species_match": species_match,
                    }
                )
        time.sleep(sleep)
    return pd.DataFrame(rows)


def link_genes_for_kos(kos: list[str], sleep: float) -> dict[str, list[str]]:
    ko_to_genes: dict[str, list[str]] = defaultdict(list)
    for batch in chunks(kos, 10):
        text = kegg_get("link/genes/" + "+".join(batch))
        for ko_entry, gene_entry in parse_tab_lines(text):
            ko = ko_entry.replace("ko:", "")
            ko_to_genes[ko].append(gene_entry)
        time.sleep(sleep)
    return {ko: sorted(set(genes)) for ko, genes in ko_to_genes.items()}


def convert_to_ncbi(gene_entries: list[str], sleep: float) -> dict[str, str]:
    gene_to_ncbi = {}
    for batch in chunks(gene_entries, 10):
        text = kegg_get("conv/ncbi-geneid/" + "+".join(batch))
        for kegg_gene, ncbi_gene in parse_tab_lines(text):
            gene_to_ncbi[kegg_gene] = ncbi_gene.replace("ncbi-geneid:", "")
        time.sleep(sleep)
    return gene_to_ncbi


def list_kegg_gene_descriptions(gene_entries: list[str], sleep: float) -> dict[str, str]:
    descriptions = {}
    for batch in chunks(gene_entries, 10):
        text = kegg_get("list/" + "+".join(batch))
        for kegg_gene, desc in parse_tab_lines(text):
            descriptions[kegg_gene] = desc
        time.sleep(sleep)
    return descriptions


def extract_description_gene_hint(description: str) -> str:
    if not description:
        return ""
    first = description.split(";", 1)[0].strip()
    return re.sub(r"\s+", " ", first)


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    unique_df = pd.read_csv(args.unique_genes)
    metrics = pd.read_csv(args.metrics)[["sample", "taxon"]].drop_duplicates()
    unique_df = unique_df.merge(metrics, how="left", on="sample")
    unique_df["taxon"] = unique_df["taxon"].fillna("")

    taxon_frames = []
    for taxon in sorted(unique_df["taxon"].dropna().unique()):
        if taxon:
            taxon_frames.append(get_org_codes_for_taxon(taxon, args.sleep))
    taxon_map = pd.concat(taxon_frames, ignore_index=True) if taxon_frames else pd.DataFrame()
    taxon_map.to_csv(args.output_dir / "kegg_taxon_to_organism_candidates.csv", index=False)

    kos = sorted(unique_df["ko"].dropna().astype(str).unique())
    ko_to_genes = link_genes_for_kos(kos, args.sleep)

    row_mappings = []
    selected_gene_entries = set()
    for _, row in unique_df.iterrows():
        taxon = row["taxon"]
        org_codes = set(taxon_map.loc[taxon_map["taxon"] == taxon, "kegg_org_code"])
        linked = ko_to_genes.get(str(row["ko"]), [])
        compatible = [
            gene_entry
            for gene_entry in linked
            if ":" in gene_entry and gene_entry.split(":", 1)[0] in org_codes
        ][: args.max_genes_per_row]
        selected_gene_entries.update(compatible)
        row_mappings.append((row, compatible, len(linked), len(org_codes)))

    selected_gene_entries_list = sorted(selected_gene_entries)
    ncbi_map = convert_to_ncbi(selected_gene_entries_list, args.sleep) if selected_gene_entries_list else {}
    desc_map = (
        list_kegg_gene_descriptions(selected_gene_entries_list, args.sleep)
        if selected_gene_entries_list
        else {}
    )
    org_name_by_code = (
        taxon_map.drop_duplicates("kegg_org_code").set_index("kegg_org_code")["kegg_organism_name"].to_dict()
        if not taxon_map.empty
        else {}
    )

    detail_rows = []
    summary_rows = []
    for row, compatible, linked_count, org_count in row_mappings:
        mapped_count = sum(1 for gene_entry in compatible if gene_entry in ncbi_map)
        summary_rows.append(
            {
                "combination": row["combination"],
                "target_group": row["target_group"],
                "sample": row["sample"],
                "taxon": row["taxon"],
                "ko": row["ko"],
                "biorempp_genesymbol": row["genesymbol"],
                "compound_names": row["compound_names"],
                "kegg_org_candidates_for_taxon": org_count,
                "kegg_genes_linked_to_ko_total": linked_count,
                "taxon_compatible_kegg_genes_found": len(compatible),
                "taxon_compatible_ncbi_geneids_found": mapped_count,
                "mapping_status": (
                    "taxon_specific_ncbi_geneid_found"
                    if mapped_count
                    else "taxon_specific_kegg_gene_without_ncbi_geneid"
                    if compatible
                    else "no_taxon_specific_kegg_gene_for_ko"
                ),
            }
        )
        for gene_entry in compatible:
            org_code = gene_entry.split(":", 1)[0]
            description = desc_map.get(gene_entry, "")
            detail_rows.append(
                {
                    "combination": row["combination"],
                    "target_group": row["target_group"],
                    "sample": row["sample"],
                    "taxon": row["taxon"],
                    "ko": row["ko"],
                    "biorempp_genesymbol": row["genesymbol"],
                    "compound_names": row["compound_names"],
                    "kegg_gene_entry": gene_entry,
                    "kegg_org_code": org_code,
                    "kegg_organism_name": org_name_by_code.get(org_code, ""),
                    "kegg_gene_description": description,
                    "kegg_gene_hint": extract_description_gene_hint(description),
                    "ncbi_geneid": ncbi_map.get(gene_entry, ""),
                }
            )

    summary = pd.DataFrame(summary_rows)
    detail = pd.DataFrame(detail_rows)
    summary.to_csv(args.output_dir / "unique_genes_taxon_specific_mapping_summary.csv", index=False)
    detail.to_csv(args.output_dir / "unique_genes_taxon_specific_kegg_ncbi_mappings.csv", index=False)

    lines = [
        "# Unique BioRemPP genes mapped to taxon-compatible KEGG/NCBI identifiers",
        "",
        "## Viability",
        "",
        "- The most specific viable route is KO-driven and taxon-filtered.",
        "- BioRemPP provides KO and gene symbol, but not isolate locus tags or KEGG organism-specific gene IDs.",
        "- Gene symbol alone was not used as a direct converter because symbols are ambiguous across bacteria.",
        "- For each unique BioRemPP KO/gene row, the script searched KEGG genes linked to the KO and retained only genes from KEGG organisms compatible with the isolate taxon.",
        "- When available, retained KEGG genes were converted to NCBI GeneID using `conv/ncbi-geneid`.",
        "",
        "## Counts",
        "",
        f"- Unique BioRemPP KO/gene rows evaluated: `{len(unique_df)}`.",
        f"- Rows with taxon-compatible KEGG genes: `{int((summary['taxon_compatible_kegg_genes_found'] > 0).sum())}`.",
        f"- Rows with taxon-compatible NCBI GeneIDs: `{int((summary['taxon_compatible_ncbi_geneids_found'] > 0).sum())}`.",
        f"- Specific KEGG gene entries retained: `{len(detail)}`.",
        f"- Specific NCBI GeneIDs retained: `{detail['ncbi_geneid'].replace('', pd.NA).dropna().nunique() if not detail.empty else 0}`.",
        "",
        "## Output files",
        "",
        "- `kegg_taxon_to_organism_candidates.csv`",
        "- `unique_genes_taxon_specific_mapping_summary.csv`",
        "- `unique_genes_taxon_specific_kegg_ncbi_mappings.csv`",
        "",
    ]
    (args.output_dir / "unique_genes_taxon_specific_mapping_report.md").write_text(
        "\n".join(lines),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
