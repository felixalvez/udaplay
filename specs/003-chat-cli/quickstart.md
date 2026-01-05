# Quickstart: Chat CLI Interface

**Feature Branch**: `003-chat-cli`
**Date**: 2026-01-04

## Prerequisites

Before using the Chat CLI, ensure:

1. **ChromaDB is populated**: Run Notebook 1 first
   ```bash
   jupyter notebook Udaplay_01_solution_project.ipynb
   # Execute all cells
   ```

2. **Environment variables are set**: Check `.env` file exists with:
   ```env
   OPENAI_API_KEY=sk-your-key-here
   TAVILY_API_KEY=tvly-your-key-here
   ```

3. **Dependencies installed**:
   ```bash
   pip install -r requirements.txt
   ```

---

## Running the CLI

### Start the Chat Interface

```bash
python cli.py
```

**Expected Output**:
```
🎮 UdaPlay - Game Research Agent CLI
=====================================
Ask me anything about video games!
Type /help for available commands.

🎮 >
```

---

## Usage Examples

### Basic Q&A

```
🎮 > Who developed FIFA 21?

**Answer:** FIFA 21 was developed by EA Vancouver.

**Source:** Internal Knowledge
**Confidence:** 78%

**Citations:**
- Internal Knowledge: FIFA 21

**Reasoning:** High confidence match found (top similarity: 0.82)
```

### Multi-Turn Conversation

```
🎮 > When was Elden Ring released?

**Answer:** Elden Ring was released on February 25, 2022.
[...]

🎮 > What studio made it?

**Answer:** Elden Ring was developed by FromSoftware.
[...]

🎮 > What platforms is it on?

**Answer:** Elden Ring is available on PlayStation 4, PlayStation 5, Xbox One, Xbox Series X/S, and PC.
[...]
```

### Game Recommendations

```
🎮 > /recommend Elden Ring

🎯 Games similar to Elden Ring (Action RPG):

  1. Dark Souls III
     Developer: FromSoftware
     Similarity: 87%
     Reason: Same genre (Action RPG) and same developer (FromSoftware)

  2. Bloodborne
     Developer: FromSoftware
     Similarity: 82%
     Reason: Same genre (Action RPG) and same developer (FromSoftware)

  3. The Witcher 3: Wild Hunt
     Developer: CD Projekt Red
     Similarity: 76%
     Reason: Same genre (Action RPG)
```

### Web Search Fallback

```
🎮 > What is GTA 6 release date?

**Answer:** Based on recent announcements, GTA 6 is expected to release in Fall 2025...

**Source:** Web Search
**Confidence:** 42%

**Citations:**
- [Rockstar Games Announces GTA 6](https://www.rockstargames.com/...)

**Reasoning:** Low confidence - top similarity 0.35 below threshold, web search recommended
```

---

## Available Commands

| Command | Description |
|---------|-------------|
| `/help` | Show available commands |
| `/reset` | Clear conversation history (start fresh) |
| `/recommend <game>` | Find games similar to specified title |
| `/quit` or `/exit` | Exit the CLI |
| `Ctrl+C` | Emergency exit |

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `OPENAI_API_KEY not found` | Check `.env` file exists and contains the key |
| `ChromaDB empty` | Run Notebook 1 first to populate the database |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| Slow responses | Normal for first query (model loading); subsequent queries faster |

---

## Verification Checklist

After implementation, verify these scenarios work:

- [ ] CLI starts with welcome message
- [ ] Basic query returns answer with confidence and citations
- [ ] Multi-turn conversation maintains context
- [ ] `/recommend Elden Ring` returns similar games
- [ ] `/reset` clears conversation context
- [ ] `/help` shows command list
- [ ] `/quit` exits cleanly
- [ ] `Ctrl+C` exits cleanly
- [ ] Query about unknown game triggers web search
- [ ] Empty input prompts for valid question

---

## File Structure After Implementation

```
udaplay/
├── cli.py                  # NEW: Run this to start the CLI
├── game_agent.py           # NEW: Shared agent logic
├── Udaplay_01_solution_project.ipynb   # Run first to populate ChromaDB
├── Udaplay_02_solution_project.ipynb   # Still works (imports from game_agent.py)
├── data/games.json         # 30 games
├── chroma_db/              # Vector database
├── requirements.txt        # No changes needed
├── README.md               # Updated with CLI usage
└── .env                    # Your API keys
```
