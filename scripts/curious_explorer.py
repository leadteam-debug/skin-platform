#!/usr/bin/env python3
"""
CURIOUS EXPLORER - Dynamic YAMUPATA Discovery Engine
No predefined expectations. Pure, open-ended exploration.
Let the code reveal itself.
"""

import os
import sys
import ast
import json
import inspect
import importlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Set, Any, Optional
from collections import defaultdict
import subprocess

class CuriousExplorer:
    """
    A curious explorer that discovers without bias.
    Reads everything, infers patterns, builds understanding organically.
    """
    
    def __init__(self, root_path: str = "."):
        self.root = Path(root_path).resolve()
        self.discoveries = {
            "timestamp": datetime.now().isoformat(),
            "files_examined": [],
            "modules": {},
            "patterns": [],
            "capabilities": [],
            "relationships": [],
            "mysteries": []  # Things that need deeper investigation
        }
        
    def explore(self):
        """Begin the journey of discovery."""
        print("🔍 CURIOUS EXPLORER INITIATED")
        print("=" * 60)
        print("No assumptions. No limits. Let's discover.\n")
        
        # Phase 1: Find everything YAMUPATA-related
        self.discover_yamupata_files()
        
        # Phase 2: Read and understand each file
        self.read_and_understand()
        
        # Phase 3: Infer relationships and patterns
        self.infer_patterns()
        
        # Phase 4: Identify integration points
        self.find_integration_points()
        
        # Phase 5: Generate discovery report
        self.generate_report()
        
        return self.discoveries
    
    def discover_yamupata_files(self):
        """Find ALL YAMUPATA-related files without filtering."""
        print("📁 PHASE 1: Discovering YAMUPATA artifacts...")
        
        # Search patterns - but we're curious about anything related
        yamupata_patterns = ["*yamupata*", "*YAMUPATA*", "*YSSE*", "*sovereign*"]
        
        for pattern in yamupata_patterns:
            for file in self.root.glob(f"**/{pattern}"):
                if file.is_file() and not any(x in str(file) for x in [".venv", "__pycache__", ".git"]):
                    self.discoveries["files_examined"].append(str(file))
                    print(f"   📄 Found: {file.relative_to(self.root)}")
        
        # Also look for any Python files that might contain YAMUPATA references
        for py_file in self.root.glob("**/*.py"):
            if py_file.is_file() and not any(x in str(py_file) for x in [".venv", "__pycache__"]):
                try:
                    content = py_file.read_text(encoding='utf-8', errors='ignore')
                    if any(term in content.lower() for term in ["yamupata", "ysse", "sovereign", "scenario engine"]):
                        if str(py_file) not in self.discoveries["files_examined"]:
                            self.discoveries["files_examined"].append(str(py_file))
                            print(f"   📄 Found (reference): {py_file.relative_to(self.root)}")
                except:
                    pass
        
        print(f"\n   Total files discovered: {len(self.discoveries['files_examined'])}")
    
    def read_and_understand(self):
        """Read every file and extract what it DOES, not what we expect."""
        print("\n📖 PHASE 2: Reading and understanding each file...")
        
        for file_path in self.discoveries["files_examined"]:
            file_obj = Path(file_path)
            file_info = {
                "path": str(file_obj),
                "name": file_obj.name,
                "size": file_obj.stat().st_size,
                "type": file_obj.suffix,
                "purpose": None,
                "exports": [],
                "imports": [],
                "key_functions": [],
                "key_classes": [],
                "mysteries": []
            }
            
            try:
                content = file_obj.read_text(encoding='utf-8', errors='ignore')
                
                # Extract what this file does (shebang, docstring, comments)
                lines = content.split('\n')
                first_line = lines[0] if lines else ""
                if first_line.startswith('#!'):
                    file_info["shebang"] = first_line
                
                # Find docstring
                docstring = self.extract_docstring(content)
                if docstring:
                    file_info["docstring"] = docstring[:200]
                    file_info["purpose"] = self.infer_purpose_from_docstring(docstring)
                
                # Parse Python structure
                if file_obj.suffix == '.py':
                    self.analyze_python_file(content, file_info)
                
                # Extract JSON structure if applicable
                if file_obj.suffix == '.json':
                    self.analyze_json_file(content, file_info)
                
                self.discoveries["modules"][str(file_obj)] = file_info
                print(f"   ✅ Understood: {file_obj.name} - {file_info.get('purpose', 'Unknown purpose')[:60]}")
                
            except Exception as e:
                file_info["error"] = str(e)
                self.discoveries["modules"][str(file_obj)] = file_info
                print(f"   ⚠️  Could not fully understand: {file_obj.name} - {e}")
    
    def extract_docstring(self, content: str) -> str:
        """Extract module/class/function docstrings."""
        import re
        # Look for triple-quoted strings at the start
        match = re.search(r'"""(.*?)"""', content, re.DOTALL)
        if match:
            return match.group(1).strip()
        match = re.search(r"'''(.*?)'''", content, re.DOTALL)
        if match:
            return match.group(1).strip()
        return ""
    
    def infer_purpose_from_docstring(self, docstring: str) -> str:
        """Infer file purpose from its docstring."""
        if not docstring:
            return "Unknown - no documentation"
        
        # Keywords that indicate purpose
        keywords = {
            "scenario": "Scenario management",
            "simulation": "Simulation engine",
            "finance": "Financial modeling",
            "assumption": "Assumption management",
            "weather": "Weather data handling",
            "technical": "Technical simulation",
            "orchestrator": "Workflow orchestration",
            "explorer": "Discovery and exploration",
            "understanding": "Analysis and comprehension",
            "dynamic": "Dynamic discovery"
        }
        
        doc_lower = docstring.lower()
        for keyword, purpose in keywords.items():
            if keyword in doc_lower:
                return purpose
        
        # Return first line of docstring as purpose
        first_line = docstring.split('\n')[0]
        return first_line[:80]
    
    def analyze_python_file(self, content: str, file_info: dict):
        """Parse Python file to understand its structure."""
        try:
            tree = ast.parse(content)
            
            # Find imports
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        file_info["imports"].append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ""
                    for alias in node.names:
                        full_import = f"{module}.{alias.name}" if module else alias.name
                        file_info["imports"].append(full_import)
                elif isinstance(node, ast.ClassDef):
                    methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
                    file_info["key_classes"].append({
                        "name": node.name,
                        "methods": methods[:5],  # First 5 methods
                        "docstring": ast.get_docstring(node) or ""
                    })
                elif isinstance(node, ast.FunctionDef):
                    if node.name not in ["__init__", "__call__", "__str__"]:
                        file_info["key_functions"].append({
                            "name": node.name,
                            "args": [arg.arg for arg in node.args.args if arg.arg != 'self'],
                            "docstring": ast.get_docstring(node) or ""
                        })
            
            # Trim to reasonable size
            file_info["key_classes"] = file_info["key_classes"][:10]
            file_info["key_functions"] = file_info["key_functions"][:20]
            
        except SyntaxError as e:
            file_info["parse_error"] = str(e)
    
    def analyze_json_file(self, content: str, file_info: dict):
        """Parse JSON files to understand their structure."""
        try:
            data = json.loads(content)
            file_info["json_keys"] = list(data.keys())[:20]
            file_info["json_type"] = type(data).__name__
            
            # Check if it's a discovery artifact
            if "dynamic_discovery" in file_info["name"]:
                file_info["purpose"] = "Dynamic discovery output - contains YAMUPATA findings"
                self.discoveries["yamupata_discovery"] = data
                
        except json.JSONDecodeError:
            pass
    
    def infer_patterns(self):
        """Infer patterns and capabilities from what we've read."""
        print("\n🔄 PHASE 3: Inferring patterns and capabilities...")
        
        # Track capability keywords across all modules
        capability_keywords = defaultdict(int)
        pattern_keywords = defaultdict(int)
        
        for module_path, info in self.discoveries["modules"].items():
            # Look at docstrings and function names
            docstring = info.get("docstring", "").lower()
            functions = [f["name"].lower() for f in info.get("key_functions", [])]
            classes = [c["name"].lower() for c in info.get("key_classes", [])]
            
            all_text = docstring + " " + " ".join(functions) + " " + " ".join(classes)
            
            # Capability indicators
            capabilities = [
                "simulate", "calculate", "analyze", "validate", "discover",
                "explore", "understand", "export", "import", "transform",
                "orchestrate", "manage", "store", "load", "process"
            ]
            
            for cap in capabilities:
                if cap in all_text:
                    capability_keywords[cap] += 1
            
            # Pattern indicators
            patterns = [
                "singleton", "factory", "observer", "strategy", "pipeline",
                "orchestrator", "builder", "adapter", "bridge", "composite"
            ]
            
            for pat in patterns:
                if pat in all_text:
                    pattern_keywords[pat] += 1
        
        self.discoveries["capabilities"] = dict(capability_keywords)
        self.discoveries["patterns"] = dict(pattern_keywords)
        
        print(f"   Discovered capabilities: {', '.join(list(capability_keywords.keys())[:10])}")
        print(f"   Discovered patterns: {', '.join(list(pattern_keywords.keys())[:10])}")
    
    def find_integration_points(self):
        """Identify where YAMUPATA can integrate with SKIN."""
        print("\n🔗 PHASE 4: Finding integration points...")
        
        integration_points = []
        
        # Look for export/import mechanisms
        for module_path, info in self.discoveries["modules"].items():
            functions = [f["name"] for f in info.get("key_functions", [])]
            
            if any("export" in f.lower() for f in functions):
                integration_points.append({
                    "type": "export",
                    "module": info["name"],
                    "functions": [f for f in functions if "export" in f.lower()]
                })
            
            if any("json" in f.lower() or "save" in f.lower() for f in functions):
                integration_points.append({
                    "type": "serialization",
                    "module": info["name"],
                    "functions": [f for f in functions if any(x in f.lower() for x in ["json", "save", "dump"])]
                })
        
        self.discoveries["integration_points"] = integration_points
        
        for point in integration_points:
            print(f"   🔌 {point['type']} from {point['module']}: {point.get('functions', [])[:3]}")
    
    def generate_report(self):
        """Generate a comprehensive discovery report."""
        print("\n📊 PHASE 5: Generating discovery report...")
        
        report = {
            "summary": {
                "files_analyzed": len(self.discoveries["files_examined"]),
                "modules_discovered": len(self.discoveries["modules"]),
                "capabilities_found": len(self.discoveries["capabilities"]),
                "integration_points": len(self.discoveries["integration_points"])
            },
            "key_findings": [],
            "recommendations": []
        }
        
        # Key findings based on actual discoveries
        for module_path, info in self.discoveries["modules"].items():
            if info.get("purpose") and info["purpose"] != "Unknown - no documentation":
                report["key_findings"].append({
                    "file": info["name"],
                    "purpose": info["purpose"],
                    "key_functions": [f["name"] for f in info.get("key_functions", [])[:3]]
                })
        
        # Generate recommendations
        if self.discoveries.get("yamupata_discovery"):
            report["recommendations"].append(
                "YAMUPATA has existing discovery data. This can be directly consumed by SKIN."
            )
        
        if any("export" in str(p) for p in self.discoveries["integration_points"]):
            report["recommendations"].append(
                "Export mechanisms found. Create adapter to convert YAMUPATA output to SKIN input."
            )
        
        # Save report
        report_file = self.root / "yamupata_discovery_report.json"
        with open(report_file, "w") as f:
            json.dump(report, f, indent=2)
        
        print(f"   ✅ Report saved to: {report_file}")
        
        # Also save full discoveries
        full_report = self.root / "full_yamupata_discovery.json"
        with open(full_report, "w") as f:
            # Convert non-serializable items
            serializable = {
                "timestamp": self.discoveries["timestamp"],
                "files_examined": self.discoveries["files_examined"],
                "modules": {k: {
                    "name": v.get("name"),
                    "purpose": v.get("purpose"),
                    "key_functions": v.get("key_functions", [])[:5],
                    "key_classes": v.get("key_classes", [])[:3]
                } for k, v in self.discoveries["modules"].items()},
                "capabilities": self.discoveries["capabilities"],
                "patterns": self.discoveries["patterns"],
                "integration_points": self.discoveries["integration_points"]
            }
            json.dump(serializable, f, indent=2)
        
        print(f"   ✅ Full discovery saved to: {full_report}")
        
        # Print summary
        print("\n" + "=" * 60)
        print("DISCOVERY SUMMARY")
        print("=" * 60)
        print(f"📁 Files examined: {report['summary']['files_analyzed']}")
        print(f"🧩 Modules discovered: {report['summary']['modules_discovered']}")
        print(f"⚡ Capabilities found: {report['summary']['capabilities_found']}")
        print(f"🔌 Integration points: {report['summary']['integration_points']}")
        
        print("\n🔑 KEY FINDINGS:")
        for finding in report["key_findings"][:10]:
            print(f"   • {finding['file']}: {finding['purpose']}")
        
        if report["recommendations"]:
            print("\n💡 RECOMMENDATIONS:")
            for rec in report["recommendations"]:
                print(f"   • {rec}")
        
        self.discoveries["report"] = report


def main():
    """Run the curious explorer."""
    explorer = CuriousExplorer(".")
    discoveries = explorer.explore()
    
    print("\n" + "=" * 60)
    print("✨ EXPLORATION COMPLETE")
    print("=" * 60)
    print("\nWhat I discovered about YAMUPATA:")
    print("  - I read every file I could find")
    print("  - I inferred purpose from code structure")
    print("  - I identified patterns and capabilities")
    print("  - I found integration points")
    print("\nI did NOT assume anything. The code revealed itself.")
    print("\nCheck these files for detailed findings:")
    print("  - yamupata_discovery_report.json (summary)")
    print("  - full_yamupata_discovery.json (complete)")
    
    return discoveries


if __name__ == "__main__":
    discoveries = main()
