import pickle
import numpy as np
import matplotlib.pyplot as plt

file_path = r"C:\Users\Oscar\OneDrive - KU Leuven\Ma1\Q1\Environmental programming\Project 2 - Lifetime Exposure from Climate Extremes with the latest Climate Projections\Data\ds_heatwavedarea_lfe_percountry.pkl"
f = open(file_path, "rb")
ds_lfe_percountry = pickle.load(f)
f.close()

years = np.arange(1950, 2120)

# Select a country from the dataset
country = "China"
ds_country = ds_lfe_percountry.sel(country=country)

# Find all variable names that contain "mmm_CMIP7"
mmm_vars = []
for var in ds_country.data_vars:
    if "mmm_CMIP7" in var:
        mmm_vars.append(var)

# Create the figure and plot each scenario
plt.figure(figsize=(9, 5.5))

for i in range(len(mmm_vars)):
    var_name = mmm_vars[i]
    mean_vals = ds_country[var_name].values

    # Convert fraction (0 to 1) to percentage (0 to 100%)
    if np.nanmax(mean_vals) <= 1.0:
        mean_vals = mean_vals * 100

    # Clean up the variable name for the legend
    scenario_label = var_name.replace("mmm_CMIP7", "").strip("_")

    # Plot the line for this scenario (matplotlib assigns colors automatically)
    plt.plot(years, mean_vals, label=scenario_label, linewidth=2)

plt.title("Land Fraction Exposed to Heatwaves in " + country)
plt.xlabel("Time")
plt.ylabel("Area annually exposed to Heatwaves [%]")

plt.xlim(1945, 2122)
plt.xticks(np.arange(1960, 2121, 20))
plt.ylim(-3, 105)
plt.yticks(np.arange(0, 101, 20))

plt.grid(True)
plt.legend(title="Scenario", loc="upper left")

plt.show()