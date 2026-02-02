"""Template Library MCP Server - Resources implementation."""

from pathlib import Path
from typing import Dict, Any
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))

from shared.utils import load_json_data


class TemplateResources:
    """Resources for the Template Library MCP server."""
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
    
    def get_bot_patterns_list(self) -> str:
        """Get list of all bot patterns."""
        catalog = load_json_data(self.data_dir / "bot-patterns" / "catalog.json")
        
        lines = ["Available Bot Patterns:", ""]
        
        patterns = catalog.get("patterns", [])
        # Sort by usage count
        patterns_sorted = sorted(patterns, key=lambda x: x.get("usage_count", 0), reverse=True)
        
        for pattern in patterns_sorted:
            lines.append(f"• {pattern['name']} ({pattern['id']})")
            lines.append(f"  Type: {pattern['bot_type']}")
            lines.append(f"  Description: {pattern['description']}")
            lines.append(f"  Success Rate: {pattern['success_rate']*100:.1f}%")
            lines.append(f"  Used: {pattern['usage_count']} times")
            lines.append(f"  Rating: {'⭐' * int(pattern['user_rating'])}")
            lines.append("")
        
        return "\n".join(lines)
    
    def get_bot_pattern(self, pattern_id: str) -> str:
        """Get detailed information about a specific bot pattern."""
        catalog = load_json_data(self.data_dir / "bot-patterns" / "catalog.json")
        
        patterns = catalog.get("patterns", [])
        pattern = next((p for p in patterns if p["id"] == pattern_id), None)
        
        if not pattern:
            return f"Bot pattern '{pattern_id}' not found."
        
        lines = [
            f"Bot Pattern: {pattern['name']}",
            f"ID: {pattern['id']}",
            f"Type: {pattern['bot_type']}",
            "",
            f"Description: {pattern['description']}",
            "",
            f"Framework: {pattern['framework']}",
            f"Complexity: {pattern['complexity']}",
            f"Has FSM: {'Yes' if pattern.get('has_fsm') else 'No'}",
            "",
            f"Statistics:",
            f"  • Created: {pattern.get('created', 'N/A')}",
            f"  • Usage Count: {pattern.get('usage_count', 0)}",
            f"  • Success Rate: {pattern.get('success_rate', 0)*100:.1f}%",
            f"  • User Rating: {pattern.get('user_rating', 0):.1f}/5.0",
            "",
            f"Features:",
        ]
        
        for feature in pattern.get('features', []):
            lines.append(f"  • {feature}")
        
        lines.append("")
        lines.append("Handlers:")
        for handler in pattern.get('handlers', []):
            lines.append(f"  • {handler}")
        
        lines.append("")
        lines.append("Services:")
        for service in pattern.get('services', []):
            lines.append(f"  • {service}")
        
        return "\n".join(lines)
    
    def get_handlers_list(self) -> str:
        """Get list of available handler templates."""
        catalog = load_json_data(self.data_dir / "handlers" / "catalog.json")
        
        lines = ["Available Handler Templates:", ""]
        
        handlers = catalog.get("handlers", {})
        for handler_name, handler_info in sorted(handlers.items()):
            lines.append(f"• {handler_name}")
            lines.append(f"  {handler_info['description']}")
            lines.append(f"  Complexity: {handler_info['complexity']}")
            if handler_info.get('requires_fsm'):
                lines.append(f"  Requires FSM: Yes")
            lines.append("")
        
        return "\n".join(lines)
    
    def get_services_list(self) -> str:
        """Get list of available service templates."""
        catalog = load_json_data(self.data_dir / "services" / "catalog.json")
        
        lines = ["Available Service Templates:", ""]
        
        services = catalog.get("services", {})
        for service_name, service_info in sorted(services.items()):
            lines.append(f"• {service_name}")
            lines.append(f"  {service_info['description']}")
            lines.append(f"  Complexity: {service_info['complexity']}")
            if service_info.get('dependencies'):
                lines.append(f"  Dependencies: {', '.join(service_info['dependencies'])}")
            lines.append("")
        
        return "\n".join(lines)
    
    def get_successful_bots(self, bot_type: str = None) -> str:
        """Get statistics about successful bots."""
        catalog = load_json_data(self.data_dir / "bot-patterns" / "catalog.json")
        
        patterns = catalog.get("patterns", [])
        
        # Filter by bot type if specified
        if bot_type:
            patterns = [p for p in patterns if p["bot_type"] == bot_type]
        
        if not patterns:
            return f"No successful bots found" + (f" for type '{bot_type}'" if bot_type else "")
        
        lines = ["Successful Bot Statistics:", ""]
        
        # Sort by success rate
        patterns_sorted = sorted(patterns, key=lambda x: x.get("success_rate", 0), reverse=True)
        
        for pattern in patterns_sorted:
            lines.append(f"• {pattern['name']} ({pattern['bot_type']})")
            lines.append(f"  Success Rate: {pattern['success_rate']*100:.1f}%")
            lines.append(f"  Usage Count: {pattern['usage_count']}")
            lines.append(f"  User Rating: {pattern['user_rating']}/5.0")
            lines.append("")
        
        return "\n".join(lines)
