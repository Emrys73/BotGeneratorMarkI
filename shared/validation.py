"""Input validation and sanitization utilities."""

import re
from typing import Optional


class ValidationError(Exception):
    """Raised when validation fails."""
    pass


def sanitize_bot_name(name: str) -> str:
    """
    Sanitize bot name for safe file system use.
    
    Args:
        name: Raw bot name from user input or LLM
        
    Returns:
        Sanitized bot name safe for file paths
        
    Examples:
        >>> sanitize_bot_name("My Expense Bot!")
        'my_expense_bot'
        >>> sanitize_bot_name("../../malicious")
        'malicious'
    """
    if not name:
        return "bot"
    
    # Convert to lowercase
    name = name.lower()
    
    # Remove/replace special characters
    name = re.sub(r'[^a-z0-9_-]', '_', name)
    
    # Remove leading/trailing underscores
    name = name.strip('_-')
    
    # Collapse multiple underscores
    name = re.sub(r'_+', '_', name)
    
    # Limit length
    name = name[:50]
    
    # Ensure it's not empty after sanitization
    if not name:
        return "bot"
    
    return name


def validate_prompt(prompt: str, max_length: int = 5000) -> str:
    """
    Validate and sanitize user prompt.
    
    Args:
        prompt: User's natural language prompt
        max_length: Maximum allowed length
        
    Returns:
        Validated prompt
        
    Raises:
        ValidationError: If prompt is invalid
    """
    if not prompt:
        raise ValidationError("Prompt cannot be empty")
    
    # Strip whitespace
    prompt = prompt.strip()
    
    if not prompt:
        raise ValidationError("Prompt cannot be empty")
    
    if len(prompt) > max_length:
        raise ValidationError(f"Prompt too long (max {max_length} characters)")
    
    # Check for suspicious patterns (basic)
    if prompt.count('\n') > 100:
        raise ValidationError("Prompt has too many line breaks")
    
    return prompt


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal.
    
    Args:
        filename: Raw filename
        
    Returns:
        Safe filename
    """
    # Remove directory components
    filename = filename.replace('\\', '/').split('/')[-1]
    
    # Remove dangerous characters
    filename = re.sub(r'[^a-zA-Z0-9_.-]', '_', filename)
    
    # Prevent hidden files
    if filename.startswith('.'):
        filename = '_' + filename[1:]
    
    # Limit length
    filename = filename[:255]
    
    return filename or 'file.txt'


def validate_token_format(token: str) -> bool:
    """
    Validate Telegram bot token format.
    
    Args:
        token: Bot token string
        
    Returns:
        True if format is valid
        
    Examples:
        >>> validate_token_format("123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11")
        True
        >>> validate_token_format("invalid")
        False
    """
    if not token or not isinstance(token, str):
        return False
    
    parts = token.split(':')
    
    # Must have exactly 2 parts separated by ':'
    if len(parts) != 2:
        return False
    
    bot_id, secret = parts
    
    # Bot ID must be all digits
    if not bot_id.isdigit():
        return False
    
    # Secret must be exactly 35 characters
    if len(secret) != 35:
        return False
    
    # Secret should contain alphanumeric and some special chars
    if not re.match(r'^[A-Za-z0-9_-]+$', secret):
        return False
    
    return True


async def validate_token_with_telegram(token: str) -> tuple[bool, Optional[str]]:
    """
    Validate token by testing with Telegram API.
    
    Args:
        token: Bot token to validate
        
    Returns:
        Tuple of (is_valid, bot_username or error_message)
    """
    try:
        from aiogram import Bot
        
        bot = Bot(token)
        try:
            me = await bot.get_me()
            username = me.username
            return True, username
        finally:
            await bot.session.close()
    except Exception as e:
        error_msg = str(e)
        if "Unauthorized" in error_msg:
            return False, "Invalid token"
        elif "token" in error_msg.lower():
            return False, "Token format error"
        else:
            return False, f"Validation failed: {error_msg}"


def validate_user_id(user_id: int) -> bool:
    """
    Validate Telegram user ID.
    
    Args:
        user_id: Telegram user ID
        
    Returns:
        True if valid
    """
    # Telegram user IDs are positive integers
    return isinstance(user_id, int) and user_id > 0
