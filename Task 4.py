import pickle #Opens pkl dataset
import pandas as pd #Tables and data
import matplotlib.pyplot as plt #Creating figures and graphs



import numpy as np
import matplotlib.colors as mcolors

# Loading the lifetime exposure dataset

file_path = "data/ds_heatwavedarea_le_percountry.pkl"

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
    
    





file_path2 = "data/gdf_country_borders.pkl"

with open(file_path2, "rb") as file: #rb means read binary mode, this is necessary for pkl files
    gdf_country_borders = pickle.load(file)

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





## Task 4e - WORLD MAPS COMPARING PATHWAYS (2025 COHORT) ##

# Select the 2025 birth cohort data
ds_2025 = ds_le_percountry.sel(birth_year=2025)

# Calculate country-level differences across CMIP7 pathways and between CMIP7 & CMIP6
diffs = {
    "CMIP7: High - Medium (H - M)": ds_2025["mmm_CMIP7_H"] - ds_2025["mmm_CMIP7_M"],
    "CMIP7: High - Very Low (H - VL)": ds_2025["mmm_CMIP7_H"] - ds_2025["mmm_CMIP7_VL"],
    "CMIP7: Medium - Very Low (M - VL)": ds_2025["mmm_CMIP7_M"] - ds_2025["mmm_CMIP7_VL"],
    "High: CMIP7 (H) - CMIP6 (SSP585)": ds_2025["mmm_CMIP7_H"] - ds_2025["mmm_SSP585"],
    "Medium: CMIP7 (M) - CMIP6 (SSP245)": ds_2025["mmm_CMIP7_M"] - ds_2025["mmm_SSP245"],
    "Very Low: CMIP7 (VL) - CMIP6 (SSP119)": ds_2025["mmm_CMIP7_VL"] - ds_2025["mmm_SSP119"]
}

# Create a 2x3 grid of maps
fig, axes = plt.subplots(2, 3, figsize=(18, 9))
axes = axes.flatten()

for ax, (title, diff_da) in zip(axes, diffs.items()):

    # Join the difference values with the country borders
    df_diff = diff_da.to_dataframe(name="diff")
    gdf_diff = gdf_country_borders.join(df_diff)

    # Center the diverging color scale at 0
    max_abs = np.nanmax(np.abs(gdf_diff["diff"]))
    norm = mcolors.TwoSlopeNorm(vmin=-max_abs, vcenter=0, vmax=max_abs)

    # Plot the map
    gdf_diff.plot(
        column="diff",
        cmap="RdBu_r",
        norm=norm,
        legend=True,
        legend_kwds={"shrink": 0.6, "label": "Difference in heatwaves"},
        edgecolor="black",
        linewidth=0.2,
        missing_kwds={"color": "lightgrey"},
        ax=ax
    )

    ax.set_title(title, fontsize=11)
    ax.set_axis_off()

fig.suptitle(
    "Country-level differences in lifetime heatwave exposure (2025 birth cohort)",
    fontsize=15
)
plt.tight_layout()
plt.savefig("figures/pathway_differences_2025.png", dpi=300, bbox_inches="tight")
plt.show()


## Task 4f - TOP 10 COUNTRIES BAR PLOT (2025 COHORT, HIGH SCENARIO) ##

# Convert the 2025 High scenario mean and standard deviation into Pandas Series
mmm_2025_series = ds_le_percountry["mmm_CMIP7_H"].sel(birth_year=2025).to_pandas()
std_2025_series = ds_le_percountry["std_CMIP7_H"].sel(birth_year=2025).to_pandas()

# Find the 10 countries with the highest exposure
top10_mmm = mmm_2025_series.nlargest(10)
top10_std = std_2025_series.loc[top10_mmm.index]

# Calculate the 95% confidence interval half-width (assuming normal distribution)
ci_95 = 1.96 * top10_std

# Reverse the order so the highest country appears at the top of the chart
top10_mmm = top10_mmm.iloc[::-1]
ci_95 = ci_95.iloc[::-1]

# Create the horizontal bar plot with error bars
fig, ax = plt.subplots(figsize=(10, 6))

ax.barh(
    top10_mmm.index,
    top10_mmm.values,
    xerr=ci_95.values,
    color="orangered",
    edgecolor="black",
    capsize=4,
    alpha=0.85
)

# Add labels, title, and grid
ax.set_xlabel("Lifetime exposure to heatwaves")
ax.set_ylabel("Country")
ax.set_title("Top 10 countries for lifetime heatwave exposure in 2025 (CMIP7 High, with 95% CI)")
ax.grid(axis="x", linestyle="--", alpha=0.6)

plt.tight_layout()
plt.savefig("figures/top10_countries_2025.png", dpi=300, bbox_inches="tight")
plt.show()


## Task 4g - WORLD MAP COMPARING 2025 VS. 1950 COHORT (HIGH SCENARIO) ##

# Extract the multi-model mean for 1950 and 2025 under the High scenario
mmm_1950 = ds_le_percountry["mmm_CMIP7_H"].sel(birth_year=1950)
mmm_2025 = ds_le_percountry["mmm_CMIP7_H"].sel(birth_year=2025)

# Combine 1950, 2025, and the difference into one DataFrame
df_compare = mmm_1950.to_dataframe(name="mmm_1950")
df_compare["mmm_2025"] = mmm_2025.to_pandas()
df_compare["increase"] = df_compare["mmm_2025"] - df_compare["mmm_1950"]

# Join with country borders
gdf_compare = gdf_country_borders.join(df_compare)

# Use the same maximum color scale for 1950 and 2025 so they are directly comparable
vmax_shared = gdf_compare[["mmm_1950", "mmm_2025"]].max().max()

# Create a 1x3 grid of maps (unpack directly into ax1, ax2, ax3)
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(20, 6))

# Panel 1: 1950 birth cohort
gdf_compare.plot(
    column="mmm_1950",
    cmap="YlOrRd",
    vmin=0,
    vmax=vmax_shared,
    legend=True,
    legend_kwds={"shrink": 0.6, "label": "Heatwaves"},
    edgecolor="black",
    linewidth=0.2,
    missing_kwds={"color": "lightgrey"},
    ax=ax1
)
ax1.set_title("1950 Birth Cohort (Great-Grandparents)")
ax1.set_axis_off()

# Panel 2: 2025 birth cohort
gdf_compare.plot(
    column="mmm_2025",
    cmap="YlOrRd",
    vmin=0,
    vmax=vmax_shared,
    legend=True,
    legend_kwds={"shrink": 0.6, "label": "Heatwaves"},
    edgecolor="black",
    linewidth=0.2,
    missing_kwds={"color": "lightgrey"},
    ax=ax2
)
ax2.set_title("2025 Birth Cohort (Children)")
ax2.set_axis_off()

# Panel 3: Difference (2025 minus 1950)
gdf_compare.plot(
    column="increase",
    cmap="PuRd",
    legend=True,
    legend_kwds={"shrink": 0.6, "label": "Additional heatwaves"},
    edgecolor="black",
    linewidth=0.2,
    missing_kwds={"color": "lightgrey"},
    ax=ax3
)
ax3.set_title("Increase in Exposure (2025 minus 1950)")
ax3.set_axis_off()

fig.suptitle(
    "Comparison of lifetime heatwave exposure: 2025 vs. 1950 birth cohort (CMIP7 High)",
    fontsize=15
)
plt.tight_layout()
plt.savefig("figures/cohort_comparison_2025_vs_1950.png", dpi=300, bbox_inches="tight")
plt.show()

