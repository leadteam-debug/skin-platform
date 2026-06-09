"""Generate technical documentation from schemas and tests"""
import inspect
from pathlib import Path
from technical.schemas.weather_input import WeatherInput, SiteConfig

class DocGenerator:
    """Auto-generate markdown docs from code"""
    
    @staticmethod
    def generate_schema_docs():
        """Create markdown documentation for all schemas"""
        docs = "# Technical Schemas Documentation\n\n"
        
        for name, schema in [("WeatherInput", WeatherInput), 
                              ("SiteConfig", SiteConfig)]:
            docs += f"## {name}\n\n"
            docs += f"**Description:** {schema.__doc__}\n\n"
            docs += "### Fields\n\n"
            docs += "| Field | Type | Description |\n"
            docs += "|-------|------|-------------|\n"
            
            for field_name, field in schema.model_fields.items():
                docs += f"| {field_name} | {field.annotation} | {field.description} |\n"
            docs += "\n"
        
        return docs
    
    @staticmethod
    def generate_api_docs():
        """Document all public functions"""
        import technical.pipeline
        docs = "# API Documentation\n\n"
        
        for name, func in inspect.getmembers(technical.pipeline, inspect.isfunction):
            docs += f"## `{name}`\n\n"
            docs += f"{func.__doc__}\n\n"
            docs += f"**Signature:** `{inspect.signature(func)}`\n\n"
        
        return docs
    
    @staticmethod
    def export_to_markdown(output_dir="docs/technical"):
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        with open(f"{output_dir}/schemas.md", 'w') as f:
            f.write(DocGenerator.generate_schema_docs())
        
        with open(f"{output_dir}/api.md", 'w') as f:
            f.write(DocGenerator.generate_api_docs())
        
        print(f"📚 Documentation generated in {output_dir}")
