"""
AI-powered insight generation from metrics and trends.
"""

import os
from typing import Dict, Any, Optional

from openai import OpenAI
from dotenv import load_dotenv

from app.config import OPENAI_MODEL_INSIGHTS, INSIGHT_MAX_TOKENS, INSIGHT_SYSTEM_PROMPT

# Load environment variables from .env file
load_dotenv()


def generate_narrative_insights(
    metrics: Dict[str, Any], 
    trends: Optional[Dict[str, Any]] = None,
    report_type: str = "Performance Overview"
) -> str:
    """
    Generate narrative insights from computed metrics and trends using OpenAI API.
    
    This function creates a human-readable narrative that explains:
    - What the data shows
    - Why it might be happening (hypotheses)
    - What actions should be taken next
    
    Parameters
    ----------
    metrics : Dict[str, Any]
        Dictionary of computed metrics from analysis_engine.
    trends : Optional[Dict[str, Any]]
        Dictionary of trend information (currently unused, for future expansion).
    report_type : str
        The type of report being generated (e.g., "Performance Overview").
    
    Returns
    -------
    str
        A narrative insight text, or an error message if generation fails.
    
    Raises
    ------
    ValueError
        If OPENAI_API_KEY is not set in environment variables.
    """
    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY not found in environment variables. "
            "Please set it in your .env file or system environment."
        )
    
    # Initialize OpenAI client
    client = OpenAI(api_key=api_key)
    
    # Build a structured summary of the metrics for the LLM
    metrics_summary = _build_metrics_summary(metrics)
    
    # Get domain context
    domain = metrics.get('domain', 'business')
    data_summary = metrics.get('data_summary', '')
    
    # Create the user prompt adapted to the domain
    user_prompt = (
        f"Here are the performance metrics for a {domain} dataset:\n\n"
        f"Report Type: {report_type}\n"
        f"Data Context: {data_summary}\n\n"
        f"{metrics_summary}\n\n"
        f"Please provide:\n"
        f"1. A summary of what the data shows (key findings)\n"
        f"2. Possible reasons or hypotheses for the performance\n"
        f"3. Actionable recommendations for improvement\n\n"
        f"Keep the response concise, structured, and actionable. "
        f"Tailor your analysis to the {domain} domain."
    )
    
    try:
        # Call OpenAI API
        response = client.chat.completions.create(
            model=OPENAI_MODEL_INSIGHTS,
            messages=[
                {"role": "system", "content": INSIGHT_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=INSIGHT_MAX_TOKENS,
            temperature=0.7
        )
        
        # Extract the generated text
        insight_text = response.choices[0].message.content.strip()
        return insight_text
        
    except Exception as e:
        return f"Error generating insights: {str(e)}"


def _build_metrics_summary(metrics: Dict[str, Any]) -> str:
    """
    Build a human-readable text summary of metrics for the LLM.
    
    Parameters
    ----------
    metrics : Dict[str, Any]
        The metrics dictionary from compute_basic_metrics.
    
    Returns
    -------
    str
        A formatted text summary of the metrics.
    """
    lines = []
    
    # Column mapping
    column_mapping = metrics.get('column_mapping', {})
    if column_mapping:
        lines.append("Detected Columns:")
        role_names = {
            "volume_metric": "Volume",
            "cost_metric": "Cost",
            "revenue_metric": "Revenue",
            "profit_metric": "Profit",
            "conversion_metric": "Conversions",
            "dimension": "Dimensions",
            "time_dimension": "Time"
        }
        for role, cols in column_mapping.items():
            if cols and role in role_names:
                lines.append(f"  - {role_names[role]}: {', '.join(cols)}")
        lines.append("")
    
    # Base metrics
    base_metrics = metrics.get('base_metrics', {})
    if base_metrics:
        lines.append("Base Metrics:")
        for key, value in base_metrics.items():
            if value > 0:
                display_name = key.replace('_total', '').replace('_', ' ').title()
                if 'revenue' in key.lower() or 'cost' in key.lower() or 'profit' in key.lower() or 'sales' in key.lower():
                    lines.append(f"  - {display_name}: ${value:,.2f}")
                else:
                    lines.append(f"  - {display_name}: {value:,.0f}")
        lines.append("")
    
    # Derived KPIs
    derived_metrics = metrics.get('derived_metrics', {})
    if derived_metrics:
        kpi_items = [(k, v) for k, v in derived_metrics.items() 
                     if not k.endswith('_unit') and isinstance(v, (int, float))]
        if kpi_items:
            lines.append("Derived KPIs:")
            for key, value in kpi_items:
                display_name = key.replace('_', ' ').title()
                unit = derived_metrics.get(f"{key}_unit", "")
                if unit == "%":
                    lines.append(f"  - {display_name}: {value:.2f}%")
                elif unit == "$":
                    lines.append(f"  - {display_name}: ${value:.2f}")
                else:
                    lines.append(f"  - {display_name}: {value:.2f}")
    
    return "\n".join(lines)
