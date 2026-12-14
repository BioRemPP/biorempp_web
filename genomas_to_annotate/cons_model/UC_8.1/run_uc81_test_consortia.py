from __future__ import annotations

import csv
from collections import OrderedDict, defaultdict
from pathlib import Path

import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
INPUT = HERE.parent / "TABLE_RESULTS" / "BioRemPP_Results (9).csv"
OUTPUT = HERE / "FINAL_TEST_CONSORTIA"

# Final test compositions stated in the objective of the curated selection report.
TARGETS_BY_CLASS = {
    "Aliphatic": ("BD127", "E7", "BD117"),
    "Polyaromatic": ("BD120", "BD158", "BD117"),
}
CONTROL_ISOLATES = {"BD2", "BD161", "BD147"}


def load_class_data(target_class: str, allowed_samples: set[str] | None = None):
    profiles: OrderedDict[str, set[str]] = OrderedDict()
    compound_kos: dict[str, set[str]] = defaultdict(set)
    controls_found: set[str] = set()

    with INPUT.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            sample = (row.get("Sample") or "").strip()
            if sample in CONTROL_ISOLATES:
                controls_found.add(sample)
                continue
            if allowed_samples is not None and sample not in allowed_samples:
                continue

            compound_class = (row.get("compoundclass") or "").strip()
            compound = (row.get("compoundname") or "").strip()
            ko = (row.get("ko") or "").strip()
            if not sample or compound_class != target_class or not compound:
                continue
            profiles.setdefault(sample, set()).add(compound)
            if ko:
                compound_kos[compound].add(ko)

    return profiles, compound_kos, controls_found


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
    # UC-8.1 greedy minimum-cover behavior, including lexical tie-breaking.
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
    profiles: OrderedDict[str, set[str]],
    compound_kos: dict[str, set[str]],
    groups: list[dict[str, object]],
    selected: list[dict[str, object]],
    all_compounds: set[str],
) -> list[dict[str, object]]:
    targets = set(TARGETS_BY_CLASS[target_class])
    group_by_sample = {
        sample: group for group in groups for sample in group["samples"]
    }
    missing = targets - set(group_by_sample)
    if missing:
        raise ValueError(f"{target_class}: target isolates not found in the filtered data: {sorted(missing)}")

    selected_by_label = {group["label"]: order for order, group in enumerate(selected, 1)}
    displayed_by_label = {group["label"]: group for group in selected}
    target_groups = {group_by_sample[sample]["label"]: group_by_sample[sample] for sample in TARGETS_BY_CLASS[target_class]}
    displayed_by_label.update(target_groups)
    selected_labels = sorted(group["label"] for group in selected)
    target_only_labels = sorted(set(displayed_by_label) - set(selected_labels))
    displayed_labels = selected_labels + target_only_labels
    displayed_groups = [displayed_by_label[label] for label in displayed_labels]

    compounds = sorted(all_compounds)
    y_position = {compound: index for index, compound in enumerate(compounds)}
    ko_counts = [len(compound_kos.get(compound, set())) for compound in compounds]
    cmin = min(ko_counts, default=0)
    cmax = max(ko_counts, default=1)
    if cmax == cmin:
        cmax += 1

    figure_height = max(8, min(13, len(compounds) * 0.18))
    figure_width = max(11, 2.9 * len(displayed_groups) + 4)
    fig, axes_grid = plt.subplots(
        1,
        len(displayed_groups),
        figsize=(figure_width, figure_height),
        sharey=True,
        squeeze=False,
    )
    axes = axes_grid[0]
    scatter = None
    display_rows = []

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
        status = f"Minimum cover #{selection_order}" if selection_order else "Target guild"
        axis.set_title(f"{group['label']}\n{status}", fontsize=9, pad=7)
        axis.set_xticks(range(len(members)))
        axis.set_xticklabels(members, rotation=48, ha="right", fontsize=8)
        axis.set_xlim(-0.5, len(members) - 0.5)
        axis.grid(axis="y", color="#e5e5e5", linewidth=0.45, zorder=0)
        axis.tick_params(axis="y", length=0)
        for tick, sample in zip(axis.get_xticklabels(), members):
            if sample in targets:
                tick.set_color("#b02c2c")
                tick.set_fontweight("bold")

        display_rows.append(
            {
                "compoundclass": target_class,
                "guild_id": group["label"],
                "display_reason": "global_minimum_cover" if selection_order else "contains_test_isolate",
                "global_selection_order": selection_order or "",
                "guild_members": ";".join(members),
                "member_count": len(members),
                "compound_count": len(group["compounds"]),
                "test_isolates_in_guild": ";".join(sample for sample in members if sample in targets),
            }
        )

    axes[0].set_yticks(range(len(compounds)))
    axes[0].set_yticklabels(compounds, fontsize=7)
    axes[0].set_ylim(len(compounds) - 0.5, -0.5)
    axes[0].set_ylabel("Compound Names")
    for axis in axes[1:]:
        axis.tick_params(labelleft=False)
    fig.supxlabel("Isolates in guild (test-consortium members highlighted in red)", fontsize=9, y=0.055)

    global_samples = {sample for group in selected for sample in group["samples"]}
    fig.suptitle(f"UC-8.1 | Minimal Sample-Group Visualization: {target_class}", fontsize=14, y=0.985)
    fig.text(
        0.5,
        0.94,
        f"Metal-annotated cohort: {len(profiles)} isolates | minimum cover: "
        f"{len(selected)} guilds, {len(global_samples)} isolates, {len(all_compounds)} compounds | "
        f"100% coverage | "
        f"{len(targets)} test isolates highlighted; negative controls excluded",
        ha="center",
        fontsize=9,
        color="#73808a",
    )
    fig.subplots_adjust(left=0.22, right=0.94, top=0.88, bottom=0.25, wspace=0.16)
    colorbar_axis = fig.add_axes([0.955, 0.25, 0.012, 0.56])
    colorbar = fig.colorbar(scatter, cax=colorbar_axis)
    colorbar.ax.set_title("Unique\nKO Count", fontsize=9, pad=7)
    colorbar.ax.tick_params(labelsize=8)
    fig.savefig(OUTPUT / f"uc81_{target_class.lower()}_test_consortia.png", dpi=240, bbox_inches="tight")
    plt.close(fig)
    return display_rows


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        raise ValueError(f"Refusing to write an empty table: {path}")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    summary_rows = []
    target_rows = []
    display_rows = []
    controls_found_by_class = {}

    metal_profiles, _, metal_controls_found = load_class_data("Metal")
    metal_compounds = set().union(*metal_profiles.values()) if metal_profiles else set()
    metal_groups = build_groups(metal_profiles)
    metal_selected, metal_uncovered = minimize_groups(metal_groups, metal_compounds)
    if metal_uncovered:
        raise RuntimeError(f"Metal eligibility step left {len(metal_uncovered)} compounds uncovered")
    metal_minimum_cover_isolates = {
        sample for group in metal_selected for sample in group["samples"]
    }
    metal_eligible_isolates = set(metal_profiles)
    if not metal_eligible_isolates:
        raise RuntimeError("The UC-8.1 Metal minimum-cover result contains no eligible isolates")

    for target_class, targets in TARGETS_BY_CLASS.items():
        profiles, compound_kos, controls_found = load_class_data(
            target_class, allowed_samples=metal_eligible_isolates
        )
        controls_found_by_class[target_class] = controls_found
        groups = build_groups(profiles)
        all_compounds = set().union(*profiles.values()) if profiles else set()
        selected, uncovered = minimize_groups(groups, all_compounds)
        if uncovered:
            raise RuntimeError(f"{target_class}: UC-8.1 left {len(uncovered)} compounds uncovered")

        class_display_rows = plot_class(
            target_class, profiles, compound_kos, groups, selected, all_compounds
        )
        display_rows.extend(class_display_rows)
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
        summary_rows.append(
            {
                "compoundclass": target_class,
                "metal_eligible_isolates": len(metal_eligible_isolates),
                "metal_minimum_cover_guilds": len(metal_selected),
                "metal_minimum_cover_isolates": len(metal_minimum_cover_isolates),
                "analysis_isolates_after_metal_and_control_filter": len(profiles),
                "excluded_controls_found": ";".join(sorted(controls_found)),
                "test_isolates": ";".join(targets),
                "candidate_guilds": len(groups),
                "minimum_cover_guilds": len(selected),
                "minimum_cover_isolates": len(global_samples),
                "displayed_guild_facets": len(class_display_rows),
                "unique_compounds": len(all_compounds),
                "covered_compounds": len(all_compounds - uncovered),
                "coverage_percent": 100.0 if all_compounds else 0.0,
            }
        )

    write_csv(OUTPUT / "uc81_test_isolate_guilds.csv", target_rows)
    write_csv(OUTPUT / "uc81_displayed_guilds.csv", display_rows)
    write_csv(OUTPUT / "uc81_test_consortia_summary.csv", summary_rows)
    print(f"Outputs written to {OUTPUT}")
    print(
        {
            "metal_candidate_isolates": len(metal_profiles),
            "metal_minimum_cover_guilds": len(metal_selected),
            "metal_minimum_cover_isolates": len(metal_minimum_cover_isolates),
            "metal_eligible_isolates_with_controls_excluded": len(metal_eligible_isolates),
            "metal_compounds": len(metal_compounds),
            "metal_controls_found_and_excluded": ";".join(sorted(metal_controls_found)),
        }
    )
    for row in summary_rows:
        print(row)
    for compound_class, controls in controls_found_by_class.items():
        print(f"{compound_class}: controls excluded from source rows: {', '.join(sorted(controls))}")


if __name__ == "__main__":
    main()
