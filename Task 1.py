import pandas as pd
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
