import os
import pickle
import numpy as np
import matplotlib.pyplot as plt

file_path = r"C:\Users\Oscar\OneDrive - KU Leuven\Ma1\Q1\Environmental programming\Project 2 - Lifetime Exposure from Climate Extremes with the latest Climate Projections\Data\ds_heatwavedarea_lfe_percountry.pkl"
f = open(file_path, "rb")
ds_lfe_percountry = pickle.load(f)
f.close()

years = np.arange(1950, 2120)

# Find and sort all variable names that contain "mmm_CMIP7"
mmm_vars = []
for var in ds_lfe_percountry.data_vars:
    if "mmm_CMIP7" in var and "_sm" not in var:
        mmm_vars.append(var)
mmm_vars.sort()

countries = ["Belgium", "China", "Nigeria"]
output_dir = "figures"
os.makedirs(output_dir, exist_ok=True)

for i in range(len(countries)):
    country = countries[i]
    ds_country = ds_lfe_percountry.sel(country=country)

    plt.figure(figsize=(9, 5.5))

    for j in range(len(mmm_vars)):
        mmm_var = mmm_vars[j]
        std_var = mmm_var.replace("mmm", "std")

        mean_vals = ds_country[mmm_var].values * 100
        std_vals = ds_country[std_var].values * 100

        # Clean up the variable name for the legend
        scenario_label = mmm_var.replace("mmm_CMIP7", "").strip("_")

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

    plt.title("Land Fraction Exposed to Heatwaves in " + country)
    plt.xlabel("Time")
    plt.ylabel("Area annually exposed to Heatwaves [%]")

    plt.xlim(1945, 2122)
    plt.xticks(np.arange(1960, 2121, 20))
    plt.ylim(-3, 105)
    plt.yticks(np.arange(0, 101, 20))

    plt.grid(True)
    plt.legend(title="Scenario", loc="upper left")

    save_path = output_dir + "/heatwave_exposure_" + country + ".png"
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    print("Saved:", save_path)

    plt.show()