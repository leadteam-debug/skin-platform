"""Validate assumption bundles against business rules"""
from typing import List, Tuple
from assumptions.schema import AssumptionBundle

class AssumptionValidator:
    """Ensures assumptions are complete and consistent"""
    
    @staticmethod
    def validate(bundle: AssumptionBundle) -> Tuple[bool, List[str]]:
        errors = []
        
        if abs(bundle.site.latitude) > 90:
            errors.append(f"Invalid latitude: {bundle.site.latitude}")
        if abs(bundle.site.longitude) > 180:
            errors.append(f"Invalid longitude: {bundle.site.longitude}")
        
        if bundle.technology.capacity_dc_mw <= 0:
            errors.append(f"Capacity must be >0: {bundle.technology.capacity_dc_mw}")
        
        if bundle.technology.module_tilt < 0 or bundle.technology.module_tilt > 90:
            errors.append(f"Tilt must be 0-90°: {bundle.technology.module_tilt}")
        
        total_loss = bundle.losses.total_loss_percent()
        if total_loss < 0.05 or total_loss > 0.30:
            errors.append(f"Total loss {total_loss:.1%} outside reasonable range (5-30%)")
        
        if bundle.weather.source.value == "custom" and not bundle.weather.source_url:
            errors.append("Custom weather source requires source_url")
        
        return len(errors) == 0, errors

class AssumptionDiff:
    """Compare two assumption versions"""
    
    @staticmethod
    def diff(older: AssumptionBundle, newer: AssumptionBundle) -> dict:
        changes = {
            "version": f"{older.version} → {newer.version}",
            "changed_fields": []
        }
        
        # Compare all fields in SiteAssumptions
        for field_name in ['name', 'latitude', 'longitude', 'elevation', 'timezone', 'albedo']:
            old_val = getattr(older.site, field_name, None)
            new_val = getattr(newer.site, field_name, None)
            if old_val != new_val:
                changes["changed_fields"].append(f"site.{field_name}: {old_val} → {new_val}")
        
        # Compare all fields in TechnologyAssumptions
        tech_fields = ['module_type', 'module_tilt', 'module_azimuth', 'capacity_dc_mw', 
                       'inverter_type', 'inverter_efficiency', 'mounting_type', 'temperature_model']
        for field_name in tech_fields:
            old_val = getattr(older.technology, field_name, None)
            new_val = getattr(newer.technology, field_name, None)
            if old_val != new_val:
                changes["changed_fields"].append(f"technology.{field_name}: {old_val} → {new_val}")
        
        # Compare loss percentages
        old_loss = older.losses.total_loss_percent()
        new_loss = newer.losses.total_loss_percent()
        if abs(old_loss - new_loss) > 0.001:
            changes["changed_fields"].append(f"losses.total_percent: {old_loss:.3f} → {new_loss:.3f}")
        
        # Compare degradation rate
        old_degradation = older.losses.degradation_annual
        new_degradation = newer.losses.degradation_annual
        if old_degradation != new_degradation:
            changes["changed_fields"].append(f"losses.degradation_annual: {old_degradation} → {new_degradation}")
        
        # Compare weather source
        if older.weather.source != newer.weather.source:
            changes["changed_fields"].append(f"weather.source: {older.weather.source} → {newer.weather.source}")
        
        return changes
