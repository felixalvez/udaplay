# Research: Game Research Agent

**Feature**: 001-game-research-agent
**Date**: 2026-01-04
**Status**: Complete

## Overview

This document captures research findings for implementing the UdaPlay Game Research Agent. All technical decisions are informed by the project constitution (v1.1.0) which mandates specific libraries.

---

## 1. ChromaDB RAG Pipeline

### Embedding Model Selection

**Decision**: Use `text-embedding-3-small` via OpenAI API

**Rationale**:
- 5x cheaper than ada-002 ($0.00002/1k tokens)
- Better semantic performance (MTEB 62.3% vs 61.0%)
- Superior multilingual support (MIRACL 44.0% vs 31.4%)
- Default 1536 dimensions; can reduce to 256 if needed

**Alternatives Considered**:
- `text-embedding-ada-002`: Legacy, more expensive, no advantage
- Local models (sentence-transformers): Adds complexity, violates KISS

### Game Data Structure for Embedding

**Decision**: Combine title + description + genre into single searchable text; store structured fields as metadata

**Rationale**:
- Concatenated text optimizes vector similarity search
- Metadata enables precise filtering (by platform, year, publisher)
- Keeps embeddings semantically dense without noise

**Code Pattern**:
```python
# Combine for embedding
searchable_text = f"{game['title']}. {game['description']}. Genre: {game['genre']}"

# Store as metadata for filtering
metadata = {
    "title": game["title"],
    "developer": game["developer"],
    "publisher": game["publisher"],
    "release_date": game["release_date"],
    "platforms": ", ".join(game["platforms"]),
    "genre": game["genre"]
}
```

### ChromaDB Persistence

**Decision**: Use `PersistentClient` with cosine distance metric

**Rationale**:
- Persists data across notebook restarts
- Cosine distance is standard for semantic embeddings
- Handles variable text lengths better than L2

**Code Pattern**:
```python
import chromadb
from chromadb.utils import embedding_functions

client = chromadb.PersistentClient(path="./chroma_db")
openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key=os.getenv("OPENAI_API_KEY"),
    model_name="text-embedding-3-small"
)
collection = client.get_or_create_collection(
    name="games",
    embedding_function=openai_ef,
    metadata={"hnsw:space": "cosine"}
)
```

### Chunk Size

**Decision**: No chunking needed for game metadata

**Rationale**:
- Game entries (title + description) rarely exceed 256 tokens
- Chunking adds complexity without benefit for short documents
- Each game is a single atomic document

---

## 2. OpenAI Agent Implementation

### Tool Calling Pattern

**Decision**: Use OpenAI function calling with strict mode enabled

**Rationale**:
- Strict mode guarantees JSON schema compliance
- Eliminates hallucinated parameters
- Native support in openai>=1.73.0

**Code Pattern**:
```python
tools = [
    {
        "type": "function",
        "function": {
            "name": "retrieve_game",
            "description": "Search the game knowledge base",
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"}
                },
                "required": ["query"],
                "additionalProperties": False
            }
        }
    }
]
```

### State Machine Pattern

**Decision**: Implement explicit state enum with transition function

**Rationale**:
- Rubric requires "state machine or similar abstraction"
- Enum-based states are simple and readable
- Avoids heavy frameworks (LangGraph, etc.) per KISS principle

**Code Pattern**:
```python
from enum import Enum

class AgentState(Enum):
    RETRIEVE = "retrieve"
    EVALUATE = "evaluate"
    WEB_SEARCH = "web_search"
    GENERATE = "generate"
    DONE = "done"

def transition(state: AgentState, context: dict) -> AgentState:
    if state == AgentState.RETRIEVE:
        return AgentState.EVALUATE
    elif state == AgentState.EVALUATE:
        if context["confidence"] < 0.6:
            return AgentState.WEB_SEARCH
        return AgentState.GENERATE
    elif state == AgentState.WEB_SEARCH:
        return AgentState.GENERATE
    elif state == AgentState.GENERATE:
        return AgentState.DONE
    return AgentState.DONE
```

### Confidence Scoring

**Decision**: Use retrieval similarity score with threshold of 0.6

**Rationale**:
- ChromaDB returns distance scores (lower = more similar for cosine)
- Convert to similarity: `1 - distance`
- 0.6 threshold balances precision vs. fallback frequency
- Can tune based on testing

**Code Pattern**:
```python
def evaluate_retrieval(results: dict) -> dict:
    if not results["documents"] or not results["documents"][0]:
        return {"confidence": 0.0, "should_fallback": True}

    # ChromaDB returns distances; convert to similarity
    distances = results["distances"][0]
    similarities = [1 - d for d in distances]

    top_score = similarities[0] if similarities else 0
    avg_score = sum(similarities) / len(similarities) if similarities else 0

    # Gap between top results indicates confidence
    gap = similarities[0] - similarities[1] if len(similarities) > 1 else 0

    confidence = (0.5 * top_score) + (0.3 * avg_score) + (0.2 * min(gap / 0.3, 1.0))

    return {
        "confidence": confidence,
        "should_fallback": confidence < 0.6,
        "top_score": top_score
    }
```

### Conversation History

**Decision**: Simple list-based message history

**Rationale**:
- OpenAI Chat API accepts messages list natively
- No need for external session management
- Append user/assistant messages each turn

**Code Pattern**:
```python
class GameAgent:
    def __init__(self):
        self.messages = [
            {"role": "system", "content": "You are a video game research assistant..."}
        ]

    def query(self, user_input: str) -> str:
        self.messages.append({"role": "user", "content": user_input})
        # ... process and get response
        self.messages.append({"role": "assistant", "content": response})
        return response
```

---

## 3. Tavily Web Search Integration

### API Configuration

**Decision**: Use `search_depth="basic"` with `max_results=5`

**Rationale**:
- Basic search costs 1 credit (vs 2 for advanced)
- 5 results provide sufficient context
- `include_answer=False` lets our LLM synthesize (better citations)

**Code Pattern**:
```python
from tavily import TavilyClient

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def game_web_search(query: str) -> dict:
    response = tavily.search(
        query=f"video game {query}",  # Add domain context
        search_depth="basic",
        max_results=5,
        include_answer=False
    )
    return response
```

### Error Handling

**Decision**: Implement retry with exponential backoff; graceful degradation

**Rationale**:
- Tavily occasionally returns 504 timeouts
- 3 retries with backoff handles transient failures
- If all retries fail, return empty results (don't crash agent)

**Code Pattern**:
```python
import time

def search_with_retry(query: str, max_retries: int = 3) -> dict:
    for attempt in range(max_retries):
        try:
            return tavily.search(query=query, search_depth="basic", timeout=30)
        except Exception as e:
            if attempt == max_retries - 1:
                print(f"Web search failed after {max_retries} attempts: {e}")
                return {"results": [], "error": str(e)}
            time.sleep(2 ** attempt)  # 1s, 2s, 4s backoff
    return {"results": []}
```

### Citation Extraction

**Decision**: Extract title and URL from each result; format as markdown links

**Rationale**:
- Rubric requires source citations
- Tavily provides title/URL per result
- Markdown links work in notebook output

**Code Pattern**:
```python
def format_web_citations(response: dict) -> str:
    citations = []
    for result in response.get("results", []):
        title = result.get("title", "Source")
        url = result.get("url", "")
        citations.append(f"- [{title}]({url})")
    return "\n".join(citations)
```

---

## 4. Response Formatting

### Output Structure

**Decision**: Structured response with answer, source type, and citations

**Rationale**:
- Rubric requires clear source indication
- Structured output aids demonstration/grading
- Pydantic model ensures consistency

**Code Pattern**:
```python
from pydantic import BaseModel
from typing import Literal

class AgentResponse(BaseModel):
    answer: str
    source: Literal["internal_knowledge", "web_search", "combined"]
    confidence: float
    citations: list[str]
    reasoning: str  # Shows tool usage for rubric requirement
```

---

## Summary of Key Decisions

| Component | Decision | Rationale |
|-----------|----------|-----------|
| Embedding Model | text-embedding-3-small | Cost, performance |
| Vector DB | ChromaDB PersistentClient | Persistence, simplicity |
| Distance Metric | Cosine | Standard for semantic search |
| Confidence Threshold | 0.6 | Balance precision/recall |
| State Machine | Enum-based | Simple, readable, rubric-compliant |
| Web Search | Tavily basic, 5 results | Cost-effective, sufficient context |
| Error Handling | 3 retries, exponential backoff | Robustness |
| History | List-based messages | Native OpenAI format |
