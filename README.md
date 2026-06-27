# Tokyo Airbnb Listings Dashboard

This Streamlit dashboard explores Tokyo Airbnb listings using the Inside Airbnb dataset. The goal of this project is to communicate key insights from my previous exploratory data analysis through interactive visualizations.

## Dashboard Overview

The dashboard focuses on three main questions:

1. How does host response time relate to guest communication scores?
2. How do median prices vary by room type and guest capacity?
3. How does availability in the next 90 days differ by room type?

## Features

* Interactive sidebar filters for room type and price range
* Summary metrics for total listings, median price, and median availability
* Altair visualizations embedded in Streamlit
* Linked availability chart where selecting a room type updates the availability histogram
* Dataset preview section inside an expandable panel

## Visualizations

### 1. Host Response Time and Communication Scores

This chart compares average communication scores by host response time and superhost status. It shows whether superhosts tend to receive stronger communication feedback from guests.

### 2. Median Price by Room Type and Guest Capacity

This heatmap shows how median price changes across room type and guest capacity groups. Median price is used instead of average price because Airbnb prices can include extreme outliers.

### 3. Availability in the Next 90 Days by Room Type

This linked view lets users click a room type and see the corresponding distribution of available days in the next 90 days. This helps compare availability patterns across different listing types.

## Data Source

Data comes from the Inside Airbnb dataset. I used the Tokyo `listings.csv.gz` file, which contains detailed listing information including host response time, room type, price, availability, and review scores.

## Files

* `streamlit_app.py`: Main Streamlit dashboard application
* `data/tokyo_airbnb_listings.csv`: Tokyo Airbnb listings dataset
* `requirements.txt`: Python packages needed to run the app

## How to Run Locally

Install the required packages:

```bash
pip install -r requirements.txt
```

Run the Streamlit app:

```bash
streamlit run streamlit_app.py
```
