"""Prompt templates for generating model code."""

from typing import List, Dict


def create_model_prompt(
    model_name: str,
    fields: List[Dict[str, str]],
    database: str = "sqlite"
) -> str:
    """Create prompt for model generation."""
    
    fields_description = "\n".join([
        f"- {f['name']} ({f['type']}): {f.get('description', '')}"
        for f in fields
    ])
    
    prompt = f"""You are an expert in data modeling with Python.

Generate a COMPLETE, PRODUCTION-READY data model:

**Model Name:** {model_name}
**Database:** {database}
**Fields:**
{fields_description}

**REQUIREMENTS:**
1. ✅ Use dataclass for simplicity
2. ✅ Include type hints
3. ✅ Add validation where appropriate
4. ✅ Include docstrings
5. ✅ Add helper methods (to_dict, from_dict)
6. ✅ Make it ready for JSON serialization

**Example Model:**

```python
\"\"\"Data models for expense tracking.\"\"\"

from dataclasses import dataclass, field, asdict
from typing import Optional, Dict, Any
from datetime import datetime


@dataclass
class Expense:
    \"\"\"Expense model.\"\"\"
    id: int
    user_id: int
    amount: float
    category: str
    date: str
    note: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def __post_init__(self):
        \"\"\"Validate fields after initialization.\"\"\"
        if self.amount <= 0:
            raise ValueError("Amount must be positive")
        
        if not self.category:
            raise ValueError("Category is required")
    
    def to_dict(self) -> Dict[str, Any]:
        \"\"\"Convert to dictionary.\"\"\"
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Expense':
        \"\"\"Create from dictionary.\"\"\"
        return cls(**data)
    
    def __str__(self) -> str:
        \"\"\"String representation.\"\"\"
        return f"Expense({self.category}: ${self.amount:.2f})"
```

Generate the complete model code now:"""
    
    return prompt
