import pandas as pd
import numpy as np
from typing import Optional


def _read_input(file_path: Optional[str], df: Optional[pd.DataFrame]):
    if df is not None:
        return df.copy()
    if file_path is None:
        raise ValueError("Either file_path or df must be provided")
    if file_path.lower().endswith(('.xls', '.xlsx')):
        return pd.read_excel(file_path)
    return pd.read_csv(file_path)


def clean_raw_data(file_path: Optional[str] = None, df: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """
    Load raw data (from `file_path` or DataFrame `df`) and perform automated cleaning:
      - remove duplicate rows (prints how many removed)
      - impute missing values (numeric -> median, categorical -> mode or 'Unknown')
      - standardize text columns (strip, lower)
      - normalize/parse date-like columns to ISO format
      - detect and cap outliers using IQR; add boolean flags for outliers

    Returns cleaned DataFrame.
    """
    df = _read_input(file_path, df)

    # 1) Remove duplicates
    dup_count = df.duplicated(keep='first').sum()
    if dup_count:
        print(f"Removed {dup_count} duplicate rows")
        df = df.drop_duplicates(keep='first').reset_index(drop=True)
    else:
        print("No duplicate rows found")

    # 2) Standardize text columns: strip whitespace and lowercase
    obj_cols = df.select_dtypes(include=['object']).columns.tolist()
    for col in obj_cols:
        # operate only on non-null strings
        df[col] = df[col].astype('string')
        df[col] = df[col].str.strip()
        # convert to lowercase where it makes sense
        try:
            df[col] = df[col].str.lower()
        except Exception:
            pass

    # 3) Detect and parse date columns
    for col in df.columns:
        if 'date' in col.lower() or 'day' in col.lower() or 'time' in col.lower():
            parsed = pd.to_datetime(df[col], errors='coerce')
            non_null_ratio = parsed.notna().mean()
            if non_null_ratio > 0.3:
                df[col] = parsed.dt.strftime('%Y-%m-%d')

    # Also attempt to parse any object columns that look like dates
    for col in obj_cols:
        if col in df.columns and df[col].notna().any():
            sample = df[col].dropna().astype(str).head(20).tolist()
            # simple heuristic: if many samples contain digits and '/', '-', or ':' treat as date-like
            date_like = sum(1 for s in sample if any(x in s for x in ['/', '-', ':']))
            if date_like >= max(3, len(sample)//3):
                parsed = pd.to_datetime(df[col], errors='coerce')
                if parsed.notna().mean() > 0.3:
                    df[col] = parsed.dt.strftime('%Y-%m-%d')

    # 4) Handle missing values
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            median = df[col].median()
            na_before = df[col].isna().sum()
            if na_before > 0:
                df[col] = df[col].fillna(median)
                print(f"Imputed {na_before} missing numeric values in '{col}' with median={median}")
        else:
            na_before = df[col].isna().sum()
            if na_before > 0:
                # try mode, else 'Unknown'
                try:
                    mode = df[col].mode(dropna=True)
                    if not mode.empty and pd.notna(mode.iloc[0]):
                        fill = mode.iloc[0]
                    else:
                        fill = 'Unknown'
                except Exception:
                    fill = 'Unknown'
                df[col] = df[col].fillna(fill)
                print(f"Filled {na_before} missing values in '{col}' with '{fill}'")

    # 5) Outlier detection and capping (IQR) for numeric columns
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    for col in numeric_cols:
        series = df[col].astype(float)
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        if pd.isna(iqr) or iqr == 0:
            continue
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outlier_mask = (series < lower) | (series > upper)
        outlier_count = outlier_mask.sum()
        if outlier_count:
            df[col + '_outlier'] = outlier_mask
            # cap values
            df[col] = np.where(series < lower, lower, np.where(series > upper, upper, series))
            print(f"Flagged and capped {outlier_count} outliers in '{col}' (lower={lower}, upper={upper})")

    return df


if __name__ == '__main__':
    # quick smoke test when run directly
    print('Run the demo script to see cleaning in action.')
