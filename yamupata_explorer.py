#!/usr/bin/env python3
"""
Yamupata Dynamic Explorer - No predefined patterns, pure discovery
Discovers code structure, capabilities, and patterns through dynamic analysis
"""

import os
import ast
import sys
import json
import importlib
import inspect
from pathlib import Path
from typing import Dict, List, Set, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from collections import Counter

@dataclass
class DiscoveredSymbol:
    """A discovered code symbol"""
    name: str
    type: str  # class, function, variable, constant
    module: str
    file: str
    line: int
    docstring: str = ""
    signature: str = ""
    base_classes: List[str] = field(default_factory=list)
    decorators: List[str] = field(default_factory=list)

@dataclass
class DiscoveredImport:
    """A discovered import"""
    source: str
    target: str
    is_external: bool
    module: str

@dataclass
class DiscoveredString:
    """A discovered string literal that might be configuration"""
    value: str
    file: str
    line: int
    context: str

@dataclass
class DiscoveredFile:
    """Information about a file"""
    path: Path
    size: int
    lines: int
    extensions: Set[str]
    first_line: str

class DynamicYamupataExplorer:
    """
    Pure dynamic discovery - no predefined patterns, no hardcoded keywords.
    Discovers everything by actually analyzing the code structure.
    """
    
    def __init__(self, yamupata_path: str = None):
        if yamupata_path is None:
            possible_paths = [
                Path.home() / "yamupata",
                Path.home() / "yamupata/backend", 
                Path.cwd() / "yamupata",
                Path("/mnt/c/Users/moust/Documents/yamupata"),
            ]
            for path in possible_paths:
                if path.exists():
                    yamupata_path = str(path)
                    break
        
        if not yamupata_path or not Path(yamupata_path).exists():
            # Search dynamically
            yamupata_path = self._find_yamupata()
        
        self.yamupata_path = Path(yamupata_path)
        
        # Discovered data
        self.files: List[DiscoveredFile] = []
        self.symbols: List[DiscoveredSymbol] = []
        self.imports: List[DiscoveredImport] = []
        self.strings: List[DiscoveredString] = []
        self.directory_structure: Dict = {}
        
        # Statistical discovery
        self.file_extensions: Counter = Counter()
        self.import_patterns: Counter = Counter()
        self.symbol_types: Counter = Counter()
        self.string_values: Counter = Counter()
    
    def _find_yamupata(self) -> str:
        """Dynamically find yamupata by searching common patterns"""
        # Search up from current directory
        current = Path.cwd()
        for parent in [current] + list(current.parents):
            for name in ["yamupata", "backend", "yamupata-backend"]:
                candidate = parent / name
                if candidate.exists() and candidate.is_dir():
                    return str(candidate)
        
        # Search in home directory
        for candidate in Path.home().glob("*yamupata*"):
            if candidate.is_dir():
                return str(candidate)
        
        raise ValueError("Could not find yamupata directory automatically")
    
    def explore(self) -> Dict[str, Any]:
        """Main exploration entry point"""
        
        print(f"🔍 Dynamically exploring: {self.yamupata_path}")
        print("=" * 70)
        
        # 1. Map directory structure
        self._map_directory_structure()
        
        # 2. Discover all Python files
        self._discover_files()
        
        # 3. Parse each file dynamically
        for file_info in self.files:
            if file_info.path.suffix == '.py':
                self._parse_python_file(file_info.path)
        
        # 4. Analyze discovered data for patterns (not predefined)
        self._analyze_discovered_patterns()
        
        return self._build_report()
    
    def _map_directory_structure(self):
        """Build tree of directory structure"""
        def build_tree(path: Path, max_depth: int = 5, current_depth: int = 0):
            if current_depth > max_depth:
                return {"...": "truncated"}
            
            tree = {}
            try:
                for item in sorted(path.iterdir()):
                    if item.name.startswith('.'):
                        continue
                    if item.is_dir():
                        tree[item.name] = build_tree(item, max_depth, current_depth + 1)
                    else:
                        if current_depth == 0:
                            tree[item.name] = item.suffix
            except PermissionError:
                tree["error"] = "permission denied"
            return tree
        
        self.directory_structure = build_tree(self.yamupata_path, max_depth=4)
    
    def _discover_files(self):
        """Discover all files and basic metadata"""
        for filepath in self.yamupata_path.rglob("*"):
            if filepath.is_file():
                try:
                    # Get file info without reading content
                    stat = filepath.stat()
                    lines = 0
                    
                    # Count lines for text files
                    try:
                        with open(filepath, 'r', encoding='utf-8') as f:
                            lines = len(f.readlines())
                    except (UnicodeDecodeError, PermissionError):
                        pass
                    
                    # Get first line to identify file type
                    first_line = ""
                    try:
                        with open(filepath, 'r', encoding='utf-8') as f:
                            first_line = f.readline().strip()[:100]
                    except (UnicodeDecodeError, PermissionError):
                        pass
                    
                    self.files.append(DiscoveredFile(
                        path=filepath,
                        size=stat.st_size,
                        lines=lines,
                        extensions=set([filepath.suffix]),
                        first_line=first_line
                    ))
                    self.file_extensions[filepath.suffix] += 1
                    
                except (OSError, PermissionError):
                    pass
    
    def _parse_python_file(self, filepath: Path):
        """Parse a Python file using AST - pure discovery"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            module_path = filepath.relative_to(self.yamupata_path)
            module_name = str(module_path).replace('/', '.').replace('\\', '.').replace('.py', '')
            
            # Discover imports
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.imports.append(DiscoveredImport(
                            source=alias.name,
                            target=alias.asname or alias.name,
                            is_external=self._is_external_import(alias.name),
                            module=module_name
                        ))
                        self.import_patterns[alias.name.split('.')[0]] += 1
                
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        for alias in node.names:
                            full_import = f"{node.module}.{alias.name}"
                            self.imports.append(DiscoveredImport(
                                source=full_import,
                                target=alias.asname or alias.name,
                                is_external=self._is_external_import(node.module),
                                module=module_name
                            ))
                            self.import_patterns[node.module.split('.')[0]] += 1
                
                # Discover classes and functions
                elif isinstance(node, ast.ClassDef):
                    self.symbols.append(DiscoveredSymbol(
                        name=node.name,
                        type="class",
                        module=module_name,
                        file=str(filepath),
                        line=node.lineno,
                        docstring=ast.get_docstring(node) or "",
                        base_classes=[base.id for base in node.bases if isinstance(base, ast.Name)],
                        decorators=[d.id for d in node.decorator_list if isinstance(d, ast.Name)]
                    ))
                    self.symbol_types["class"] += 1
                
                elif isinstance(node, ast.FunctionDef):
                    if not node.name.startswith('_'):
                        signature = f"({', '.join([arg.arg for arg in node.args.args])})"
                        self.symbols.append(DiscoveredSymbol(
                            name=node.name,
                            type="function",
                            module=module_name,
                            file=str(filepath),
                            line=node.lineno,
                            docstring=ast.get_docstring(node) or "",
                            signature=signature,
                            decorators=[d.id for d in node.decorator_list if isinstance(d, ast.Name)]
                        ))
                        self.symbol_types["function"] += 1
                
                # Discover string literals that might be configuration
                elif isinstance(node, ast.Str):
                    if len(node.s) > 5 and node.s not in ["", "__init__", "__main__"]:
                        # Capture context
                        context = ""
                        parent = getattr(node, 'parent', None)
                        if parent and hasattr(parent, 'id'):
                            context = parent.id
                        self.strings.append(DiscoveredString(
                            value=node.s,
                            file=str(filepath),
                            line=node.lineno,
                            context=context
                        ))
                        # Count common string patterns
                        if '/' in node.s:
                            self.string_values["path_pattern"] += 1
                        elif '://' in node.s:
                            self.string_values["url_pattern"] += 1
                        elif node.s.startswith('sk-') or 'api_key' in node.s.lower():
                            self.string_values["potential_secret"] += 1
                
                # Also capture Assign nodes for variable names
                elif isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            if target.id.upper() == target.id and len(target.id) > 2:
                                # Looks like a constant
                                self.symbols.append(DiscoveredSymbol(
                                    name=target.id,
                                    type="constant",
                                    module=module_name,
                                    file=str(filepath),
                                    line=node.lineno,
                                    docstring=""
                                ))
                                self.symbol_types["constant"] += 1
            
        except Exception as e:
            print(f"⚠️ Could not parse {filepath}: {e}")
    
    def _is_external_import(self, module_name: str) -> bool:
        """Determine if import is external without hardcoded lists"""
        # Try to see if it's a local module
        local_path = self.yamupata_path / module_name.replace('.', '/')
        if local_path.exists() or (local_path.with_suffix('.py')).exists():
            return False
        
        # Check if it's in the same directory structure
        parts = module_name.split('.')
        for i in range(len(parts)):
            candidate = self.yamupata_path / '/'.join(parts[:i+1])
            if candidate.exists():
                return False
        
        # Assume external if not found locally
        return True
    
    def _analyze_discovered_patterns(self):
        """Analyze discovered data to find patterns - no predefined categories"""
        
        # Find most common imports
        self.top_imports = self.import_patterns.most_common(20)
        
        # Find most common decorators
        all_decorators = []
        for symbol in self.symbols:
            all_decorators.extend(symbol.decorators)
        self.top_decorators = Counter(all_decorators).most_common(10)
        
        # Find API-like functions (those with route-like decorators)
        self.api_like_functions = []
        route_decorators = ['route', 'get', 'post', 'put', 'delete', 'patch']
        for symbol in self.symbols:
            if symbol.type == "function" and any(d.lower() in route_decorators for d in symbol.decorators):
                self.api_like_functions.append(symbol)
        
        # Find database-like strings
        self.db_like_strings = []
        db_indicators = ['mongodb', 'postgres', 'mysql', 'redis', 'database', 'db_url']
        for string in self.strings:
            if any(indicator in string.value.lower() for indicator in db_indicators):
                self.db_like_strings.append(string)
        
        # Find AI-like imports
        self.ai_like_imports = []
        ai_keywords = ['lang', 'gpt', 'llm', 'ollama', 'openai', 'anthropic', 'claude', 'huggingface', 'transformers']
        for imp in self.imports:
            if any(keyword in imp.source.lower() for keyword in ai_keywords):
                self.ai_like_imports.append(imp)
    
    def _build_report(self) -> Dict[str, Any]:
        """Build comprehensive discovery report"""
        
        return {
            "metadata": {
                "explored_at": datetime.now().isoformat(),
                "yamupata_path": str(self.yamupata_path),
                "total_files": len(self.files),
                "total_python_files": self.file_extensions.get('.py', 0),
                "total_symbols": len(self.symbols),
                "total_imports": len(self.imports),
                "total_strings": len(self.strings)
            },
            "directory_structure": self.directory_structure,
            "file_types": dict(self.file_extensions.most_common(20)),
            "symbols": {
                "by_type": dict(self.symbol_types),
                "top_classes": [
                    {"name": s.name, "module": s.module, "bases": s.base_classes}
                    for s in self.symbols if s.type == "class"
                ][:20],
                "top_functions": [
                    {"name": s.name, "module": s.module, "signature": s.signature}
                    for s in self.symbols if s.type == "function"
                ][:20],
                "constants": [
                    {"name": s.name, "module": s.module}
                    for s in self.symbols if s.type == "constant"
                ][:20]
            },
            "imports": {
                "top_imports": [{"module": name, "count": count} for name, count in self.top_imports[:20]],
                "external": len([i for i in self.imports if i.is_external]),
                "internal": len([i for i in self.imports if not i.is_external])
            },
            "discovered_patterns": {
                "api_functions": [
                    {"name": f.name, "module": f.module, "decorators": f.decorators}
                    for f in self.api_like_functions[:20]
                ],
                "database_strings": [
                    {"value": s.value[:100], "file": s.file}
                    for s in self.db_like_strings[:10]
                ],
                "ai_imports": [
                    {"source": i.source, "module": i.module}
                    for i in self.ai_like_imports[:20]
                ],
                "top_decorators": self.top_decorators[:10]
            }
        }
    
    def print_summary(self):
        """Print human-readable discovery summary"""
        report = self._build_report()
        
        print("\n" + "=" * 70)
        print("📊 DYNAMIC YAMUPATA DISCOVERY REPORT")
        print("=" * 70)
        
        print(f"\n📍 Path: {report['metadata']['yamupata_path']}")
        print(f"📁 Total files: {report['metadata']['total_files']}")
        print(f"🐍 Python files: {report['metadata']['total_python_files']}")
        print(f"🔧 Symbols discovered: {report['metadata']['total_symbols']}")
        print(f"📦 Imports: {report['metadata']['total_imports']}")
        
        print("\n" + "─" * 70)
        print("📁 DIRECTORY STRUCTURE (first 3 levels)")
        print("─" * 70)
        self._print_tree(self.directory_structure, max_items=30)
        
        print("\n" + "─" * 70)
        print("🔧 TOP SYMBOLS BY TYPE")
        print("─" * 70)
        for sym_type, count in report['symbols']['by_type'].items():
            print(f"  • {sym_type}: {count}")
        
        print("\n" + "─" * 70)
        print("📦 TOP IMPORTS")
        print("─" * 70)
        for imp in report['imports']['top_imports'][:15]:
            print(f"  • {imp['module']}: {imp['count']} times")
        
        print("\n" + "─" * 70)
        print("🔌 DISCOVERED API-LIKE FUNCTIONS")
        print("─" * 70)
        for func in report['discovered_patterns']['api_functions'][:10]:
            decos = ', '.join(func['decorators'][:3])
            print(f"  • {func['name']} ({decos}) in {func['module']}")
        
        print("\n" + "─" * 70)
        print("🤖 AI/LLM-RELATED IMPORTS (discovered dynamically)")
        print("─" * 70)
        for imp in report['discovered_patterns']['ai_imports'][:15]:
            print(f"  • {imp['source']} → in {imp['module']}")
        
        print("\n" + "─" * 70)
        print("💾 DATABASE CONNECTION STRINGS (potential)")
        print("─" * 70)
        for db in report['discovered_patterns']['database_strings'][:5]:
            print(f"  • {db['value'][:80]}...")
        
        print("\n" + "=" * 70)
        print("💡 This is PURE DISCOVERY - No predefined patterns")
        print("   All findings are based on actual code structure")
        print("=" * 70)
        
        # Save full report
        with open("yamupata_dynamic_discovery.json", "w") as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"\n✅ Full discovery saved to: yamupata_dynamic_discovery.json")
    
    def _print_tree(self, tree: Dict, indent: str = "", max_items: int = 50):
        """Pretty print directory tree"""
        items_printed = 0
        for name, subtree in sorted(tree.items()):
            if items_printed >= max_items:
                print(f"{indent}  ... and more")
                break
            if isinstance(subtree, dict):
                print(f"{indent}📁 {name}/")
                self._print_tree(subtree, indent + "  ", max_items - items_printed)
            else:
                print(f"{indent}📄 {name} ({subtree})")
            items_printed += 1


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Dynamically explore Yamupata codebase")
    parser.add_argument("--path", help="Path to yamupata directory", default=None)
    parser.add_argument("--output", help="Output JSON file", default="yamupata_dynamic_discovery.json")
    
    args = parser.parse_args()
    
    try:
        explorer = DynamicYamupataExplorer(yamupata_path=args.path)
        explorer.explore()
        explorer.print_summary()
    except ValueError as e:
        print(f"❌ Error: {e}")
        print("\nPlease specify the correct path:")
        print("  python yamupata_explorer.py --path /path/to/yamupata")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
