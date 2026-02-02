"""Validator MCP Server - Tools implementation."""

from pathlib import Path
from typing import Dict, Any, List
import sys
import ast

sys.path.append(str(Path(__file__).parent.parent.parent))


class ValidatorTools:
    """Tools for validating generated code."""
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
    
    def validate_syntax(self, files: Dict[str, str]) -> Dict[str, Any]:
        """
        Validate Python syntax of generated files.
        
        Args:
            files: Dictionary of filename -> code content
            
        Returns:
            Validation result with errors and warnings
        """
        errors = []
        warnings = []
        
        for filename, code in files.items():
            if not filename.endswith('.py'):
                continue
            
            try:
                ast.parse(code)
            except SyntaxError as e:
                errors.append({
                    "file": filename,
                    "line": e.lineno,
                    "message": str(e.msg),
                    "type": "SyntaxError"
                })
            except Exception as e:
                errors.append({
                    "file": filename,
                    "message": str(e),
                    "type": type(e).__name__
                })
        
        # Basic code quality checks
        for filename, code in files.items():
            if not filename.endswith('.py'):
                continue
            
            lines = code.split('\n')
            
            # Check for very long lines
            for i, line in enumerate(lines, 1):
                if len(line) > 120:
                    warnings.append({
                        "file": filename,
                        "line": i,
                        "message": f"Line too long ({len(line)} > 120 characters)",
                        "type": "LineLength"
                    })
            
            # Check for missing docstrings
            if code.strip() and not code.strip().startswith('"""') and not code.strip().startswith("'''"):
                if 'def ' in code or 'class ' in code:
                    warnings.append({
                        "file": filename,
                        "message": "Consider adding module docstring",
                        "type": "MissingDocstring"
                    })
        
        passed = len(errors) == 0
        
        return {
            "passed": passed,
            "errors": errors,
            "warnings": warnings[:10],  # Limit warnings
            "summary": f"{'✅ Passed' if passed else '❌ Failed'} - {len(errors)} errors, {len(warnings)} warnings"
        }
    
    def test_bot_logic(self, files: Dict[str, str], bot_type: str) -> Dict[str, Any]:
        """
        Basic logic testing for bot code.
        
        Args:
            files: Dictionary of filename -> code content
            bot_type: Type of bot being tested
            
        Returns:
            Test result
        """
        suggestions = []
        issues = []
        
        # Check for main.py
        if "main.py" not in files:
            issues.append("Missing main.py file")
        else:
            main_code = files["main.py"]
            if "BOT_TOKEN" not in main_code:
                issues.append("main.py doesn't check for BOT_TOKEN")
            if "asyncio.run" not in main_code:
                suggestions.append("Consider using asyncio.run(main()) pattern")
        
        # Check for handlers
        handler_files = [f for f in files.keys() if f.startswith("handlers/") and f.endswith(".py")]
        if not handler_files:
            issues.append("No handler files found")
        
        # Check for README
        if "README.md" not in files:
            suggestions.append("Consider adding README.md")
        
        # Check for .env.example
        if ".env.example" not in files:
            suggestions.append("Consider adding .env.example")
        
        passed = len(issues) == 0
        
        return {
            "passed": passed,
            "issues": issues,
            "suggestions": suggestions,
            "summary": f"{'✅ Logic OK' if passed else '⚠️ Issues found'} - {len(issues)} issues, {len(suggestions)} suggestions"
        }
    
    def security_scan(self, files: Dict[str, str]) -> Dict[str, Any]:
        """
        Basic security scanning.
        
        Args:
            files: Dictionary of filename -> code content
            
        Returns:
            Security scan result
        """
        vulnerabilities = []
        
        for filename, code in files.items():
            if not filename.endswith('.py'):
                continue
            
            # Check for hardcoded tokens
            if any(pattern in code for pattern in ['"bot":', "'bot':", "token = "]):
                if any(suspicious in code.lower() for suspicious in ["123", "abc", "token", "key"]):
                    vulnerabilities.append({
                        "file": filename,
                        "severity": "high",
                        "message": "Possible hardcoded token or API key detected",
                        "type": "HardcodedSecret"
                    })
            
            # Check for SQL injection risk
            if "execute(" in code and "f\"" in code:
                vulnerabilities.append({
                    "file": filename,
                    "severity": "medium",
                    "message": "Possible SQL injection risk with f-string in execute()",
                    "type": "SQLInjection"
                })
        
        passed = len(vulnerabilities) == 0
        
        return {
            "passed": passed,
            "vulnerabilities": vulnerabilities,
            "summary": f"{'✅ No vulnerabilities' if passed else '⚠️ Vulnerabilities found'} - {len(vulnerabilities)} found"
        }
