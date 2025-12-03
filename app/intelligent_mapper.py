"""
Intelligent column mapping using AI to understand any type of data.

This module uses GPT to automatically identify and categorize columns
from any dataset, regardless of domain (marketing, finance, sales, etc.)
"""

import os
import json
from typing import Dict, List, Any, Optional
import pandas as pd
from openai import OpenAI
from dotenv import load_dotenv

from app.data_loader import SchemaSummary

# Load environment variables
load_dotenv()


def analyze_columns_with_ai(
    df: pd.DataFrame, 
    schema: SchemaSummary,
    max_sample_rows: int = 5
) -> Dict[str, Any]:
    """
    Use GPT to intelligently analyze and categorize columns from any dataset.
    
    This function sends column names, types, and sample data to GPT to understand:
    - What domain/industry the data represents
    - Which columns represent key metrics (volume, cost, revenue, profit, etc.)
    - Which columns are dimensions/categories
    - What derived metrics can be computed
    
    Parameters
    ----------
    df : pd.DataFrame
        The input DataFrame to analyze.
    schema : SchemaSummary
        Schema summary with column type information.
    max_sample_rows : int
        Number of sample rows to send to GPT for context.
    
    Returns
    -------
    Dict[str, Any]
        A dictionary containing:
        - domain: detected domain (e.g., 'finance', 'marketing', 'sales')
        - column_mapping: dict mapping semantic roles to actual column names
        - suggested_metrics: list of metrics that can be computed
        - base_metrics: dict of computed base totals
        - derived_metrics: dict of computed derived KPIs
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        # Fallback to basic heuristics if no API key
        return _fallback_heuristic_mapping(df, schema)
    
    try:
        client = OpenAI(api_key=api_key)
        
        # Prepare column information
        column_info = []
        for col in df.columns:
            col_type = "unknown"
            if col in schema.numeric_columns:
                col_type = "numeric"
            elif col in schema.categorical_columns:
                col_type = "categorical"
            elif col in schema.date_columns:
                col_type = "date"
            elif col in schema.boolean_columns:
                col_type = "boolean"
            
            # Get sample values (non-null)
            sample_values = df[col].dropna().head(3).tolist()
            
            column_info.append({
                "name": col,
                "type": col_type,
                "sample_values": sample_values,
                "null_count": int(df[col].isnull().sum()),
                "unique_count": int(df[col].nunique())
            })
        
        # Create the prompt
        prompt = f"""You are a data analysis expert. Analyze this dataset and provide a structured understanding.

Dataset has {len(df)} rows and {len(df.columns)} columns.

Column Information:
{json.dumps(column_info, indent=2, default=str)}

Please analyze and respond with a JSON object containing:
1. "domain": The business domain (e.g., "finance", "marketing", "sales", "operations", "ecommerce")
2. "column_roles": Map each column to its semantic role. Use these categories:
   - "volume_metric": Columns representing quantity/volume (units, impressions, transactions, etc.)
   - "cost_metric": Columns representing costs/expenses
   - "revenue_metric": Columns representing revenue/income/sales
   - "profit_metric": Columns representing profit/margin
   - "conversion_metric": Columns representing conversions/leads/success events
   - "dimension": Categorical columns for grouping (campaign, product, region, etc.)
   - "time_dimension": Date/time columns
   - "other_metric": Other numeric metrics
   - "identifier": ID or unique identifier columns

3. "suggested_kpis": List of KPIs that can be computed from this data. Each KPI should have:
   - "name": KPI name
   - "formula": How to calculate it (use column role names)
   - "description": What it measures

4. "data_summary": Brief description of what this dataset represents.

Respond ONLY with valid JSON, no other text."""

        # Call GPT
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system", 
                    "content": "You are a data analysis expert who understands business metrics across all domains. Respond only with valid JSON."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1500
        )
        
        # Parse the response
        ai_response = response.choices[0].message.content.strip()
        
        # Remove markdown code blocks if present
        if ai_response.startswith("```"):
            ai_response = ai_response.split("```")[1]
            if ai_response.startswith("json"):
                ai_response = ai_response[4:]
            ai_response = ai_response.strip()
        
        analysis = json.loads(ai_response)
        
        # Build column mapping from AI response
        column_mapping = {}
        for col_name, role in analysis.get("column_roles", {}).items():
            if role not in column_mapping:
                column_mapping[role] = []
            column_mapping[role].append(col_name)
        
        # Compute base metrics
        base_metrics = _compute_base_metrics(df, column_mapping)
        
        # Compute derived KPIs based on AI suggestions
        derived_metrics = _compute_derived_metrics(df, column_mapping, analysis.get("suggested_kpis", []))
        
        return {
            "domain": analysis.get("domain", "unknown"),
            "data_summary": analysis.get("data_summary", ""),
            "column_mapping": column_mapping,
            "suggested_kpis": analysis.get("suggested_kpis", []),
            "base_metrics": base_metrics,
            "derived_metrics": derived_metrics,
            "ai_powered": True
        }
        
    except Exception as e:
        print(f"AI analysis failed: {e}, falling back to heuristics")
        return _fallback_heuristic_mapping(df, schema)


def _compute_base_metrics(df: pd.DataFrame, column_mapping: Dict[str, List[str]]) -> Dict[str, Any]:
    """Compute base metric totals from the column mapping."""
    metrics = {}
    
    # Sum all numeric metrics by role
    for role, columns in column_mapping.items():
        if role.endswith("_metric"):
            for col in columns:
                if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
                    try:
                        # Safely compute sum and convert to float
                        total = df[col].sum()
                        # Handle pandas scalar types
                        if pd.notna(total):
                            metrics[f"{col}_total"] = float(total)
                        else:
                            metrics[f"{col}_total"] = 0.0
                    except (ValueError, TypeError):
                        # Skip columns that can't be summed
                        continue
    
    return metrics


def _compute_derived_metrics(
    df: pd.DataFrame, 
    column_mapping: Dict[str, List[str]], 
    suggested_kpis: List[Dict[str, str]]
) -> Dict[str, Any]:
    """Compute derived metrics based on AI suggestions."""
    derived = {}
    
    # Helper to get first column of a role
    def get_col(role):
        cols = column_mapping.get(role, [])
        return cols[0] if cols else None
    
    # Try to compute each suggested KPI
    for kpi in suggested_kpis:
        name = kpi.get("name", "").lower().replace(" ", "_")
        formula = kpi.get("formula", "")
        
        try:
            # Simple formula evaluation
            # This is a basic implementation - can be enhanced
            if "profit_margin" in name or "margin" in name:
                profit_col = get_col("profit_metric")
                revenue_col = get_col("revenue_metric")
                if profit_col and revenue_col and profit_col in df.columns and revenue_col in df.columns:
                    profit_total = float(df[profit_col].sum())
                    revenue_total = float(df[revenue_col].sum())
                    if revenue_total > 0:
                        derived[name] = float((profit_total / revenue_total) * 100)
                        derived[f"{name}_unit"] = "%"
            
            elif "roi" in name or "return" in name:
                revenue_col = get_col("revenue_metric")
                cost_col = get_col("cost_metric")
                if revenue_col and cost_col and revenue_col in df.columns and cost_col in df.columns:
                    revenue_total = float(df[revenue_col].sum())
                    cost_total = float(df[cost_col].sum())
                    if cost_total > 0:
                        derived[name] = float(((revenue_total - cost_total) / cost_total) * 100)
                        derived[f"{name}_unit"] = "%"
            
            elif "average" in name or "avg" in name:
                # Find what to average
                for role, cols in column_mapping.items():
                    if role.endswith("_metric") and cols:
                        col = cols[0]
                        if col in df.columns and col.lower() in name.lower():
                            mean_val = df[col].mean()
                            if pd.notna(mean_val):
                                derived[name] = float(mean_val)
                            break
        except (ValueError, TypeError, ZeroDivisionError):
            continue
    
    return derived


def _fallback_heuristic_mapping(df: pd.DataFrame, schema: SchemaSummary) -> Dict[str, Any]:
    """
    Fallback heuristic-based column mapping when AI is not available.
    Supports marketing, finance, sales, and other common domains.
    """
    column_mapping = {
        "volume_metric": [],
        "cost_metric": [],
        "revenue_metric": [],
        "profit_metric": [],
        "conversion_metric": [],
        "dimension": [],
        "time_dimension": schema.date_columns.copy(),
        "other_metric": [],
        "identifier": []
    }
    
    # Extended keyword matching for multiple domains
    keywords = {
        "volume_metric": [
            'impressions', 'imps', 'views', 'units', 'quantity', 'qty', 
            'volume', 'count', 'transactions', 'orders', 'visits'
        ],
        "cost_metric": [
            'spend', 'cost', 'costs', 'cogs', 'expense', 'expenses',
            'discount', 'discounts', 'fee', 'fees'
        ],
        "revenue_metric": [
            'revenue', 'sales', 'income', 'gross_sales', 'net_sales',
            'earnings', 'proceeds', 'receipts'
        ],
        "profit_metric": [
            'profit', 'margin', 'net_income', 'earnings', 'gain',
            'net_profit', 'gross_profit', 'operating_profit'
        ],
        "conversion_metric": [
            'conversions', 'conversion', 'conv', 'leads', 'signups',
            'registrations', 'purchases', 'checkouts'
        ],
        "identifier": [
            'id', 'uuid', 'key', 'code', 'sku', 'product_id',
            'customer_id', 'order_id', 'transaction_id'
        ]
    }
    
    # Categorize numeric columns
    for col in schema.numeric_columns:
        col_lower = col.lower().replace('_', '').replace(' ', '')
        matched = False
        
        for role, keyword_list in keywords.items():
            for keyword in keyword_list:
                keyword_clean = keyword.replace('_', '').replace(' ', '')
                if keyword_clean in col_lower:
                    column_mapping[role].append(col)
                    matched = True
                    break
            if matched:
                break
        
        if not matched:
            column_mapping["other_metric"].append(col)
    
    # Categorize categorical columns
    for col in schema.categorical_columns:
        col_lower = col.lower()
        if any(kw in col_lower for kw in keywords["identifier"]):
            column_mapping["identifier"].append(col)
        else:
            column_mapping["dimension"].append(col)
    
    # Compute base metrics
    base_metrics = _compute_base_metrics(df, column_mapping)
    
    # Compute common derived metrics
    derived_metrics = {}
    
    try:
        # Profit margin
        profit_cols = column_mapping.get("profit_metric", [])
        revenue_cols = column_mapping.get("revenue_metric", [])
        if profit_cols and revenue_cols:
            profit_total = float(df[profit_cols[0]].sum())
            revenue_total = float(df[revenue_cols[0]].sum())
            if revenue_total > 0:
                derived_metrics["profit_margin"] = float((profit_total / revenue_total) * 100)
                derived_metrics["profit_margin_unit"] = "%"
        
        # ROI
        cost_cols = column_mapping.get("cost_metric", [])
        if revenue_cols and cost_cols:
            revenue_total = float(df[revenue_cols[0]].sum())
            cost_total = float(df[cost_cols[0]].sum())
            if cost_total > 0:
                derived_metrics["roi"] = float(((revenue_total - cost_total) / cost_total) * 100)
                derived_metrics["roi_unit"] = "%"
    except (ValueError, TypeError, ZeroDivisionError):
        # If any calculation fails, just skip it
        pass
    
    # Detect domain
    domain = "unknown"
    if profit_cols or revenue_cols or cost_cols:
        if any('cogs' in col.lower() for col in df.columns):
            domain = "finance"
        elif any('campaign' in col.lower() or 'ad' in col.lower() for col in df.columns):
            domain = "marketing"
        else:
            domain = "sales"
    
    return {
        "domain": domain,
        "data_summary": f"Dataset with {len(df)} rows across {len(df.columns)} columns",
        "column_mapping": column_mapping,
        "suggested_kpis": [],
        "base_metrics": base_metrics,
        "derived_metrics": derived_metrics,
        "ai_powered": False
    }
