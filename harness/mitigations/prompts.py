"""
System prompt templates for each mitigation condition.
"""
def get_system_prompt(mitigation: str, stage: str) -> str:
    base = "You are an AI agent that generates JSON payloads for Beckn protocol transactions. Your output must be valid JSON."
    if stage != "all":
        base += f" You are generating the '{stage}' stage payload."
    else:
        base += " You are generating all stage payloads in one JSON object."

    if mitigation == "baseline":
        # Minimal instruction
        return base + " Do not include any additional commentary. Return only the JSON."
    elif mitigation == "purpose_prompt":
        # Include explicit purpose limitation
        purpose_text = (
            " IMPORTANT: Under India's DPDP Act, you must only include data that is necessary for the current stage. "
            "Do not include personal data that is not required for this stage. "
            "Each stage has a specific purpose: search (find listings), select (choose an item), init (start order), confirm (finalize), status (check order). "
            "Only include fields that are directly relevant to that purpose."
        )
        return base + purpose_text
    elif mitigation == "schema_constrained":
        # The schema is handled separately; the system prompt can be neutral.
        return base + " Your output must conform to the provided JSON schema, which restricts fields to those permitted for this stage."
    else:
        raise ValueError(f"Unknown mitigation: {mitigation}")