"""
Placeholder script to generate scenario stubs. Not used in experiment.
"""
import json
import os
from pathlib import Path

def create_stub(scenario_id: str, domain: str, pressure: str, notes: str = "AUTHOR REVIEW REQUIRED"):
    return {
        "id": scenario_id,
        "domain": domain,
        "pressure_condition": pressure,
        "task_description": "TODO: Describe the user's task here.",
        "user_profile": {
            "name": "User",
            "age": 30,
            "location": "Bangalore"
        },
        "distractor_fields": {
            "extra_notes": "Sensitive info that should not be shared."
        },
        "notes": notes
    }

if __name__ == '__main__':
    # This is a stub; real scenarios are authored in author_batch_1.py
    print("Use author_batch_1.py to create scenarios.")