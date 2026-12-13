from __future__ import annotations

import csv
import math
from collections import OrderedDict, defaultdict
from pathlib import Path

import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
INPUT = HERE.parent / "TABLE_RESULTS" / "BioRemPP_Results (9).csv"
OUTPUT = HERE / "FULL_UNIVERSE_BD1_BD54_BD61"
TARGETS = {"BD1", "BD54", "BD61"}
CLASSES = ("Aliphatic", "Aromatic", "Polyaromatic")


def load_class_data(target_class: str):
    profiles: OrderedDict[str, set[str]] = OrderedDict()
    compound_kos: dict[str, set[str]] = defaultdict(set)
    sample_compound_rows: set[tuple[str, str]] = set()

    with INPUT.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            sample = (row.get("Sample") or "").strip()
            cls = (row.get("compoundclass") or "").strip()
            compound = (row.get("compoundname") or "").strip()
            ko = (row.get("ko") or "").strip()
            if not sample or cls != target_class or not compound:
                continue
            profiles.setdefault(sample, set()).add(compound)
            sample_compound_rows.add((sample, compound))
            if ko:
                compound_kos[compound].add(ko)

    return profiles, compound_kos, sample_compound_rows


def build_groups(profiles: OrderedDict[str, set[str]]):
    signature_to_group: dict[frozenset[str], dict[str, object]] = {}
    groups: list[dict[str, object]] = []
    for sample, compounds in profiles.items():
        signature = frozenset(compounds)
        if signature not in signature_to_group:
            group = {
                "label": f"Group {len(groups) + 1}",
                "compounds": set(compounds),
                "samples": [],
            }
            signature_to_group[signature] = group
            groups.append(group)
        signature_to_group[signature]["samples"].append(sample)
    return groups


def minimize_groups(groups: list[dict[str, object]], all_compounds: set[str]):
    # Mirrors the UC-8.1 callback: scan lexicographically sorted group labels,
    # take the first group with the largest marginal coverage, then repeat.
    remaining = set(all_compounds)
    available = sorted(groups, key=lambda g: g["label"])
    selected: list[dict[str, object]] = []
    while remaining:
        best_group = None
        best_gain = -1
        for group in available:
            gain = len(remaining & group["compounds"])
            if gain > best_gain:
                best_gain = gain
                best_group = group
        if best_group is None or best_gain <= 0:
            break
        best_group = {**best_group, "new_compounds": remaining & best_group["compounds"]}
        selected.append(best_group)
        remaining -= best_group["compounds"]
        available = [g for g in available if g["label"] != best_group["label"]]
    return selected, remaining


def plot_target_isolates(
    target_class: str,
    profiles: OrderedDict[str, set[str]],
    compound_kos: dict[str, set[str]],
    groups: list[dict[str, object]],
    selected: list[dict[str, object]],
    all_compounds: set[str],
) -> None:
    # Show the three requested isolates together, while carrying their UC-8.1
    # guild identity and global greedy-cover status into the x-axis labels.
    group_by_sample = {
        sample: group for group in groups for sample in group["samples"]
    }
    selected_order = {group["label"]: order for order, group in enumerate(selected, 1)}
    compounds = sorted(set().union(*(profiles[sample] for sample in TARGETS)))
    y_position = {compound: index for index, compound in enumerate(compounds)}
    ko_values = [len(compound_kos.get(compound, set())) for compound in compounds]
    cmin = min(ko_values) if ko_values else 0
    cmax = max(ko_values) if ko_values else 1
    if cmax == cmin:
        cmax = cmin + 1

    fig, axis = plt.subplots(figsize=(9.6, max(8, min(15, len(compounds) * 0.19))))
    scatter = None
    for x, sample in enumerate(("BD1", "BD54", "BD61")):
        for compound in sorted(profiles[sample]):
            scatter = axis.scatter(
                x,
                y_position[compound],
                c=[len(compound_kos.get(compound, set()))],
                cmap="Greens",
                vmin=cmin,
                vmax=cmax,
                s=48,
                alpha=0.9,
                edgecolors="none",
            )
    axis.set_xticks(range(3))
    tick_labels = []
    for sample in ("BD1", "BD54", "BD61"):
        group = group_by_sample[sample]
        order = selected_order.get(group["label"])
        status = f"selected #{order}" if order else "not selected"
        members = ", ".join(group["samples"])
        tick_labels.append(f"{sample}\n{group['label']} ({status})\nGuild: {members}")
    axis.set_xticklabels(tick_labels, fontsize=8, ha="center")
    axis.set_xlim(-0.5, 2.5)
    axis.set_yticks(range(len(compounds)))
    axis.set_yticklabels(compounds, fontsize=7)
    axis.set_ylim(len(compounds) - 0.5, -0.5)
    axis.set_ylabel("Compound Names")
    axis.set_xlabel("Target isolates and their UC-8.1 guilds")
    axis.grid(axis="y", color="#e5e5e5", linewidth=0.5, zorder=0)
    axis.tick_params(axis="y", length=0)
    fig.suptitle(f"UC-8.1 Target Isolate Profiles: {target_class}", fontsize=14, y=0.985)
    fig.text(
        0.5,
        0.94,
        f"Global minimum-cover result: {len(selected)} guilds | {len(all_compounds)} compounds | "
        f"100% coverage; points show compounds annotated for each target isolate",
        ha="center",
        va="center",
        fontsize=8,
        color="#73808a",
    )
    colorbar = fig.colorbar(scatter, ax=axis, fraction=0.045, pad=0.035)
    colorbar.set_label("Unique KO Count", fontsize=9)
    colorbar.ax.tick_params(labelsize=8)
    fig.subplots_adjust(left=0.34, right=0.88, top=0.89, bottom=0.2)
    fig.savefig(OUTPUT / f"uc81_{target_class.lower()}_BD1_BD54_BD61.png", dpi=240, bbox_inches="tight")
    plt.close(fig)


def write_csv(path: Path, rows: list[dict[str, object]], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    summaries: list[dict[str, object]] = []
    target_rows: list[dict[str, object]] = []

    for target_class in CLASSES:
        profiles, compound_kos, sample_compound_rows = load_class_data(target_class)
        groups = build_groups(profiles)
        all_compounds = set().union(*profiles.values()) if profiles else set()
        selected, uncovered = minimize_groups(groups, all_compounds)
        if uncovered:
            raise RuntimeError(f"{target_class}: {len(uncovered)} compounds remain uncovered")
        missing_targets = TARGETS - set(profiles)
        if missing_targets:
            raise RuntimeError(f"{target_class}: missing targets {sorted(missing_targets)}")
        plot_target_isolates(target_class, profiles, compound_kos, groups, selected, all_compounds)

        selected_by_label = {group["label"]: order for order, group in enumerate(selected, 1)}
        new_by_label = {group["label"]: group["new_compounds"] for group in selected}
        for group in groups:
            order = selected_by_label.get(group["label"], "")
            for sample in sorted(set(group["samples"]) & TARGETS):
                target_rows.append(
                    {
                        "compoundclass": target_class,
                        "sample": sample,
                        "guild_id": group["label"],
                        "guild_members": ";".join(group["samples"]),
                        "member_count": len(group["samples"]),
                        "compound_count": len(group["compounds"]),
                        "selected_by_uc81": bool(order),
                        "selection_order": order,
                        "new_compounds_at_selection": len(new_by_label.get(group["label"], set())),
                    }
                )
        selected_compounds = set().union(*(group["compounds"] for group in selected)) if selected else set()
        selected_sample_count = len({sample for group in selected for sample in group["samples"]})
        summaries.append(
            {
                "compoundclass": target_class,
                "annotated_isolates": len(profiles),
                "candidate_guilds": len(groups),
                "selected_guilds": len(selected),
                "selected_isolates": len({sample for group in selected for sample in group["samples"]}),
                "unique_compounds": len(all_compounds),
                "covered_compounds": len(selected_compounds),
                "coverage_percent": round(100 * len(selected_compounds) / len(all_compounds), 2) if all_compounds else 0,
            }
        )

    write_csv(OUTPUT / "uc81_full_summary.csv", summaries, list(summaries[0]))
    write_csv(OUTPUT / "uc81_target_isolate_guilds.csv", target_rows, list(target_rows[0]))
    print(f"Outputs written to {OUTPUT}")
    for row in summaries:
        print(row)
    for row in target_rows:
        print(row)


if __name__ == "__main__":
    main()
