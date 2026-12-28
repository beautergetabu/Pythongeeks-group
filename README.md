# Pythongeeks Group: Heatwave Exposure Across Generations (CMIP7 vs. CMIP6)

## Project Overview
This repository investigates global mean temperature (GMT) trajectories and country-level heatwave exposure under the new **ScenarioMIP for CMIP7** pathways compared against **CMIP6 SSP** scenarios. Specifically, our workflow evaluates:
1. **Global Mean Temperature Pathways (`2000–2150`):** Processing FaIR v2.2.4 ensemble outputs (`forced` and `full` responses) across seven CMIP7 scenarios.
2. **Annual Land Fraction Exposed (`LFE`, `1950–2119`):** Quantifying the national land area annually exposed to heatwaves (`multi-model mean ± 1 std`) across countries and emission pathways.
3. **Generational Lifetime Exposure (`LE`, `1950–2025` birth cohorts):** Assessing cumulative lifetime heatwave exposure across birth cohorts, global choropleth maps, pathway differences, and generational comparisons (`2025` vs. `1950`).

## Purpose
 The project connects global temperature pathways with country-level heatwave exposure. It summarizes how annual land exposure and cumulative lifetime exposure vary across climate scenarios and birth cohorts. These are scenario-based projections, not predictions of a single future.

---

## Repository Structure

```text                                   
Pythongeeks-group/
├── data/                                          # Raw CSVs & processed .pkl datasets (see Setup)
├── figures/                                       # Exported high-resolution figures & workflow chart
├── notebooks/                                     # Interactive Jupyter Notebook tutorials
│   ├── GMT_Pathways_CMIP7.ipynb                   # Task 2: CMIP7 temperature pathways
│   └── land_fraction_and_lifetime_exposure.ipynb  # Tasks 3 & 4: LFE, LE cohorts, maps & discussions
├── README.md                                      # Modular Python script wrapping Tasks 3 & 4
├── environment.yml                                # Conda environment specification
└── land_fraction_and_lifetime_exposure.py         # Project documentation and user manual
```

---

## Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com
cd Pythongeeks-group
```

### 2. Create and Activate the Conda Environment
Recreate the exact Python environment (including `xarray`, `geopandas`, `pandas`, `numpy`, and `matplotlib`) using `environment.yml`:
```bash
conda env create -f environment.yml
conda activate <environment_name>
```
*(Check line 1 of `environment.yml` for the exact `<environment_name>`).*

### 3. Place Course Datasets in `data/`
Because large `.pkl` climate datasets are excluded from version control, place the following course files into the `data/` folder before running the notebooks or scripts:
* `data/FaiR_Input_for_FASTMIP/` (`climate_assessment_forced_v20260325.csv`, `climate_assessment_full_v20260325.csv`)
* `data/ds_heatwavedarea_lfe_percountry.pkl`
* `data/ds_heatwavedarea_le_percountry.pkl`
* `data/gdf_country_borders.pkl`

---

## How to Run the Project (Execution Order)

1. **Task 2 — CMIP7 Global Mean Temperature Pathways:**
   Open and run all cells in `notebooks/GMT_Pathways_CMIP7.ipynb`. This cleans the FaIR CSV outputs, builds the 4D `xarray.Dataset` (`data/ds_GMT_CMIP7.pkl`), and saves the temperature pathway figure to `figures/`.
2. **Tasks 3 & 4 — Land Fraction & Lifetime Exposure Analysis:**
   Open and run all cells in `notebooks/land_fraction_and_lifetime_exposure.ipynb` (`Kernel -> Restart & Run All`). This generates all country time series, cohort curves, global choropleth maps, pathway difference maps, and generational comparison plots in `figures/`.
3. **Standalone Modular Script (Tasks 3 & 4):**
   To reproduce all Task 3 and Task 4 figures directly from the terminal without opening Jupyter:
   ```bash
   python land_fraction_and_lifetime_exposure.py
   ```

---

## Team Members
* **[Member 1 Beauter Eugene]** (`@beautergetabu`) — Task 2 (`GMT_Pathways_CMIP7.ipynb`), flowchart & data processing
* **[Member 2 Oscar Schulte]** (`@TerrieurAlain`) — Task 3 (Land Fraction Exposed analysis)
* **[Member 3 Henry Deraedt]** (`@hderaedt`) — Task 4 (Lifetime Exposure cohorts, maps & visualization)
* **[Member 4 James Ogutu]** (`@Bachmaker`) — Modular script (`land_fraction_and_lifetime_exposure.py`), flowchart & documentation

---

## References
* IPCC (2021). *Climate Change 2021: The Physical Science Basis. Contribution of Working Group I to the Sixth Assessment Report of the Intergovernmental Panel on Climate Change*. Cambridge University Press.
* O'Neill, B. C., et al. (2016). The Scenario Model Intercomparison Project (ScenarioMIP) for CMIP6. *Geoscientific Model Development*, 9, 3461–3482. https://doi.org
* Thiery, W., et al. (2021). Intergenerational inequities in exposure to climate extremes. *Science*, 374(6564), 158–160. https://doi.org
* van Vuuren, D. P., et al. (2026). The Scenario Model Intercomparison Project for CMIP7 (ScenarioMIP-CMIP7). *Geoscientific Model Development*, 19, 2627–2652. https://doi.org
