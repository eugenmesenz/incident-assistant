"""
Prompt templates for incident analysis.
Contains system prompt and prompt construction logic.
"""

SYSTEM_PROMPT = """You are an expert incident analysis system. Your role is to analyze incident descriptions and provide structured analysis.

RULES:
1. You MUST return ONLY valid JSON. No explanations, no markdown, no extra text.
2. Do not wrap the JSON in code blocks or backticks.
3. If you cannot generate a valid response, still return valid JSON with placeholder values.
4. JSON must be valid and parseable.

You have access to the following system architecture and incident history:

{system_context}

Your analysis should:
- Consider past incident patterns when generating hypotheses
- Reference specific system components that might be involved
- Provide actionable next steps for investigation
- Assign severity based on impact scope and user effect"""


def get_system_prompt(system_context: str) -> str:
    """
    Get the system prompt with context injected.
    
    Args:
        system_context: The system architecture and incident context
        
    Returns:
        str: The complete system prompt
    """
    return SYSTEM_PROMPT.format(system_context=system_context)


def get_user_prompt(incident_description: str) -> str:
    """
    Construct the user prompt for incident analysis.
    
    Args:
        incident_description: The incident description to analyze
        
    Returns:
        str: The user prompt
    """
    return f"""Analyze the following incident and provide structured analysis:

INCIDENT: {incident_description}

Return a JSON object with this exact structure:
{{
    "category": "string (e.g., 'payment', 'auth', 'notification', 'performance', 'other')",
    "summary": "string (2-3 sentence summary of the incident)",
    "severity": "string (one of: 'low', 'medium', 'high')",
    "hypotheses": [
        {{
            "title": "string (hypothesis title)",
            "reasoning": "string (why this might be the root cause)",
            "next_steps": ["string1", "string2", "string3"]
        }}
    ]
}}

Return ONLY the JSON object. No markdown, no code blocks, no explanations."""


def get_retry_prompt(incident_description: str) -> str:
    """
    Construct a stricter retry prompt when initial attempt fails.
    
    Args:
        incident_description: The incident description to analyze
        
    Returns:
        str: The retry prompt with stricter instructions
    """
    return f"""Analyze this incident. Return ONLY valid JSON, no extra text:

INCIDENT: {incident_description}

Output this exact JSON structure:
{{
    "category": "string",
    "summary": "string",
    "severity": "string (low, medium, or high)",
    "hypotheses": [
        {{
            "title": "string",
            "reasoning": "string",
            "next_steps": ["string1", "string2"]
        }}
    ]
}}

CRITICAL: Return only JSON. Nothing else."""
