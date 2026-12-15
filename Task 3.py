import os
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Resolve paths from this script's location so the script works from any
# current working directory.
project_dir = Path(__file__).resolve().parent
data_dir = project_dir / "Data"
output_dir = project_dir / "figures"
os.makedirs(output_dir, exist_ok=True)

lfe_file_path = data_dir / "ds_heatwavedarea_lfe_percountry.pkl"
with lfe_file_path.open("rb") as f:
    ds_lfe_percountry = pickle.load(f)

print("Loaded:", lfe_file_path)
print(ds_lfe_percountry)
print("Coordinates:", ds_lfe_percountry.coords)
print("Variables:", ds_lfe_percountry.data_vars)

lfe_overview = pd.DataFrame({
    "Value": [
        ds_lfe_percountry.sizes["country"],
        ds_lfe_percountry.sizes["time_ind"],
        len(ds_lfe_percountry.data_vars),
        sum("mmm_CMIP7" in v and "_sm" not in v for v in ds_lfe_percountry.data_vars),
    ]
}, index=[
    "Number of countries",
    "Number of annual time steps (time_ind)",
    "Total data variables",
    "CMIP7 scenario mean variables"
])
print(lfe_overview)

time_length = ds_lfe_percountry.sizes["time_ind"]
years = np.arange(1950, 1950 + time_length)
idx_2100 = int(np.where(years == 2100)[0][0])
all_countries = ds_lfe_percountry.coords["country"].values
print("Calendar years covered:", years[0], "to", years[-1], "(", len(years), "steps)")
print("Index of year 2100:", idx_2100)


cmip7_table1_names = {
    "H": "High (H)",
    "HL": "High-to-Low (HL)",
    "M": "Medium (M)",
    "ML": "Medium-to-Low (ML)",
    "L": "Low (L)",
    "VL": "Very Low (VL)",
    "LN": "Low-to-Negative (LN)",
}


def get_scenario_label(var_name, mip_tag):
    """Return a display label for a dataset scenario variable."""
    lower_name = var_name.lower()
    if "119" in lower_name:
        return "SSP1-1.9"
    elif "126" in lower_name:
        return "SSP1-2.6"
    elif "245" in lower_name:
        return "SSP2-4.5"
    elif "370" in lower_name:
        return "SSP3-7.0"
    elif "585" in lower_name:
        return "SSP5-8.5"
    else:
        code = var_name.replace("mmm_" + mip_tag, "").replace("mmm_", "").strip("_")
        return cmip7_table1_names.get(code, code)


def plot_country(country, mmm_vars, mip_tag):
    """Plot and save the scenario means and uncertainty bands for a country."""
    ds_country = ds_lfe_percountry.sel(country=country)
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for mmm_var in mmm_vars:
        std_var = mmm_var.replace("mmm", "std") if "mmm" in mmm_var else mmm_var.replace("MMM", "STD")
        mean_vals = ds_country[mmm_var].values * 100
        std_vals = ds_country[std_var].values * 100
        scenario_label = get_scenario_label(mmm_var, mip_tag)
        line, = ax.plot(years, mean_vals, label=scenario_label, linewidth=2)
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
    save_path = output_dir / f"heatwave_exposure_{country}_{mip_tag}.png"
    fig.savefig(save_path, dpi=300, bbox_inches="tight")
    print("Saved:", save_path)
    plt.show()
    plt.close(fig)


def run_all_plots(mmm_vars, high_var, mip_tag):
    """Plot required countries and report minimum/maximum 2100 exposure."""
    countries = ["Belgium", "China", "Nigeria"]
    for country in countries:
        plot_country(country, mmm_vars, mip_tag)
    exposure_2100 = ds_lfe_percountry[high_var].isel(time_ind=idx_2100).values * 100
    min_idx = int(np.nanargmin(exposure_2100))
    max_idx = int(np.nanargmax(exposure_2100))
    min_country = str(all_countries[min_idx])
    max_country = str(all_countries[max_idx])
    print(f"{mip_tag} - Smallest in 2100 ({high_var}): {min_country} ({exposure_2100[min_idx]:.2f}%)")
    print(f"{mip_tag} - Largest in 2100 ({high_var}): {max_country} ({exposure_2100[max_idx]:.2f}%)")
    if min_country not in countries:
        plot_country(min_country, mmm_vars, mip_tag)
    if max_country not in countries:
        plot_country(max_country, mmm_vars, mip_tag)


# Select and order the seven CMIP7 multi-model means.
mmm_vars_cmip7 = []
for var in ds_lfe_percountry.data_vars:
    if "mmm_CMIP7" in var and "_sm" not in var:
        mmm_vars_cmip7.append(var)
mmm_vars_cmip7.sort()

high_var_cmip7 = ""
for i in range(len(mmm_vars_cmip7)):
    var = mmm_vars_cmip7[i]
    parts = var.lower().split("_")
    if ("h" in parts or "high" in parts) and "low" not in var.lower():
        high_var_cmip7 = var

run_all_plots(mmm_vars_cmip7, high_var_cmip7, "CMIP7")

# Select the three CMIP6 SSP multi-model means.
mmm_vars_cmip6 = []
ssp_codes = ["ssp119", "ssp245", "ssp585"]

for i in range(len(ssp_codes)):
    code = ssp_codes[i]
    for var in ds_lfe_percountry.data_vars:
        v_low = var.lower()
        if v_low == "mmm_" + code or v_low == "mmm_cmip6_" + code:
            mmm_vars_cmip6.append(var)

high_var_cmip6 = mmm_vars_cmip6[2]

run_all_plots(mmm_vars_cmip6, high_var_cmip6, "CMIP6")
