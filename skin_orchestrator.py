#!/usr/bin/env python3
"""
SKIM Platform - Multi-Agent Development Orchestrator
Based on the master blueprint from our friend.

Run: python3 skin_orchestrator.py --feature "Left Dossier Rail"
"""

import os
import json
import re
from pathlib import Path
from typing import TypedDict, Dict, List, Any
from langchain_community.llms import Ollama
from langgraph.graph import StateGraph, END

# ============================================================
# STEP 1: DEFINE THE STATE (Shared across all agents)
# ============================================================

class WorkspaceState(TypedDict):
    """Data structure passed between DeepSeek, Qwen, and Llama"""
    
    # Input
    feature_description: str     # "Left Dossier Rail", "Energy Yield Assessment", etc.
    spec_context: str            # Relevant text from PDF spec
    
    # Architect output (DeepSeek R1)
    architecture_json: Dict[str, Any]  # File paths, component tree, state variables
    
    # Coder output (Qwen 2.5)
    generated_code_files: Dict[str, str]  # { "src/components/DossierRail.jsx": "code..." }
    
    # QA output (Llama 3.1)
    test_suite_code: str         # Playwright test script
    test_status: str             # "PENDING", "PASSED", "FAILED"
    test_output: str             # Console output from test run
    feedback: str                # Error logs for retry loop
    
    # Control
    iteration: int
    max_iterations: int

# ============================================================
# STEP 2: INITIALIZE LOCAL OLLAMA MODELS
# ============================================================

# Performance tuning per friend's recommendation
# DeepSeek R1: smaller context (architecture JSON only)
architect_llm = Ollama(
    base_url="http://localhost:11434",
    model="deepseek-r1:7b",
    num_ctx=8192,        # 8K context - enough for architecture
    temperature=0.3
)

# Qwen 2.5: large context for full file generation
coder_llm = Ollama(
    base_url="http://localhost:11434",
    model="qwen2.5:7b",
    num_ctx=16384,       # 16K context - full component code
    temperature=0.2
)

# Llama 3.1: test generation
qa_llm = Ollama(
    base_url="http://localhost:11434",
    model="llama3.1:8b",
    num_ctx=8192,
    temperature=0.2
)

# ============================================================
# STEP 3: NODE 1 - ARCHITECT (DeepSeek R1)
# ============================================================

def architect_node(state: WorkspaceState) -> Dict[str, Any]:
    """
    DeepSeek R1: Parses spec, outputs JSON blueprint.
    This is the "Systems Architect" role.
    """
    
    print("🏗️ [Architect] DeepSeek R1 designing component structure...")
    
    prompt = f"""You are the Lead Systems Architect for SKIM Platform.

Target Feature: {state['feature_description']}

Spec Context: {state['spec_context']}

Generate a JSON blueprint with:
1. component_name: string
2. file_tree: list of file paths to create (e.g., "src/components/DossierRail.jsx", "src/styles/dossier.css")
3. state_variables: object describing React state (isOpen, activeSection, userRole, etc.)
4. props: list of component props
5. floating_ui_requirements: which middleware to use (offset, flip, shift, autoUpdate)
6. glass_styling: backdrop blur, background color, border radius

Return ONLY valid JSON, no explanation.
"""
    
    response = architect_llm.invoke(prompt)
    
    # Clean response (remove markdown code blocks if present)
    clean_response = re.sub(r'```json\s*|```\s*', '', response).strip()
    
    try:
        architecture = json.loads(clean_response)
        print(f"   ✅ Blueprint: {architecture.get('component_name', 'Unknown')}")
        print(f"   📁 Files to create: {len(architecture.get('file_tree', []))}")
        return {"architecture_json": architecture}
    except json.JSONDecodeError as e:
        print(f"   ⚠️ JSON parse error, using raw response")
        return {"architecture_json": {"raw": response, "error": str(e)}}

# ============================================================
# STEP 4: NODE 2 - CODER (Qwen 2.5)
# ============================================================

def coder_node(state: WorkspaceState) -> Dict[str, Any]:
    """
    Qwen 2.5: Writes actual React code to filesystem.
    This is the "Front-end Engineer" role.
    """
    
    print("💻 [Coder] Qwen 2.5 writing code...")
    
    blueprint = json.dumps(state['architecture_json'], indent=2)
    
    prompt = f"""You are an expert Front-end Engineer for SKIM Platform.

Implement the following architecture blueprint:

{blueprint}

SPATIAL UI REQUIREMENTS (from spec):
- Keep the map visible in the background at all times
- Use semi-transparent layers with backdrop-filter: blur(12px)
- Background: rgba(20, 25, 40, 0.85)
- Border radius: 16px
- Border: 1px solid rgba(255, 255, 255, 0.1)

FLOATING UI REQUIREMENTS:
- Use @floating-ui/react
- Implement with useFloating hook
- Include middleware: offset, flip, shift, autoUpdate

Output each file with this format:
--- START FILE: src/components/ComponentName.jsx ---
[React component code]
--- END FILE ---

--- START FILE: src/styles/component.module.css ---
[CSS module code]
--- END FILE ---

Generate production-ready, accessible code with proper ARIA labels.
"""
    
    response = coder_llm.invoke(prompt)
    
    # Parse multi-file response
    files = {}
    pattern = r'--- START FILE: (.+?) ---\n(.*?)--- END FILE ---'
    matches = re.findall(pattern, response, re.DOTALL)
    
    for filepath, content in matches:
        files[filepath.strip()] = content.strip()
        print(f"   ✅ Parsed: {filepath.strip()}")
    
    if not files:
        # Fallback: treat entire response as single file
        files["src/components/GeneratedComponent.jsx"] = response
        print(f"   ⚠️ No file markers found, using single file")
    
    return {"generated_code_files": files}

# ============================================================
# STEP 5: NODE 3 - QA ENGINEER (Llama 3.1)
# ============================================================

def qa_node(state: WorkspaceState) -> Dict[str, Any]:
    """
    Llama 3.1: Generates Playwright end-to-end tests.
    This is the "Quality Assurance Engineer" role.
    """
    
    print("🧪 [QA] Llama 3.1 generating tests...")
    
    # Collect code context for test generation
    code_context = ""
    for path, content in state['generated_code_files'].items():
        # Truncate long files for context window
        truncated = content[:3000] if len(content) > 3000 else content
        code_context += f"\n--- FILE: {path} ---\n{truncated}\n"
    
    prompt = f"""You are a QA Automation Engineer for SKIM Platform.

Write a Playwright end-to-end test script for this component:

{code_context}

TEST REQUIREMENTS (from spec):
- Click-through tests for every interactive element
- Role-switch tests (Viewer, Engineer, Approver, DFI)
- Visual regression test for glass panel states
- Keyboard navigation (ESC closes, Tab moves focus)
- Responsive test at 1280px and 1920px

Output ONLY executable JavaScript code for Playwright.
Include:
- test.beforeEach() for setup
- Individual test() for each requirement
- screenshot capture on failure
- assertions for UI state changes

Do not include explanations, only code.
"""
    
    test_code = qa_llm.invoke(prompt)
    
    print(f"   ✅ Test code generated ({len(test_code)} chars)")
    
    return {
        "test_suite_code": test_code,
        "test_status": "PENDING"
    }

# ============================================================
# STEP 6: EXECUTION ROUTER (Conditional branching)
# ============================================================

def execution_router(state: WorkspaceState) -> str:
    """
    Determine next step based on test status.
    If tests pass → deploy (END)
    If tests fail → loop back to coder with feedback
    """
    
    if state["test_status"] == "PASSED":
        print("   ✅ Tests passed! Moving to deployment.")
        return "deploy"
    elif state["iteration"] >= state.get("max_iterations", 3):
        print(f"   ⚠️ Max iterations reached, stopping.")
        return "deploy"
    else:
        print(f"   🔄 Tests failed. Looping back to coder (iteration {state['iteration'] + 1})")
        return "patch"

# ============================================================
# STEP 7: BUILD THE LANGGRAPH WORKFLOW
# ============================================================

def build_orchestrator():
    """Compile the multi-agent graph"""
    
    workflow = StateGraph(WorkspaceState)
    
    # Add nodes
    workflow.add_node("architect", architect_node)
    workflow.add_node("coder", coder_node)
    workflow.add_node("qa", qa_node)
    
    # Set linear sequence
    workflow.set_entry_point("architect")
    workflow.add_edge("architect", "coder")
    workflow.add_edge("coder", "qa")
    
    # Conditional routing
    workflow.add_conditional_edges(
        "qa",
        execution_router,
        {
            "deploy": END,
            "patch": "coder"   # Loop back to coder for fixes
        }
    )
    
    return workflow.compile()

# ============================================================
# STEP 8: FILE WRITER (Persist generated code to disk)
# ============================================================

def write_files_to_disk(files: Dict[str, str], base_path: Path) -> List[str]:
    """Write generated code files to WSL filesystem"""
    
    written = []
    for filepath, content in files.items():
        full_path = base_path / filepath
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content)
        written.append(str(full_path))
        print(f"   📁 Wrote: {full_path}")
    
    return written

# ============================================================
# STEP 9: MAIN EXECUTION
# ============================================================

def main():
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--feature", required=True, help="Feature to generate (e.g., 'Left Dossier Rail')")
    parser.add_argument("--context", help="Optional spec context from PDF")
    parser.add_argument("--output", default="/mnt/c/Users/moust/Documents/skin/platform", help="Output directory")
    args = parser.parse_args()
    
    print("=" * 70)
    print("🤖 SKIM Multi-Agent Orchestrator")
    print("   DeepSeek R1 (Architect) → Qwen 2.5 (Coder) → Llama 3.1 (QA)")
    print("=" * 70)
    print(f"📝 Feature: {args.feature}")
    print(f"📁 Output: {args.output}")
    print("=" * 70)
    
    # Default spec context if not provided
    spec_context = args.context or """
    The Technical Studies Module has 10 sections:
    - Section 00: Project Basis & Assumptions
    - Section 01: Feasibility Study
    - Section 02: Energy Yield Assessment
    - Section 03: BESS Design
    - Section 04: Electrical Design
    - Section 05: Grid & Interconnection
    - Section 06: Civil, Layout & Site Studies
    - Section 07: Operations & Maintenance
    - Section 08: Investment Case & Risk
    - Section 09: Reviews, Approvals & Dossier Export
    
    Spatial UI: glass morphism, map visible behind panels, floating elements with collision detection.
    """
    
    # Initialize state
    initial_state: WorkspaceState = {
        "feature_description": args.feature,
        "spec_context": spec_context,
        "architecture_json": {},
        "generated_code_files": {},
        "test_suite_code": "",
        "test_status": "PENDING",
        "test_output": "",
        "feedback": "",
        "iteration": 0,
        "max_iterations": 3
    }
    
    # Build and run pipeline
    app = build_orchestrator()
    final_state = app.invoke(initial_state)
    
    # Write generated files to disk
    print("\n" + "=" * 70)
    print("📁 Writing generated files to disk...")
    print("=" * 70)
    
    base_path = Path(args.output)
    written_files = write_files_to_disk(final_state["generated_code_files"], base_path)
    
    # Write test file
    if final_state["test_suite_code"]:
        test_path = base_path / "tests/e2e" / f"{args.feature.lower().replace(' ', '_')}.spec.js"
        test_path.parent.mkdir(parents=True, exist_ok=True)
        test_path.write_text(final_state["test_suite_code"])
        written_files.append(str(test_path))
        print(f"   📁 Wrote test: {test_path}")
    
    print("\n" + "=" * 70)
    print("✅ ORCHESTRATION COMPLETE")
    print("=" * 70)
    print(f"📊 Files generated: {len(written_files)}")
    print(f"🔄 Iterations: {final_state['iteration']}")
    print(f"📁 Output directory: {base_path}")
    
    for f in written_files:
        print(f"   - {f}")

if __name__ == "__main__":
    main()
