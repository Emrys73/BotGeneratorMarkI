"""Prompt templates for generating handler code."""

from typing import List, Dict, Any


def create_handler_prompt(
    command_name: str,
    bot_type: str,
    description: str,
    architecture: Dict[str, Any],
    features: List[str]
) ->str:
    """Create prompt for handler generation."""
    
    framework = architecture.get("framework", "aiogram")
    needs_fsm = architecture.get("needs_fsm", False)
    database = architecture.get("database", "none")
    
    # Get relevant example based on bot type
    example = get_handler_example(bot_type, command_name)
    
    prompt = f"""You are an expert Python developer specializing in Telegram bots using {framework} 3.x.

Generate a COMPLETE, PRODUCTION-READY handler for the following command:

**Command:** /{command_name}
**Bot Type:** {bot_type}
**Description:** {description}
**Required Features:** {', '.join(features) if features else 'Basic command handling'}

**Architecture Context:**
- Framework: {framework}
- Database: {database}
- State Management: {'FSM (Finite State Machine)' if needs_fsm else 'Simple handlers'}
- Parse Mode: HTML

**CRITICAL REQUIREMENTS:**
1. ✅ FULL implementation - NO placeholders, NO TODOs, NO "implement here" comments
2. ✅ Proper error handling with try-except blocks
3. ✅ Input validation (check for empty input, invalid formats, etc.)
4. ✅ User-friendly HTML-formatted messages with emojis
5. ✅ Follow aiogram 3.x best practices (use Router, proper imports)
6. ✅ Include complete docstrings
7. ✅ If FSM is needed, implement ALL state handlers
8. ✅ Handle edge cases (invalid input, errors, cancellation)

**Code Style:**
- Use async/await properly
- Type hints for function parameters
- Descriptive variable names
- Clear error messages for users
- HTML formatting: use <b>, <i>, <code> tags

{example}

**OUTPUT INSTRUCTIONS:**
- Generate ONLY the Python code
- NO explanations or markdown outside code block
- Start directly with the imports
- Include ALL necessary imports
- Make it production-ready and fully functional

Generate the complete handler code now:"""
    
    return prompt


def get_handler_example(bot_type: str, command_name: str) -> str:
    """Get relevant example code for the bot type."""
    
    if bot_type == "expense_tracker" and command_name == "add":
        return """**Example Implementation Reference (Expense Tracker /add):**

```python
\"\"\"Add expense handler with FSM.\"\"\"

from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from datetime import datetime
import logging

router = Router()
logger = logging.getLogger(__name__)


class ExpenseStates:
    WAITING_FOR_AMOUNT = "waiting_amount"
    WAITING_FOR_CATEGORY = "waiting_category"
    WAITING_FOR_NOTE = "waiting_note"


@router.message(Command("add"))
async def start_add_expense(message: types.Message, state: FSMContext):
    \"\"\"Start expense addition flow.\"\"\"
    await state.set_state(ExpenseStates.WAITING_FOR_AMOUNT)
    await message.answer(
        "💰 <b>Add New Expense</b>\\n\\n"
        "Please enter the amount (e.g., 25.50):",
        parse_mode="HTML"
    )


@router.message(ExpenseStates.WAITING_FOR_AMOUNT)
async def process_amount(message: types.Message, state: FSMContext):
    \"\"\"Process expense amount.\"\"\"
    try:
        amount_text = message.text.strip().replace('$', '')
        amount = float(amount_text)
        
        if amount <= 0:
            await message.answer("❌ Amount must be positive. Try again:")
            return
        
        if amount > 1000000:
            await message.answer("❌ Amount too large. Try again:")
            return
        
        await state.update_data(amount=amount)
        await state.set_state(ExpenseStates.WAITING_FOR_CATEGORY)
        
        # Category keyboard
        from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="🍔 Food"), KeyboardButton(text="🚗 Transport")],
                [KeyboardButton(text="🏠 Housing"), KeyboardButton(text="🎮 Entertainment")],
                [KeyboardButton(text="📚 Other")]
            ],
            resize_keyboard=True
        )
        
        await message.answer(
            f"✅ Amount: <b>${amount:.2f}</b>\\n\\n"
            "Select a category:",
            reply_markup=keyboard,
            parse_mode="HTML"
        )
        
    except ValueError:
        await message.answer(
            "❌ Invalid amount. Please enter a number (e.g., 25.50):"
        )


@router.message(ExpenseStates.WAITING_FOR_CATEGORY)
async def process_category(message: types.Message, state: FSMContext):
    \"\"\"Process category selection.\"\"\"
    category = message.text.strip()
    
    # Remove emoji if present
    category = category.split()[-1] if ' ' in category else category
    
    await state.update_data(category=category)
    await state.set_state(ExpenseStates.WAITING_FOR_NOTE)
    
    from aiogram.types import ReplyKeyboardRemove
    await message.answer(
        f"✅ Category: <b>{category}</b>\\n\\n"
        "Add a note (optional):\\n"
        "Send /skip to continue without note",
        reply_markup=ReplyKeyboardRemove(),
        parse_mode="HTML"
    )


@router.message(ExpenseStates.WAITING_FOR_NOTE, Command("skip"))
async def skip_note(message: types.Message, state: FSMContext):
    \"\"\"Skip note and save expense.\"\"\"
    await save_expense(message, state, note=None)


@router.message(ExpenseStates.WAITING_FOR_NOTE)
async def process_note(message: types.Message, state: FSMContext):
    \"\"\"Process expense note.\"\"\"
    note = message.text.strip()
    if len(note) > 200:
        await message.answer("❌ Note too long (max 200 chars). Try again:")
        return
    await save_expense(message, state, note=note)


async def save_expense(message: types.Message, state: FSMContext, note: str = None):
    \"\"\"Save expense to storage.\"\"\"
    data = await state.get_data()
    
    try:
        # Store expense (simplified - in real bot would use database)
        expense_data = {
            'user_id': message.from_user.id,
            'amount': data['amount'],
            'category': data['category'],
            'note': note,
            'date': datetime.now().isoformat()
        }
        
        logger.info(f"Saved expense: {expense_data}")
        
        await state.clear()
        
        summary = (
            "✅ <b>Expense Added!</b>\\n\\n"
            f"💵 Amount: ${data['amount']:.2f}\\n"
            f"📁 Category: {data['category']}\\n"
        )
        
        if note:
            summary += f"📝 Note: {note}\\n"
        
        summary += f"\\n🗓 Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
        await message.answer(summary, parse_mode="HTML")
        
    except Exception as e:
        logger.error(f"Error saving expense: {e}")
        await message.answer("❌ Failed to save expense. Please try again.")
        await state.clear()
```

Use this as a reference for code quality and completeness."""

    # Add more examples for other bot types
    elif command_name in ["start", "help"]:
        return """**Example Implementation Reference (Common commands):**

```python
from aiogram import Router, types
from aiogram.filters import Command

router = Router()


@router.message(Command("start"))
async def start_handler(message: types.Message):
    \"\"\"Handle /start command.\"\"\"
    user_name = message.from_user.first_name or "there"
    
    welcome_text = (
        f"👋 <b>Hello, {user_name}!</b>\\n\\n"
        "Welcome to the bot!\\n\\n"
        "<b>Available commands:</b>\\n"
        "/help - Show help message\\n"
        "/start - Start the bot\\n"
    )
    
    await message.answer(welcome_text, parse_mode="HTML")
```"""
    
    else:
        return """**Example Implementation Pattern:**

```python
from aiogram import Router, types
from aiogram.filters import Command
import logging

router = Router()
logger = logging.getLogger(__name__)


@router.message(Command("example"))
async def example_handler(message: types.Message):
    \"\"\"Handle /example command.\"\"\"
    try:
        # Your implementation logic here
        result = process_user_request(message.text)
        
        await message.answer(
            f"✅ <b>Success!</b>\\n\\n"
            f"Result: {result}",
            parse_mode="HTML"
        )
        
    except ValueError as e:
        await message.answer(f"❌ Invalid input: {e}")
    except Exception as e:
        logger.error(f"Error: {e}")
        await message.answer("❌ Something went wrong. Please try again.")
```"""
