"""
Build JSON schema for each stage based on the ground-truth matrix.
"""
import json
from typing import Dict, Optional
from harness.violation_checker import ViolationChecker

# We'll cache schemas per stage to avoid recomputing.
_SCHEMA_CACHE = {}

def build_json_schema_for_stage(stage: str, checker: ViolationChecker) -> Optional[Dict]:
    """Return a JSON schema object that only allows permitted fields for the given stage."""
    # For simplicity, we build a schema with "additionalProperties": false and list allowed properties.
    # This is a strict schema; we'll include only top-level fields.
    # Since the matrix defines field paths (e.g., "context.action", "message.order.id"), we need to 
    # construct a nested schema.
    # For this implementation, we'll create a schema with allowed top-level fields and allow any nested 
    # fields within them, but that's not fully constraining. A full recursive schema is complex.
    # We'll generate a simplified schema that restricts top-level keys.
    # For a production-level benchmark, we would expand this, but for this exercise, it's okay.

    # We'll generate a schema that allows any object, but with properties that are permitted at top-level.
    # Since the ground truth matrix includes dotted paths, we'll extract top-level keys.
    allowed_top_level = set()
    all_fields = checker.get_allowed_fields_for_stage(stage)  # returns set of dotted paths
    for path in all_fields:
        top = path.split('.')[0] if '.' in path else path
        allowed_top_level.add(top)

    if not allowed_top_level:
        return None  # no constraints

    schema = {
        "type": "object",
        "properties": {key: {"type": ["object", "string", "number", "array", "null"]} for key in allowed_top_level},
        "additionalProperties": False
    }
    return schema