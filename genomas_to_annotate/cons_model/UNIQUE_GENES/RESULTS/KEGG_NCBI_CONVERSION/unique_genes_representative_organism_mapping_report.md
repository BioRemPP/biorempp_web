# Representative organism mapping for unique BioRemPP genes

## Viability

- Direct conversion from BioRemPP gene symbol to NCBI GeneID is not reliable without organism-specific locus context.
- Direct conversion from KO to NCBI GeneID is also not available as a single KEGG REST operation.
- The practical route used here was: unique BioRemPP KO/gene -> representative KEGG organism for the isolate taxon -> organism-specific KEGG gene entry -> NCBI GeneID when KEGG exposes it.
- When `ncbi_geneid` is empty, the organism-specific KEGG gene was still found, but KEGG did not return an NCBI GeneID conversion for that entry.
- The isolate taxonomy was corrected from the provided table image; `BD54` and `E7` were mapped through `Acinetobacter baumannii` (`acb`), not `Acinetobacter baylyi` (`aci`).

## Counts

- Unique BioRemPP rows evaluated: `123`.
- Organism-specific KEGG gene rows returned: `104`.
- Unique organism-specific KEGG genes: `102`.
- Unique NCBI GeneIDs returned: `14`.

## Output files

- `representative_kegg_organisms_by_sample.csv`
- `unique_genes_representative_organism_gene_mapping.csv`
- `unique_genes_representative_organism_mapping_summary.csv`
- `BY_CONSORTIUM/*_unique_genes_representative_organism_mapping_summary.csv`
- `unique_genes_representative_organism_aggregate_summary.csv`
