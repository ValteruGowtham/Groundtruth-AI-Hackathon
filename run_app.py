#!/usr/bin/env python3
"""
Launcher script for the Automated Insight Engine Streamlit app.

This script ensures the app is run from the correct directory and with
proper Python path configuration.

Usage:
    python run_app.py
"""

import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Change to project directory
os.chdir(project_root)

# Import and run streamlit
if __name__ == "__main__":
    import streamlit.web.cli as stcli
    
    # Path to the main app file
    app_path = project_root / "app" / "main_app.py"
    
    sys.argv = [
        "streamlit",
        "run",
        str(app_path),
        "--server.port=8501",
        "--server.headless=true"
    ]
    
    sys.exit(stcli.main())
