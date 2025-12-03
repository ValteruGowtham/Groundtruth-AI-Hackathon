"""
Central configuration for the Automated Insight Engine.
"""

# Available report types for the UI
REPORT_TYPES = [
    "Performance Overview",
    "Channel Breakdown",
    "Experiment Summary",
]

# Default report type
DEFAULT_REPORT_TYPE = "Performance Overview"

# OpenAI configuration for narrative insight generation
# The model name can be adjusted depending on availability and cost.
OPENAI_MODEL_INSIGHTS = "gpt-4o-mini"

# Upper bound on tokens for insight generation.
INSIGHT_MAX_TOKENS = 700

# System prompt for the insight generator.
INSIGHT_SYSTEM_PROMPT = (
    "You are an expert marketing and analytics strategist. "
    "Given structured performance metrics for digital campaigns, you produce a clear, "
    "concise, and insight-focused narrative. You explain what happened, why it likely "
    "happened (hypotheses), and what actions should be taken next. "
    "Write for a non-technical marketing manager.\n\n"
    "Always be honest about data limitations, and never invent numbers that are not present. "
    "If a metric is missing (None), simply state that the data is not available."
)
