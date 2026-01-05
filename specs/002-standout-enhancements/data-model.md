# Data Model: Stand Out Enhancements

**Feature**: 002-standout-enhancements
**Date**: 2026-01-04

## Entities

### 1. Game (Extended)

The existing Game entity is extended from 15 to 30+ entries with no schema changes.

**Schema** (unchanged from Notebook 1):
```python
class Game(BaseModel):
    id: str                    # Unique identifier (e.g., "1", "2", ...)
    title: str                 # Game title (e.g., "FIFA 21")
    developer: str             # Development studio (e.g., "EA Vancouver")
    publisher: str             # Publishing company (e.g., "EA Sports")
    release_date: str          # ISO date format (e.g., "2020-10-09")
    platforms: list[str]       # Platform list (e.g., ["PlayStation 4", "PC"])
    genre: str                 # Primary genre (e.g., "Sports", "Action RPG")
    description: Optional[str] # Game description for embedding
```

**Validation Rules**:
- `id`: Required, unique across all games
- `title`: Required, non-empty
- `developer`: Required, non-empty
- `publisher`: Required, non-empty
- `release_date`: Required, ISO 8601 format (YYYY-MM-DD)
- `platforms`: Required, at least one platform
- `genre`: Required, from controlled vocabulary (see below)
- `description`: Optional, defaults to empty string

**Genre Vocabulary** (expanded for diversity):
- Sports
- Action-Adventure
- RPG
- Action RPG
- JRPG
- Sandbox
- Platformer
- FPS
- Life Simulation
- Metroidvania
- Puzzle
- Fighting

**Relationships**:
- None (flat structure per KISS principle)

---

### 2. QueryMetric (New)

Tracks agent query performance for visualization.

**Schema**:
```python
@dataclass
class QueryMetric:
    query: str              # Original user query
    confidence: float       # Confidence score from evaluate_retrieval (0.0-1.0)
    source: str             # "RAG" or "Web"
    timestamp: datetime     # When query was executed
    response_time_ms: int   # Time to generate response
```

**Storage**: In-memory list within Notebook 2 session (not persisted)

**Validation Rules**:
- `query`: Required, non-empty string
- `confidence`: Required, float between 0.0 and 1.0
- `source`: Required, one of ["RAG", "Web"]
- `timestamp`: Auto-generated at query time
- `response_time_ms`: Optional, defaults to 0 if not measured

**Usage**:
```python
# Collect metrics during demo queries
query_metrics: list[QueryMetric] = []

# After each agent.chat() call:
query_metrics.append(QueryMetric(
    query=query,
    confidence=agent.last_confidence,
    source=agent.last_source,
    timestamp=datetime.now(),
    response_time_ms=elapsed_ms
))
```

---

### 3. RecommendationResult (New)

Output structure for `recommend_similar()` tool.

**Schema**:
```python
class RecommendationResult(BaseModel):
    source_game: str                    # Input game title
    source_genre: str                   # Genre of input game
    recommendations: list[dict]         # List of similar games
    error: Optional[str] = None         # Error message if game not found

# Each recommendation dict contains:
{
    "title": str,           # Recommended game title
    "developer": str,       # Developer name
    "genre": str,           # Genre (should match source_genre)
    "similarity_score": float,  # 0.0-1.0 (1 - ChromaDB distance)
    "reason": str           # Human-readable explanation
}
```

**Validation Rules**:
- `source_game`: Required, non-empty
- `source_genre`: Required if recommendations found
- `recommendations`: List of 0-3 items
- `error`: Only populated if source game not found

---

## Entity Relationships

```text
┌─────────────────┐
│      Game       │
│   (30+ items)   │
└────────┬────────┘
         │
         │ embedded in
         ▼
┌─────────────────┐
│    ChromaDB     │
│   Collection    │
└────────┬────────┘
         │
         │ queried by
         ▼
┌─────────────────┐     ┌─────────────────────────┐
│  retrieve_game  │────▶│     QueryMetric         │
│  evaluate_      │     │  (performance tracking) │
│  retrieval      │     └─────────────────────────┘
│  game_web_      │
│  search         │
│  recommend_     │────▶┌─────────────────────────┐
│  similar (NEW)  │     │  RecommendationResult   │
└─────────────────┘     │  (similarity output)    │
                        └─────────────────────────┘
```

---

## Data Volume

| Entity | Current Count | After Enhancement |
|--------|---------------|-------------------|
| Game | 15 | 30+ |
| QueryMetric | 0 | ~6-10 per session |
| RecommendationResult | 0 | 1-2 per session |

**ChromaDB Impact**: Collection size increases ~2x; no performance concern for 30 documents.

---

## State Transitions

### QueryMetric Lifecycle

```text
[Created] ──▶ [Collected] ──▶ [Visualized]
   │              │                │
   │              │                │
   ▼              ▼                ▼
Query         Added to        Rendered in
executed      metrics list    matplotlib charts
```

No persistence between notebook sessions - metrics reset on kernel restart.
