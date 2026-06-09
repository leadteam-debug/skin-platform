# SKIN Platform Makefile

.PHONY: help validate test fix clean

help:
	@echo "SKIN Platform Commands:"
	@echo "  make validate  - Check schema consistency"
	@echo "  make test      - Run all tests"
	@echo "  make fix       - Auto-fix common issues"
	@echo "  make clean     - Remove cache files"

validate:
	@echo "🔍 Validating schema consistency..."
	@python3 scripts/validate_schema.py

test:
	@echo "🧪 Running tests..."
	@python3 -m pytest tests/test_schema_consistency.py -v

fix:
	@echo "🔧 Running auto-fixes..."
	@python3 -m black assumptions/ weather/ finance/ 2>/dev/null || true
	@echo "✅ Fixes applied (if any)"

clean:
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@rm -rf .pytest_cache .coverage
	@echo "✅ Cleaned cache files"

# Run before any commit
pre-commit: validate test
	@echo "✅ All checks passed - ready to commit"
