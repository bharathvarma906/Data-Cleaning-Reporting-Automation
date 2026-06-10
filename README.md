# Data Cleaning & Reporting Automation (Phase 1)

Phase 1 implements an automated data cleaning pipeline and a demo synthetic dataset.

Files created:
- [data_cleaning/cleaning.py](data_cleaning/cleaning.py) - provides `clean_raw_data()`
- [scripts/demo_phase1.py](scripts/demo_phase1.py) - generates messy data and runs the cleaner
- [requirements.txt](requirements.txt)

Quick start (PowerShell):

```powershell
python -m pip install -r requirements.txt
python scripts/demo_phase1.py
```

The demo writes cleaned CSV output to `output_phase1/cleaned_phase1.csv`.

Next: implement KPI generation, visual summaries, and reporting exports.
