# Quick Reference Guide

## 🚀 Common Commands

### Running the Application
```bash
# Method 1: Direct Streamlit
streamlit run app/main_app.py

# Method 2: Launcher Script (Recommended)
python run_app.py
```

### Verification & Testing
```bash
# Check code quality
python verify_code.py

# Check for Python syntax errors
python -m py_compile app/*.py
```

### Environment Setup
```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.\.venv\Scripts\Activate.ps1

# Activate (macOS/Linux)
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure API key
cp .env.example .env
# Then edit .env with your actual key
```

### Git Operations
```bash
# Check status
git status

# Stage changes
git add .

# Commit
git commit -m "Your message"

# Push to remote
git push origin master
```

## 📝 File Purposes

| File | Purpose |
|------|---------|
| `app/main_app.py` | Main Streamlit UI and workflow orchestration |
| `app/data_loader.py` | CSV loading and schema detection |
| `app/analysis_engine.py` | KPI calculations (CTR, CPC, CPA, etc.) |
| `app/chart_builder.py` | Matplotlib chart generation |
| `app/insight_generator.py` | OpenAI API integration for AI insights |
| `app/report_builder.py` | PowerPoint presentation creation |
| `app/config.py` | Central configuration (models, prompts) |
| `run_app.py` | Convenience launcher script |
| `verify_code.py` | Code quality verification tool |
| `.env` | Your API keys (NEVER commit this!) |
| `.env.example` | Template for environment setup |

## 🔑 Key Configuration

### OpenAI Settings (`app/config.py`)
```python
OPENAI_MODEL_INSIGHTS = "gpt-4o-mini"  # Model for insights
INSIGHT_MAX_TOKENS = 700               # Max response length
```

### Report Types
- Performance Overview (default)
- Channel Breakdown
- Experiment Summary

## 📊 Data Requirements

### Expected CSV Columns (case-insensitive matching)
- **Impressions**: impressions, imps, impression, views
- **Clicks**: clicks, click
- **Spend**: spend, cost, costs, amount
- **Conversions**: conversions, conversion, conv, leads
- **Revenue**: revenue, sales, income
- **Date** (optional): date, time, timestamp columns
- **Categories** (optional): campaign, channel, source, etc.

### Computed KPIs
1. **CTR** (Click-Through Rate) = (Clicks / Impressions) × 100
2. **CPC** (Cost Per Click) = Spend / Clicks
3. **CPA** (Cost Per Acquisition) = Spend / Conversions
4. **ROAS** (Return on Ad Spend) = Revenue / Spend
5. **Conversion Rate** = (Conversions / Clicks) × 100

## 🐛 Troubleshooting

### "Module not found" error
```bash
# Make sure you're in the project directory
cd automated-insight-engine

# Run from project root
python run_app.py
```

### "OPENAI_API_KEY not found"
```bash
# Check if .env exists
ls .env

# If not, copy from example
cp .env.example .env

# Edit .env and add your key
# OPENAI_API_KEY=sk-...
```

### Charts not displaying
- Ensure matplotlib is installed: `pip install matplotlib==3.10.7`
- Check if date/category columns exist in your CSV
- Verify data types are correct (numeric for metrics)

### Memory issues with large CSVs
- Close browser tabs when not in use
- Restart the Streamlit app
- Charts are now properly cleaned up (plt.close)

## 🔒 Security Checklist

- [ ] `.env` file is in `.gitignore`
- [ ] Never commit `.env` to git
- [ ] `.env.example` only has placeholders
- [ ] API keys are not hard-coded in Python files
- [ ] Run `verify_code.py` before committing

## 📦 Dependency Versions

| Package | Version | Purpose |
|---------|---------|---------|
| streamlit | 1.51.0 | Web UI framework |
| pandas | 2.3.3 | Data processing |
| matplotlib | 3.10.7 | Charting |
| python-pptx | 1.0.2 | PowerPoint export |
| openai | 2.8.1 | AI insights |
| python-dotenv | 1.2.1 | Environment config |

## 💡 Tips & Tricks

1. **Sample Data**: Test with marketing campaign CSVs from Google Ads, Facebook Ads, etc.
2. **Custom Reports**: Modify `REPORT_TYPES` in `config.py` for your use case
3. **Prompt Tuning**: Edit `INSIGHT_SYSTEM_PROMPT` in `config.py` to change AI behavior
4. **Export Format**: PowerPoint files work in MS Office, Google Slides, LibreOffice
5. **Session State**: AI insights persist across reruns - no need to regenerate

## 📚 Additional Resources

- [Streamlit Documentation](https://docs.streamlit.io)
- [OpenAI API Reference](https://platform.openai.com/docs)
- [Pandas User Guide](https://pandas.pydata.org/docs/user_guide/index.html)
- [Matplotlib Tutorials](https://matplotlib.org/stable/tutorials/index.html)
- [python-pptx Documentation](https://python-pptx.readthedocs.io)

---

**Need Help?** Check `CODE_REVIEW.md` for detailed technical information.
