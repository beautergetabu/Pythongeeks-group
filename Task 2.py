import pandas as pd
import pickle
import xarray
import matplotlib.pyplot as plt


# User can enter working directory path here
# Directory should contain the two csv files + README
data_dir = "data/FaiR_Input_for_FASTMIP/"


# Opening, printing and closing the README to obtain information about the data
readmefile = open(data_dir + "README.md", "r")
print(readmefile.read())
readmefile.close()


# Loading the two csv files using pandas
df_forced = pd.read_csv(data_dir + "climate_assessment_forced_v20260325.csv")
df_full = pd.read_csv(data_dir + "climate_assessment_full_v20260325.csv")





#Exploring data


# Dimensions
print(df_forced.shape)
print(df_full.shape)

# First 5 rows
print(df_forced.head())
print(df_full.head())

# Column names
print(df_forced.columns.tolist())
print(df_full.columns.tolist())

# Unique values
print("Scenarios forced:", df_forced['scenario'].unique())
print("Scenarios full:", df_full['scenario'].unique())

print("Region forced:", df_forced['region'].unique())
print("Region full:", df_full['region'].unique())

print("Model forced:", df_forced['model'].unique())
print("Model full:", df_full['model'].unique())

print("Variables forced:", df_forced['variable'].unique())
print("Variables full:", df_full['variable'].unique())

print("Climate model forced:", df_forced['climate_model'].unique())
print("Climate model full:", df_full['climate_model'].unique())

print("Calibration forced:", df_forced['calibration'].unique())
print("Calibration full:", df_full['calibration'].unique())



# Number of unique ensemble members
print("Number of ensemble members forced:", df_forced['ensemble_member'].nunique())
print("Number of ensemble members full:", df_full['ensemble_member'].nunique())

#Summary fpr notebook
#Overview of the two input datasets

overview = pd.DataFrame({
    "Forced": [
        df_forced.shape[0],
        df_forced.shape[1],
        df_forced["variable"].nunique(),
        df_forced["scenario"].nunique(),
        df_forced["ensemble_member"].nunique(),
        df_forced["climate_model"].nunique()
    ],
    "Full": [
        df_full.shape[0],
        df_full.shape[1],
        df_full["variable"].nunique(),
        df_full["scenario"].nunique(),
        df_full["ensemble_member"].nunique(),
        df_full["climate_model"].nunique()
    ]
}, index=[
    "Number of rows",
    "Number of columns",
    "Number of variables",
    "Number of scenarios",
    "Number of ensemble members",
    "Number of FaIR configurations"
])

print(overview)


#Filtering for GMT

# We keep only those rows for which the column "variable" is GSAT (temp. deviation)
# Because the assignment asks this + this is what we will want to plot later
# This results in two filtered datasets (forced and full) with temperature only

temperature_forced = df_forced[
    df_forced["variable"] == "Climate Assessment|Surface Temperature (GSAT)"
]

temperature_full = df_full[
    df_full["variable"] == "Climate Assessment|Surface Temperature (GSAT)"
]



#Further preprocessing

# Extracting the years included in the dataset
# Both datasets contain the same columns so we only need to do this once

year_columns = []
year_integers = []

for col in temperature_forced.columns:
    if col.isdigit():
        year_columns.append(col)
        year_integers.append(int(col))


# Scenario names in assignment and datasets do not match
# Creates two lists
# Order is important: corresponding scenario names should match!

scenarios = ["High", "High-to-Low", "Medium", "Medium-to-Low",
             "Low", "Very Low", "Low-to-Negative"]

original_scenarios = [
    "SSP3 - High Emissions",
    "SSP5 - Medium-Low Emissions_a",
    "SSP2 - Medium Emissions",
    "SSP2 - Medium-Low Emissions",
    "SSP2 - Low Emissions",
    "SSP1 - Very Low Emissions",
    "SSP2 - Low Overshoot_a"
]








# Assignment asks for a multi dimensional dataset with 4 dimensions:
    # response = forced or full
    # fair_config = version of fair simulator (2.2.4 for all observations)
    # year
    # scenario

# This means that ensemble_member is lost in the dataset we aim for
# We calculate the median and 33rd-67th percentile range over all ensemble_members


# Calculate median and uncertainty range for forced

mean_forced = []
lower_forced = []
upper_forced = []

for j in range(7):
    scenario_data = temperature_forced[
        temperature_forced["scenario"] == original_scenarios[j]
    ]

    mean_forced.append(scenario_data[year_columns].quantile(0.50, axis=0).values)

    lower_forced.append(scenario_data[year_columns].quantile(0.33, axis=0).values)

    upper_forced.append(scenario_data[year_columns].quantile(0.67, axis=0).values)


# Calculate median and uncertainty range for full

mean_full = []
lower_full = []
upper_full = []

for j in range(7):
    scenario_data = temperature_full[
        temperature_full["scenario"] == original_scenarios[j]
    ]

    mean_full.append(scenario_data[year_columns].quantile(0.50, axis=0).values)

    lower_full.append(scenario_data[year_columns].quantile(0.33, axis=0).values)

    upper_full.append(scenario_data[year_columns].quantile(0.67, axis=0).values)


# Creating the multidimensional xarray dataset
# 3 variables: median, lower and upper temperature
# 4 coordinates/dimensions

ds_GMT_CMIP7 = xarray.Dataset(
    {
        "GMT_mean": (["response", "fair_config", "scenario", "year"],
                     [[mean_forced,], [mean_full,]]),

        "GMT_lower": (["response", "fair_config", "scenario", "year"],
                      [[lower_forced,], [lower_full,]]),

        "GMT_upper": (["response", "fair_config", "scenario", "year"],
                      [[upper_forced,], [upper_full,]])
    },
    coords={
        "response": ["forced", "full"],
        "fair_config": ["fair-2.2.4"],
        "scenario": scenarios,
        "year": year_integers
    }
)

print(ds_GMT_CMIP7)






# Saving the dataset as a pickle file

file = open("ds_GMT_CMIP7.pkl", "wb")
pickle.dump(ds_GMT_CMIP7, file)
file.close()
















# Checking that filtering leaves one variable and reports the filtered sizes.
print("Variables left:",
      df_forced_T["variable"].nunique(),
      df_full_T["variable"].nunique())
print("Temperature units:", df_forced_T["unit"].unique())
print("Forced dataset shape:", df_forced.shape, "->", df_forced_T.shape)
# Identifying whether a row belongs to the forced or full simulation.
df_forced_T["response"] = "forced"
df_full_T["response"] = "full"

# Stacking the two tables and renaming ensemble_member to the assignment name.
df = pd.concat([df_forced_T, df_full_T], ignore_index=True)
df = df.rename(columns={"ensemble_member": "fair_config"})

# 1c) Finding the year columns and converting the wide table into an xarray Dataset.
year_cols = [c for c in df.columns if str(c).isdigit()]
print(year_cols[0], "...", year_cols[-1], f"({len(year_cols)} years)")

# Using response, fair_config, and scenario as row coordinates.
wide = df.set_index(["response", "fair_config", "scenario"])[year_cols]

# Converting year labels from strings to integers.
wide.columns = wide.columns.astype(int)
wide.columns.name = "year"

# Stop if the same response/ensemble/scenario combination occurs more than once.
assert wide.index.is_unique, "Duplicate rows found: check model or climate_model"

# Buildiing the Dataset with the required dimensions and GMT variable.
ds_GMT_CMIP7 = (wide.stack()
                    .rename("GMT")
                    .to_xarray()
                    .transpose("response", "fair_config", "year", "scenario")
                    .to_dataset())

# Displaying the Dataset and its scenario coordinate for verification.
print(ds_GMT_CMIP7)
print("Response values:", ds_GMT_CMIP7.response.values)
for scenario in ds_GMT_CMIP7.scenario.values:
    print(repr(scenario))

# 2d) Renaming the raw scenario labels to the short labels in Table 1.
scenario_names = {
    "SSP1 - Very Low Emissions": "Very Low (VL)",
    "SSP2 - Low Emissions": "Low (L)",
    "SSP2 - Low Overshoot_a": "Low-to-Negative (LN)",
    "SSP2 - Medium Emissions": "Medium (M)",
    "SSP2 - Medium-Low Emissions": "Medium-to-Low (ML)",
    "SSP3 - High Emissions": "High (H)",
    "SSP5 - Medium-Low Emissions_a": "High-to-Low (HL)",
}
ds_GMT_CMIP7 = ds_GMT_CMIP7.assign_coords(
    scenario=[scenario_names[str(s)] for s in ds_GMT_CMIP7.scenario.values]
)

# 2e) Saving the processed Dataset in the project data folder.
pickle_path = data_dir / "ds_GMT_CMIP7.pkl"
with open(pickle_path, "wb") as pickle_file:
    pickle.dump(ds_GMT_CMIP7, pickle_file)
print("Saved Dataset:", pickle_path)

# 2f) Plot the GMT pathway for each scenario using the full simulations.
# Averaging across fair_config gives the ensemble mean; the shading shows
# one standard deviation around that mean.
scenario_order = [
    "High (H)",
    "High-to-Low (HL)",
    "Medium (M)",
    "Medium-to-Low (ML)",
    "Low (L)",
    "Very Low (VL)",
    "Low-to-Negative (LN)",
]

fig, ax = plt.subplots(figsize=(11, 6))

for scenario_name in scenario_order:
    # Select one scenario and the full response.
    scenario_data = ds_GMT_CMIP7["GMT"].sel(
        response="full",
        scenario=scenario_name,
    )

    # Calculate the mean and standard deviation across FaIR configurations.
    mean_pathway = scenario_data.mean(dim="fair_config")
    std_pathway = scenario_data.std(dim="fair_config")

    ax.plot(
        mean_pathway["year"],
        mean_pathway,
        linewidth=2,
        label=scenario_name,
    )
    ax.fill_between(
        mean_pathway["year"].values,
        (mean_pathway - std_pathway).values,
        (mean_pathway + std_pathway).values,
        alpha=0.12,
    )



# Format and save the GMT pathway figure.
ax.set_title("CMIP7 GMT Pathways from the FaIR Ensemble")
ax.set_xlabel("Year")
ax.set_ylabel("Surface temperature anomaly (K)")
ax.legend(title="Scenario", ncol=2)
ax.grid(True, alpha=0.3)
fig.tight_layout()

figure_path = figures_dir / "GMT_CMIP7_pathways.png"
fig.savefig(figure_path, dpi=300, bbox_inches="tight")
print("Saved figure:", figure_path)
plt.close(fig)

