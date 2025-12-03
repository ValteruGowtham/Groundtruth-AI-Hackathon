# Changelog

All notable changes to the Automated Insight Engine project will be documented in this file.

## [1.0.0] - 2025-12-03

### Added
- Initial release of Automated Insight Engine
- CSV data upload and schema inference
- Automatic KPI computation (CTR, CPC, CPA, ROAS, Conversion Rate)
- AI-powered narrative insights using OpenAI GPT-4o-mini
- PowerPoint report generation with charts and insights
- Interactive Streamlit web interface
- Comprehensive project documentation

### Security
- Fixed critical security issue: Removed exposed API key from .env.example
- Added .env to .gitignore to prevent accidental commits of sensitive data

### Changed
- Updated imports to use absolute imports from app package
- Added matplotlib figure cleanup to prevent memory leaks
- Removed unused `compute_trends()` stub function

### Technical Improvements
- Enhanced code modularity with proper package structure
- Improved error handling across all modules
- Added session state management for multi-step workflows
- Implemented heuristic column matching for flexible CSV processing
