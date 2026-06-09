#!/usr/bin/env python3
"""
Deep Yamupata Understanding Engine
Not just code discovery - understanding WHAT it does, WHY, and HOW
"""

import os
import ast
import json
import re
from pathlib import Path
from typing import Dict, List, Set, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict

@dataclass
class DomainEntity:
    """A business domain entity discovered"""
    name: str
    attributes: List[str] = field(default_factory=list)
    methods: List[str] = field(default_factory=list)
    relationships: List[str] = field(default_factory=list)
    file: str = ""

@dataclass
class BusinessFlow:
    """A business process flow"""
    name: str
    trigger: str
    steps: List[str]
    outputs: List[str]
    files: List[str]

@dataclass
class DataPipeline:
    """A data processing pipeline"""
    name: str
    source: str
    transformations: List[str]
    destination: str
    files: List[str]

class DeepYamupataUnderstanding:
    """
    Deep understanding of Yamupata - what it IS, not just what it CONTAINS
    """
    
    def __init__(self, yamupata_path: str = "/home/moust/yamupata"):
        self.path = Path(yamupata_path)
        
        # Understanding stores
        self.domain_entities: Dict[str, DomainEntity] = {}
        self.business_flows: List[BusinessFlow] = []
        self.data_pipelines: List[DataPipeline] = []
        self.api_purposes: Dict[str, str] = {}  # route -> purpose
        self.file_purposes: Dict[str, str] = {}  # file -> purpose
        self.integration_points: Dict[str, List[str]] = defaultdict(list)
        
        # Key findings
        self.purpose_summary: str = ""
        self.key_capabilities: List[str] = []
        self.user_journeys: List[str] = []
        
    def understand(self):
        """Main understanding pipeline"""
        
        print("=" * 80)
        print("🔬 DEEP YAMUPATA UNDERSTANDING")
        print("=" * 80)
        
        # 1. Read the README and documentation to understand purpose
        self._understand_purpose_from_docs()
        
        # 2. Analyze file naming patterns for business domains
        self._discover_domains_from_naming()
        
        # 3. Understand data models
        self._understand_data_models()
        
        # 4. Understand API structure and business logic
        self._understand_api_purposes()
        
        # 5. Discover business workflows
        self._discover_business_flows()
        
        # 6. Identify integration patterns
        self._identify_integration_patterns()
        
        # 7. Synthesize understanding
        self._synthesize_understanding()
        
        return self._generate_report()
    
    def _understand_purpose_from_docs(self):
        """Read documentation to understand WHAT Yamupata is"""
        
        docs_files = []
        for pattern in ["README.md", "GO-LIVE.md", "docs/*.md"]:
            docs_files.extend(self.path.glob(pattern))
        
        purpose_text = ""
        for doc in docs_files[:5]:  # First few docs
            try:
                with open(doc, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Look for purpose statements
                    sentences = re.split(r'[.!?]+', content)
                    for sentence in sentences[:50]:
                        if any(word in sentence.lower() for word in 
                              ['yamupata', 'platform', 'system', 'application', 'purpose', 'what is']
                              ):
                            purpose_text += sentence.strip() + "\n"
            except:
                pass
        
        # Infer from directory structure
        if (self.path / "backend" / "domain" / "ais_providers").exists():
            self.key_capabilities.append("AI Provider Management")
        if (self.path / "backend" / "domain" / "procurement").exists():
            self.key_capabilities.append("Procurement & Contracts")
        if (self.path / "backend" / "routers" / "esia").exists():
            self.key_capabilities.append("ESIA (Environmental Impact Assessment)")
        
        self.purpose_summary = purpose_text[:1000] if purpose_text else "Inferred from structure"
    
    def _discover_domains_from_naming(self):
        """Discover business domains from file and folder naming"""
        
        domain_indicators = {
            'procurement': ['procurement', 'purchase', 'supplier', 'vendor', 'contract'],
            'esia': ['esia', 'environmental', 'impact', 'assessment', 'permit'],
            'ais': ['ais', 'artificial', 'intelligence', 'llm', 'langchain'],
            'geospatial': ['geo', 'spatial', 'map', 'location', 'coordinates'],
            'finance': ['finance', 'payment', 'stripe', 'invoice', 'billing'],
            'project': ['project', 'portfolio', 'asset', 'facility'],
            'compliance': ['compliance', 'regulatory', 'audit', 'governance'],
            'analytics': ['analytics', 'dashboard', 'report', 'metric', 'kpi'],
        }
        
        discovered_domains = defaultdict(list)
        
        for py_file in self.path.rglob("*.py"):
            if 'venv' in str(py_file) or '__pycache__' in str(py_file):
                continue
            
            file_str = str(py_file).lower()
            for domain, keywords in domain_indicators.items():
                for keyword in keywords:
                    if keyword in file_str:
                        discovered_domains[domain].append(py_file.name)
                        break
        
        for domain, files in discovered_domains.items():
            if files:
                self.domain_entities[domain] = DomainEntity(
                    name=domain.capitalize(),
                    attributes=[],  # Will be populated later
                    file=files[0] if files else ""
                )
    
    def _understand_data_models(self):
        """Understand data models from Pydantic/FastAPI schemas"""
        
        schema_files = []
        for pattern in ["**/*schema*.py", "**/*model*.py", "**/*dto*.py"]:
            schema_files.extend(self.path.rglob(pattern))
        
        for schema_file in schema_files[:30]:  # Limit for performance
            if 'venv' in str(schema_file) or '__pycache__' in str(schema_file):
                continue
            
            try:
                with open(schema_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Look for Pydantic models
                class_pattern = r'class\s+(\w+)\s*\([^)]*BaseModel[^)]*\):'
                classes = re.findall(class_pattern, content)
                
                for class_name in classes:
                    # Find attributes
                    attr_pattern = rf'class {class_name}.*?:(.*?)(?=class |\Z)'
                    class_section = re.findall(attr_pattern, content, re.DOTALL)
                    if class_section:
                        attrs = re.findall(r'(\w+):\s*Optional\[|\w+:\s*(\w+)', class_section[0])
                        flat_attrs = [a for t in attrs for a in t if a]
                        
                        entity_name = class_name.replace('Schema', '').replace('Model', '').replace('DTO', '')
                        if entity_name not in self.domain_entities:
                            self.domain_entities[entity_name] = DomainEntity(name=entity_name, file=str(schema_file))
                        self.domain_entities[entity_name].attributes.extend(flat_attrs[:10])
                        
            except Exception as e:
                pass
    
    def _understand_api_purposes(self):
        """Understand what each API endpoint DOES"""
        
        router_files = list(self.path.rglob("**/routers/*.py"))
        router_files.extend(self.path.rglob("**/*routes*.py"))
        
        for router_file in router_files[:20]:
            if 'venv' in str(router_file):
                continue
            
            try:
                with open(router_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Find route decorators and infer purpose
                route_pattern = r'@router\.(get|post|put|delete|patch)\([\'"]([^\'"]+)[\'"]\)\s*def\s+(\w+)'
                matches = re.findall(route_pattern, content)
                
                for method, path, handler in matches:
                    # Infer purpose from path and handler name
                    purpose = self._infer_endpoint_purpose(path, handler, method)
                    self.api_purposes[f"{method} {path}"] = purpose
                    
            except Exception as e:
                pass
    
    def _infer_endpoint_purpose(self, path: str, handler: str, method: str) -> str:
        """Infer what an endpoint does from its path and handler"""
        
        path_lower = path.lower()
        handler_lower = handler.lower()
        
        # AIS/AI endpoints
        if 'ais' in path_lower or 'llm' in path_lower or 'chat' in path_lower:
            if 'chat' in handler_lower or 'message' in handler_lower:
                return "AI Chat/Conversation - LLM interaction for user queries"
            elif 'health' in handler_lower:
                return "AI Service Health Check - Monitor LLM availability"
            elif 'pipeline' in handler_lower:
                return "AI Pipeline Management - Configure/run AI workflows"
            return "AI/AIS Service - Artificial Intelligence capabilities"
        
        # Procurement endpoints
        if 'procurement' in path_lower or 'contract' in path_lower:
            if 'create' in handler_lower or 'post' in method.lower():
                return "Contract Creation - Create procurement contracts"
            elif 'approve' in handler_lower:
                return "Contract Approval - Workflow for contract approval"
            elif 'template' in path_lower:
                return "Contract Template Management - Manage contract templates"
            return "Procurement Management - Supplier and contract handling"
        
        # ESIA endpoints
        if 'esia' in path_lower or 'environmental' in path_lower:
            if 'impact' in path_lower:
                return "Environmental Impact Assessment - Calculate/analyze impacts"
            elif 'permit' in path_lower:
                return "Permit Management - Track environmental permits"
            elif 'compliance' in path_lower:
                return "Compliance Check - Regulatory compliance verification"
            return "ESIA Service - Environmental and Social Impact Assessment"
        
        # Geospatial endpoints
        if 'geo' in path_lower or 'spatial' in path_lower or 'map' in path_lower:
            if 'impact' in path_lower:
                return "Geospatial Impact Analysis - Spatial impact assessment"
            elif 'dashboard' in path_lower:
                return "Geospatial Dashboard - Map-based data visualization"
            elif 'boundary' in path_lower:
                return "Boundary Management - Project/site boundaries"
            return "Geospatial Service - Location-based data and analysis"
        
        # Project endpoints
        if 'project' in path_lower:
            if 'create' in handler_lower:
                return "Project Creation - Create new projects"
            elif 'list' in handler_lower or 'all' in handler_lower:
                return "Project Listing - Browse/query projects"
            elif 'update' in handler_lower:
                return "Project Update - Modify project details"
            return "Project Management - CRUD operations for projects"
        
        # Health/Status endpoints
        if 'health' in path_lower or 'status' in path_lower or 'ping' in path_lower:
            return "Health Check - System status monitoring"
        
        # Authentication
        if 'auth' in path_lower or 'login' in path_lower or 'register' in path_lower:
            if 'login' in path_lower:
                return "User Authentication - Login/Token generation"
            elif 'register' in path_lower:
                return "User Registration - New user signup"
            return "Authentication Service - User identity management"
        
        return f"{method} endpoint for {path.split('/')[-1]}"
    
    def _discover_business_flows(self):
        """Discover business workflows from code patterns"""
        
        # Look for workflow files
        workflow_files = []
        for pattern in ["**/workflow*.py", "**/pipeline*.py", "**/flow*.py"]:
            workflow_files.extend(self.path.rglob(pattern))
        
        for wf_file in workflow_files[:10]:
            if 'venv' in str(wf_file):
                continue
            
            try:
                with open(wf_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Look for class/function names that indicate workflows
                flow_functions = re.findall(r'def\s+(\w*(?:run|process|execute|handle|create|approve)\w*)\s*\(', content)
                
                if flow_functions:
                    flow_name = wf_file.stem.replace('_', ' ').title()
                    self.business_flows.append(BusinessFlow(
                        name=flow_name,
                        trigger=f"API call or schedule",
                        steps=flow_functions[:5],
                        outputs=["Results stored in database"],
                        files=[str(wf_file)]
                    ))
            except:
                pass
    
    def _identify_integration_patterns(self):
        """Identify what external systems Yamupata integrates with"""
        
        integration_keywords = {
            'Stripe': ['stripe', 'payment', 'checkout', 'subscription'],
            'Telegram': ['telegram', 'bot', 'messaging'],
            'MongoDB': ['pymongo', 'mongodb', 'motor'],
            'Redis': ['redis', 'cache', 'queue'],
            'AI/LLM': ['langchain', 'langgraph', 'ollama', 'openai', 'anthropic'],
            'Email': ['smtp', 'sendgrid', 'mailgun', 'email'],
            'Cloud': ['aws', 's3', 'azure', 'gcp'],
            'Monitoring': ['sentry', 'datadog', 'prometheus']
        }
        
        for py_file in self.path.rglob("*.py"):
            if 'venv' in str(py_file) or '__pycache__' in str(py_file):
                continue
            
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                for integration, keywords in integration_keywords.items():
                    for keyword in keywords:
                        if keyword in content.lower():
                            self.integration_points[integration].append(str(py_file))
                            break
            except:
                pass
    
    def _synthesize_understanding(self):
        """Synthesize all discovered information into coherent understanding"""
        
        # Build user journeys from discovered endpoints
        if '/api/astra/chat' in str(self.api_purposes):
            self.user_journeys.append("User asks AI assistant about project data → LLM processes query → Returns analysis")
        
        if '/api/esia/impact' in str(self.api_purposes) or any('esia' in p for p in self.api_purposes):
            self.user_journeys.append("User submits project for environmental review → System calculates impacts → Generates compliance report")
        
        if '/api/procurement/contract' in str(self.api_purposes):
            self.user_journeys.append("User creates procurement contract → Workflow routes for approval → Contract executed")
        
        if '/api/geospatial/impact' in str(self.api_purposes):
            self.user_journeys.append("User defines project location → System analyzes geospatial impacts → Visualizes on dashboard")
        
        # Build capability summary
        self.key_capabilities = list(set(self.key_capabilities))
        for domain in self.domain_entities.keys():
            if domain not in self.key_capabilities:
                self.key_capabilities.append(domain)
    
    def _generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive understanding report"""
        
        return {
            "what_is_yamupata": {
                "purpose": self.purpose_summary or "Energy project management platform with AI capabilities",
                "core_identity": self._infer_identity(),
                "target_users": self._infer_target_users()
            },
            "business_domains": [
                {
                    "name": domain,
                    "attributes": entity.attributes[:10],
                    "file": entity.file
                }
                for domain, entity in self.domain_entities.items()
            ],
            "api_purposes": self.api_purposes,
            "business_flows": [
                {
                    "name": flow.name,
                    "trigger": flow.trigger,
                    "steps": flow.steps,
                    "outputs": flow.outputs
                }
                for flow in self.business_flows
            ],
            "integrations": {
                "system": integration,
                "files": files[:3]
            }
            for integration, files in self.integration_points.items()
         }]
    
    def _infer_identity(self) -> str:
        """Infer what Yamupata IS at its core"""
        
        clues = []
        
        # Check for dominant capabilities
        if 'procurement' in self.domain_entities:
            clues.append("procurement management")
        if 'esia' in self.domain_entities:
            clues.append("environmental compliance")
        if 'geospatial' in self.domain_entities or any('geo' in f for f in self.integration_points):
            clues.append("geospatial analysis")
        if 'ais' in self.domain_entities or 'langchain' in str(self.integration_points):
            clues.append("AI-powered insights")
        if 'project' in self.domain_entities:
            clues.append("project portfolio management")
        
        if clues:
            return f"Yamupata is an enterprise platform specializing in {' + '.join(clues)} for energy and infrastructure projects."
        
        return "Yamupata is a comprehensive energy project management and intelligence platform."
    
    def _infer_target_users(self) -> List[str]:
        """Infer who uses Yamupata"""
        
        users = []
        
        if 'procurement' in self.domain_entities:
            users.append("Procurement managers")
        if 'esia' in self.domain_entities:
            users.append("Environmental compliance officers")
        if 'geospatial' in self.domain_entities:
            users.append("GIS analysts")
        if 'project' in self.domain_entities:
            users.append("Project developers")
        if 'finance' in self.domain_entities or 'stripe' in str(self.integration_points):
            users.append("Finance teams")
        
        if not users:
            users = ["Energy project developers", "Environmental consultants", "Asset managers"]
        
        return users
    
    def print_understanding(self):
        """Print human-readable understanding"""
        
        report = self._generate_report()
        
        print("\n" + "=" * 80)
        print("📖 DEEP UNDERSTANDING: YAMUPATA")
        print("=" * 80)
        
        print("\n🎯 WHAT IS YAMUPATA?")
        print("-" * 40)
        print(report["what_is_yamupata"]["core_identity"])
        print(f"\nPurpose: {report['what_is_yamupata']['purpose'][:500]}")
        
        print("\n👥 WHO USES IT?")
        print("-" * 40)
        for user in report["what_is_yamupata"]["target_users"]:
            print(f"  • {user}")
        
        print("\n🏢 BUSINESS DOMAINS")
        print("-" * 40)
        for domain in report["business_domains"][:10]:
            print(f"\n  📁 {domain['name']}")
            if domain['attributes']:
                print(f"     Attributes: {', '.join(domain['attributes'][:5])}")
        
        print("\n🔌 INTEGRATIONS")
        print("-" * 40)
        for integration in report["integrations"][:10]:
            if integration["files"]:
                print(f"  • {integration['system']}")
        
        print("\n🔄 USER JOURNEYS")
        print("-" * 40)
        for journey in self.user_journeys[:5]:
            print(f"  • {journey}")
        
        print("\n🚀 KEY CAPABILITIES")
        print("-" * 40)
        for cap in self.key_capabilities[:10]:
            print(f"  • {cap}")
        
        print("\n" + "=" * 80)
        print("✅ Understanding complete")
        print("=" * 80)


def main():
    explorer = DeepYamupataUnderstanding()
    explorer.understand()
    explorer.print_understanding()
    
    # Save full understanding
    with open("yamupata_deep_understanding.json", "w") as f:
        report = explorer._generate_report()
        json.dump(report, f, indent=2, default=str)
    
    print("\n📁 Full understanding saved to: yamupata_deep_understanding.json")


if __name__ == "__main__":
    main()
