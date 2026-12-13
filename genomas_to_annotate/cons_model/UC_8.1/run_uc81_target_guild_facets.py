from __future__ import annotations

import csv
from collections import OrderedDict, defaultdict
from pathlib import Path

import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
INPUT = HERE.parent / "TABLE_RESULTS" / "BioRemPP_Results (9).csv"
OUTPUT = HERE / "FINAL_TARGET_GUILDS_BD1_BD54_BD61"
TARGETS = ("BD1", "BD54", "BD61")
CLASSES = ("Aliphatic", "Aromatic", "Polyaromatic")


def load_class_data(target_class: str):
    profiles: OrderedDict[str, set[str]] = OrderedDict()
    compound_kos: dict[str, set[str]] = defaultdict(set)
    with INPUT.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            sample = (row.get("Sample") or "").strip()
            cls = (row.get("compoundclass") or "").strip()
            compound = (row.get("compoundname") or "").strip()
            ko = (row.get("ko") or "").strip()
            if not sample or cls != target_class or not compound:
                continue
            profiles.setdefault(sample, set()).add(compound)
            if ko:
                compound_kos[compound].add(ko)
    return profiles, compound_kos


def make_groups(profiles: OrderedDict[str, set[str]]):
    signature_to_group: dict[frozenset[str], dict[str, object]] = {}
    groups = []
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
    # Match UC-8.1: greedily select the group with the largest marginal coverage;
    # ties follow lexicographic group-label order, as in the callback groupby.
    remaining = set(all_compounds)
    available = sorted(groups, key=lambda group: group["label"])
    selected = []
    while remaining:
        best_group = None
        best_gain = -1
        for group in available:
            gain = len(remaining & group["compounds"])
            if gain > best_gain:
                best_group, best_gain = group, gain
        if best_group is None or best_gain <= 0:
            break
        selected.append({**best_group, "new_compounds": remaining & best_group["compounds"]})
        remaining -= best_group["compounds"]
        available = [group for group in available if group["label"] != best_group["label"]]
    return selected, remaining


def plot_target_guilds(
    target_class: str,
    profiles: OrderedDict[str, set[str]],
    compound_kos: dict[str, set[str]],
    target_groups: list[dict[str, object]],
    selected: list[dict[str, object]],
    all_compounds: set[str],
) -> None:
    # Preserve every guild selected by the global UC-8.1 set-cover, then add
    # target guilds omitted by that cover so all three target isolates remain visible.
    displayed_by_label = {group["label"]: group for group in selected}
    displayed_by_label.update({group["label"]: group for group in target_groups})
    selected_labels_order = [group["label"] for group in selected]
    target_only_labels = sorted(set(displayed_by_label) - set(selected_labels_order))
    displayed_labels = selected_labels_order + target_only_labels
    displayed_groups = [displayed_by_label[label] for label in displayed_labels]
    compounds = sorted(all_compounds)
    y_position = {compound: index for index, compound in enumerate(compounds)}
    ko_values = [len(compound_kos.get(compound, set())) for compound in compounds]
    cmin, cmax = min(ko_values), max(ko_values)
    if cmin == cmax:
        cmax += 1

    fig, axes = plt.subplots(
        1,
        len(displayed_groups),
        figsize=(max(11, 2.9 * len(displayed_groups) + 4), max(8, min(13, len(compounds) * 0.18))),
        sharey=True,
        squeeze=False,
    )
    axes = axes[0]
    selected_order = {group["label"]: order for order, group in enumerate(selected, 1)}
    scatter = None
    selected_labels = {group["label"] for group in selected}
    for axis, group in zip(axes, displayed_groups):
        members = group["samples"]
        xs, ys, colors = [], [], []
        for x, sample in enumerate(members):
            for compound in profiles[sample]:
                xs.append(x)
                ys.append(y_position[compound])
                colors.append(len(compound_kos.get(compound, set())))
        scatter = axis.scatter(
            xs,
            ys,
            c=colors,
            cmap="Greens",
            vmin=cmin,
            vmax=cmax,
            s=32,
            edgecolors="none",
            alpha=0.9,
        )
        order = selected_order.get(group["label"])
        status = f"Selected #{order}" if order else "Target only"
        axis.set_title(f"{group['label']}\n{status}", fontsize=9, pad=7)
        axis.set_xticks(range(len(members)))
        axis.set_xticklabels(members, rotation=48, ha="right", fontsize=8)
        axis.set_xlim(-0.5, len(members) - 0.5)
        axis.grid(axis="y", color="#e5e5e5", linewidth=0.45, zorder=0)
        axis.tick_params(axis="y", length=0)
        for tick, sample in zip(axis.get_xticklabels(), members):
            if sample in TARGETS:
                tick.set_color("#b02c2c")
                tick.set_fontweight("bold")
    axes[0].set_yticks(range(len(compounds)))
    axes[0].set_yticklabels(compounds, fontsize=7)
    axes[0].set_ylim(len(compounds) - 0.5, -0.5)
    axes[0].set_ylabel("Compound Names")
    for axis in axes[1:]:
        axis.tick_params(labelleft=False)
    fig.supxlabel("Isolates in guild", fontsize=9, y=0.055)

    fig.suptitle(f"UC-8.1 | Minimal Sample-Group Visualization: {target_class}", fontsize=14, y=0.985)
    fig.text(
        0.5,
        0.94,
        f"Minimal coverage: {len(selected)} functional guilds | "
        f"{len({sample for group in selected for sample in group['samples']})} samples | "
        f"{len(all_compounds)} compounds | Class: {target_class} | "
        f"Target guilds added when absent from cover: {len(set(displayed_by_label) - selected_labels)}",
        ha="center",
        fontsize=9,
        color="#73808a",
    )
    fig.subplots_adjust(left=0.22, right=0.94, top=0.88, bottom=0.25, wspace=0.16)
    colorbar_axis = fig.add_axes([0.955, 0.25, 0.012, 0.56])
    colorbar = fig.colorbar(scatter, cax=colorbar_axis)
    colorbar.ax.set_title("Unique\nKO Count", fontsize=9, pad=7)
    colorbar.ax.tick_params(labelsize=8)
    fig.savefig(OUTPUT / f"uc81_{target_class.lower()}_target_guild_facets.png", dpi=240)
    plt.close(fig)


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    summaries = []
    target_rows = []
    for target_class in CLASSES:
        profiles, compound_kos = load_class_data(target_class)
        absent = set(TARGETS) - set(profiles)
        if absent:
            raise ValueError(f"{target_class}: target isolates absent from BioRemPP: {sorted(absent)}")
        groups = make_groups(profiles)
        all_compounds = set().union(*profiles.values())
        selected, uncovered = minimize_groups(groups, all_compounds)
        if uncovered:
            raise RuntimeError(f"{target_class}: {len(uncovered)} compounds remain uncovered")
        group_for_sample = {
            sample: group for group in groups for sample in group["samples"]
        }
        target_groups_by_label = {
            group_for_sample[sample]["label"]: group_for_sample[sample]
            for sample in TARGETS
        }
        target_groups = list(target_groups_by_label.values())
        plot_target_guilds(
            target_class,
            profiles,
            compound_kos,
            target_groups,
            selected,
            all_compounds,
        )
        selected_order = {group["label"]: order for order, group in enumerate(selected, 1)}
        new_compounds = {group["label"]: group["new_compounds"] for group in selected}
        for sample in TARGETS:
            group = group_for_sample[sample]
            order = selected_order.get(group["label"], "")
            target_rows.append(
                {
                    "compoundclass": target_class,
                    "target_isolate": sample,
                    "guild_id": group["label"],
                    "all_guild_members": ";".join(group["samples"]),
                    "guild_member_count": len(group["samples"]),
                    "compounds_in_guild": len(group["compounds"]),
                    "selected_in_global_cover": bool(order),
                    "global_selection_order": order,
                    "new_compounds_at_selection": len(new_compounds.get(group["label"], set())),
                }
            )
        summaries.append(
            {
                "compoundclass": target_class,
                "annotated_isolates": len(profiles),
                "candidate_guilds": len(groups),
                "global_selected_guilds": len(selected),
                "global_selected_isolates": len({sample for group in selected for sample in group["samples"]}),
                "global_unique_compounds": len(all_compounds),
                "global_covered_compounds": len(all_compounds - uncovered),
                "coverage_percent": 100.0,
                "displayed_guild_facets": len({group["label"] for group in selected} | {group["label"] for group in target_groups}),
            }
        )
    write_csv(OUTPUT / "uc81_target_guild_facets.csv", target_rows)
    write_csv(OUTPUT / "uc81_global_coverage_summary.csv", summaries)
    for row in summaries:
        print(row)
    for row in target_rows:
        print(row)


if __name__ == "__main__":
    main()
