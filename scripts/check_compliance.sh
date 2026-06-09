#!/bin/bash
# COMPLIANCE CHECKER - Verifies the operating rule is followed

echo "========================================="
echo "🔍 SKIN COMPLIANCE CHECKER"
echo "========================================="
echo ""

# Check 1: Are contracts versioned?
echo "📋 Check 1: Contract Versioning"
for contract in docs/contracts/*.md; do
    if [ -f "$contract" ]; then
        VERSION=$(grep "^version:" "$contract" | head -1 | cut -d' ' -f2)
        if [ -n "$VERSION" ]; then
            echo "  ✅ $(basename $contract): version $VERSION"
        else
            echo "  ❌ $(basename $contract): NO VERSION"
        fi
    fi
done

echo ""
echo "🔗 Check 2: Evidence Links"
for doc in docs/contracts/*.md docs/architecture/*.md; do
    if [ -f "$doc" ]; then
        EVIDENCE=$(grep "^evidence_links:" "$doc" | head -1 | cut -d' ' -f2)
        if [ -n "$EVIDENCE" ] && [ -f "$EVIDENCE" ]; then
            echo "  ✅ $(basename $doc): → $EVIDENCE exists"
        elif [ -n "$EVIDENCE" ]; then
            echo "  ⚠️  $(basename $doc): → $EVIDENCE not found"
        else
            echo "  ⚠️  $(basename $doc): no evidence link"
        fi
    fi
done

echo ""
echo "📊 Check 3: Evidence Completeness"
if [ -f "docs/evidence/index.md" ]; then
    HAS_TESTS=$(grep -c "test_" docs/evidence/index.md 2>/dev/null || echo "0")
    HAS_BENCHMARKS=$(grep -c "Performance" docs/evidence/index.md 2>/dev/null || echo "0")
    echo "  ✅ Tests documented: $HAS_TESTS references"
    echo "  ✅ Benchmarks: $HAS_BENCHMARKS sections"
else
    echo "  ❌ No evidence index found"
fi

echo ""
echo "📝 Check 4: Changelog"
if [ -f "docs/meta/changelog.md" ]; then
    ENTRIES=$(grep -c "^## \[" docs/meta/changelog.md 2>/dev/null || echo "0")
    echo "  ✅ Changelog has $ENTRIES version entries"
    LATEST=$(grep "^## \[[0-9]" docs/meta/changelog.md | head -1)
    echo "  📌 Latest: $LATEST"
else
    echo "  ❌ No changelog found"
fi

echo ""
echo "========================================="
echo "✅ Compliance check complete"
echo "========================================="
