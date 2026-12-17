# Project Report

*The project will be structured using the CRISP-DM framework. Details about the framework can be found [here](https://www.datascience-pm.com/crisp-dm-2/). We will not conduct the deployment step. This page will serve as your project report. The current content provides a rough structure and helps you keep track of the deadlines for each deliverable. The first- and second-level headings should remain as provided in the template. All other content can be freely edited and adapted to your project.*

## Project Details

> ⚠️ **Deliverable - 24.09.2026:** Add the names of all team members and their non-binding tasks. Invite all coaches to your repositories.

### Team Members

| Name | Major task |
|--------|------------|
| Elias Schwegler | TBD — data sourcing / modelling |
| Flurin Yenigün | TBD — analysis / visualisation |


### Project Name

> ⚠️ **Deliverable - 15.10.2026:** Define a project name.

**Untapped Sun – Forecasting Solar Generation in Lucerne**

### Pitch

> ⚠️ **Deliverable - 15.10.2026:** Write a short pitch.

*Write a 3 to 5 sentence pitch using [this](https://www.linkedin.com/posts/maabrahams_how-to-make-a-compelling-quick-pitch-activity-7179128237782970369-Qa6o/) as a guideline.*

**What if you could** build a complete picture of solar power in Canton Lucerne from open data alone? **So that** planners and grid operators can see how fast the region's PV fleet has grown (17,205 plants, 647 MW), estimate how much it produces under different weather and seasons, and how much roof and facade potential remains, which helps raise the share of renewable energy. **For example,** we combine the SFOE plant register (capacity, start date, tilt and orientation), MeteoSwiss radiation and temperature from station Luzern, and hourly Swiss solar generation from Energy-Charts into one cleaned, hourly dataset. **And that's not all:** this dataset lets us explore seasonal patterns, such as the winter share, and test how well a simple weather-based forecast works.

---

# 1. Business Understanding

## Problem Statement

> ⚠️ **Deliverable - 22.10.2026:** Write a short problem statement.

*Describe the problem that should be solved in two sentences.*

Canton Lucerne’s solar capacity doubled from 326 MW at the end of 2022 to 652 MW in October 2026, and its output fluctuates strongly with weather and season, which makes grid planning and the shifting of flexible loads (heat pumps, EV charging, batteries) harder. We investigate how well hourly solar generation in Lucerne can be forecast one day ahead from open data with a SARIMAX model.

## Goals

> ⚠️ **Deliverable - 22.10.2026:** Formulate goals for you project.

*Which goals are you aiming for? Define 2 to 4 goals. Goals should follow the [SMART](https://www.atlassian.com/blog/productivity/how-to-write-smart-goals) definition, with a focus on measurability.*

| # | Goal | Measured by | Due |
|---|---|---|---|
| G1 | Build one cleaned, documented hourly dataset for 2019–2025 that combines Swiss solar generation (Energy-Charts), installed PV capacity for Switzerland and Canton Lucerne (SFOE plant register), global radiation from four MeteoSwiss stations in Canton Lucerne plus Pilatus, and archived day-ahead weather forecasts for Lucerne (Open-Meteo Previous Runs API, test year 2025). | Coverage ≥ 99 % of hours after cleaning; every cleaning step (time-stamp alignment, removal of erroneous days and values) documented in the notebook | 12.11.2026 |
| G2 | Quantify how strongly solar generation follows the weather. | Pearson correlation between hourly capacity factor and irradiation, reported per season; effect of fog and snow quantified; daily and seasonal profiles shown | 12.11.2026 |
| G3 | Build a day-ahead SARIMAX forecast of the hourly capacity factor that only uses information available the day before (archived weather forecasts), and translate it to Lucerne via its installed capacity. | Forecast skill in the test year 2025, skill = 1 − MAE(model) / MAE(reference), against (a) the same hour of the previous day (MAE 27.6 %) and (b) the radiation forecast × one factor per month (MAE 16.3 %). Target: skill ≥ 10 % against (b), i.e. MAE ≤ 14.7 %. RMSE and R² are reported as well; R² alone is not used, because the position of the sun already explains 85 % of the variance. The Lucerne estimate is validated against measured cantonal feed-in (Pearson r ≥ 0.95). | 03.12.2026 |

*The dashboard (final product) presents the results of G2 and G3.*

---

# 2. Data Understanding

## Data Sources

> ⚠️ **Deliverable - 12.11.2026:** Define data sources.

*You are free to choose any data source. As a starting point you might consider [Kaggle](https://www.kaggle.com/datasets) or Swiss open data platforms (e.g. Open Government Data [Zurich](https://www.stadt-zuerich.ch/de/politik-und-verwaltung/statistik-und-daten/open-government-data.html), [Luzern](https://www.stadtluzern.ch/opengovernmentdata), or [Switzerland](https://opendata.swiss/de)) as potential data sources.*

| Data source | Description |
|-------------|-------------|
| [Energy-Charts](https://api.energy-charts.info) (Fraunhofer ISE), public net generation of Switzerland | **Target.** Hourly Swiss solar generation in MW since 2015. National, extrapolated from reference plants and scaled to the official SFOE totals. CC BY 4.0, "energy-charts.info". EDA: [energy_charts_eda.ipynb](notebooks/energy_charts/energy_charts_eda.ipynb) |
| [MeteoSwiss SwissMetNet](https://opendatadocs.meteoswiss.ch/a-data-groundbased/a1-automatic-weather-stations) | **Measured weather.** Hourly global radiation, sunshine, temperature and snow depth at Luzern, Mosen, Schüpfheim and Egolzwil in Canton Lucerne, plus Pilatus (2,105 m, usually above the fog). CC BY 4.0, "Source: MeteoSwiss". EDA: [meteoswiss_eda.ipynb](notebooks/meteoswiss/meteoswiss_eda.ipynb) |
| [SFOE plant register](https://opendata.swiss/de/dataset/elektrizitatsproduktionsanlagen), with the official capacity from Energy-Charts | **Installed capacity.** Every PV plant in operation with power, start date and canton. Gives the daily capacity of Switzerland and Lucerne, scaled to the official capacity per year. Source: SFOE, opendata.swiss. EDA: [bfe_register_eda.ipynb](notebooks/bfe_register/bfe_register_eda.ipynb) |
| [Open-Meteo Previous Runs API](https://open-meteo.com/en/docs/previous-runs-api) | **Day-ahead forecast.** Archived ICON-D2 forecasts of radiation, temperature and cloud cover, made one day before, at the four Lucerne stations, 2024–2025. CC BY 4.0, "Open-Meteo.com", free for non-commercial use. EDA: [open_meteo_eda.ipynb](notebooks/open_meteo/open_meteo_eda.ipynb) |

These four sources are open data and are all the model uses. The raw files are not in the repository: every notebook folder has a `download_data.py` that fetches them.

For the check of the Lucerne estimate in section 5 we additionally use the **measured PV feed-in of Canton Lucerne** (load profiles per canton, 15-minute values) of [Pronovo AG](https://pronovo.ch). These files may not be redistributed. We publish results of the comparison with the written consent of Pronovo AG; the files are not in the repository.

## Exploratory Data Analysis

> ⚠️ **Deliverable - 12.11.2026:** Conduct an exploratory data analysis.

*A hands-on definition of EDA can be found [here](https://www.geeksforgeeks.org/data-analysis/what-is-exploratory-data-analysis/). The implementation of the EDA should be contained in a dedicated notebook.*

- Notebook to run the EDA: [combined_eda.ipynb](notebooks/combined/combined_eda.ipynb). It holds the whole EDA in one place: (A) the four sources loaded into one hourly table for 2019–2025 (`data/processed/hourly_dataset.csv`, 61,368 hours × 24 columns) with a data dictionary of every column, (B) data quality and **one decision log for all sources**, (C) distribution, spread and daily profiles, (D) the relationship with the weather (G2), (E) leakage check and baseline. The four source notebooks (table above) contain the detailed checks of each source.
- To reproduce: `pip install -r requirements.txt`, run `python download_data.py` in the four folders `notebooks/energy_charts`, `meteoswiss`, `bfe_register` and `open_meteo`, then the notebooks.
- Every question in the notebooks ends with *Finding → Consequence*. Every decision states whether the issue is an error or a characteristic of the data.
- All time stamps are converted to fixed CET (UTC+1, no clock changes); each stamp marks the start of the hour.

### Data Quality

*Short description of the results from the EDA with respect to data quality issues, such as coverage, data types, missing values, etc.*

- **Coverage:** after cleaning, 99.57 % of the 61,368 hours of 2019–2025 are complete (G1: at least 99 %). The 266 missing hours are 11 error days in 2019 and two impossible night values (415 MW at midnight in September 2022). Nothing is filled.
- **Gaps with a cause:** three outages at Mosen (167 hours; the station mean uses the other three), snow depth only measured since November 2023, ICON-D2 forecasts only since 19 January 2024.
- **Disguised missing values:** zeros in the solar series on sunny days. 2018 fits the weather far worse than every other year, so we leave it out instead of rebuilding it from radiation; 2015 contains only 19 % of the official total. Real zeros also exist: on 25 winter days snow covered the panels, these days are kept and flagged (`is_snow_cover_day`).
- **Consistency checks:** the annual solar sums match the official SFOE statistics. The register matches the official capacity until 2020 but covers only about 91 % from 2022 on, so we scale it to the official capacity per year.
- **Time stamps:** the sources come in UTC with different conventions (start or end of the hour, mean of the preceding hour). After the conversion, solar and radiation correlate best at zero shift.
- **Sensor errors:** a night offset at Egolzwil (night hours set to 0), "snow" in summer at Schüpfheim (set to missing from May to September), plant parts with 1,000 times too much power in `PlantDetail` (not used).
- **Decision log:** all decisions of all sources are in one table in `combined_eda.ipynb`, end of Part B.

### Insights

*List insights from the EDA with respect to the problem statement. Is the data suitable for reaching your goals?*

- **Solar follows the weather (G2 reached):** the hourly capacity factor correlates with the Lucerne radiation at r = 0.98. In daylight only, r is 0.91 in winter and 0.96 in summer. Weighting the stations by installed capacity does not beat the simple mean.
- **Profiles and spread:** the capacity factor peaks at 12:00 CET in every season (median 0.14 in winter, 0.54 in summer); in daylight its median ranges from 0.08 in winter to 0.27 in summer. The distribution is skewed and its spread depends on the season, so we report medians and errors per season. The series repeats every 24 hours (autocorrelation 0.91), while the weather itself lasts only about one day.
- **Winter is the weak spot:** on fog days (Pilatus far brighter than Lucerne, 15 % of the winter days) Swiss solar is about 27 % higher than the Lucerne radiation explains. Fog comes in periods: after a fog day the next day is foggy in 53 % of the cases, otherwise in 9 %. Snow on the panels pushes 25 winter days below 35 % of the expected output (1.7 % of the energy from November to February).
- **The day-ahead weather forecast is a good input, except in fog:** the ICON-D2 radiation correlates with the measurement at r = 0.97 per hour (0.94 in daylight only; r shows whether the curves move together, not whether the level is right). Over the year it is unbiased, but on 42 fog days it forecasts 86 % too much. The daily error is 8–9 % from April to August, 36 % in October and 47 % in December.
- **Baselines for G3** (test year 2025, MAE in % of the mean): a constant is off by 124 %, the position of the sun alone (mean of the same month and hour) by 30.8 %, the same hour of the previous day by 27.6 %, the weather forecast × monthly factor by 16.3 %. The G3 target is therefore an MAE of at most 14.7 %. We judge forecasts by their error against such a reference rather than by R², because the position of the sun alone already explains 85 % of the variance. Even the measured radiation reaches only 16.0 % with the simple factor, and the error of the day before hardly helps (r = 0.16), so the model has to convert radiation better (hour of the day, season) and use signals known the day before, such as yesterday's fog.
- **Leakage:** only the `forecast_*` columns, past values, calendar features and the capacity of the previous day may be model inputs. Measured weather is known only afterwards.
- **Is the data suitable?** Yes for G1 and G2, partly for G3: the forecasts cover the test year, but only one earlier year (2024) is available for training. The target is national while the weather comes from Canton Lucerne.

### Visualizations

The entire set of visualizations can be found in `figures/eda` (combined notebook) and `figures/eda/sources` (detail figures of the source notebooks). All figures use one style, defined in `src/plot_style.py`.

![Daily Swiss solar generation on the same dates in 2018 and 2019](figures/eda/combined_suspicious_days_2018_vs_2019.png)
*Data quality: on the same dates, 2018 shows days with almost no solar although the sun was shining (shaded). We leave 2018 out.*

![Swiss solar generation and Lucerne radiation in one week of June and December](figures/eda/combined_overlay_weeks.png)
*G2: Swiss solar (blue) and the mean radiation of the four Lucerne stations (orange), each as share of the week's maximum, almost overlap in summer and in winter.*

![Capacity factor per hour of the day, per season](figures/eda/combined_daily_profile_per_season.png)
*G2, daily and seasonal profiles: median capacity factor per hour (line) and the band of 80 % of the hours. The peak is always at 12:00 CET; the weather decides its height.*

---

# 3. Data Preparation
*Data preparation (also known as feature engineering) consists of steps such as cleaning, filtering, joining, [aggregating](https://www.geeksforgeeks.org/python/grouping-and-aggregating-with-pandas/), [normalizing](https://www.geeksforgeeks.org/python/data-normalization-with-pandas/), and transforming the data. The goal is to have one dataset that contains all features and is ready to be used in the follow-up data modeling. All data preparation is contained in one notebook that may use modular code. Data preparation is not a deliverable but goes hand in hand with the follow-up step of data modeling.*

- Notebook to run the data preparation: [02_data_preparation.ipynb](notebooks/02_data_preparation.ipynb). Input: the cleaned hourly table of the EDA (`data/processed/hourly_dataset.csv`, section 2). Output: `data/processed/modeling_dataset.csv`, 61,368 hours × 45 columns with the features, the model inputs and the period of every hour.
- Reusable, modular code is outsourced to separate `.py` files: [src/data_preparation.py](src/data_preparation.py)
- **Rule for every input:** a value for an hour of day D only uses what is known at the end of day D-1 (forecasts made the day before, the calendar and the position of the sun, values measured on D-1 or earlier). A leakage test checks this on every run: all measured values of one day are overwritten with random numbers, and the inputs of that day must stay the same.
- **Radiation input:** archived day-ahead forecasts only exist from 20.1.2024. For training, the measured radiation of 2019–2023 stands in for the forecast; validation and test only use real forecasts.
- **Split by time, not at random:** training 2019–2023, validation 20.1.–31.12.2024 (to choose the model), test 2025 (only scored, never used to fit or choose a model). The final model is trained on 2019–2024.
- Nothing is filled in: hours with a missing input (120 daylight hours) are left out of the fit.

## Features

*List and describe each feature.*

| Feature | Description |
|---------|-------------|
| `target` | Capacity factor = Swiss solar generation ÷ installed capacity (0–1), only while the sun is up. Night hours are not modelled; the forecast is 0 there. |
| `radiation_input` | Global radiation in W/m² for Canton Lucerne, the four stations weighted by the PV capacity closest to them: ICON-D2 forecast made the day before from 20.1.2024, measured radiation before (stand-in for training). |
| `sin_elevation` | Sine of the sun's elevation in the middle of the hour (astronomy). Per kW/m² of radiation, a low sun gives far less output (0.46) than a high sun (0.78). |
| `clear_sky` | Radiation of a cloudless sky in W/m² (Haurwitz model); output that does not scale with the forecast, such as diffuse light. |
| `season_cos`, `season_sin` | Day of the year on a circle: cos and sin of 2π · day / 365.25. The conversion of radiation changes with the season (temperature, snow, low sun). |
| `yday_production_index` | Yesterday's mean capacity factor ÷ yesterday's mean clear-sky radiation: how well sunlight was converted yesterday (snow on the panels, haze). |
| `yday_fog` | 1 if yesterday was a fog day (Pilatus more than twice as bright as Lucerne). Fog comes in periods, and the weather forecast misses it (section 2, Insights). |
| `yday_cold` | 1 if yesterday's mean temperature in Lucerne was below 1 °C (November–March): snow on the panels lasts several days. |
| `period` | Training, warm-up (1.–19.1.2024, no forecast yet), validation or test. |

**Model inputs.** SARIMAX is linear, so the features enter multiplied with the radiation input r (in kW/m²). This lets the conversion of radiation into power follow the sun, the season and yesterday's signals. All eleven are known the day before.

| Input | Formula | Why |
|-------|---------|-----|
| `rad` | r | main driver |
| `rad_elev` | r × `sin_elevation` | more output per radiation when the sun is high |
| `rad_season_cos`, `rad_season_sin` | r × `season_cos`, r × `season_sin` | conversion changes with the season |
| `rad_squared` | r² | saturation at high radiation (heat, inverter limits) |
| `clear`, `clear_season_cos` | `clear_sky` in kW/m², also × `season_cos` | output that does not scale with r |
| `rad_yday_index` | r × `yday_production_index` | yesterday's conversion (snow, haze) |
| `rad_yday_fog`, `clear_yday_fog` | r × `yday_fog`, `clear_sky` × `yday_fog` | after a fog day the forecast radiation is less reliable |
| `rad_yday_cold` | r × `yday_cold` | snow on the panels lasts |

---

# 4. Data Modeling

> ⚠️ **Deliverable - 03.12.2026:** Summarize the data modeling approach.

## Concept
*Describe the data modeling approach in a few sentences. Which major tasks have to be performed? Which types of models are used (why)? What are the results? The goal of DSPRO1 is not to implement complex ML algorithms but to tell a coherent data story. A dashboard visualisation or a classical statistical analysis cab be sufficient in terms of data modeling.*

We forecast the hourly capacity factor of Swiss solar power one day ahead with **SARIMAX**, a classical statistical model: a linear regression on the eleven inputs of section 3 whose errors follow a seasonal ARIMA process with a period of 24 hours. We chose it because it is interpretable and fits the structure of the data. The daily and seasonal cycle are fixed by the position of the sun and enter through the inputs. The persistence of the weather from one day to the next enters through the error model. Every coefficient can be checked for physical sense.

The major tasks are shown in the diagram below. First, we build inputs that are known the day before and test them for leakage. Then we identify the error structure with stationarity tests (ADF, KPSS) and the autocorrelation (ACF, PACF) of the regression residual. Next, we choose the inputs and the error model by their **day-ahead** error on the validation year 2024: every day is forecast at midnight with the archived weather forecast. Finally, we fit the model on 2019–2024 and check its coefficients and residuals.

**Results:** the chosen model is **SARIMAX(0,0,0)(1,0,0)₂₄**: no differencing, one seasonal AR term, Φ₁ = 0.27. About a quarter of yesterday's error at the same hour carries over to today. On the validation year 2024, its hourly MAE is 16.6 % against 20.8 % for reference (b), a skill of 20 % (error models fitted on 2022–2023). The AIC preferred an extra AR term for the hour before, but that model had the worst day-ahead error (21.9 %), because the AIC rewards forecasts one hour ahead. We therefore select by the error of the real task. The coefficients are physically plausible: more output per radiation when the sun is high, less after a cold winter day. In December, however, the model assumes too high a conversion (0.75 instead of 0.58). We checked this drop: it appears in every year, it is neither a cut-off of our computation nor a step in the source at the turn of the month, and it follows cold periods (snow and frost on the panels: conversion 0.30 after five days at or below 0 °C, 0.65–0.69 above 2 °C). December carries 1.7 % of the yearly energy, and the drop is real behaviour, so we keep these hours. To reduce the bias, the final model gives the fourth quarter its own coefficients: one set for January–September and one for October–December, with Φ₁ shared. On 2024 this lowers the December MAE from 40.8 % to 27.1 % of the month's mean (bias from +30 % to +7 %) and the yearly MAE from 16.6 % to 16.1 %, a skill of 22 % against reference (b). Splitting the other quarters gains nothing. This variant was chosen on 2024, so its 16.1 % is slightly optimistic; the test on 2025 in section 5 reports both versions. The model's own prediction intervals are not reliable, because the spread of the errors changes with the season.

## Implementation
*Make a reference to the notebook and scripts used for performing the data modeling. Sketch a diagram that contains all major tasks and notes for the corresponding implementation.*

- Notebook to run the data modeling: [03_modeling.ipynb](notebooks/03_modeling.ipynb). The first run takes about 10 minutes; the fitted parameters are then cached in `data/processed/models/`.
- Reusable, modular code is outsourced to separate `.py` files: [src/data_modeling.py](src/data_modeling.py)

```mermaid
flowchart TD
    A["<b>Cleaned hourly table</b>, 2019–2025<br/>combined_eda.ipynb → hourly_dataset.csv"]
    B["<b>Features known the day before</b><br/>sun position, clear sky, season, yesterday's fog, cold and yield<br/>02_data_preparation.ipynb · add_features()"]
    C["<b>Model inputs and leakage test</b><br/>11 inputs = radiation × feature, split by time<br/>build_modeling_dataset() → modeling_dataset.csv"]
    D["<b>Identification</b> on 2019–2023<br/>ADF / KPSS → no differencing · ACF / PACF → AR at lag 24<br/>03_modeling.ipynb, Part A"]
    E["<b>Selection on the validation year 2024</b><br/>inputs and error model by the day-ahead MAE, not by AIC<br/>fit_or_load() · day_ahead_forecast() · 03_modeling.ipynb, Part B"]
    F["<b>Final model</b>, fitted on 2019–2024<br/>SARIMAX(0,0,0)(1,0,0)24 · coefficients · check of the December drop · residual diagnostics · own coefficients for October–December<br/>03_modeling.ipynb, Part C"]
    G["<b>Test year 2025</b>, parameters fixed · skill, error per month, fog days · translation to Lucerne<br/>04_evaluation.ipynb, section 5"]
    A --> B --> C --> D --> E --> F --> G
```


# 5. Evaluation

> ⚠️ **Deliverable - 10.12.2026:** Discuss your results in the light of the project goals.

- Notebook to run the evaluation: [04_evaluation.ipynb](notebooks/04_evaluation.ipynb) (about two minutes, six the first time; run `03_modeling.ipynb` first). Reusable code: [src/evaluation.py](src/evaluation.py)

- All visualizations can be found in `figures/eval`.


## Results
*List major results. Results often come in the form of evaluation metrics.  A short introduction can be found [here](https://www.ibm.com/think/topics/model-evaluation).*

**Protocol.** The model of section 4 was applied to the test year 2025. No model was fitted or chosen on this year. Every day is forecast once at midnight, from the observations up to the end of the day before and the weather forecast made the day before. The parameters stay as fitted on 2019–2024. The split of the coefficients for the fourth quarter was chosen on the validation year 2024, so the model with one set of coefficients is reported next to the final one and nothing is chosen again.

| Forecast, test year 2025 | MAE hourly | MAE daily | RMSE hourly | R² | Skill against (b) |
|---|---|---|---|---|---|
| Position of the sun only (mean of the month and hour) | 30.8 % | 28.5 % | 60.6 % | 0.85 | |
| Reference (a): same hour of the previous day | 27.6 % | 25.1 % | 61.3 % | 0.85 | |
| Reference (b): radiation forecast × monthly factor | 16.3 % | 11.9 % | 33.6 % | 0.95 | 0 % |
| SARIMAX, one set of coefficients | 14.0 % | 10.7 % | 29.1 % | 0.97 | 14.1 % |
| **SARIMAX, own coefficients for October–December (final)** | **13.9 %** | **10.7 %** | **29.1 %** | **0.97** | **14.5 %** |

*MAE and RMSE in % of the mean capacity factor. Skill = 1 − MAE(model) / MAE(reference). Target of G3: skill ≥ 10 % against (b).*

- **The forecast target is reached.** The hourly MAE is 13.93 % against 16.29 % for reference (b), a skill of 14.5 %. A block bootstrap over the days of 2025 puts the skill between 10.8 % and 19.1 % (95 % interval), and 99 % of the draws reach the target of 10 %. Against the previous day (a), the error is halved.
- **Both models reach it.** With one set of coefficients the skill is 14.1 %. Over the whole year the two cannot be told apart (difference 0.4 %, interval −0.3 % to 2.3 %).
- **The December bias is also gone in the test year.** With one set of coefficients the forecast is 20 % too high in December 2025; with own coefficients for the fourth quarter the bias is +0.5 % (November: +11 % to +4.5 %). January and February get slightly worse in return.
- **Better in 10 of 12 months.** The model beats reference (b) most clearly from June to September and in November (skill 17–29 %). It is worse in December and January, which hold 4.6 % of the year's energy.
- **Winter is the weak spot, and fog is part of it.** From November to February the MAE is 25.6 %, from May to August 11.8 %. On the 40 fog days between October and February it is 32.8 % and the forecast is 23 % too high, because the weather forecast does not see the fog. Without the fog days the winter error is still 23.0 %. On the 32 days with snow on the ground at Luzern or Schüpfheim the forecast is 9 % too high.
- **What the 10 % target means.** The target was set with the goals, against a reference that already uses the same weather forecast. Over the bootstrap draws the skill varies by 2.1 percentage points (standard deviation), so a model without skill would not reach 10 % through the choice of days. Between years the skill moves more: 21 % in the validation year 2024, 14.5 % in 2025. With a perfect radiation forecast (tomorrow's measured radiation at the Lucerne stations) the same model would reach a skill of 35 %: the target asks for a bit less than a third of this upper bound, and the model reaches 41 % of it. Scaled to Lucerne's installed capacity, the mean hourly error corresponds to 9.4 MW instead of 11.0 MW, at an estimated mean output of 67 MW.
- **Training window.** Trained on the last 2, 2.5, 3, 4, 5 or 6 years, the model has an MAE of 13.9–14.1 % in the test year and reaches the target every time. With one year the result depends on the year: trained on 2021, 2022 or 2023 alone the model reaches the target, on 2019, 2020 or 2024 alone it does not. The final model keeps all six years, and nothing was chosen on the test year.
- **Other design choices.** Without the day-before inputs the MAE is 14.00 %, and with observations only until 12:00 of the day before 13.96 %.
- **Lucerne.** National forecast × Lucerne's installed capacity (plant register scaled to the official capacity: 609 MW to 697 MW during 2025) gives 606 GWh for 2025. Our Lucerne estimate follows the measured PV feed-in of the canton at **r = 0.985** per hour (target of G3: r ≥ 0.95). The day-ahead forecast follows it at r = 0.966 (0.945 in daylight hours only).

![MAE and bias per month in the test year 2025 for reference (b), the one-set model and the final model](figures/eval/error_per_month.png)
*Left: error per month. Right: with one set of coefficients the forecast is too high in November and December; own coefficients for the fourth quarter (shaded) remove this bias.*

![Hourly MAE against the length of the training window, for the validation year 2024 and the test year 2025](figures/eval/training_window.png)
*Error against the length of the training window, which always ends right before the scored year. Only the validation year could be used to choose a window; the test year is shown for every window and nothing is chosen on it. Note the different scales of the two panels.*

![Canton Lucerne in 2025: our estimate, the day-ahead forecast and the measured feed-in per month, and the daily sums of forecast and feed-in](figures/eval/lucerne_validation.png)
*Canton Lucerne. The measured feed-in is lower by definition (it excludes the electricity used in the building), but it moves with our forecast day by day. In September the source covers only 768 of about 11,100 plants, so this month is excluded. Measured feed-in: Pronovo AG, pronovo.ch.*

**The goals of section 1:**

| Goal | Target | Result | Status |
|---|---|---|---|
| G1 | coverage ≥ 99 % of the hours, cleaning documented | 99.57 % | reached |
| G2 | correlation per season, effect of fog and snow, profiles | r = 0.98 per hour; in daylight 0.91 in winter, 0.96 in summer | reached |
| G3, forecast | skill ≥ 10 % against reference (b) in 2025 | 14.5 % (95 % interval 10.8–19.1 %) | reached |
| G3, Lucerne | r ≥ 0.95 against the measured feed-in of the canton | 0.985 | reached for the shape, not for the level |

## Interpretation
*Interpret results in the light of the problem statement. Could you solve the problem? An important issue in the interpretation is practical applicability. Is your solution generalizable?*

**Could we solve the problem?** Yes, for the question we asked: hourly solar generation can be forecast one day ahead from open data with a classical SARIMAX model. In 2025 the error is 14.5 % smaller than with the weather forecast × a monthly factor, and half the error of "tomorrow is like today". From May to August the hourly error is 12 % of the mean output, from November to February 26 %.

**Where does the skill come from?** Mostly from the weather forecast combined with the position of the sun: the regression on the inputs alone reaches a skill of 12.7 %. Yesterday's error at the same hour (Φ₁) adds 1.8 points and raises the share of bootstrap draws that reach the target from 94 % to 99 %. The length of the training period matters little: every window of two or more years reaches the target. A single training year reaches it for 2021, 2022 and 2023, but not for 2019, 2020 and 2024.

**Is it useful in practice?** For shifting flexible loads (heat pumps, EV charging, batteries) to the sunny hours of tomorrow, the forecast is good enough from March to October, when almost 90 % of the yearly energy is produced. In winter, and above all on fog days, a user should expect the forecast to be too high and plan with a margin. We tested a forecast made at midnight; a forecast for the electricity market would have to be made by noon of the day before, with an older weather forecast, and we did not test that.

**Is it generalizable?** The method uses only open data that exist for all of Switzerland: national generation, the plant register, MeteoSwiss stations and archived weather forecasts. The translation to a canton is a multiplication with its installed capacity, so the same pipeline can be run for another canton with its own stations. The coefficients and the fog rule (Pilatus against Lucerne) must be checked again for another canton. The result rests on one test year: 2024 was harder for every model (16.1 % against 20.8 % for reference (b)).

## Limitations
*Describe weaknesses of your approach or the underlying data.*

- **One test year, without a heavy snow event.** In 2025 there was snow on the ground on 32 days at Luzern or Schüpfheim, and with at least 5 cm of snow the forecast is 28 % too high. But there was no day on which the national output collapsed under snow, as on 25 days in 2019–2024 (section 4), so this case was not tested.
- **Winter and fog.** From November to February the error is about twice the summer error. The model cannot know at midnight whether tomorrow's fog will lift, and fog explains only part of the winter error.
- **The target is national, the weather comes from Canton Lucerne.** No hourly production is measured for the canton, so a model for Lucerne alone cannot be trained.
- **Lucerne is validated in shape, not in level.** The measured feed-in excludes the electricity used in the buildings and the plants not registered with Pronovo (it is 65 % of our estimate), and in September it covers only a fraction of the plants. The 606 GWh remain an estimate. A correlation of 0.95 is also not a hard test: reference (b) × capacity reaches 0.964.
- **The target itself is an estimate.** Energy-Charts extrapolates the national generation from reference plants and scales it to the official totals.
- **Training on measured radiation.** Archived forecasts only exist from 2024, so the measured radiation of 2019–2023 stands in for the forecast in training. Trained on 2024 alone the model misses the target, with the forecast or with measured radiation as the input.
- **The training window was studied after the test year had been scored.** The final model was not changed by it. For the final model the validation year has its lowest error with the last two years instead of all (the model was also selected with fits on these two years); in the test year this window would give 14.07 % instead of 13.93 %, and the target is reached either way.
- **The split for the fourth quarter was chosen on one year.** It removes the December bias in the test year, but its gain over the whole year cannot be told from zero.
- **The test year was looked at more than once.** No model was ever fitted on 2025. But the model with one set of coefficients was scored on 2025 once in November, before the split for the fourth quarter was added. The split was chosen with 2019–2024 only, and both models reach the target, so the result does not depend on this. The checks on design choices and training windows score further variants on 2025, without changing the final model.
- **Point forecasts only.** The spread of the errors changes with the season, so the model's own prediction intervals are not reliable.

---

# 6. Sustainable Development Goals

> ⚠️ **Deliverable - 17.12.2026:** Describe your results in the light of sustainability.

*The United Nations distinguishes 17 Sustainable Development Goals ([link](https://sdgs.un.org/goals)). Put the results of your project in relation to at least one of these goals. A four-sentence description is sufficient.*

Our project contributes to **SDG 7 (Affordable and clean energy), target 7.2**, a substantially larger share of renewable energy: in Canton Lucerne the installed solar capacity grew from 609 MW to 697 MW during 2025 alone, yet its hourly production is not measured. From open data only, we estimate this production hour by hour as the national solar curve times Lucerne's capacity and forecast it one day ahead: the estimate follows the measured feed-in of the canton in its course (r = 0.985), though not in its level, and the forecast has a 14.5 % smaller error than the weather forecast converted with one factor per month, about 14 GWh less over 2025 when scaled to Lucerne's capacity (82 instead of 96 GWh). We did not compare it with commercial forecasts, so this shows what open data can achieve rather than a replacement for them; because the pipeline relies only on data that exist for all of Switzerland, another canton can repeat it with its own weather stations. Its benefit is limited by the weak point of our model: from November to February the hourly error is about twice the summer error (25.6 % against 11.8 % of the mean output from May to August), and on fog days the forecast is 23 % too high, so a planner relying on it in winter would count on more solar power than arrives.

The project also touches **SDG 11 (Sustainable cities and communities)**, because cantons and municipalities can use the same open method to plan with their local solar power, and **SDG 13 (Climate action)**, as a small part of the shift from fossil to renewable electricity; both links are indirect.

*Numbers: [04_evaluation.ipynb](notebooks/04_evaluation.ipynb), E1 (winter and summer error), E2b (error in GWh), E4 (fog days), E6 and E7 (Lucerne).*
