# Online Retail Sales Dashboard

Interactive BI dashboard built with Streamlit and Plotly for BIDM Assignment 3.

**Live demo:** _paste your Streamlit Cloud link here_

![Dashboard](screenshots/dashboard.png)
![Empty state](screenshots/empty_state.png)

## Dataset
- **Name:** Online Retail
- **Source:** UCI Machine Learning Repository, https://archive.ics.uci.edu/dataset/352/online+retail
- **Citation:** Chen, D. (2015). Online Retail [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33
- **License:** Creative Commons Attribution 4.0 (CC BY 4.0)
- **What it is:** Real transactions of a UK online gift retailer, 1 Dec 2010 to 9 Dec 2011.

**Preparation:** cancelled invoices, zero or negative quantities and prices, and non-product codes (postage, fees) were removed. Rows were grouped per invoice, day, country and product group to keep the file small (about 5 MB, 90,599 rows). The original data has no category column, so `ProductGroup` was derived by keyword matching on the product description (for example "BAG" gives Bags). Customer Type is Registered when a CustomerID exists, otherwise Guest. Revenue is in GBP.

## Features
- 4 sidebar filters: date range, country, product group, customer type (with an empty-state warning when nothing matches)
- 5 KPI cards with change vs the previous period of equal length
- 5 Plotly charts: weekly revenue line, revenue by product group, top 10 countries, orders vs average order value scatter, country and product treemap
- Automatic insight callout
- Download of the filtered data as CSV

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Business recommendations
1. **Prepare for the autumn peak.** Monthly revenue grows from about 0.7M in mid-year to about 1.46M in November 2011. Stock up and plan marketing from September.
2. **Grow outside the UK.** The UK is about 85% of revenue, so one market carries the business. Netherlands, EIRE, Germany and France are the next largest; test targeted offers and shipping deals there.
3. **Push the strongest groups and bundle the weak ones.** Home Decor and Kitchen & Dining make about 38% of revenue, while Christmas, Toys and Mugs are each under 3%. Feature the leaders and bundle small categories with them.

## Data note
Registered customers are about 85% of revenue; about 15% comes from guest orders with no customer ID, so customer counts understate real buyers.
