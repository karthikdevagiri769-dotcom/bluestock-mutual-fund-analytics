# Bluestock Mutual Fund Analytics

Day 1 data ingestion setup for the mutual fund analytics capstone.

## Contents

- `data/raw/`: supplied CSV datasets and raw MFAPI NAV responses
- `data/processed/`: cleaned data outputs
- `data_ingestion.py`: Pandas dataset inspection and data quality report
- `live_nav_fetch.py`: MFAPI NAV fetcher
- `reports/`: generated validation and quality summaries

## Run

```powershell
python -m pip install -r requirements.txt
python data_ingestion.py
python live_nav_fetch.py
```

The supplied investor transaction dataset is synthetic. The NAV API validation report records cases where requested scheme labels differ from MFAPI metadata; check these code/name mappings before interpreting the fetched files.
