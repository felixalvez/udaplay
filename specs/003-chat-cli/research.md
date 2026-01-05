# Research: Chat CLI Interface

**Feature Branch**: `003-chat-cli`
**Date**: 2026-01-04
**Purpose**: Resolve technical decisions before implementation

## Research Topics

### 1. Code Extraction Strategy

**Question**: How should we extract `GameAgent` and tools from Notebook 2 into a reusable module?

**Decision**: Create `game_agent.py` with all agent logic; update Notebook 2 to import from it.

**Rationale**:
- Follows DRY principle (code reused by both notebook and CLI)
- Preserves notebook's ability to run independently
- Minimal refactoring required (copy-paste + adjust imports)
- Notebook can still demonstrate the agent inline while using shared code

**Alternatives Considered**:
| Alternative | Rejected Because |
|-------------|------------------|
| Keep code duplicated in notebook and CLI | Violates DRY; maintenance burden |
| Convert notebook to script entirely | Breaks rubric requirement for notebook deliverables |
| Use `%run` magic to include notebook cells | Fragile; doesn't work outside Jupyter context |

**Implementation Notes**:
- Extract: `AgentState`, `WebSearchResultItem`, `WebSearchResult`, `AgentResponse`, `GameAgent`
- Extract: `retrieve_game()`, `evaluate_retrieval()`, `game_web_search()`, `recommend_similar()`
- Keep ChromaDB initialization in module (with configurable path)
- Notebook 2 imports and uses these; CLI imports and uses these

---

### 2. CLI Input/Output Pattern

**Question**: What's the best pattern for the interactive REPL loop?

**Decision**: Use Python's built-in `input()` with a simple while loop and try/except for KeyboardInterrupt.

**Rationale**:
- Simplest solution that meets requirements (KISS principle)
- No external dependencies required
- Works cross-platform (macOS, Linux, Windows)
- Sufficient for single-user interactive sessions

**Alternatives Considered**:
| Alternative | Rejected Because |
|-------------|------------------|
| `readline` module | Over-engineered for simple Q&A; adds history complexity |
| `prompt_toolkit` | External dependency; not in requirements.txt |
| `click` library | Designed for CLI args, not interactive REPL |
| `argparse` | For command-line arguments, not interactive input |

**Implementation Pattern**:
```python
def main():
    print_welcome()
    agent = GameAgent()

    while True:
        try:
            user_input = input("\n🎮 > ").strip()
            if not user_input:
                continue
            if user_input.startswith("/"):
                handle_command(user_input, agent)
            else:
                response = agent.query(user_input)
                print(response.format_output())
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
```

---

### 3. Slash Command Design

**Question**: How should slash commands be parsed and executed?

**Decision**: Simple string matching with a command handler dictionary.

**Rationale**:
- Only 4 commands needed (`/help`, `/reset`, `/quit`, `/recommend`)
- No complex argument parsing required
- Easy to extend if needed later
- Follows KISS principle

**Command Specification**:
| Command | Action | Arguments |
|---------|--------|-----------|
| `/help` | Display available commands | None |
| `/reset` | Clear conversation history | None |
| `/quit` or `/exit` | Exit the CLI | None |
| `/recommend <game>` | Find similar games | Game title (rest of line) |

**Implementation Pattern**:
```python
def handle_command(cmd: str, agent: GameAgent) -> bool:
    """Handle slash commands. Returns True if should exit."""
    parts = cmd.split(maxsplit=1)
    command = parts[0].lower()
    arg = parts[1] if len(parts) > 1 else ""

    if command in ("/quit", "/exit"):
        return True
    elif command == "/help":
        print_help()
    elif command == "/reset":
        agent.reset_conversation()
        print("Conversation reset.")
    elif command == "/recommend":
        handle_recommend(arg)
    else:
        print(f"Unknown command: {command}")
    return False
```

---

### 4. Output Formatting

**Question**: How should CLI output be formatted for readability?

**Decision**: Reuse `AgentResponse.format_output()` with minimal terminal enhancements.

**Rationale**:
- Existing `format_output()` method produces clean markdown-style output
- Terminal naturally renders markdown-like text (bold with `**` visible)
- No need for ANSI colors (keeps it simple and portable)
- Matches notebook output format (per spec SC-006)

**Alternatives Considered**:
| Alternative | Rejected Because |
|-------------|------------------|
| `rich` library | External dependency; over-engineered |
| ANSI color codes | Platform-dependent; accessibility concerns |
| Plain text only | Loses structure from existing format |

**Output Example**:
```
**Answer:** FIFA 21 was developed by EA Vancouver.

**Source:** Internal Knowledge
**Confidence:** 78%

**Citations:**
- Internal Knowledge: FIFA 21

**Reasoning:** High confidence match found (top similarity: 0.82)
```

---

### 5. Error Handling Strategy

**Question**: How should errors be handled and displayed?

**Decision**: Catch exceptions at the REPL level, display user-friendly messages, and continue the loop.

**Rationale**:
- Graceful degradation (per spec edge cases)
- User stays in the CLI even if one query fails
- Detailed errors only shown for startup failures (API keys, ChromaDB)

**Error Categories**:
| Error Type | Handling |
|------------|----------|
| Missing API keys | Exit with clear message before loop starts |
| ChromaDB not found | Warning + exit; instruct to run Notebook 1 |
| Query failure | Print error, continue accepting queries |
| Web search failure | Handled by existing retry logic in tool |
| KeyboardInterrupt | Clean exit with farewell message |

---

## Dependencies Confirmed

All required dependencies are already in `requirements.txt`:
- `chromadb>=1.0.4` - Vector database
- `openai>=1.73.0` - LLM client
- `pydantic>=2.11.3` - Data models
- `python-dotenv>=1.1.0` - Environment loading
- `tavily-python>=0.5.4` - Web search

**No new dependencies required.**

---

## Summary of Decisions

| Topic | Decision |
|-------|----------|
| Code structure | Extract to `game_agent.py`, import in notebook + CLI |
| CLI pattern | Simple `input()` loop with try/except |
| Commands | String matching with handler dictionary |
| Output | Reuse `format_output()`, no external formatting libraries |
| Errors | Catch at REPL level, continue on query errors |
| Dependencies | None new; reuse existing |

**All NEEDS CLARIFICATION items resolved. Ready for Phase 1.**
