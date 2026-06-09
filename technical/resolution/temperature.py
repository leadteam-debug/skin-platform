"""Temperature model resolution - maps business assumptions to engineering parameters"""
from assumptions.schema import TemperatureModel

# SAPM parameters from pvlib (actual keys from the library)
# These are the correct parameter sets for common module types
SAPM_PARAMETERS = {
    'mono_si': {
        'a': -3.56,
        'b': -0.075,
        'deltaT': 3.0,
        'source': 'Sandia default for mono-Si'
    },
    'poly_si': {
        'a': -3.56,
        'b': -0.075,
        'deltaT': 3.0,
        'source': 'Sandia default for poly-Si'
    },
    'cdte': {
        'a': -3.56,
        'b': -0.075,
        'deltaT': 3.0,
        'source': 'Sandia default for CdTe'
    },
    'cigs': {
        'a': -3.56,
        'b': -0.075,
        'deltaT': 3.0,
        'source': 'Sandia default for CIGS'
    }
}

class TemperatureResolver:
    """Resolve temperature model parameters from assumptions"""
    
    @staticmethod
    def resolve_sapm_parameters(module_type: str) -> dict:
        """
        Get SAPM temperature model parameters for a module type.
        
        Args:
            module_type: String like 'mono_si', 'poly_si', 'cdte', 'cigs'
            
        Returns:
            Dictionary with 'a', 'b', 'deltaT' parameters
        """
        # Normalize module type
        module_key = module_type.lower().replace('-', '_')
        
        if module_key in SAPM_PARAMETERS:
            return SAPM_PARAMETERS[module_key].copy()
        else:
            # Return mono_si as default
            return SAPM_PARAMETERS['mono_si'].copy()
    
    @staticmethod
    def get_model_info(model: TemperatureModel) -> dict:
        """Return metadata about a temperature model"""
        models = {
            TemperatureModel.SAPM: {
                "name": "Sandia Array Performance Model",
                "requires_module_parameters": True,
                "description": "Cell temperature model based on module parameters"
            },
            TemperatureModel.NOCT: {
                "name": "Nominal Operating Cell Temperature",
                "requires_module_parameters": False,
                "description": "Simplified model using NOCT value"
            },
            TemperatureModel.FUENTES: {
                "name": "Fuentes Cell Temperature Model",
                "requires_module_parameters": True,
                "description": "Alternative cell temperature model"
            }
        }
        return models.get(model, {"name": "unknown", "requires_module_parameters": True})
