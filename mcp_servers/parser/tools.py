"""Parser MCP Server - Tools implementation."""

import re
from pathlib import Path
from typing import List, Dict, Any
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from shared.models import ParsedIntent
from shared.utils import load_json_data


class ParserTools:
    """Tools for parsing user intents."""
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.feature_keywords = load_json_data(data_dir / "feature-keywords.json")
        self.common_intents = load_json_data(data_dir / "common-intents.json")
        self.intent_examples = load_json_data(data_dir / "intent-examples.json")
    
    def parse_intent(self, prompt: str) -> Dict[str, Any]:
        """
        Parse user prompt to extract intent and features.
        
        Args:
            prompt: User's natural language prompt
            
        Returns:
            Dictionary with parsed intent information
        """
        prompt_lower = prompt.lower()
        
        # Classify bot type
        bot_type = self._classify_bot_type(prompt_lower)
        
        # Extract purpose
        purpose = self._extract_purpose(prompt)
        
        # Extract features
        features = self._extract_features(prompt_lower)
        
        # Extract commands
        commands = self._extract_commands(prompt_lower, features)
        
        # Detect integrations
        needs_database = self._has_feature(prompt_lower, "database")
        needs_payments = self._has_feature(prompt_lower, "payments")
        needs_api = self._has_feature(prompt_lower, "api")
        
        # Detect language
        language = self._detect_language(prompt_lower)
        
        # Calculate confidence
        confidence = self._calculate_confidence(bot_type, features)
        
        return {
            "bot_type": bot_type,
            "purpose": purpose,
            "features": features,
            "commands": commands,
            "language": language,
            "needs_database": needs_database,
            "needs_payments": needs_payments,
            "needs_api": needs_api,
            "confidence": confidence
        }
    
    def extract_features(self, prompt: str) -> List[str]:
        """
        Extract features from user prompt.
        
        Args:
            prompt: User's prompt
            
        Returns:
            List of detected features
        """
        return self._extract_features(prompt.lower())
    
    def classify_bot_type(self, prompt: str) -> str:
        """
        Classify the type of bot from prompt.
        
        Args:
            prompt: User's prompt
            
        Returns:
            Bot type classification
        """
        return self._classify_bot_type(prompt.lower())
    
    # Internal helper methods
    
    def _classify_bot_type(self, prompt_lower: str) -> str:
        """Classify bot type based on keywords."""
        bot_types = self.common_intents.get("bot_types", {})
        
        # Score each bot type
        scores = {}
        for bot_type, info in bot_types.items():
            score = 0
            keywords = info.get("keywords", [])
            for keyword in keywords:
                if keyword in prompt_lower:
                    score += 1
            scores[bot_type] = score
        
        # Return highest scoring type
        if scores and max(scores.values()) > 0:
            return max(scores, key=scores.get)
        
        return "custom"
    
    def _extract_purpose(self, prompt: str) -> str:
        """Extract bot purpose from prompt."""
        sentences = re.split(r'[.!?]\s+', prompt)
        if sentences:
            purpose = sentences[0].strip()
            if len(purpose) > 200:
                purpose = purpose[:200] + "..."
            return purpose
        return prompt[:200] if len(prompt) > 200 else prompt
    
    def _extract_features(self, prompt_lower: str) -> List[str]:
        """Extract features based on keywords."""
        features = []
        
        for feature, keywords in self.feature_keywords.items():
            if any(keyword in prompt_lower for keyword in keywords):
                features.append(feature)
        
        # Add contextual features
        if "track" in prompt_lower or "log" in prompt_lower:
            features.append("tracking")
        if "list" in prompt_lower or "show" in prompt_lower:
            features.append("listing")
        if "add" in prompt_lower or "create" in prompt_lower:
            features.append("creation")
        if "delete" in prompt_lower or "remove" in prompt_lower:
            features.append("deletion")
        
        return list(set(features))
    
    def _extract_commands(self, prompt_lower: str, features: List[str]) -> List[str]:
        """Extract and infer commands."""
        commands = ["start", "help"]  # Always include these
        
        # Add feature-specific commands
        if "database" in features or "tracking" in features:
            commands.extend(["add", "list"])
        if "deletion" in features:
            commands.append("delete")
        if "export" in features:
            commands.append("export")
        if "categories" in features:
            commands.append("categories")
        if "reminder" in features:
            commands.extend(["remind", "cancel"])
        if "quiz" in features:
            commands.extend(["quiz", "answer", "score"])
        
        return list(set(commands))[:10]
    
    def _has_feature(self, prompt_lower: str, feature: str) -> bool:
        """Check if prompt mentions a specific feature."""
        keywords = self.feature_keywords.get(feature, [])
        return any(keyword in prompt_lower for keyword in keywords)
    
    def _detect_language(self, prompt_lower: str) -> str:
        """Detect programming language preference."""
        if any(word in prompt_lower for word in ["node", "nodejs", "javascript", "js", "telegraf"]):
            return "nodejs"
        return "python"
    
    def _calculate_confidence(self, bot_type: str, features: List[str]) -> float:
        """Calculate confidence score for the parse."""
        if bot_type == "custom":
            return 0.5
        
        bot_types = self.common_intents.get("bot_types", {})
        if bot_type in bot_types:
            base_confidence = bot_types[bot_type].get("success_rate", 0.7)
            # Adjust based on features match
            expected_features = set(bot_types[bot_type].get("common_features", []))
            actual_features = set(features)
            if expected_features:
                overlap = len(expected_features & actual_features) / len(expected_features)
                return min(1.0, base_confidence * (0.7 + 0.3 * overlap))
            return base_confidence
        
        return 0.6
