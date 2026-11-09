# -*- coding: utf-8 -*-
"""
Created on Mon Nov  9 14:36:55 2026

@author: Oscar
"""



import pandas as pd
df=pd.read_csv(r'C:\Users\Bachj\Desktop\EP GW\Files\Project 2 - Lifetime Exp\Data\climate_assessment_forced_v20260325.csv')

import matplotlib.pyplot as plt

# 1. Isolate the numeric year columns for the X-axis
year_columns = [col for col in df.columns if col.isdigit()]
years_numeric = [int(year) for year in year_columns]

# 2. Initialize the plot canvas
plt.figure(figsize=(11, 6))

# 3. Get all the unique scenario names present in your dataset
# This will catch 'High', 'Medium', 'Medium-low', or any SSP variants present
unique_scenarios = df['scenario'].unique()

# 4. Loop through each scenario and plot its data line
for scen in unique_scenarios:
    # Filter the dataframe to only rows matching the current scenario
    scen_df = df[df['scenario'] == scen]
    
    # Average the years across rows (in case there are multiple models/ensemble members)
    mean_values = scen_df[year_columns].mean(axis=0)
    
    # Plot this scenario line on the shared graph
    plt.plot(years_numeric, mean_values, linewidth=2, label=str(scen))

# 5. Styling, legends, and axis descriptions
# Get variable metadata safely from the first row for the title/labels
var_name = df['variable'].iloc[0] if 'variable' in df.columns else 'Climate Pathway'
unit_name = df['unit'].iloc[0] if 'unit' in df.columns else 'Value'

plt.title(f"{var_name} Comparison Across Scenarios", fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Year', fontsize=12)
plt.ylabel(f"Value ({unit_name})", fontsize=12)

# Place the legend neatly outside or in the corner
plt.legend(title="Scenarios", loc='best', frameon=True, shadow=False)
plt.grid(True, linestyle='--', alpha=0.5)

# Tight layout ensures text doesn't get cut off in Spyder
plt.tight_layout()

# 6. Render the multi-line chart
plt.show()
