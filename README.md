# Illinois Hospital Readmissions & Community Health Risk

I studied whether Illinois hospitals in counties with higher community health risk have higher 30-day readmission rates.
**Live dashboard:** https://illinois-hospital-readmissions-m5vfdbgapntcdep5gpmmfh.streamlit.app
## Data sources

- CMS Unplanned Hospital Visits - Hospital: hospital-level 30-day readmission measures
- CMS Hospital General Information: hospital type, ownership, location, and overall rating
- CDC PLACES County Data, 2025 release: county chronic disease, access, and social-risk measures

## What I built

- Python scripts to download, inspect, clean, and join the three datasets
- A joined dataset with 1,239 hospital-condition rows, 177 hospitals, 77 counties, and 785 reported readmission scores
- An exploratory community-risk score from 11 CDC measures, using z-scores averaged with equal weights
- A SQLite database and SQL queries using joins, grouping, a CTE, and RANK()
- Python correlation analysis and charts
- A Streamlit preview dashboard
- A 3-page Power BI dashboard with DAX measures, KPI cards, charts, a hospital explorer table, and slicers

## Key findings

- Heart failure had the highest denominator-weighted readmission rate at 21.42%. Hip/knee replacement was lowest at 5.86%.
- Hospital-wide readmission rates were nearly flat across community-risk quartiles, from 16.27% to 16.64%.
- The hospital-wide correlation between community risk and readmissions was weak (r = 0.068, 170 hospitals).
- Coronary artery bypass graft showed a stronger correlation (r = 0.342), but only 44 hospitals reported it, so I treat that result as exploratory.
- Hospital-wide readmissions fell as CMS overall rating improved, from 17.39% for 1-star hospitals to 15.84% for 5-star hospitals. This is partly expected because readmissions contribute to the CMS rating.

## Limitations

- County health measures describe the hospital's county, not each patient's neighborhood or personal risk.
- County-level associations do not prove causation.
- CDC PLACES values are model-based estimates.
- Some hospitals have missing or suppressed scores, especially for lower-volume procedures.
- The community-risk score is exploratory and uses equal weights. It is not an official CMS or CDC measure.

## Tools

Python, pandas, SQLite, SQL, Streamlit, Power BI, DAX, matplotlib, scipy