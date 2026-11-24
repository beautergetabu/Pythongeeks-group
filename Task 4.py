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
import pandas as pd #Tables and data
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
gdf_country_borders = pd.read_pickle("gdf_country_borders.pkl")

# Inspect the GeoDataFrame
print(gdf_country_borders.head())
print(gdf_country_borders.columns)
print(gdf_country_borders.info())    
    



# Select lifetime exposure for the 2025 birth cohort
mmm_2025 = ds_le_percountry["mmm_CMIP7_H"].sel(birth_year=2025)

# Select the standard deviation
std_2025 = ds_le_percountry["std_CMIP7_H"].sel(birth_year=2025)

# Inspect the results
print(mmm_2025)
print(std_2025)


# Find the five countries with the highest lifetime exposure
top5_countries = mmm_2025.to_pandas().nlargest(5)

print(top5_countries)

    

# Convert the lifetime exposure data into a Pandas DataFrame
df_exposure = mmm_2025.to_dataframe(name="mmm")

# Convert the standard deviation data into a DataFrame
df_std = std_2025.to_dataframe(name="std")

# Combine the two DataFrames
df_exposure["std"] = df_std["std"]

# Calculate the lower and upper confidence interval
df_exposure["lower"] = df_exposure["mmm"] - 1.96 * df_exposure["std"]
df_exposure["upper"] = df_exposure["mmm"] + 1.96 * df_exposure["std"]

# Join the exposure data with the country borders
gdf_map = gdf_country_borders.join(df_exposure)

# Inspect the result
print(gdf_map.head())
print(gdf_map[["mmm", "std", "lower", "upper"]].head())
    
    

# Create the figure
fig, ax = plt.subplots(figsize=(15, 8))

# Draw the world map
gdf_map.plot(
    column="mmm",
    cmap="YlOrRd",
    legend=True,
    edgecolor="black",
    linewidth=0.3,
    missing_kwds={"color": "lightgrey"},
    ax=ax
)

# Select the 5 highest-exposure countries and Belgium
countries_to_annotate = top5_countries.index.tolist()
countries_to_annotate.append("Belgium")



# Set a different position for each annotation box
offsets = {
    "French Polynesia": (-120, 70),
    "Kuwait": (80, 70),
    "Qatar": (100, 20),
    "Puerto Rico": (100, -60),
    "United Arab Emirates": (100, -60),
    "Belgium": (-100, 40)
}




# Add labels and arrows
for country in countries_to_annotate:

    # Find a point inside the country
    point = gdf_map.loc[country, "geometry"].representative_point()

    # Get the exposure values
    mmm = gdf_map.loc[country, "mmm"]
    lower = gdf_map.loc[country, "lower"]
    upper = gdf_map.loc[country, "upper"]

    # Prepare the label
    label = (
        country +
        "\nMMM: " + str(round(mmm, 1)) +
        "\n95% interval: [" + str(round(lower, 1)) +
        ", " + str(round(upper, 1)) + "]"
    )
    
    dx, dy = offsets[country]

    # Add the annotation box and arrow
    ax.annotate(
        label,
        xy=(point.x, point.y),
        xytext=(dx, dy),
        textcoords="offset points",
        arrowprops=dict(arrowstyle="->", color="black"),
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="black"),
        fontsize=8,
        ha="left",
        annotation_clip=False
    )

# Add title and remove axes
ax.set_title(
    "Lifetime exposure to heatwaves for the 2025 birth cohort (CMIP7 High)",
    fontsize=14
)
ax.set_axis_off()

# Display the map
plt.show()