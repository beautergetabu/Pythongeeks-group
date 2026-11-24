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
#import xarray as xr #Works with multidimensional datasets
#import numpy as np #Numerical calculations
#import pandas as pd #Tables and data
import matplotlib.pyplot as plt #Creating figures and graphs
import geopandas as gpd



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

# Finding the countries with the highest and lowest exposure
# for the 2025 birth cohort under the High scenario
exposure_2025 = ds_le_percountry["mmm_CMIP7_H"].sel(birth_year=2025)

highest_country = exposure_2025.idxmax(dim="country").item()
lowest_country = exposure_2025.idxmin(dim="country").item()

print("Highest exposure:", highest_country)
print("Lowest exposure:", lowest_country)


# Defining the five countries we need to plot
countries = ["Belgium", "China", "Nigeria",
             highest_country, lowest_country]

# Defining the CMIP7 scenarios
scenarios = ["H", "HL", "M", "ML", "L", "LN", "VL"]

# Extracting the birth years
birth_year = ds_le_percountry.birth_year.values

# For loop to create one figure for each country
for country in countries:

    plt.figure(figsize=(10, 6))

    # For loop through the seven scenarios
    for scenario in scenarios:

        # Select the multi-model mean
        mmm = ds_le_percountry["mmm_CMIP7_" + scenario].sel(country=country)

        # Select the standard deviation
        std = ds_le_percountry["std_CMIP7_" + scenario].sel(country=country)

        # Plot the multi-model mean
        plt.plot(birth_year, mmm, label=scenario)

        # Add the uncertainty area
        plt.fill_between(birth_year, mmm - std, mmm + std, alpha=0.2)

    # Add labels and title
    plt.xlabel("Birth year")
    plt.ylabel("Lifetime exposure to heatwaves")
    plt.title("Lifetime exposure to heatwaves in " + country + " (CMIP7)")

    # Add legend and grid
    plt.legend(title="Scenario")
    plt.grid()

    # Display the figure
    plt.show()
    
    
    
    
## Task 4b ##

# Defining the five countries we need to plot
countries = ["Belgium", "China", "Nigeria",
             highest_country, lowest_country]

# Defining the CMIP6 scenarios
scenarios = ["SSP119", "SSP245", "SSP585"]

# Extracting the birth years
birth_year = ds_le_percountry.birth_year.values

# For loop to create one figure for each country
for country in countries:

    plt.figure(figsize=(10, 6))

    # For loop through the seven scenarios
    for scenario in scenarios:

        # Select the multi-model mean
        mmm = ds_le_percountry["mmm_" + scenario].sel(country=country)

        # Select the standard deviation
        std = ds_le_percountry["std_" + scenario].sel(country=country)

        # Plot the multi-model mean
        plt.plot(birth_year, mmm, label=scenario)

        # Add the uncertainty area
        plt.fill_between(birth_year, mmm - std, mmm + std, alpha=0.2)

    # Add labels and title
    plt.xlabel("Birth year")
    plt.ylabel("Lifetime exposure to heatwaves")
    plt.title("Lifetime exposure to heatwaves in " + country + " (CMIP6)")

    # Add legend and grid
    plt.legend(title="Scenario")
    plt.grid()

    # Display the figure
    plt.show()
    
    

    
## Task 4d - WORLD MAP ##
    
    

# Load the country borders
gdf_country_borders = gpd.read_pickle("gdf_country_borders.pkl")

# Inspect the GeoDataFrame
print(gdf_country_borders.head())
print(gdf_country_borders.columns)
print(gdf_country_borders.info())    
    
    
    
    
    
    
    
    
    
    
    
