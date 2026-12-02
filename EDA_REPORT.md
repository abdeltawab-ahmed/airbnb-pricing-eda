# StayWise Listing Price Explorer: EDA Report

## Summary

Across **293** analysed listings (from 303 raw rows after 10 logged exclusions), asking prices per night are strongly right-skewed (skew = **10.18**), with an overall median of **98** (IQR **105**, from 54 to 159) and a mean of **136.1**. For the two most common room types, **Entire home/apt** asks a median of **155** per night (`n = 153`, 95% bootstrap CI **[142, 167]**) compared with **54** for **Private room** (`n = 121`, 95% bootstrap CI **[52, 57]**). Neighbourhood median prices range from **46.5** in University Quarter (`n = 34`) to **180** in Harbour District (`n = 69`), though room type is a likely confounder because Harbour District has **71%** Entire home/apt listings versus **24%** in University Quarter. All findings below are **EXPLORATORY** and describe asking prices in a single snapshot, not booked revenue.

---

## Business Question

- **Manager's Request:** *"What should we charge for a new listing? Fix our pricing!"*
- **Decision to Support:** Set a starting nightly asking-price guideline for new StayWise listings in each main room type, and identify where group comparisons are reliable based on sample size (`n >= 30`).
- **Metric Definition:** Median of `price` (nightly asking price in the file's currency, per listing), paired with IQR as spread and group count `n`. The median is reported instead of the mean because nightly prices are strongly right-skewed.
- **Analytical Questions:** See [`analysis_plan.md`](analysis_plan.md) for Q1–Q4 and exploratory hypotheses H1–H4.

---

## Data

- **File:** `data/listings.csv` (kept unchanged)
- **Source:** synthetic training data created by AMIT for the guided project StayWise Listing Price Explorer. It imitates the layout of a public Airbnb listings file. It is not real Airbnb data and it does not describe a real city or real prices.
- **Licence:** provided by AMIT for use in AMIT training and in the student's own portfolio copy of this guided project. Do not present the numbers as real market data.
- **Initial Inspection:** **303 rows, 9 columns** (`id`, `neighbourhood`, `room_type`, `price`, `minimum_nights`, `number_of_reviews`, `reviews_per_month`, `availability_365`, `calculated_host_listings_count`). `price` was read as text (`str`), with `3` missing prices, `8` missing `reviews_per_month`, and `3` exact duplicate rows (`id` duplicated `3` times).

### Data-Quality Log

| Check | Rows Affected | Decision | Reason |
| :--- | :---: | :--- | :--- |
| Convert `price` text to numbers | 300 (of 303) | Fix: strip `$` and `,` (`regex=True`), `pd.to_numeric(..., errors='coerce')` | Text prices cannot be summarised or plotted; `0` new NaNs created |
| Price equal to `0` | 4 | Exclude (saved in `excluded_zero_price`) | A price of 0 is not a valid nightly asking price |
| Extreme prices (> 99th pct `867.5`) | 3 | Keep | Plausible luxury Entire home/apt listings; median (`98.0` with vs `98.0` without) resists them |
| Missing `price` | 3 | Exclude (saved in `excluded_missing_price`) | Listings without the metric column cannot enter the median |
| Missing `reviews_per_month` | 1 (after exclusions) | Fix: fill with `0` where `number_of_reviews == 0` | No reviews yet means a monthly review rate of 0 |
| Exact duplicate rows | 3 | Exclude: `drop_duplicates()`, keep first | Identical rows would count the same listing twice |
| **Final Analysed Dataset** | **293** | **303 raw − 10 logged exclusions = 293** | Reconciled with `assert` in notebook |

### Price Profile (`n = 293`)

- **Centre & Spread:** Median = **98.0**, Mean = **136.1**, Std = **258.9**, Q1 = **54.0**, Q3 = **159.0**, IQR = **105.0**, Skew = **10.18** (68% of listings sit below the mean).
- **Outliers (`1.5 × IQR` rule):** Upper fence = **316.5**; **7 of 293** listings sit above the fence (max = `3500.0`). Removing above-fence rows shifts the mean from **136.1** to **107.8**, whereas the median moves only from **98.0** to **95.0** and IQR from **105.0** to **97.5**. All 7 listings were kept and **median + IQR** are reported.

---

## Findings

### F1. Price Distribution (`EXPLORATORY`)
- **Claim:** Nightly asking prices are strongly right-skewed, with most listings clustered below 160 and a long upper tail extending to 3,500.
- **Evidence:** Median = **98.0**, IQR = **105.0** (54.0 to 159.0), Mean = **136.1**, Skew = **10.18**, `7` listings above the upper fence of **316.5** (`n = 293`).
- **Figure & Code:** [`figures/price_distribution.png`](figures/price_distribution.png) (Section 6 & 7 of `airbnb_eda.ipynb`).
- **Caveat:** Asking prices reflect host list prices in one snapshot rather than actual booked transaction prices.

### F2. Room Type Counts & Price Comparison (`EXPLORATORY`)
- **Claim:** Entire home/apt listings are associated with a substantially higher median nightly asking price than Private room listings.
- **Evidence:** **Entire home/apt** median = **155** (`n = 153`, 52.2%), **Private room** median = **54** (`n = 121`, 41.3%), **Shared room** median = **25** (`n = 11`, 3.8%, too small to rank), **Hotel room** median = **131.5** (`n = 8`, 2.7%, too small to rank); total `n = 293`. Difference between top two = **101** per night.
- **Figures & Code:** [`figures/room_type_counts.png`](figures/room_type_counts.png), [`figures/price_by_room_type.png`](figures/price_by_room_type.png), and interactive [`figures/price_by_room_type_exploratory.html`](figures/price_by_room_type_exploratory.html) (Sections 7, 8 & 12 of `airbnb_eda.ipynb`).
- **Caveat:** Shared room (`n = 11`) and Hotel room (`n = 8`) have fewer than 30 listings, so their medians are sensitive to small changes.

### F3. Neighbourhood Price Comparison & Confounder Check (`EXPLORATORY`)
- **Claim:** Median asking prices differ across large neighbourhoods, and room type is a likely confounder of those neighbourhood differences.
- **Evidence:** Among the **5** neighbourhoods with 30+ listings, median price ranges from **46.5** in University Quarter (`n = 34`) and **57.0** in Riverside (`n = 43`) to **67.5** in Green Park (`n = 48`), **122.0** in Old Town (`n = 59`), and **180.0** in Harbour District (`n = 69`). **4** neighbourhoods are flagged too small to compare (`Hillside` `n = 18`, `Marina` `n = 12`, `Industrial Edge` `n = 6`, `Lakeview` `n = 4`). A row-normalised crosstab shows **Entire home/apt** makes up **71%** of Harbour District vs **24%** of University Quarter; comparing like-with-like inside Entire home/apt only (`n >= 30` in Harbour District and Old Town) reduces the median gap from **58** (all types) to **51** (Entire home/apt only).
- **Figures & Code:** [`figures/median_price_by_neighbourhood.png`](figures/median_price_by_neighbourhood.png) and [`figures/room_type_mix_by_neighbourhood.png`](figures/room_type_mix_by_neighbourhood.png) (Sections 9 & 10 of `airbnb_eda.ipynb`).
- **Caveat:** This observational crosstab flags room type as a likely confounder without running a controlled statistical model.

### F4. Relationship Between Price and Number of Reviews (`EXPLORATORY`)
- **Claim:** Listings with more reviews are associated with lower nightly asking prices in this snapshot.
- **Evidence:** Spearman $\rho$ = **-0.60** (Pearson $r$ = **-0.29**, `n = 293`). Within the two main room types, the association remains negative: **Entire home/apt** $\rho$ = **-0.61** (`n = 153`) and **Private room** $\rho$ = **-0.46** (`n = 121`).
- **Figure & Code:** [`figures/price_vs_reviews.png`](figures/price_vs_reviews.png) (Section 11 of `airbnb_eda.ipynb`).
- **Caveat:** An alternative explanation is that lower-priced listings book more frequently and accumulate more reviews, or that room type and listing age differ across price tiers; this association does not show that reviews lower prices.

### F5. Bootstrap Uncertainty for Median Price (`EXPLORATORY`)
- **Claim:** Resampling this snapshot indicates distinct, non-overlapping 95% confidence intervals for the median asking price of Entire home/apt versus Private room.
- **Evidence:** Using 5,000 percentile bootstrap resamples (`SEED = 42`): **Entire home/apt** median = **155.0** with 95% CI **[142.0, 167.0]** (width **25.0**, `n = 153`); **Private room** median = **54.0** with 95% CI **[52.0, 57.0]** (width **5.0**, `n = 121`). Cross-checked with `scipy.stats.bootstrap` (`[142.0, 167.0]`).
- **Figure & Code:** [`figures/median_price_ci_by_room_type.png`](figures/median_price_ci_by_room_type.png) (Section 13 of `airbnb_eda.ipynb`).
- **Caveat:** Bootstrap resampling measures sampling variability within this snapshot and cannot correct for selection bias or differences between asking prices and actual booked prices.

---

### AI-Suggested Hypotheses Findings Log

Four hypotheses suggested by ChatGPT (provided only schema and `describe()` summary, never raw rows) were checked against `df_clean` and saved to [`figures/findings_log.csv`](figures/findings_log.csv):

| ai_claim | evidence | status |
| :--- | :--- | :--- |
| S1: Listings with more bedrooms have a higher price per night | Check 1 failed: `bedrooms` is not one of the 9 columns (`n = 293` listings), so the file cannot test it | **Rejected** |
| S2: Entire homes have a higher median price per night than private rooms | Entire home/apt: median 155 (`n = 153`) \| Private room: median 54 (`n = 121`); one snapshot, no test on new data | **Exploratory** |
| S3: More reviews cause lower prices, because cheaper listings attract more guests | Spearman rho = -0.60 (`n = 293`) in one snapshot; a snapshot shows association at most, never cause; no test on new data | **Exploratory** |
| S4: Listings with longer minimum stays have lower prices per night | Spearman rho = 0.76 (`n = 293`) between `minimum_nights` and `price` in one snapshot; association at most; no test on new data | **Not supported** |

---

## Limitations

1. **Single-Snapshot Asking Prices:** The file records host asking prices at one point in time, not booked prices guests actually paid after discounts or dynamic pricing.
2. **Missing Demand & Revenue Columns:** No occupancy, nights booked, or revenue columns exist, so we cannot tell which prices maximize bookings or earnings.
3. **Small Sample Sizes in Subgroups:** Four of nine neighbourhoods (`n < 30`) and two room types (`Shared room` `n = 11`, `Hotel room` `n = 8`) are too small for reliable comparisons.
4. **Synthetic Single-City Scope:** The dataset is synthetic training data imitating one market snapshot and cannot be generalized to real cities or other seasons.

---

## Next Steps

1. **Verify Booked vs. Asking Prices:** Collect historical booking and occupancy data to verify whether the median asking prices (**155** for Entire home/apt, **54** for Private room) achieve target occupancy.
2. **Verify Confounder Control:** Fit a stratified or regression check controlling for `room_type`, `neighbourhood`, and `minimum_nights` on a larger, multi-month sample before finalizing automated pricing rules.
3. **Verify Small Neighbourhoods:** Gather at least 30 listings per area in Hillside, Marina, Industrial Edge, and Lakeview before setting neighbourhood-specific price adjustments.

---

## How to Reproduce

1. Ensure Python 3.14+ and the packages in `requirements.txt` (`pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`, `scipy`) are installed:
   ```bash
   pip install -r requirements.txt
   ```
2. Open `airbnb_eda.ipynb`, select your Python kernel, and run **Restart Kernel and Run All Cells** (using `SEED = 42`, `N_RESAMPLES = 5000`).
3. Run the structural verification script from the project folder:
   ```bash
   python check_submission.py
   ```
