"""Intelligent result caching - avoid recomputation"""
import hashlib
import pickle
from pathlib import Path
from functools import wraps
from datetime import datetime, timedelta

class TechnicalCache:
    """Cache simulation results with versioning"""
    
    def __init__(self, cache_dir="/tmp/skin_cache", max_age_days=7):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.max_age = timedelta(days=max_age_days)
    
    def _make_key(self, weather, site, system):
        """Create unique hash from inputs"""
        content = f"{weather.source}_{weather.latitude}_{weather.longitude}_{site.name}_{system.capacity_dc}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def get(self, weather, site, system):
        """Retrieve cached result if valid"""
        key = self._make_key(weather, site, system)
        cache_file = self.cache_dir / f"{key}.pkl"
        
        if cache_file.exists():
            age = datetime.now() - datetime.fromtimestamp(cache_file.stat().st_mtime)
            if age < self.max_age:
                with open(cache_file, 'rb') as f:
                    return pickle.load(f)
        return None
    
    def set(self, weather, site, system, results):
        """Store results in cache"""
        key = self._make_key(weather, site, system)
        cache_file = self.cache_dir / f"{key}.pkl"
        with open(cache_file, 'wb') as f:
            pickle.dump(results, f)
        print(f"📦 Cached: {key[:8]}...")

# Decorator for automatic caching
def cached_technical(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        cache = TechnicalCache()
        # Extract weather, site, system from args
        result = cache.get(args[1], args[2], args[3]) if len(args) > 3 else None
        if result is None:
            result = func(*args, **kwargs)
            if len(args) > 3:
                cache.set(args[1], args[2], args[3], result)
        return result
    return wrapper
