"""Template Library MCP Server - Tools implementation."""

from pathlib import Path
from typing import Dict, Any, List
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))

from shared.utils import load_json_data


class TemplateTools:
    """Tools for managing code templates."""
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.patterns_catalog = load_json_data(data_dir / "bot-patterns" / "catalog.json")
        self.handlers_catalog = load_json_data(data_dir / "handlers" / "catalog.json")
        self.services_catalog = load_json_data(data_dir / "services" / "catalog.json")
    
    def search_templates(self, query: str, bot_type: str = None) -> Dict[str, Any]:
        """
        Search for templates matching query and bot type.
        
        Args:
            query: Search query
            bot_type: Optional bot type filter
            
        Returns:
            Dictionary with matching templates
        """
        query_lower = query.lower()
        results = {
            "bot_patterns": [],
            "handlers": [],
            "services": []
        }
        
        # Search bot patterns
        patterns = self.patterns_catalog.get("patterns", [])
        for pattern in patterns:
            # Check bot_type filter
            if bot_type and pattern.get("bot_type") != bot_type:
                continue
            
            # Check if query matches
            if (query_lower in pattern.get("name", "").lower() or
                query_lower in pattern.get("description", "").lower() or
                query_lower in pattern.get("bot_type", "") or
                any(query_lower in feature for feature in pattern.get("features", []))):
                
                results["bot_patterns"].append({
                    "id": pattern["id"],
                    "name": pattern["name"],
                    "bot_type": pattern["bot_type"],
                    "description": pattern["description"],
                    "success_rate": pattern["success_rate"],
                    "usage_count": pattern["usage_count"]
                })
        
        # Search handlers
        handlers = self.handlers_catalog.get("handlers", {})
        for handler_name, handler_info in handlers.items():
            if (query_lower in handler_name or
                query_lower in handler_info.get("description", "").lower()):
                
                results["handlers"].append({
                    "name": handler_name,
                    "description": handler_info["description"],
                    "complexity": handler_info["complexity"]
                })
        
        # Search services
        services = self.services_catalog.get("services", {})
        for service_name, service_info in services.items():
            if (query_lower in service_name or
                query_lower in service_info.get("description", "").lower()):
                
                results["services"].append({
                    "name": service_name,
                    "description": service_info["description"],
                    "complexity": service_info["complexity"]
                })
        
        return results
    
    def get_template(self, template_id: str, template_type: str = "bot-pattern") -> Dict[str, Any]:
        """
        Get detailed information about a specific template.
        
        Args:
            template_id: ID of the template
            template_type: Type of template (bot-pattern, handler, service)
            
        Returns:
            Dictionary with template details
        """
        if template_type == "bot-pattern":
            patterns = self.patterns_catalog.get("patterns", [])
            for pattern in patterns:
                if pattern["id"] == template_id:
                    return pattern
            return {"error": f"Bot pattern '{template_id}' not found"}
        
        elif template_type == "handler":
            handlers = self.handlers_catalog.get("handlers", {})
            if template_id in handlers:
                return {
                    "name": template_id,
                    **handlers[template_id]
                }
            return {"error": f"Handler '{template_id}' not found"}
        
        elif template_type == "service":
            services = self.services_catalog.get("services", {})
            if template_id in services:
                return {
                    "name": template_id,
                    **services[template_id]
                }
            return {"error": f"Service '{template_id}' not found"}
        
        else:
            return {"error": f"Unknown template type: {template_type}"}
    
    def get_best_match(self, bot_type: str, features: List[str]) -> Dict[str, Any]:
        """
        Get the best matching template for a bot type and features.
        
        Args:
            bot_type: Type of bot
            features: List of required features
            
        Returns:
            Best matching template or None
        """
        patterns = self.patterns_catalog.get("patterns", [])
        
        # Filter by bot type
        matching_patterns = [p for p in patterns if p["bot_type"] == bot_type]
        
        if not matching_patterns:
            return {"error": f"No templates found for bot type '{bot_type}'"}
        
        # Score patterns based on feature overlap
        scored_patterns = []
        for pattern in matching_patterns:
            pattern_features = set(pattern.get("features", []))
            required_features = set(features)
            
            # Calculate overlap
            overlap = len(pattern_features & required_features)
            missing = len(required_features - pattern_features)
            extra = len(pattern_features - required_features)
            
            # Score: favor high overlap, penalize missing features
            score = overlap * 2 - missing - extra * 0.5
            
            # Bonus for success rate and usage
            score += pattern.get("success_rate", 0) * 10
            score += min(pattern.get("usage_count", 0) / 100, 5)
            
            scored_patterns.append((score, pattern))
        
        # Return best match
        scored_patterns.sort(key=lambda x: x[0], reverse=True)
        best_pattern = scored_patterns[0][1]
        
        return {
            "template": best_pattern,
            "match_score": scored_patterns[0][0],
            "confidence": min(scored_patterns[0][0] / 20, 1.0)  # Normalize to 0-1
        }
