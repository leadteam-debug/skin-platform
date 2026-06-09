#!/bin/bash
# TRACK CHANGE SCRIPT - Enforces the operating rule manually

echo "========================================="
echo "📝 SKIN CHANGE TRACKER"
echo "========================================="
echo ""
echo "This script enforces:"
echo "  Code → Contract → Evidence → Changelog"
echo ""

# Ask what changed
echo "What type of change? (Select number)"
echo "1) Code change (Python, config, tests)"
echo "2) Contract change (API, schema, interface)"
echo "3) Evidence change (test results, benchmarks)"
echo "4) Documentation only"
read -p "Choice: " CHANGE_TYPE

case $CHANGE_TYPE in
    1)
        echo ""
        echo "📦 Code change detected."
        echo "❓ Does this change affect behavior? (y/n)"
        read -p "> " AFFECTS_BEHAVIOR
        
        if [ "$AFFECTS_BEHAVIOR" = "y" ]; then
            echo ""
            echo "⚠️  According to operating rule:"
            echo "   Code change affecting behavior → MUST update contract"
            echo ""
            echo "Which contract needs updating?"
            echo "  1) assumptions.md"
            echo "  2) resolution.md"
            echo "  3) simulation.md"
            read -p "Choice: " CONTRACT_CHOICE
            
            case $CONTRACT_CHOICE in
                1) CONTRACT="docs/contracts/assumptions.md";;
                2) CONTRACT="docs/contracts/resolution.md";;
                3) CONTRACT="docs/contracts/simulation.md";;
                *) CONTRACT="docs/contracts/assumptions.md";;
            esac
            
            echo ""
            echo "📝 Opening $CONTRACT for update..."
            echo "   Please update the relevant section."
            echo "   Then run this script again for evidence update."
            read -p "Press Enter to open editor..."
            ${EDITOR:-nano} "$CONTRACT"
            
            echo ""
            echo "✅ Contract updated. Now update evidence."
            echo ""
            
            echo "📊 Opening evidence file..."
            ${EDITOR:-nano} "docs/evidence/index.md"
            
            echo ""
            echo "✅ Evidence updated. Now update changelog."
            echo ""
            
            echo "📋 Opening changelog..."
            ${EDITOR:-nano} "docs/meta/changelog.md"
            
            echo ""
            echo "✅ All changes tracked!"
        fi
        ;;
    
    2)
        echo ""
        echo "📄 Contract change detected."
        echo "⚠️  Rule: contract changes → MUST update evidence"
        echo ""
        read -p "Open evidence file? (y/n): " OPEN_EVIDENCE
        if [ "$OPEN_EVIDENCE" = "y" ]; then
            ${EDITOR:-nano} "docs/evidence/index.md"
        fi
        echo ""
        echo "📋 Update changelog with this contract change..."
        read -p "Open changelog? (y/n): " OPEN_CHANGELOG
        if [ "$OPEN_CHANGELOG" = "y" ]; then
            ${EDITOR:-nano} "docs/meta/changelog.md"
        fi
        ;;
    
    3)
        echo ""
        echo "📊 Evidence change detected."
        echo "⚠️  Rule: evidence changes → MUST update changelog"
        echo ""
        read -p "Open changelog? (y/n): " OPEN_CHANGELOG
        if [ "$OPEN_CHANGELOG" = "y" ]; then
            ${EDITOR:-nano} "docs/meta/changelog.md"
        fi
        ;;
    
    4)
        echo ""
        echo "📝 Documentation only - no rule enforcement needed."
        ;;
esac

echo ""
echo "========================================="
echo "✅ Change tracking complete"
echo "========================================="
