"""
Orchestrator for the incident analysis pipeline.
Coordinates all steps: context loading, prompt construction, LLM call, validation, and retry logic.
"""

import logging
from typing import Dict, Any

from context import get_system_context
from prompts import get_system_prompt, get_user_prompt, get_retry_prompt
from validator import validate_incident_response, clean_json_response, ValidationError
from llm_client import LLMClient


# Configure logging
logging.basicConfig(
    level=logging.CRITICAL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class IncidentAnalyzer:
    """Orchestrates the incident analysis pipeline."""
    
    def __init__(self, llm_client: LLMClient, max_retries: int = 2):
        """
        Initialize the analyzer.
        
        Args:
            llm_client: LLMClient instance for API calls
            max_retries: Maximum number of retries on validation failure (default: 2)
        """
        self.llm_client = llm_client
        self.max_retries = max_retries
        self.system_context = None
        self.system_prompt = None
    
    def _load_context(self) -> None:
        """Load system context and prepare prompts."""
        logger.info("Loading system context...")
        self.system_context = get_system_context()
        self.system_prompt = get_system_prompt(self.system_context)
        logger.info("Context loaded successfully")
    
    def _construct_user_prompt(self, incident_description: str, is_retry: bool = False) -> str:
        """
        Construct user prompt.
        
        Args:
            incident_description: The incident to analyze
            is_retry: Whether this is a retry attempt
            
        Returns:
            str: User prompt
        """
        if is_retry:
            logger.info("Using stricter retry prompt")
            return get_retry_prompt(incident_description)
        return get_user_prompt(incident_description)
    
    def _call_llm(self, user_prompt: str) -> str:
        """
        Call the LLM.
        
        Args:
            user_prompt: The user prompt
            
        Returns:
            str: LLM response
            
        Raises:
            Exception: If LLM call fails
        """
        logger.info("Calling LLM...")
        response = self.llm_client.call(self.system_prompt, user_prompt)
        logger.info("LLM response received")
        return response
    
    def _validate_and_parse(self, response_text: str) -> Dict[str, Any]:
        """
        Validate and parse LLM response.
        
        Args:
            response_text: Raw response from LLM
            
        Returns:
            Dict: Parsed and validated JSON response
            
        Raises:
            ValidationError: If validation fails
        """
        # Clean response (remove markdown wrappers if present)
        cleaned = clean_json_response(response_text)
        logger.debug(f"Cleaned response: {cleaned[:100]}...")
        
        # Validate
        is_valid, parsed = validate_incident_response(cleaned)
        if is_valid:
            logger.info("Response validated successfully")
        return parsed
    
    def analyze(self, incident_description: str) -> Dict[str, Any]:
        """
        Analyze an incident with full pipeline and retry logic.
        
        Pipeline steps:
        1. Load context
        2. Construct prompt
        3. Call LLM
        4. Validate output
        5. Retry on failure (up to max_retries times)
        
        Args:
            incident_description: The incident to analyze
            
        Returns:
            Dict: Structured incident analysis
            
        Raises:
            Exception: If all retry attempts fail
        """
        logger.info("Starting incident analysis pipeline")
        logger.info(f"Incident: {incident_description[:100]}...")
        
        # Step 1: Load context
        if not self.system_context:
            self._load_context()
        
        # Step 2-4: Try initial analysis
        attempt = 0
        last_error = None
        
        while attempt <= self.max_retries:
            try:
                logger.info(f"Attempt {attempt + 1}/{self.max_retries + 1}")
                
                # Step 2: Construct prompt
                user_prompt = self._construct_user_prompt(
                    incident_description,
                    is_retry=(attempt > 0)
                )
                
                # Step 3: Call LLM
                response_text = self._call_llm(user_prompt)
                
                # Step 4: Validate
                result = self._validate_and_parse(response_text)
                
                logger.info("Analysis completed successfully")
                return result
                
            except ValidationError as e:
                last_error = e
                logger.warning(f"Validation error on attempt {attempt + 1}: {str(e)}")
                attempt += 1
                
                if attempt <= self.max_retries:
                    logger.info(f"Retrying... ({attempt}/{self.max_retries})")
                    continue
                else:
                    raise Exception(
                        f"Failed to get valid response after {self.max_retries + 1} attempts. "
                        f"Last error: {str(last_error)}"
                    ) from last_error
            
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")
                raise


def create_analyzer(llm_client: LLMClient, max_retries: int = 2) -> IncidentAnalyzer:
    """
    Factory function to create an analyzer.
    
    Args:
        llm_client: LLMClient instance
        max_retries: Maximum retries
        
    Returns:
        IncidentAnalyzer: Initialized analyzer
    """
    return IncidentAnalyzer(llm_client, max_retries=max_retries)
