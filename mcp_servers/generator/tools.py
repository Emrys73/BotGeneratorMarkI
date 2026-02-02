"""Code Generator MCP Server - Tools implementation."""

from pathlib import Path
from typing import Dict, Any, List
import sys
import logging
import asyncio

sys.path.append(str(Path(__file__).parent.parent.parent))

from shared.models import CodeFile
from .llm_codegen import LLMCodeGenerator

logger = logging.getLogger(__name__)


class GeneratorTools:
    """Tools for generating bot code."""
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        
        # Initialize LLM code generator
        try:
            self.llm_codegen = LLMCodeGenerator()
            self.use_llm = True
            logger.info("LLM code generator initialized")
        except Exception as e:
            logger.warning(f"LLM not available: {e}. Using templates.")
            self.llm_codegen = None
            self.use_llm = False
    
    async def generate_bot(self, architecture: Dict[str, Any], bot_name: str, user_token: str = None) -> Dict[str, Any]:
        """
        Generate complete bot code based on architecture.
        
        Args:
            architecture: Bot architecture from Architecture Designer
            bot_name: Name of the bot
            user_token: Optional user's bot token to include in .env
            
        Returns:
            Dictionary with generated code files
        """
        files = {}
        framework = architecture.get("framework", "aiogram")
        handlers = architecture.get("handlers", [])
        services = architecture.get("services", [])
        needs_fsm = architecture.get("needs_fsm", False)
        
        # Generate main.py
        files["main.py"] = self._generate_main_file(bot_name, handlers, needs_fsm, framework)
        
        # Generate handlers (with LLM if available)
        for handler in handlers:
            handler_code = await self._generate_handler(
                handler, 
                architecture,
                framework
            )
            files[f"handlers/{handler}.py"] = handler_code
        
        # Generate __init__ for handlers
        files["handlers/__init__.py"] = self._generate_handlers_init(handlers)
        
        # Generate services (with LLM if available)
        if services:
            for service in services:
                service_code = await self._generate_service(
                    service,
                    architecture
                )
                files[f"services/{service}.py"] = service_code
            files["services/__init__.py"] = "# Services package\n"
        
        # Generate requirements.txt
        files["requirements.txt"] = self._generate_requirements(architecture)
        
        # Generate .env file (with token if provided) or .env.example
        if user_token:
            files[".env"] = self._generate_env(architecture, user_token)
            files[".env.example"] = self._generate_env_example(architecture)
        else:
            files[".env.example"] = self._generate_env_example(architecture)
        
        # Generate README.md
        files["README.md"] = self._generate_readme(bot_name, architecture, has_token=bool(user_token))
        
        return {"files": files, "count": len(files)}
    
    def _generate_main_file(self, bot_name: str, handlers: List[str], needs_fsm: bool, framework: str) -> str:
        """Generate main bot file."""
        if framework == "aiogram":
            code = f'''"""Main entry point for {bot_name} bot."""

import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Import handlers
from handlers import {", ".join(handlers)}

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    """Main bot function."""
    logger.info("Starting {bot_name} bot...")
    
    # Get bot token
    bot_token = os.getenv("BOT_TOKEN")
    if not bot_token:
        raise ValueError("BOT_TOKEN not set in environment")
    
    # Initialize bot and dispatcher
    bot = Bot(
        token=bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Register handlers
'''
            for handler in handlers:
                code += f"    dp.include_router({handler}.router)\n"
            
            code += '''    
    logger.info("Bot is running...")
    
    # Start polling
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Error in bot: {{e}}", exc_info=True)
    finally:
        await bot.session.close()
        logger.info("Bot stopped.")


if __name__ == "__main__":
    asyncio.run(main())
'''
            return code
        return "# Framework not supported yet\n"
    
    async def _generate_handler(self, handler_name: str, architecture: Dict[str, Any], framework: str) -> str:
        """Generate handler code (using LLM if available)."""
        
        # Use LLM if available
        if self.use_llm and self.llm_codegen:
            try:
                bot_type = architecture.get("bot_type", "general")
                description = architecture.get("description", f"Handle /{handler_name} command")
                features = architecture.get("features", [])
                
                logger.info(f"Generating handler /{handler_name} with LLM")
                code = await self.llm_codegen.generate_handler(
                    command_name=handler_name,
                    bot_type=bot_type,
                    description=description,
                    architecture=architecture,
                    features=features
                )
                return code
            except Exception as e:
                logger.error(f"LLM generation failed: {e}. Falling back to template.")
        
        # Fallback to template
        if framework == "aiogram":
            code = f'''"""{handler_name.title()} command handler."""

from aiogram import Router, types
from aiogram.filters import Command

router = Router()


@router.message(Command("{handler_name}"))
async def {handler_name}_handler(message: types.Message):
    """Handle /{handler_name} command."""
    await message.answer("/{handler_name} command received. Implement functionality here.")
'''
            return code
        return "# Framework not supported\n"
    
    def _generate_handlers_init(self, handlers: List[str]) -> str:
        """Generate handlers __init__.py."""
        imports = [f"from . import {handler}" for handler in handlers]
        return "# Handlers package\n\n" + "\n".join(imports) + "\n"
    
    async def _generate_service(self, service_name: str, architecture: Dict[str, Any]) -> str:
        """Generate service code (using LLM if available)."""
        
        # Use LLM if available
        if self.use_llm and self.llm_codegen:
            try:
                bot_type = architecture.get("bot_type", "general")
                purpose = f"Service for {service_name.replace('_', ' ')}"
                
                # Define default methods based on service type
                methods = [
                    {"name": "create", "description": "Create new item"},
                    {"name": "get", "description": "Get item by ID"},
                    {"name": "list", "description": "List all items"},
                    {"name": "delete", "description": "Delete item"}
                ]
                
                logger.info(f"Generating service {service_name} with LLM")
                code = await self.llm_codegen.generate_service(
                    service_name=service_name,
                    bot_type=bot_type,
                    purpose=purpose,
                    methods=methods,
                    database=architecture.get("database", "sqlite")
                )
                return code
            except Exception as e:
                logger.error(f"LLM generation failed: {e}. Falling back to template.")
        
        # Fallback to template
        code = f'''"""{service_name.replace("_", " ").title()} Service."""

import logging

logger = logging.getLogger(__name__)


class {service_name.title().replace("_", "")}Service:
    """Service for {service_name.replace("_", " ")}."""
    
    def __init__(self):
        logger.info("Initializing {service_name} service")
    
    # Add service methods here
'''
        return code
    
    def _generate_requirements(self, architecture: Dict[str, Any]) -> str:
        """Generate requirements.txt."""
        deps = architecture.get("dependencies", [])
        if not deps:
            deps = ["aiogram>=3.0.0", "python-dotenv>=1.0.0"]
        return "\n".join(deps) + "\n"
    
    def _generate_env_example(self, architecture: Dict[str, Any]) -> str:
        """Generate .env.example."""
        config_vars = architecture.get("config_vars", ["BOT_TOKEN"])
        lines = []
        for var in config_vars:
            lines.append(f"{var}=your_{var.lower()}_here")
        return "\n".join(lines) + "\n"
    
    def _generate_env(self, architecture: Dict[str, Any], user_token: str) -> str:
        """Generate .env file with actual user token."""
        config_vars = architecture.get("config_vars", ["BOT_TOKEN"])
        lines = []
        for var in config_vars:
            if var == "BOT_TOKEN":
                lines.append(f"BOT_TOKEN={user_token}")
            else:
                lines.append(f"{var}=your_{var.lower()}_here")
        return "\n".join(lines) + "\n"
    
    def _generate_readme(self, bot_name: str, architecture: Dict[str, Any], has_token: bool = False) -> str:
        """Generate README.md."""
        setup_section = ""
        if has_token:
            setup_section = """## Setup

✅ **Your bot is pre-configured and ready to run!**

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the bot:
```bash
python main.py
```

**That's it!** Your bot token is already configured in the `.env` file.

⚠️ **Important:** Keep your `.env` file secret - never share it or commit it to git!
"""
        else:
            setup_section = """## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file:
```bash
cp .env.example .env
# Edit .env and add your bot token
```

3. Run the bot:
```bash
python main.py
```
"""
        
        return f'''# {bot_name.title().replace("_", " ")} Bot

## Description

{architecture.get("description", "Telegram bot")}

{setup_section}

## Features

- Framework: {architecture.get("framework", "aiogram")}
- Complexity: {architecture.get("complexity", "simple")}
- FSM: {'Yes' if architecture.get("needs_fsm") else 'No'}

## Handlers

{chr(10).join(f"- /{handler}" for handler in architecture.get("handlers", []))}

## Services

{chr(10).join(f"- {service}" for service in architecture.get("services", [])) if architecture.get("services") else "No services needed"}

## License

MIT
'''
