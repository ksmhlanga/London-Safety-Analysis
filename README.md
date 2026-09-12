# London Safety Analysis

![London](assets/london-banner.jpg)

### Data-driven borough safety analysis for family relocation decisions

![Status](https://img.shields.io/badge/Status-Complete-brightgreen)
![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Records](https://img.shields.io/badge/Records-753%2C904-orange)
![Boroughs](https://img.shields.io/badge/Boroughs-33-blueviolet)
![License](https://img.shields.io/badge/License-MIT-green)
[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://london-safety-analysis.streamlit.app)


> ## Methodology note — rebuilt on MPS borough data, September 2026
>
> An earlier version of this project scored boroughs using the data.police.uk
> `crimes-street/all-crime` endpoint with one lat/lng per borough. That endpoint returns
> crimes within a **one-mile radius of a point**, not within borough boundaries, so each
> borough was sampled at roughly 5–100% of its area while its counts were divided by its
> *full* resident population. Those rankings were not valid and have been withdrawn.
>
> The borough analysis is now built on the
> [MPS Recorded Crime: Geographic Breakdown](https://data.london.gov.uk/dataset/mps-recorded-crime-geographic-breakdown-exy3m)
> — complete monthly counts per borough per crime type, on real boundaries, no sampling.
> The change moves Richmond upon Thames from 11th to 1st and Hillingdon from 7th to 15th,
> which is the scale of error the old sampling introduced.
>
> The street-level police.uk work is kept for what that endpoint is designed for: the
> Folium point map. It is no longer the basis of any borough score.
>
> Full detail: [docs/METHODOLOGY_AUDIT.md](docs/METHODOLOGY_AUDIT.md).

---

## 🌐 Live App

**[👉 Open the Interactive Dashboard](https://london-safety-analysis.streamlit.app)**

Explore borough safety rankings, crime trends, the family finder tool, and the embedded Power BI dashboard — all live online.

---

## Personal Story

In 2025, I faced a real decision: relocating my family from Northern Ireland to London for better career opportunities. As a father, safety and school quality mattered most. As a Senior Vehicle Engineer who is a Data Science enthusiast, I chose to treat it as a data project rather than rely on guesswork or estate agent recommendations.

London has 33 boroughs. Each varies widely in crime levels, school quality, housing cost, and liveability. This project documents how I used publicly available data to identify the safest, most family-friendly boroughs — and built a complete end-to-end analytics pipeline along the way.

---

## Project Summary

| Metric | Value |
|---|---|
| Weighted offences analysed | 724,081 |
| Boroughs scored | 32 |
| Period | January – December 2025 (complete calendar year) |
| Data source | MPS Recorded Crime: Geographic Breakdown (London Datastore) |
| Safest borough | Richmond upon Thames (92.6 / 100) |
| Best for families | Sutton, Bexley, Harrow, Kingston upon Thames, Havering |
| Highest risk | Westminster, Kensington and Chelsea, Tower Hamlets |

City of London is policed by a separate force, does not appear in MPS data, and is
therefore out of scope rather than scored on partial data.

---

## Key Findings

**Safest boroughs overall**

| Rank | Borough | Safety Score | Tier |
|---|---|---|---|
| 1 | Richmond upon Thames | 92.6 / 100 | Excellent |
| 2 | Kingston upon Thames | 89.7 / 100 | Excellent |
| 3 | Merton | 88.8 / 100 | Excellent |
| 4 | Harrow | 88.1 / 100 | Excellent |
| 5 | Sutton | 87.9 / 100 | Excellent |

**Top 5 boroughs for families** (safety + affordability + outer London location)

| Rank | Borough | Family Score | Avg House Price | Zone |
|---|---|---|---|---|
| 1 | Sutton | 92.8 | £390,000 | Outer |
| 2 | Bexley | 92.2 | £360,000 | Outer |
| 3 | Harrow | 92 | £430,000 | Outer |
| 4 | Kingston upon Thames | 91.2 | £500,000 | Outer |
| 5 | Havering | 89.9 | £355,000 | Outer |

Full ranking for all 32 boroughs: [`data/processed/borough_safety_summary.csv`](data/processed/borough_safety_summary.csv)

**Statistical insights**

- Outer London scores materially safer than inner London on MPS data, and the gap survived
  the change of data source — it was the one headline finding from the original analysis
  that held up.
- Westminster is an outlier on theft from the person: 25,611 offences in 2025 against 1,052
  in Barnet. Retail and nightlife districts concentrate acquisitive crime far beyond what
  resident population predicts.
- Scores span 1.1 to 92.6 and every tier contains boroughs. Under the previous method 32 of
  33 boroughs scored between 93.1 and 100 and all were labelled "Excellent", which made the
  ranking meaningless.

---

## Methodology

### Safety Score (0–100)

Each borough is scored using a weighted composite of crime rates per 10,000 residents. Higher score = safer.

| Crime type | Weight | Rationale |
|---|---|---|
| Violence & sexual offences | 30% → 30.9% | Highest personal threat |
| Robbery | 20% → 20.6% | Direct confrontation |
| Burglary | 15% → 15.5% | Home invasion |
| Criminal damage / arson | 10% → 10.3% | Property and physical risk |
| Drugs | 8% → 8.3% | Environmental safety signal |
| Vehicle crime | 7% → 7.2% | Practical daily impact |
| Theft from person | 5% → 5.2% | Minor personal impact |
| Shoplifting | 2% → 2.1% | Retail/high-street signal |
| ~~Anti-social behaviour~~ | 3% → n/a | Not a notifiable offence; absent from MPS data |

Anti-social behaviour is not recorded in MPS notifiable crime, so its 3% weight is
renormalised across the remaining eight categories (the second column shows the
weights actually applied). Each category is min–max scaled across the 32 boroughs
before weighting, so a borough scores 100 only if it has the lowest rate in every
category and 0 only if it has the highest in every one.

### Family Score (0–100)

A secondary composite score designed specifically for families:
- Safety score — 50%
- Housing affordability — 30%
- Outer London location (ONS Inner/Outer classification) — 20%

### Analysis Pipeline

| Step | Notebook | Description |
|---|---|---|
| 1 | `src/collect_mps_data.py` | Download MPS borough-level recorded crime |
| 2 | `02_data_exploration` | Exploratory data analysis (EDA) |
| 3 | `03_data_cleaning` | Handle missing values, standardise formats |
| 4 | `04_feature_engineering` | Build composite Safety Score |
| 5 | `05_statistical_analysis` | ANOVA, K-means clustering, trend detection |
| 6 | `06_visualisations` | Interactive dashboard, Folium map, recommendations |

---

## Data & Limitations

| Input | Source | Note |
|---|---|---|
| Recorded crime | [MPS Recorded Crime: Geographic Breakdown](https://data.london.gov.uk/dataset/mps-recorded-crime-geographic-breakdown-exy3m), Jan–Dec 2025 | Open Government Licence v2. Complete borough counts, no sampling. |
| Resident population | ONS mid-year estimates, rounded to the nearest thousand | `data/raw/borough_population.csv` |
| Average house prices | **Indicative figures, not a cited dataset** | See caveat below |
| Street-level points | data.police.uk `crimes-street/all-crime` | Used for the Folium map only |

**House prices are the weakest input here.** The figures are round-number approximations of
borough averages used to make the family score illustrative; they are not drawn from a
citable release and are not dated. Since affordability carries 30% of the family score,
that score should be read as indicative rather than authoritative. Replacing it with
[HM Land Registry UK House Price Index](https://www.gov.uk/government/collections/uk-house-price-index-reports)
data is the next improvement. The safety score does not depend on house prices.

**Recorded crime is not the same as crime.** Reporting rates vary between offence types and
between areas, and recorded-crime counts reflect both underlying crime and the propensity
to report it.

**Rates use resident population as the denominator.** Boroughs with large commuter, tourist
or night-time populations — Westminster and Kensington and Chelsea most of all — will look
worse per resident than a resident's day-to-day experience implies. Westminster's 25,611
theft-from-the-person offences in 2025 are overwhelmingly a West End footfall effect. This
is a real limitation of per-resident rates, not a defect in the data.

**Anti-social behaviour is excluded** — it is not a notifiable offence and does not appear
in MPS recorded crime.

---

## 🚀 Streamlit Web App

**Live URL:** [https://london-safety-analysis.streamlit.app](https://london-safety-analysis.streamlit.app)

> Streamlit Community Cloud sleeps apps after a period of inactivity. If you land on a
> "Zzzz — this app has gone to sleep" screen, click **Yes, get this app back up!** and give
> it 30–60 seconds to wake. The static Plotly dashboard in `dashboards/` needs no server.

The project includes a fully interactive web app built with Streamlit, bringing all the analysis to life in a browser without needing to run any code.

### App Pages

| Page | Description |
|---|---|
| 🏠 Overview | KPI cards (total crimes, avg safety score, avg house price, crime rate) + full borough safety rankings bar chart |
| 🗺️ Borough Map | Interactive scatter map of London coloured by safety score, family score, or house price |
| ⚖️ Compare Boroughs | Select up to 3 boroughs and compare side by side — radar chart, crime breakdown, monthly trend |
| 👨‍👩‍👧 Family Finder | Sliders for budget, safety priority and transport preference — returns a ranked list of best boroughs for your family |
| 📊 Power BI Dashboard | Embedded live Power BI report with crime trends, family suitability, and borough breakdowns |

### Running Locally

```bash
pip install streamlit pandas plotly numpy
streamlit run app.py
```

---

## Repository Structure

```
london-safety-analysis/
├── data/
│   ├── raw/                          # Original data from API
│   │   ├── crime_data_raw.csv        # 753,904 crime records
│   │   ├── borough_population.csv    # 2021 census populations
│   │   └── crime_data_summary.csv    # Monthly borough totals
│   ├── processed/
│   │   ├── crime_data_clean.csv      # Cleaned analysis-ready data
│   │   └── borough_safety_summary.csv # Final scores per borough
│   └── external/                     # Reference data (GeoJSON etc.)
├── notebooks/
│   ├── 00_project_overview.ipynb
│   ├── 01_data_collection.ipynb
│   ├── 02_data_exploration.ipynb
│   ├── 03_data_cleaning.ipynb
│   ├── 04_feature_engineering.ipynb
│   ├── 05_statistical_analysis.ipynb
│   └── 06_visualisations.ipynb
├── reports/
│   └── figures/                      # Saved charts (PNG)
├── dashboards/
│   ├── london_safety_dashboard.html  # Interactive Plotly dashboard
│   └── london_safety_map.html        # Interactive Folium map
├── src/
│   ├── config.py                     # Constants, centroids, weights
│   ├── police_api.py                 # API helper functions
│   ├── scoring.py                    # Safety score algorithm
│   └── collect_data.py               # Standalone data collection script
├── requirements.txt
├── LICENSE
└── README.md
```

---

## Technologies Used

| Category | Tools |
|---|---|
| Language | Python 3.8+ |
| Data manipulation | Pandas, NumPy |
| Statistical analysis | SciPy, Statsmodels |
| Machine learning | Scikit-learn (K-Means, PCA, MinMaxScaler) |
| Visualisation | Matplotlib, Seaborn, Plotly, Folium |
| API integration | Requests (data.police.uk) |
| Environment | Jupyter Notebooks |
| Version control | Git, GitHub |

---

## Skills Demonstrated

- End-to-end data analytics pipeline
- Public API integration (data.police.uk)
- Data cleaning and preprocessing at scale (753k records)
- Feature engineering and composite scoring systems
- Statistical hypothesis testing (ANOVA)
- Unsupervised machine learning (K-Means clustering, PCA)
- Interactive data visualisation (Plotly, Folium)
- Reproducible research with Jupyter notebooks
- Git version control and GitHub portfolio management

---

## Project Checklist

- [x] Define research question and project scope
- [x] Set up repository structure
- [x] Collect crime data via data.police.uk API (753,904 records)
- [x] Collect borough population data (ONS 2021 census)
- [x] Exploratory data analysis (EDA)
- [x] Data cleaning and standardisation
- [x] Feature engineering — composite Safety Score (0–100)
- [x] Feature engineering — Family Suitability Score
- [x] Statistical hypothesis testing (one-way ANOVA)
- [x] K-means clustering of boroughs by crime profile
- [x] Time-series trend analysis per borough
- [x] Interactive Plotly dashboard
- [x] Interactive Folium borough safety map
- [x] Borough safety ranking chart (publication quality)
- [x] Final recommendations for families

---

## Getting Started

```bash
# Install Git LFS first — the raw data files are stored via LFS and will
# download as 133-byte pointer stubs without it
git lfs install

# Clone the repository
git clone https://github.com/ksmhlanga/london-safety-analysis.git
cd london-safety-analysis

# Install dependencies
pip install -r requirements.txt

# (Optional) Refresh data from the live API
python src/collect_data.py

# Open the notebooks
jupyter notebook notebooks/
```

Run the notebooks in order from `01` through to `06`. The data files are already included so you can run the analysis immediately without calling the API.

---

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.

---

## Author

**Kudzanayi Shepherd Mhlanga**

Senior Vehicle Engineer based in Sutton, London, England | Data Science enthusiast

- Email: ksmhlanga@gmail.com
- LinkedIn: [linkedin.com/in/ksmhlanga](https://www.linkedin.com/in/ksmhlanga)
- GitHub: [github.com/ksmhlanga](https://github.com/ksmhlanga)
- Portfolio: [datascienceportfol.io/ksmhlanga](https://www.datascienceportfol.io/ksmhlanga)

---

*"Data-driven decisions for life's important moments."*