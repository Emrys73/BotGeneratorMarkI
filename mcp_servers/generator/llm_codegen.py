"""LLM-powered code generator for creating real bot implementations."""

import logging
import os
from typing import Dict, Any, Optional, List
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))

# Import the existing LLM service
from bot_generator.services.llm_service import LLMService

logger = logging.getLogger(__name__)


class LLMCodeGenerator:
    """Generate production-quality code using LLM."""
    
    def __init__(
        self,
        provider: str = None,
        api_key: str = None,
        model: str = None
    ):
        """
        Initialize LLM code generator.
        
        Args:
            provider: LLM provider (gemini, openai, claude)
            api_key: API key for the provider
            model: Model name/ID
        """
        # Get config from parameters or environment
        self.provider = provider or os.getenv("CODEGEN_LLM_PROVIDER") or os.getenv("LLM_PROVIDER", "gemini")
        self.api_key = api_key or os.getenv("CODEGEN_LLM_API_KEY") or os.getenv("LLM_API_KEY")
        self.model = model or os.getenv("CODEGEN_LLM_MODEL") or os.getenv("LLM_MODEL", "gemini-2.5-flash")
        
        # Ollama doesn't require API key
        if not self.api_key and self.provider != "ollama":
            raise ValueError("LLM API key not provided. Set CODEGEN_LLM_API_KEY or LLM_API_KEY")
        
        # Initialize LLM service with direct parameters (no env pollution!)
        self.llm = LLMService(
            provider=self.provider,
            api_key=self.api_key,
            model=self.model
        )
        logger.info(f"Initialized LLM code generator: {self.provider}/{self.model}")
    
    async def generate_handler(
        self,
        command_name: str,
        bot_type: str,
        description: str,
        architecture: Dict[str, Any],
        features: List[str] = None
    ) -> str:
        """
        Generate a complete handler implementation.
        
        Args:
            command_name: Name of the command (e.g., "add", "list")
            bot_type: Type of bot (e.g., "expense_tracker")
            description: Description of what the handler should do
            architecture: Bot architecture details
            features: List of required features
            
        Returns:
            Complete Python code for the handler
        """
        from .prompts.handler_prompts import create_handler_prompt
        
        prompt = create_handler_prompt(
            command_name=command_name,
            bot_type=bot_type,
            description=description,
            architecture=architecture,
            features=features or []
        )
        
        logger.info(f"Generating handler for /{command_name} ({bot_type})")
        
        try:
            response = await self.llm.chat([
                {"role": "system", "content": "You are an expert Python developer specializing in Telegram bots with aiogram 3.x. Generate ONLY code, no explanations."},
                {"role": "user", "content": prompt}
            ])
            
            code = self._extract_code(response)
            logger.info(f"Generated {len(code)} chars for /{command_name} handler")
            return code
            
        except Exception as e:
            logger.error(f"Error generating handler: {e}", exc_info=True)
            logger.warning(f"Falling back to template handler for /{command_name}")
            # Fallback to placeholder
            return self._generate_placeholder_handler(command_name)
    
    async def generate_service(
        self,
        service_name: str,
        bot_type: str,
        purpose: str,
        methods: List[Dict[str, str]],
        database: str = "sqlite"
    ) -> str:
        """
        Generate a complete service class implementation.
        
        Args:
            service_name: Name of the service
            bot_type: Type of bot
            purpose: What this service does
            methods: List of methods to implement
            database: Database type
            
        Returns:
            Complete Python code for the service
        """
        from .prompts.service_prompts import create_service_prompt
        
        prompt = create_service_prompt(
            service_name=service_name,
            bot_type=bot_type,
            purpose=purpose,
            methods=methods,
            database=database
        )
        
        logger.info(f"Generating service: {service_name}")
        
        try:
            response = await self.llm.chat([
                {"role": "system", "content": "You are an expert Python developer. Generate production-ready service code with proper error handling."},
                {"role": "user", "content": prompt}
            ])
            
            code = self._extract_code(response)
            logger.info(f"Generated {len(code)} chars for {service_name} service")
            return code
            
        except Exception as e:
            logger.error(f"Error generating service: {e}")
            return self._generate_placeholder_service(service_name)
    
    async def generate_model(
        self,
        model_name: str,
        fields: List[Dict[str, str]],
        database: str = "sqlite"
    ) -> str:
        """
        Generate data model code.
        
        Args:
            model_name: Name of the model
            fields: List of field definitions
            database: Database type
            
        Returns:
            Complete Python code for the model
        """
        from .prompts.model_prompts import create_model_prompt
        
        prompt = create_model_prompt(
            model_name=model_name,
            fields=fields,
            database=database
        )
        
        logger.info(f"Generating model: {model_name}")
        
        try:
            response = await self.llm.chat([
                {"role": "system", "content": "You are an expert in data modeling with SQLAlchemy. Generate clean, production-ready models."},
                {"role": "user", "content": prompt}
            ])
            
            code = self._extract_code(response)
            logger.info(f"Generated {len(code)} chars for {model_name} model")
            return code
            
        except Exception as e:
            logger.error(f"Error generating model: {e}")
            return self._generate_placeholder_model(model_name)
    
    def _extract_code(self, response) -> str:
        """Extract Python code from LLM response."""
        # Handle dict response from LLMService
        if isinstance(response, dict):
            response_text = response.get('content', '')
        else:
            response_text = str(response)
        
        # Remove markdown code blocks if present
        if "```python" in response_text:
            # Extract code between ```python and ```
            start = response_text.find("```python") + 9
            end = response_text.find("```", start)
            code = response_text[start:end].strip()
        elif "```" in response_text:
            # Extract code between ``` and ```
            start = response_text.find("```") + 3
            end = response_text.find("```", start)
            code = response_text[start:end].strip()
        else:
            code = response_text.strip()
        
        return code
    
    def _generate_placeholder_handler(self, command_name: str) -> str:
        """Generate placeholder handler as fallback."""
        return f'''"""Handler for /{command_name} command."""

from aiogram import Router, types
from aiogram.filters import Command

router = Router()


@router.message(Command("{command_name}"))
async def {command_name}_handler(message: types.Message):
    """Handle /{command_name} command."""
    await message.answer("/{command_name} command - Implementation pending")
'''
    
    def _generate_placeholder_service(self, service_name: str) -> str:
        """Generate placeholder service as fallback."""
        class_name = service_name.title().replace("_", "")
        return f'''"""{service_name} service."""

import logging

logger = logging.getLogger(__name__)


class {class_name}Service:
    """Service for {service_name.replace("_", " ")}."""
    
    def __init__(self):
        logger.info("Initializing {service_name} service")
'''
    
    def _generate_placeholder_model(self, model_name: str) -> str:
        """Generate placeholder model as fallback."""
        return f'''"""Data models for {model_name}."""

from dataclasses import dataclass


@dataclass
class {model_name.title()}:
    """Model for {model_name}."""
    id: int
    # Add fields here
'''
