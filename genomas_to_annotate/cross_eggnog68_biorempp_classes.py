from __future__ import annotations

import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parent
EGGNOG = ROOT / "eggnog 68 isolados ko.txt"
BIOREMPP = ROOT.parent / "src" / "data" / "databases" / "biorempp_db.csv"
OUT = ROOT / "figure_s2_biorempp_crosswalk"
CLASSES = ("Aliphatic", "Aromatic", "Polyaromatic")
COLORS = {"Aliphatic": "#2A9D8F", "Aromatic": "#E9A23B", "Polyaromatic": "#5267A8"}
SAMPLE_SUFFIX = re.compile(r"(?:^|_)(AP1BH01-1|(?:BD|BG|CB)\d+|E\d+|\d+)$", re.IGNORECASE)


def parse_isolate(header: str) -> tuple[str, str]:
    normalized = header.strip().lstrip(">")
    match = SAMPLE_SUFFIX.search(normalized)
    if not match:
        raise ValueError(f"No isolate/sample ID found in eggNOG header: {header}")
    sample_id = match.group(1)
    if sample_id.isdigit():
        sample_id = f"BD{sample_id}"
    organism = normalized[: match.start()].strip("_")
    return sample_id.upper(), organism.replace("_", " ")


def read_eggnog() -> list[dict[str, object]]:
    isolates: list[dict[str, object]] = []
    current: dict[str, object] | None = None
    with EGGNOG.open("r", encoding="utf-8-sig") as handle:
        for raw in handle:
            line = raw.strip()
            if not line:
                continue
            if line.startswith(">"):
                if current:
                    isolates.append(current)
                isolate_id, organism = parse_isolate(line)
                current = {"isolate_id": isolate_id, "organism": organism, "header": line[1:], "kos": []}
            elif current is not None:
                current["kos"].append(line.upper())
            else:
                raise ValueError("KO line appeared before the first isolate header")
    if current:
        isolates.append(current)
    ids = [row["isolate_id"] for row in isolates]
    if len(isolates) != 68 or len(set(ids)) != len(ids):
        raise ValueError(f"Expected 68 isolates with unique IDs; got {len(isolates)} rows and {len(set(ids))} IDs")
    return isolates


def read_biorempp() -> dict[str, dict[str, dict[str, set[str] | int]]]:
    annotations: dict[str, dict[str, dict[str, set[str] | int]]] = defaultdict(dict)
    with BIOREMPP.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter=";")
        required = {"ko", "compoundclass", "compoundname", "genesymbol", "enzyme_activity"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"BioRemPP database is missing columns: {sorted(missing)}")
        for row in reader:
            compound_class = (row.get("compoundclass") or "").strip()
            ko = (row.get("ko") or "").strip().upper()
            if compound_class not in CLASSES or not ko:
                continue
            entry = annotations[ko].setdefault(
                compound_class,
                {"compounds": set(), "gene_symbols": set(), "enzyme_activities": set(), "database_rows": 0},
            )
            for source, target in (("compoundname", "compounds"), ("genesymbol", "gene_symbols"),
                                   ("enzyme_activity", "enzyme_activities")):
                value = (row.get(source) or "").strip()
                if value:
                    entry[target].add(value)
            entry["database_rows"] += 1
    return annotations


def analyze(isolates: list[dict[str, object]], annotations: dict[str, dict[str, dict[str, object]]]):
    summary_rows = []
    detail_rows = []
    for isolate in isolates:
        ko_records = isolate["kos"]
        copies = Counter()
        class_record_counts = Counter()
        class_unique_kos: dict[str, set[str]] = {class_name: set() for class_name in CLASSES}
        matched_record_count = 0
        class_match_rows = 0
        for ko in ko_records:
            copies[ko] += 1
            mapping = annotations.get(ko, {})
            if any(mapping.get(class_name) for class_name in CLASSES):
                matched_record_count += 1
            for class_name in CLASSES:
                entry = mapping.get(class_name)
                if not entry:
                    continue
                class_match_rows += 1
                class_record_counts[class_name] += 1
                class_unique_kos[class_name].add(ko)
                detail_rows.append({
                    "isolate_id": isolate["isolate_id"],
                    "organism": isolate["organism"],
                    "eggNOG_header": isolate["header"],
                    "gene_record_copy": copies[ko],
                    "ko": ko,
                    "compoundclass": class_name,
                    "biorempp_compounds": "; ".join(sorted(entry["compounds"])),
                    "biorempp_gene_symbols": "; ".join(sorted(entry["gene_symbols"])),
                    "biorempp_enzyme_activities": "; ".join(sorted(entry["enzyme_activities"])),
                    "biorempp_database_rows_for_ko_class": entry["database_rows"],
                })
        summary = {
            "isolate_id": isolate["isolate_id"],
            "organism": isolate["organism"],
            "eggNOG_KO_gene_records": len(ko_records),
            "distinct_eggNOG_KOs": len(set(ko_records)),
            "BioRemPP_matched_gene_records_any_target_class": matched_record_count,
            "unmatched_gene_records": len(ko_records) - matched_record_count,
            "BioRemPP_gene_class_match_rows": class_match_rows,
        }
        for class_name in CLASSES:
            summary[f"{class_name}_gene_records"] = class_record_counts[class_name]
            summary[f"{class_name}_distinct_KOs"] = len(class_unique_kos[class_name])
        summary_rows.append(summary)
    return summary_rows, detail_rows


def save_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        raise ValueError(f"No rows to write to {path}")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def make_plot(rows: list[dict[str, object]]) -> None:
    x = np.arange(len(rows))
    fig, ax = plt.subplots(figsize=(22, 9))
    bottoms = np.zeros(len(rows), dtype=int)
    for class_name in CLASSES:
        values = np.array([row[f"{class_name}_distinct_KOs"] for row in rows], dtype=int)
        bars = ax.bar(
            x,
            values,
            bottom=bottoms,
            label=class_name,
            color=COLORS[class_name],
            edgecolor="white",
            linewidth=0.25,
        )
        ax.bar_label(
            bars,
            labels=[str(value) if value > 0 else "" for value in values],
            label_type="center",
            fontsize=6,
            color="white",
            fontweight="bold",
        )
        bottoms += values
    ax.set_xlim(-0.6, len(rows) - 0.4)
    ax.set_xticks(x)
    labels = [f"{row['organism']}\n({row['isolate_id']})" for row in rows]
    ax.set_xticklabels(labels, rotation=55, ha="right", rotation_mode="anchor", fontsize=7)
    ax.set_ylabel("Number of distinct BioRemPP-associated KOs")
    ax.set_xlabel("Isolate")
    ax.set_title("Distinct BioRemPP-associated KOs by isolate and compound class (n = 68)")
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", color="#d9dee5", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.legend(title="BioRemPP compound class", ncol=3, frameon=False, loc="upper right")
    fig.text(
        0.5,
        0.012,
        "Each segment counts distinct KO IDs per isolate and class. A KO associated with multiple classes "
        "is counted in each class; stacked totals are class memberships, not globally unique genes.",
        ha="center",
        fontsize=9,
        color="#58616b",
    )
    fig.subplots_adjust(left=0.07, right=0.99, top=0.92, bottom=0.34)
    fig.savefig(OUT / "biorempp_68_unique_ko_stacked_by_class.png", dpi=220, facecolor="white")
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    isolates = read_eggnog()
    annotations = read_biorempp()
    summary_rows, detail_rows = analyze(isolates, annotations)
    save_csv(OUT / "biorempp_68_class_gene_counts.csv", summary_rows)
    save_csv(OUT / "biorempp_68_eggnog_gene_biorempp_matches.csv", detail_rows)
    make_plot(summary_rows)
    print(f"isolates={len(isolates)}")
    print(f"matched_gene_record_rows={len(detail_rows)}")
    for class_name in CLASSES:
        values = [row[f"{class_name}_distinct_KOs"] for row in summary_rows]
        print(f"{class_name} distinct KOs: min={min(values)}, max={max(values)}, sum={sum(values)}")
    print(f"unique_ko_class_mappings={sum(len(classes) for classes in annotations.values())}")


if __name__ == "__main__":
    main()
