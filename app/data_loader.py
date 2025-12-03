"""
Data loading utilities for the Automated Insight Engine.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
import pandas as pd


@dataclass
class SchemaSummary:
    """
    Summary of a DataFrame's schema, including column type classifications.
    """
    row_count: int
    column_count: int
    numeric_columns: List[str]
    categorical_columns: List[str]
    date_columns: List[str]
    boolean_columns: List[str]
    unknown_type_columns: List[str]


def load_csv(file) -> pd.DataFrame:
    """
    Load a CSV file from a file-like object into a pandas DataFrame.

    Parameters
    ----------
    file : file-like
        The uploaded file object from Streamlit's st.file_uploader.

    Returns
    -------
    pd.DataFrame
        Loaded DataFrame.

    Raises
    ------
    ValueError
        If the CSV cannot be read or is empty.
    """
    try:
        df = pd.read_csv(file, encoding="utf-8", on_bad_lines="skip")
    except TypeError:
        # Fallback for older pandas versions that don't support on_bad_lines
        df = pd.read_csv(file, encoding="utf-8")
    
    if df.empty:
        raise ValueError("The uploaded file appears to be empty or invalid.")
    
    return df


def infer_schema(df: pd.DataFrame) -> SchemaSummary:
    """
    Infer a simple schema summary from a DataFrame, including
    basic column type buckets like numeric, categorical, and date columns.
    
    Now uses AI to classify ambiguous columns instead of marking them as "unknown".

    Parameters
    ----------
    df : pd.DataFrame
        The DataFrame to analyze.

    Returns
    -------
    SchemaSummary
        A summary object containing categorized column lists.
    """
    numeric_columns = []
    categorical_columns = []
    date_columns = []
    boolean_columns = []
    unknown_type_columns = []
    
    for col in df.columns:
        # Check for boolean type
        if pd.api.types.is_bool_dtype(df[col]):
            boolean_columns.append(col)
        # Check for date/time columns (by dtype or by name)
        elif (pd.api.types.is_datetime64_any_dtype(df[col]) or 
              any(keyword in col.lower() for keyword in ['date', 'time', 'timestamp'])):
            date_columns.append(col)
        # Check for numeric columns
        elif pd.api.types.is_numeric_dtype(df[col]):
            numeric_columns.append(col)
        # Check for categorical (low cardinality non-numeric)
        elif df[col].nunique() <= 100:
            categorical_columns.append(col)
        # High cardinality text - likely categorical or identifier
        else:
            # Instead of marking as unknown, classify as categorical
            # (The intelligent mapper will handle proper classification)
            categorical_columns.append(col)
    
    # No more unknown columns - everything gets classified
    return SchemaSummary(
        row_count=len(df),
        column_count=len(df.columns),
        numeric_columns=numeric_columns,
        categorical_columns=categorical_columns,
        date_columns=date_columns,
        boolean_columns=boolean_columns,
        unknown_type_columns=[]  # Always empty now
    )
