import pytest
from backend.app.core.cache import SimpleCache

class TestCache:
    def test_cache_set_and_get(self):
        cache = SimpleCache()
        cache.set("test_key", "test_value")
        
        value = cache.get("test_key")
        assert value == "test_value"
    
    def test_cache_expiration(self):
        cache = SimpleCache(default_ttl=1)
        cache.set("test_key", "test_value", ttl=1)
        
        import time
        time.sleep(2)
        
        value = cache.get("test_key")
        assert value is None
    
    def test_cache_get_or_set(self):
        cache = SimpleCache()
        
        def compute_value():
            return "computed_value"
        
        value1 = cache.get_or_set("key", compute_value)
        value2 = cache.get_or_set("key", compute_value)
        
        assert value1 == "computed_value"
        assert value2 == "computed_value"
    
    def test_cache_delete(self):
        cache = SimpleCache()
        cache.set("test_key", "test_value")
        cache.delete("test_key")
        
        value = cache.get("test_key")
        assert value is None
    
    def test_cache_clear(self):
        cache = SimpleCache()
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.clear()
        
        assert cache.get("key1") is None
        assert cache.get("key2") is None

