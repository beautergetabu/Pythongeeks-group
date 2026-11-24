import os
import pickle
import numpy as np
import matplotlib.pyplot as plt

file_path = "data/ds_heatwavedarea_lfe_percountry.pkl"
f = open(file_path, "rb")
ds_lfe_percountry = pickle.load(f)
f.close()

years = np.arange(1950, 2120)
idx_2100 = np.where(years == 2100)[0][0]
all_countries = ds_lfe_percountry.coords["country"].values

output_dir = "figures"
os.makedirs(output_dir, exist_ok=True)

# Function to format scenario names cleanly for the legend
def get_scenario_label(var_name, mip_tag):
    lower_name = var_name.lower()
    if "119" in lower_name:
        return "SSP1-1.9"
    elif "245" in lower_name:
        return "SSP2-4.5"
    elif "585" in lower_name:
        return "SSP5-8.5"
    else:
        return var_name.replace("mmm_" + mip_tag, "").replace("mmm_", "").strip("_")

# Function to plot, save, and display the figure for one country and one MIP (CMIP7 or CMIP6)
def plot_country(country, mmm_vars, mip_tag):
    ds_country = ds_lfe_percountry.sel(country=country)

    plt.figure(figsize=(9, 5.5))
    
    for j in range(len(mmm_vars)):
        mmm_var = mmm_vars[j]
        if "mmm" in mmm_var:
            std_var = mmm_var.replace("mmm", "std")
        else:
            std_var = mmm_var.replace("MMM", "STD")

        mean_vals = ds_country[mmm_var].values * 100
        std_vals = ds_country[std_var].values * 100

        # Clean up the variable name for the legend
        scenario_label = get_scenario_label(mmm_var, mip_tag)

        # Plot multi-model mean line and shaded +/- 1 standard deviation band
        line = plt.plot(years, mean_vals, label=scenario_label, linewidth=2)
        line_color = line[0].get_color()
        plt.fill_between(
            years,
            mean_vals - std_vals,
            mean_vals + std_vals,
            color=line_color,
            alpha=0.2
        )

    plt.title("Land Fraction Exposed to Heatwaves in " + country + " (" + mip_tag + ")")
    plt.xlabel("Time")
    plt.ylabel("Area annually exposed to Heatwaves [%]")

    plt.xlim(1945, 2122)
    plt.xticks(np.arange(1960, 2121, 20))
    plt.ylim(-3, 105)
    plt.yticks(np.arange(0, 101, 20))

    plt.grid(True)
    plt.legend(title="Scenario", loc="upper left")

    save_path = output_dir + "/heatwave_exposure_" + country + "_" + mip_tag + ".png"
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    print("Saved:", save_path)

    plt.show()

# Function to run all plots (Belgium, China, Nigeria, min in 2100, max in 2100) for a given MIP
def run_all_plots(mmm_vars, high_var, mip_tag):
    countries = ["Belgium", "China", "Nigeria"]
    for i in range(len(countries)):
        plot_country(countries[i], mmm_vars, mip_tag)

    # Extract the 2100 exposure percentages for all countries under the High scenario
    exposure_2100 = ds_lfe_percountry[high_var].isel(time_ind=idx_2100).values * 100

    # Loop through all countries to find the smallest and largest exposed area in 2100
    min_val = 1000.0
    max_val = -1.0
    min_country = ""
    max_country = ""

    for i in range(len(all_countries)):
        val = exposure_2100[i]
        if val < min_val:
            min_val = val
            min_country = str(all_countries[i])
        if val > max_val:
            max_val = val
            max_country = str(all_countries[i])

    print(mip_tag + " - Smallest in 2100 (" + high_var + "):", min_country, round(min_val, 2), "%")
    print(mip_tag + " - Largest in 2100 (" + high_var + "):", max_country, round(max_val, 2), "%")

    if min_country not in countries:
        plot_country(min_country, mmm_vars, mip_tag)
    if max_country not in countries:
        plot_country(max_country, mmm_vars, mip_tag)


# ScenarioMIP for CMIP7
mmm_vars_cmip7 = []
for var in ds_lfe_percountry.data_vars:
    if "mmm_CMIP7" in var and "_sm" not in var:
        mmm_vars_cmip7.append(var)
mmm_vars_cmip7.sort()

# Find the CMIP7 High scenario variable name
high_var_cmip7 = ""
for i in range(len(mmm_vars_cmip7)):
    var = mmm_vars_cmip7[i]
    parts = var.lower().split("_")
    if ("h" in parts or "high" in parts) and "low" not in var.lower():
        high_var_cmip7 = var

run_all_plots(mmm_vars_cmip7, high_var_cmip7, "CMIP7")


# ScenarioMIP for CMIP6 (SSP1-1.9, SSP2-4.5, SSP5-8.5)
mmm_vars_cmip6 = []
ssp_codes = ["ssp119", "ssp245", "ssp585"]

for i in range(len(ssp_codes)):
    code = ssp_codes[i]
    for var in ds_lfe_percountry.data_vars:
        v_low = var.lower()
        if v_low == "mmm_" + code or v_low == "mmm_cmip6_" + code:
            mmm_vars_cmip6.append(var)

# SSP5-8.5 is the last item in mmm_vars_cmip6 (the High scenario for CMIP6)
high_var_cmip6 = mmm_vars_cmip6[2]

run_all_plots(mmm_vars_cmip6, high_var_cmip6, "CMIP6")