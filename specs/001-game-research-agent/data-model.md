# Data Model: Game Research Agent

**Feature**: 001-game-research-agent
**Date**: 2026-01-04

## Overview

This document defines the data structures used in the UdaPlay Game Research Agent. All models use Pydantic for validation and type safety per constitution requirements.

---

## Core Entities

### Game

Represents a video game entry in the knowledge base.

```python
from pydantic import BaseModel
from typing import Optional

class Game(BaseModel):
    """A video game entry in the knowledge base."""
    id: str                          # Unique identifier
    title: str                       # Game title
    developer: str                   # Development studio
    publisher: str                   # Publishing company
    release_date: str                # Release date (ISO format or year)
    platforms: list[str]             # List of platforms (PC, PS5, Xbox, etc.)
    genre: str                       # Primary genre
    description: Optional[str] = ""  # Game description/summary

    def to_searchable_text(self) -> str:
        """Combine fields for vector embedding."""
        return f"{self.title}. {self.description}. Genre: {self.genre}. " \
               f"Developer: {self.developer}. Publisher: {self.publisher}."

    def to_metadata(self) -> dict:
        """Extract metadata for ChromaDB filtering."""
        return {
            "id": self.id,
            "title": self.title,
            "developer": self.developer,
            "publisher": self.publisher,
            "release_date": self.release_date,
            "platforms": ", ".join(self.platforms),
            "genre": self.genre
        }
```

**Source**: JSON files provided in dataset
**Storage**: ChromaDB collection `games`

---

### Query

Represents a user's natural language question.

```python
class Query(BaseModel):
    """A user query to the agent."""
    text: str                        # The natural language question
    session_id: Optional[str] = None # For multi-turn tracking
```

**Source**: User input
**Storage**: In-memory (conversation history)

---

### RetrievalResult

Information retrieved from the vector database.

```python
class RetrievalResult(BaseModel):
    """Result from vector database search."""
    documents: list[str]             # Retrieved document texts
    metadatas: list[dict]            # Associated metadata
    distances: list[float]           # Similarity distances (lower = more similar)
    ids: list[str]                   # Document IDs

    @property
    def top_match(self) -> Optional[dict]:
        """Get the best matching result."""
        if self.metadatas:
            return self.metadatas[0]
        return None

    @property
    def similarity_scores(self) -> list[float]:
        """Convert distances to similarity scores (0-1)."""
        return [1 - d for d in self.distances]
```

**Source**: ChromaDB query
**Storage**: Transient (per-query)

---

### EvaluationResult

Assessment of retrieval quality.

```python
class EvaluationResult(BaseModel):
    """Evaluation of retrieval confidence."""
    confidence: float                # Overall confidence score (0-1)
    should_fallback: bool            # Whether to use web search
    top_score: float                 # Best match similarity
    reason: str                      # Explanation for decision

    @classmethod
    def from_retrieval(cls, result: RetrievalResult) -> "EvaluationResult":
        """Calculate confidence from retrieval result."""
        if not result.documents:
            return cls(
                confidence=0.0,
                should_fallback=True,
                top_score=0.0,
                reason="No documents retrieved"
            )

        scores = result.similarity_scores
        top_score = scores[0]
        avg_score = sum(scores) / len(scores)
        gap = scores[0] - scores[1] if len(scores) > 1 else 0

        confidence = (0.5 * top_score) + (0.3 * avg_score) + (0.2 * min(gap / 0.3, 1.0))

        return cls(
            confidence=confidence,
            should_fallback=confidence < 0.6,
            top_score=top_score,
            reason="High confidence" if confidence >= 0.6 else "Low confidence - fallback recommended"
        )
```

**Source**: Computed from RetrievalResult
**Storage**: Transient (per-query)

---

### WebSearchResult

Information retrieved from Tavily web search.

```python
class WebSearchResultItem(BaseModel):
    """Single web search result."""
    title: str
    url: str
    content: str                     # Summary/snippet
    score: float                     # Relevance score

class WebSearchResult(BaseModel):
    """Results from Tavily web search."""
    results: list[WebSearchResultItem]
    query: str                       # Original search query
    error: Optional[str] = None      # Error message if search failed

    def to_context(self) -> str:
        """Format results for LLM consumption."""
        if not self.results:
            return "No web results found."

        context = "Web Search Results:\n"
        for i, r in enumerate(self.results, 1):
            context += f"\n[{i}] {r.title}\n{r.content}\n"
        return context

    def get_citations(self) -> list[str]:
        """Extract citations in markdown format."""
        return [f"[{r.title}]({r.url})" for r in self.results]
```

**Source**: Tavily API
**Storage**: Transient (per-query)

---

### AgentResponse

Final response from the agent.

```python
from typing import Literal

class AgentResponse(BaseModel):
    """Structured response from the agent."""
    answer: str                      # Natural language answer
    source: Literal["internal_knowledge", "web_search", "combined"]
    confidence: float                # Confidence in answer
    citations: list[str]             # Source citations
    reasoning: str                   # Explanation of tool usage

    def format_output(self) -> str:
        """Format for display in notebook."""
        output = f"**Answer:** {self.answer}\n\n"
        output += f"**Source:** {self.source.replace('_', ' ').title()}\n"
        output += f"**Confidence:** {self.confidence:.0%}\n\n"

        if self.citations:
            output += "**Citations:**\n"
            for cite in self.citations:
                output += f"- {cite}\n"

        output += f"\n**Reasoning:** {self.reasoning}"
        return output
```

**Source**: Agent processing
**Storage**: Returned to user

---

### ConversationMessage

A single message in conversation history.

```python
class ConversationMessage(BaseModel):
    """A message in the conversation."""
    role: Literal["system", "user", "assistant", "tool"]
    content: str
    name: Optional[str] = None       # Tool name if role is "tool"
```

**Source**: OpenAI Chat API format
**Storage**: In-memory list

---

### AgentState

State machine states for agent workflow.

```python
from enum import Enum

class AgentState(Enum):
    """States in the agent workflow."""
    RETRIEVE = "retrieve"       # Searching vector database
    EVALUATE = "evaluate"       # Assessing retrieval quality
    WEB_SEARCH = "web_search"   # Falling back to web search
    GENERATE = "generate"       # Generating final response
    DONE = "done"               # Workflow complete
```

**Source**: Agent control flow
**Storage**: Instance variable

---

## Entity Relationships

```
┌─────────────┐     ┌─────────────────┐
│   Query     │────▶│ RetrievalResult │
└─────────────┘     └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │EvaluationResult │
                    └────────┬────────┘
                             │
            ┌────────────────┴────────────────┐
            │                                 │
            ▼ (confidence >= 0.6)             ▼ (confidence < 0.6)
    ┌───────────────┐                 ┌─────────────────┐
    │ Generate from │                 │ WebSearchResult │
    │ internal data │                 └────────┬────────┘
    └───────┬───────┘                          │
            │                                  │
            └──────────────┬───────────────────┘
                           ▼
                   ┌───────────────┐
                   │ AgentResponse │
                   └───────────────┘
```

---

## ChromaDB Schema

### Collection: `games`

| Field | Type | Description |
|-------|------|-------------|
| id | string | Unique game identifier |
| document | string | Searchable text (title + description + genre) |
| embedding | vector | 1536-dim OpenAI embedding |
| metadata.title | string | Game title |
| metadata.developer | string | Development studio |
| metadata.publisher | string | Publishing company |
| metadata.release_date | string | Release date |
| metadata.platforms | string | Comma-separated platforms |
| metadata.genre | string | Primary genre |

---

## Validation Rules

| Entity | Rule | Enforcement |
|--------|------|-------------|
| Game.title | Required, non-empty | Pydantic validator |
| Game.platforms | At least one platform | Pydantic validator |
| EvaluationResult.confidence | 0.0 to 1.0 | Pydantic Field constraint |
| AgentResponse.source | One of three values | Literal type |
| Query.text | Non-empty string | Pydantic validator |
