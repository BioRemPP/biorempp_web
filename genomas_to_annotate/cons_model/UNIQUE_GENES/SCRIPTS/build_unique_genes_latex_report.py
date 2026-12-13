#!/usr/bin/env python3
"""Build a LaTeX report joining UpSet figures and per-consortium unique gene lists."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


SECTIONS = [
    {
        "title": "Consorcio alifatico",
        "combination": "aliphatic_consortium",
        "target": "Aliphatic",
        "isolates": "BD127 + E7 + BD117",
        "figure": "aliphatic_consortium_aliphatic_upset_plot.png",
        "source_figure": "RESULTS/COMBINATIONS/aliphatic_consortium/aliphatic_upset_plot.png",
        "csv": (
            "RESULTS/KEGG_NCBI_CONVERSION/BY_CONSORTIUM/"
            "aliphatic_consortium_unique_genes_representative_organism_mapping_summary.csv"
        ),
    },
    {
        "title": "Consorcio poliaromatico",
        "combination": "polyaromatic_consortium",
        "target": "Polyaromatic",
        "isolates": "BD120 + BD54 + BD117",
        "figure": "polyaromatic_consortium_polyaromatic_upset_plot.png",
        "source_figure": "RESULTS/COMBINATIONS/polyaromatic_consortium/polyaromatic_upset_plot.png",
        "csv": (
            "RESULTS/KEGG_NCBI_CONVERSION/BY_CONSORTIUM/"
            "polyaromatic_consortium_unique_genes_representative_organism_mapping_summary.csv"
        ),
    },
    {
        "title": "Controle negativo: alifaticos",
        "combination": "negative_control",
        "target": "Aliphatic",
        "isolates": "BD161 + BD2 + BD147",
        "figure": "negative_control_aliphatic_upset_plot.png",
        "source_figure": "RESULTS/COMBINATIONS/negative_control/aliphatic_upset_plot.png",
        "csv": (
            "RESULTS/KEGG_NCBI_CONVERSION/BY_CONSORTIUM/"
            "negative_control_unique_genes_representative_organism_mapping_summary.csv"
        ),
    },
    {
        "title": "Controle negativo: poliaromaticos",
        "combination": "negative_control",
        "target": "Polyaromatic",
        "isolates": "BD161 + BD2 + BD147",
        "figure": "negative_control_polyaromatic_upset_plot.png",
        "source_figure": "RESULTS/COMBINATIONS/negative_control/polyaromatic_upset_plot.png",
        "csv": (
            "RESULTS/KEGG_NCBI_CONVERSION/BY_CONSORTIUM/"
            "negative_control_unique_genes_representative_organism_mapping_summary.csv"
        ),
    },
]

TABLE_COLUMNS = [
    ("sample", "Isolado"),
    ("official_taxon", "Taxon oficial"),
    ("representative_kegg_org", "Org. KEGG"),
    ("representative_kegg_organism_name", "Organismo KEGG representativo"),
    ("ko", "KO"),
    ("biorempp_genesymbol", "Gene BioRemPP"),
    ("kegg_gene_entry", "Gene KEGG"),
]


def latex_escape(value: object) -> str:
    if pd.isna(value):
        return "--"
    text = str(value)
    if not text:
        return "--"
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(char, char) for char in text)


def read_section_data(root: Path, section: dict[str, str]) -> pd.DataFrame:
    df = pd.read_csv(root / section["csv"])
    global_unique = global_unique_features(root)
    df = df[
        (df["combination"] == section["combination"])
        & (df["target_group"] == section["target"])
    ].copy()
    df["feature_key"] = df["ko"].astype(str) + "|" + df["biorempp_genesymbol"].astype(str)
    df = df[df["feature_key"].isin(global_unique)].copy()
    df = df.drop(columns=["feature_key"])
    df = df.sort_values(["sample", "ko", "biorempp_genesymbol", "kegg_gene_entry"], na_position="last")
    return df


def global_unique_features(root: Path) -> set[str]:
    source = root / "RESULTS" / "COMBINATIONS" / "combination_unique_ko_gene_by_isolate.csv"
    df = pd.read_csv(source)
    df["feature_key"] = df["ko"].astype(str) + "|" + df["genesymbol"].astype(str)
    feature_scope = (
        df.groupby("feature_key")
        .agg(n_samples=("sample", "nunique"))
        .reset_index()
    )
    return set(feature_scope.loc[feature_scope["n_samples"] == 1, "feature_key"])


def table_for_section(df: pd.DataFrame, caption: str, label: str) -> list[str]:
    col_spec = (
        r">{\raggedright\arraybackslash}p{1.3cm}"
        r">{\raggedright\arraybackslash}p{2.5cm}"
        r">{\centering\arraybackslash}p{1.2cm}"
        r">{\raggedright\arraybackslash}p{4.5cm}"
        r">{\centering\arraybackslash}p{1.5cm}"
        r">{\raggedright\arraybackslash}p{2.2cm}"
        r">{\raggedright\arraybackslash}p{3.0cm}"
    )
    lines = [
        r"\begin{landscape}",
        r"\scriptsize",
        rf"\begin{{longtable}}{{{col_spec}}}",
        rf"\caption{{{latex_escape(caption)}}}\label{{{label}}}\\",
        r"\toprule",
        " & ".join(latex_escape(label_text) for _, label_text in TABLE_COLUMNS) + r" \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        " & ".join(latex_escape(label_text) for _, label_text in TABLE_COLUMNS) + r" \\",
        r"\midrule",
        r"\endhead",
    ]
    for _, row in df.iterrows():
        lines.append(" & ".join(latex_escape(row[column]) for column, _ in TABLE_COLUMNS) + r" \\")
    lines.extend([r"\bottomrule", r"\end{longtable}", r"\normalsize", r"\end{landscape}", ""])
    return lines


def write_upset_plot(
    sets_by_sample: dict[str, set[str]],
    title: str,
    output_path: Path,
) -> None:
    all_features = sorted(set().union(*sets_by_sample.values())) if sets_by_sample else []
    if not all_features:
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.text(0.5, 0.5, "No globally unique BioRemPP KO/gene features found", ha="center", va="center")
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
        fig = plt.figure(figsize=(max(10, len(top_intersections) * 0.7), 6))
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


def write_section_figure(root: Path, section: dict[str, str], df: pd.DataFrame) -> None:
    samples = [sample.strip() for sample in section["isolates"].split("+")]
    data = df.copy()
    data["feature_key"] = data["ko"].astype(str) + "|" + data["biorempp_genesymbol"].astype(str)
    sets_by_sample = {
        sample: set(data.loc[data["sample"] == sample, "feature_key"].dropna().unique())
        for sample in samples
    }
    write_upset_plot(
        sets_by_sample,
        f"Globally unique BioRemPP KO/gene features: {section['title']}",
        root / section["figure"],
    )


def section_summary(df: pd.DataFrame, section: dict[str, str]) -> list[str]:
    kegg_rows = int((df["kegg_gene_entry"].fillna("") != "").sum())
    unique_rows = int(
        df[
            ["sample", "ko", "biorempp_genesymbol", "compound_names"]
        ].drop_duplicates().shape[0]
    )
    sample_counts = (
        df.groupby("sample")["ko"].nunique().sort_values(ascending=False).to_dict()
    )
    sample_text = "; ".join(f"{sample}: {count}" for sample, count in sample_counts.items())

    return [
        rf"\subsection{{{latex_escape(section['title'])}}}",
        "",
        rf"\textbf{{Combinacao:}} {latex_escape(section['isolates'])}.",
        "",
        rf"Foram avaliadas {unique_rows} entradas unicas KO/gene BioRemPP. "
        rf"O mapeamento recuperou {kegg_rows} entradas de genes KEGG especificas do organismo representativo.",
        "",
        rf"\textbf{{KOs unicos por isolado:}} {latex_escape(sample_text)}.",
        "",
        r"\begin{figure}[H]",
        r"\centering",
        rf"\includegraphics[width=0.95\textwidth]{{{section['figure']}}}",
        rf"\caption{{UpSet plot dos genes KO/gene unicos para {latex_escape(section['title'])}.}}",
        rf"\label{{fig:{section['combination']}:{section['target'].lower()}}}",
        r"\end{figure}",
        "",
    ]


def shared_features(root: Path) -> pd.DataFrame:
    source = root / "RESULTS" / "COMBINATIONS" / "combination_unique_ko_gene_by_isolate.csv"
    df = pd.read_csv(source)
    df["feature_key"] = df["ko"].astype(str) + "|" + df["genesymbol"].astype(str)
    grouped = (
        df.groupby(["feature_key", "ko", "genesymbol"], as_index=False)
        .agg(
            samples=("sample", lambda values: "; ".join(sorted(set(map(str, values))))),
            target_groups=("target_group", lambda values: "; ".join(sorted(set(map(str, values))))),
            compound_names=("compound_names", lambda values: "; ".join(sorted(set(map(str, values))))),
            n_samples=("sample", "nunique"),
        )
        .sort_values(["ko", "genesymbol"])
    )
    return grouped[grouped["n_samples"] > 1].drop(columns=["feature_key", "n_samples"])


def shared_features_section(df: pd.DataFrame) -> list[str]:
    lines = [
        r"\section{Pares KO/gene compartilhados}",
        "",
        rf"Foram identificados {len(df)} pares KO/gene presentes em mais de um isolado. "
        "Esses pares nao foram priorizados nas tabelas de genes unicos, mas ficam registrados "
        "como informacao de redundancia funcional para apoiar decisoes de substituicao ou "
        "interpretacao do consorcio.",
        "",
        r"\scriptsize",
        r"\begin{longtable}{>{\centering\arraybackslash}p{1.6cm}>{\raggedright\arraybackslash}p{2.4cm}>{\raggedright\arraybackslash}p{3.0cm}>{\raggedright\arraybackslash}p{2.6cm}>{\raggedright\arraybackslash}p{5.2cm}}",
        r"\caption{Pares KO/gene compartilhados entre isolados}\label{tab:shared_ko_gene_pairs}\\",
        r"\toprule",
        r"KO & Gene BioRemPP & Isolados & Alvos & Compostos associados \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        r"KO & Gene BioRemPP & Isolados & Alvos & Compostos associados \\",
        r"\midrule",
        r"\endhead",
    ]
    for _, row in df.iterrows():
        lines.append(
            " & ".join(
                [
                    latex_escape(row["ko"]),
                    latex_escape(row["genesymbol"]),
                    latex_escape(row["samples"]),
                    latex_escape(row["target_groups"]),
                    latex_escape(row["compound_names"]),
                ]
            )
            + r" \\"
        )
    lines.extend([r"\bottomrule", r"\end{longtable}", r"\normalsize", ""])
    return lines


def build_report(root: Path) -> str:
    lines = [
        r"\documentclass[11pt,a4paper]{article}",
        r"\usepackage[utf8]{inputenc}",
        r"\usepackage[T1]{fontenc}",
        r"\usepackage[margin=2.0cm]{geometry}",
        r"\usepackage{graphicx}",
        r"\usepackage{float}",
        r"\usepackage{booktabs}",
        r"\usepackage{longtable}",
        r"\usepackage{array}",
        r"\usepackage{pdflscape}",
        r"\usepackage{hyperref}",
        r"\hypersetup{colorlinks=true,linkcolor=blue,urlcolor=blue}",
        r"\setlength{\LTpre}{6pt}",
        r"\setlength{\LTpost}{6pt}",
        r"\title{Analise de genes unicos BioRemPP por consorcio}",
        r"\date{}",
        r"\begin{document}",
        r"\maketitle",
        "",
        r"\section{Criterio de mapeamento}",
        "",
        "Cada entrada unica foi definida pelo par KO e gene symbol do BioRemPP dentro de cada combinacao. "
        "Em seguida, cada KO foi consultado contra o organismo KEGG representativo mais compativel com a "
        "taxonomia oficial do isolado. Entradas sem gene KEGG indicam que o KO unico nao foi encontrado "
        "no organismo representativo usado.",
        "",
        r"\section{Resultados por combinacao}",
        "",
    ]

    total_rows = 0
    for section in SECTIONS:
        df = read_section_data(root, section)
        total_rows += len(df)
        lines.extend(section_summary(df, section))
        lines.extend(
            table_for_section(
                df,
                f"Genes unicos mapeados para {section['title']}",
                f"tab:{section['combination']}:{section['target'].lower()}",
            )
        )

    shared = shared_features(root)
    shared_output = root / "RESULTS" / "KEGG_NCBI_CONVERSION" / "shared_ko_gene_pairs.csv"
    shared.to_csv(shared_output, index=False)

    lines.extend(
        [
            r"\section{Arquivos de origem}",
            "",
            r"\begin{itemize}",
            r"\item Figuras: arquivos PNG posicionados na mesma pasta deste documento \texttt{.tex}.",
            r"\item Tabelas por consorcio: arquivos CSV segmentados por combinacao.",
            r"\item Total de linhas tabuladas neste documento: "
            + str(total_rows),
            r"\end{itemize}",
            "",
        ]
    )
    lines.extend(shared_features_section(shared))
    lines.extend([r"\end{document}", ""])
    return "\n".join(lines)


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    global_output_dir = root / "RESULTS" / "KEGG_NCBI_CONVERSION" / "BY_CONSORTIUM_GLOBAL_UNIQUE"
    global_output_dir.mkdir(parents=True, exist_ok=True)
    for old_file in global_output_dir.glob("*.csv"):
        old_file.unlink()
    for section in SECTIONS:
        df = read_section_data(root, section)
        df.to_csv(
            global_output_dir
            / f"{section['combination']}_{section['target'].lower()}_global_unique_mapping_summary.csv",
            index=False,
        )
    output = root / "unique_genes_consortia_report.tex"
    output.write_text(build_report(root), encoding="utf-8")


if __name__ == "__main__":
    main()
