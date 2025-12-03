"""
Analytics engine for computing metrics and trends.
"""

from typing import Any, Dict, Optional

import pandas as pd

from app.data_loader import SchemaSummary


def _find_column(df: pd.DataFrame, candidates: list) -> Optional[str]:
    """
    Find the first matching column name from a list of candidates (case-insensitive).
    
    Parameters
    ----------
    df : pd.DataFrame
        The DataFrame to search.
    candidates : list
        List of potential column name patterns to match.
    
    Returns
    -------
    Optional[str]
        The matched column name, or None if not found.
    """
    df_cols_lower = {col.lower(): col for col in df.columns}
    
    for candidate in candidates:
        if candidate.lower() in df_cols_lower:
            return df_cols_lower[candidate.lower()]
    
    return None


def _safe_sum(series: pd.Series) -> float:
    """
    Safely sum a pandas Series, returning 0 if the series is empty or contains no valid values.
    
    Parameters
    ----------
    series : pd.Series
        The series to sum.
    
    Returns
    -------
    float
        The sum of the series, or 0.0 if invalid.
    """
    try:
        result = series.sum()
        return float(result) if pd.notna(result) else 0.0
    except (TypeError, ValueError):
        return 0.0


def compute_basic_metrics(df: pd.DataFrame, schema: SchemaSummary) -> Dict[str, Any]:
    """
    Compute metrics from the provided DataFrame using AI-powered intelligent mapping.

    This function now uses GPT to understand ANY type of data (finance, marketing, 
    sales, operations, etc.) and automatically identifies relevant metrics and KPIs.

    Parameters
    ----------
    df : pd.DataFrame
        Input DataFrame with performance data.
    schema : SchemaSummary
        Schema summary containing column type information.

    Returns
    -------
    Dict[str, Any]
        Dictionary containing:
        - domain: detected business domain
        - data_summary: AI-generated description
        - column_mapping: semantic role mapping
        - base_metrics: computed base totals
        - derived_metrics: computed KPIs
        - suggested_kpis: AI-suggested metrics
        - ai_powered: whether AI was used
        - found_columns: backward compatibility mapping
    """
    from app.intelligent_mapper import analyze_columns_with_ai
    
    # Use AI to analyze and map columns
    analysis = analyze_columns_with_ai(df, schema)
    
    # Create backward-compatible found_columns mapping
    found_columns = {}
    column_mapping = analysis.get("column_mapping", {})
    
    # Map to old format for backward compatibility
    if column_mapping.get("volume_metric"):
        found_columns["volume"] = column_mapping["volume_metric"][0]
    if column_mapping.get("cost_metric"):
        found_columns["cost"] = column_mapping["cost_metric"][0]
    if column_mapping.get("revenue_metric"):
        found_columns["revenue"] = column_mapping["revenue_metric"][0]
    if column_mapping.get("profit_metric"):
        found_columns["profit"] = column_mapping["profit_metric"][0]
    if column_mapping.get("conversion_metric"):
        found_columns["conversions"] = column_mapping["conversion_metric"][0]
    
    # Add found_columns to the analysis result
    analysis["found_columns"] = found_columns
    
    return analysis
