#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 10:00:33 2026

@author: henry
"""

import os
os.getcwd()

os.chdir("/Users/henry/Desktop/Env_progr/Project/Data")
os.getcwd()


import pickle #Opens pkl dataset
import xarray as xr #Works with multidimensional datasets
import numpy as np #Numerical calculations
import pandas as pd #Tables and data
import matplotlib.pyplot as plt #Creating figures and graphs


# Loading the lifetime exposure dataset

file_path = "/Users/henry/Desktop/Env_progr/Project/Data/ds_heatwavedarea_le_percountry.pkl"

with open(file_path, "rb") as file: #rb means read binary mode, this is necessary for pkl files
    ds_le_percountry = pickle.load(file)
    

# Inspecting the dataset / Learning about the structure of xarray.datasets

print(type(ds_le_percountry)) # What type is the dataset?
print(ds_le_percountry) # What is the structure of the dataset?
print(ds_le_percountry.dims) # What are the dimensions of the dataset?
print(ds_le_percountry.coords) # Display coordinates
print(ds_le_percountry.data_vars) # Display variables

print(ds_le_percountry.coords["quantile"])# Check the scalar coordinate
print(ds_le_percountry["median_BE"])

print(ds_le_percountry.birth_year.values) # Check birth years

print(ds_le_percountry.country.values) # Check country names

print("Belgium" in ds_le_percountry.country.values) # Check wether Belgium is present

print(ds_le_percountry["mmm_CMIP7_H"].sel(country="Belgium")) #Look at the lifetime exposure data for Belgium under the High scenario


## Task 4a ##

 
# Selecting the country
country = "Belgium"

# Defining CMIP7 scenarios
scenarios = ["H", "HL", "M", "ML", "L", "LN", "VL"]

# Extracting the birth years
birth_year = ds_le_percountry.birth_year.values

# Setting up the figure
plt.figure(figsize=(10, 6))





