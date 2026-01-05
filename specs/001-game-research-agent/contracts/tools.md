# Tool Contracts: Game Research Agent

**Feature**: 001-game-research-agent
**Date**: 2026-01-04

## Overview

This document defines the contracts for the three required agent tools. These names are mandated by the project constitution and rubric.

---

## Tool 1: retrieve_game

**Purpose**: Search the vector database for game information

### OpenAI Function Schema

```json
{
  "type": "function",
  "function": {
    "name": "retrieve_game",
    "description": "Search the internal game knowledge base using semantic search. Use this tool first when answering questions about video games.",
    "strict": true,
    "parameters": {
      "type": "object",
      "properties": {
        "query": {
          "type": "string",
          "description": "The search query - can be a game title, question, or topic"
        },
        "top_k": {
          "type": "integer",
          "description": "Number of results to return (default: 3)",
          "default": 3
        }
      },
      "required": ["query"],
      "additionalProperties": false
    }
  }
}
```

### Python Signature

```python
def retrieve_game(query: str, top_k: int = 3) -> dict:
    """
    Search the vector database for game information.

    Args:
        query: Natural language search query
        top_k: Number of results to return (default 3)

    Returns:
        dict with keys:
            - documents: list[str] - Retrieved document texts
            - metadatas: list[dict] - Game metadata for each result
            - distances: list[float] - Similarity distances
            - ids: list[str] - Document IDs
    """
```

### Example Input/Output

**Input**:
```python
retrieve_game(query="Who made FIFA 21?", top_k=3)
```

**Output**:
```python
{
    "documents": [
        "FIFA 21. The latest installment in the FIFA series...",
        "FIFA 20. Previous year's soccer simulation...",
        "PES 2021. Competing soccer game..."
    ],
    "metadatas": [
        {"title": "FIFA 21", "developer": "EA Vancouver", "publisher": "EA Sports", ...},
        {"title": "FIFA 20", "developer": "EA Vancouver", "publisher": "EA Sports", ...},
        {"title": "PES 2021", "developer": "Konami", "publisher": "Konami", ...}
    ],
    "distances": [0.12, 0.35, 0.67],
    "ids": ["game_001", "game_002", "game_015"]
}
```

---

## Tool 2: evaluate_retrieval

**Purpose**: Assess the quality/confidence of retrieved results

### OpenAI Function Schema

```json
{
  "type": "function",
  "function": {
    "name": "evaluate_retrieval",
    "description": "Evaluate the quality of retrieval results and determine if web search fallback is needed. Call this after retrieve_game.",
    "strict": true,
    "parameters": {
      "type": "object",
      "properties": {
        "retrieval_result": {
          "type": "object",
          "description": "The result from retrieve_game",
          "properties": {
            "documents": {"type": "array", "items": {"type": "string"}},
            "distances": {"type": "array", "items": {"type": "number"}}
          },
          "required": ["documents", "distances"]
        },
        "query": {
          "type": "string",
          "description": "The original user query for context"
        }
      },
      "required": ["retrieval_result", "query"],
      "additionalProperties": false
    }
  }
}
```

### Python Signature

```python
def evaluate_retrieval(retrieval_result: dict, query: str) -> dict:
    """
    Assess the quality of retrieved results.

    Args:
        retrieval_result: Output from retrieve_game
        query: Original user query for context

    Returns:
        dict with keys:
            - confidence: float (0-1) - Overall confidence score
            - should_fallback: bool - Whether to use web search
            - top_score: float - Best match similarity
            - reason: str - Explanation of evaluation
    """
```

### Example Input/Output

**Input** (high confidence):
```python
evaluate_retrieval(
    retrieval_result={
        "documents": ["FIFA 21. Soccer simulation..."],
        "distances": [0.12, 0.45, 0.78]
    },
    query="Who developed FIFA 21?"
)
```

**Output**:
```python
{
    "confidence": 0.82,
    "should_fallback": False,
    "top_score": 0.88,
    "reason": "High confidence - top result matches query well"
}
```

**Input** (low confidence):
```python
evaluate_retrieval(
    retrieval_result={
        "documents": ["Some unrelated game..."],
        "distances": [0.85, 0.87, 0.89]
    },
    query="What is Rockstar working on now?"
)
```

**Output**:
```python
{
    "confidence": 0.21,
    "should_fallback": True,
    "top_score": 0.15,
    "reason": "Low confidence - no relevant results found, web search recommended"
}
```

---

## Tool 3: game_web_search

**Purpose**: Fall back to web search when internal knowledge is insufficient

### OpenAI Function Schema

```json
{
  "type": "function",
  "function": {
    "name": "game_web_search",
    "description": "Search the web for game information using Tavily. Use this only when evaluate_retrieval indicates low confidence.",
    "strict": true,
    "parameters": {
      "type": "object",
      "properties": {
        "query": {
          "type": "string",
          "description": "Search query - will be enhanced with 'video game' context"
        },
        "max_results": {
          "type": "integer",
          "description": "Maximum number of results (default: 5)",
          "default": 5
        }
      },
      "required": ["query"],
      "additionalProperties": false
    }
  }
}
```

### Python Signature

```python
def game_web_search(query: str, max_results: int = 5) -> dict:
    """
    Search the web for game information via Tavily.

    Args:
        query: Search query
        max_results: Maximum results to return (default 5)

    Returns:
        dict with keys:
            - results: list[dict] - Search results with title, url, content, score
            - query: str - The executed query
            - error: Optional[str] - Error message if search failed
    """
```

### Example Input/Output

**Input**:
```python
game_web_search(query="What is Rockstar Games working on 2026", max_results=3)
```

**Output**:
```python
{
    "results": [
        {
            "title": "GTA 6 Release Date Confirmed - IGN",
            "url": "https://www.ign.com/articles/gta-6-release-date",
            "content": "Rockstar Games has confirmed GTA 6 will release...",
            "score": 0.95
        },
        {
            "title": "Rockstar Games Official News",
            "url": "https://www.rockstargames.com/news",
            "content": "Latest updates from Rockstar Games...",
            "score": 0.82
        }
    ],
    "query": "video game What is Rockstar Games working on 2026",
    "error": None
}
```

---

## Tool Orchestration Flow

```
User Query
    │
    ▼
┌─────────────────┐
│  retrieve_game  │
└────────┬────────┘
         │
         ▼
┌─────────────────────┐
│ evaluate_retrieval  │
└────────┬────────────┘
         │
         ├── confidence >= 0.6 ──▶ Generate response from internal data
         │
         └── confidence < 0.6 ──▶ ┌─────────────────┐
                                  │ game_web_search │
                                  └────────┬────────┘
                                           │
                                           ▼
                                  Generate response from web data
```

---

## Error Contracts

### retrieve_game Errors

| Error | Cause | Response |
|-------|-------|----------|
| Empty results | No matches in DB | Return empty lists |
| Collection not found | DB not initialized | Raise RuntimeError |

### evaluate_retrieval Errors

| Error | Cause | Response |
|-------|-------|----------|
| Empty input | No retrieval results | Return confidence=0, should_fallback=True |
| Invalid format | Malformed input | Raise ValueError |

### game_web_search Errors

| Error | Cause | Response |
|-------|-------|----------|
| Timeout | Tavily API slow | Retry 3x, then return error |
| Rate limit | 100 RPM exceeded | Return error with message |
| Auth failure | Invalid API key | Raise RuntimeError |
