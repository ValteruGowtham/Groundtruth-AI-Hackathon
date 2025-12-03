# 📊 Automated Insight Engine

> **H-001** | Data Engineering & Analytics Track

## 🎯 The Problem (Real-World Scenario)

Digital marketing teams waste **4–6 hours every week** on manual reporting:

- ✅ Downloading campaign CSVs from ad platforms
- ✅ Creating screenshots of performance trends
- ✅ Writing summaries in PowerPoint
- ✅ Waiting for approvals before emailing stakeholders

### 📉 The Result?

**Critical optimization opportunities discovered days too late** — especially when:
- 🔴 CPC suddenly spikes
- 🔴 CTR plummets overnight
- 🔴 Budget-wasting campaigns run unchecked

### 🚒 The Core Pain Points

| Pain Point | Impact |
|------------|---------|
| **Tedious weekly process** | Analyst morale & productivity decline |
| **Expensive hours wasted** | Time spent formatting instead of strategizing |
| **Slow reporting cycles** | Lost revenue during inefficient campaigns |

---

## 💡 Our Solution

A **self-serve analytics tool** that transforms raw data into executive insights:

```
Upload CSV → AI Analyzes → Generate PPT Report
```

**No manual work. No waiting. Just intelligence.**

---

## 🎬 User Experience (4-Step Flow)

| Step | Action | Outcome |
|------|--------|---------|
| **1️⃣** | Upload CSV file | Schema validated & data preview shown instantly |
| **2️⃣** | Analyze metrics | Trends, KPIs & anomalies auto-detected |
| **3️⃣** | Generate insights | AI evaluates performance & writes narrative |
| **4️⃣** | Export report | Download complete PPT with charts & recommendations |

### 📤 What's in the Final Report?

✨ **Performance Metrics**
- CTR, CPC, CPA, ROAS breakdown
- Top campaigns/channels by efficiency

✨ **Visual Analytics**
- Time-series trend charts
- Category performance bar charts

✨ **AI-Generated Insights**
- Executive summary
- Performance hypotheses
- Actionable recommendations

---

## 🏗️ System Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Upload    │────▶│  Analytics   │────▶│  AI Engine  │
│  CSV File   │     │  KPI Engine  │     │  (GPT-4o)   │
└─────────────┘     └──────────────┘     └─────────────┘
                            │                     │
                            ▼                     ▼
                    ┌──────────────┐     ┌─────────────┐
                    │ Visualization│────▶│  PowerPoint │
                    │  (Matplotlib)│     │   Export    │
                    └──────────────┘     └─────────────┘
```

### 📌 Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Data Ingestion** | Streamlit + Pandas | CSV validation & schema inference |
| **Analytics** | Custom KPI Engine | CTR, CPC, CPA, ROAS computation |
| **AI Insights** | OpenAI GPT-4o-mini | Strategic narrative generation |
| **Visualization** | Matplotlib | Performance charts (line & bar) |
| **Export** | python-pptx | Executive-ready presentations |

### 🛡️ Built-in Safeguards

- ✅ **Schema inference** prevents column mapping errors
- ✅ **LLM guardrails** eliminate hallucinated numbers (metrics-only prompts)
- ✅ **Offline processing** except AI calls (data privacy)
- ✅ **Conditional rendering** handles missing data gracefully

---

## 🚀 Tech Stack

```python
{
    "language": "Python 3.11+",
    "framework": "Streamlit 1.51.0",
    "data": "Pandas 2.3.3",
    "visualization": "Matplotlib 3.10.7",
    "ai": "OpenAI GPT-4o-mini",
    "reporting": "python-pptx 1.0.2",
    "config": "python-dotenv 1.2.1"
}
```

---

## 🧩 Challenges & Solutions

| Challenge | What Happened | Our Solution |
|-----------|---------------|--------------|
| **LLM Hallucination** | AI invented fake percentages | Strict JSON-based prompts + metric validation |
| **Column Detection** | CSVs use different naming conventions | Smart heuristics (`impressions`/`imps`/`imp`) |
| **Chart Reliability** | Missing date/category columns | Conditional chart generation logic |
| **State Management** | Insights lost on Streamlit reruns | Session state persistence |

---

## 📸 Visual Proof

### 🖥️ Application Interface

**Step 1: Data Upload & Schema Detection**
- Automatic column type inference
- Data preview table
- Row/column count metrics

**Step 2: Performance Analytics**
- Detected performance columns
- Base metrics (Impressions, Clicks, Spend, Conversions, Revenue)
- Derived KPIs (CTR, CPC, CPA, ROAS, Conversion Rate)
- Visual overview charts

**Step 3: AI Insights Generation**
- One-click narrative creation
- Context-aware recommendations
- Persistent across sessions

**Step 4: PowerPoint Export**
- Title slide with report type
- Performance summary slide
- AI insights slide
- Chart slides (time-series + categories)

> 📑 *Screenshot examples will be added after demo deployment*

---

## 🏃 Quick Start Guide

### Prerequisites

- Python 3.11 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/automated-insight-engine.git
cd automated-insight-engine

# 2. Create virtual environment
python -m venv .venv

# Windows
.\.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env and add: OPENAI_API_KEY=your_key_here

# 5. Launch the app
streamlit run app/main_app.py

# Or use the launcher script
python run_app.py
```

### 🌐 Access the App

Once running, open your browser to:
- **Local:** `http://localhost:8501`
- **Network:** Check terminal output for network URL

### 🧪 Verify Setup

Run the verification script to check your installation:

```bash
python verify_code.py
```

This validates:
- ✅ All modules import correctly
- ✅ Security best practices (no exposed API keys)
- ✅ Required files present

---

## 📁 Project Structure

```
automated-insight-engine/
├── app/
│   ├── __init__.py
│   ├── main_app.py           # Streamlit UI orchestration
│   ├── data_loader.py         # CSV ingestion & schema inference
│   ├── analysis_engine.py     # KPI computation logic
│   ├── chart_builder.py       # Matplotlib visualization
│   ├── insight_generator.py   # OpenAI integration
│   ├── report_builder.py      # PowerPoint export
│   └── config.py              # Configuration constants
├── .env.example               # Environment template (safe placeholder)
├── .gitignore                 # Git exclusions
├── requirements.txt           # Python dependencies
├── run_app.py                 # Convenience launcher script
├── verify_code.py             # Code quality verification
├── CHANGELOG.md               # Version history
└── README.md                  # This file
```

---

## 🙏 Acknowledgments

- Built for **H-001 Hackathon** (Data Engineering & Analytics Track)
- Powered by **OpenAI GPT-4o-mini** for intelligent insights
- UI framework: **Streamlit** for rapid prototyping
- Visualization: **Matplotlib** for publication-quality charts

---

<div align="center">

**Made with ❤️ for marketing teams who deserve better tools**

[⭐ Star this repo](https://github.com/<your-username>/automated-insight-engine) • [🐛 Report Bug](https://github.com/<your-username>/automated-insight-engine/issues) • [✨ Request Feature](https://github.com/<your-username>/automated-insight-engine/issues)

</div>
