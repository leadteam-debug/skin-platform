"""Build complete PVLib-ready profile from assumptions"""
from assumptions.schema import AssumptionBundle
from technical.resolution.temperature import TemperatureResolver

class PVLibProfile:
    """Engine-ready parameters for PVLib simulation"""
    
    def __init__(self, bundle: AssumptionBundle):
        self.bundle = bundle
        self._validate_supported()
    
    def _validate_supported(self):
        """Fail fast if unsupported assumptions"""
        # Check module type is supported by our resolver
        module_type = self.bundle.technology.module_type.value
        supported = ['mono_si', 'poly_si', 'cdte', 'cigs']
        
        if module_type not in supported:
            raise ValueError(
                f"Unsupported module type: {module_type}. "
                f"Supported: {supported}"
            )
    
    def to_dict(self) -> dict:
        """Export as dict for PVSimulator consumption"""
        tech = self.bundle.technology
        site = self.bundle.site
        losses = self.bundle.losses
        
        # Resolve temperature parameters
        temp_params = TemperatureResolver.resolve_sapm_parameters(tech.module_type.value)
        
        return {
            # Site parameters
            "latitude": site.latitude,
            "longitude": site.longitude,
            "altitude": site.elevation,
            "albedo": site.albedo,
            
            # System parameters
            "module_type": tech.module_type.value,
            "module_tilt": tech.module_tilt,
            "module_azimuth": tech.module_azimuth,
            "capacity_mw_dc": tech.capacity_dc_mw,
            "inverter_efficiency": tech.inverter_efficiency,
            
            # Loss parameters
            "soiling_loss": losses.soiling,
            "shading_loss": losses.shading,
            "mismatch_loss": losses.mismatch,
            "wiring_loss": losses.wiring,
            "availability_loss": losses.availability,
            
            # Temperature model
            "temperature_model": tech.temperature_model.value,
            "sapm_a": temp_params["a"],
            "sapm_b": temp_params["b"],
            "sapm_deltaT": temp_params["deltaT"],
            "temp_source": temp_params["source"],
            
            # Metadata
            "bundle_id": self.bundle.bundle_id,
            "bundle_version": self.bundle.version,
            "resolved_at": self.bundle.created_at.isoformat(),
        }
    
    def __repr__(self):
        return f"<PVLibProfile bundle={self.bundle.bundle_id} v{self.bundle.version}>"
