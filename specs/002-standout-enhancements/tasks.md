# Tasks: Stand Out Enhancements

**Input**: Design documents from `/specs/002-standout-enhancements/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, quickstart.md ✅

**Tests**: Not requested - manual notebook execution only per constitution

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

This project uses **Jupyter notebooks** - no `src/` directory:

```text
├── README.md                           # US1: Documentation
├── data/games.json                     # US2: Game database
├── Udaplay_01_solution_project.ipynb   # US2: Re-run for data
├── Udaplay_02_solution_project.ipynb   # US3 + US4: Viz + Tool
└── requirements.txt                    # Setup: Dependencies
```

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Ensure dependencies and environment are ready for enhancements

- [x] T001 Add matplotlib to requirements.txt for visualization support
- [x] T002 Verify .env file contains OPENAI_API_KEY and TAVILY_API_KEY

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: No foundational blocking work required - all user stories can proceed independently

**⚠️ Note**: For this feature, there are no foundational blockers. User stories modify different files and can be implemented in any order.

**Checkpoint**: Foundation ready - user story implementation can begin

---

## Phase 3: User Story 1 - Reviewer README Experience (Priority: P1) 🎯 MVP

**Goal**: Create a professional README.md that helps reviewers understand and evaluate the project quickly

**Independent Test**: Open README.md and verify it contains title, setup instructions, and rubric alignment section

### Implementation for User Story 1

- [x] T003 [US1] Create README.md with project title, description, and overview in README.md
- [x] T004 [US1] Add Prerequisites section (Python, API keys) to README.md
- [x] T005 [US1] Add Installation section (pip install, .env setup) to README.md
- [x] T006 [US1] Add Quick Start section (run Notebook 1 then Notebook 2) to README.md
- [x] T007 [US1] Add Rubric Alignment section mapping deliverables to requirements in README.md
- [x] T008 [US1] Add Stand Out Enhancements section listing implemented extras in README.md
- [x] T009 [US1] Add Project Structure section showing file layout in README.md

**Checkpoint**: README.md is complete and independently verifiable by a reviewer

---

## Phase 4: User Story 2 - Expanded Game Database (Priority: P2)

**Goal**: Expand games.json from 15 to 30+ games with diverse genres, developers, and eras

**Independent Test**: Count games in data/games.json (should be ≥30) and run Notebook 1 to verify ChromaDB population

### Implementation for User Story 2

- [x] T010 [US2] Add 5 FPS/Action games (Halo, Doom, etc.) to data/games.json
- [x] T011 [P] [US2] Add 5 RPG/JRPG games (Mass Effect, Persona 5, FF7, etc.) to data/games.json
- [x] T012 [P] [US2] Add 5 Indie/Misc games (Hollow Knight, Celeste, Stardew Valley, etc.) to data/games.json
- [x] T013 [US2] Verify all 30+ games follow JSON schema (id, title, developer, publisher, release_date, platforms, genre, description) in data/games.json
- [x] T014 [US2] Delete existing chroma_db/ folder to force fresh population
- [x] T015 [US2] Run all cells in Udaplay_01_solution_project.ipynb to repopulate ChromaDB
- [x] T016 [US2] Verify output shows "Added 30 games to vector database" in Notebook 1

**Checkpoint**: Database contains 30+ games, ChromaDB repopulated, semantic searches return diverse results

---

## Phase 5: User Story 3 - Query Visualization Dashboard (Priority: P3)

**Goal**: Add matplotlib visualizations showing query confidence scores and source distribution in Notebook 2

**Independent Test**: Run Notebook 2 demo queries and verify bar chart and pie chart render inline

### Implementation for User Story 3

- [x] T017 [US3] Add QueryMetric dataclass (query, confidence, source, timestamp) to Udaplay_02_solution_project.ipynb
- [x] T018 [US3] Add query_metrics list initialization after imports in Udaplay_02_solution_project.ipynb
- [x] T019 [US3] Update demo queries to append QueryMetric after each agent.chat() in Udaplay_02_solution_project.ipynb
- [x] T020 [US3] Add %matplotlib inline magic at start of visualization section in Udaplay_02_solution_project.ipynb
- [x] T021 [US3] Add confidence score bar chart (horizontal bars, steelblue color) in Udaplay_02_solution_project.ipynb
- [x] T022 [US3] Add source distribution pie chart (RAG vs Web counts) in Udaplay_02_solution_project.ipynb
- [x] T023 [US3] Add chart titles, axis labels, and legend for readability in Udaplay_02_solution_project.ipynb
- [x] T024 [US3] Verify all visualization cells run without errors in Udaplay_02_solution_project.ipynb

**Checkpoint**: Notebook 2 renders 2+ charts showing query performance data inline

---

## Phase 6: User Story 4 - Custom Agent Tool (Priority: P4)

**Goal**: Implement `recommend_similar(game_title)` tool that finds games by matching genre/developer

**Independent Test**: Call recommend_similar("Elden Ring") and verify it returns 2+ similar Action RPG games

### Implementation for User Story 4

- [x] T025 [US4] Add recommend_similar function with docstring and type hints in Udaplay_02_solution_project.ipynb
- [x] T026 [US4] Implement game lookup by title using collection.get() in recommend_similar in Udaplay_02_solution_project.ipynb
- [x] T027 [US4] Implement genre-based similarity query using collection.query() with where filter in Udaplay_02_solution_project.ipynb
- [x] T028 [US4] Add error handling for game not found case in recommend_similar in Udaplay_02_solution_project.ipynb
- [x] T029 [US4] Return structured dict with source_game, source_genre, recommendations list in Udaplay_02_solution_project.ipynb
- [x] T030 [US4] Add demo cell calling recommend_similar("Elden Ring") in Udaplay_02_solution_project.ipynb
- [x] T031 [US4] Format recommendation output with title, developer, and reason in Udaplay_02_solution_project.ipynb

**Checkpoint**: recommend_similar tool works and demo shows similar games with explanations

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final validation and cleanup across all stories

- [x] T032 Run all cells in Notebook 1 top-to-bottom and verify success
- [x] T033 Run all cells in Notebook 2 top-to-bottom and verify success
- [x] T034 Verify README accurately reflects implemented features in README.md
- [x] T035 Update Stand Out Enhancements section with final feature list in README.md
- [x] T036 Run quickstart.md verification checklist manually

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: N/A - no blocking prerequisites
- **User Stories (Phase 3-6)**: Can proceed in any order or in parallel
  - US1 (README) touches only README.md
  - US2 (Database) touches data/games.json and Notebook 1
  - US3 (Visualization) touches Notebook 2
  - US4 (Custom Tool) touches Notebook 2
  - **Note**: US3 and US4 both modify Notebook 2 - coordinate if running in parallel
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: No dependencies - README is standalone
- **User Story 2 (P2)**: No dependencies - data expansion is standalone
- **User Story 3 (P3)**: Depends on demo queries existing in Notebook 2 (already present)
- **User Story 4 (P4)**: Depends on ChromaDB being populated (US2 should complete first for best results)

### Recommended Execution Order

```text
T001-T002 (Setup)
    ↓
T003-T009 (US1: README) ─────────────────────┐
    ↓                                         │
T010-T016 (US2: Database) ───────────────────┼─→ All stories can
    ↓                                         │   complete independently
T025-T031 (US4: Custom Tool) ────────────────┤
    ↓                                         │
T017-T024 (US3: Visualization) ──────────────┘
    ↓
T032-T036 (Polish)
```

### Parallel Opportunities

**Within Phase 4 (US2)**:
```bash
# These can run in parallel (different game categories):
Task: T011 [P] [US2] Add 5 RPG/JRPG games
Task: T012 [P] [US2] Add 5 Indie/Misc games
```

**Across User Stories** (if multiple developers):
- Developer A: US1 (README.md)
- Developer B: US2 (games.json + Notebook 1)
- After US2: Developer A or B can do US3 + US4 (both in Notebook 2)

---

## Parallel Example: User Story 2

```bash
# Launch game additions in parallel (different categories, same file but different sections):
Task: "Add 5 FPS/Action games to data/games.json"
Task: "Add 5 RPG/JRPG games to data/games.json"
Task: "Add 5 Indie/Misc games to data/games.json"
# Note: Coordinate final merge to avoid JSON conflicts
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T002)
2. Complete Phase 3: User Story 1 - README (T003-T009)
3. **STOP and VALIDATE**: README is readable and informative
4. This alone provides significant value for reviewers

### Incremental Delivery

1. Complete Setup → Dependencies ready
2. Add US1 (README) → Verify independently → Reviewer has documentation
3. Add US2 (Database) → Re-run Notebook 1 → 30+ games searchable
4. Add US4 (Custom Tool) → Verify independently → New tool works
5. Add US3 (Visualization) → Verify independently → Charts render
6. Polish → Full validation → Ready for submission

### Single Developer Strategy (Recommended)

Execute user stories in priority order:

1. **US1** (README) - ~15 minutes, highest reviewer impact
2. **US2** (Database) - ~20 minutes, easy win per rubric
3. **US4** (Custom Tool) - ~30 minutes, demonstrates skill
4. **US3** (Visualization) - ~25 minutes, adds polish
5. **Polish** - ~10 minutes, final validation

**Total estimated time**: ~1.5-2 hours

---

## Notes

- [P] tasks = different files or non-overlapping sections
- [Story] label maps task to specific user story for traceability
- No automated tests - validation is manual notebook execution
- Commit after each user story for clear git history
- US3 and US4 both modify Notebook 2 - add cells sequentially, don't parallel edit
