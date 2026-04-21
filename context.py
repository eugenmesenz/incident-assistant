"""
System context and knowledge base for incident analysis.
Contains hardcoded information about the system architecture and past incidents.
"""

SYSTEM_COMPONENTS = {
    "api-gateway": {
        "description": "Routes HTTP requests to appropriate services",
        "dependencies": ["auth-service"]
    },
    "auth-service": {
        "description": "Handles authentication and token validation",
        "dependencies": []
    },
    "payment-service": {
        "description": "Processes payment transactions",
        "dependencies": ["external payment providers"]
    },
    "billing-service": {
        "description": "Manages billing and account balances",
        "dependencies": ["PostgreSQL"]
    },
    "notification-service": {
        "description": "Sends email and SMS notifications",
        "dependencies": ["SMTP", "SMS gateway"]
    },
    "reporting-service": {
        "description": "Generates reports with heavy database queries",
        "dependencies": ["PostgreSQL"]
    }
}

SYSTEM_NOTES = [
    "Centralized logging via ELK stack",
    "PostgreSQL database backend",
    "Payment-service depends on external providers",
    "Notification-service depends on SMTP and SMS gateways",
    "Reporting-service can overload the database with heavy queries"
]

PAST_INCIDENTS = [
    {
        "title": "Payment timeouts due to external provider",
        "description": "Payment transactions failing with timeouts",
        "root_cause": "External payment provider had performance issues",
        "resolution": "Added timeout handling and fallback providers"
    },
    {
        "title": "Slow payments caused by DB load",
        "description": "Payment processing becoming increasingly slow",
        "root_cause": "Reporting-service overloading database with heavy queries",
        "resolution": "Implemented query optimization and resource quotas"
    },
    {
        "title": "Missing emails",
        "description": "Users not receiving notification emails",
        "root_cause": "SMTP server issues and connection failures",
        "resolution": "Added email queue with retry mechanism"
    },
    {
        "title": "Auth failures",
        "description": "Users unable to log in",
        "root_cause": "Invalid or expired tokens in auth-service",
        "resolution": "Improved token validation and refresh logic"
    }
]


def get_system_context() -> str:
    """
    Build a formatted string containing all system context information.
    
    Returns:
        str: Formatted system context for use in prompts
    """
    components_info = "\n".join(
        f"- {name}: {info['description']}"
        for name, info in SYSTEM_COMPONENTS.items()
    )
    
    notes_info = "\n".join(f"- {note}" for note in SYSTEM_NOTES)
    
    incidents_info = "\n".join(
        f"- {inc['title']}: {inc['description']}"
        for inc in PAST_INCIDENTS
    )
    
    return f"""SYSTEM ARCHITECTURE:
{components_info}

SYSTEM NOTES:
{notes_info}

PAST INCIDENTS:
{incidents_info}"""
