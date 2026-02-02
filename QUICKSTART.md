# Quick Start Guide - LLM-Enhanced BotGenerator

## 🚀 Setup (5 minutes)

### 1. Get API Keys

**Choose ONE LLM provider:**

**Option A: Gemini (Recommended - FREE!)**
1. Go to https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key

**Option B: OpenAI (Paid)**
1. Go to https://platform.openai.com/api-keys
2. Create new secret key
3. Copy the key

**Option C: Claude (Paid)**
1. Go to https://console.anthropic.com/
2. Get API key
3. Copy the key

---

### 2. Configure Environment

```bash
cd bot_generator
cp .env.example .env
nano .env  # or use any text editor
```

**Edit .env:**
```env
BOT_TOKEN=your_telegram_bot_token

# Choose provider
LLM_PROVIDER=gemini  # or openai, claude
LLM_API_KEY=your_api_key_here
LLM_MODEL=gemini-pro  # or gpt-4, claude-3-opus-20240229
```

---

### 3. Install Dependencies

```bash
cd /path/to/mcp-telegram-bot\ v1
uv pip install -r requirements.txt
```

---

### 4. Run BotGenerator

```bash
cd bot_generator
uv run python main.py
```

You should see:
```
INFO - BotGenerator AI is running! 🤖
INFO - LLM Service initialized: provider=gemini, model=gemini-pro
INFO - Connected to 5 MCP servers
INFO - SessionManager initialized
```

---

## 💬 Using BotGenerator

### Start Conversation

1. Open Telegram
2. Find your BotGenerator bot
3. Send `/create`

### Natural Conversation

```
You: I want an expense tracker

Bot: Great! A few questions:
     1. Should users categorize expenses?
     2. Do you need export features?
     3. Any specific commands?

You: yes to both, and /add /list /export commands

Bot: Perfect! 📝 Here's what I understand:
     • Expense tracker with categories
     • CSV export
     • Commands: /add, /list, /export
     
     Sound good?

You: yes

Bot: Excellent! Now I need your bot token from @BotFather.
     [instructions...]

You: [paste token]

Bot: ✅ Generating your bot...
     [10-15 seconds later]
     🎉 Your bot is ready!
     [sends ZIP]

You: Can you add a /stats command?

Bot: Sure! Updating...
     [sends updated ZIP]

You: Perfect!

You: /end

Bot: ✅ Project completed!
```

---

## 🎯 Key Features

### Conversational AI
- Natural language understanding
- Smart clarifying questions
- Context-aware responses

### Iterative Refinement
```
Bot delivers ZIP
↓
You: "Add /stats command"
↓
Bot updates and sends new ZIP
↓
Repeat until perfect!
```

### Session Management
- One project at a time
- `/status` - Check progress
- `/end` - Complete project
- Automatic timeout after 60min

---

## 📝 Commands

| Command | Description |
|---------|-------------|
| `/create` | Start new bot project |
| `/end` | Complete current project |
| `/status` | Check project status |
| `/help` | Detailed help |
| `/examples` | See example bots |

---

## 🐛 Troubleshooting

**"LLM_API_KEY not set"**
→ Add your API key to `.env`

**"Unsupported LLM provider"**
→ Use: `gemini`, `openai`, or `claude`

**"Invalid token format"**
→ Get token from @BotFather, format: `12345:ABCdef...`

**Bot doesn't respond**
→ Check bot is running and token is correct

---

## 💡 Tips

1. **Be conversational** - describe in your own words
2. **Answer questions** - helps AI understand better
3. **Request changes** - anytime after generation
4. **One project at a time** - finish or `/end` before new one
5. **Use `/status`** - see what's happening

---

## 🎊 Example Flows

### Quick Bot
```
/create
→ "simple echo bot"
→ [paste token]
→ Download ZIP
→ /end
```

### Complex Bot with Iteration
```
/create
→ "expense tracker with categories"
→ Bot asks questions
→ Answer each one
→ [paste token]
→ Download ZIP
→ "Add /stats command"
→ Download updated ZIP  
→ "Add PDF export"
→ Download final ZIP
→ /end
```

---

Enjoy building with AI! 🚀
