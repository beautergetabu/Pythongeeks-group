import pandas as pd
import pickle
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

# 1a) Locate the data folder relative to this script instead of using a
# hard-coded absolute path, so the code works on every computer.
data_dir = Path("Data") / "FaiR_Input_for_FASTMIP"
figures_dir = Path("figures")

# 1a) Read and display the README file that describes the FaIR data.
with open(data_dir / "README.md", "r", encoding="utf-8") as readme_file:
    readme = readme_file.read()
print(readme)

# 1a) Load the forced and full natural-variability climate simulations.
df_forced = pd.read_csv(data_dir / "climate_assessment_forced_v20260325.csv")
df_full = pd.read_csv(data_dir / "climate_assessment_full_v20260325.csv")

# 1b) Keep only the surface-temperature variable from each dataset.
print("Forced columns:", df_forced.columns.tolist())
print(df_forced.head(3))
print("Available variables:", df_forced["variable"].unique())

temp_label = "Climate Assessment|Surface Temperature (GSAT)"
df_forced_T = df_forced[df_forced["variable"] == temp_label].copy()
df_full_T = df_full[df_full["variable"] == temp_label].copy()

# Check that filtering leaves one variable and report the original/filtered sizes.
print("Variables left:",
      df_forced_T["variable"].nunique(),
      df_full_T["variable"].nunique())
print("Temperature units:", df_forced_T["unit"].unique())
print("Forced dataset shape:", df_forced.shape, "->", df_forced_T.shape)
# Identify whether a row belongs to the forced or full simulation.
df_forced_T["response"] = "forced"
df_full_T["response"] = "full"

# Stack the two tables and rename ensemble_member to the assignment name.
df = pd.concat([df_forced_T, df_full_T], ignore_index=True)
df = df.rename(columns={"ensemble_member": "fair_config"})

# 1c) Find the year columns and convert the wide table into an xarray Dataset.
year_cols = [c for c in df.columns if str(c).isdigit()]
print(year_cols[0], "...", year_cols[-1], f"({len(year_cols)} years)")

# Use response, fair_config, and scenario as row coordinates.
wide = df.set_index(["response", "fair_config", "scenario"])[year_cols]

# Convert year labels from strings to integers.
wide.columns = wide.columns.astype(int)
wide.columns.name = "year"

# Stop if the same response/ensemble/scenario combination occurs more than once.
assert wide.index.is_unique, "Duplicate rows found: check model or climate_model"
