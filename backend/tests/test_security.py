import pytest
from backend.app.core.security import get_password_hash, verify_password

class TestPasswordHashing:
    def test_password_hashing(self):
        password = "testpassword123"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert len(hashed) == 64
        assert isinstance(hashed, str)
    
    def test_password_verification_correct(self):
        password = "testpassword123"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_password_verification_incorrect(self):
        password = "testpassword123"
        wrong_password = "wrongpassword"
        hashed = get_password_hash(password)
        
        assert verify_password(wrong_password, hashed) is False
    
    def test_password_hashing_consistency(self):
        password = "testpassword123"
        hashed1 = get_password_hash(password)
        hashed2 = get_password_hash(password)
        
        assert hashed1 == hashed2
    
    def test_different_passwords_different_hashes(self):
        password1 = "password1"
        password2 = "password2"
        hashed1 = get_password_hash(password1)
        hashed2 = get_password_hash(password2)
        
        assert hashed1 != hashed2

