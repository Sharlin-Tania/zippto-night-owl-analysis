# Zippto Night Owl submission

## Live Dashboard

**Explore the interactive Zippto Night Owl dashboard:**

[Open Live Streamlit Dashboard](https://zippto-night-owl-analysis-wbcchovj5xmhkd9x3a3nkn.streamlit.app/)

The dashboard provides interactive city, time-period, week and experiment filters, business performance metrics, hourly and weekly trends, city-level profitability analysis, and answers to all 12 challenge questions.

## Files
- `report.pdf` — report with 12 answers, cleaning, unit economics, experiment, CFO memo and AI judgment.
- `report.md` — editable report source.
- `answer_table.csv` — all 12 answers and query logic.
- `data_quality_log.csv` — cleaning log.
- `experiment_readout.csv` and `weekly_novelty_check.csv` — experiment outputs.
- `post_launch_orders.csv.gz` — cleaned post-launch order-level data used by the dashboard.
- `app.py` — Streamlit dashboard.
- `requirements.txt` — dashboard dependencies.
- `zippto_final.ipynb` — notebook with a final validated-results cell appended.

## Run dashboard locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy
Push this folder to a new public GitHub repository. On Streamlit Community Cloud, create an app from that repository and set the main file to `app.py`. The dashboard must be tested in an incognito window before submission.

## Important
The dashboard CSV is a processed analysis extract. The report and notebook document the cleaning decisions. Do not upload private credentials or API keys.
