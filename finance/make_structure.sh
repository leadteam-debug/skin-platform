#!/bin/bash

# 1. Define the target path
TARGET_PATH="/mnt/c/Users/moust/Documents/skin/platform/finance"

# 2. Create the base directory (and parent folders if missing) and move into it
mkdir -p "$TARGET_PATH"
cd "$TARGET_PATH" || exit

# 3. Create all subdirectories at once
mkdir -p models structures unconventional outputs integration schemas tests

# 4. Create root files
touch init.py

# 5. Populate the models directory
touch models/init.py \
      models/cashflow.py \
      models/debt.py \
      models/equity.py \
      models/tax.py \
      models/subsidies.py \
      models/esg.py \
      models/macro.py \
      models/ratios.py

# 6. Populate the structures directory
touch structures/init.py \
      structures/vanilla_project_finance.py \
      structures/blended_finance.py \
      structures/sovereign_ppp.py \
      structures/corporate_finance.py \
      structures/bespoke.py

# 7. Populate the unconventional directory
touch unconventional/init.py \
      unconventional/tax_revenue.py \
      unconventional/foreign_subsidies.py \
      unconventional/labor_capital.py \
      unconventional/environmental.py \
      unconventional/social_impact.py \
      unconventional/sovereign_wealth.py

# 8. Populate the outputs directory
touch outputs/init.py \
      outputs/dashboard_schema.json \
      outputs/summary_reports.py \
      outputs/sensitivity.py

# 9. Populate the integration directory
touch integration/init.py \
      integration/technical_bridge.py \
      integration/assumptions_bridge.py

# 10. Populate the schemas directory
touch schemas/init.py \
      schemas/finance_inputs.py \
      schemas/finance_outputs.py

# 11. Populate the tests directory
touch tests/test_debt_sizing.py \
      tests/test_returns.py \
      tests/test_unconventional.py

echo "🚀 Financial platform structure successfully created at:"
echo "   $TARGET_PATH"
