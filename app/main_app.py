"""
Main Streamlit application for the Automated Insight Engine.
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from typing import Optional

from app.data_loader import load_csv, infer_schema, SchemaSummary
from app.analysis_engine import compute_basic_metrics
from app.chart_builder import build_overview_charts
from app.insight_generator import generate_narrative_insights
from app.report_builder import build_ppt_report
from app.config import REPORT_TYPES, DEFAULT_REPORT_TYPE


def main():
    """Main application entry point."""
    
    # Page configuration
    st.set_page_config(
        page_title="Automated Insight Engine",
        page_icon="📊",
        layout="wide"
    )
    
    # Title and description
    st.title("📊 Automated Insight Engine")
    st.markdown("""
    This is a prototype for automatically generating data-driven performance reports.
    Upload your data, configure your report preferences, and let the engine do the rest.
    """)
    
    # Sidebar configuration
    st.sidebar.header("⚙️ Configuration")
    
    report_type = st.sidebar.selectbox(
        "Report Type",
        options=REPORT_TYPES,
        index=REPORT_TYPES.index(DEFAULT_REPORT_TYPE)
    )
    
    experimental_features = st.sidebar.checkbox(
        "Include experimental features (beta)",
        value=False
    )
    
    st.sidebar.markdown("---")
    st.sidebar.info(f"**Selected Report:** {report_type}")
    
    # Initialize variables
    df = None
    schema: Optional[SchemaSummary] = None
    metrics = None
    charts = {}
    
    # Main content area
    st.header("Step 1: Upload your data")
    
    uploaded_file = st.file_uploader(
        "Upload performance data",
        type=["csv"],
        help="Upload a CSV file containing your performance data"
    )
    
    if uploaded_file is not None:
        try:
            # Load the CSV file
            df = load_csv(uploaded_file)
            
            # Infer schema from the DataFrame
            schema = infer_schema(df)
            
            # Success message
            st.success(f"✅ Successfully loaded: **{uploaded_file.name}**")
            
            # Display first 5 rows
            st.subheader("Data Preview")
            st.dataframe(df.head(), use_container_width=True)
            
            # Basic information using schema
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Number of Rows", f"{schema.row_count:,}")
            with col2:
                st.metric("Number of Columns", schema.column_count)
            
            # Display schema information
            st.subheader("Schema Summary")
            
            if schema.date_columns:
                st.info(f"🗓️ **Date columns:** {', '.join(schema.date_columns)}")
            
            if schema.numeric_columns:
                st.info(f"🔢 **Numeric columns:** {', '.join(schema.numeric_columns)}")
            
            if schema.categorical_columns:
                st.info(f"📊 **Categorical columns:** {', '.join(schema.categorical_columns)}")
            
            if schema.boolean_columns:
                st.info(f"✅ **Boolean columns:** {', '.join(schema.boolean_columns)}")
            
            # Compute metrics
            st.markdown("---")
            st.header("Step 2: Analyze metrics")
            
            with st.spinner("Analyzing your data with AI..."):
                metrics = compute_basic_metrics(df, schema)
                charts = build_overview_charts(df, schema, metrics)
            
            # Display AI analysis results
            if metrics.get('ai_powered'):
                st.success(f"🤖 AI-Powered Analysis | Detected Domain: **{metrics.get('domain', 'Unknown').title()}**")
            else:
                st.info("📊 Heuristic Analysis (AI unavailable)")
            
            if metrics.get('data_summary'):
                st.markdown(f"*{metrics['data_summary']}*")
            
            # Display column mapping
            column_mapping = metrics.get('column_mapping', {})
            if column_mapping:
                st.subheader("Intelligent Column Mapping")
                
                # Group columns by role
                role_display = {
                    "volume_metric": "📊 Volume Metrics",
                    "cost_metric": "💰 Cost Metrics",
                    "revenue_metric": "💵 Revenue Metrics",
                    "profit_metric": "📈 Profit Metrics",
                    "conversion_metric": "🎯 Conversion Metrics",
                    "dimension": "🏷️ Dimensions",
                    "time_dimension": "📅 Time Dimensions",
                    "other_metric": "📉 Other Metrics"
                }
                
                mapping_text = []
                for role, display_name in role_display.items():
                    cols = column_mapping.get(role, [])
                    if cols:
                        cols_formatted = ", ".join([f"`{col}`" for col in cols])
                        mapping_text.append(f"{display_name}: {cols_formatted}")
                
                if mapping_text:
                    for text in mapping_text:
                        st.markdown(f"- {text}")
                else:
                    st.warning("⚠️ No metrics detected in this dataset")
            
            # Display base metrics dynamically
            base_metrics = metrics.get('base_metrics', {})
            if base_metrics:
                st.subheader("Base Metrics")
                
                # Create columns dynamically based on available metrics
                metric_items = [(k, v) for k, v in base_metrics.items() 
                               if isinstance(v, (int, float)) and v > 0]
                if metric_items:
                    num_cols = min(5, len(metric_items))
                    cols = st.columns(num_cols)
                    
                    for idx, (key, value) in enumerate(metric_items[:num_cols]):
                        with cols[idx]:
                            try:
                                # Format the metric name
                                display_name = key.replace('_total', '').replace('_', ' ').title()
                                
                                # Format the value
                                if 'revenue' in key.lower() or 'cost' in key.lower() or 'profit' in key.lower() or 'sales' in key.lower():
                                    st.metric(display_name, f"${float(value):,.2f}")
                                else:
                                    st.metric(display_name, f"{float(value):,.0f}")
                            except (ValueError, TypeError):
                                # Fallback for non-numeric values
                                st.metric(display_name, str(value))
            
            # Display derived KPIs
            derived_metrics = metrics.get('derived_metrics', {})
            if derived_metrics:
                # Filter out unit keys
                kpi_items = [(k, v) for k, v in derived_metrics.items() if not k.endswith('_unit') and isinstance(v, (int, float))]
                
                if kpi_items:
                    st.subheader("Derived KPIs")
                    kpi_cols = st.columns(min(5, len(kpi_items)))
                    
                    for idx, (key, value) in enumerate(kpi_items):
                        with kpi_cols[idx]:
                            try:
                                display_name = key.replace('_', ' ').title()
                                unit = derived_metrics.get(f"{key}_unit", "")
                                
                                if unit == "%":
                                    st.metric(display_name, f"{float(value):.2f}%")
                                elif unit == "$":
                                    st.metric(display_name, f"${float(value):.2f}")
                                else:
                                    st.metric(display_name, f"{float(value):.2f}")
                            except (ValueError, TypeError):
                                # Fallback for non-numeric values
                                st.metric(display_name, str(value))
            
            # Display suggested KPIs from AI
            suggested_kpis = metrics.get('suggested_kpis', [])
            if suggested_kpis:
                with st.expander("💡 AI-Suggested KPIs", expanded=False):
                    for kpi in suggested_kpis:
                        st.markdown(f"**{kpi.get('name', 'Unknown')}**")
                        st.markdown(f"- *Formula:* {kpi.get('formula', 'N/A')}")
                        st.markdown(f"- *Description:* {kpi.get('description', 'N/A')}")
                        st.markdown("")
            
            # Step 3: Export report (insights auto-generated)
            st.markdown("---")
            st.header("Step 3: Export PowerPoint Report")
            
            st.markdown(
                "📊 Generate a professional PowerPoint presentation with:\n"
                "- **Summary metrics** and KPIs\n"
                "- **Visual charts** and graphs\n"
                "- **AI-generated insights** and recommendations\n\n"
                "Click below to create your report!"
            )
            
            if st.button("📥 Generate PowerPoint Report", type="primary"):
                with st.spinner("🤖 Generating AI insights and building your report..."):
                    try:
                        # Auto-generate insights for the report
                        insights_text = generate_narrative_insights(
                            metrics=metrics,
                            report_type=report_type,
                        )
                        
                        # Build the PPT with insights and charts
                        pptx_bytes = build_ppt_report(
                            metrics=metrics,
                            charts=charts,
                            insights_text=insights_text,
                            report_type=report_type,
                        )
                        
                        # Store in session state
                        st.session_state["pptx_bytes"] = pptx_bytes
                        st.session_state["insights_text"] = insights_text
                        
                        st.success("✅ Report generated successfully!")
                        
                    except ValueError as ve:
                        st.error(f"⚠️ Configuration Error: {str(ve)}")
                        st.info(
                            "💡 **Tip:** Make sure you have set your OPENAI_API_KEY in a .env file "
                            "in the project root directory."
                        )
                    except Exception as e:
                        st.error(f"❌ Error generating report: {str(e)}")
            
            pptx_data = st.session_state.get("pptx_bytes")
            
            if pptx_data:
                st.success("Report is ready! Click below to download.")
                st.download_button(
                    label="⬇️ Download report (.pptx)",
                    data=pptx_data,
                    file_name="automated_insight_report.pptx",
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                )
            else:
                st.info("Generate the PowerPoint report to enable downloading.")
            
        except Exception as e:
            st.error(f"❌ Error loading file: {str(e)}")
    else:
        st.info("👆 Please upload a CSV file to get started")
        
        # Show placeholders when no file is uploaded
        st.markdown("---")
        st.header("Step 2: Analyze metrics")
        st.info("Upload data to see computed KPIs.")
        
        st.markdown("---")
        st.header("Step 3: Export PowerPoint Report")
        st.info("📤 Complete Steps 1-2 to generate your professional report.")


if __name__ == "__main__":
    main()
