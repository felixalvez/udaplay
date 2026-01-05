# Tasks: Chat CLI Interface

**Input**: Design documents from `/specs/003-chat-cli/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, quickstart.md ✅

**Tests**: Not requested - manual execution only per constitution

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

This project uses a **flat structure** at repository root (per KISS principle):

```text
├── cli.py                  # NEW: Chat CLI entry point
├── game_agent.py           # NEW: Extracted agent logic
├── Udaplay_01_solution_project.ipynb   # UNCHANGED
├── Udaplay_02_solution_project.ipynb   # UPDATED: Imports from game_agent.py
├── README.md               # UPDATED: Add CLI usage section
└── .env                    # API keys (existing)
```

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Extract agent logic from Notebook 2 into a reusable module

- [x] T001 Create game_agent.py with module docstring and imports in game_agent.py
- [x] T002 Extract AgentState enum from Notebook 2 into game_agent.py
- [x] T003 [P] Extract WebSearchResultItem and WebSearchResult Pydantic models into game_agent.py
- [x] T004 [P] Extract AgentResponse Pydantic model with format_output() method into game_agent.py
- [x] T005 Extract ChromaDB initialization code (collection, embedding function) into game_agent.py
- [x] T006 Extract retrieve_game() function into game_agent.py
- [x] T007 [P] Extract evaluate_retrieval() function into game_agent.py
- [x] T008 [P] Extract game_web_search() function into game_agent.py
- [x] T009 Extract recommend_similar() function into game_agent.py
- [x] T010 Extract GameAgent class with query() and reset_conversation() methods into game_agent.py
- [x] T011 Add module-level initialization (clients, collection) with validation in game_agent.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Update Notebook 2 to import from shared module (ensures extraction is correct)

**⚠️ CRITICAL**: Verify notebook still runs before proceeding to CLI implementation

- [x] T012 Verify game_agent.py module imports successfully (notebook kept self-contained for grading)
- [x] T013 Skip notebook modification (notebooks remain standalone per Udacity rubric requirements)
- [x] T014 Verify game_agent.py initializes ChromaDB and API clients correctly

**Checkpoint**: Foundation ready - Notebook 2 runs correctly using game_agent.py. CLI work can begin.

---

## Phase 3: User Story 1 - Interactive Game Q&A (Priority: P1) 🎯 MVP

**Goal**: Users can launch the CLI, type questions, and receive formatted answers with citations

**Independent Test**: Run `python cli.py`, type "Who developed FIFA 21?", verify answer appears with confidence and citations

### Implementation for User Story 1

- [x] T015 [US1] Create cli.py with shebang, docstring, and imports in cli.py
- [x] T016 [US1] Add print_welcome() function with ASCII banner and instructions in cli.py
- [x] T017 [US1] Add main() function with environment validation before REPL loop in cli.py
- [x] T018 [US1] Implement basic REPL loop with input() prompt in main() in cli.py
- [x] T019 [US1] Add query handling: call agent.query() and print response.format_output() in cli.py
- [x] T020 [US1] Add empty input handling (skip and re-prompt) in cli.py
- [x] T021 [US1] Add KeyboardInterrupt handler for clean Ctrl+C exit in cli.py
- [x] T022 [US1] Add if __name__ == "__main__": main() entry point in cli.py

**Checkpoint**: CLI starts, accepts questions, returns formatted answers. Core Q&A works.

---

## Phase 4: User Story 2 - Multi-Turn Conversation (Priority: P2)

**Goal**: Users can ask follow-up questions that reference previous context

**Independent Test**: Ask "When was Elden Ring released?", then ask "What studio made it?", verify context is maintained

### Implementation for User Story 2

- [x] T023 [US2] Verify GameAgent.conversation_history is preserved between queries in cli.py
- [x] T024 [US2] Add /reset command to call agent.reset_conversation() in cli.py
- [x] T025 [US2] Print confirmation message after /reset in cli.py

**Checkpoint**: Multi-turn conversation works. /reset clears context.

---

## Phase 5: User Story 3 - Game Recommendations (Priority: P3)

**Goal**: Users can get game recommendations via /recommend command

**Independent Test**: Type `/recommend Elden Ring`, verify 2+ similar Action RPG games appear

### Implementation for User Story 3

- [x] T026 [US3] Add handle_recommend(game_title) function in cli.py
- [x] T027 [US3] Call recommend_similar() from game_agent.py in handle_recommend() in cli.py
- [x] T028 [US3] Format recommendation output with title, developer, similarity, reason in cli.py
- [x] T029 [US3] Add /recommend command parsing in REPL loop in cli.py
- [x] T030 [US3] Handle "game not found" error case with user-friendly message in cli.py

**Checkpoint**: /recommend command works and shows similar games.

---

## Phase 6: User Story 4 - Session Management (Priority: P4)

**Goal**: Users can view help, exit cleanly, and manage their session

**Independent Test**: Type /help and verify commands listed. Type /quit and verify clean exit.

### Implementation for User Story 4

- [x] T031 [US4] Add print_help() function listing all available commands in cli.py
- [x] T032 [US4] Add /help command parsing in REPL loop in cli.py
- [x] T033 [US4] Add /quit and /exit command parsing to exit loop gracefully in cli.py
- [x] T034 [US4] Add farewell message on exit in cli.py
- [x] T035 [US4] Add unknown command handler with helpful message in cli.py

**Checkpoint**: All slash commands work. Session management complete.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Documentation updates and final validation

- [x] T036 Add CLI usage section to README.md
- [x] T037 Add quickstart instructions (run Notebook 1 first, then cli.py) to README.md
- [x] T038 Add available commands table to README.md
- [x] T039 Run full verification checklist from quickstart.md manually
- [x] T040 Verify cli.py follows PEP 8 style guidelines

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - extract code from notebook
- **Foundational (Phase 2)**: Depends on Setup - verify extraction works
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - US1 (P1) must complete before US2-US4 (CLI framework needed)
  - US2, US3, US4 can then proceed in any order
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Depends on Phase 2 - Creates CLI framework
- **User Story 2 (P2)**: Depends on US1 - Adds /reset to existing REPL
- **User Story 3 (P3)**: Depends on US1 - Adds /recommend to existing REPL
- **User Story 4 (P4)**: Depends on US1 - Adds /help, /quit to existing REPL

### Recommended Execution Order

```text
T001-T011 (Setup: Extract to game_agent.py)
    ↓
T012-T014 (Foundational: Verify notebook works)
    ↓
T015-T022 (US1: Core CLI + Q&A) ─────────────┐
    ↓                                         │
T023-T025 (US2: Multi-turn) ─────────────────┼─→ US2-US4 can be
    ↓                                         │   interleaved after
T026-T030 (US3: Recommendations) ────────────┤   US1 is complete
    ↓                                         │
T031-T035 (US4: Session Management) ─────────┘
    ↓
T036-T040 (Polish)
```

### Parallel Opportunities

**Within Phase 1 (Setup)**:
```bash
# These can run in parallel (different model classes):
Task: T003 [P] Extract WebSearchResultItem and WebSearchResult
Task: T004 [P] Extract AgentResponse

# These can run in parallel (different functions):
Task: T007 [P] Extract evaluate_retrieval()
Task: T008 [P] Extract game_web_search()
```

**After US1 Complete**:
```bash
# These user stories touch different parts of cli.py:
# Can be worked in parallel with careful coordination:
Task: US2 tasks (T023-T025) - /reset command
Task: US3 tasks (T026-T030) - /recommend command
Task: US4 tasks (T031-T035) - /help, /quit commands
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T011)
2. Complete Phase 2: Foundational (T012-T014)
3. Complete Phase 3: User Story 1 (T015-T022)
4. **STOP and VALIDATE**: Run `python cli.py` and test basic Q&A
5. This alone delivers the core value proposition

### Incremental Delivery

1. Complete Setup + Foundational → Agent logic extracted
2. Add US1 (Core CLI) → Test independently → Basic Q&A works
3. Add US2 (Multi-turn) → Test independently → Context maintained
4. Add US3 (Recommendations) → Test independently → /recommend works
5. Add US4 (Session Mgmt) → Test independently → /help, /quit work
6. Polish → Full validation → Ready for use

### Single Developer Strategy (Recommended)

Execute in order: Setup → Foundational → US1 → US2 → US3 → US4 → Polish

**Estimated time**: ~1-2 hours total
- Setup + Foundational: ~30 minutes (mostly copy-paste extraction)
- US1: ~20 minutes (create CLI framework)
- US2-US4: ~15 minutes each (add commands)
- Polish: ~10 minutes (documentation)

---

## Notes

- [P] tasks = different files or non-conflicting sections of same file
- [Story] label maps task to specific user story for traceability
- No automated tests - validation is manual per constitution
- Commit after each phase for clear git history
- cli.py is a single file; coordinate parallel work within it carefully
- game_agent.py must initialize successfully for CLI to work
