from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
INPUT = HERE.parent / "TABLE_RESULTS" / "BioRemPP_Results (9).csv"
OUTPUT = HERE / "BD1_BD54_BD61"
SAMPLES = ("BD1", "BD54", "BD61")
CLASSES = {
    "Aliphatic": "#2b8c6b",
    "Aromatic": "#c97832",
}


def read_profiles(target_class: str) -> dict[str, set[str]]:
    profiles: dict[str, set[str]] = defaultdict(set)
    with INPUT.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            sample = (row.get("Sample") or "").strip()
            compound_class = (row.get("compoundclass") or "").strip()
            compound = (row.get("compoundname") or "").strip()
            if sample in SAMPLES and compound_class == target_class and compound:
                profiles[sample].add(compound)
    return {sample: profiles.get(sample, set()) for sample in SAMPLES}


def group_profiles(profiles: dict[str, set[str]]) -> list[dict[str, object]]:
    grouped: dict[tuple[str, ...], list[str]] = defaultdict(list)
    for sample, compounds in profiles.items():
        if compounds:
            grouped[tuple(sorted(compounds))].append(sample)
    groups = [
        {"members": tuple(sorted(members)), "compounds": frozenset(signature)}
        for signature, members in grouped.items()
    ]
    return sorted(groups, key=lambda group: (-len(group["compounds"]), group["members"][0]))


def greedy_cover(groups: list[dict[str, object]], universe: set[str]) -> list[dict[str, object]]:
    uncovered = set(universe)
    available = list(groups)
    selected = []
    while uncovered:
        ranked = sorted(
            available,
            key=lambda group: (
                -len(group["compounds"] & uncovered),
                -len(group["compounds"]),
                group["members"][0],
            ),
        )
        if not ranked or not (ranked[0]["compounds"] & uncovered):
            break
        group = ranked[0]
        group = {**group, "new_compounds": group["compounds"] & uncovered}
        selected.append(group)
        uncovered -= group["compounds"]
        available.remove(ranked[0])
    if uncovered:
        raise ValueError(f"Greedy cover failed; {len(uncovered)} compounds remain uncovered")
    return selected


def write_csv(path: Path, rows: list[dict[str, object]], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def plot_class(
    target_class: str,
    color: str,
    groups: list[dict[str, object]],
    selected: list[dict[str, object]],
    universe: set[str],
) -> None:
    selected_ids = {id(group) for group in selected}
    # Match selected groups by member tuple because selection returns copied dictionaries.
    selected_members = {group["members"] for group in selected}
    plot_groups = [group for group in groups if group["members"] in selected_members]
    n = len(plot_groups)
    fig, axes = plt.subplots(
        1,
        n,
        figsize=(max(7, 4.4 * n), max(7, min(18, len(universe) * 0.22))),
        squeeze=False,
        sharey=False,
    )
    axes = axes[0]
    for index, (axis, group) in enumerate(zip(axes, plot_groups), start=1):
        compounds = sorted(group["compounds"])
        for x, _sample in enumerate(group["members"]):
            axis.scatter([x] * len(compounds), range(len(compounds)), s=19, color=color, zorder=3)
        axis.set_xticks(range(len(group["members"])), group["members"])
        axis.set_yticks(range(len(compounds)), compounds)
        axis.tick_params(axis="y", labelsize=6.5, length=0)
        axis.tick_params(axis="x", labelsize=9)
        axis.set_xlim(-0.5, len(group["members"]) - 0.5)
        axis.set_ylim(-0.7, len(compounds) - 0.3)
        axis.invert_yaxis()
        axis.grid(axis="y", color="#dddddd", linewidth=0.45, zorder=0)
        axis.set_title(
            f"Guild {index}: {', '.join(group['members'])}\n"
            f"{len(compounds)} compounds",
            fontsize=10,
        )
        axis.set_xlabel("Isolate")
        if index == 1:
            axis.set_ylabel("Compound co-annotations")
    fig.suptitle(
        f"UC-8.1 | {target_class}: minimal annotation-group coverage\n"
        f"BD1, BD54, BD61 | {len(universe)} compounds covered by {len(selected)} selected group(s)",
        fontsize=13,
        y=1.01,
    )
    fig.tight_layout()
    fig.savefig(OUTPUT / f"uc81_{target_class.lower()}_bd1_bd54_bd61.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    summaries = []
    membership_rows = []
    compound_rows = []
    for target_class, color in CLASSES.items():
        profiles = read_profiles(target_class)
        missing = [sample for sample, compounds in profiles.items() if not compounds]
        if missing:
            raise ValueError(f"No {target_class} annotations found for: {', '.join(missing)}")
        groups = group_profiles(profiles)
        universe = set().union(*profiles.values())
        selected = greedy_cover(groups, universe)
        plot_class(target_class, color, groups, selected, universe)

        selected_by_members = {group["members"]: (index, group) for index, group in enumerate(selected, 1)}
        for group_index, group in enumerate(groups, 1):
            selection = selected_by_members.get(group["members"])
            for sample in group["members"]:
                membership_rows.append(
                    {
                        "compoundclass": target_class,
                        "annotation_group": f"G{group_index:02d}",
                        "selected_by_greedy_cover": bool(selection),
                        "selection_order": selection[0] if selection else "",
                        "sample": sample,
                        "compound_count": len(group["compounds"]),
                        "compounds": ";".join(sorted(group["compounds"])),
                    }
                )
        compound_to_groups: dict[str, list[str]] = defaultdict(list)
        for selection_order, group in enumerate(selected, 1):
            group_id = f"G{groups.index(next(g for g in groups if g['members'] == group['members'])) + 1:02d}"
            for compound in group["compounds"]:
                compound_to_groups[compound].append(group_id)
        for compound in sorted(universe):
            compound_rows.append(
                {
                    "compoundclass": target_class,
                    "compoundname": compound,
                    "covered_by_selected_groups": ";".join(compound_to_groups[compound]),
                    "covered": compound in compound_to_groups,
                }
            )
        summaries.append(
            {
                "compoundclass": target_class,
                "isolates": ";".join(SAMPLES),
                "annotation_groups": len(groups),
                "selected_groups": len(selected),
                "unique_compounds_in_trio": len(universe),
                "compounds_covered": sum(bool(v) for v in compound_to_groups.values()),
                "coverage_percent": round(100 * len(compound_to_groups) / len(universe), 2),
            }
        )

    write_csv(OUTPUT / "uc81_summary.csv", summaries, list(summaries[0]))
    write_csv(OUTPUT / "uc81_annotation_groups.csv", membership_rows, list(membership_rows[0]))
    write_csv(OUTPUT / "uc81_compound_coverage.csv", compound_rows, list(compound_rows[0]))
    print(f"Outputs written to {OUTPUT}")
    for summary in summaries:
        print(summary)


if __name__ == "__main__":
    main()
