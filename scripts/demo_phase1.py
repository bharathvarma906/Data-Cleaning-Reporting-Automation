"""Demo for Phase 1: create a synthetic messy dataset and run `clean_raw_data`."""
import pandas as pd
import numpy as np
from pathlib import Path
import json

from data_cleaning.cleaning import clean_raw_data
from data_cleaning.kpis import generate_kpis
from data_cleaning.visuals import create_visual_summaries
from data_cleaning.reporting import export_report
import json



def make_messy_df():
    # Create synthetic messy data
    data = {
        'order_id': [1, 2, 2, 3, 4, 5, 6, 7, 8, 9],  # duplicate order_id row
        'user_email': ['Alice@example.com ', 'BOB@EXAMPLE.com', None, 'carol@example.com', 'dan@example.com', 'eve@example.com', 'frank@example.com', 'grace@example.com', 'heidi@example.com', 'ivan@example.com'],
        'order_amount': [100, 2500, 2500, np.nan, 120, 130, 99999, 140, 150, None],  # includes extreme outlier 99999
        'order_date': ['2021-01-05', '05/02/2021', '2021/02/05', 'March 3 2021', '2021.04.01', None, '2021-06-01', '2021-07-01', '07-08-2021', '2021-09-01'],
        'country': ['US', 'us ', 'US', 'UK', None, 'DE', 'DE', 'DE', 'FR', 'FR']
    }
    df = pd.DataFrame(data)
    # Add an exact duplicate row
    df = pd.concat([df, df.iloc[[1]]], ignore_index=True)
    return df


def main():
    df = make_messy_df()
    print('Raw messy data:')
    print(df.head(12).to_string(index=False))

    cleaned = clean_raw_data(df=df)

    out_dir = Path.cwd() / 'output_phase1'
    out_dir.mkdir(parents=True, exist_ok=True)
    cleaned_csv = out_dir / 'cleaned_phase1.csv'
    cleaned.to_csv(cleaned_csv, index=False)
    print(f'Cleaned data written to: {cleaned_csv}')

    # Generate KPIs
    kpis = generate_kpis(cleaned)
    kpis_json = out_dir / 'kpis_phase2.json'
    with open(kpis_json, 'w', encoding='utf-8') as f:
        json.dump(kpis, f, indent=2, default=str)
    print(f'KPIs written to: {kpis_json}')

    # Also save a small markdown summary
    kpis_md = out_dir / 'kpis_summary.md'
    with open(kpis_md, 'w', encoding='utf-8') as f:
        f.write('# KPI Summary\n\n')
        for k, v in kpis.items():
            f.write(f'- **{k}**: {v}\n')
    print(f'KPI markdown summary written to: {kpis_md}')

    # Create visual summaries
    vis = create_visual_summaries(cleaned, out_dir)
    print('Saved visual summaries:')
    for k, v in vis.items():
        print(f'- {k}: {v}')

    # Export Excel workbook and markdown executive summary
    reports = export_report(cleaned, kpis, vis, out_dir)
    print('\nExported reports:')
    print(f"- Excel: {reports['excel']}")
    print(f"- Markdown: {reports['markdown']}")

    # show a sample of cleaned data
    print('\nCleaned sample:')
    print(cleaned.head(12).to_string(index=False))


if __name__ == '__main__':
    main()
