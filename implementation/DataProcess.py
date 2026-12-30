import pandas as pd
import matplotlib.pyplot as plt
import glob
import os

def plot_experiment_results(results_dir="../results/"):
    stats_files = glob.glob(os.path.join(results_dir, "*_stats.csv"))

    if not stats_files:
        print("No statistics files found in the results directory.")
        return

    experiment_data = []

    for stats_file in stats_files:
        df = pd.read_csv(stats_file)
        df["time"] = pd.to_numeric(df["time"], errors='coerce')
        df["numActualVertices"] = pd.to_numeric(df["numActualVertices"], errors='coerce')
        df["queries"] = pd.to_numeric(df["queries"], errors='coerce')
        df = df.dropna(subset=["time", "numActualVertices", "queries"])
        df = df[df["numActualVertices"] != 0]

        if df.empty:
            continue

        method = "rw" if "rw" in stats_file else "power"

        if method == "rw":
            df["t"] = pd.to_numeric(df["t"], errors='coerce')
            df["param_key"] = df.apply(lambda row: f"t={int(row['t'])},queries={int(row['queries'])}", axis=1)
            df["param_group"] = "Algorithm 2"
        else:
            df["numSteps"] = pd.to_numeric(df["numSteps"], errors='coerce')
            df["numWalks"] = pd.to_numeric(df["numWalks"], errors='coerce')
            df["param_key"] = df.apply(lambda row: f"numSteps={int(row['numSteps'])},numWalks={int(row['numWalks'])},queries={int(row['queries'])}", axis=1)
            df["param_group"] = df["numSteps"].apply(lambda x: f"NDP24 (numSteps={int(x)})")

        df["avg_time_per_vertex"] = df["time"] / df["numActualVertices"]

        # Read opinions file
        opinions_file = stats_file.replace("_stats.csv", "_opinions.csv")
        if not os.path.exists(opinions_file):
            continue

        opinions_df = pd.read_csv(opinions_file)
        opinions_df["trueOpinion"] = pd.to_numeric(opinions_df["trueOpinion"], errors='coerce')
        opinions_df["estimatedOpinion"] = pd.to_numeric(opinions_df["estimatedOpinion"], errors='coerce')
        opinions_df["queries"] = pd.to_numeric(opinions_df["queries"], errors='coerce')
        opinions_df = opinions_df.dropna(subset=["trueOpinion", "estimatedOpinion", "queries"])
        opinions_df["abs_error"] = (opinions_df["trueOpinion"] - opinions_df["estimatedOpinion"]).abs()

        if method == "rw":
            opinions_df["t"] = pd.to_numeric(opinions_df["t"], errors='coerce')
            opinions_df["param_key"] = opinions_df.apply(lambda row: f"t={int(row['t'])},queries={int(row['queries'])}", axis=1)
        else:
            opinions_df["numSteps"] = pd.to_numeric(opinions_df["numSteps"], errors='coerce')
            opinions_df["numWalks"] = pd.to_numeric(opinions_df["numWalks"], errors='coerce')
            opinions_df["param_key"] = opinions_df.apply(lambda row: f"numSteps={int(row['numSteps'])},numWalks={int(row['numWalks'])},queries={int(row['queries'])}", axis=1)

        # Group by param_key
        avg_errors = opinions_df.groupby("param_key")["abs_error"].mean()
        avg_times = df.groupby("param_key")["avg_time_per_vertex"].mean()
        groups = df.set_index("param_key")["param_group"].to_dict()

        for param_key in avg_errors.index:
            if param_key in avg_times and param_key in groups:
                experiment_data.append({
                    "method": method,
                    "param_group": groups[param_key],
                    "param_key": param_key,
                    "avg_time_per_vertex": avg_times[param_key],
                    "avg_error": avg_errors[param_key]
                })

    final_df = pd.DataFrame(experiment_data)

    if final_df.empty:
        print("No valid data found for plotting.")
        return

    # Plot
    plt.figure(figsize=(5, 4))  # Suitable for four figures in a row
    for group_name, group_df in final_df.groupby("param_group"):
        group_df = group_df.sort_values("avg_time_per_vertex")
        if group_name == "Algorithm 2":
            label = "Algorithm 2"
        elif "NDP24" in group_name:
            label = group_name.replace("numSteps=", "l=")
        else:
            label = group_name  # Fallback
        plt.plot(group_df["avg_time_per_vertex"], group_df["avg_error"], marker='o', label=label)
        

    plt.xlabel("Average Time per Vertex (s)", fontsize=12)
    plt.ylabel("Average Absolute Error", fontsize=12)
    plt.legend(fontsize=12)  # Enlarge legend for paper figures
    plt.tight_layout()
    plt.grid(False)

    plot_path = os.path.join(results_dir, "error_vs_time.png")
    plt.savefig(plot_path, dpi=300)
    print(f"Plot saved to {plot_path}")
    plt.show()

    summary_df = final_df.copy()


    summary_df["queries"] = summary_df["param_key"].apply(
        lambda s: int([p for p in s.split(",") if "queries" in p][0].split("=")[1])
    )


    method_mapping = {"rw": "Algorithm 2", "power": "NDP24"}
    summary_df["method"] = summary_df["method"].map(method_mapping)


    summary_df = summary_df[["method", "queries", "avg_error"]].drop_duplicates()
    summary_df["method_order"] = summary_df["method"].map({"Algorithm 2": 0, "NDP24": 1})
    summary_df = summary_df.sort_values(by=["method_order", "queries"]).drop(columns=["method_order"])


    summary_path = os.path.join(results_dir, "experiment_summary.csv")
    summary_df.to_csv(summary_path, index=False)
    print(f"Summary table saved to {summary_path}")




plot_experiment_results()