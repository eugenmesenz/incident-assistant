"""
JSON validation for incident analysis output.
Ensures response matches required schema and data types.
"""

import json
from typing import Tuple, Dict, Any, List


class ValidationError(Exception):
    """Raised when validation fails."""
    pass


def validate_incident_response(json_str: str) -> Tuple[bool, Dict[str, Any]]:
    """
    Validate incident analysis response.
    
    Args:
        json_str: Raw JSON string from LLM
        
    Returns:
        Tuple of (is_valid, parsed_response)
        
    Raises:
        ValidationError: If validation fails
    """
    # Step 1: Parse JSON
    try:
        response = json.loads(json_str)
    except json.JSONDecodeError as e:
        raise ValidationError(f"Invalid JSON: {str(e)}") from e
    
    # Step 2: Validate required top-level fields
    required_fields = {"category", "summary", "severity", "hypotheses"}
    missing_fields = required_fields - set(response.keys())
    if missing_fields:
        raise ValidationError(f"Missing required fields: {missing_fields}")
    
    # Step 3: Validate field types
    if not isinstance(response.get("category"), str):
        raise ValidationError("'category' must be a string")
    
    if not isinstance(response.get("summary"), str):
        raise ValidationError("'summary' must be a string")
    
    if not isinstance(response.get("severity"), str):
        raise ValidationError("'severity' must be a string")
    
    if not isinstance(response.get("hypotheses"), list):
        raise ValidationError("'hypotheses' must be a list")
    
    # Step 4: Validate severity value
    valid_severities = {"low", "medium", "high"}
    if response["severity"].lower() not in valid_severities:
        raise ValidationError(
            f"'severity' must be one of {valid_severities}, got: {response['severity']}"
        )
    
    # Step 5: Validate hypotheses structure
    hypotheses = response["hypotheses"]
    if len(hypotheses) == 0:
        raise ValidationError("'hypotheses' list cannot be empty")
    
    for idx, hypothesis in enumerate(hypotheses):
        if not isinstance(hypothesis, dict):
            raise ValidationError(f"Hypothesis {idx} is not a dictionary")
        
        required_hyp_fields = {"title", "reasoning", "next_steps"}
        missing_hyp_fields = required_hyp_fields - set(hypothesis.keys())
        if missing_hyp_fields:
            raise ValidationError(
                f"Hypothesis {idx} missing fields: {missing_hyp_fields}"
            )
        
        if not isinstance(hypothesis.get("title"), str):
            raise ValidationError(f"Hypothesis {idx} 'title' must be a string")
        
        if not isinstance(hypothesis.get("reasoning"), str):
            raise ValidationError(f"Hypothesis {idx} 'reasoning' must be a string")
        
        if not isinstance(hypothesis.get("next_steps"), list):
            raise ValidationError(f"Hypothesis {idx} 'next_steps' must be a list")
        
        # Validate next_steps items are strings
        for step_idx, step in enumerate(hypothesis["next_steps"]):
            if not isinstance(step, str):
                raise ValidationError(
                    f"Hypothesis {idx}, next_steps[{step_idx}] must be a string"
                )
    
    # Step 6: Validate field values are non-empty
    if not response["category"].strip():
        raise ValidationError("'category' cannot be empty")
    
    if not response["summary"].strip():
        raise ValidationError("'summary' cannot be empty")
    
    for idx, hypothesis in enumerate(hypotheses):
        if not hypothesis["title"].strip():
            raise ValidationError(f"Hypothesis {idx} 'title' cannot be empty")
        if not hypothesis["reasoning"].strip():
            raise ValidationError(f"Hypothesis {idx} 'reasoning' cannot be empty")
        if not hypothesis["next_steps"]:
            raise ValidationError(f"Hypothesis {idx} 'next_steps' cannot be empty")
    
    return True, response


def clean_json_response(response_text: str) -> str:
    """
    Clean LLM response to extract JSON if wrapped in markdown or extra text.
    
    Args:
        response_text: Raw response from LLM
        
    Returns:
        str: Cleaned JSON string
    """
    text = response_text.strip()
    
    # Remove markdown code block markers if present
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    
    if text.endswith("```"):
        text = text[:-3]
    
    return text.strip()
