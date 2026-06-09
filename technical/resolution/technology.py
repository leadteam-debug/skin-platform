"""Map business-facing technology assumptions to engine parameters"""
from assumptions.schema import ModuleType, TemperatureModel
from pvlib.temperature import TEMPERATURE_MODEL_PARAMETERS

class TechnologyResolver:
    """Resolve technology assumptions to engine-ready parameters"""
    
    # Supported module types with their SAPM parameters
    SUPPORTED_MODULES = {
        ModuleType.MONO_SI: "monoSi",
        ModuleType.POLY_SI: "polySi", 
        ModuleType.CDTE: "cdte",
        ModuleType.CIGS: "cigs",
    }
    
    @classmethod
    def resolve_sapm_parameters(cls, module_type: ModuleType, temperature_model: TemperatureModel) -> dict:
        """Get SAPM temperature model parameters for the module"""
        if temperature_model != TemperatureModel.SAPM:
            raise ValueError(f"Only SAPM temperature model supported, got {temperature_model}")
        
        # Map our enum to pvlib's expected key
        pvlib_key = cls.SUPPORTED_MODULES.get(module_type)
        if pvlib_key is None:
            raise ValueError(f"Unsupported module type for SAPM: {module_type}")
        
        try:
            params = TEMPERATURE_MODEL_PARAMETERS['sapm'][pvlib_key]
            return {
                "a": params[0],
                "b": params[1],
                "deltaT": params[2],
                "source": f"SAPM default for {module_type.value}"
            }
        except KeyError:
            raise ValueError(f"No SAPM parameters found for {module_type.value}")
    
    @classmethod
    def resolve_inverter_parameters(cls, inverter_type, capacity_mw: float) -> dict:
        """Resolve inverter parameters"""
        # Inverter loading ratio (DC:AC)
        loading_ratio = 1.25  # Standard oversizing
        
        return {
            "inverter_type": inverter_type.value,
            "capacity_ac_mw": capacity_mw / loading_ratio,
            "loading_ratio": loading_ratio,
            "source": f"Standard {inverter_type.value} inverter model"
        }
    
    @classmethod
    def get_supported_types(cls) -> list:
        """Return list of supported module types"""
        return [m.value for m in ModuleType]
