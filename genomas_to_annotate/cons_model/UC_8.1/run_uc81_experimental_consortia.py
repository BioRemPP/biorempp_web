from __future__ import annotations

import csv
from collections import OrderedDict, defaultdict
from pathlib import Path

import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INPUT = HERE.parent / "TABLE_RESULTS" / "BioRemPP_Results (9).csv"
ISOLATE_FILES = ROOT / "MANUSCRIPT" / "ISOLATES_GENOMES"
TARGET_FILES = {
    "Aliphatic": ISOLATE_FILES / "aliphatic_consortium.txt",
    "Polyaromatic": ISOLATE_FILES / "polyaromatic_consortium.txt",
}
CONTROL_FILE = ISOLATE_FILES / "negative_control_consortium.txt"
OUTPUT = HERE / "FINAL_EXPERIMENTAL_CONSORTIA"


def read_isolate_ids(path: Path) -> tuple[str, ...]:
    identifiers = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.startswith(">"):
            continue
        header = line[1:].strip()
        isolate_id = header.rsplit("_", 1)[-1]
        if not isolate_id or isolate_id == header:
            raise ValueError(f"Could not parse isolate ID from FASTA header: {line}")
        identifiers.append(isolate_id)
    if not identifiers or len(identifiers) != len(set(identifiers)):
        raise ValueError(f"No isolate headers or duplicate IDs in {path}")
    return tuple(identifiers)


def load_class_data(target_class: str, excluded_samples: set[str]):
    profiles: OrderedDict[str, set[str]] = OrderedDict()
    compound_kos: dict[str, set[str]] = defaultdict(set)

    with INPUT.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            sample = (row.get("Sample") or "").strip()
            compound_class = (row.get("compoundclass") or "").strip()
            compound = (row.get("compoundname") or "").strip()
            ko = (row.get("ko") or "").strip()
            if not sample or sample in excluded_samples or compound_class != target_class or not compound:
                continue
            profiles.setdefault(sample, set()).add(compound)
            if ko:
                compound_kos[compound].add(ko)
    return profiles, compound_kos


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
    # Reproduce the UC-8.1 greedy cover and its lexical tie-breaking behavior.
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


def plot_class(
    target_class: str,
    targets: tuple[str, ...],
    profiles: OrderedDict[str, set[str]],
    compound_kos: dict[str, set[str]],
    groups: list[dict[str, object]],
    selected: list[dict[str, object]],
    all_compounds: set[str],
):
    group_by_sample = {sample: group for group in groups for sample in group["samples"]}
    missing_targets = set(targets) - set(group_by_sample)
    if missing_targets:
        raise ValueError(f"{target_class}: isolates absent from BioRemPP results: {sorted(missing_targets)}")

    selected_by_label = {group["label"]: order for order, group in enumerate(selected, 1)}
    displayed_by_label = {group["label"]: group for group in selected}
    target_groups = {
        group_by_sample[sample]["label"]: group_by_sample[sample]
        for sample in targets
    }
    displayed_by_label.update(target_groups)
    selected_labels = sorted(group["label"] for group in selected)
    target_only_labels = sorted(set(target_groups) - set(selected_labels))
    displayed_labels = selected_labels + target_only_labels
    displayed_groups = [displayed_by_label[label] for label in displayed_labels]

    compounds = sorted(all_compounds)
    y_position = {compound: index for index, compound in enumerate(compounds)}
    ko_counts = [len(compound_kos.get(compound, set())) for compound in compounds]
    cmin = min(ko_counts, default=0)
    cmax = max(ko_counts, default=1)
    if cmax == cmin:
        cmax += 1

    figure_width = max(11, 2.9 * len(displayed_groups) + 4)
    figure_height = max(8, min(13, len(compounds) * 0.18))
    fig, axes_grid = plt.subplots(
        1,
        len(displayed_groups),
        figsize=(figure_width, figure_height),
        sharey=True,
        squeeze=False,
    )
    axes = axes_grid[0]
    scatter = None
    displayed_rows = []
    target_set = set(targets)

    for axis, group in zip(axes, displayed_groups):
        members = group["samples"]
        xs, ys, colors = [], [], []
        for x, sample in enumerate(members):
            for compound in sorted(profiles[sample]):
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
            s=34,
            edgecolors="none",
            alpha=0.9,
        )

        selection_order = selected_by_label.get(group["label"])
        target_only = selection_order is None
        axis.set_title(f"{group['label']}*" if target_only else group["label"], fontsize=9, pad=7)
        axis.set_xticks(range(len(members)))
        axis.set_xticklabels(members, rotation=48, ha="right", fontsize=8)
        axis.set_xlim(-0.5, len(members) - 0.5)
        axis.grid(axis="y", color="#e5e5e5", linewidth=0.45, zorder=0)
        axis.tick_params(axis="y", length=0)
        for tick, sample in zip(axis.get_xticklabels(), members):
            if sample in target_set:
                tick.set_color("#b02c2c")
                tick.set_fontweight("bold")

        displayed_rows.append(
            {
                "compoundclass": target_class,
                "guild_id": group["label"],
                "display_reason": "target_guild_outside_minimum_cover" if target_only else "global_minimum_cover",
                "global_selection_order": selection_order or "",
                "guild_members": ";".join(members),
                "member_count": len(members),
                "compound_count": len(group["compounds"]),
                "test_isolates_in_guild": ";".join(sample for sample in members if sample in target_set),
            }
        )

    axes[0].set_yticks(range(len(compounds)))
    axes[0].set_yticklabels(compounds, fontsize=7)
    axes[0].set_ylim(len(compounds) - 0.5, -0.5)
    axes[0].set_ylabel("Compound Names")
    for axis in axes[1:]:
        axis.tick_params(labelleft=False)
    fig.supxlabel("Samples", fontsize=9, y=0.055)

    global_samples = {sample for group in selected for sample in group["samples"]}
    target_only_count = len(target_only_labels)
    subtitle = (
        f"Minimal Coverage: {len(selected)} functional guilds | {len(global_samples)} samples | "
        f"{len(all_compounds)} compounds | Class: {target_class} | "
        f"{len(targets)} test isolates highlighted | controls excluded"
    )
    if target_only_count:
        subtitle += f" | * {target_only_count} target guild(s) outside global cover"
    fig.suptitle(f"Minimal Sample-Group Visualization: {target_class}", fontsize=14, y=0.985)
    fig.text(0.5, 0.94, subtitle, ha="center", fontsize=9, color="#73808a")
    fig.subplots_adjust(left=0.22, right=0.94, top=0.88, bottom=0.25, wspace=0.16)
    colorbar_axis = fig.add_axes([0.955, 0.25, 0.012, 0.56])
    colorbar = fig.colorbar(scatter, cax=colorbar_axis)
    colorbar.ax.set_title("Unique\nKO Count", fontsize=9, pad=7)
    colorbar.ax.tick_params(labelsize=8)
    output_stem = OUTPUT / f"uc81_{target_class.lower()}_official_style"
    fig.savefig(output_stem.with_suffix(".png"), dpi=240, bbox_inches="tight")
    fig.savefig(output_stem.with_suffix(".svg"), bbox_inches="tight")
    plt.close(fig)
    return displayed_rows


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        raise ValueError(f"Refusing to write an empty table: {path}")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    targets_by_class = {
        target_class: read_isolate_ids(path)
        for target_class, path in TARGET_FILES.items()
    }
    controls = set(read_isolate_ids(CONTROL_FILE))
    if any(controls & set(targets) for targets in targets_by_class.values()):
        raise ValueError("A negative-control isolate is also listed in a test consortium")

    summary_rows = []
    target_rows = []
    displayed_rows = []
    for target_class, targets in targets_by_class.items():
        profiles, compound_kos = load_class_data(target_class, controls)
        groups = build_groups(profiles)
        all_compounds = set().union(*profiles.values()) if profiles else set()
        selected, uncovered = minimize_groups(groups, all_compounds)
        if uncovered:
            raise RuntimeError(f"{target_class}: UC-8.1 left {len(uncovered)} compounds uncovered")

        displayed_rows.extend(
            plot_class(
                target_class, targets, profiles, compound_kos, groups, selected, all_compounds
            )
        )
        group_by_sample = {sample: group for group in groups for sample in group["samples"]}
        selected_order = {group["label"]: order for order, group in enumerate(selected, 1)}
        new_compounds = {group["label"]: group["new_compounds"] for group in selected}
        for sample in targets:
            group = group_by_sample[sample]
            order = selected_order.get(group["label"], "")
            target_rows.append(
                {
                    "compoundclass": target_class,
                    "test_isolate": sample,
                    "guild_id": group["label"],
                    "all_guild_members": ";".join(group["samples"]),
                    "guild_member_count": len(group["samples"]),
                    "compounds_in_guild": len(group["compounds"]),
                    "selected_in_global_minimum_cover": bool(order),
                    "global_selection_order": order,
                    "new_compounds_at_selection": len(new_compounds.get(group["label"], set())),
                }
            )

        global_samples = {sample for group in selected for sample in group["samples"]}
        displayed_labels = {row["guild_id"] for row in displayed_rows if row["compoundclass"] == target_class}
        summary_rows.append(
            {
                "compoundclass": target_class,
                "isolates_after_control_exclusion": len(profiles),
                "excluded_control_isolates": ";".join(sorted(controls)),
                "test_isolates": ";".join(targets),
                "candidate_guilds": len(groups),
                "minimum_cover_guilds": len(selected),
                "minimum_cover_isolates": len(global_samples),
                "displayed_guild_facets": len(displayed_labels),
                "unique_compounds": len(all_compounds),
                "covered_compounds": len(all_compounds - uncovered),
                "coverage_percent": 100.0 if all_compounds else 0.0,
            }
        )

    write_csv(OUTPUT / "uc81_experimental_test_isolate_guilds.csv", target_rows)
    write_csv(OUTPUT / "uc81_experimental_displayed_guilds.csv", displayed_rows)
    write_csv(OUTPUT / "uc81_experimental_summary.csv", summary_rows)
    print(f"Outputs written to {OUTPUT}")
    for row in summary_rows:
        print(row)
    print(f"Test isolates read from TXT: {targets_by_class}")
    print(f"Controls read from TXT and excluded: {sorted(controls)}")


if __name__ == "__main__":
    main()
