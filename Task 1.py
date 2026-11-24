import pandas as pd
# Reading the README file and loading the two csv files
data_dir = "data/FaiR_Input_for_FASTMIP/"

f = open(data_dir + "README.md", "r", encoding="utf-8")
readme = f.read()
print(readme)  # The README is printed inorder to see the data description
f.close()

df_forced = pd.read_csv(data_dir + "climate_assessment_forced_v20260325.csv")
df_full = pd.read_csv(data_dir + "climate_assessment_full_v20260325.csv")

# Preprocessing the data to keep the temperature variable
print(df_forced.columns.tolist())
print(df_forced.head(3))
print(df_forced["variable"].unique()) # Sees all the six variables

temp_label = "Climate Assessment|Surface Temperature (GSAT)"
df_forced_T = df_forced[df_forced["variable"] == temp_label].copy() # keeps the temperature variable
df_full_T   = df_full[df_full["variable"] == temp_label].copy()