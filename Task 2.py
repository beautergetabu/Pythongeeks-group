import pandas as pd
import matplotlib.pyplot as plt

# Relative path so the script works on every teammate's computer
data_dir = "data/FaiR_Input_for_FASTMIP/"
df = pd.read_csv(data_dir + "climate_assessment_forced_v20260325.csv")

# Isolate the numeric year columns for the X-axis
year_columns = []
years_numeric = []

for col in df.columns:
    if col.isdigit():
        year_columns.append(col)
        years_numeric.append(int(col))

# Initialize the plot figure
plt.figure(figsize=(11, 6))

# Get all unique scenario names in the dataset
unique_scenarios = df["scenario"].unique()

# Loop through each scenario and plot its average line
for i in range(len(unique_scenarios)):
    scen = unique_scenarios[i]
    scen_df = df[df["scenario"] == scen]
    mean_values = scen_df[year_columns].mean(axis=0)

    plt.plot(years_numeric, mean_values, linewidth=2, label=str(scen))

# Get variable name and unit for the title and axis labels
if "variable" in df.columns:
    var_name = df["variable"].iloc[0]
else:
    var_name = "Climate Pathway"

if "unit" in df.columns:
    unit_name = df["unit"].iloc[0]
else:
    unit_name = "Value"

plt.title(var_name + " Comparison Across Scenarios")
plt.xlabel("Year")
plt.ylabel("Value (" + unit_name + ")")

plt.legend(title="Scenarios")
plt.grid(True)

plt.show()
