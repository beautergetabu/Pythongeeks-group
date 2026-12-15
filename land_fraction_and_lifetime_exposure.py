"""
Land Fraction Exposed & Lifetime Exposure to Climate Extremes (Tasks 3 & 4).

Analyzes country-level Land Fraction Annually Exposed (LFE) to heatwaves and
cumulative Lifetime Exposure (LE) across birth cohorts (1950-2025) under both
CMIP7 ScenarioMIP and CMIP6 SSP pathways, generating time-series plots,
rankings, and global choropleth maps.
"""

import os
import pickle
from pathlib import Path
import geopandas as gpd
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def get_default_paths():
    """Resolve project data and figures directories regardless of script subfolder."""
    script_dir = Path(__file__).resolve().parent
    project_root = script_dir if (script_dir / "data").exists() else script_dir.parent
    return project_root / "data", project_root / "figures"


DEFAULT_DATA_DIR, DEFAULT_OUTPUT_DIR = get_default_paths()

CMIP7_TABLE1_NAMES = {
    "H": "High (H)",
    "HL": "High-to-Low (HL)",
    "M": "Medium (M)",
    "ML": "Medium-to-Low (ML)",
    "L": "Low (L)",
    "VL": "Very Low (VL)",
    "LN": "Low-to-Negative (LN)",
}


def load_datasets(data_dir):
    """Load the LFE dataset, LE dataset, and country borders GeoDataFrame."""
    lfe_path = Path(data_dir) / "ds_heatwavedarea_lfe_percountry.pkl"
    le_path = Path(data_dir) / "ds_heatwavedarea_le_percountry.pkl"
    borders_path = Path(data_dir) / "gdf_country_borders.pkl"

    with open(lfe_path, "rb") as f:
        ds_lfe_percountry = pickle.load(f)

    with open(le_path, "rb") as f:
        ds_le_percountry = pickle.load(f)

    with open(borders_path, "rb") as f:
        gdf_country_borders = pickle.load(f)

    return ds_lfe_percountry, ds_le_percountry, gdf_country_borders


def summarize_lfe_dataset(ds_lfe_percountry):
    """Print structural overview and time-step mapping for the LFE dataset."""
    lfe_overview = pd.DataFrame(
        {
            "Value": [
                ds_lfe_percountry.sizes["country"],
                ds_lfe_percountry.sizes["time_ind"],
                len(ds_lfe_percountry.data_vars),
                sum(
                    "mmm_CMIP7" in v and "_sm" not in v
                    for v in ds_lfe_percountry.data_vars
                ),
            ]
        },
        index=[
            "Number of countries",
            "Number of annual time steps (time_ind)",
            "Total data variables",
            "CMIP7 scenario mean variables",
        ],
    )
    print("\n--- LFE Dataset Overview ---")
    print(lfe_overview)

    time_length = ds_lfe_percountry.sizes["time_ind"]
    years = np.arange(1950, 1950 + time_length)
    idx_2100 = int(np.where(years == 2100)[0][0])

    print(f"Calendar years covered: {years[0]} to {years[-1]} ({len(years)} steps)")
    print(f"Index of year 2100: {idx_2100}")
    return years, idx_2100


def get_scenario_label(var_name, mip_tag):
    """Format raw dataset variable names cleanly for plot legends."""
    lower_name = var_name.lower()
    if "119" in lower_name:
        return "SSP1-1.9"
    if "126" in lower_name:
        return "SSP1-2.6"
    if "245" in lower_name:
        return "SSP2-4.5"
    if "370" in lower_name:
        return "SSP3-7.0"
    if "585" in lower_name:
        return "SSP5-8.5"

    code = (
        var_name.replace("mmm_" + mip_tag, "")
        .replace("MMM_" + mip_tag, "")
        .replace("mmm_", "")
        .strip("_")
    )
    return CMIP7_TABLE1_NAMES.get(code, code)


def plot_lfe_country(ds_lfe_percountry, country, mmm_vars, mip_tag, years, output_dir):
    """Plot and save LFE (multi-model mean +/- 1 std) for one country and MIP."""
    ds_country = ds_lfe_percountry.sel(country=country)
    fig, ax = plt.subplots(figsize=(9, 5.5))

    for mmm_var in mmm_vars:
        std_var = (
            mmm_var.replace("mmm", "std")
            if "mmm" in mmm_var
            else mmm_var.replace("MMM", "STD")
        )
        mean_vals = ds_country[mmm_var].values * 100
        std_vals = ds_country[std_var].values * 100
        scenario_label = get_scenario_label(mmm_var, mip_tag)

        (line,) = ax.plot(years, mean_vals, label=scenario_label, linewidth=2)
        ax.fill_between(
            years,
            np.clip(mean_vals - std_vals, 0, 100),
            np.clip(mean_vals + std_vals, 0, 100),
            color=line.get_color(),
            alpha=0.2,
        )

    ax.set_title(f"Land Fraction Exposed to Heatwaves in {country} ({mip_tag})")
    ax.set_xlabel("Time")
    ax.set_ylabel("Area annually exposed to Heatwaves [%]")
    ax.set_xlim(1945, years[-1] + 2)
    ax.set_xticks(np.arange(1960, years[-1] + 1, 20))
    ax.set_ylim(-3, 105)
    ax.set_yticks(np.arange(0, 101, 20))
    ax.grid(True, alpha=0.3)
    ax.legend(title="Scenario", loc="upper left")

    save_path = Path(output_dir) / f"heatwave_exposure_{country}_{mip_tag}.png"
    fig.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def run_lfe_mip_plots(
    ds_lfe_percountry, mmm_vars, high_var, mip_tag, years, idx_2100, output_dir
):
    """Generate LFE plots for focus countries and 2100 min/max extreme countries."""
    all_countries = ds_lfe_percountry.coords["country"].values
    countries = ["Belgium", "China", "Nigeria"]

    for country in countries:
        plot_lfe_country(
            ds_lfe_percountry, country, mmm_vars, mip_tag, years, output_dir
        )

    exposure_2100 = ds_lfe_percountry[high_var].isel(time_ind=idx_2100).values * 100
    min_idx = int(np.nanargmin(exposure_2100))
    max_idx = int(np.nanargmax(exposure_2100))
    min_country = str(all_countries[min_idx])
    max_country = str(all_countries[max_idx])

    print(
        f"{mip_tag} Smallest in 2100 ({high_var}): "
        f"{min_country} ({exposure_2100[min_idx]:.2f}%)"
    )
    print(
        f"{mip_tag} Largest in 2100 ({high_var}): "
        f"{max_country} ({exposure_2100[max_idx]:.2f}%)"
    )

    if min_country not in countries:
        plot_lfe_country(
            ds_lfe_percountry, min_country, mmm_vars, mip_tag, years, output_dir
        )
    if max_country not in countries:
        plot_lfe_country(
            ds_lfe_percountry, max_country, mmm_vars, mip_tag, years, output_dir
        )


def run_task3_lfe_analysis(ds_lfe_percountry, output_dir):
    """Execute Task 3: inspect LFE dataset and plot CMIP7 and CMIP6 trajectories."""
    years, idx_2100 = summarize_lfe_dataset(ds_lfe_percountry)

    # CMIP7 ScenarioMIP projections
    mmm_vars_cmip7 = sorted(
        var
        for var in ds_lfe_percountry.data_vars
        if "mmm_CMIP7" in var and "_sm" not in var
    )
    high_var_cmip7 = ""
    for var in mmm_vars_cmip7:
        parts = var.lower().split("_")
        if ("h" in parts or "high" in parts) and "low" not in var.lower():
            high_var_cmip7 = var

    run_lfe_mip_plots(
        ds_lfe_percountry,
        mmm_vars_cmip7,
        high_var_cmip7,
        "CMIP7",
        years,
        idx_2100,
        output_dir,
    )

    # CMIP6 SSP projections
    mmm_vars_cmip6 = []
    ssp_codes = ["ssp119", "ssp245", "ssp585"]
    for code in ssp_codes:
        for var in ds_lfe_percountry.data_vars:
            v_low = var.lower()
            if v_low == "mmm_" + code or v_low == "mmm_cmip6_" + code:
                mmm_vars_cmip6.append(var)

    high_var_cmip6 = mmm_vars_cmip6[2]
    run_lfe_mip_plots(
        ds_lfe_percountry,
        mmm_vars_cmip6,
        high_var_cmip6,
        "CMIP6",
        years,
        idx_2100,
        output_dir,
    )


def summarize_le_dataset(ds_le_percountry):
    """Print structural overview of the Lifetime Exposure dataset."""
    le_overview = pd.DataFrame(
        {
            "Value": [
                ds_le_percountry.sizes["country"],
                ds_le_percountry.sizes["birth_year"],
                len(ds_le_percountry.data_vars),
                int(ds_le_percountry.birth_year.values[0]),
                int(ds_le_percountry.birth_year.values[-1]),
                "Belgium" in ds_le_percountry.country.values,
            ]
        },
        index=[
            "Number of countries",
            "Number of birth cohorts",
            "Number of data variables",
            "First birth year",
            "Last birth year",
            "Belgium included",
        ],
    )
    print("\n--- LE Dataset Overview ---")
    print(le_overview)


def plot_le_cohort_curves(ds_le_percountry, output_dir):
    """Tasks 4a and 4b: plot birth-cohort LE curves for CMIP7 and CMIP6."""
    exposure_2025 = ds_le_percountry["mmm_CMIP7_H"].sel(birth_year=2025)
    highest_country = exposure_2025.idxmax(dim="country").item()
    lowest_country = exposure_2025.idxmin(dim="country").item()

    print(f"Highest exposure (2025 cohort, High): {highest_country}")
    print(f"Lowest exposure (2025 cohort, High): {lowest_country}")

    countries = ["Belgium", "China", "Nigeria", highest_country, lowest_country]
    birth_year = ds_le_percountry.birth_year.values

    # Task 4a: CMIP7 pathways
    scenarios_cmip7 = ["H", "HL", "M", "ML", "L", "LN", "VL"]
    for country in countries:
        fig, ax = plt.subplots(figsize=(9, 5.5))
        for scenario in scenarios_cmip7:
            mmm = ds_le_percountry["mmm_CMIP7_" + scenario].sel(country=country)
            std = ds_le_percountry["std_CMIP7_" + scenario].sel(country=country)
            ax.plot(birth_year, mmm, label=scenario, linewidth=2)
            ax.fill_between(birth_year, mmm - std, mmm + std, alpha=0.2)

        ax.set_xlabel("Birth year")
        ax.set_ylabel("Lifetime exposure to heatwaves (events)")
        ax.set_title(f"Lifetime exposure to heatwaves in {country} (CMIP7)")
        ax.legend(title="Scenario", loc="upper left")
        ax.grid(True, alpha=0.3)

        save_path = Path(output_dir) / f"LE_{country}_CMIP7.png"
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
        plt.close(fig)

    # Task 4b: CMIP6 pathways
    scenarios_cmip6 = ["SSP119", "SSP245", "SSP585"]
    for country in countries:
        fig, ax = plt.subplots(figsize=(9, 5.5))
        for scenario in scenarios_cmip6:
            mmm = ds_le_percountry["mmm_" + scenario].sel(country=country)
            std = ds_le_percountry["std_" + scenario].sel(country=country)
            ax.plot(birth_year, mmm, label=scenario, linewidth=2)
            ax.fill_between(birth_year, mmm - std, mmm + std, alpha=0.2)

        ax.set_xlabel("Birth year")
        ax.set_ylabel("Lifetime exposure to heatwaves (events)")
        ax.set_title(f"Lifetime exposure to heatwaves in {country} (CMIP6)")
        ax.legend(title="Scenario", loc="upper left")
        ax.grid(True, alpha=0.3)

        save_path = Path(output_dir) / f"LE_{country}_CMIP6.png"
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
        plt.close(fig)


def plot_world_map_2025(ds_le_percountry, gdf_country_borders, output_dir):
    """Task 4d: global choropleth map for the 2025 cohort under CMIP7 High."""
    mmm_2025 = ds_le_percountry["mmm_CMIP7_H"].sel(birth_year=2025)
    std_2025 = ds_le_percountry["std_CMIP7_H"].sel(birth_year=2025)

    top5_countries = mmm_2025.to_pandas().nlargest(5)
    print("\nTop 5 countries (2025 cohort, High):")
    print(top5_countries)

    df_exposure = mmm_2025.to_dataframe(name="mmm")
    df_exposure["std"] = std_2025.to_dataframe(name="std")["std"]
    df_exposure["lower"] = df_exposure["mmm"] - 1.96 * df_exposure["std"]
    df_exposure["upper"] = df_exposure["mmm"] + 1.96 * df_exposure["std"]

    gdf_map = gdf_country_borders.join(df_exposure)

    fig, ax = plt.subplots(figsize=(15, 8))
    gdf_map.plot(
        column="mmm",
        cmap="YlOrRd",
        legend=True,
        legend_kwds={"shrink": 0.65, "label": "Lifetime heatwave exposure (events)"},
        edgecolor="black",
        linewidth=0.3,
        missing_kwds={"color": "lightgrey"},
        ax=ax,
    )

    countries_to_annotate = top5_countries.index.tolist() + ["Belgium"]
    offsets = {
        "French Polynesia": (-120, 70),
        "Kuwait": (80, 70),
        "Qatar": (100, 20),
        "Puerto Rico": (100, -60),
        "United Arab Emirates": (100, -60),
        "Belgium": (-100, 40),
    }

    for country in countries_to_annotate:
        point = gdf_map.loc[country, "geometry"].representative_point()
        mmm_val = gdf_map.loc[country, "mmm"]
        lower_val = gdf_map.loc[country, "lower"]
        upper_val = gdf_map.loc[country, "upper"]

        label = (
            f"{country}\n"
            f"MMM: {round(mmm_val, 1)}\n"
            f"95% interval: [{round(lower_val, 1)}, {round(upper_val, 1)}]"
        )
        dx, dy = offsets.get(country, (60, 40))

        ax.annotate(
            label,
            xy=(point.x, point.y),
            xytext=(dx, dy),
            textcoords="offset points",
            arrowprops=dict(arrowstyle="->", color="black"),
            bbox=dict(boxstyle="round, pad=0.3", fc="white", ec="black"),
            fontsize=8,
            ha="left",
            annotation_clip=False,
        )

    ax.set_title(
        "Lifetime exposure to heatwaves for the 2025 birth cohort (CMIP7 High)",
        fontsize=14,
    )
    ax.set_axis_off()

    save_path = Path(output_dir) / "world_map_2025_CMIP7_High.png"
    fig.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_pathway_differences(ds_le_percountry, gdf_country_borders, output_dir):
    """Task 4e: 2x3 diverging maps of pathway differences for 2025 cohort."""
    ds_2025 = ds_le_percountry.sel(birth_year=2025)
    diffs = {
        "CMIP7: High - Medium (H - M)": ds_2025["mmm_CMIP7_H"] - ds_2025["mmm_CMIP7_M"],
        "CMIP7: High - Very Low (H - VL)": ds_2025["mmm_CMIP7_H"]
        - ds_2025["mmm_CMIP7_VL"],
        "CMIP7: Medium - Very Low (M - VL)": ds_2025["mmm_CMIP7_M"]
        - ds_2025["mmm_CMIP7_VL"],
        "High: CMIP7 (H) - CMIP6 (SSP585)": ds_2025["mmm_CMIP7_H"]
        - ds_2025["mmm_SSP585"],
        "Medium: CMIP7 (M) - CMIP6 (SSP245)": ds_2025["mmm_CMIP7_M"]
        - ds_2025["mmm_SSP245"],
        "Very Low: CMIP7 (VL) - CMIP6 (SSP119)": ds_2025["mmm_CMIP7_VL"]
        - ds_2025["mmm_SSP119"],
    }

    fig, axes = plt.subplots(2, 3, figsize=(18, 9))
    axes = axes.flatten()

    for ax, (title, diff_da) in zip(axes, diffs.items()):
        df_diff = diff_da.to_dataframe(name="diff")
        gdf_diff = gdf_country_borders.join(df_diff)
        max_abs = float(np.nanmax(np.abs(gdf_diff["diff"])))
        norm = mcolors.TwoSlopeNorm(vmin=-max_abs, vcenter=0, vmax=max_abs)

        gdf_diff.plot(
            column="diff",
            cmap="RdBu_r",
            norm=norm,
            legend=True,
            legend_kwds={"shrink": 0.6, "label": "Difference in heatwaves"},
            edgecolor="black",
            linewidth=0.2,
            missing_kwds={"color": "lightgrey"},
            ax=ax,
        )
        ax.set_title(title, fontsize=11)
        ax.set_axis_off()

    fig.suptitle(
        "Country-level differences in lifetime heatwave exposure (2025 birth cohort)",
        fontsize=15,
    )
    plt.tight_layout()

    save_path = Path(output_dir) / "pathway_differences_2025.png"
    fig.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_top10_countries(ds_le_percountry, output_dir):
    """Task 4f: horizontal bar chart of top 10 countries in 2025 (High)."""
    mmm_2025_series = ds_le_percountry["mmm_CMIP7_H"].sel(birth_year=2025).to_pandas()
    std_2025_series = ds_le_percountry["std_CMIP7_H"].sel(birth_year=2025).to_pandas()

    top10_mmm = mmm_2025_series.nlargest(10)
    top10_std = std_2025_series.loc[top10_mmm.index]
    ci_95 = 1.96 * top10_std

    top10_mmm = top10_mmm.iloc[::-1]
    ci_95 = ci_95.iloc[::-1]

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(
        top10_mmm.index,
        top10_mmm.values,
        xerr=ci_95.values,
        color="orangered",
        edgecolor="black",
        capsize=4,
        alpha=0.85,
    )
    ax.set_xlabel("Lifetime exposure to heatwaves (events)")
    ax.set_ylabel("Country")
    ax.set_title(
        "Top 10 countries for lifetime heatwave exposure in 2025 (CMIP7 High, with 95% CI)"
    )
    ax.grid(axis="x", linestyle="--", alpha=0.6)
    plt.tight_layout()

    save_path = Path(output_dir) / "top10_countries_2025.png"
    fig.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_generational_comparison(ds_le_percountry, gdf_country_borders, output_dir):
    """Task 4g: 1x3 map comparing 1950 vs. 2025 birth cohorts (CMIP7 High)."""
    mmm_1950 = ds_le_percountry["mmm_CMIP7_H"].sel(birth_year=1950)
    mmm_2025 = ds_le_percountry["mmm_CMIP7_H"].sel(birth_year=2025)

    df_compare = mmm_1950.to_dataframe(name="mmm_1950")
    df_compare["mmm_2025"] = mmm_2025.to_pandas()
    df_compare["increase"] = df_compare["mmm_2025"] - df_compare["mmm_1950"]

    gdf_compare = gdf_country_borders.join(df_compare)
    vmax_shared = gdf_compare[["mmm_1950", "mmm_2025"]].max().max()

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(20, 6))

    gdf_compare.plot(
        column="mmm_1950",
        cmap="YlOrRd",
        vmin=0,
        vmax=vmax_shared,
        legend=True,
        legend_kwds={"shrink": 0.6, "label": "Heatwaves"},
        edgecolor="black",
        linewidth=0.2,
        missing_kwds={"color": "lightgrey"},
        ax=ax1,
    )
    ax1.set_title("1950 Birth Cohort (Great-Grandparents)")
    ax1.set_axis_off()

    gdf_compare.plot(
        column="mmm_2025",
        cmap="YlOrRd",
        vmin=0,
        vmax=vmax_shared,
        legend=True,
        legend_kwds={"shrink": 0.6, "label": "Heatwaves"},
        edgecolor="black",
        linewidth=0.2,
        missing_kwds={"color": "lightgrey"},
        ax=ax2,
    )
    ax2.set_title("2025 Birth Cohort (Children)")
    ax2.set_axis_off()

    gdf_compare.plot(
        column="increase",
        cmap="PuRd",
        legend=True,
        legend_kwds={"shrink": 0.6, "label": "Additional heatwaves"},
        edgecolor="black",
        linewidth=0.2,
        missing_kwds={"color": "lightgrey"},
        ax=ax3,
    )
    ax3.set_title("Increase in Exposure (2025 minus 1950)")
    ax3.set_axis_off()

    fig.suptitle(
        "Comparison of lifetime heatwave exposure: 2025 vs. 1950 birth cohort (CMIP7 High)",
        fontsize=15,
    )
    plt.tight_layout()

    save_path = Path(output_dir) / "cohort_comparison_2025_vs_1950.png"
    fig.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def land_fraction_and_lifetime_exposure(
    data_dir=DEFAULT_DATA_DIR, output_dir=DEFAULT_OUTPUT_DIR
):
    """Run the complete Task 3 and Task 4 heatwave exposure workflow."""
    os.makedirs(output_dir, exist_ok=True)

    ds_lfe_percountry, ds_le_percountry, gdf_country_borders = load_datasets(data_dir)

    # Task 3: Land Fraction Annually Exposed
    run_task3_lfe_analysis(ds_lfe_percountry, output_dir)

    # Task 4: Lifetime Exposure Across Birth Cohorts
    summarize_le_dataset(ds_le_percountry)
    plot_le_cohort_curves(ds_le_percountry, output_dir)
    plot_world_map_2025(ds_le_percountry, gdf_country_borders, output_dir)
    plot_pathway_differences(ds_le_percountry, gdf_country_borders, output_dir)
    plot_top10_countries(ds_le_percountry, output_dir)
    plot_generational_comparison(ds_le_percountry, gdf_country_borders, output_dir)

    print(f"\nAll figures successfully generated in: {Path(output_dir).resolve()}")

# Run the full analysis only when this script is executed directly,
# not when its functions are imported into another file.
if __name__ == "__main__":
    land_fraction_and_lifetime_exposure()
