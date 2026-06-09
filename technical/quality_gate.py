#!/usr/bin/env python
"""Quality gate that must pass before any merge"""
import subprocess
import sys

def run_quality_checks():
    """Run all quality checks"""
    checks = [
        ("Running tests", "pytest technical/tests/ -v --tb=short"),
        ("Type checking", "mypy technical/ --ignore-missing-imports"),
        ("Linting", "ruff check technical/"),
        ("Security scan", "bandit -r technical/ -ll"),
        ("Complexity check", "radon cc technical/ -a -nb"),
    ]
    
    all_passed = True
    for name, command in checks:
        print(f"\n🔍 {name}...")
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {name} passed")
        else:
            print(f"❌ {name} failed")
            print(result.stdout)
            print(result.stderr)
            all_passed = False
    
    if all_passed:
        print("\n🎉 All quality checks passed!")
    else:
        print("\n💥 Quality gate failed - fix issues before merging")
        sys.exit(1)

if __name__ == "__main__":
    run_quality_checks()
