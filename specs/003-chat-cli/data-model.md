# Data Model: Chat CLI Interface

**Feature Branch**: `003-chat-cli`
**Date**: 2026-01-04

## Overview

The Chat CLI reuses existing data models from Notebook 2. No new entities are required—this document describes the models being extracted into the shared `game_agent.py` module.

## Entities

### AgentState (Enum)

State machine states for the agent workflow.

| Value | Description |
|-------|-------------|
| `RETRIEVE` | Searching vector database |
| `EVALUATE` | Assessing retrieval quality |
| `WEB_SEARCH` | Falling back to web search |
| `GENERATE` | Generating final response |
| `DONE` | Workflow complete |

**Transitions**:
```
RETRIEVE → EVALUATE → [confidence check]
                          ↓
           HIGH → GENERATE → DONE
           LOW  → WEB_SEARCH → GENERATE → DONE
```

---

### WebSearchResultItem (Pydantic Model)

Single result from Tavily web search.

| Field | Type | Description |
|-------|------|-------------|
| `title` | `str` | Result page title |
| `url` | `str` | Source URL |
| `content` | `str` | Snippet/summary text |
| `score` | `float` | Relevance score (default 0.0) |

---

### WebSearchResult (Pydantic Model)

Container for web search results.

| Field | Type | Description |
|-------|------|-------------|
| `results` | `list[WebSearchResultItem]` | List of search results |
| `query` | `str` | The search query used |
| `error` | `Optional[str]` | Error message if search failed |

**Methods**:
- `to_context() → str`: Format results for LLM consumption
- `get_citations() → list[str]`: Extract markdown-formatted citations

---

### AgentResponse (Pydantic Model)

Structured response from the agent.

| Field | Type | Description |
|-------|------|-------------|
| `answer` | `str` | The generated answer text |
| `source` | `Literal["internal_knowledge", "web_search", "combined"]` | Where the answer came from |
| `confidence` | `float` | Confidence score (0.0 - 1.0) |
| `citations` | `list[str]` | Source citations |
| `reasoning` | `str` | Explanation of confidence evaluation |

**Methods**:
- `format_output() → str`: Format for display in CLI/notebook

**Output Format**:
```
**Answer:** {answer}

**Source:** {source (title case)}
**Confidence:** {confidence:.0%}

**Citations:**
- {citation 1}
- {citation 2}

**Reasoning:** {reasoning}
```

---

### GameAgent (Class)

Main agent orchestrating the RAG + web search workflow.

| Attribute | Type | Description |
|-----------|------|-------------|
| `CONFIDENCE_THRESHOLD` | `float` | 0.6 (60%) - threshold for web fallback |
| `SYSTEM_PROMPT` | `str` | System message for OpenAI |
| `conversation_history` | `list[dict]` | Message history for multi-turn |

**Methods**:
| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `__init__` | - | - | Initialize with empty history |
| `reset_conversation` | - | `None` | Clear conversation history |
| `query` | `user_query: str` | `AgentResponse` | Process a query through the workflow |

---

## Tool Functions

These functions are extracted as module-level functions in `game_agent.py`:

### retrieve_game

```python
def retrieve_game(query: str, top_k: int = 3) -> dict
```

Search ChromaDB for game information.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | `str` | required | Natural language search query |
| `top_k` | `int` | 3 | Number of results to return |

**Returns**: `dict` with keys: `documents`, `metadatas`, `distances`, `ids`

---

### evaluate_retrieval

```python
def evaluate_retrieval(retrieval_result: dict, query: str) -> dict
```

Assess retrieval quality and determine fallback.

| Parameter | Type | Description |
|-----------|------|-------------|
| `retrieval_result` | `dict` | Output from `retrieve_game()` |
| `query` | `str` | Original user query |

**Returns**: `dict` with keys:
- `confidence`: float (0.0 - 1.0)
- `should_fallback`: bool (True if confidence < 0.6)
- `top_score`: float (highest similarity score)
- `reason`: str (explanation)

---

### game_web_search

```python
def game_web_search(query: str, max_results: int = 5) -> dict
```

Search the web via Tavily.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | `str` | required | Search query |
| `max_results` | `int` | 5 | Maximum results |

**Returns**: `dict` with keys: `results`, `query`, `error`

---

### recommend_similar

```python
def recommend_similar(game_title: str, top_k: int = 3) -> dict
```

Find games similar to a given title by genre.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `game_title` | `str` | required | Title to find similar games for |
| `top_k` | `int` | 3 | Number of recommendations |

**Returns**: `dict` with keys:
- `source_game`: str (input title)
- `source_genre`: str or None
- `recommendations`: list of dicts with `title`, `developer`, `genre`, `similarity_score`, `reason`
- `error`: str or None

---

## Relationships

```
┌─────────────┐     uses      ┌──────────────┐
│  GameAgent  │──────────────▶│ retrieve_game│
└─────────────┘               └──────────────┘
       │
       │ uses      ┌───────────────────┐
       ├──────────▶│evaluate_retrieval │
       │           └───────────────────┘
       │
       │ uses      ┌─────────────────┐
       ├──────────▶│ game_web_search │
       │           └─────────────────┘
       │
       │ returns   ┌───────────────┐
       └──────────▶│ AgentResponse │
                   └───────────────┘
                          │
                          │ uses format from
                          ▼
                   ┌─────────────────┐
                   │ WebSearchResult │
                   └─────────────────┘
```

---

## CLI-Specific Entities

The CLI introduces no new data models. It uses:

1. **Input**: Raw string from `input()` prompt
2. **Output**: Formatted string from `AgentResponse.format_output()`
3. **Commands**: Simple string parsing (no model needed)

This keeps the CLI layer thin and focused on I/O, following the KISS principle.
