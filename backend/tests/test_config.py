import pytest
from backend.app.core.config import settings

class TestConfig:
    def test_settings_exist(self):
        assert settings is not None
    
    def test_database_url(self):
        assert hasattr(settings, 'DATABASE_URL')
        assert settings.DATABASE_URL is not None
    
    def test_secret_key(self):
        assert hasattr(settings, 'SECRET_KEY')
        assert settings.SECRET_KEY is not None
    
    def test_api_v1_str(self):
        assert hasattr(settings, 'API_V1_STR')
        assert settings.API_V1_STR == "/api/v1"

