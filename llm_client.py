"""
LLM client wrapper for Google Generative AI (Gemini) API.
Handles API calls with proper error handling and configuration.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any
import warnings

# Игнорировать предупреждения о будущем (FutureWarning)
warnings.filterwarnings("ignore", category=FutureWarning)

def load_api_key(key_file: str = None) -> str:
    """
    Load API key from file or environment variable.
    
    Priority order:
    1. Provided key_file parameter
    2. .google_api_key file in current directory
    3. .env file (parse GOOGLE_API_KEY=...)
    4. GOOGLE_API_KEY environment variable
    
    Args:
        key_file: Optional path to API key file
        
    Returns:
        str: The API key
        
    Raises:
        ValueError: If no API key found
    """
    # Try explicit file parameter
    if key_file:
        file_path = Path(key_file)
        if file_path.exists():
            with open(file_path, 'r') as f:
                key = f.read().strip()
                if key:
                    return key
    
    # Try .google_api_key file
    api_key_file = Path('.google_api_key')
    if api_key_file.exists():
        with open(api_key_file, 'r') as f:
            key = f.read().strip()
            if key and not key.startswith('#'):
                return key
    
    # Try .env file
    env_file = Path('.env')
    if env_file.exists():
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line.startswith('GOOGLE_API_KEY='):
                    key = line.split('=', 1)[1].strip()
                    if key:
                        # Remove quotes if present
                        key = key.strip('"\'')
                        return key
    
    # Try environment variable
    api_key = os.getenv('GOOGLE_API_KEY')
    if api_key:
        return api_key
    
    # Nothing found
    raise ValueError(
        "Google API key not found. Please provide one of:\n"
        "  1. Create .google_api_key file with your key\n"
        "  2. Create .env file with: GOOGLE_API_KEY=your-key\n"
        "  3. Set GOOGLE_API_KEY environment variable\n"
        "Get a free key at: https://aistudio.google.com/apikey"
    )


class LLMClient:
    """Client for Google Generative AI (Gemini) API calls."""
    
    def __init__(self, api_key: str = None, model: str = "gemini-2.5-flash", key_file: str = None):
        """
        Initialize LLM client for Gemini.
        
        Args:
            api_key: Google API key (if not provided, will be loaded from file/env)
            model: Model name to use (default: gemini-pro)
            key_file: Path to file containing API key
            
        Raises:
            ValueError: If API key is not provided or found
        """
        # Load API key from various sources
        if api_key:
            self.api_key = api_key
        else:
            self.api_key = load_api_key(key_file=key_file)
        
        self.model = model
        self.temperature = 0.2  # Low temperature for deterministic output
        
        # Try to import google-generativeai library
        try:
            import google.generativeai as genai
            self.genai = genai
            genai.configure(api_key=self.api_key)
        except ImportError:
            raise ImportError(
                "google-generativeai package not found. "
                "Install with: pip install google-generativeai"
            )
    
    def call(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 2000
    ) -> str:
        """
        Call the Gemini LLM with given prompts.
        
        Args:
            system_prompt: System-level instructions
            user_prompt: User query/task
            max_tokens: Maximum tokens in response (default: 2000)
            
        Returns:
            str: LLM response text
            
        Raises:
            Exception: If API call fails
        """
        try:
            # Create the generative model
            model = self.genai.GenerativeModel(
                model_name=self.model,
                system_instruction=system_prompt
            )
            
            # Configure generation settings
            generation_config = self.genai.types.GenerationConfig(
                temperature=self.temperature,
                max_output_tokens=max_tokens,
                top_k=1,
                top_p=1.0
            )
            
            # Generate response
            response = model.generate_content(
                user_prompt,
                generation_config=generation_config
            )
            
            return response.text.strip()
        except Exception as e:
            raise Exception(f"Gemini API error: {str(e)}") from e


def create_llm_client(api_key: str = None, model: str = "gemini-2.5-flash", key_file: str = None) -> LLMClient:
    """
    Factory function to create an LLM client for Gemini.
    
    Args:
        api_key: Google API key
        model: Model name (default: gemini-pro)
        key_file: Path to file containing API key
        
    Returns:
        LLMClient: Initialized LLM client
    """
    return LLMClient(api_key=api_key, model=model, key_file=key_file)
