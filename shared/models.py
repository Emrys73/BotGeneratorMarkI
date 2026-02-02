"""Shared data models for MCP servers and bot generator."""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum


class BotType(str, Enum):
    """Common bot types."""
    EXPENSE_TRACKER = "expense_tracker"
    REMINDER = "reminder"
    QUIZ = "quiz"
    ECHO = "echo"
    WEATHER = "weather"
    NEWS = "news"
    TODO = "todo"
    POLL = "poll"
    CUSTOM = "custom"


class Framework(str, Enum):
    """Bot frameworks."""
    AIOGRAM = "aiogram"
    PYTHON_TELEGRAM_BOT = "python-telegram-bot"
    TELEGRAF = "telegraf"


@dataclass
class ParsedIntent:
    """Parsed user intent from prompt."""
    bot_type: str
    purpose: str
    features: List[str]
    commands: List[str]
    language: str = "python"
    needs_database: bool = False
    needs_payments: bool = False
    needs_api: bool = False
    confidence: float = 0.0


@dataclass
class Architecture:
    """Bot architecture design."""
    framework: str
    handlers: List[str]
    services: List[str]
    dependencies: List[str]
    config_vars: List[str]
    needs_fsm: bool = False
    complexity: str = "simple"  # simple, moderate, complex


@dataclass
class CodeFile:
    """Generated code file."""
    path: str
    content: str
    language: str = "python"


@dataclass
class ValidationResult:
    """Validation result from validator."""
    passed: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)


@dataclass
class GeneratedBot:
    """Complete generated bot."""
    name: str
    files: List[CodeFile]
    architecture: Architecture
    validation: Optional[ValidationResult] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
