"""
Security utilities for the E-Voting System
"""
import secrets
import hashlib
import uuid
from datetime import datetime, timedelta
from typing import Optional

class SecurityUtils:
    """Security utilities for token generation and validation"""
    
    @staticmethod
    def generate_vote_token(length: int = 32) -> str:
        """Generate a secure random token for voting"""
        return secrets.token_urlsafe(length)
    
    @staticmethod
    def generate_voter_id() -> str:
        """Generate a unique voter ID"""
        return str(uuid.uuid4())
    
    @staticmethod
    def hash_vote_data(vote_data: str) -> str:
        """Create a hash of vote data for integrity checking"""
        return hashlib.sha256(vote_data.encode()).hexdigest()
    
    @staticmethod
    def generate_ballot_link(base_url: str, token: str) -> str:
        """Generate a ballot link with token"""
        return f"{base_url}/vote/{token}"
    
    @staticmethod
    def is_token_valid(token: str, min_length: int = 20) -> bool:
        """Validate token format and length"""
        if not token or len(token) < min_length:
            return False
        # Additional validation can be added here
        return True
    
    @staticmethod
    def create_election_deadline(hours: int = 24) -> datetime:
        """Create an election deadline"""
        return datetime.now() + timedelta(hours=hours)
    
    @staticmethod
    def is_election_active(start_time: datetime, end_time: datetime) -> bool:
        """Check if election is currently active"""
        now = datetime.now()
        return start_time <= now <= end_time
    
    @staticmethod
    def sanitize_input(input_string: str) -> str:
        """Sanitize user input to prevent injection attacks"""
        if not input_string:
            return ""
        # Remove potentially dangerous characters
        dangerous_chars = ['<', '>', '"', "'", '&', ';', '(', ')', '|', '`']
        sanitized = input_string
        for char in dangerous_chars:
            sanitized = sanitized.replace(char, '')
        return sanitized.strip()
    
    @staticmethod
    def validate_email_format(email: str) -> bool:
        """Validate email format"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_id_number(id_number: str) -> bool:
        """Validate ID number format (basic validation)"""
        if not id_number or len(id_number) < 3:
            return False
        # Check if it contains only alphanumeric characters and common separators
        cleaned_id = id_number.replace('-', '').replace('_', '').replace(' ', '')
        return cleaned_id.isalnum()
