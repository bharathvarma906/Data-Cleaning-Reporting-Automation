import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from typing import Optional


def _find_date_column(df: pd.DataFrame) -> Optional[str]:
    for c in df.columns:
        if 'date' in c.lower() or 'day' in c.lower() or 'time' in c.lower():
            return c
    # fallback: pick object column with many parseable datetimes
    best_col = None
    best_ratio = 0
    for col in df.select_dtypes(include=['object', 'string']):
        parsed = pd.to_datetime(df[col], errors='coerce')
        ratio = parsed.notna().mean()
        if ratio > best_ratio and ratio > 0.3:
            best_ratio = ratio
            best_col = col
    return best_col


def _find_revenue_column(df: pd.DataFrame) -> Optional[str]:
    candidates = [c for c in df.columns if any(k in c.lower() for k in ['revenue', 'amount', 'total', 'price', 'sales', 'order_amount'])]
    for c in candidates:
        if pd.api.types.is_numeric_dtype(df[c]):
            return c
    nums = df.select_dtypes(include=[np.number]).columns.tolist()
    if nums:
        return nums[0]
    return None


def create_visual_summaries(df: pd.DataFrame, out_dir: str | Path) -> dict:
    """
    Create and save visual summaries (PNG files).
    Returns dict with paths to saved images.
    """
    out = {}
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    sns.set(style='whitegrid')

    # 1) Categorical distribution: choose a categorical column with low cardinality
    cat_cols = [c for c in df.select_dtypes(include=['object', 'string', 'category']).columns if df[c].nunique(dropna=True) <= 50]
    if cat_cols:
        col = cat_cols[0]
        plt.figure(figsize=(8, 5))
        order = df[col].value_counts(dropna=True).nlargest(20).index
        sns.countplot(data=df, y=col, order=order, palette='muted')
        plt.title(f'Distribution of {col}')
        plt.tight_layout()
        p = out_path / f'categorical_{col}.png'
        plt.savefig(p, dpi=150)
        plt.close()
        out['categorical'] = str(p)

    # 2) Time series of revenue if possible
    date_col = _find_date_column(df)
    rev_col = _find_revenue_column(df)
    if date_col and rev_col:
        parsed = pd.to_datetime(df[date_col], errors='coerce')
        df_time = df.copy()
        df_time[date_col] = parsed
        df_time = df_time.dropna(subset=[date_col])
        if not df_time.empty:
            monthly = df_time.resample('ME', on=date_col)[rev_col].sum().sort_index()
            plt.figure(figsize=(9, 4))
            sns.lineplot(x=monthly.index, y=monthly.values, marker='o')
            plt.title('Monthly ' + rev_col)
            plt.xlabel('Month')
            plt.ylabel(rev_col)
            plt.tight_layout()
            p = out_path / f'revenue_trend_{rev_col}.png'
            plt.savefig(p, dpi=150)
            plt.close()
            out['revenue_trend'] = str(p)

    # 3) Numeric distribution: histogram of revenue or first numeric
    if rev_col:
        plt.figure(figsize=(7, 4))
        sns.histplot(df[rev_col].dropna(), kde=True)
        plt.title(f'Distribution of {rev_col}')
        plt.tight_layout()
        p = out_path / f'hist_{rev_col}.png'
        plt.savefig(p, dpi=150)
        plt.close()
        out['histogram'] = str(p)

    return out


if __name__ == '__main__':
    print('Use create_visual_summaries(df, out_dir)')
