# Analysis Plan: StayWise Listing Price Explorer

## Business problem

The Head of Pricing at StayWise asked:

> "What should we charge for a new listing? Fix our pricing!"

This request is not yet answerable: it names no decision, no metric and no comparison. This plan turns it into all three.

## Decision to support

Set a starting nightly price for a new StayWise listing for each main room type, and know where comparisons between groups are safe because each group has enough listings.

## Metric

- Column: `price` in the listings file
- Statistic: the median of `price` (the middle value when prices are sorted), not the mean
- Currency: the currency used in the file's `price` column; no conversion
- Unit: per night, for one listing
- Why the median: nightly prices are usually right-skewed, with a few very expensive listings that pull the mean up. The median describes a typical listing and is not moved by a few extreme prices. We check the skew in the univariate EDA.

## Data columns used

Checked with `df.columns.tolist()` on the listings file:

- `room_type`: type of listing, used to group prices
- `neighbourhood`: area of the listing, used to group prices
- `price`: nightly price, the metric column
- `number_of_reviews`: numeric column for the relationship check
- `id`: listing identifier, used to find duplicates

## Analytical questions

**Q1.** What is the median price per night for each `room_type`, and how many listings are in each group?

- Metric: median of `price`, per night, with the listing count n
- Scope: all listings kept after cleaning
- Comparison: across `room_type` values

**Q2.** How does the median price per night differ across neighbourhoods, and how many listings are in each `neighbourhood`?

- Metric: median of `price`, per night, with the listing count n
- Scope: all listings kept after cleaning
- Comparison: across `neighbourhood` values; groups with fewer than 30 listings are flagged, not ranked

**Q3.** How is `price` related to `number_of_reviews`?

- Metric: Spearman correlation between `price` and `number_of_reviews`, with the number of listings n, shown on a scatter plot
- Scope: all listings kept after cleaning with both values present
- Comparison: listings with fewer reviews versus more reviews; the result is exploratory, not a cause

**Q4.** How uncertain is the median price per night for the two most common room types?

- Metric: median of `price`, per night, with a 95% percentile bootstrap confidence interval (fixed random seed)
- Scope: listings of the two `room_type` values with the most listings, kept after cleaning
- Comparison: the two intervals side by side, with the listing count n for each

All counts and medians are computed after the cleaning decisions recorded in the data-quality log.

## Exploratory hypotheses

These are guesses to test in the EDA, not findings. Status of every hypothesis: exploratory, not conclusions. Each one is linked to a numbered question above.

- **H1** (linked to Q1): Entire homes may show a higher median price per night than private rooms (exploratory, not a conclusion).
- **H2** (linked to Q2): Neighbourhoods may differ in median price per night partly through a different mix of room types (exploratory, not a conclusion).
- **H3** (linked to Q3): Listings with more reviews may have a lower price than listings with few reviews (exploratory, not a conclusion).
- **H4** (linked to Q4): The bootstrap interval for the most common room type may be narrower than the interval for the second most common room type (exploratory, not a conclusion).

## Data check

### Available columns

The columns printed by `df.columns.tolist()` that this plan uses, and what each one means:

| Column | Meaning |
|---|---|
| `id` | Unique identifier of one listing; used to find duplicates |
| `room_type` | Type of listing, for example an entire home or a private room |
| `neighbourhood` | Area where the listing is located |
| `price` | Asking price per night set by the host, in the file's currency |
| `number_of_reviews` | Total number of reviews the listing has received so far |

Any other column printed by `df.columns.tolist()` is added to this table with its meaning before the EDA starts.

### Missing columns that matter

These columns are not in the file, so no question in this plan uses them:

| Missing column | Why it matters for pricing |
|---|---|
| Occupancy (nights booked) | Without it we cannot tell whether a price fills the calendar or leaves nights empty |
| Booked price (what guests paid) | Guests may pay less than the listed price after discounts, so the asking price is not revenue |
| Price by date | One price per listing hides seasonal and weekend changes |

Effect on the advice: the report can say what comparable listings ask per night for each room type, not which price earns the most. The pricing advice is a starting range to test, not an optimal price.

### Single-snapshot asking-price limitation

The data shows listed (asking) prices at one point in time, not what guests paid. Prices may change with season, demand and discounts after the snapshot date. Every finding describes asking prices in this snapshot only.
