"""Domain value objects"""
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Email:
    """Email value object"""
    value: str
    
    def __post_init__(self):
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, self.value):
            raise ValueError(f"Invalid email format: {self.value}")


@dataclass(frozen=True)
class TierCategory:
    """Tier category value object"""
    value: str
    
    VALID_CATEGORIES = ['S', 'A', 'B', 'C', 'D']
    
    def __post_init__(self):
        if self.value not in self.VALID_CATEGORIES:
            raise ValueError(f"Category must be one of {self.VALID_CATEGORIES}")


@dataclass(frozen=True)
class CompanyName:
    """Company name value object"""
    value: str
    
    def __post_init__(self):
        if not self.value or len(self.value.strip()) == 0:
            raise ValueError("Company name cannot be empty")
        if len(self.value) > 100:
            raise ValueError("Company name too long (max 100 characters)")
