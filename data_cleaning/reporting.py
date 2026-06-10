import pandas as pd
from pathlib import Path
from typing import Dict, Any, Optional
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font
from openpyxl import load_workbook


def _auto_fit_columns(excel_path: Path):
    wb = load_workbook(excel_path)
    for ws in wb.worksheets:
        dims = {}
        for row in ws.rows:
            for cell in row:
                value = cell.value
                if value is None:
                    length = 0
                else:
                    length = len(str(value))
                col = cell.column
                dims[col] = max(dims.get(col, 0), length)
        for col_idx, width in dims.items():
            col_letter = get_column_letter(col_idx)
            adjusted = min((width + 2) * 1.1, 50)
            ws.column_dimensions[col_letter].width = adjusted
        # header formatting: bold
        for cell in ws[1]:
            cell.font = Font(bold=True)
    wb.save(excel_path)


def export_report(cleaned_df: pd.DataFrame,
                  kpis: Dict[str, Any],
                  visuals: Optional[Dict[str, str]],
                  out_dir: str | Path,
                  excel_name: str = 'report_phase4.xlsx',
                  md_name: str = 'executive_summary.md') -> dict:
    """
    Export an Excel workbook with 'KPI Summary' and 'Cleaned Data' sheets,
    auto-fit columns, and write a markdown executive summary.

    Returns dict with paths for the excel and markdown file.
    """
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    excel_path = out_path / excel_name
    # prepare kpi dataframe
    kpi_items = [(k, v) for k, v in kpis.items()]
    kpi_df = pd.DataFrame(kpi_items, columns=['metric', 'value'])

    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        kpi_df.to_excel(writer, sheet_name='KPI Summary', index=False)
        cleaned_df.to_excel(writer, sheet_name='Cleaned Data', index=False)

    # Auto-fit columns and style headers
    _auto_fit_columns(excel_path)

    # Markdown executive summary
    md_path = out_path / md_name
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write('# Executive Summary\n\n')
        f.write('## Key Metrics\n\n')
        for k, v in kpis.items():
            f.write(f'- **{k}**: {v}\n')
        f.write('\n')
        if visuals:
            f.write('## Visual Summaries\n\n')
            for name, p in visuals.items():
                f.write(f'- {name}: {p}\n')
            f.write('\n')
        f.write('## Notes\n\n')
        f.write('- Cleaned data is included in the attached Excel workbook under the `Cleaned Data` sheet.\n')
    return {'excel': str(excel_path), 'markdown': str(md_path)}


if __name__ == '__main__':
    print('Use export_report(cleaned_df, kpis, visuals, out_dir)')
