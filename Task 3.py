import pickle
import numpy as np

file_path = r"C:\Users\Oscar\OneDrive - KU Leuven\Ma1\Q1\Environmental programming\Project 2 - Lifetime Exposure from Climate Extremes with the latest Climate Projections\Data\ds_heatwavedarea_lfe_percountry.pkl"

with open(file_path, "rb") as f:
    ds_lfe = pickle.load(f)

# Display the full structure (dimensions, coordinates, data variables, and attributes)
print("--- Dataset Structure ---")
print(ds_lfe)

# Display coordinates explicitly
print("\n--- Coordinates ---")
print(ds_lfe.coords)

# Display data variables explicitly
print("\n--- Variables ---")
print(ds_lfe.data_vars)

years = np.arange(1950, 2119)