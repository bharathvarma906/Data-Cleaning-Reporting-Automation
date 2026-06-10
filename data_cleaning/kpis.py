import pandas as pd
import numpy as np
from typing import Dict, Optional


def _find_date_column(df: pd.DataFrame) -> Optional[str]:
    candidates = [c for c in df.columns if 'date' in c.lower() or 'day' in c.lower() or 'time' in c.lower()]
    if candidates:
        return candidates[0]
    # fallback: try to parse object columns and pick the one with most parsable datetimes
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
    lower_cols = [c.lower() for c in df.columns]
    candidates = ['revenue', 'revenue_amount', 'amount', 'order_amount', 'total', 'sales', 'price']
    for cand in candidates:
        for c in df.columns:
            if cand in c.lower():
                if pd.api.types.is_numeric_dtype(df[c]):
                    return c
    # fallback: choose numeric column with largest sum
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not numeric_cols:
        return None
    sums = df[numeric_cols].abs().sum().sort_values(ascending=False)
    if sums.iloc[0] == 0:
        return None
    return sums.index[0]


def _find_user_column(df: pd.DataFrame) -> Optional[str]:
    for c in df.columns:
        if any(k in c.lower() for k in ['user', 'email', 'customer', 'client']):
            return c
    return None


def generate_kpis(df: pd.DataFrame) -> Dict[str, object]:
    """
    Generate common business KPIs from a cleaned DataFrame.

    Returns a dictionary of metrics. Heuristics are used to locate date, revenue, and user columns.
    """
    if df.empty:
        return {}

    kpis = {}
    # basic counts
    kpis['rows'] = int(len(df))

    # revenue / order amount
    rev_col = _find_revenue_column(df)
    if rev_col is not None:
        total_revenue = float(df[rev_col].sum())
        kpis['revenue_column'] = rev_col
        kpis['total_revenue'] = total_revenue
        kpis['avg_order_value'] = float(df[rev_col].mean())
        kpis['median_order_value'] = float(df[rev_col].median())
        kpis['orders_count'] = int(df[rev_col].count())
    else:
        kpis['revenue_column'] = None

    # users / customers
    user_col = _find_user_column(df)
    if user_col is not None:
        kpis['user_column'] = user_col
        kpis['active_users'] = int(df[user_col].nunique(dropna=True))
    else:
        kpis['user_column'] = None

    # time-based metrics: month-over-month growth if we have date and revenue
    date_col = _find_date_column(df)
    if date_col is not None:
        try:
            parsed = pd.to_datetime(df[date_col], errors='coerce')
            df_time = df.copy()
            df_time[date_col] = parsed
            df_time = df_time.dropna(subset=[date_col])
            if rev_col is not None and not df_time.empty:
                # monthly revenue
                monthly = df_time.resample('ME', on=date_col)[rev_col].sum().sort_index()
                monthly = monthly[monthly.notna()]
                if len(monthly) >= 2:
                    last = monthly.iloc[-1]
                    prev = monthly.iloc[-2]
                    if prev != 0:
                        mom = float((last - prev) / prev)
                    else:
                        mom = None
                    kpis['monthly_revenue_last'] = float(last)
                    kpis['monthly_revenue_prev'] = float(prev)
                    kpis['month_over_month_growth'] = mom
                else:
                    kpis['monthly_revenue_last'] = float(monthly.iloc[-1]) if len(monthly) == 1 else None
                    kpis['month_over_month_growth'] = None
            else:
                kpis['month_over_month_growth'] = None
        except Exception:
            kpis['month_over_month_growth'] = None
    else:
        kpis['month_over_month_growth'] = None

    return kpis


if __name__ == '__main__':
    print('Import this module and call generate_kpis(cleaned_df)')
