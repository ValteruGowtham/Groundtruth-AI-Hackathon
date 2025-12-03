"""
Code quality verification script for Automated Insight Engine.

This script performs basic validation checks on the codebase.

Usage:
    python verify_code.py
"""

import sys
import os
from pathlib import Path
import importlib.util

def check_file_imports(file_path):
    """Check if a Python file can be imported without errors."""
    try:
        spec = importlib.util.spec_from_file_location("module", file_path)
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module
            spec.loader.exec_module(module)
            return True, None
    except Exception as e:
        return False, str(e)
    return False, "Unknown error"

def check_security_issues():
    """Check for common security issues."""
    issues = []
    
    # Check .env.example for real API keys
    env_example = Path(__file__).parent / ".env.example"
    if env_example.exists():
        content = env_example.read_text()
        if "sk-" in content or "key_" in content:
            if "your_openai_api_key_here" not in content:
                issues.append("⚠️  .env.example may contain a real API key")
    
    # Check if .env is in .gitignore
    gitignore = Path(__file__).parent / ".gitignore"
    if gitignore.exists():
        content = gitignore.read_text()
        if ".env" not in content:
            issues.append("⚠️  .env not found in .gitignore")
    
    return issues

def main():
    """Run all verification checks."""
    print("🔍 Running code quality checks...\n")
    
    project_root = Path(__file__).parent
    app_dir = project_root / "app"
    
    # Add project to path
    sys.path.insert(0, str(project_root))
    
    all_passed = True
    
    # Check Python files
    print("📝 Checking Python modules...")
    python_files = list(app_dir.glob("*.py"))
    
    for py_file in python_files:
        if py_file.name == "__init__.py":
            continue
            
        success, error = check_file_imports(py_file)
        if success:
            print(f"  ✅ {py_file.name}")
        else:
            print(f"  ❌ {py_file.name}: {error}")
            all_passed = False
    
    # Check security issues
    print("\n🔒 Checking security...")
    security_issues = check_security_issues()
    if not security_issues:
        print("  ✅ No security issues found")
    else:
        for issue in security_issues:
            print(f"  {issue}")
            all_passed = False
    
    # Check required files
    print("\n📄 Checking required files...")
    required_files = [
        "requirements.txt",
        ".env.example",
        ".gitignore",
        "README.md",
        "app/__init__.py",
        "app/main_app.py",
        "app/config.py",
        "app/data_loader.py",
        "app/analysis_engine.py",
        "app/chart_builder.py",
        "app/insight_generator.py",
        "app/report_builder.py",
    ]
    
    for file_name in required_files:
        file_path = project_root / file_name
        if file_path.exists():
            print(f"  ✅ {file_name}")
        else:
            print(f"  ❌ {file_name} - Missing")
            all_passed = False
    
    # Summary
    print("\n" + "="*50)
    if all_passed:
        print("✨ All checks passed!")
        return 0
    else:
        print("❌ Some checks failed. Please review the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
