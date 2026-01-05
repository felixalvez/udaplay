# Implementation Plan: Chat CLI Interface

**Branch**: `003-chat-cli` | **Date**: 2026-01-04 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-chat-cli/spec.md`

## Summary

Implement a command-line chat interface that replicates the Jupyter notebook's game research agent functionality. The CLI will provide interactive Q&A using the existing `GameAgent` class, support multi-turn conversations, offer game recommendations via the `recommend_similar()` tool, and handle session management with slash commands (`/help`, `/reset`, `/quit`).

**Technical Approach**: Extract the agent logic from Notebook 2 into a reusable Python module, then create a thin CLI wrapper that handles input/output and command parsing.

## Technical Context

**Language/Version**: Python 3.x (per constitution - fixed requirement)
**Primary Dependencies**: chromadb>=1.0.4, openai>=1.73.0, pydantic>=2.11.3, python-dotenv>=1.1.0, tavily-python>=0.5.4 (all existing)
**Storage**: ChromaDB (file-based at `./chroma_db/`)
**Testing**: Manual execution only (per constitution - this is a training exercise)
**Target Platform**: macOS/Linux/Windows command line
**Project Type**: Single project (CLI script + shared module)
**Performance Goals**: Response within 10 seconds (per spec SC-001)
**Constraints**: Single Python file for CLI (KISS principle), reuse existing notebook code
**Scale/Scope**: Single user, interactive session, 30 games in database

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Evidence |
|-----------|--------|----------|
| **I. Simplicity First (KISS)** | ✅ PASS | Single CLI file + one shared module; max 2 levels depth |
| **II. No Repetition (DRY)** | ✅ PASS | Extract notebook code to shared module (reused 2x: notebook + CLI) |
| **III. Human Readability** | ✅ PASS | Self-documenting function names, PEP 8 style |
| **IV. Security First** | ✅ PASS | API keys from `.env`, validated before startup |
| **Delivery Format** | ✅ PASS | Notebooks unchanged; CLI is additive |
| **Code Organization** | ✅ PASS | Helper module + CLI script; no dead code |

**Gate Result**: All principles satisfied. No violations requiring justification.

## Project Structure

### Documentation (this feature)

```text
specs/003-chat-cli/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
└── tasks.md             # Phase 2 output (/speckit.tasks command)
```

### Source Code (repository root)

```text
# Single project structure (per KISS principle)
├── cli.py                  # NEW: Chat CLI entry point
├── game_agent.py           # NEW: Extracted agent logic from Notebook 2
├── Udaplay_01_solution_project.ipynb   # UNCHANGED: RAG pipeline
├── Udaplay_02_solution_project.ipynb   # UPDATED: Imports from game_agent.py
├── data/
│   └── games.json          # Game database (30 entries)
├── chroma_db/              # Vector database (auto-generated)
├── requirements.txt        # Dependencies (no changes needed)
├── README.md               # Updated with CLI usage
└── .env                    # API keys (gitignored)
```

**Structure Decision**: Flat structure at repository root. Two new Python files:
1. `game_agent.py` - Shared module containing `GameAgent`, tools, and Pydantic models
2. `cli.py` - Thin wrapper providing REPL interface and command parsing

This follows the constitution's "max 2 levels of directory depth" and "single responsibility" principles.

## Complexity Tracking

> No violations - table not required.

