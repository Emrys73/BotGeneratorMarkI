"""Prompt templates for generating service code."""

from typing import List, Dict, Any


def create_service_prompt(
    service_name: str,
    bot_type: str,
    purpose: str,
    methods: List[Dict[str, str]],
    database: str = "sqlite"
) -> str:
    """Create prompt for service generation."""
    
    methods_description = "\n".join([
        f"- {m['name']}: {m['description']}" 
        for m in methods
    ])
    
    prompt = f"""You are an expert Python developer specializing in service layer architecture.

Generate a COMPLETE, PRODUCTION-READY service class:

**Service Name:** {service_name}
**Bot Type:** {bot_type}
**Purpose:** {purpose}
**Database:** {database}

**Required Methods:**
{methods_description}

**CRITICAL REQUIREMENTS:**
1. ✅ FULL implementation of ALL methods - NO placeholders
2. ✅ Proper error handling (try-except, logging)
3. ✅ Type hints for all parameters and return values
4. ✅ Async methods where appropriate
5. ✅ Complete docstrings for class and methods
6. ✅ Input validation
7. ✅ Database operations (if applicable)
8. ✅ Clean, maintainable code

**Example Service Pattern:**

```python
\"\"\"Expense service for managing expenses.\"\"\"

import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
from dataclasses import dataclass, asdict
import json
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class Expense:
    \"\"\"Expense model.\"\"\"
    id: int
    user_id: int
    amount: float
    category: str
    note: Optional[str]
    date: str


class ExpenseService:
    \"\"\"Service for managing expenses.\"\"\"
    
    def __init__(self, data_dir: str = "data"):
        \"\"\"Initialize expense service.\"\"\"
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.expenses_file = self.data_dir / "expenses.json"
        self._ensure_file_exists()
        logger.info("ExpenseService initialized")
    
    def _ensure_file_exists(self):
        \"\"\"Ensure expenses file exists.\"\"\"
        if not self.expenses_file.exists():
            self.expenses_file.write_text(json.dumps([], indent=2))
    
    def _load_expenses(self) -> List[Dict]:
        \"\"\"Load expenses from file.\"\"\"
        try:
            return json.loads(self.expenses_file.read_text())
        except Exception as e:
            logger.error(f"Error loading expenses: {{e}}")
            return []
    
    def _save_expenses(self, expenses: List[Dict]):
        \"\"\"Save expenses to file.\"\"\"
        try:
            self.expenses_file.write_text(json.dumps(expenses, indent=2))
        except Exception as e:
            logger.error(f"Error saving expenses: {{e}}")
            raise
    
    async def create_expense(
        self,
        user_id: int,
        amount: float,
        category: str,
        note: Optional[str] = None,
        date: Optional[datetime] = None
    ) -> Expense:
        \"\"\"Create a new expense.\"\"\"
        try:
            if amount <= 0:
                raise ValueError("Amount must be positive")
            
            expenses = self._load_expenses()
            
            # Generate new ID
            new_id = max([e.get('id', 0) for e in expenses], default=0) + 1
            
            expense = Expense(
                id=new_id,
                user_id=user_id,
                amount=amount,
                category=category,
                note=note,
                date=(date or datetime.now()).isoformat()
            )
            
            expenses.append(asdict(expense))
            self._save_expenses(expenses)
            
            logger.info(f"Created expense {{new_id}} for user {{user_id}}")
            return expense
            
        except Exception as e:
            logger.error(f"Error creating expense: {{e}}")
            raise
    
    async def get_user_expenses(
        self,
        user_id: int,
        limit: Optional[int] = None
    ) -> List[Expense]:
        \"\"\"Get expenses for a user.\"\"\"
        try:
            expenses = self._load_expenses()
            user_expenses = [
                Expense(**e) for e in expenses 
                if e['user_id'] == user_id
            ]
            
            # Sort by date (newest first)
            user_expenses.sort(key=lambda e: e.date, reverse=True)
            
            if limit:
                user_expenses = user_expenses[:limit]
            
            return user_expenses
            
        except Exception as e:
            logger.error(f"Error getting expenses: {{e}}")
            return []
    
    async def get_total(self, user_id: int, category: Optional[str] = None) -> float:
        \"\"\"Get total expenses for user.\"\"\"
        try:
            expenses = await self.get_user_expenses(user_id)
            
            if category:
                expenses = [e for e in expenses if e.category == category]
            
            return sum(e.amount for e in expenses)
            
        except Exception as e:
            logger.error(f"Error calculating total: {{e}}")
            return 0.0
```

**OUTPUT INSTRUCTIONS:**
- Generate ONLY the Python code
- NO explanations outside code
- Start with imports
- Include ALL necessary dependencies
- Make it production-ready

Generate the complete service code now:"""
    
    return prompt
