# Tasks: Game Research Agent

**Input**: Design documents from `/specs/001-game-research-agent/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/tools.md

**Tests**: Not explicitly requested in spec - manual validation via example queries per rubric.

**Organization**: Tasks are grouped by user story. This project uses Jupyter notebooks as deliverables, so tasks reference notebook sections rather than separate source files.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different cells/sections, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

This project uses Jupyter notebooks at repository root:
- `Udaplay_01_solution_project.ipynb` - RAG Pipeline (Part 1)
- `Udaplay_02_solution_project.ipynb` - Agent Implementation (Part 2)
- `chroma_db/` - Persistent vector database storage

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, environment configuration, and notebook creation

- [x] T001 Create `.env` file with OPENAI_API_KEY and TAVILY_API_KEY placeholders in project root
- [x] T002 Verify `.gitignore` includes `.env`, `chroma_db/`, and `*.ipynb_checkpoints`
- [x] T003 [P] Create `Udaplay_01_solution_project.ipynb` with title and import cells
- [x] T004 [P] Create `Udaplay_02_solution_project.ipynb` with title and import cells
- [x] T005 Add environment validation cell in both notebooks (assert API keys exist)

**Checkpoint**: Both notebooks created with proper imports and environment validation

---

## Phase 2: RAG Pipeline - Foundational (Notebook 1)

**Purpose**: Core RAG infrastructure that MUST be complete before agent implementation

**⚠️ CRITICAL**: No agent (Notebook 2) work can begin until this phase is complete

### Data Loading & Processing

- [x] T006 Create markdown cell explaining RAG pipeline architecture in `Udaplay_01_solution_project.ipynb`
- [x] T007 Implement Game Pydantic model with `to_searchable_text()` and `to_metadata()` methods in `Udaplay_01_solution_project.ipynb`
- [x] T008 Add cell to load game data from JSON file(s) in `Udaplay_01_solution_project.ipynb`
- [x] T009 Add cell to validate loaded games using Pydantic model in `Udaplay_01_solution_project.ipynb`

### ChromaDB Setup & Embedding

- [x] T010 Initialize ChromaDB PersistentClient with path `./chroma_db` in `Udaplay_01_solution_project.ipynb`
- [x] T011 Configure OpenAI embedding function (text-embedding-3-small) in `Udaplay_01_solution_project.ipynb`
- [x] T012 Create/get ChromaDB collection "games" with cosine distance in `Udaplay_01_solution_project.ipynb`
- [x] T013 Add cell to process games: combine fields → add to collection with metadata in `Udaplay_01_solution_project.ipynb`

### Semantic Search Demonstration

- [x] T014 Implement semantic search helper function in `Udaplay_01_solution_project.ipynb`
- [x] T015 Add demonstration cell with 3 test queries showing search results in `Udaplay_01_solution_project.ipynb`
- [x] T016 Add markdown cell summarizing RAG pipeline completion in `Udaplay_01_solution_project.ipynb`

**Checkpoint**: Notebook 1 runs top-to-bottom, ChromaDB populated, semantic search working

---

## Phase 3: User Story 1 - Answer from Internal Knowledge (Priority: P1) 🎯 MVP

**Goal**: Agent answers game questions using RAG retrieval with proper citations

**Independent Test**: Ask "Who developed FIFA 21?" and verify correct answer with "Source: Internal Knowledge" citation

### Implementation for User Story 1

- [x] T017 [US1] Create markdown cell explaining agent architecture in `Udaplay_02_solution_project.ipynb`
- [x] T018 [US1] Add cell to connect to existing ChromaDB collection in `Udaplay_02_solution_project.ipynb`
- [x] T019 [US1] Implement `retrieve_game(query, top_k=3)` tool function per contracts/tools.md in `Udaplay_02_solution_project.ipynb`
- [x] T020 [US1] Implement `evaluate_retrieval(retrieval_result, query)` tool function per contracts/tools.md in `Udaplay_02_solution_project.ipynb`
- [x] T021 [US1] Create AgentState enum (RETRIEVE, EVALUATE, WEB_SEARCH, GENERATE, DONE) in `Udaplay_02_solution_project.ipynb`
- [x] T022 [US1] Create AgentResponse Pydantic model per data-model.md in `Udaplay_02_solution_project.ipynb`
- [x] T023 [US1] Implement basic GameAgent class with `__init__` and message history in `Udaplay_02_solution_project.ipynb`
- [x] T024 [US1] Implement state machine loop (RETRIEVE → EVALUATE → GENERATE) in GameAgent.query() in `Udaplay_02_solution_project.ipynb`
- [x] T025 [US1] Implement response generation with OpenAI Chat API and citations in `Udaplay_02_solution_project.ipynb`
- [x] T026 [US1] Add demonstration cell: query "Who developed FIFA 21?" with formatted output in `Udaplay_02_solution_project.ipynb`
- [x] T027 [US1] Add demonstration cell: query "When was God of War Ragnarok released?" in `Udaplay_02_solution_project.ipynb`

**Checkpoint**: User Story 1 complete - agent answers from internal knowledge with citations

---

## Phase 4: User Story 2 - Web Search Fallback (Priority: P2)

**Goal**: Agent automatically falls back to Tavily web search when internal confidence is low

**Independent Test**: Ask "What is Rockstar Games working on right now?" and verify web search is triggered with web source citations

### Implementation for User Story 2

- [x] T028 [US2] Implement `game_web_search(query, max_results=5)` tool function with Tavily API in `Udaplay_02_solution_project.ipynb`
- [x] T029 [US2] Add retry logic with exponential backoff (3 retries) to `game_web_search` in `Udaplay_02_solution_project.ipynb`
- [x] T030 [US2] Create WebSearchResult Pydantic model per data-model.md in `Udaplay_02_solution_project.ipynb`
- [x] T031 [US2] Extend state machine to handle WEB_SEARCH state (EVALUATE → WEB_SEARCH when confidence < 0.6) in `Udaplay_02_solution_project.ipynb`
- [x] T032 [US2] Update response generation to handle web search results and cite URLs in `Udaplay_02_solution_project.ipynb`
- [x] T033 [US2] Add demonstration cell: query "What is Rockstar Games working on right now?" in `Udaplay_02_solution_project.ipynb`
- [x] T034 [US2] Add demonstration cell showing fallback reasoning in output in `Udaplay_02_solution_project.ipynb`

**Checkpoint**: User Story 2 complete - agent falls back to web search when needed

---

## Phase 5: User Story 3 - Multi-Turn Conversation (Priority: P3)

**Goal**: Agent maintains conversation context for follow-up questions

**Independent Test**: Ask "When was Elden Ring released?" then "What studio made it?" and verify context is preserved

### Implementation for User Story 3

- [x] T035 [US3] Add conversation history management to GameAgent class in `Udaplay_02_solution_project.ipynb`
- [x] T036 [US3] Update system prompt to instruct LLM to use conversation context in `Udaplay_02_solution_project.ipynb`
- [x] T037 [US3] Ensure message history is passed to OpenAI Chat API calls in `Udaplay_02_solution_project.ipynb`
- [x] T038 [US3] Add demonstration cell: multi-turn conversation about Elden Ring in `Udaplay_02_solution_project.ipynb`
- [x] T039 [US3] Add demonstration cell: multi-turn conversation with web search fallback in `Udaplay_02_solution_project.ipynb`

**Checkpoint**: User Story 3 complete - agent maintains conversation context

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final validation, documentation, and cleanup

- [x] T040 Add markdown documentation cells explaining each major section in both notebooks
- [x] T041 Add error handling for edge cases (empty queries, API failures) in `Udaplay_02_solution_project.ipynb`
- [ ] T042 Run both notebooks top-to-bottom and fix any cell execution order issues
- [x] T043 Verify all 3+ required example queries are demonstrated with proper output
- [x] T044 Add final summary cell with success criteria checklist in `Udaplay_02_solution_project.ipynb`
- [x] T045 Verify no API keys are hardcoded in notebook cells

---

## Dependencies & Execution Order

### Phase Dependencies

```
Phase 1: Setup
    │
    ▼
Phase 2: RAG Pipeline (Notebook 1) ← BLOCKING
    │
    ├──────────────────────────────────┐
    ▼                                  ▼
Phase 3: US1 (Internal Knowledge)   [Cannot start US2/US3 without US1]
    │
    ▼
Phase 4: US2 (Web Fallback) ← Extends US1 state machine
    │
    ▼
Phase 5: US3 (Multi-Turn) ← Extends US1 conversation handling
    │
    ▼
Phase 6: Polish
```

### User Story Dependencies

- **User Story 1 (P1)**: Depends on Phase 2 (RAG Pipeline) - Core agent functionality
- **User Story 2 (P2)**: Depends on US1 - Extends state machine with web search branch
- **User Story 3 (P3)**: Depends on US1 - Extends conversation history handling

### Within Each User Story

- Pydantic models before tool functions
- Tool functions before state machine
- State machine before response generation
- Response generation before demonstration cells

### Parallel Opportunities

**Phase 1 (Setup)**:
```bash
# Can run in parallel:
Task: T003 "Create Udaplay_01_solution_project.ipynb"
Task: T004 "Create Udaplay_02_solution_project.ipynb"
```

**Phase 2 (RAG Pipeline)** - Sequential within notebook

**Phase 3-5 (User Stories)** - Sequential (each extends previous)

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: RAG Pipeline (Notebook 1)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Run both notebooks, verify internal knowledge Q&A works
5. Submit if only MVP required

### Full Implementation

1. Complete Setup + RAG Pipeline → Notebook 1 complete
2. Add User Story 1 → Basic agent working
3. Add User Story 2 → Web fallback working
4. Add User Story 3 → Multi-turn working
5. Polish → Both notebooks run cleanly
6. Submit

### Estimated Task Distribution

| Phase | Tasks | Description |
|-------|-------|-------------|
| Setup | T001-T005 (5) | Environment and notebooks |
| RAG Pipeline | T006-T016 (11) | Notebook 1 complete |
| US1 | T017-T027 (11) | Core agent MVP |
| US2 | T028-T034 (7) | Web search fallback |
| US3 | T035-T039 (5) | Multi-turn context |
| Polish | T040-T045 (6) | Final validation |
| **Total** | **45 tasks** | |

---

## Notes

- All code lives in notebooks - no separate src/ directory
- ChromaDB persistence in `./chroma_db` folder (gitignored)
- Manual testing via demonstration cells (no pytest)
- Rubric requires exactly: `retrieve_game`, `evaluate_retrieval`, `game_web_search` tool names
- Each notebook must run top-to-bottom without manual intervention
- Commit after each phase completion for safety
