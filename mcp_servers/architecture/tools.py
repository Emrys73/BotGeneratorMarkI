"""Architecture Designer MCP Server - Tools implementation."""

import json
from pathlib import Path
from typing import Dict, Any, List
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))

from shared.models import Architecture
from shared.utils import load_json_data


class ArchitectureTools:
    """Tools for designing bot architecture."""
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.blueprints_dir = data_dir / "blueprints"
        self.state_machines = load_json_data(data_dir / "state-machines" / "patterns.json")
        self.best_practices = load_json_data(data_dir / "best-practices" / "frameworks.json")
    
    def design_architecture(self, intent: Dict[str, Any]) -> Dict[str, Any]:
        """
        Design bot architecture based on parsed intent.
        
        Args:
            intent: Parsed intent from Parser server
            
        Returns:
            Dictionary with architecture design
        """
        bot_type = intent.get("bot_type", "custom")
        features = intent.get("features", [])
        language = intent.get("language", "python")
        
        # Try to find matching blueprint
        blueprint = self._get_blueprint(bot_type)
        
        if blueprint:
            # Use blueprint as base
            architecture = blueprint.copy()
        else:
            # Create custom architecture
            architecture = self._create_custom_architecture(intent)
        
        # Adjust based on features
        architecture = self._adjust_for_features(architecture, features)
        
        # Select FSM pattern if needed
        if architecture.get("needs_fsm"):
            fsm_pattern = self._select_fsm_pattern(bot_type, features)
            architecture["fsm_pattern"] = fsm_pattern
        
        return architecture
    
    def suggest_patterns(self, bot_type: str) -> Dict[str, Any]:
        """
        Suggest design patterns for a bot type.
        
        Args:
            bot_type: Type of bot
            
        Returns:
            Dictionary with suggested patterns
        """
        suggestions = {
            "architectural_patterns": [],
            "state_machine_patterns": [],
            "best_practices": []
        }
        
        # Find matching FSM patterns
        for pattern_name, pattern_info in self.state_machines.get("state_machine_patterns", {}).items():
            if bot_type in pattern_info.get("use_cases", []):
                suggestions["state_machine_patterns"].append({
                    "name": pattern_name,
                    "description": pattern_info.get("description"),
                    "states": pattern_info.get("states")
                })
        
        # Add framework best practices
        suggestions["best_practices"] = self.best_practices.get("aiogram", {}).get("best_practices", [])
        
        return suggestions
    
    # Internal helper methods
    
    def _get_blueprint(self, bot_type: str) -> Dict[str, Any]:
        """Load blueprint for bot type if it exists."""
        blueprint_file = self.blueprints_dir / f"{bot_type}.json"
        if blueprint_file.exists():
            return load_json_data(blueprint_file)
        return None
    
    def _create_custom_architecture(self, intent: Dict[str, Any]) -> Dict[str, Any]:
        """Create custom architecture from intent."""
        commands = intent.get("commands", [])
        features = intent.get("features", [])
        
        # Basic handlers
        handlers = ["start", "help"]
        handlers.extend([cmd for cmd in commands if cmd not in handlers])
        
        # Determine services based on features
        services = []
        if "database" in features or "tracking" in features:
            services.append("database")
        if "api" in features:
            services.append("api_service")
        if "export" in features:
            services.append("exporter")
        
        # Determine dependencies
        dependencies = ["aiogram>=3.0.0", "python-dotenv>=1.0.0"]
        if services:
            if "database" in services:
                dependencies.append("aiosqlite>=0.19.0")
            if "api_service" in services:
                dependencies.append("aiohttp>=3.9.0")
        
        # Config vars
        config_vars = ["BOT_TOKEN"]
        if "database" in services:
            config_vars.append("DB_PATH")
        if "api" in features:
            config_vars.append("API_KEY")
        
        # Determine FSM need
        needs_fsm = len(handlers) > 3 or any(f in features for f in ["categories", "quiz", "reminder"])
        
        # Determine complexity
        complexity = "simple"
        if len(services) > 1 or needs_fsm:
            complexity = "moderate"
        if len(services) > 2 and needs_fsm:
            complexity = "complex"
        
        return {
            "framework": "aiogram",
            "handlers": handlers[:10],  # Limit handlers
            "services": services,
            "dependencies": dependencies,
            "config_vars": config_vars,
            "needs_fsm": needs_fsm,
            "complexity": complexity,
            "description": intent.get("purpose", "Custom bot")
        }
    
    def _adjust_for_features(self, architecture: Dict[str, Any], features: List[str]) -> Dict[str, Any]:
        """Adjust architecture based on additional features."""
        services = set(architecture.get("services", []))
        dependencies = set(architecture.get("dependencies", []))
        
        # Add services based on features
        if "payments" in features and "payment" not in services:
            services.add("payment")
            dependencies.add("stripe>=5.0.0")
        
        if "analytics" in features and "analytics" not in services:
            services.add("analytics")
        
        if "media" in features and "media_handler" not in services:
            services.add("media_handler")
        
        architecture["services"] = list(services)
        architecture["dependencies"] = list(dependencies)
        
        return architecture
    
    def _select_fsm_pattern(self, bot_type: str, features: List[str]) -> str:
        """Select appropriate FSM pattern."""
        patterns = self.state_machines.get("state_machine_patterns", {})
        
        # Try to find best matching pattern
        for pattern_name, pattern_info in patterns.items():
            use_cases = pattern_info.get("use_cases", [])
            if bot_type in use_cases:
                return pattern_name
        
        # Fallback based on features
        if "quiz" in features or "poll" in features:
            return "quiz_flow"
        elif "reminder" in features:
            return "reminder_creation"
        elif "tracking" in features or "database" in features:
            return "multi_step_creation"
        else:
            return "simple_conversation"
