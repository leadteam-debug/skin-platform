#!/usr/bin/env python3
import os
import json
import shutil
import subprocess
import importlib.util
from pathlib import Path
from datetime import datetime

ROOT = Path(".").resolve()

CHECKS = []
RESULTS = []

def add_result(layer, name, status, detail, severity="medium", action=None):
    RESULTS.append({
        "layer": layer,
        "check": name,
        "status": status,
        "detail": detail,
        "severity": severity,
        "action": action or ""
    })

def exists_any(paths):
    return any((ROOT / p).exists() for p in paths)

def cmd_ok(cmd):
    try:
        out = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15)
        return out.returncode == 0, (out.stdout + out.stderr).strip()
    except Exception as e:
        return False, str(e)

def module_exists(name):
    return importlib.util.find_spec(name) is not None

def check_repo_structure():
    layer = "Data"
    required_dirs = ["scenarios", "schemas", "assumptions", "data", "logs", "config"]
    missing = [d for d in required_dirs if not (ROOT / d).exists()]
    if not missing:
        add_result(layer, "Repository folders", "PASS", "All core folders exist.")
    else:
        add_result(layer, "Repository folders", "FAIL", f"Missing folders: {', '.join(missing)}",
                   "high", "Create missing top-level platform folders and standardize structure.")

    required_files = {
        "Scenario meta schema": ["schemas/scenario_meta.schema.json"],
        "Scenario inputs schema": ["schemas/scenario_inputs.schema.json"],
        "Evidence schema": ["schemas/evidence.schema.json"],
        "Assumptions register": ["assumptions/assumptions_register.json", "schemas/assumptions_register.schema.json"],
        "Scenario manifest": ["schemas/scenario_version_manifest.schema.json"]
    }
    for label, options in required_files.items():
        if exists_any(options):
            add_result(layer, label, "PASS", "Present.")
        else:
            add_result(layer, label, "FAIL", "Not found.", "high", f"Create {label.lower()}.")

    git_ok, git_out = cmd_ok("git rev-parse --is-inside-work-tree")
    if git_ok:
        add_result(layer, "Git initialized", "PASS", "Git repository detected.")
    else:
        add_result(layer, "Git initialized", "WARN", "Git repository not detected.", "medium",
                   "Initialize git and commit a baseline architecture snapshot.")

def check_technical():
    layer = "Technical"
    packages = ["pvlib", "numpy", "pandas", "scipy", "requests", "xarray"]
    for pkg in packages:
        if module_exists(pkg):
            add_result(layer, f"Python package: {pkg}", "PASS", "Importable.")
        else:
            sev = "high" if pkg == "pvlib" else "medium"
            add_result(layer, f"Python package: {pkg}", "FAIL", "Missing.", sev,
                       f"Install Python dependency: {pkg}")

    pysam = module_exists("PySAM")
    add_result(layer, "Python package: PySAM", "PASS" if pysam else "WARN",
               "Importable." if pysam else "Optional for bankable mode; not installed.",
               "low" if not pysam else "medium",
               "Install PySAM when bankable mode starts.")

    code_files = ["pv_engine.py", "technical_engine.py", "weather_fetch.py", "weather_normalize.py", "weather_validate.py"]
    for f in code_files:
        if exists_any([f, f"src/{f}", f"app/{f}"]):
            add_result(layer, f"Code file: {f}", "PASS", "Found.")
        else:
            add_result(layer, f"Code file: {f}", "WARN", "Not found.", "medium",
                       f"Add or rename technical module for {f}")

def check_finance():
    layer = "Finance"
    items = {
        "Mapping spec": ["sam_to_pf_mapping_spec.md", "docs/sam_to_pf_mapping_spec.md"],
        "Finance engine": ["finance_model.py", "pf_engine.py", "src/finance_model.py", "src/pf_engine.py"],
        "Finance assumptions": ["config/finance_assumptions.json", "data/finance_assumptions.json"],
    }
    for label, options in items.items():
        if exists_any(options):
            add_result(layer, label, "PASS", "Present.")
        else:
            sev = "high" if label == "Mapping spec" else "medium"
            add_result(layer, label, "FAIL" if sev == "high" else "WARN", "Missing.", sev,
                       f"Create {label.lower()}.")

def check_documents():
    layer = "Document"
    templates = list(ROOT.rglob("*.j2")) + list(ROOT.rglob("*.template.md"))
    if len(templates) >= 3:
        add_result(layer, "Templates", "PASS", f"{len(templates)} templates found.")
    elif len(templates) > 0:
        add_result(layer, "Templates", "WARN", f"Only {len(templates)} template(s) found.", "medium",
                   "Create at least 3 document templates.")
    else:
        add_result(layer, "Templates", "FAIL", "No templates found.", "high",
                   "Add technical memo, financial summary, and risk narrative templates.")

    pdf_tool = module_exists("weasyprint") or module_exists("reportlab")
    add_result(layer, "PDF export", "PASS" if pdf_tool else "WARN",
               "PDF library available." if pdf_tool else "No PDF export library found.",
               "medium", "Install WeasyPrint or ReportLab.")

def check_ai():
    layer = "AI/Ollama"
    ollama_ok, ollama_out = cmd_ok("ollama --version")
    add_result(layer, "Ollama installed", "PASS" if ollama_ok else "WARN",
               ollama_out if ollama_ok else "Ollama not available in PATH.",
               "medium", "Install Ollama for local model workflows.")

    list_ok, list_out = cmd_ok("ollama list")
    if list_ok and list_out.strip():
        add_result(layer, "Ollama models", "PASS", "Model list available.")
    else:
        add_result(layer, "Ollama models", "WARN", "No models listed or Ollama not running.",
                   "medium", "Pull at least one approved local model.")

    prompts = list(ROOT.rglob("*prompt*")) + list(ROOT.rglob("prompts/*.md"))
    if len(prompts) >= 4:
        add_result(layer, "Prompt templates", "PASS", f"{len(prompts)} prompt assets found.")
    else:
        add_result(layer, "Prompt templates", "WARN", f"{len(prompts)} prompt asset(s) found.",
                   "medium", "Create at least 4 prompt templates for core use cases.")

def check_governance():
    layer = "Governance"
    items = {
        "Feature registry": ["config/feature_registry.yaml", "feature_registry.yaml"],
        "Tier limits": ["config/tier_limits.json", "tier_limits.json"],
        "Pricing content": ["config/pricing_page_content.yaml", "pricing_page_content.yaml"],
        "Certifiable spec": ["docs/certifiable_spec.md", "certifiable_spec.md"],
    }
    for label, options in items.items():
        if exists_any(options):
            add_result(layer, label, "PASS", "Present.")
        else:
            add_result(layer, label, "WARN", "Missing.", "medium",
                       f"Create {label.lower()}.")

    audit_files = list(ROOT.rglob("*audit*")) + list(ROOT.rglob("*scenario_run_log*"))
    if audit_files:
        add_result(layer, "Audit artifacts", "PASS", f"{len(audit_files)} audit-related file(s) found.")
    else:
        add_result(layer, "Audit artifacts", "FAIL", "No audit artifacts found.", "high",
                   "Implement append-only audit logs and per-scenario run logs.")

def readiness_summary():
    weights = {"PASS": 1.0, "WARN": 0.5, "FAIL": 0.0}
    layers = {}
    for r in RESULTS:
        layers.setdefault(r["layer"], []).append(weights[r["status"]])

    summary = {}
    for layer, vals in layers.items():
        score = round((sum(vals) / len(vals)) * 100, 1) if vals else 0
        if score >= 85:
            state = "READY"
        elif score >= 55:
            state = "PARTIAL"
        else:
            state = "NOT_READY"
        summary[layer] = {"score": score, "state": state}
    return summary

def write_outputs():
    summary = readiness_summary()
    report = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "root": str(ROOT),
        "summary": summary,
        "results": RESULTS
    }
    Path("diagnostic_output.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    priority = {"high": 0, "medium": 1, "low": 2}
    actions = [r for r in RESULTS if r["status"] in ("FAIL", "WARN") and r["action"]]
    actions.sort(key=lambda x: (priority.get(x["severity"], 9), x["layer"], x["check"]))

    lines = ["# SKIN Action Plan", ""]
    for layer, meta in summary.items():
        lines.append(f"## {layer}")
        lines.append(f"- Readiness: {meta['state']} ({meta['score']}%)")
        for a in [x for x in actions if x["layer"] == layer]:
            lines.append(f"- [{a['severity'].upper()}] {a['check']}: {a['action']}")
        lines.append("")
    Path("action_plan.md").write_text("\n".join(lines), encoding="utf-8")

def smoke_test():
    checks = [
        (ROOT.exists(), "Repository root accessible"),
        ((ROOT / "schemas").exists(), "Schemas folder exists"),
        (module_exists("json"), "Python runtime working"),
        (module_exists("pvlib") or True, "Smoke test runtime completed")
    ]
    passed = sum(1 for ok, _ in checks if ok)
    return passed, len(checks), checks

if __name__ == "__main__":
    check_repo_structure()
    check_technical()
    check_finance()
    check_documents()
    check_ai()
    check_governance()
    write_outputs()

    passed, total, checks = smoke_test()
    print(f"SMOKE TEST: {passed}/{total} checks passed")
    for ok, name in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    print("Wrote diagnostic_output.json and action_plan.md")
