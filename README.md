# StayWise Listing Price Explorer

An exploratory data analysis (EDA) project examining short-term rental asking prices by room type and neighbourhood, complete with a data-quality audit log, confounder check, percentile bootstrap confidence intervals, an interactive Plotly chart, and a verified AI-hypothesis findings log.

## Project Structure

```text
airbnb_pricing_eda/
├── README.md                                  # Project overview, versions, and reproduction steps
├── analysis_plan.md                           # Business problem, metric, questions & exploratory hypotheses
├── EDA_REPORT.md                              # Concise, evidence-based EDA report
├── airbnb_eda.ipynb                           # Fully executed reproducible notebook (SEED = 42)
├── check_submission.py                        # Structural verification script
├── requirements.txt                           # Python package versions (pip freeze)
├── DATA_SOURCE.md                             # Dataset attribution and licence
├── data/
│   └── listings.csv                           # Raw synthetic listings dataset (303 rows, 9 columns)
└── figures/
    ├── price_distribution.png                 # Histogram & boxplot of nightly asking prices
    ├── room_type_counts.png                   # Listing counts by room type
    ├── price_by_room_type.png                 # Box & strip plot of price by room type
    ├── price_by_room_type_exploratory.html    # Interactive Plotly box plot
    ├── median_price_by_neighbourhood.png      # Median price across large neighbourhoods (30+ listings)
    ├── room_type_mix_by_neighbourhood.png     # Row-normalised room-type mix heatmap
    ├── price_vs_reviews.png                   # Linear & log scatter plots of price vs. reviews
    ├── median_price_ci_by_room_type.png       # Median price with 95% bootstrap CIs
    └── findings_log.csv                       # Verified AI-suggested hypotheses log
```

## Environment & Package Versions

Tested with:
- **Python**: `3.14.7`
- **pandas**: `3.1.1`
- **numpy**: `2.5.5`
- **matplotlib**: `3.11.2`
- **seaborn**: `0.13.2`
- **plotly**: `7.2.0`
- **scipy**: `1.18.1`

## How to Reproduce

1. Create and activate a virtual environment, then install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Open `airbnb_eda.ipynb` in JupyterLab or VS Code and run **Restart Kernel and Run All Cells** from top to bottom.
3. Verify all structural and reproducibility checks:
   ```bash
   python check_submission.py
   ```

## Data Source and Licence

File: `listings.csv` (kept in the `data/` folder of the project)

Source: synthetic training data created by AMIT for the guided project StayWise Listing Price Explorer. It imitates the layout of a public Airbnb listings file. It is not real Airbnb data and it does not describe a real city or real prices.

Licence: provided by AMIT for use in AMIT training and in the student's own portfolio copy of this guided project. Do not present the numbers as real market data.
