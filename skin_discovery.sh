#!/bin/bash
# SKIN AI Environment - Pure Discovery Diagnostic
# No pre-defined expectations - discovers what's actually there
# Run: chmod +x skin_discovery.sh && ./skin_discovery.sh

DISCOVERY_LOG="/tmp/skin_discovery_$(date +%Y%m%d_%H%M%S).txt"

echo "============================================================"
echo "🔍 SKIN AI ENVIRONMENT - PURE DISCOVERY MODE"
echo "   Discovering what exists (not what should exist)"
echo "   Log: $DISCOVERY_LOG"
echo "============================================================"

# Function to log and display
discover() {
    echo "$1" | tee -a "$DISCOVERY_LOG"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
    return $?
}

# Function to safely get version
get_version() {
    if command_exists "$1"; then
        "$1" --version 2>&1 | head -1
    else
        echo "NOT_FOUND"
    fi
}

discover "\n📡 1. DISCOVERING AI INFRASTRUCTURE"
discover "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Discover Ollama
discover "\n🔍 Ollama:"
if command_exists ollama; then
    OLLAMA_VERSION=$(ollama --version 2>&1)
    discover "   EXISTS: $OLLAMA_VERSION"
    
    # Check if running
    if curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
        discover "   RUNNING: Yes (port 11434)"
        
        # Discover available models
        discover "   MODELS:"
        if command_exists ollama; then
            ollama list 2>/dev/null | while read line; do
                if [ -n "$line" ]; then
                    discover "     - $line"
                fi
            done
        fi
    else
        discover "   RUNNING: No (or not responding)"
    fi
else
    discover "   NOT FOUND: Ollama not installed"
fi

# Discover DeepSeek (since you mentioned it)
discover "\n🔍 DeepSeek:"
if command_exists deepseek; then
    DEEPSEEK_VERSION=$(deepseek --version 2>&1 | head -1)
    discover "   EXISTS: $DEEPSEEK_VERSION"
elif pip3 list 2>/dev/null | grep -i deepseek >/dev/null; then
    DEEPSEEK_PIP=$(pip3 list | grep -i deepseek)
    discover "   EXISTS: via pip ($DEEPSEEK_PIP)"
elif python3 -c "import deepseek" 2>/dev/null; then
    discover "   EXISTS: Python module"
else
    discover "   NOT FOUND: DeepSeek not detected"
fi

# Discover any other AI/LLM tools
discover "\n🔍 Other AI Tools Detected:"
for tool in llama gguf transformers torch tensorflow keras langchain chromadb; do
    if command_exists $tool 2>/dev/null; then
        discover "   - $tool: $(which $tool)"
    fi
done

# Check Python AI packages
discover "\n🐍 2. DISCOVERING PYTHON AI PACKAGES"
discover "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if command_exists pip3; then
    discover "\nINSTALLED PACKAGES (AI/ML related):"
    pip3 list 2>/dev/null | grep -iE "ai|llm|lang|torch|tensor|transform|chroma|embed|vector|rag|ollama|deepseek|openai|anthropic|mistral|llama" | while read line; do
        discover "   - $line"
    done
else
    discover "   pip3 not found"
fi

# Discover local models
discover "\n🗄️ 3. DISCOVERING LOCAL MODELS"
discover "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Common model locations
MODEL_PATHS=(
    "$HOME/.ollama/models"
    "$HOME/.cache/huggingface"
    "$HOME/.local/share/gguf"
    "/usr/share/ollama"
    "/opt/ollama"
    "$HOME/Models"
    "$HOME/models"
)

for path in "${MODEL_PATHS[@]}"; do
    if [ -d "$path" ]; then
        SIZE=$(du -sh "$path" 2>/dev/null | cut -f1)
        COUNT=$(find "$path" -type f 2>/dev/null | wc -l)
        discover "   $path: $SIZE ($COUNT files)"
    fi
done

# Discover SKIN platform structure
discover "\n📁 4. DISCOVERING SKIN PLATFORM STRUCTURE"
discover "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

SKIN_BASE="/mnt/c/Users/moust/Documents/skin/platform"

if [ -d "$SKIN_BASE" ]; then
    discover "\nBASE PATH: $SKIN_BASE"
    discover "SIZE: $(du -sh "$SKIN_BASE" 2>/dev/null | cut -f1)"
    
    # Discover key directories
    discover "\nDIRECTORIES:"
    for dir in src data knowledge_base tests docs logs; do
        if [ -d "$SKIN_BASE/$dir" ]; then
            COUNT=$(find "$SKIN_BASE/$dir" -type f 2>/dev/null | wc -l)
            discover "   ✅ $dir/ ($COUNT files)"
        else
            discover "   ❌ $dir/ (not found)"
        fi
    done
    
    # Discover Python modules
    discover "\nPYTHON MODULES (src/skin/):"
    if [ -d "$SKIN_BASE/src/skin" ]; then
        for module in "$SKIN_BASE/src/skin"/*/; do
            if [ -d "$module" ]; then
                MODULE_NAME=$(basename "$module")
                FILE_COUNT=$(find "$module" -name "*.py" 2>/dev/null | wc -l)
                discover "   - $MODULE_NAME ($FILE_COUNT files)"
            fi
        done
    fi
    
    # Discover configuration files
    discover "\nCONFIGURATION FILES:"
    for config in feature_registry.yaml tier_limits.json pricing_page_content.yaml .env docker-compose.yml; do
        if [ -f "$SKIN_BASE/$config" ]; then
            SIZE=$(stat -c%s "$SKIN_BASE/$config" 2>/dev/null || stat -f%z "$SKIN_BASE/$config" 2>/dev/null)
            discover "   ✅ $config ($SIZE bytes)"
        else
            discover "   ❌ $config (not found)"
        fi
    done
else
    discover "   SKIN platform not found at expected path"
    discover "   Looking in current directory: $(pwd)"
fi

# Discover running processes
discover "\n🔄 5. DISCOVERING RUNNING PROCESSES"
discover "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Look for AI-related processes
ps aux 2>/dev/null | grep -iE "ollama|python|node|skin|yamupata|agent" | grep -v grep | while read line; do
    discover "   $line"
done

# Discover network ports
discover "\n🌐 6. DISCOVERING NETWORK PORTS"
discover "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if command_exists netstat; then
    netstat -tlnp 2>/dev/null | grep -E "LISTEN|11434|8000|3000|5000|8080" | while read line; do
        discover "   $line"
    done
elif command_exists ss; then
    ss -tlnp 2>/dev/null | grep -E "LISTEN|11434|8000|3000|5000|8080" | while read line; do
        discover "   $line"
    done
else
    discover "   netstat/ss not found"
fi

# Discover environment variables
discover "\n🔧 7. DISCOVERING RELEVANT ENVIRONMENT VARIABLES"
discover "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

env | grep -iE "skin|yamupata|ollama|deepseek|api|key|model|path" | while read line; do
    # Mask sensitive values
    if echo "$line" | grep -qi "key\|secret\|token\|password"; then
        discover "   ${line%%=*}=[MASKED]"
    else
        discover "   $line"
    fi
done

# Discover knowledge base content
discover "\n📚 8. DISCOVERING KNOWLEDGE BASE CONTENT"
discover "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ -d "$SKIN_BASE/knowledge_base" ]; then
    discover "\nSOURCES (raw/):"
    for type in technical financial legal; do
        if [ -d "$SKIN_BASE/knowledge_base/raw/$type" ]; then
            COUNT=$(find "$SKIN_BASE/knowledge_base/raw/$type" -type f 2>/dev/null | wc -l)
            discover "   $type/: $COUNT files"
            # Show first few files
            find "$SKIN_BASE/knowledge_base/raw/$type" -type f -name "*.pdf" 2>/dev/null | head -3 | while read f; do
                SIZE=$(du -sh "$f" 2>/dev/null | cut -f1)
                discover "     - $(basename "$f") ($SIZE)"
            done
        fi
    done
    
    discover "\nEXTRACTED (structured/):"
    for type in technical financial legal; do
        if [ -d "$SKIN_BASE/knowledge_base/extracted/$type" ]; then
            COUNT=$(find "$SKIN_BASE/knowledge_base/extracted/$type" -name "*.yaml" 2>/dev/null | wc -l)
            discover "   $type/: $COUNT YAML files"
        fi
    done
fi

# Discover what the AI agent can actually do
discover "\n🤖 9. DISCOVERING AGENT CAPABILITIES (if accessible)"
discover "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ -f "$SKIN_BASE/src/skin/developer_agent/architect.py" ]; then
    discover "   ARCHITECT agent exists"
    # Try to import and get capabilities
    python3 -c "
import sys
sys.path.insert(0, '$SKIN_BASE')
try:
    from src.skin.developer_agent.architect import get_architect
    arch = get_architect()
    caps = arch.get_capabilities()
    print(f'   CAPABILITIES: {len(caps)} functions')
    for cap in caps[:5]:
        print(f'     - {cap}')
except Exception as e:
    print(f'   Error: {e}')
" 2>/dev/null
else
    discover "   ARCHITECT agent not found"
fi

# Discover learning loop status
discover "\n🧠 10. DISCOVERING LEARNING LOOP"
discover "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ -d "$SKIN_BASE/data/learning" ]; then
    LESSON_COUNT=$(find "$SKIN_BASE/data/learning/lessons" -name "*.json" 2>/dev/null | wc -l)
    FEEDBACK_COUNT=$(find "$SKIN_BASE/data/learning/feedback" -name "*.json" 2>/dev/null | wc -l)
    LOG_SIZE=$(stat -c%s "$SKIN_BASE/data/learning/learning_log.jsonl" 2>/dev/null || echo "0")
    discover "   Lessons database: $LESSON_COUNT entries"
    discover "   Feedback database: $FEEDBACK_COUNT entries"
    discover "   Learning log size: $LOG_SIZE bytes"
else
    discover "   Learning loop not initialized"
fi

# Discover what's in PATH
discover "\n📂 11. DISCOVERING AI TOOLS IN PATH"
discover "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

for dir in $(echo $PATH | tr ':' ' '); do
    if [ -d "$dir" ]; then
        for tool in ollama deepseek llama gguf python3 node npm docker; do
            if [ -f "$dir/$tool" ]; then
                discover "   $tool: $dir/$tool"
            fi
        done
    fi
done | sort -u

# Final summary
discover "\n" + "="*60
discover "📊 DISCOVERY COMPLETE"
discover "="*60
discover "\nFull log saved to: $DISCOVERY_LOG"
discover "\nTo explore specific areas:"
discover "  - Check Ollama: curl http://localhost:11434/api/tags"
discover "  - List Python: pip3 list | grep -iE 'ai|llm|torch'"
discover "  - Explore SKIN: ls -la $SKIN_BASE/src/skin/"
discover "\nNo assumptions were made. Discovered only what actually exists."
