# UdaPlay - AI Game Research Agent

## Project Overview

UdaPlay is an AI Research Agent for answering natural language questions about video games. It uses a two-tier information retrieval system:

1. **Primary**: RAG (Retrieval Augmented Generation) over a local ChromaDB vector database
2. **Secondary**: Web search via Tavily API when internal knowledge is insufficient

**Target Users**: Executives, analysts, and gamers at a gaming analytics company

**Example Queries**:
- "Who developed FIFA 21?"
- "When was God of War Ragnarok released?"
- "What platform was Pokemon Red launched on?"
- "What is Rockstar Games working on right now?"

## Technical Stack (Fixed - Do Not Change)

| Component       | Package                  | Purpose                    |
|-----------------|--------------------------|----------------------------|
| Language        | Python 3.x               | Runtime                    |
| Vector DB       | chromadb>=1.0.4          | RAG storage & retrieval    |
| LLM Client      | openai>=1.73.0           | Embeddings & completions   |
| Validation      | pydantic>=2.11.3         | Data models & type safety  |
| Config          | python-dotenv>=1.1.0     | Environment variables      |
| Web Search      | tavily-python>=0.5.4     | Fallback search            |

## Required Environment Variables

```bash
OPENAI_API_KEY=sk-...    # For embeddings and LLM calls
TAVILY_API_KEY=tvly-...  # For web search fallback
```

**CRITICAL**: Never commit `.env` files. Always use `python-dotenv` to load.

## Deliverables (Exact Filenames Required)

| Notebook | Purpose |
|----------|---------|
| `Udaplay_01_solution_project.ipynb` | RAG Pipeline - ChromaDB setup, data processing, semantic search |
| `Udaplay_02_solution_project.ipynb` | Agent Implementation - Tools, state machine, reporting |

## Required Agent Tools (Exact Names)

```python
def retrieve_game(query: str) -> dict:
    """Search the vector database for game information."""
    pass

def evaluate_retrieval(results: dict) -> dict:
    """Assess the quality/confidence of retrieved results."""
    pass

def game_web_search(query: str) -> dict:
    """Fall back to web search via Tavily when internal knowledge is insufficient."""
    pass
```

## Agent Workflow Pattern

The agent MUST implement a state machine with this flow:

```
START → retrieve_game → evaluate_retrieval → [confidence check]
                                                    ↓
                              HIGH confidence → generate_response → END
                              LOW confidence  → game_web_search → generate_response → END
```

## Project Structure

```
udaplay/
├── CLAUDE.md                           # This file
├── README.md                           # Project readme
├── .env                                # API keys (gitignored)
├── .gitignore                          # Must include .env
├── Udaplay_01_solution_project.ipynb   # Part 1: RAG Pipeline
├── Udaplay_02_solution_project.ipynb   # Part 2: Agent Implementation
├── data/                               # Game JSON files (if provided)
├── .specify/
│   └── memory/
│       └── constitution.md             # Project principles & constraints
└── specs/
    └── 001-game-research-agent/
        └── spec.md                     # Feature specification
```

## Constitution Principles (Summary)

1. **KISS**: Simplest solution that meets requirements
2. **DRY**: Extract only after 3+ repetitions
3. **Human Readability**: Self-documenting code, PEP 8, small cells
4. **Security First**: No hardcoded secrets, .env files gitignored

Full constitution: `.specify/memory/constitution.md`

## Key Constraints

- **Files under 200 lines**: Split when larger
- **Max 2 levels directory depth**: Keep structure flat
- **Single responsibility**: Each function does one thing
- **Type hints required**: Use Pydantic models where appropriate
- **Citations required**: All agent responses must cite sources

## Development Workflow

1. **RAG Pipeline First** (Notebook 1):
   - Load game JSON data
   - Create embeddings
   - Store in ChromaDB
   - Test semantic search

2. **Agent Second** (Notebook 2):
   - Implement three tools
   - Build state machine
   - Add response formatting with citations
   - Run example queries

## Common Patterns

### Loading Environment Variables
```python
from dotenv import load_dotenv
import os

load_dotenv()
assert os.getenv('OPENAI_API_KEY') is not None
assert os.getenv('TAVILY_API_KEY') is not None
```

### ChromaDB Initialization
```python
import chromadb

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(name="games")
```

### Tavily Search
```python
from tavily import TavilyClient

tavily = TavilyClient(api_key=os.getenv('TAVILY_API_KEY'))
results = tavily.search(query="game query here")
```

## Testing Checklist

Before submission, verify:

- [ ] Notebook 1 runs top-to-bottom without errors
- [ ] Notebook 2 runs top-to-bottom without errors
- [ ] At least 3 example queries demonstrated
- [ ] Internal knowledge queries return correct answers
- [ ] Web fallback triggers for unknown games
- [ ] All responses include source citations
- [ ] No API keys in committed code

## Recent Changes
- 003-chat-cli: Added Python 3.x (per constitution - fixed requirement) + chromadb>=1.0.4, openai>=1.73.0, pydantic>=2.11.3, python-dotenv>=1.1.0, tavily-python>=0.5.4 (all existing)
- 002-standout-enhancements: Added Python 3.x (per constitution - fixed requirement) + chromadb>=1.0.4, openai>=1.73.0, pydantic>=2.11.3, python-dotenv>=1.1.0, tavily-python>=0.5.4, matplotlib (new for visualization)
- 001-game-research-agent: ChromaDB vector database for RAG, JSON files for game data

## Active Technologies
- Python 3.x (per constitution - fixed requirement) + chromadb>=1.0.4, openai>=1.73.0, pydantic>=2.11.3, python-dotenv>=1.1.0, tavily-python>=0.5.4 (all existing) (003-chat-cli)
