<!--
╔══════════════════════════════════════════════════════════════════════════════╗
║                          SYNC IMPACT REPORT                                   ║
╠══════════════════════════════════════════════════════════════════════════════╣
║ Version Change: 1.0.0 → 1.1.0 (MINOR - new sections added)                   ║
║                                                                               ║
║ Added Principles:                                                             ║
║   - IV. Security First (API keys, secrets handling)                          ║
║                                                                               ║
║ Added Sections:                                                               ║
║   - Technical Context (Python, required libraries)                           ║
║   - Delivery Format (Jupyter notebook requirements)                          ║
║                                                                               ║
║ Modified Sections:                                                            ║
║   - Code Organization: Added notebook-specific guidance                       ║
║                                                                               ║
║ Templates Status:                                                             ║
║   ✅ plan-template.md - Compatible                                            ║
║   ✅ spec-template.md - Compatible                                            ║
║   ✅ tasks-template.md - Compatible                                           ║
║                                                                               ║
║ Follow-up TODOs: None                                                         ║
╚══════════════════════════════════════════════════════════════════════════════╝
-->

# UdaPlay Constitution

## Core Principles

### I. Simplicity First (KISS)

Every implementation decision MUST favor the simplest solution that meets requirements.

- **Single Responsibility**: Each file, function, and class MUST do one thing well
- **Minimal Abstraction**: Do NOT create abstractions until a pattern repeats 3+ times
- **Direct Solutions**: Prefer straightforward code over clever optimizations
- **Flat Structures**: Avoid deep nesting—max 2 levels of directory depth for source code
- **No Premature Optimization**: Write clear code first; optimize only when measured

**Rationale**: This is a training exercise for submission. Reviewers MUST be able to understand
the codebase quickly. Complexity obscures learning and introduces maintenance burden.

### II. No Repetition (DRY)

Shared logic MUST be extracted only when it reduces maintenance burden.

- **Rule of Three**: Extract common code only after 3+ occurrences
- **Colocate Related Code**: Keep related functionality close rather than scattered
- **Explicit Over Implicit**: Prefer some duplication over unclear abstractions
- **Configuration Over Code**: Use config files for values that change between environments

**Rationale**: DRY reduces bugs from inconsistent updates, but premature abstraction creates
cognitive overhead. The threshold of 3 ensures extractions are genuinely valuable.

### III. Human Readability

All code MUST be immediately understandable by a human reviewer.

- **Descriptive Naming**: Variables, functions, and files MUST have self-documenting names
- **Consistent Formatting**: Follow PEP 8 style guide for all Python code
- **Logical File Organization**: Group files by feature or domain, not by type
- **Inline Comments**: Add comments only where the "why" is not obvious from the code
- **Small Cells**: Keep notebook cells focused; one logical operation per cell

**Rationale**: Code is read 10x more than it is written. For a training submission,
reviewers will evaluate based on how quickly they can understand the implementation.

### IV. Security First

Secrets and credentials MUST NEVER be committed to version control.

- **Environment Variables**: All API keys MUST be loaded from `.env` files
- **Gitignore**: `.env` files MUST be listed in `.gitignore`
- **No Hardcoded Secrets**: NEVER hardcode API keys, passwords, or tokens in code
- **Validation**: Assert that required environment variables exist before runtime

**Rationale**: This project uses OpenAI and Tavily APIs. Leaked credentials can result in
unauthorized charges, security breaches, and automatic submission failure.

## Technical Context

This project has fixed technical requirements that MUST NOT be changed.

| Component | Requirement |
|-----------|-------------|
| **Language** | Python 3.x |
| **Vector DB** | chromadb>=1.0.4 |
| **LLM Client** | openai>=1.73.0 |
| **Validation** | pydantic>=2.11.3 |
| **Config** | python-dotenv>=1.1.0 |
| **Web Search** | tavily-python>=0.5.4 |

**Required Environment Variables**:
- `OPENAI_API_KEY`: For embeddings and LLM calls
- `TAVILY_API_KEY`: For web search fallback

## Delivery Format

Submission MUST follow the exact structure specified in the rubric.

| Deliverable | Filename | Purpose |
|-------------|----------|---------|
| **RAG Pipeline** | `Udaplay_01_solution_project.ipynb` | ChromaDB setup, data processing, semantic search |
| **Agent Implementation** | `Udaplay_02_solution_project.ipynb` | Three tools, state machine, reporting |

**Required Agent Tools** (exact names):
1. `retrieve_game` - Search the vector database
2. `evaluate_retrieval` - Assess answer quality
3. `game_web_search` - Fall back to web search

**Workflow Pattern**: Agent MUST implement a state machine or similar abstraction for:
1. Query internal knowledge first
2. Evaluate retrieval quality
3. Fall back to web search if needed
4. Generate structured response with citations

## Code Organization

Code structure MUST support easy navigation and modification.

- **Notebook Flow**: Cells MUST execute top-to-bottom without manual intervention
- **Dependency Direction**: Dependencies flow inward; core logic has zero external dependencies
- **Helper Functions**: Define reusable functions early in the notebook, then use them
- **Documentation Location**: README at root; notebooks are self-documenting
- **No Dead Code**: Unused code MUST be deleted, not commented out

## Quality Standards

Quality gates ensure the submission meets training exercise requirements.

- **Linting**: All code MUST pass configured linters with zero warnings
- **Type Safety**: Use type hints for all function signatures (Pydantic models preferred)
- **Error Handling**: Handle errors explicitly; no silent failures
- **Logging**: Log meaningful events at appropriate levels (debug, info, error)
- **Output Clarity**: Agent responses MUST include source citations when applicable

## Governance

This constitution defines non-negotiable standards for the UdaPlay project.

- **Constitution Supremacy**: This document supersedes conflicting practices
- **Amendment Process**: Changes require documented justification and version increment
- **Compliance Review**: All code changes MUST be verifiable against these principles
- **Versioning Policy**: MAJOR.MINOR.PATCH per semantic versioning rules
- **Simplicity Justification**: Any complexity beyond these standards MUST be documented
  with rationale in the relevant plan.md or PR description

**Version**: 1.1.0 | **Ratified**: 2026-01-04 | **Last Amended**: 2026-01-04
