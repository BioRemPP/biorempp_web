from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy import stats


PROJECT = Path(__file__).resolve().parents[1]
TABLES = PROJECT / "results" / "extended" / "tables"
OUTPUT = PROJECT / "results" / "extended_v4" / "figures" / "01_filtered_scatter_cutoff_70.png"
CUTOFF = 70.0
TREATMENTS = ["PL1", "PL2", "PP1", "PP2"]


def main() -> None:
    dcpip = pd.read_csv(TABLES / "dcpip_treatment_means_long.csv")
    if "total_ko_count" not in dcpip.columns:
        features = pd.read_csv(TABLES / "integrated_isolate_features.csv")
        dcpip = dcpip.merge(features[["sample", "total_ko_count"]], on="sample", how="inner")
    data = dcpip.copy()
    data = data[data["dcpip"] > CUTOFF]

    sns.set_theme(style="whitegrid", context="notebook")
    fig, axes = plt.subplots(2, 2, figsize=(12, 9), constrained_layout=True)
    for ax, treatment in zip(axes.flat, TREATMENTS):
        group = data[data["treatment"] == treatment]
        ax.scatter(group["total_ko_count"], group["dcpip"], color="#16816e", alpha=0.78)
        if len(group) >= 2 and group["total_ko_count"].nunique() > 1:
            slope, intercept, _, _, _ = stats.linregress(group["total_ko_count"], group["dcpip"])
            trend_x = pd.Series([group["total_ko_count"].min(), group["total_ko_count"].max()])
            ax.plot(trend_x, intercept + slope * trend_x, color="#c6533b", linewidth=2,
                    label=f"Tendência linear (inclinação={slope:.2f})")
            ax.legend(frameon=False, fontsize=8)
        ax.set(title=f"{treatment} (n={len(group)}; DCPIP > {CUTOFF:.0f}%)",
               xlabel="KOs distintos (BioRemPP)", ylabel="DCPIP médio (%)")

    fig.suptitle("Riqueza de KOs e DCPIP após exclusão de resultados <=70%", fontsize=14)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT, dpi=170)
    plt.close(fig)
    print(f"Figura salva em: {OUTPUT}")
    print("Observações retidas por tratamento:")
    print(data.groupby("treatment").size().reindex(TREATMENTS, fill_value=0).to_string())


if __name__ == "__main__":
    main()
