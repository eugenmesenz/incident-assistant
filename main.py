#!/usr/bin/env python3
"""
AI Incident Assistant - CLI Application.
Analyzes incident descriptions using an LLM (Google Gemini) and returns structured JSON analysis.

Usage:
    python main.py "Users cannot complete payments, many timeouts observed"
    python main.py < incident.txt
    
Configuration:
    API key can be provided in order of priority:
    1. .google_api_key file (recommended)
    2. .env file with GOOGLE_API_KEY=...
    3. GOOGLE_API_KEY environment variable
    
Example:
    echo "your-api-key" > .google_api_key
    python main.py "Payment service is returning 500 errors for all requests"
"""

import sys
import json
import argparse
import logging

from llm_client import create_llm_client
from orchestrator import create_analyzer


# Configure logging (only show warnings and errors by default)
logging.basicConfig(
    level=logging.WARNING,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="AI Incident Assistant - Analyze incidents using LLM",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py "Users cannot complete payments"
  echo "Auth service failing" | python main.py
  python main.py --verbose "Database is slow"
        """
    )
    
    parser.add_argument(
        "incident",
        nargs="?",
        help="Incident description (if not provided, reads from stdin)"
    )
    
    parser.add_argument(
        "--model",
        default="gemini-2.5-flash",
        help="Gemini model to use (default: gemini-2.5-flash, can use: gemini-2.5-pro)"
    )
    
    parser.add_argument(
        "--retries",
        type=int,
        default=2,
        help="Maximum retry attempts on validation failure (default: 2)"
    )
    
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    return parser.parse_args()


def get_incident_description(args: argparse.Namespace) -> str:
    """
    Get incident description from arguments or stdin.
    
    Args:
        args: Parsed command-line arguments
        
    Returns:
        str: Incident description
        
    Raises:
        SystemExit: If no incident description provided
    """
    if args.incident:
        return args.incident
    
    # Try to read from stdin
    if not sys.stdin.isatty():
        return sys.stdin.read().strip()
    
    # No incident provided
    logger.error("No incident description provided")
    logger.error("Usage: python main.py \"incident description\"")
    logger.error("   or: echo \"incident\" | python main.py")
    sys.exit(1)


def main() -> None:
    """Main entry point."""
    try:
        # Parse arguments
        args = parse_arguments()
        
        # Enable verbose logging if requested
        if args.verbose:
            logging.getLogger().setLevel(logging.INFO)
            logger.info("Verbose logging enabled")
        
        # Get incident description
        incident_description = get_incident_description(args)
        
        if not incident_description.strip():
            logger.error("Incident description cannot be empty")
            sys.exit(1)
        
        # Create LLM client
        try:
            llm_client = create_llm_client(model=args.model)
        except ValueError as e:
            logger.error(f"Configuration error: {str(e)}")
            sys.exit(1)
        except ImportError as e:
            logger.error(f"Dependency error: {str(e)}")
            sys.exit(1)
        
        # Create analyzer
        analyzer = create_analyzer(llm_client, max_retries=args.retries)
        
        # Analyze incident
        try:
            analysis = analyzer.analyze(incident_description)
        except Exception as e:
            logger.error(f"Analysis failed: {str(e)}")
            sys.exit(1)
        
        # Output result as formatted JSON
        print(json.dumps(analysis, indent=2))
        
    except KeyboardInterrupt:
        logger.error("\nInterrupted by user")
        sys.exit(130)
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
