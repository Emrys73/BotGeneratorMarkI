"""Architecture Designer MCP Server - Resources implementation."""

from pathlib import Path
from typing import Dict, Any
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))

from shared.utils import load_json_data


class ArchitectureResources:
    """Resources for the Architecture Designer MCP server."""
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.blueprints_dir = data_dir / "blueprints"
    
    def get_blueprint(self, bot_type: str) -> str:
        """Get architecture blueprint for a specific bot type."""
        blueprint_file = self.blueprints_dir / f"{bot_type}.json"
        
        if not blueprint_file.exists():
            return f"Blueprint for '{bot_type}' not found."
        
        data = load_json_data(blueprint_file)
        
        # Format as readable text
        lines = [
            f"Architecture Blueprint: {bot_type}",
            f"Description: {data.get('description', 'N/A')}",
            "",
            f"Framework: {data.get('framework')}",
            f"Complexity: {data.get('complexity')}",
            f"FSM Required: {'Yes' if data.get('needs_fsm') else 'No'}",
            "",
            "Handlers:",
        ]
        
        for handler in data.get('handlers', []):
            lines.append(f"  - {handler}")
        
        lines.append("")
        lines.append("Services:")
        for service in data.get('services', []):
            lines.append(f"  - {service}")
        
        lines.append("")
        lines.append("Dependencies:")
        for dep in data.get('dependencies', []):
            lines.append(f"  - {dep}")
        
        lines.append("")
        lines.append("Config Variables:")
        for var in data.get('config_vars', []):
            lines.append(f"  - {var}")
        
        return "\n".join(lines)
    
    def get_all_blueprints(self) -> str:
        """Get list of all available blueprints."""
        blueprint_files = list(self.blueprints_dir.glob("*.json"))
        
        lines = ["Available Architecture Blueprints:", ""]
        
        for blueprint_file in sorted(blueprint_files):
            bot_type = blueprint_file.stem
            data = load_json_data(blueprint_file)
            lines.append(f"- {bot_type}: {data.get('description', 'N/A')}")
        
        return "\n".join(lines)
    
    def get_state_machine_patterns(self) -> str:
        """Get state machine patterns."""
        data = load_json_data(self.data_dir / "state-machines" / "patterns.json")
        
        lines = ["State Machine Patterns:", ""]
        
        patterns = data.get("state_machine_patterns", {})
        for pattern_name, pattern_info in patterns.items():
            lines.append(f"{pattern_name}:")
            lines.append(f"  Description: {pattern_info.get('description')}")
            lines.append(f"  States: {', '.join(pattern_info.get('states', []))}")
            lines.append(f"  Use Cases: {', '.join(pattern_info.get('use_cases', []))}")
            lines.append("")
        
        return "\n".join(lines)
    
    def get_best_practices(self, framework: str = "aiogram") -> str:
        """Get best practices for a framework."""
        data = load_json_data(self.data_dir / "best-practices" / "frameworks.json")
        
        framework_data = data.get(framework, {})
        if not framework_data:
            return f"Best practices for '{framework}' not found."
        
        lines = [
            f"Best Practices for {framework} {framework_data.get('version', '')}",
            ""
        ]
        
        for practice in framework_data.get("best_practices", []):
            lines.append(f"• {practice['title']}")
            lines.append(f"  {practice['description']}")
            if 'example' in practice:
                lines.append(f"  Example: {practice['example']}")
            lines.append("")
        
        return "\n".join(lines)
