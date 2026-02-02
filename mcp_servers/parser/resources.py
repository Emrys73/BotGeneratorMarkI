"""Parser MCP Server - Resources implementation."""

from pathlib import Path
from typing import Dict, Any
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))

from shared.utils import load_json_data


class ParserResources:
    """Resources for the Parser MCP server."""
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
    
    def get_intent_examples(self) -> str:
        """Get intent parsing examples as resource."""
        data = load_json_data(self.data_dir / "intent-examples.json")
        
        # Format as readable text
        examples = []
        for example in data.get("examples", []):
            examples.append(f"Prompt: {example['prompt']}")
            parsed = example['parsed_intent']
            examples.append(f"  Bot Type: {parsed['bot_type']}")
            examples.append(f"  Purpose: {parsed['purpose']}")
            examples.append(f"  Features: {', '.join(parsed['features'])}")
            examples.append(f"  Commands: {', '.join(parsed['commands'])}")
            examples.append("")
        
        return "\n".join(examples)
    
    def get_feature_keywords(self) -> str:
        """Get feature keywords mapping as resource."""
        data = load_json_data(self.data_dir / "feature-keywords.json")
        
        # Format as readable text
        lines = ["Feature Keywords Mapping:", ""]
        for feature, keywords in data.items():
            lines.append(f"{feature}:")
            lines.append(f"  Keywords: {', '.join(keywords)}")
            lines.append("")
        
        return "\n".join(lines)
    
    def get_common_intents(self) -> str:
        """Get common bot intents statistics as resource."""
        data = load_json_data(self.data_dir / "common-intents.json")
        
        # Format as readable text with statistics
        lines = ["Common Bot Types Statistics:", ""]
        bot_types = data.get("bot_types", {})
        
        # Sort by count
        sorted_types = sorted(bot_types.items(), 
                            key=lambda x: x[1].get("count", 0), 
                            reverse=True)
        
        for bot_type, info in sorted_types:
            lines.append(f"{bot_type}:")
            lines.append(f"  Created: {info.get('count', 0)} times")
            lines.append(f"  Success Rate: {info.get('success_rate', 0) * 100:.1f}%")
            lines.append(f"  Common Features: {', '.join(info.get('common_features', []))}")
            lines.append(f"  Keywords: {', '.join(info.get('keywords', []))}")
            lines.append("")
        
        return "\n".join(lines)
