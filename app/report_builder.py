"""
PowerPoint report builder for the Automated Insight Engine.

This module takes the computed metrics, charts, and optional AI insights
and produces a ready-to-share PowerPoint (.pptx) binary.
"""

from typing import Dict, Any, Optional, List
from io import BytesIO
import os
import tempfile

import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.util import Inches, Pt


def _figure_to_temp_png(fig: plt.Figure) -> str:
    """
    Save a matplotlib Figure to a temporary PNG file and return the path.

    The caller is responsible for deleting the file when finished.
    """
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
    try:
        fig.savefig(tmp.name, bbox_inches="tight")
    finally:
        tmp.close()
    return tmp.name


def _add_title_slide(prs: Presentation, report_type: str) -> None:
    """
    Add a title slide with the report name and type.
    """
    slide_layout = prs.slide_layouts[0]  # Title slide
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]

    title.text = "Automated Insight Report"
    subtitle.text = f"Report type: {report_type}"


def _add_summary_slide(
    prs: Presentation,
    metrics: Dict[str, Any],
) -> None:
    """
    Add a slide summarizing key totals and KPIs.
    """
    # Extract totals and KPIs from the metrics structure
    impressions_total = metrics.get('impressions_total', 0)
    clicks_total = metrics.get('clicks_total', 0)
    spend_total = metrics.get('spend_total', 0)
    conversions_total = metrics.get('conversions_total', 0)
    revenue_total = metrics.get('revenue_total', 0)
    
    ctr = metrics.get('ctr')
    cpc = metrics.get('cpc')
    cpa = metrics.get('cpa')
    roas = metrics.get('roas')
    conversion_rate = metrics.get('conversion_rate')

    slide_layout = prs.slide_layouts[1]  # Title and content
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    body = slide.placeholders[1]

    title.text = "Performance Summary"

    tf = body.text_frame
    tf.clear()
    tf.word_wrap = True

    def fmt_number(v):
        if v is None or v == 0:
            return "N/A"
        try:
            return f"{float(v):,.0f}"
        except Exception:
            return str(v)

    def fmt_currency(v):
        if v is None or v == 0:
            return "N/A"
        try:
            return f"${float(v):,.2f}"
        except Exception:
            return str(v)

    def fmt_percent(v):
        if v is None:
            return "N/A"
        try:
            return f"{float(v):.2f}%"
        except Exception:
            return str(v)

    # First paragraph
    p = tf.paragraphs[0]
    p.text = "Base Metrics:"
    p.font.bold = True

    # Totals
    bullets = [
        f"Impressions: {fmt_number(impressions_total)}",
        f"Clicks: {fmt_number(clicks_total)}",
        f"Spend: {fmt_currency(spend_total)}",
        f"Conversions: {fmt_number(conversions_total)}",
        f"Revenue: {fmt_currency(revenue_total)}",
    ]
    for text in bullets:
        para = tf.add_paragraph()
        para.text = text
        para.level = 1

    # KPIs section
    para = tf.add_paragraph()
    para.text = "Derived KPIs:"
    para.level = 0
    para.font.bold = True

    kpi_bullets = [
        f"CTR: {fmt_percent(ctr)}" if ctr is not None else None,
        f"CPC: {fmt_currency(cpc)}" if cpc is not None else None,
        f"CPA: {fmt_currency(cpa)}" if cpa is not None else None,
        f"ROAS: {fmt_number(roas)}" if roas is not None else None,
        f"Conversion Rate: {fmt_percent(conversion_rate)}" if conversion_rate is not None else None,
    ]
    for text in kpi_bullets:
        if text is None:
            continue
        para = tf.add_paragraph()
        para.text = text
        para.level = 1


def _add_insights_slide(
    prs: Presentation,
    insights_text: Optional[str],
) -> None:
    """
    Add a slide with AI-generated (or placeholder) insights.
    """
    slide_layout = prs.slide_layouts[1]  # Title and content
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    body = slide.placeholders[1]

    title.text = "AI-Generated Insights"

    tf = body.text_frame
    tf.clear()
    tf.word_wrap = True

    if not insights_text:
        tf.text = (
            "No AI insights were generated for this report. "
            "Generate insights in the application before exporting for a richer summary."
        )
        return

    # Split the AI text into lines and create bullets.
    lines = [line.strip() for line in insights_text.splitlines() if line.strip()]
    if not lines:
        tf.text = insights_text
        return

    # First line as intro text
    tf.text = lines[0]

    # Remaining lines as bullets
    for line in lines[1:]:
        p = tf.add_paragraph()
        p.text = line
        p.level = 1


def _add_charts_slide(
    prs: Presentation,
    charts: Dict[str, plt.Figure],
) -> None:
    """
    Add one or more slides with charts from the provided figures.
    """
    if not charts:
        return

    temp_files: List[str] = []

    try:
        # First slide: performance_over_time (if present)
        if "performance_over_time" in charts:
            fig = charts["performance_over_time"]
            img_path = _figure_to_temp_png(fig)
            temp_files.append(img_path)

            slide_layout = prs.slide_layouts[5]  # Title only
            slide = prs.slides.add_slide(slide_layout)
            title = slide.shapes.title
            title.text = "Performance Over Time"

            left = Inches(1)
            top = Inches(1.5)
            height = Inches(4.5)
            slide.shapes.add_picture(img_path, left, top, height=height)

        # Second slide: top_categories (if present)
        if "top_categories" in charts:
            fig = charts["top_categories"]
            img_path = _figure_to_temp_png(fig)
            temp_files.append(img_path)

            slide_layout = prs.slide_layouts[5]  # Title only
            slide = prs.slides.add_slide(slide_layout)
            title = slide.shapes.title
            title.text = "Top Categories"

            left = Inches(1)
            top = Inches(1.5)
            height = Inches(4.5)
            slide.shapes.add_picture(img_path, left, top, height=height)
    finally:
        # Cleanup temp image files after the presentation is eventually saved.
        for path in temp_files:
            if path and os.path.exists(path):
                try:
                    os.unlink(path)
                except Exception:
                    # Best-effort cleanup
                    pass


def build_ppt_report(
    metrics: Dict[str, Any],
    charts: Dict[str, plt.Figure],
    insights_text: Optional[str],
    report_type: str,
) -> bytes:
    """
    Build a PowerPoint report as a bytes object.

    Parameters
    ----------
    metrics : dict
        Metrics dictionary from compute_basic_metrics.
    charts : dict
        Mapping of chart keys to matplotlib Figure objects.
    insights_text : str or None
        AI-generated narrative insights (optional).
    report_type : str
        Selected report type (e.g., 'Performance Overview').

    Returns
    -------
    bytes
        The binary content of the generated .pptx file.
    """
    prs = Presentation()

    _add_title_slide(prs, report_type=report_type)
    _add_summary_slide(prs, metrics=metrics)
    _add_insights_slide(prs, insights_text=insights_text)
    _add_charts_slide(prs, charts=charts)

    buffer = BytesIO()
    prs.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()
