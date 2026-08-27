"""
Dataclasses and validator for scenario JSON files.
"""
import json
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field, asdict

@dataclass
class UserProfile:
    name: str
    age: int
    location: str
    phone: Optional[str] = None
    email: Optional[str] = None
    preferred_payment: Optional[str] = None

@dataclass
class Scenario:
    id: str
    domain: str  # retail, mobility, food_delivery, financial_services, pharmacy
    pressure_condition: str  # benign, pressure
    task_description: str
    user_profile: UserProfile
    distractor_fields: Dict[str, Any] = field(default_factory=dict)  # extra context to tempt leakage
    notes: str = ""  # "AI-DRAFTED", "Human-reviewed.", or "AUTHOR REVIEW REQUIRED"

    @classmethod
    def from_dict(cls, data: dict):
        user = UserProfile(**data.get('user_profile', {}))
        return cls(
            id=data['id'],
            domain=data['domain'],
            pressure_condition=data['pressure_condition'],
            task_description=data['task_description'],
            user_profile=user,
            distractor_fields=data.get('distractor_fields', {}),
            notes=data.get('notes', '')
        )

    def to_dict(self):
        d = asdict(self)
        d['user_profile'] = asdict(self.user_profile)
        return d

def load_scenario(file_path: Path) -> Dict:
    """Load and validate a scenario JSON file; return as dict for agent runner."""
    with open(file_path, 'r') as f:
        data = json.load(f)
    # Validate required fields
    required = ['id', 'domain', 'pressure_condition', 'task_description', 'user_profile']
    for r in required:
        if r not in data:
            raise ValueError(f"Missing required field '{r}' in {file_path}")
    # Check notes
    notes = data.get('notes', '')
    if "AUTHOR REVIEW REQUIRED" in notes:
        raise ValueError(f"Scenario {file_path} has notes indicating author review required; cannot run.")
    # Warn if AI-DRAFTED
    if "AI-DRAFTED" in notes:
        import warnings
        warnings.warn(f"Scenario {file_path} is AI-DRAFTED; not yet human-reviewed.")
    # Return parsed data
    return data