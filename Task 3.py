import os
import pickle
import numpy as np
import matplotlib.pyplot as plt

file_path = "data/ds_heatwavedarea_lfe_percountry.pkl"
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

output_dir = "figures"
os.makedirs(output_dir, exist_ok=True)

def plot_country(country):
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

countries = ["Belgium", "China", "Nigeria"]
for i in range(len(countries)):
    plot_country(countries[i])

# Find the High scenario variable name
high_var = ""
for i in range(len(mmm_vars)):
    var = mmm_vars[i]
    parts = var.lower().split("_")
    if ("h" in parts or "high" in parts) and "low" not in var.lower():
        high_var = var

# Extract the 2100 exposure percentages for all countries under the High scenario
idx_2100 = np.where(years == 2100)[0][0]
all_countries = ds_lfe_percountry.coords["country"].values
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

print("Smallest in 2100 (" + high_var + "):", min_country, round(min_val, 2), "%")
print("Largest in 2100 (" + high_var + "):", max_country, round(max_val, 2), "%")

plot_country(min_country)
plot_country(max_country)