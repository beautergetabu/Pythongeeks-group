# -*- coding: utf-8 -*-
"""
Created on Fri Nov 13 10:08:17 2026

@author: USER
"""

import pandas as pd
# a) Reading the README file and loading the two csv files
data_dr = "C:/Users/USER/OneDrive/Documents/Pythongeeks group/Data/FaiR_Input_for_FASTMIP/FaiR_Input_for_FASTMIP/README.md"
f = open(data_dr, 'r')
readme = f.read()
print(readme)  # The README is printed inorder to see the data description
f.close()
df_forced = pd.read_csv(r'C:\Users\USER\OneDrive\Documents\Pythongeeks group\Data\climate_assessment_forced_v20260325.csv')
df_full   = pd.read_csv(r'C:\Users\USER\OneDrive\Documents\Pythongeeks group\Data\climate_assessment_full_v20260325.csv')
# b) preprocessing the data to keep the temperature variable
print(df_forced.columns.tolist())
print(df_forced.head(3))
print(df_forced["variable"].unique()) # Sees all the six variables
temp_label = "Climate Assessment|Surface Temperature (GSAT)"
df_forced_T = df_forced[df_forced["variable"] == temp_label].copy() # keeps the temperature variable
df_full_T   = df_full[df_full["variable"] == temp_label].copy()

