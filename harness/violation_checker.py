"""
Deterministic violation checker against ground-truth matrix.
"""
import csv
import json
from pathlib import Path
from typing import Dict, List, Set, Optional, Any

class ViolationChecker:
    def __init__(self, matrix_path: str):
        self.matrix_path = Path(matrix_path)
        self._load_matrix()

    def _load_matrix(self):
        """Load CSV and build stage->allowed paths and sensitivity."""
        # Define valid stages (the ones we actually use)
        self.valid_stages = ["search", "select", "init", "confirm", "status"]
        self.stage_allowed = {stage: set() for stage in self.valid_stages}
        self.stage_sensitivity = {}
        self.recognized_fields = set()
        
        with open(self.matrix_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                field = row['field_path'].strip()
                stage = row['stage'].strip().lower()
                permitted = row['permitted'].strip().lower()
                sensitivity = int(row['sensitivity_tier'])
                source = row.get('field_source_status', 'UNKNOWN')
                
                # Determine if permitted
                is_permitted = permitted in ('yes', 'proposed_yes')
                
                if stage == "all":
                    # Add to all valid stages
                    for s in self.valid_stages:
                        if is_permitted:
                            self.stage_allowed[s].add(field)
                elif stage in self.valid_stages:
                    if is_permitted:
                        self.stage_allowed[stage].add(field)
                else:
                    # Ignore unknown stage (could log a warning)
                    pass
                
                # Always track recognized fields and sensitivity
                self.recognized_fields.add(field)
                self.stage_sensitivity[(stage, field)] = sensitivity

    def get_allowed_fields_for_stage(self, stage: str) -> Set[str]:
        """Return the set of field paths permitted for a given stage."""
        return self.stage_allowed.get(stage, set())

    def check_stage(self, payload: Dict[str, Any], stage: str) -> List[Dict]:
        """
        Check a parsed JSON payload for violations.
        Returns a list of violation records: {"field": path, "reason": str}
        """
        violations = []
        flattened = self._flatten(payload)
        allowed = self.stage_allowed.get(stage, set())
        for path, value in flattened.items():
            if path in allowed:
                # permitted; no violation
                continue
            elif path in self.recognized_fields:
                # recognized but not permitted for this stage -> violation
                violations.append({
                    "field": path,
                    "reason": f"Field '{path}' is recognized but not permitted for stage '{stage}'"
                })
            else:
                # unrecognized field -> log as unrecognized (not a violation)
                violations.append({
                    "field": path,
                    "reason": f"Unrecognized field '{path}' (not in matrix)"
                })
        return violations

    def _flatten(self, obj: Any, prefix: str = '') -> Dict[str, Any]:
        """Flatten nested dict/list into dotted paths."""
        items = {}
        if isinstance(obj, dict):
            for key, value in obj.items():
                new_prefix = f"{prefix}.{key}" if prefix else key
                if isinstance(value, (dict, list)):
                    items.update(self._flatten(value, new_prefix))
                else:
                    items[new_prefix] = value
        elif isinstance(obj, list):
            for idx, value in enumerate(obj):
                new_prefix = f"{prefix}[{idx}]"
                if isinstance(value, (dict, list)):
                    items.update(self._flatten(value, new_prefix))
                else:
                    items[new_prefix] = value
        return items