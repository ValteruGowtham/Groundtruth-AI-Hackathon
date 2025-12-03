"""
Chart building utilities for visualizing data.
"""

from typing import Any, Dict, Optional
import matplotlib.pyplot as plt
import pandas as pd

from app.data_loader import SchemaSummary


def build_overview_charts(
    df: pd.DataFrame,
    schema: SchemaSummary,
    metrics: Dict[str, Any],
) -> Dict[str, plt.Figure]:
    """
    Build professional matplotlib charts for PowerPoint export.
    
    Creates high-quality visualizations with:
    - Modern color schemes
    - Professional styling
    - Clear labels and titles
    - Optimized for presentation

    Parameters
    ----------
    df : pd.DataFrame
        The input DataFrame with performance data.
    schema : SchemaSummary
        Schema summary containing column type information.
    metrics : Dict[str, Any]
        Computed metrics dictionary from analysis_engine.

    Returns
    -------
    Dict[str, plt.Figure]
        A mapping of chart name -> matplotlib Figure.
    """
    charts: Dict[str, plt.Figure] = {}
    
    # Set professional style
    plt.style.use('seaborn-v0_8-darkgrid')
    
    # Professional color palette
    colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#6A994E']
    
    # Get column mapping from metrics
    column_mapping = metrics.get('column_mapping', {})
    
    # 1) Time-series chart - Enhanced
    if schema.date_columns and column_mapping:
        # Check if we have at least one metric to plot
        metric_keys = ['volume_metric', 'cost_metric', 'revenue_metric', 'profit_metric']
        available_metrics = {}
        
        for key in metric_keys:
            cols = column_mapping.get(key, [])
            if cols:
                available_metrics[key] = cols[0]
        
        if available_metrics:
            date_col = schema.date_columns[0]
            
            # Build working DataFrame
            cols_to_include = [date_col] + list(available_metrics.values())
            df_time = df[cols_to_include].copy()
            
            # Convert date column to datetime
            df_time[date_col] = pd.to_datetime(df_time[date_col], errors='coerce')
            
            # Drop rows where date becomes NaT
            df_time = df_time.dropna(subset=[date_col])
            
            if not df_time.empty:
                # Group by date and sum
                df_grouped = df_time.groupby(date_col).sum()
                
                # Create professional figure
                fig, ax = plt.subplots(figsize=(12, 6))
                
                # Plot each metric with different colors
                for idx, (metric_key, col_name) in enumerate(available_metrics.items()):
                    if col_name in df_grouped.columns:
                        color = colors[idx % len(colors)]
                        label = col_name.replace('_', ' ').title()
                        
                        ax.plot(df_grouped.index, df_grouped[col_name], 
                               marker='o', linewidth=2.5, markersize=6,
                               color=color, label=label, alpha=0.9)
                
                # Professional styling
                ax.set_title('Performance Trends Over Time', 
                           fontsize=16, fontweight='bold', pad=20)
                ax.set_xlabel(date_col.replace('_', ' ').title(), 
                            fontsize=12, fontweight='bold')
                ax.set_ylabel('Value', fontsize=12, fontweight='bold')
                ax.legend(loc='best', frameon=True, shadow=True, fontsize=10)
                ax.grid(True, alpha=0.3, linestyle='--')
                ax.tick_params(axis='x', rotation=45)
                
                # Add subtle background
                ax.set_facecolor('#F8F9FA')
                fig.patch.set_facecolor('white')
                
                fig.autofmt_xdate()
                fig.tight_layout()
                
                charts['performance_over_time'] = fig
    
    # 2) Categorical bar chart - Enhanced
    if schema.categorical_columns and column_mapping:
        # Check if we have at least one metric for bar height
        metric_priority = ['revenue_metric', 'profit_metric', 'cost_metric', 'volume_metric']
        chosen_metric_key = None
        chosen_metric_col = None
        
        for metric_key in metric_priority:
            cols = column_mapping.get(metric_key, [])
            if cols:
                chosen_metric_key = metric_key
                chosen_metric_col = cols[0]
                break
        
        if chosen_metric_col:
            # Choose categorical column
            cat_col = None
            priority_keywords = ['product', 'campaign', 'category', 'region', 'channel', 'source']
            
            for col in schema.categorical_columns:
                if any(keyword in col.lower() for keyword in priority_keywords):
                    cat_col = col
                    break
            
            if cat_col is None and schema.categorical_columns:
                cat_col = schema.categorical_columns[0]
            
            if cat_col and cat_col in df.columns and chosen_metric_col in df.columns:
                # Build DataFrame with categorical and metric columns
                df_cat = df[[cat_col, chosen_metric_col]].copy()
                
                # Group by category and sum
                df_grouped = df_cat.groupby(cat_col).sum()
                
                # Sort descending and take top 10
                df_grouped = df_grouped.sort_values(by=chosen_metric_col, ascending=False).head(10)
                
                if not df_grouped.empty:
                    # Create professional figure
                    fig, ax = plt.subplots(figsize=(12, 7))
                    
                    # Create gradient colors
                    n_bars = len(df_grouped)
                    bar_colors = [colors[i % len(colors)] for i in range(n_bars)]
                    
                    # Plot horizontal bar chart for better label visibility
                    bars = ax.barh(range(len(df_grouped)), 
                                  df_grouped[chosen_metric_col],
                                  color=bar_colors, alpha=0.8, edgecolor='black', linewidth=0.5)
                    
                    # Add value labels on bars
                    for i, (idx, row) in enumerate(df_grouped.iterrows()):
                        value = row[chosen_metric_col]
                        ax.text(value, i, f' {value:,.0f}', 
                               va='center', fontsize=9, fontweight='bold')
                    
                    # Set labels
                    ax.set_yticks(range(len(df_grouped)))
                    ax.set_yticklabels(df_grouped.index, fontsize=10)
                    
                    # Professional styling
                    metric_name = chosen_metric_col.replace('_', ' ').title()
                    ax.set_title(f'Top 10 {cat_col.replace("_", " ").title()} by {metric_name}', 
                               fontsize=16, fontweight='bold', pad=20)
                    ax.set_xlabel(metric_name, fontsize=12, fontweight='bold')
                    ax.set_ylabel(cat_col.replace('_', ' ').title(), 
                                fontsize=12, fontweight='bold')
                    
                    # Add grid
                    ax.grid(True, alpha=0.3, axis='x', linestyle='--')
                    ax.set_axisbelow(True)
                    
                    # Background
                    ax.set_facecolor('#F8F9FA')
                    fig.patch.set_facecolor('white')
                    
                    fig.tight_layout()
                    
                    charts['top_categories'] = fig
    
    return charts
