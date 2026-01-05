# Implementation Plan: Game Research Agent

**Branch**: `001-game-research-agent` | **Date**: 2026-01-04 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-game-research-agent/spec.md`

## Summary

Build an AI research agent (UdaPlay) that answers natural language questions about video games. The agent uses a two-tier retrieval system: RAG over ChromaDB for internal knowledge, with Tavily web search fallback when confidence is low. Implementation is delivered as two Jupyter notebooks per rubric requirements.

## Technical Context

**Language/Version**: Python 3.x
**Primary Dependencies**: chromadb>=1.0.4, openai>=1.73.0, pydantic>=2.11.3, python-dotenv>=1.1.0, tavily-python>=0.5.4
**Storage**: ChromaDB (persistent vector database), JSON files (game data input)
**Testing**: Manual validation in notebooks (3+ example queries per rubric)
**Target Platform**: Jupyter Notebook environment
**Project Type**: Single project (two notebooks)
**Performance Goals**: Interactive response time (<5s per query typical)
**Constraints**: Fixed library versions per rubric; exact tool names required
**Scale/Scope**: Training exercise submission; ~50-100 games in dataset

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Evidence |
|-----------|--------|----------|
| **I. Simplicity (KISS)** | ✅ PASS | Enum-based state machine (not LangGraph); direct function calls |
| **II. No Repetition (DRY)** | ✅ PASS | Pydantic models for data structures; helper functions early in notebooks |
| **III. Human Readability** | ✅ PASS | PEP 8 formatting; descriptive names; one operation per cell |
| **IV. Security First** | ✅ PASS | .env for API keys; .gitignore configured; no hardcoded secrets |
| **Delivery Format** | ✅ PASS | Two notebooks with exact filenames from rubric |
| **Tool Names** | ✅ PASS | retrieve_game, evaluate_retrieval, game_web_search (exact) |

## Project Structure

### Documentation (this feature)

```text
specs/001-game-research-agent/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Technology research findings
├── data-model.md        # Pydantic models and entity definitions
├── quickstart.md        # Setup and usage guide
├── contracts/
│   └── tools.md         # Tool function contracts
└── checklists/
    └── requirements.md  # Spec quality checklist
```

### Source Code (repository root)

```text
udaplay/
├── CLAUDE.md                           # Agent context file
├── README.md                           # Project documentation
├── .env                                # API keys (gitignored)
├── .gitignore                          # Security exclusions
├── Udaplay_01_solution_project.ipynb   # Part 1: RAG Pipeline
├── Udaplay_02_solution_project.ipynb   # Part 2: Agent Implementation
├── chroma_db/                          # Persistent vector storage (gitignored)
└── data/                               # Game JSON files (if external)
```

**Structure Decision**: Single project with two Jupyter notebooks. No separate src/ directory because all code lives in notebooks per rubric requirements. ChromaDB persistence in `chroma_db/` folder.

## Key Technical Decisions

### From Research (see research.md)

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Embedding Model | text-embedding-3-small | 5x cheaper, better performance |
| Distance Metric | Cosine | Standard for semantic similarity |
| Confidence Threshold | 0.6 | Balances precision/recall |
| State Machine | Enum-based | Simple, readable, rubric-compliant |
| Web Search Depth | Tavily basic | Cost-effective (1 credit) |
| Retry Strategy | 3x exponential backoff | Handles transient Tavily failures |

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    Notebook 1: RAG Pipeline                      │
├─────────────────────────────────────────────────────────────────┤
│  JSON Data → Pydantic Models → text-embedding-3-small → ChromaDB │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                 Notebook 2: Agent Implementation                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   User Query                                                     │
│       │                                                          │
│       ▼                                                          │
│   ┌────────────────┐                                            │
│   │ retrieve_game  │ ← ChromaDB semantic search                  │
│   └───────┬────────┘                                            │
│           │                                                      │
│           ▼                                                      │
│   ┌─────────────────────┐                                       │
│   │ evaluate_retrieval  │ ← Confidence scoring                   │
│   └───────┬─────────────┘                                       │
│           │                                                      │
│     ┌─────┴─────┐                                               │
│     │           │                                                │
│ conf≥0.6    conf<0.6                                            │
│     │           │                                                │
│     │     ┌─────▼──────────┐                                    │
│     │     │ game_web_search │ ← Tavily API                       │
│     │     └─────┬──────────┘                                    │
│     │           │                                                │
│     └─────┬─────┘                                               │
│           │                                                      │
│           ▼                                                      │
│   ┌────────────────┐                                            │
│   │ Generate Answer │ ← OpenAI Chat with citations               │
│   └────────────────┘                                            │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Complexity Tracking

> No violations - all decisions align with constitution principles.

| Aspect | Approach | Constitution Alignment |
|--------|----------|------------------------|
| State Machine | Simple Enum + transition function | KISS: No frameworks |
| Error Handling | Try/except with retry | Explicit errors, no silent failures |
| Data Models | Pydantic BaseModel | Type safety without complexity |
| Citations | Formatted strings | Direct solution, no template engines |

## Implementation Phases

### Phase 1: RAG Pipeline (Notebook 1)

| Task | Description | Rubric Requirement |
|------|-------------|-------------------|
| T1.1 | Load and validate game JSON data | Data processing |
| T1.2 | Initialize ChromaDB with OpenAI embedding function | Persistent vector database |
| T1.3 | Process games: combine fields → embed → store | Appropriate embeddings |
| T1.4 | Demonstrate semantic search with test queries | Queryable for semantic search |

### Phase 2: Agent Implementation (Notebook 2)

| Task | Description | Rubric Requirement |
|------|-------------|-------------------|
| T2.1 | Implement `retrieve_game` tool | Tool to retrieve from vector DB |
| T2.2 | Implement `evaluate_retrieval` tool | Tool to evaluate quality |
| T2.3 | Implement `game_web_search` tool | Tool to perform web search |
| T2.4 | Create AgentState enum and transition logic | State machine abstraction |
| T2.5 | Build GameAgent class with conversation history | Stateful agent, multi-turn |
| T2.6 | Implement response generation with citations | Clear, structured output |
| T2.7 | Run 3+ example queries demonstrating all features | Performance demonstration |

## Artifacts Generated

| Artifact | Path | Purpose |
|----------|------|---------|
| research.md | specs/001-game-research-agent/ | Technology decisions |
| data-model.md | specs/001-game-research-agent/ | Pydantic model definitions |
| tools.md | specs/001-game-research-agent/contracts/ | Tool function contracts |
| quickstart.md | specs/001-game-research-agent/ | Setup and usage guide |

## Next Steps

Run `/speckit.tasks` to generate the detailed task breakdown for implementation.
